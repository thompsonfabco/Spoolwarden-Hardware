#!/usr/bin/env python3
"""Guard the wide, same-layer bus power paths that ordinary DRC cannot verify.

Run with KiCad's pcbnew Python environment, normally /usr/bin/python3.
--self-test narrows one required segment on each path in memory and requires
rejection, then restores it.  This tool never saves a board and does not verify
the pass-through's thermal current rating, connector mapping, or copper weight.
"""

from __future__ import annotations

import argparse
from collections import defaultdict, deque
from pathlib import Path
import sys

import pcbnew


# Connector pin, net, copper layer, minimum track width in millimetres.
PATHS = (
    ("3", "RAW_BUS_3", pcbnew.F_Cu, 1.5),
    ("2", "RAW_BUS_2", pcbnew.B_Cu, 1.0),
)
DEFAULT_BOARD = Path(__file__).with_name("kicad") / "bus-tag-reader.kicad_pcb"


def point(position):
    return position.x, position.y


def connector_pad(board, reference, number, net):
    pads = [p for f in board.GetFootprints() if f.GetReference() == reference
            for p in f.Pads() if p.GetNumber() == number]
    if len(pads) != 1 or pads[0].GetNetname().lstrip("/") != net:
        raise ValueError(f"{reference}.{number}: expected one pad on {net}")
    return pads[0]


def through_path(board, spec):
    """Find a path using only eligible tracks; vias never become graph edges.

    Narrow local spurs are ignored.  Routed tracks join at their explicit
    segment endpoints; an endpoint inside the connector pad can start/end the
    path, so this does not prescribe routing coordinates or segment count.
    """
    number, net, layer, minimum = spec
    start = connector_pad(board, "J1", number, net)
    finish = connector_pad(board, "J2", number, net)
    if not start.IsOnLayer(layer) or not finish.IsOnLayer(layer):
        raise ValueError(f"{net}: connector pads do not support {board.GetLayerName(layer)}")
    graph = defaultdict(list)
    for track in board.GetTracks():
        if (isinstance(track, pcbnew.PCB_VIA) or track.GetLayer() != layer
                or track.GetNetCode() != start.GetNetCode() or not track.IsLocked()
                or track.GetWidth() < pcbnew.FromMM(minimum)):
            continue
        a, b = point(track.GetStart()), point(track.GetEnd())
        graph[a].append((b, track))
        graph[b].append((a, track))
    previous = {p: None for p in graph if start.HitTest(pcbnew.VECTOR2I(*p))}
    pending = deque(previous)
    while pending:
        node = pending.popleft()
        if finish.HitTest(pcbnew.VECTOR2I(*node)):
            route = []
            while previous[node] is not None:
                node, track = previous[node]
                route.append(track)
            if route:
                return route
        for neighbour, track in graph[node]:
            if neighbour not in previous:
                previous[neighbour] = node, track
                pending.append(neighbour)
    raise ValueError(f"{net}: no locked {board.GetLayerName(layer)} path >= {minimum:.2f} mm "
                     f"without vias from J1.{number} to J2.{number}")


def check(board):
    routes = [through_path(board, spec) for spec in PATHS]
    if not any(not zone.GetIsRuleArea() and zone.GetNetname().lstrip("/") == "RAW_BUS_2"
               and zone.GetLayer() == pcbnew.B_Cu and zone.IsFilled()
               and zone.GetFilledPolysList(pcbnew.B_Cu).OutlineCount() > 0
               for zone in board.Zones()):
        raise ValueError("RAW_BUS_2: no nonempty filled B.Cu return zone")
    return routes


def self_test(board, routes):
    for spec, route in zip(PATHS, routes):
        # The baseline route contains a required segment on the present board.
        # Try each one so a future harmless parallel segment is not mistaken for
        # evidence that the minimum-width check is broken.
        rejected = False
        for track in route:
            original = track.GetWidth()
            track.SetWidth(pcbnew.FromMM(0.15))
            try:
                through_path(board, spec)
            except ValueError:
                rejected = True
            finally:
                track.SetWidth(original)
            if rejected:
                break
        if not rejected:
            raise ValueError(f"self-test {spec[1]}: no single required segment available to test")
    check(board)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board", type=Path, default=DEFAULT_BOARD)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    try:
        if not args.board.is_file():
            raise ValueError(f"board not found: {args.board}")
        board = pcbnew.LoadBoard(str(args.board))
        routes = check(board)
        if args.self_test:
            self_test(board, routes)
    except (ValueError, OSError, RuntimeError) as error:
        print(f"PCB power guard: FAIL: {error}", file=sys.stderr)
        return 1
    print("PCB power guard: PASS: locked F.Cu >=1.50 mm and B.Cu >=1.00 mm through paths; filled return zone")
    if args.self_test:
        print("Self-test: PASS: rejected a 0.15 mm neckdown on each through path; board unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())
