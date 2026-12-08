#!/usr/bin/env python3
"""Generate the Rev B schematic and PCB component manifest from electrical.json.

Only the distinct kicad-rev-b project is written. Physical qualification remains
pending. Native USB is part of the removable module; it is not another carrier
connector. The legacy Rev A files and the USB reader are not changed.
"""
from __future__ import annotations
import json
import shutil
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "devices/bus-tag-reader/kicad-rev-b"
SOURCE = ROOT / "devices/bus-tag-reader/rev-b-packet/electrical.json"
NS = uuid.UUID("5f1704a9-f6e2-41e2-85cc-9305d8be9c40")
PROJECT = "bus-tag-reader-rev-b"
def uid(s): return str(uuid.uuid5(NS, s))
ROOT_ID = uid(PROJECT)
def q(s): return json.dumps(str(s), ensure_ascii=False)
def n(v): return f"{float(v):.4f}".rstrip("0").rstrip(".") or "0"
def effects(size=1.27, justify=""):
    return f'(effects (font (size {size} {size})){(" (justify " + justify + ")") if justify else ""})'
def prop(name, value, x=0, y=0, hidden=True):
    return f'(property {q(name)} {q(value)} (at {n(x)} {n(y)} 0){" (hide yes)" if hidden else ""} {effects()})'

SHEET_MAP = {
    "bus-interface": PROJECT, "bus-power": "power",
    "peripheral-power": "logic-power", "controller": "controller",
    "source-isolation": "controller", "bus-presence": "controller",
    "user-interface": "user-interface", "i2c-isolation": "i2c-isolation",
}
# KiCad has no conditional dual-mode power-pin or open_drain_output type.
# U1.9 is passive because it is an input in BUS and a source in USB SERVICE.
# U6.5 is an open-drain output; KiCad's open_collector electrical type is its
# ERC equivalent. All component pin-net assignments remain exact source data.
TYPE_MAP = {"power_in_or_usb_source": "passive", "open_drain_output": "open_collector"}
PARTS = []
for original in json.loads(SOURCE.read_text(encoding="utf-8"))["components"]:
    p = dict(original)
    p.update(sheet=SHEET_MAP[p["proposed_block"]], xy=[0, 0], names=p["pin_names"],
             types={k: TYPE_MAP.get(v, v) for k, v in p["pin_types"].items()},
             right=[], datasheet=p["source"] if p["source"].startswith("http") else "",
             vmax="", imax="", note=p["notes"], uuid=uid("part:" + p["ref"]))
    PARTS.append(p)
FLAGS = []
for idx, (net, sheet) in enumerate([
    ("GND", "logic-power"), ("3V3_PERIPH", "logic-power"),
    ("BUS_5V", "logic-power"), ("VIN_BUCK", "power"),
], 1):
    FLAGS.append(dict(ref=f"#FLG{idx:02}", value="PWR_FLAG", sheet=sheet,
                      xy=[0, 0], footprint="", pins={"1": net}, kind="flag",
                      names={"1": "pwr"}, types={"1": "power_out"},
                      right=[], datasheet="", vmax="", imax="", note="",
                      dnp=False, uuid=uid("powerflag:" + net)))

from bus_tag_reader_revb_drawing import TITLES, LAYOUT, render
SHEETS = {name: (title, []) for name, title in TITLES.items()}
for p in PARTS + FLAGS:
    p["xy"] = [round(float(v) * 2.54, 5) for v in LAYOUT[p["ref"]][:2]]
symbol_def, ground_def, sheet_text = render(globals())


