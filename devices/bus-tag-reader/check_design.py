#!/usr/bin/env python3
"""Check the Bus Tag Reader's electrically significant schematic invariants.

Run from any working directory. By default the actual KiCad schematic is
exported to a temporary XML netlist with kicad-cli. --netlist accepts a previously
exported XML file for review. The manifest is cross-checked, not accepted as
evidence of connectivity. --write-catalogue writes this device's catalogue after
the checks pass. --self-test demonstrates rejection of five unsafe mutations.

This checks schematic topology and fitted/DNP intent. It does not measure cable
pin orientation, resistance, current/thermal limits, fault response, USB signal
integrity, RF performance, PCB clearance or finished-board continuity.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

DEVICE = Path(__file__).resolve().parent
SCHEMATIC = DEVICE / "kicad/bus-tag-reader.kicad_sch"
MANIFEST = DEVICE / "kicad/components.json"

# These deliberately independent expectations describe the reviewed circuit,
# rather than deriving safety conditions from the generator being checked.
TAPS = {
    "R40": ("RAW_BUS_3", "BUS_24V", "0R"),
    "R41": ("RAW_BUS_2", "GND", "0R"),
    "R42": ("RAW_BUS_6", "BUS_A", "10R"),
    "R43": ("RAW_BUS_1", "BUS_B", "10R"),
}
APP_PINS = [
    ("PIN_SDA", 5, "19", "SDA", "i2c-sda"),
    ("PIN_SCL", 6, "20", "SCL", "i2c-scl"),
    ("PIN_ENC_CLK", 3, "6", "ENC_CLK", "encoder-clk"),
    ("PIN_ENC_DT", 4, "18", "ENC_DT", "encoder-dt"),
    ("PIN_ENC_SW", 1, "13", "ENC_SW", "encoder-switch-active-high"),
    ("PIN_BUZZER", 0, "12", "BUZZER", "buzzer-pwm"),
    ("PIN_BUS_RX", 20, "30", "BUS_RX", "uart1-receive-only"),
]
ACTIVE_PREFIXES = {"U", "Q", "D", "IC", "A", "PS", "DS", "K"}


def read_design(path: Path):
    root = ET.parse(path).getroot()
    components = {}
    for elem in root.findall("./components/comp"):
        ref = elem.get("ref", "")
        fields = {e.get("name", ""): e.text or "" for e in elem.findall("./fields/field")}
        props = {e.get("name", ""): e.get("value", "") for e in elem.findall("property")}
        components[ref] = {
            "value": elem.findtext("value", ""),
            "footprint": elem.findtext("footprint", ""),
            "datasheet": elem.findtext("datasheet", ""),
            "fields": fields,
            "properties": props,
            "dnp": "dnp" in props,
        }
    nets = {}
    pins = {}
    for net in root.findall("./nets/net"):
        name = net.get("name", "").removeprefix("/")
        nodes = set()
        for node in net.findall("node"):
            key = (node.get("ref", ""), node.get("pin", ""))
            if key in pins:
                raise ValueError(f"Duplicate netlist pin {key}")
            pins[key] = name
            nodes.add(key)
        nets[name] = nodes
    return {"components": components, "pins": pins, "nets": nets}


def check_design(design, manifest):
    problems = []
    components, pins, nets = (design[k] for k in ("components", "pins", "nets"))
    manifest_parts = {p["ref"]: p for p in manifest["components"]}

    def need(condition, message):
        if not condition:
            problems.append(message)

    def pin(ref, number, expected):
        actual = pins.get((ref, str(number)))
        need(actual == expected, f"{ref}.{number}: expected {expected}, found {actual}")

    def pinmap(ref, assignments):
        for number, expected in assignments.items():
            pin(ref, number, expected)

    def node_set(net, expected):
        actual = nets.get(net, set())
        need(actual == set(expected), f"{net}: expected nodes {sorted(expected)}, found {sorted(actual)}")

    def unused(ref, number):
        actual = pins.get((ref, str(number)))
        need(actual is not None and actual.startswith("unconnected-") and nets.get(actual) == {(ref, str(number))},
             f"{ref}.{number} must have its own explicit no-connect")

    def value(ref, expected):
        actual = components.get(ref, {}).get("value", "")
        need(actual == expected, f"{ref}: expected value {expected!r}, found {actual!r}")

    # The generator, rendered schematic and placement manifest must agree on
    # every physical pad, footprint and assembly option, not just a few rails.
    need(len(manifest_parts) == len(manifest["components"]), "Duplicate manifest references")
    need(set(components) == set(manifest_parts),
         f"Schematic/manifest component set differs: {sorted(set(components) ^ set(manifest_parts))}")
    for ref, mp in manifest_parts.items():
        comp = components.get(ref)
        if comp is None:
            continue
        for name in ("value", "footprint", "dnp"):
            need(comp[name] == mp[name], f"{ref}: schematic/manifest {name} differs")
        expected_pads = set(mp["pins"])
        actual_pads = {pad for r, pad in pins if r == ref}
        need(expected_pads == actual_pads, f"{ref}: schematic/manifest physical pad set differs")
        for pad, expected in mp["pins"].items():
            if expected is None:
                unused(ref, pad)
            else:
                pin(ref, pad, expected)

    # Six independent copper paths: no active component, fuse, local rail or
    # unspecified branch is allowed to be directly connected to a raw bus net.
    for i in range(1, 7):
        net = f"RAW_BUS_{i}"
        pin("J1", i, net)
        pin("J2", i, net)
        expected = {("J1", str(i)), ("J2", str(i))}
        expected |= {(ref, "1") for ref, (raw, _, _) in TAPS.items() if raw == net}
        node_set(net, expected)
    need(len({pins.get(("J1", str(i))) for i in range(1, 7)}) == 6,
         "Raw bus contacts are shorted together")
    for ref in ("J1", "J2"):
        need(not components.get(ref, {}).get("dnp", True), f"{ref} must be fitted")

    # Provisional role interpretation must remain physically isolated until the
    # cable orientation and all six contacts have been measured on hardware.
    for ref, (raw, local, ohms) in TAPS.items():
        pinmap(ref, {1: raw, 2: local})
        need(components.get(ref, {}).get("dnp") is True, f"{ref} must remain DNP in the unqualified prototype")
        need(components.get(ref, {}).get("value", "").startswith(ohms + " "), f"{ref}: unexpected resistance")
        need(components.get(ref, {}).get("footprint") == "Resistor_SMD:R_1206_3216Metric", f"{ref}: expected 1206 qualification link")
    for ref in ("R1", "R40", "R41"):
        need(components.get(ref, {}).get("fields", {}).get("MPN") == "CRCW12060000Z0EAHP",
             f"{ref}: expected reviewed 10 A jumper MPN")

    # Receive-only behavior is imposed by wiring; firmware cannot enable TX.
    value("U4", "THVD1450DR / RX only")
    pinmap("U4", {1:"BUS_RO", 2:"GND", 3:"GND", 4:"GND", 5:"GND", 6:"BUS_A", 7:"BUS_B", 8:"3V3"})
    node_set("BUS_A", {("R42", "2"), ("U4", "6")})
    node_set("BUS_B", {("R43", "2"), ("U4", "7")})
    node_set("BUS_RO", {("U4", "1"), ("R20", "1")})
    node_set("BUS_RX", {("R20", "2"), ("U1", "30")})
    value("R20", "33R")
    unused("U1", 31)  # GPIO21 / ROM UART0 TX must not become a bus driver path.

    # Integrated MCU supply and GPIO allocation, independently of symbol names.
    value("U1", "ESP32-C3-MINI-1-N4X")
    pin("U1", 3, "3V3")
    for ground in (1, 2, 11, 14, *range(36, 54)):
        pin("U1", ground, "GND")
    for _, _, pad, net, _ in APP_PINS:
        pin("U1", pad, net)
    pinmap("U1", {5:"STRAP_IO2", 8:"CHIP_EN", 22:"STRAP_IO8", 23:"BOOT_IO9", 26:"USB_DM_MCU", 27:"USB_DP_MCU"})
    for ref, assignments in {
        "R21":{1:"3V3",2:"CHIP_EN"}, "C21":{1:"CHIP_EN",2:"GND"},
        "SW1":{1:"CHIP_EN",2:"GND"}, "R22":{1:"3V3",2:"BOOT_IO9"},
        "SW2":{1:"BOOT_IO9",2:"GND"}, "R23":{1:"3V3",2:"STRAP_IO8"},
        "R24":{1:"3V3",2:"STRAP_IO2"},
    }.items():
        pinmap(ref, assignments)

    # Host VBUS reaches only its receptacle contacts and a gate-sense resistor.
    # There is no intentional DC feed into the local 5 V/3.3 V rails.
    node_set("USB_VBUS", {("J7", p) for p in ("A4","A9","B4","B9")} | {("R33","1")})
    for rail in ("BUS_24V", "24V_FUSED", "VIN_BUCK", "5V_LOCAL", "3V3", "GND"):
        need(pins.get(("J7", "A4")) != rail, f"USB VBUS is directly joined to {rail}")
    value("U5", "TS3USB221DRCR")
    need(components.get("U5", {}).get("footprint") == "Package_SON:Texas_DRC0010J", "U5 must have the DRC0010J package")
    pinmap("U5", {1:"USB_DP_SWITCH",2:"USB_DM_SWITCH",5:"GND",6:"USB_OE_N",7:"USB_DM_HOST",8:"USB_DP_HOST",9:"GND",10:"3V3",11:"GND"})
    unused("U5", 3)
    unused("U5", 4)
    for ref, assignments in {
        "Q2":{1:"USB_VBUS_GATE",2:"GND",3:"USB_OE_N"},
        "R32":{1:"3V3",2:"USB_OE_N"}, "R33":{1:"USB_VBUS",2:"USB_VBUS_GATE"},
        "R34":{1:"USB_VBUS_GATE",2:"GND"},
        "R30":{1:"USB_DP_SWITCH",2:"USB_DP_MCU"},
        "R31":{1:"USB_DM_SWITCH",2:"USB_DM_MCU"},
        "R35":{1:"USB_CC1",2:"GND"}, "R36":{1:"USB_CC2",2:"GND"},
        "D4":{1:"USB_DP_HOST",2:"USB_DM_HOST",3:"GND"},
    }.items():
        pinmap(ref, assignments)
    for ref, expected in (("R30","22R"),("R31","22R"),("R32","10k"),("R33","10k"),("R34","100k")):
        value(ref, expected)
    node_set("USB_OE_N", {("R32","2"),("Q2","3"),("U5","6")})
    node_set("USB_VBUS_GATE", {("R33","2"),("R34","1"),("Q2","1")})

    # The fuse is on the local positive branch, never in the downstream AMS
    # supply. Diode, TVS, converter supply/feedback/bootstrap pin numbers matter.
    node_set("BUS_24V", {("R40","2"),("F1","1")})
    node_set("24V_FUSED", {("F1","2"),("D1","2")})
    node_set("24V_CLAMPED", {("D1","1"),("D2","1"),("R1","1")})
    for ref, assignments in {
        "F1":{1:"BUS_24V",2:"24V_FUSED"},
        "D1":{1:"24V_CLAMPED",2:"24V_FUSED"}, "D2":{1:"24V_CLAMPED",2:"GND"},
        "R1":{1:"24V_CLAMPED",2:"VIN_BUCK"},
        "U2":{1:"GND",2:"VIN_BUCK",3:"EN_5V",5:"FB_5V",6:"VCC_5V",7:"BOOT_5V",8:"SW_5V",9:"GND"},
        "U3":{1:"3V3",2:"5V_LOCAL",3:"5V_LOCAL",4:"GND",5:"SW_3V3",6:"BOOT_3V3"},
        "R2":{1:"5V_LOCAL",2:"FB_5V"}, "R3":{1:"FB_5V",2:"GND"},
        "R4":{1:"VIN_BUCK",2:"EN_5V"}, "R5":{1:"EN_5V",2:"GND"},
        "C5":{1:"BOOT_5V",2:"SW_5V"}, "C10":{1:"BOOT_3V3",2:"SW_3V3"},
        "L1":{1:"SW_5V",2:"5V_LOCAL"}, "L2":{1:"SW_3V3",2:"3V3"},
    }.items():
        pinmap(ref, assignments)
    value("R1", "0R / 10A jumper")
    for ref in ("F1", "D1", "D2", "R1", "U1", "U2", "U3", "U4", "U5", "L1", "L2"):
        need(not components.get(ref, {}).get("dnp", True), f"Core part {ref} must be fitted")

    # Preserve the inherited module harness orders and buzzer flyback polarity.
    for ref, assignments in {
        "J3":{1:"GND",2:"3V3",3:"SDA",4:"SCL"},
        "J4":{1:"GND",2:"3V3",3:"SCL",4:"SDA"},
        "J5":{1:"ENC_CLK",2:"GND",3:"ENC_DT",4:"ENC_SW",5:"3V3"},
        "J6":{1:"5V_LOCAL",2:"BZ_MINUS"},
        "Q1":{1:"BZ_GATE",2:"GND",3:"BZ_MINUS"},
        "D3":{1:"5V_LOCAL",2:"BZ_MINUS"},
        "R25":{1:"BUZZER",2:"BZ_GATE"}, "R26":{1:"BZ_GATE",2:"GND"},
    }.items():
        pinmap(ref, assignments)
    return problems


def write_catalogue(design, manifest):
    device = ET.Element("device", {"id":"bus-tag-reader", "schema":"1", "status":"prototype-unqualified"})
    ET.SubElement(device, "board", {"model":"ESP32-C3-MINI-1-N4X", "family":"esp32-c3", "revision":"A"})
    ET.SubElement(device, "link", {"type":"wifi-https", "diagnostics":"receive-only-bambu-bus", "service":"native-usb-data-only"})
    ET.SubElement(device, "firmware-status", {"state":"pending", "target":"bus-tag-reader", "note":"A dedicated board target and continuous UART capture are required in the Spoolwarden repository."})
    ET.SubElement(device, "power", {"source":"bambu-bus-24v-local-branch", "qualification_links":"R40,R41", "measured_ma":""})
    ET.SubElement(device, "enclosure", {"fit":"unchecked"})
    ET.SubElement(device, "validated", {"firmware":"", "date":"", "bench":"pending", "connector_pin_map":"inferred-unverified"})
    pinroot = ET.SubElement(device, "pins")
    for constant, gpio, _, _, role in APP_PINS:
        ET.SubElement(pinroot, "pin", {"gpio":str(gpio), "constant":constant, "role":role})
    parts = ET.SubElement(device, "parts")
    for p in manifest["components"]:
        ref = p["ref"]
        comp = design["components"][ref]
        prefix = re.match(r"[A-Za-z]*", ref).group(0)
        active = prefix in ACTIVE_PREFIXES or bool(comp["fields"].get("Vmax"))
        attrs = {"ref":ref,"name":comp["value"],"kind":"active" if active else "passive","qty":"1", "footprint":comp["footprint"],"fitted":"no" if comp["dnp"] else "yes"}
        if active:
            attrs.update(vmax=comp["fields"].get("Vmax","UNCONFIRMED"),
                         imax=comp["fields"].get("Imax","UNCONFIRMED"),
                         datasheet=comp["datasheet"] or "UNCONFIRMED")
        if comp["fields"].get("MPN"):
            attrs["mpn"] = comp["fields"]["MPN"]
        part = ET.SubElement(parts, "part", attrs)
        if not active and comp["datasheet"]:
            # The repository reserves datasheet/vmax/imax attributes for active
            # parts. Preserve passive provenance under a separate child node.
            ET.SubElement(part,"source",{"url":comp["datasheet"]})
        if comp["fields"].get("rating_note"):
            ET.SubElement(part,"rating-note").text = comp["fields"]["rating_note"]
    conns = ET.SubElement(device,"connectors")
    for p in manifest["components"]:
        if p["ref"].startswith("J"):
            conn=ET.SubElement(conns,"connector",{"ref":p["ref"],"type":p["value"],"footprint":p["footprint"]})
            for pad,net in p["pins"].items():
                ET.SubElement(conn,"pin",{"number":pad,"net":net or "NC"})
    assemblies=ET.SubElement(device,"external-assemblies")
    for attrs in [
        {"id":"nfc-module","connector":"J3","model":"PN532 Elechouse-style V3","supply":"3V3","interface":"I2C","address":"0x24","note":"IRQ/RSTO unconnected; interface straps set for I2C."},
        {"id":"display","connector":"J4","model":"SSD1306 0.96 inch 128x64","supply":"3V3","interface":"I2C","address":"0x3C"},
        {"id":"encoder","connector":"J5","model":"EC11 with separate push-switch contacts","note":"Common to GND; push-switch opposite side to 3V3."},
        {"id":"buzzer","connector":"J6","model":"12085 passive magnetic buzzer","supply":"5V_LOCAL","coil_ohm":"42","note":"Positive lead to pin1; nominal coil resistance must be measured."},
    ]:
        ET.SubElement(assemblies,"assembly",attrs)
    exceptions=ET.SubElement(device,"standard-exceptions")
    for text in [
        "This new device uses an integrated C3 module and bus-derived regulated supplies.",
        "The two Bambu Bus connectors use Micro-Fit 3.0; external module harnesses retain the original reader's JST-XH orders.",
        "Native USB provides service data only and cannot power the device.",
    ]:
        ET.SubElement(exceptions,"exception").text=text
    ET.indent(device,space="  ")
    contents='<?xml version="1.0" encoding="utf-8"?>\n<!-- Generated by check_design.py from the checked schematic and manifest. -->\n'+ET.tostring(device,encoding="unicode")+"\n"
    (DEVICE/"catalogue.xml").write_text(contents,encoding="utf-8")


def self_test(design, manifest):
    """Fault injections test meaningful failures even if both files are altered."""
    def move(d, ref, pad, net):
        key=(ref,str(pad));old=d["pins"][key]
        d["nets"][old].remove(key);d["nets"].setdefault(net,set()).add(key);d["pins"][key]=net
    mutations=[
        ("swapped downstream bus contact",lambda d:move(d,"J2",1,"RAW_BUS_2")),
        ("qualification link incorrectly populated",lambda d:d["components"]["R40"].update(dnp=False)),
        ("receiver driver-enable wired to MCU",lambda d:move(d,"U4",3,"BUZZER")),
        ("USB VBUS connected to local supply",lambda d:move(d,"J7","A4","5V_LOCAL")),
        ("fuse bypassed at reverse diode",lambda d:move(d,"D1",2,"BUS_24V")),
    ]
    for title,mutate in mutations:
        changed=copy.deepcopy(design);mutate(changed)
        # Mirror the changed pins/DNP into the manifest: rejection must come
        # from independent electrical invariants, not merely file mismatch.
        m=copy.deepcopy(manifest)
        for p in m["components"]:
            p["dnp"]=changed["components"][p["ref"]]["dnp"]
            for pad in p["pins"]:
                if p["pins"][pad] is not None:p["pins"][pad]=changed["pins"][(p["ref"],pad)]
        if not check_design(changed,m):
            raise AssertionError(f"Unsafe mutation was accepted: {title}")
        print(f"Rejected fault injection: {title}")


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--netlist",type=Path,help="Existing KiCad XML netlist; default exports the schematic afresh")
    parser.add_argument("--write-catalogue",action="store_true")
    parser.add_argument("--self-test",action="store_true")
    args=parser.parse_args(argv)
    try:
        manifest=json.loads(MANIFEST.read_text())
        with tempfile.TemporaryDirectory(prefix="bus-tag-reader-check-") as tmp:
            xml=args.netlist
            if xml is None:
                cli=shutil.which("kicad-cli")
                if not cli:raise RuntimeError("kicad-cli is required unless --netlist is given")
                xml=Path(tmp)/"netlist.xml"
                subprocess.run([cli,"sch","export","netlist","--format","kicadxml","-o",str(xml),str(SCHEMATIC)],check=True,capture_output=True,text=True)
            design=read_design(xml)
        problems=check_design(design,manifest)
        if problems:
            for problem in problems:print("FAIL:",problem,file=sys.stderr)
            return 1
        if args.self_test:self_test(design,manifest)
        if args.write_catalogue:
            write_catalogue(design,manifest)
            print("Wrote",DEVICE/"catalogue.xml")
        print(f"PASS: {len(design['components'])} physical components; six direct bus paths; four DNP local taps; receive-only and USB/power topology checked.")
        print("Physical cable pin mapping, PCB layout, analog/fault behavior and bench qualification remain separate checks.")
        return 0
    except (OSError,ValueError,KeyError,ET.ParseError,RuntimeError,subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
