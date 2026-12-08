#!/usr/bin/env python3
"""Build the separate Bus Tag Reader PCB from its reviewed schematic manifest.

Run with KiCad's Python environment: /usr/bin/python3 tools/generate_bus_tag_reader_pcb.py.
The placement source is intentionally separate from the schematic generator.
Routing defaults to the checked-in reviewed Specctra session. Use --unrouted
only when deliberately preparing a new routing candidate.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

import pcbnew as pcb

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "devices/bus-tag-reader/kicad"
BOARD = OUT / "bus-tag-reader.kicad_pcb"
STOCK = Path("/usr/share/kicad/footprints")
NS = uuid.UUID("559db3cc-839f-4c22-aa7d-c51f6a8089f2")

# Millimetres, rotation in KiCad degrees. The MCU antenna projects beyond the
# upper edge, keeping its manufacturer antenna exclusion outside board copper.
PLACEMENT = {
    "J1": (12, 10, 0), "J2": (32, 10, 0),
    "R40": (39, 18, 270), "R41": (35, 18, 270),
    "R42": (43, 18, 270), "R43": (46.2, 9.5, 270),
    "U4": (51, 16, 180), "R20": (57, 19, 0), "C20": (51, 20.5, 0),
    "F1": (28, 20, 180), "D1": (21.8, 20, 0), "D2": (13, 20, 180),
    "R1": (19, 24, 270),
    "U2": (25, 33, 0), "L1": (37.2, 27.5, 0),
    "C1": (16, 30, 90), "C2": (16, 35, 90), "C3": (20.2, 31.7, 90),
    "C4": (31, 34, 0), "C5": (30.4, 32.3, 0),
    "C6": (45, 27.8, 0), "C7": (45, 31.6, 0),
    "R2": (29, 37.5, 90), "R3": (31.3, 36.725, 0),
    "R4": (18.5, 39, 0), "R5": (23, 39, 0),
    "U3": (53, 33, 0), "L2": (61.5, 33, 0),
    "C8": (53, 38.2, 0), "C9": (53, 35.55, 0), "C10": (56.6, 31, 0),
    "C11": (67.3, 31, 0), "C12": (67.3, 35, 0),
    "U1": (85, 3.15, 0), "C22": (74, 5, 90), "C23": (77.3, 3.2, 90),
    "R21": (74, 9, 0), "C21": (76, 12, 0), "SW1": (73, 17, 0),
    "R22": (91, 14.5, 90), "R23": (88, 14.5, 90),
    "R24": (76, 6.5, 90), "SW2": (92, 20, 0),
    "J7": (96.325, 31, 90), "D4": (89, 31, 0), "U5": (84, 31, 0),
    "R30": (93.5, 13.5, 0), "R31": (93.5, 11.5, 0), "C26": (83, 27, 0),
    "R32": (79, 30, 90), "Q2": (81, 35, 0),
    "R33": (88, 38, 0), "R34": (83, 39, 0),
    "R35": (91, 24.5, 0), "R36": (92, 39, 0),
    "J3": (58, 51, 0), "J4": (78, 51, 0), "J5": (67, 62, 0),
    "J6": (45, 61, 0), "Q1": (44, 53, 0), "D3": (51.5, 55.5, 180),
    "R25": (38, 51, 0), "R26": (40, 54, 90),
    "R27": (66, 44, 0), "R28": (66, 46, 0),
    "C24": (59, 46, 0), "C25": (61, 43, 0),
}

# A few dense component groups need deliberate assembly-label positions.
# These only move hidden-from-silk fabrication reference text, never copper.
ASSEMBLY_LABELS = {
    "J1": (15, 2.3), "J2": (35, 2.3), "U1": (85, -6.3),
    "U4": (51, 16), "C20": (53.5, 20.5), "C4": (33.8, 34),
    "C8": (53, 40), "C9": (55.5, 36),
    "C6": (48, 27.8), "C7": (48, 31.6),
    "C11": (70.3, 31), "C12": (70.3, 35),
    "R21": (71.3, 9), "R24": (78.2, 6.5),
    "R30": (96.3, 13.5), "R31": (96.3, 11.5),
    "R27": (69.3, 44), "R28": (69.3, 46),
}


def point(x, y):
    return pcb.VECTOR2I(pcb.FromMM(x), pcb.FromMM(y))


def stable(s):
    return pcb.KIID(str(uuid.uuid5(NS, "pcb:" + s)))


def schematic_data(manifest):
    """Use KiCad's exact no-connect net names and carry symbol fields to PCB.

    The independent circuit checker rejects any schematic/manifest drift before
    the board is generated. Explicit no-connects still have unique KiCad nets;
    dropping those names would make schematic parity report missing pad nets.
    """
    spec = importlib.util.spec_from_file_location(
        "bus_design_check", OUT.parent / "check_design.py"
    )
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    with tempfile.TemporaryDirectory(prefix="bus-reader-netlist-") as temp:
        xml = Path(temp) / "netlist.xml"
        subprocess.run([
            "kicad-cli", "sch", "export", "netlist", "--format", "kicadxml",
            "--output", str(xml), str(OUT / "bus-tag-reader.kicad_sch"),
        ], check=True)
        design = checker.read_design(xml)
    errors = checker.check_design(design, manifest)
    if errors:
        raise ValueError("Schematic verification failed:\n" + "\n".join(errors))
    return design


def save_board(board):
    """Save the explicit prototype stackup (the stackup API is not SWIG-bound)."""
    pcb.SaveBoard(str(BOARD), board)
    s = BOARD.read_text()
    if "(stackup" not in s:
        stack = '''\t\t(stackup
            (layer "F.SilkS" (type "Top Silk Screen"))
            (layer "F.Paste" (type "Top Solder Paste"))
            (layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
            (layer "F.Cu" (type "copper") (thickness 0.07))
            (layer "dielectric 1" (type "prepreg") (thickness 0.19) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
            (layer "In1.Cu" (type "copper") (thickness 0.035))
            (layer "dielectric 2" (type "core") (thickness 0.99) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
            (layer "In2.Cu" (type "copper") (thickness 0.035))
            (layer "dielectric 3" (type "prepreg") (thickness 0.19) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
            (layer "B.Cu" (type "copper") (thickness 0.07))
            (layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
            (layer "B.Paste" (type "Bottom Solder Paste"))
            (layer "B.SilkS" (type "Bottom Silk Screen"))
            (copper_finish "ENIG") (dielectric_constraints no)
            (edge_connector no) (castellated_pads no) (edge_plating no)
        )
'''
        s = s.replace("\t(setup\n", "\t(setup\n" + stack, 1)
        BOARD.write_text(s)


def text(board, value, x, y, size=1, layer=pcb.F_SilkS):
    t = pcb.PCB_TEXT(board)
    t.SetText(value)
    t.SetPosition(point(x, y))
    t.SetTextSize(point(size, size))
    t.SetTextThickness(pcb.FromMM(0.15))
    t.SetLayer(layer)
    t.SetUuid(stable("text:" + value))
    board.Add(t)


def plane(board, net, layer, polygon=None):
    z = pcb.ZONE(board)
    z.SetNet(board.FindNet(net))
    z.SetLayer(layer)
    z.SetLocalClearance(pcb.FromMM(0.25))
    z.SetThermalReliefGap(pcb.FromMM(0.25))
    z.SetThermalReliefSpokeWidth(pcb.FromMM(0.3))
    z.SetPadConnection(pcb.ZONE_CONNECTION_FULL)
    z.SetMinThickness(pcb.FromMM(0.25))
    z.SetUuid(stable("plane:" + net + ":" + str(layer)))
    p = z.Outline()
    p.NewOutline()
    for x, y in polygon or [(0.5, 0.5), (99.5, 0.5), (99.5, 69.5), (0.5, 69.5)]:
        p.Append(pcb.FromMM(x), pcb.FromMM(y))
    board.Add(z)


def bus_power_routes(board):
    """Keep high-current through paths on outer copper, without neck-downs.

    Supply uses 1.5 mm top copper. Return uses a 1 mm bottom trace reinforced
    by a wide local return pour, leaving room for the connector's 3 mm NPTH.
    The 0.5 mm spurs feed only the separately fused local electronics.
    """
    def route(net, layer, width, pts):
        for a, b in zip(pts, pts[1:]):
            t = pcb.PCB_TRACK(board)
            t.SetStart(point(*a))
            t.SetEnd(point(*b))
            t.SetWidth(pcb.FromMM(width))
            t.SetLayer(layer)
            t.SetNet(board.FindNet(net))
            t.SetLocked(True)
            board.Add(t)
    route("RAW_BUS_3", pcb.F_Cu, 1.5, [(18,10), (18,2), (38,2), (38,10)])
    route("RAW_BUS_2", pcb.B_Cu, 1.0, [(15,10), (15,8.2), (35,8.2), (35,10)])
    route("RAW_BUS_3", pcb.F_Cu, 0.5,
          [(38,10), (40.5,10), (40.5,15.0375), (39,16.5375)])
    route("RAW_BUS_2", pcb.F_Cu, 0.5,
          [(35,10), (36.5,11.5), (36.5,15.0375), (35,16.5375)])


def build(session=None):
    manifest = json.loads((OUT / "components.json").read_text())
    design = schematic_data(manifest)
    board = pcb.BOARD()
    board.SetFileName(str(BOARD))
    board.SetCopperLayerCount(4)
    board.SetLayerType(pcb.In1_Cu, pcb.LT_POWER)
    board.SetLayerType(pcb.In2_Cu, pcb.LT_POWER)
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(pcb.FromMM(1.6))
    title = pcb.TITLE_BLOCK()
    title.SetTitle("Spoolwarden Bus Tag Reader")
    title.SetRevision("A - prototype")
    title.SetDate("2026-12-07")
    title.SetComment(0, "Bus-powered; passive six-wire passthrough; RX only")
    title.SetComment(1, "R40-R43: fit only after cable and polarity qualification")
    board.SetTitleBlock(title)
    nets = sorted(design["nets"])
    for n in nets:
        board.Add(pcb.NETINFO_ITEM(board, n))
    parts = {}
    for c in manifest["components"]:
        ref = c["ref"]
        if ref not in PLACEMENT:
            raise ValueError(f"Missing deliberate placement for {ref}")
        lib, name = c["footprint"].split(":", 1)
        path = OUT / (lib + ".pretty") if lib == "bus-tag-reader" else STOCK / (lib + ".pretty")
        fp = pcb.FootprintLoad(str(path), name)
        if fp is None:
            raise ValueError(f"Cannot load {c['footprint']}")
        fp.SetFPID(pcb.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue(c["value"])
        fp.SetUuid(stable("footprint:" + ref))
        kp = pcb.KIID_PATH()
        kp.push_back(pcb.KIID(manifest["root_uuid"]))
        if c["sheet"] != "bus-tag-reader":
            kp.push_back(pcb.KIID(str(uuid.uuid5(NS, "sheet:" + c["sheet"]))))
        kp.push_back(pcb.KIID(c["uuid"]))
        fp.SetPath(kp)
        x, y, angle = PLACEMENT[ref]
        fp.SetPosition(point(x, y))
        fp.SetOrientationDegrees(angle)
        for name, value in design["components"][ref]["fields"].items():
            if name == "Footprint":
                continue  # The library ID above supplies this reserved field.
            fp.SetField(name, value)
            field = fp.GetField(name)
            field.SetVisible(False)
            field.SetLayer(pcb.F_Fab)
        if c.get("dnp"):
            fp.SetAttributes(fp.GetAttributes() | pcb.FP_DNP)
        fp.Reference().SetLayer(pcb.F_Fab)
        fp.Reference().SetTextSize(point(0.75, 0.75))
        fp.Reference().SetTextThickness(pcb.FromMM(0.12))
        fp.Value().SetVisible(False)
        # Use one reference per part on the assembly drawing. Stock libraries
        # also carry a central ${REFERENCE} graphic, which otherwise duplicates
        # the actual reference field after that field is moved onto F.Fab.
        for item in list(fp.GraphicalItems()):
            if isinstance(item, pcb.PCB_TEXT) and "${REFERENCE}" in item.GetText():
                fp.Remove(item)
        if ref in ASSEMBLY_LABELS:
            fp.Reference().SetPosition(point(*ASSEMBLY_LABELS[ref]))
            fp.Reference().SetTextAngle(pcb.EDA_ANGLE(0, pcb.DEGREES_T))
        found = set()
        for pad in fp.Pads():
            num = pad.GetNumber()
            if not num:
                continue
            if num not in c["pins"]:
                raise ValueError(f"Unexpected physical pad {ref}.{num}")
            found.add(num)
            pad.SetNet(board.FindNet(design["pins"][(ref, num)]))
        missing = set(c["pins"]) - found
        if missing:
            raise ValueError(f"Schematic pads without footprint pads on {ref}: {missing}")
        board.Add(fp)
        parts[ref] = fp
    # Mechanically separate enclosure: four M3 holes, no old case-fit claim.
    for i, (x, y) in enumerate([(4, 4), (96, 4), (4, 66), (96, 66)], 1):
        fp = pcb.FootprintLoad(str(STOCK / "MountingHole.pretty"), "MountingHole_3.2mm_M3")
        fp.SetReference("H" + str(i))
        fp.SetAttributes(pcb.FP_BOARD_ONLY | pcb.FP_EXCLUDE_FROM_BOM | pcb.FP_EXCLUDE_FROM_POS_FILES)
        fp.SetPosition(point(x, y))
        fp.Reference().SetLayer(pcb.F_Fab)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.SetUuid(stable("mount:" + str(i)))
        board.Add(fp)
    corners = [(0, 0), (100, 0), (100, 70), (0, 70)]
    for i, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
        s = pcb.PCB_SHAPE(board)
        s.SetShape(pcb.SHAPE_T_SEGMENT)
        s.SetStart(point(*a))
        s.SetEnd(point(*b))
        s.SetLayer(pcb.Edge_Cuts)
        s.SetWidth(pcb.FromMM(0.05))
        s.SetUuid(stable("edge:" + str(i)))
        board.Add(s)
    text(board, "BUS TAG READER / REV A", 24, 47, 1.15)
    text(board, "PROTOTYPE - QUALIFY TAPS", 24, 50, 0.85)
    text(board, "J1 / BUS", 15, 15.5, 0.8)
    text(board, "J2 / BUS", 35, 14.6, 0.8)
    text(board, "SERVICE USB / BUS POWER REQUIRED", 77, 42.5, 0.7)
    text(board, "PN532", 62, 56, 0.9)
    text(board, "OLED", 82, 56, 0.9)
    text(board, "ENCODER", 72, 67.5, 0.9)
    text(board, "BUZZER", 46, 66.5, 0.9)
    text(board, "24V NOMINAL / RX ONLY", 24, 54, 0.85)
    # In1 is the continuous signal-return plane. In2 is the regulated 3.3 V
    # distribution plane. Both honor the official antenna footprint keepout.
    plane(board, "GND", pcb.In1_Cu)
    plane(board, "3V3", pcb.In2_Cu)
    plane(board, "RAW_BUS_2", pcb.B_Cu, [(10,1), (42,1), (42,9), (10,9)])
    # Local converter loops are hand-routed before any general signal routing.
    helper = ROOT / "tools/bus_tag_reader_power_routes.py"
    if helper.exists():
        spec = importlib.util.spec_from_file_location("bus_power_routes", helper)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.add_power_routes(board)
    bus_power_routes(board)
    board.BuildConnectivity()
    pcb.ZONE_FILLER(board).Fill(board.Zones())
    save_board(board)
    board = pcb.LoadBoard(str(BOARD))
    board.SynchronizeNetsAndNetClasses(False)
    if session:
        if not pcb.ImportSpecctraSES(board, str(session)):
            raise RuntimeError("Specctra session import failed")
        board.BuildConnectivity()
        pcb.ZONE_FILLER(board).Fill(board.Zones())
        save_board(board)
    else:
        # A fresh KiCad settings manager loads the saved project's net classes.
        subprocess.run([sys.executable, __file__, "--export-only"], check=True)
    print(f"Wrote {BOARD}: {len(parts)} parts, {len(nets)} nets, 100 x 70 mm")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    routing = ap.add_mutually_exclusive_group()
    routing.add_argument("--session", type=Path,
                         default=OUT / "routing/bus-tag-reader.ses")
    routing.add_argument("--unrouted", action="store_true")
    ap.add_argument("--export-only", action="store_true")
    args = ap.parse_args()
    if args.export_only:
        b = pcb.LoadBoard(str(BOARD))
        b.SynchronizeNetsAndNetClasses(False)
        dsn = OUT / "bus-tag-reader.dsn"
        if not pcb.ExportSpecctraDSN(b, str(dsn)):
            raise RuntimeError("DSN export failed")
        source = dsn.read_text().splitlines(keepends=True)
        source[0] = '(pcb "bus-tag-reader"\n'
        dsn.write_text("".join(source))
    else:
        build(None if args.unrouted else args.session)
