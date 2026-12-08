#!/usr/bin/env python3
"""Package actual Rev B board, schematic, mechanical CAD and their dependencies.

Run after export_bus_tag_reader_revb.py and build_bus_tag_reader_packet.py.
The repository-relative layout is preserved so supplied generators/checks work
after extraction. The old Rev A schematic and PCB are deliberately not included.
"""

import argparse
import hashlib
import json
from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parents[1]
DEVICE = ROOT / "devices/bus-tag-reader"
PACKET = DEVICE / "rev-b-packet"
CAD = DEVICE / "kicad-rev-b"
OUTPUT = DEVICE / "bus-tag-reader-rev-b-hardware.zip"
PREFIX = "bus-tag-reader-rev-b-hardware/"


def included(path):
    return (path.is_file() and not any(part in ("__pycache__", ".git") or part.endswith("-backups") for part in path.parts)
            and not path.name.startswith(("_autosave", "~"))
            and path.suffix not in (".pyc", ".kicad_prl", ".zip", ".tmp", ".lck"))


def collect():
    required = [CAD / "bus-tag-reader-rev-b.kicad_pro", CAD / "bus-tag-reader-rev-b.kicad_sch",
                CAD / "bus-tag-reader-rev-b.kicad_pcb", CAD / "fp-lib-table", CAD / "sym-lib-table",
                PACKET / "board-design/images/bus-tag-reader-rev-b-schematic.pdf",
                PACKET / "board-design/images/pcb-top-copper.svg",
                PACKET / "board-design/reports/cad-status.json", PACKET / "bom.csv",
                PACKET / "bus-tag-reader-rev-b-packet.pdf", PACKET / "board-design/README.md",
                PACKET / "orchestrator-handoff.md", PACKET / "final-user-tests.md"]
    for file in required:
        if not file.is_file():
            raise ValueError(f"Required hardware deliverable is missing: {file.relative_to(ROOT)}")
    status = json.loads((PACKET / "board-design/reports/cad-status.json").read_text())
    for name in ("netlist_contract_check", "erc_unexcluded", "drc_and_schematic_parity", "board_contract_check", "paste_dnp_check"):
        if status.get(name) != "PASS":
            raise ValueError(f"Actual CAD verification is not complete: {name}")
    for relative, expected in status["input_sha256"].items():
        if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
            raise ValueError(f"CAD verification is stale: {relative}")
    mech = PACKET / "board-design/mechanical"
    checks = json.loads((mech / "cad-checks.json").read_text())
    if not checks.get("input_sha256"):
        raise ValueError("Mechanical CAD source hashes are missing")
    for relative, expected in checks["input_sha256"].items():
        if hashlib.sha256((mech / relative).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Mechanical CAD verification is stale: {relative}")
    sources = [p for directory in (CAD, PACKET) for p in directory.rglob("*") if included(p)]
    sources += list((ROOT / "tools").glob("*bus_tag_reader*revb*.py"))
    sources += [ROOT / "tools/build_bus_tag_reader_packet.py", Path(__file__).resolve(),
                ROOT / "tools/check_bus_tag_reader_packet.py", ROOT / "tools/check_owner_data.py",
                ROOT / "tests/test_bus_tag_reader_packet.py", ROOT / "kicad/spoolwarden.kicad_sym",
                ROOT / "kicad/spoolwarden.pretty/ESP32-C3_SuperMini_Socket.kicad_mod",
                ROOT / "kicad/spoolwarden.pretty/ElectroCookie_Full.kicad_mod",
                ROOT / "standard.md", ROOT / "LICENSE", ROOT / ".gitattributes"]
    for path in sources:
        if not path.is_file():
            raise ValueError(f"Missing portable source dependency: {path}")
    return {str(path.relative_to(ROOT)).replace("\\", "/"): path.read_bytes() for path in sorted(set(sources))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the checked-in ZIP without rewriting it")
    args = parser.parse_args()
    files = collect()
    mechanical = [name for name in files if "/board-design/mechanical/" in name]
    if not any(name.endswith((".py", ".scad", ".FCStd")) for name in mechanical):
        raise ValueError("Missing editable mechanical CAD source")
    if not any(name.endswith((".step", ".stp")) for name in mechanical):
        raise ValueError("Missing mechanical STEP exchange geometry")
    if not any("fabrication-candidate/" in name and name.endswith(".drl") for name in files):
        raise ValueError("Missing generated drill files")
    start = """# Bus Tag Reader Rev B - complete hardware design bundle

Open **[the KiCad project](devices/bus-tag-reader/kicad-rev-b/bus-tag-reader-rev-b.kicad_pro)** in KiCad 10.

This archive contains the actual socketed-C3 Rev B schematic and PCB. The
superseded integrated-module Rev A board is not included.

## Contents

- [Editable schematic](devices/bus-tag-reader/kicad-rev-b/bus-tag-reader-rev-b.kicad_sch)
- [Editable PCB](devices/bus-tag-reader/kicad-rev-b/bus-tag-reader-rev-b.kicad_pcb)
- [Project notes and libraries](devices/bus-tag-reader/kicad-rev-b/README.md)
- [Schematic PDF](devices/bus-tag-reader/rev-b-packet/board-design/images/bus-tag-reader-rev-b-schematic.pdf)
- [Board views and board-only STEP](devices/bus-tag-reader/rev-b-packet/board-design/images/)
- [Editable guard/retainer CAD and exchange files](devices/bus-tag-reader/rev-b-packet/board-design/mechanical/)
- [Gerber/drill/position fabrication candidate](devices/bus-tag-reader/rev-b-packet/board-design/fabrication-candidate/)
- [Full replacement BOM](devices/bus-tag-reader/rev-b-packet/bom.csv)
- [Digital verification records](devices/bus-tag-reader/rev-b-packet/board-design/reports/)
- [Design packet and handoff](devices/bus-tag-reader/rev-b-packet/README.md)

## Status

These are engineering prototype design files. The included actual CAD passed
the recorded netlist, ERC, DRC/parity and board-contract checks. The ERC record
includes a narrowly documented manufacturer-directed unused ST-to-GND case.
Physical cable compatibility, socket/module fit, the mechanical exclusion and
electrical/thermal behavior remain unqualified. Candidate Gerbers are not a
manufacturing release or an instruction to order boards.

The two source inputs are mutually exclusive. Do not defeat the captive guard
or treat an ideal diode as USB-host isolation. The default local bus links stay
DNP until the final qualification procedure allows population.

## Reproduction

The repository-relative folders are preserved. Use the commands and dependencies
in the project README and handoff. KiCad 10 supplies its standard symbol,
footprint and 3D-model libraries; custom libraries are included locally. SHA256SUMS.json
records every packaged source/output file. Rebuilding a schematic or board
invalidates its prior export hashes and requires its digital checks again.

All tests requiring user participation are **USER_FINAL / NOT_RUN / QUEUED_FOR_FINAL**
until performed after the complete authorized implementation and available AI
verification. The implementing orchestrator must maintain the ledger at
`C:\\coding\\ledgers\\spoolwarden-bus-tag-reader-implementation-ledger.md`.
The canonical plan root is
`C:\\CODING\\.claude\\scratch\\plans\\spoolwarden-bus-tag-reader-rev-b\\`.
Those Windows locations were inaccessible during this work; the included ledger
and packet are transferable, unsynchronized copies, not proof of a Windows save.

GPL-3.0-only applies as described by LICENSE. Third-party library/model notices
and source provenance remain applicable. No physical qualification is implied
by the presence of a STEP or STL file.
"""
    files["START-HERE.md"] = start.encode()
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())}
    files["SHA256SUMS.json"] = (json.dumps(hashes, indent=2) + "\n").encode()
    if not args.check:
        with zipfile.ZipFile(OUTPUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for name, data in sorted(files.items()):
                info = zipfile.ZipInfo(PREFIX + name, (2026, 12, 8, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o644 << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info, data)
    with zipfile.ZipFile(OUTPUT) as archive:
        if archive.testzip() is not None:
            raise ValueError("ZIP CRC verification failed")
        if set(archive.namelist()) != {PREFIX + name for name in files}:
            raise ValueError("ZIP member set differs from the complete hardware source/output set")
        for name, data in files.items():
            if archive.read(PREFIX + name) != data:
                raise ValueError(f"ZIP file is stale or differs from its source: {name}")
        for name, digest in hashes.items():
            if hashlib.sha256(archive.read(PREFIX + name)).hexdigest() != digest:
                raise ValueError(f"ZIP content parity failed: {name}")
    verb = "Verified" if args.check else "Wrote"
    print(f"{verb} {OUTPUT}: {len(files)} files; actual KiCad project, mechanical CAD, sources and verified export hashes")


if __name__ == "__main__":
    main()
