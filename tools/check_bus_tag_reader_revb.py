#!/usr/bin/env python3
"""Reconcile the actual Rev B KiCad netlist with the approved circuit contract.

This reads a KiCad-exported netlist, not the schematic generator's manifest.
It checks wiring and assembly intent; it cannot qualify physical connector fit,
the mechanical interlock, radio performance or current/thermal ratings.
"""

import argparse
from collections import defaultdict
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
DEVICE = ROOT / "devices/bus-tag-reader"
SCHEMATIC = DEVICE / "kicad-rev-b/bus-tag-reader-rev-b.kicad_sch"
CONTRACT = DEVICE / "rev-b-packet/electrical.json"


def read_netlist(path):
    tree = ET.parse(path).getroot()
    parts = {}
    for item in tree.findall("./components/comp"):
        ref = item.attrib["ref"]
        if ref.startswith("#"):
            continue
        if ref in parts:
            raise ValueError(f"duplicate component {ref}")
        props = {p.get("name"): p.get("value", "") for p in item.findall("property")}
        fields = {p.get("name"): p.text or "" for p in item.findall("./fields/field")}
        parts[ref] = {"value": item.findtext("value", ""),
                      "footprint": item.findtext("footprint", ""),
                      "dnp": "dnp" in props, "fields": fields}
    nets, pins = {}, {}
    for item in tree.findall("./nets/net"):
        name = item.get("name", "").lstrip("/")
        nodes = set()
        for node in item.findall("node"):
            ref, pad = node.get("ref", ""), node.get("pin", "")
            if ref.startswith("#"):
                continue
            key = (ref, pad)
            if key in pins:
                raise ValueError(f"duplicate pin {ref}.{pad}")
            pins[key] = name
            nodes.add(key)
        nets[name] = nodes
    return {"components": parts, "pins": pins, "nets": nets}


