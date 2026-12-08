#!/usr/bin/env python3
"""Verify Rev B CAD and export review and unreleased fabrication-candidate files.

Run after schematic and board generation. Digital CAD checks do not establish
physical connector compatibility, interlock performance or a current rating.
"""

import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
DEVICE = ROOT / "devices/bus-tag-reader"
CAD = DEVICE / "kicad-rev-b"
ART = DEVICE / "rev-b-packet/board-design"
BOARD = CAD / "bus-tag-reader-rev-b.kicad_pcb"
SCH = CAD / "bus-tag-reader-rev-b.kicad_sch"


def run(*args, log=None):
    result = subprocess.run(list(map(str, args)), text=True, capture_output=True)
    if log:
        Path(log).write_text(result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError(f"Command failed ({result.returncode}): {' '.join(map(str, args))}\n{result.stdout}\n{result.stderr}")
    return result.stdout.strip()


def export_assembly_paste(fab, evidence):
    """Omit DNP stencil openings using a temporary pad-layer variant only.

    KiCad's Gerber exporter includes DNP pads by default. Preserve the native
    board/copper and the complete nine-layer job file; replace only the two
    paste outputs with files from this explicit assembly variant.
    """
    with tempfile.TemporaryDirectory(prefix="bus-revb-paste-") as temp:
        temp = Path(temp)
        variant = temp / BOARD.name
        script = """import pcbnew as p, sys
b=p.LoadBoard(sys.argv[1])
for f in b.GetFootprints():
    if f.GetAttributes() & p.FP_DNP:
        for pad in f.Pads():
            layers=pad.GetLayerSet()
            layers.RemoveLayer(p.F_Paste)
            layers.RemoveLayer(p.B_Paste)
            pad.SetLayerSet(layers)
p.SaveBoard(sys.argv[2], b)
"""
        run("/usr/bin/python3", "-c", script, BOARD, variant)
        run("kicad-cli", "pcb", "export", "gerbers", "--layers", "F.Paste,B.Paste",
            "--output", str(temp) + "/", variant)
        for suffix in ("-F_Paste.gtp", "-B_Paste.gbp"):
            name = BOARD.stem + suffix
            shutil.copyfile(temp / name, fab / name)
    contract = json.loads((DEVICE / "rev-b-packet/electrical.json").read_text())
    omitted = {part["ref"] for part in contract["components"] if part["dnp"]}
    found = set()
    for path in fab.glob("*-?_Paste.g?p"):
        found.update(re.findall(r"%TO\.C,([^*]+)\*%", path.read_text()))
    if not found or found & omitted:
        raise ValueError(f"DNP paste variant failed: present DNP refs {sorted(found & omitted)}; total refs {len(found)}")
    result = {"status": "PASS", "variant": "DNP pads excluded from F.Paste and B.Paste only",
              "dnp_refs_without_paste": sorted(omitted), "paste_component_refs": sorted(found),
              "native_board_and_copper_unchanged": True}
    (evidence / "paste-dnp-check.json").write_text(json.dumps(result, indent=2) + "\n")


def main():
    if not BOARD.is_file() or not SCH.is_file():
        raise SystemExit("Generate the actual Rev B schematic and PCB first")
    review, fab, evidence = (ART / name for name in ("images", "fabrication-candidate", "reports"))
    for path in (review, fab, evidence):
        path.mkdir(parents=True, exist_ok=True)
    run(sys.executable, ROOT / "tools/check_bus_tag_reader_revb.py", "--self-test",
        log=evidence / "schematic-netlist-check.txt")
    run("kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "--output",
        evidence / "schematic-netlist.xml", SCH)
    run("kicad-cli", "sch", "erc", "--format", "json", "--severity-error", "--severity-warning",
        "--exit-code-violations", "--output", evidence / "schematic-erc.json", SCH,
        log=evidence / "erc-command.txt")
    run("kicad-cli", "sch", "erc", "--format", "json", "--severity-all",
        "--output", evidence / "schematic-erc-all.json", SCH)
    run("kicad-cli", "pcb", "drc", "--format", "json", "--schematic-parity",
        "--exit-code-violations", "--output", evidence / "drc.json", BOARD,
        log=evidence / "drc-command.txt")
    run("/usr/bin/python3", ROOT / "tools/check_bus_tag_reader_revb_pcb.py", "--self-test",
        log=evidence / "board-contract-check.txt")
    run("kicad-cli", "sch", "export", "pdf", "--output", review / "bus-tag-reader-rev-b-schematic.pdf", SCH)
    for name, layers, extra in [
        ("pcb-top-copper", "F.Cu,F.SilkS,Edge.Cuts", []),
        ("pcb-bottom-copper", "B.Cu,Edge.Cuts", []),
        ("pcb-assembly", "F.Fab,Edge.Cuts", ["--black-and-white", "--crossout-DNP-footprints-on-fab-layers"]),
    ]:
        target = review / f"{name}.svg"
        run("kicad-cli", "pcb", "export", "svg", "--mode-single", "--fit-page-to-board",
            "--exclude-drawing-sheet", "--layers", layers, *extra, "--output", target, BOARD)
        text = target.read_text().replace("#F2EDA1", "#52525B")
        target.write_text("\n".join(line.rstrip() for line in text.splitlines()) + "\n")
    run("inkscape", review / "pcb-top-copper.svg", "--export-type=png", "--export-width=1500",
        f"--export-filename={review / 'pcb-top-copper.png'}")
    run("kicad-cli", "pcb", "render", "--width", "1600", "--height", "1100",
        "--background", "opaque", "--side", "top", "--quality", "high",
        "--output", review / "pcb-3d.png", BOARD, log=evidence / "render-command.txt")
    run("kicad-cli", "pcb", "export", "gerbers", "--layers",
        "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts",
        "--output", str(fab) + "/", BOARD)
    export_assembly_paste(fab, evidence)
    run("kicad-cli", "pcb", "export", "drill", "--format", "excellon",
        "--excellon-separate-th", "--excellon-units", "mm", "--generate-map",
        "--generate-report", "--map-format", "pdf", "--output", str(fab) + "/", BOARD)
    run("kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm",
        "--side", "both", "--exclude-dnp", "--output", fab / "positions-populated.csv", BOARD)
    run("kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm",
        "--side", "both", "--smd-only", "--exclude-dnp", "--output", fab / "positions-smd-populated.csv", BOARD)
    run("kicad-cli", "pcb", "export", "step", "--force", "--board-only",
        "--output", review / "bus-tag-reader-rev-b-board.step", BOARD,
        log=evidence / "step-command.txt")
    shutil.copyfile(DEVICE / "rev-b-packet/bom.csv", fab / "bom.csv")
    (fab / "README.md").write_text(
        "# Rev B fabrication candidate - not released\n\n"
        "These files are generated from the included Rev B KiCad project after its digital checks. "
        "They are engineering prototype inputs, not an instruction to place an order. "
        "Module/socket geometry, cable mating and mapping, mechanical exclusion, current/thermal "
        "behavior and the remaining final qualification cases are unverified.\n\n"
        "Target: 89 x 52 mm; two copper layers; 1.6 mm nominal finished thickness; "
        "2 oz outer copper. Confirm fabricator tolerances, the final stackup, actual selected "
        "parts and the permitted assembly process before release. R27/R28/R40-R43 remain DNP. "
        "The fuse's specified assembly-temperature limits require a compatible process. "
        "Position files contain only fitted references; the SMD file additionally omits "
        "through-hole parts. U1 procurement is one module plus two sockets, not a bare IC. "
        "The two paste Gerbers are an explicit DNP-excluded assembly variant, exported "
        "from a temporary copy with paste layers removed only from omitted-part pads. "
        "The native PCB and copper Gerbers retain those pads. The paste-DNP report "
        "confirms all six omitted references have no stencil openings.\n\n"
        "The board-only STEP intentionally omits unqualified module and connector body geometry. "
        "Review the separate parameterized mechanical assembly and its assumptions before treating "
        "any solid model as a fit reference.\n")
    # Git stores these text formats with LF. Normalize before hashing and
    # packaging so a fresh checkout and the delivered ZIP contain identical
    # fabrication files even if a CLI emitted CRLF.
    for path in fab.iterdir():
        if path.is_file() and path.suffix != ".pdf":
            data = path.read_bytes()
            if b"\0" not in data:
                path.write_bytes(data.replace(b"\r\n", b"\n"))
    version = run("kicad-cli", "version")
    inputs = [p for p in CAD.rglob("*") if p.is_file() and
              (p.suffix in (".kicad_pcb", ".kicad_pro", ".kicad_sch", ".kicad_sym", ".kicad_mod", ".ses")
               or p.name in ("fp-lib-table", "sym-lib-table", "components.json", "board-rules.json", "placement-assumptions.json"))]
    inputs += [DEVICE / f"rev-b-packet/{name}" for name in ("electrical.json", "mechanical.json", "bom.csv")]
    inputs = sorted(inputs)
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    status = {"scope": "actual Rev B CAD digital checks and exports", "kicad_version": version,
              "netlist_contract_check": "PASS", "erc_unexcluded": "PASS", "drc_and_schematic_parity": "PASS",
              "board_contract_check": "PASS", "paste_dnp_check": "PASS", "fabrication_release": False,
              "physical_qualification": "NOT_RUN", "user_testing_phase": "USER_FINAL / QUEUED_FOR_FINAL",
              "input_sha256": hashes,
              "erc_exclusion_record": "schematic-erc-all.json; inspect documented U6 ST-to-GND case"}
    (evidence / "cad-status.json").write_text(json.dumps(status, indent=2) + "\n")
    print(f"Verified Rev B CAD and exported review/fabrication-candidate files to {ART}")


if __name__ == "__main__":
    main()
