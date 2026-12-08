#!/usr/bin/env python3
"""Check actual Rev B PCB geometry, pin nets, DNP flags and wide bus trunks.

Requires KiCad's pcbnew Python environment. This complements DRC and netlist
parity; it does not certify a 5 A rating or the mechanical interlock.
"""

import argparse
from collections import defaultdict, deque
import json
import math
from pathlib import Path
import sys

import pcbnew as pcb
from check_bus_tag_reader_packet import read_sexpr, children, child


ROOT = Path(__file__).resolve().parents[1]
DEVICE = ROOT / "devices/bus-tag-reader"
DEFAULT_BOARD = DEVICE / "kicad-rev-b/bus-tag-reader-rev-b.kicad_pcb"


def mm_point(value):
    return tuple(round(pcb.ToMM(v), 5) for v in (value.x, value.y))


def wide_path(board, number, net, layer, minimum):
    def pad_for(ref):
        result = [p for f in board.GetFootprints() if f.GetReference() == ref
                  for p in f.Pads() if p.GetNumber() == number]
        if len(result) != 1 or result[0].GetNetname().lstrip("/") != net:
            raise ValueError(f"{ref}.{number}: expected one pad on {net}")
        return result[0]
    start, finish = pad_for("J1"), pad_for("J2")
    graph = defaultdict(list)
    for track in board.GetTracks():
        if (isinstance(track, pcb.PCB_VIA) or track.GetLayer() != layer
                or track.GetNetCode() != start.GetNetCode() or not track.IsLocked()
                or track.GetWidth() < pcb.FromMM(minimum)):
            continue
        a, b = track.GetStart(), track.GetEnd()
        a, b = (a.x, a.y), (b.x, b.y)
        graph[a].append((b, track)); graph[b].append((a, track))
    previous = {p: None for p in graph if start.HitTest(pcb.VECTOR2I(*p))}
    queue = deque(previous)
    while queue:
        p = queue.popleft()
        if finish.HitTest(pcb.VECTOR2I(*p)):
            result = []
            while previous[p] is not None:
                p, track = previous[p]
                result.append(track)
            if result:
                return result
        for q, track in graph[p]:
            if q not in previous:
                previous[q] = p, track
                queue.append(q)
    raise ValueError(f"{net}: no locked {minimum:g} mm same-layer path without vias")