def check(design, contract):
    errors = []
    parts = {p["ref"]: p for p in contract["components"]}
    actual = design["components"]

    def need(condition, text):
        if not condition:
            errors.append(text)

    def pin(ref, pad, expected):
        found = design["pins"].get((ref, str(pad)))
        need(found == expected, f"{ref}.{pad}: expected {expected}, found {found}")

    need(set(actual) == set(parts), f"component set differs: {sorted(set(actual) ^ set(parts))}")
    expected_nets = defaultdict(set)
    for ref, part in parts.items():
        if ref not in actual:
            continue
        for field in ("value", "footprint", "dnp"):
            need(actual[ref][field] == part[field], f"{ref}: {field} differs from circuit contract")
        need(actual[ref]["fields"].get("MPN") == part["mpn"], f"{ref}: MPN differs from circuit contract")
        actual_pads = {pad for r, pad in design["pins"] if r == ref}
        need(actual_pads == set(part["pins"]), f"{ref}: physical pin set differs from circuit contract")
        for pad, net in part["pins"].items():
            if net is None:
                found = design["pins"].get((ref, pad))
                need(bool(found) and found.startswith("unconnected-")
                     and design["nets"].get(found) == {(ref, pad)},
                     f"{ref}.{pad}: expected a unique explicit no-connect")
            else:
                expected_nets[net].add((ref, pad))
                pin(ref, pad, net)
    for net, nodes in expected_nets.items():
        need(design["nets"].get(net) == nodes, f"{net}: exported node membership differs")

    # Independently stated architecture conditions prevent a coherent but wrong
    # change to both generator and packet from silently redefining the circuit.
    need(len(actual) == 60, "expected 60 circuit references")
    need({r for r, p in actual.items() if p["dnp"]} == {"R27", "R28", "R40", "R41", "R42", "R43"},
         "initial DNP set must preserve all four isolated bus taps and optional I2C pullups")
    for pad in range(1, 7):
        pin("J1", pad, f"RAW_BUS_{pad}")
        pin("J2", pad, f"RAW_BUS_{pad}")
    for ref, mapping in {
        "U1": {1: "SDA_MCU", 2: "SCL_MCU", 3: "BUS_SUPPLY_PRESENT_N", 7: "BUS_RX",
               9: "C3_5V", 10: "GND", 11: "3V3_MCU", 12: "ENC_DT", 13: "ENC_CLK",
               15: "ENC_SW", 16: "BUZZER"},
        "U4": {1: "BUS_RO", 2: "GND", 3: "GND", 4: "GND", 5: "GND",
               6: "BUS_A", 7: "BUS_B", 8: "3V3_MCU"},
        "U6": {1: "BUS_5V", 2: "GND", 3: "C3_5V", 5: "GND", 6: "C3_5V"},
        "U7": {1: "3V3_MCU", 2: "SCL_MCU", 3: "SDA_MCU", 4: "GND",
               5: "3V3_PERIPH", 6: "SDA_PERIPH", 7: "SCL_PERIPH", 8: "3V3_PERIPH"},
        "R40": {1: "RAW_BUS_3", 2: "BUS_24V"},
        "R41": {1: "RAW_BUS_2", 2: "GND"},
        "R42": {1: "RAW_BUS_6", 2: "BUS_A"},
        "R43": {1: "RAW_BUS_1", 2: "BUS_B"},
        "J3": {1: "GND", 2: "3V3_PERIPH", 3: "SDA_PERIPH", 4: "SCL_PERIPH"},
        "J4": {1: "GND", 2: "3V3_PERIPH", 3: "SCL_PERIPH", 4: "SDA_PERIPH"},
    }.items():
        for pad, net in mapping.items():
            pin(ref, pad, net)
    need("J7" not in actual and "U5" not in actual, "Rev A carrier USB circuit must not remain in Rev B")
    need(design["pins"].get(("U1", "8"), "").startswith("unconnected-"), "GPIO21 must remain unconnected")
    need(design["nets"].get("BUS_A") == {("R42", "2"), ("U4", "6")}, "BUS_A has an extra load/termination")
    need(design["nets"].get("BUS_B") == {("R43", "2"), ("U4", "7")}, "BUS_B has an extra load/termination")
    return errors


def self_test(design, contract):
    for description, change in [
        ("enabled transmitter", lambda d: d["pins"].__setitem__(("U4", "3"), "3V3_MCU")),
        ("grounded U6 CE", lambda d: d["pins"].__setitem__(("U6", "3"), "GND")),
        ("joined regulator outputs", lambda d: d["pins"].__setitem__(("U7", "8"), "3V3_MCU")),
        ("swapped passthrough contact", lambda d: d["pins"].__setitem__(("J2", "3"), "RAW_BUS_2")),
        ("populated qualification link", lambda d: d["components"]["R40"].__setitem__("dnp", False)),
    ]:
        mutated = copy.deepcopy(design)
        change(mutated)
        if not check(mutated, contract):
            raise ValueError(f"self-test accepted {description}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--netlist", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory(prefix="bus-reader-revb-netlist-") as directory:
            netlist = args.netlist or Path(directory) / "netlist.xml"
            if args.netlist is None:
                subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml",
                                "--output", str(netlist), str(SCHEMATIC)], check=True,
                               stdout=subprocess.DEVNULL)
            design = read_netlist(netlist)
        contract = json.loads(CONTRACT.read_text())
        errors = check(design, contract)
        if errors:
            raise ValueError("\n".join(errors))
        if args.self_test:
            self_test(design, contract)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print(f"Rev B netlist check: FAIL: {error}", file=sys.stderr)
        return 1
    print("Rev B actual netlist: PASS: 60 references, all physical pin/net mappings, DNP intent and independent architecture checks")
    if args.self_test:
        print("Self-test: PASS: rejected five incorrect circuit mutations; source files unchanged")
    print("Physical/electrical bench qualification remains NOT_RUN; no manufacturing release is implied")
    return 0


if __name__ == "__main__":
    sys.exit(main())