def st_ground_exclusion():
    """One exact KiCad 10 ERC marker, retaining the real ST electrical type.

    KiCad's SCH_MARKER::SerializeToString uses schematic internal units
    (10,000 IU/mm), pin UUIDs, and the specific/main/auxiliary sheet paths.
    The manufacturer explicitly requires an unused ST output to be grounded.
    The only exception is its conflict with the artificial GND source flag.
    """
    controller_path = "/" + ROOT_ID + "/" + uid("sheet:controller")
    flag_path = "/" + ROOT_ID + "/" + uid("sheet:logic-power")
    x, y = LAYOUT["U6"][:2]
    marker = "|".join(("pin_to_pin", str(round((x + 2) * 2.54 * 10000)),
                       str(round((y + 8) * 2.54 * 10000)),
                       uid("U6:pin:5"), uid("#FLG01:pin:1"),
                       controller_path, controller_path, flag_path))
    comment = ("U6.5 ST remains an open-drain output and is intentionally grounded. "
               "TI LM66100 datasheet SLVSEZ8A, Pin Functions, p.3 directs grounding "
               "unused ST. This excludes only its pin conflict with #FLG01 GND; "
               "all pin-to-pin rules remain enabled. "
               "https://www.ti.com/lit/ds/symlink/lm66100.pdf")
    return [marker, comment]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for directory in ("bus-tag-reader.pretty", "spoolwarden.pretty"):
        (OUT / directory).mkdir(exist_ok=True)
    # Local custom footprints are maintained source inputs. They are bundled
    # with this project, so regeneration never depends on the older Rev A CAD.
    for file in ("Fuse_2410_6125.kicad_mod", "L_Bourns_SRN6045_6x6.kicad_mod"):
        footprint = OUT / "bus-tag-reader.pretty" / file
        if not footprint.is_file():
            raise FileNotFoundError(f"Required maintained Rev B footprint: {footprint}")
    for file in ("ESP32-C3_SuperMini_Socket.kicad_mod", "ElectroCookie_Full.kicad_mod"):
        shutil.copyfile(ROOT / "kicad/spoolwarden.pretty" / file, OUT / "spoolwarden.pretty" / file)
    project_file = OUT / (PROJECT + ".kicad_pro")
    project_data = json.loads(project_file.read_text()) if project_file.exists() else {
        "meta": {"filename": project_file.name, "version": 1}}
    # Preserve PCB rules and every unrelated project field. Do not disable a
    # rule or change the ERC pin matrix to hide this documented single case.
    project_data.setdefault("erc", {})["erc_exclusions"] = [st_ground_exclusion()]
    project_file.write_text(json.dumps(project_data, indent=2) + "\n")
    (OUT / "sym-lib-table").write_text('(sym_lib_table (version 7)(lib (name "bus_tag_reader_revb")(type "KiCad")(uri "${KIPRJMOD}/bus_tag_reader_revb.kicad_sym")(options "")(descr "Bus Tag Reader Rev B symbols")))\n')
    libraries = []
    for name in sorted({p["footprint"].split(":")[0] for p in PARTS} | {"spoolwarden"}):
        directory = f"${{KIPRJMOD}}/{name}.pretty" if name in ("spoolwarden", "bus-tag-reader") else f"${{KICAD10_FOOTPRINT_DIR}}/{name}.pretty"
        libraries.append(f'(lib (name {q(name)})(type "KiCad")(uri {q(directory)})(options "")(descr "Rev B footprint dependency"))')
    (OUT / "fp-lib-table").write_text('(fp_lib_table (version 7)' + "".join(libraries) + ')\n')
    (OUT / "bus_tag_reader_revb.kicad_sym").write_text('(kicad_symbol_lib (version 20241209)(generator "kicad_symbol_editor")\n' + "\n".join(symbol_def(p) for p in PARTS + FLAGS) + "\n" + ground_def() + ')\n')
    for sheet in SHEETS:
        (OUT / (sheet + ".kicad_sch")).write_text(sheet_text(sheet))
    manifest = {
        "device": "bus-tag-reader", "revision": "B engineering CAD",
        "project": PROJECT, "root_uuid": ROOT_ID,
        "connector_pin_map_status": "UNVALIDATED",
        "physical_interlock_qualification": "NOT_RUN",
        "bus_pin_nets": {i: f"RAW_BUS_{i}" for i in range(1, 7)},
        "source": "tools/generate_bus_tag_reader_revb.py",
        "electrical_contract": "devices/bus-tag-reader/rev-b-packet/electrical.json",
        "erc_pin_type_translations": TYPE_MAP, "components": PARTS,
        "erc_exclusion": {"ref": "U6", "pin": "5", "net": "GND",
                          "other": "#FLG01.1", "type": "pin_to_pin",
                          "reason": st_ground_exclusion()[1]},
    }
    (OUT / "components.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(f"Generated {len(SHEETS)} Rev B sheets and {len(PARTS)} components in {OUT}")


if __name__ == "__main__":
    main()