def check(board, source):
    contract = json.loads((DEVICE / "rev-b-packet/electrical.json").read_text())
    mechanical = json.loads((DEVICE / "rev-b-packet/mechanical.json").read_text())
    parts = {p["ref"]: p for p in contract["components"]}
    footprints = {f.GetReference(): f for f in board.GetFootprints()}
    errors = []

    def need(ok, text):
        if not ok:
            errors.append(text)

    need(board.GetCopperLayerCount() == 2, "board must have two copper layers")
    need(abs(pcb.ToMM(board.GetDesignSettings().GetBoardThickness()) - 1.6) < .00001,
         "board thickness target must be 1.6 mm")
    need(set(footprints) == set(parts) | {f"H{i}" for i in range(1, 7)},
         "PCB references must be the 60 circuit parts and six mounting holes")
    for ref, item in parts.items():
        if ref not in footprints:
            continue
        f = footprints[ref]
        need(f.GetValue() == item["value"], f"{ref}: value differs")
        need(str(f.GetFPID().GetLibNickname()) + ":" + str(f.GetFPID().GetLibItemName()) == item["footprint"],
             f"{ref}: footprint differs")
        need(bool(f.GetAttributes() & pcb.FP_DNP) == item["dnp"], f"{ref}: DNP status differs")
        pads = [p for p in f.Pads() if p.GetNumber()]
        need({p.GetNumber() for p in pads} == set(item["pins"]), f"{ref}: physical pin set differs")
        for p in pads:
            expected = item["pins"].get(p.GetNumber())
            found = p.GetNetname().lstrip("/")
            need(found == expected if expected is not None else found.startswith("unconnected-"),
                 f"{ref}.{p.GetNumber()}: PCB net differs from circuit contract")
    edges = [s for s in board.GetDrawings() if isinstance(s, pcb.PCB_SHAPE) and s.GetLayer() == pcb.Edge_Cuts]
    endpoints = {mm_point(p) for s in edges for p in (s.GetStart(), s.GetEnd())}
    need(len(edges) == 4 and endpoints == {(0, 0), (89, 0), (89, 52), (0, 52)},
         "actual Edge.Cuts must be the 89 x 52 mm rectangle")
    for hole in mechanical["board"]["mounting_holes"]:
        f = footprints.get(hole["id"])
        if f is None:
            continue
        need(mm_point(f.GetPosition()) == (hole["x"], hole["y"]), f"{hole['id']}: mounting position differs")
        pads = list(f.Pads())
        need(len(pads) == 1 and pads[0].GetAttribute() == pcb.PAD_ATTRIB_NPTH,
             f"{hole['id']}: expected one non-plated mounting hole")
        if len(pads) == 1:
            need(mm_point(pads[0].GetDrillSize()) == (hole["drill"], hole["drill"]),
                 f"{hole['id']}: drill diameter differs")
    tree = read_sexpr(source)
    zones = children(tree, "zone")
    project = json.loads(source.with_suffix(".kicad_pro").read_text())
    rules = project["board"]["design_settings"]
    hole_clearance = rules["rules"]["min_hole_clearance"]
    need(hole_clearance >= .15, "drill-to-copper clearance must be at least 0.15 mm")
    need(not rules.get("drc_exclusions"), "board DRC must not contain excluded violations")
    need(not rules.get("rule_severities"), "board DRC must not suppress rule severities")
    for hole in mechanical["board"]["mounting_holes"]:
        found_layers = set()
        for z in zones:
            names = children(z, "name")
            if not names or names[0][1] != hole["id"] + " copper exclusion":
                continue
            found_layers.add(child(z, "layer")[1])
            policy = child(z, "keepout")
            for kind in ("tracks", "vias", "pads", "copperpour"):
                need(child(policy, kind)[1] == "not_allowed", f"{hole['id']}: {kind} must be excluded")
            contours = []
            for polygon in children(z, "polygon"):
                coords = [(float(p[1]), float(p[2])) for p in children(child(polygon, "pts"), "xy")]
                contours.append([math.hypot(x - hole["x"], y - hole["y"]) for x, y in coords])
            need(len(contours) == 2, f"{hole['id']}: expected an annular rule with one drill cutout")
            if len(contours) == 2:
                outer, inner = sorted(contours, key=lambda r: max(r), reverse=True)
                need(len(outer) >= 36 and all(abs(r - hole["copper_keepout_radius"]) < .01 for r in outer),
                     f"{hole['id']}: copper exclusion radius/centre differs")
                drill_radius = hole["drill"] / 2
                need(len(inner) >= 36 and all(drill_radius <= r <= drill_radius + .025 for r in inner),
                     f"{hole['id']}: rule cutout must admit only the mechanical drill")
                need(max(inner) < drill_radius + hole_clearance,
                     f"{hole['id']}: cutout exceeds enforced drill-to-copper exclusion")
        need(found_layers == {"F.Cu", "B.Cu"}, f"{hole['id']}: copper exclusion missing on a layer")
        loaded_zones = [z for z in board.Zones() if z.GetZoneName() == hole["id"] + " copper exclusion"]
        need(len(loaded_zones) == 2 and all(z.Outline().OutlineCount() == 1 and z.Outline().HoleCount(0) == 1
                                          for z in loaded_zones),
             f"{hole['id']}: KiCad must load a true annulus on each layer")
    setup = child(tree, "setup")
    stack = child(setup, "stackup")
    layers = {layer[1]: layer for layer in children(stack, "layer")}
    for name in ("F.Cu", "B.Cu"):
        need(abs(float(child(layers[name], "thickness")[1]) - .07) < .00001,
             f"{name}: copper thickness target must be 0.07 mm")
    u1 = footprints.get("U1")
    if u1:
        need(mm_point(u1.GetPosition()) == (36.88, 2.37) and abs(u1.GetOrientationDegrees()) < .001,
             "U1: candidate position/orientation differs from documented USB-edge layout")
        antenna = [z for z in u1.Zones() if z.GetIsRuleArea()]
        need(bool(antenna), "U1: module antenna keepout was removed")
        need(all(z.GetDoNotAllowTracks() and z.GetDoNotAllowVias() and z.GetDoNotAllowZoneFills() for z in antenna),
             "U1: antenna copper exclusion was relaxed")
    paths = []
    for number, net in [("3", "RAW_BUS_3"), ("2", "RAW_BUS_2")]:
        for layer in (pcb.F_Cu, pcb.B_Cu):
            spec = (number, net, layer, 1.5)
            try:
                route = wide_path(board, *spec)
            except ValueError:
                continue
            paths.append((spec, route))
            break
        else:
            errors.append(f"{net}: no locked 1.5 mm same-layer path without vias on either outer layer")
    if errors:
        raise ValueError("\n".join(errors))
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board", type=Path, default=DEFAULT_BOARD)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    try:
        board = pcb.LoadBoard(str(args.board))
        paths = check(board, args.board)
        if args.self_test:
            for spec, route in paths:
                rejected = False
                for track in route:
                    width = track.GetWidth()
                    track.SetWidth(pcb.FromMM(.15))
                    try:
                        wide_path(board, *spec)
                    except ValueError:
                        rejected = True
                    finally:
                        track.SetWidth(width)
                    if rejected:
                        break
                if not rejected:
                    raise ValueError(f"self-test: no required {spec[1]} neckdown was rejected")
            check(board, args.board)
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        print(f"Rev B board contract: FAIL: {error}", file=sys.stderr)
        return 1
    print("Rev B board contract: PASS: all 60 pin maps and DNP flags; 89 x 52 outline; six holes and copper exclusions; two-layer 1.6 mm / 2 oz target; retained antenna keepout")
    route_layers = "; ".join(f"{spec[1]} on {board.GetLayerName(spec[2])}" for spec, _ in paths)
    print(f"Through paths: locked, no-via, >=1.5 mm ({route_layers}); 5 A thermal rating remains unqualified")
    if args.self_test:
        print("Self-test: PASS: required neckdowns rejected for both through paths; board unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())
