"""Add the bus tag reader's local power routing to an already placed pcbnew BOARD.

This module neither loads nor saves a project.  It checks the existing pad nets and
placements before adding copper; it never assigns nets or changes footprints.
The caller owns plane zones, the remaining routing, zone filling, and DRC.

Use with the system Python that provides KiCad's pcbnew module.  The coordinates
are for the Rev B 89 x 52 mm, two-layer prototype placement.  Through vias
are 0.60 mm copper / 0.30 mm drill.  U2's selected footprint already contains
eight grounded thermal through holes; this helper does not duplicate them.
"""

import pcbnew


POWER_PLACEMENT = {
    "F1": (28, 20, 180), "D1": (21.8, 20, 0), "D2": (13, 20, 180),
    "R1": (19, 24, 270),
    "U2": (25, 33, 0), "C1": (16, 30, 90), "C2": (16, 35, 90),
    "C3": (20.2, 31.7, 90), "C4": (31, 34, 0),
    "C5": (30.4, 32.3, 0), "L1": (37.2, 27.5, 0),
    "C6": (45, 27.8, 0), "C7": (45, 31.6, 0),
    "R2": (29, 37.5, 90), "R3": (31.3, 36.725, 0),
    "R4": (18.5, 39, 0), "R5": (23, 39, 0),
    "U3": (53, 33, 0), "C8": (53, 38.2, 0),
    "C9": (53, 35.55, 0), "C10": (56.6, 31, 0),
    "L2": (61.5, 33, 0), "C11": (67.3, 31, 0), "C12": (67.3, 35, 0),
}


# Preserve the previously laid-out converter geometry while moving the 5 V
# stage below the socket/antenna exclusion and separating the peripheral stage.
FRONT_END = {"F1", "D1", "D2", "R1"}
PERIPHERAL_STAGE = {"U3", "C8", "C9", "C10", "L2", "C11", "C12"}
SHIFT_Y = {ref: (0 if ref in FRONT_END else 2 if ref in PERIPHERAL_STAGE else 7)
           for ref in POWER_PLACEMENT}
POWER_PLACEMENT = {ref: (x, y + SHIFT_Y[ref], angle)
                   for ref, (x, y, angle) in POWER_PLACEMENT.items()}

POWER_PLACEMENT['R2'] = (29.3,44,0)
POWER_PLACEMENT['R3'] = (33.5,43,0)

class ActualPoint(tuple):
    """A board pad coordinate already transformed by component placement."""



# Passive comparison with the schematic's global nets.  These are not net
# assignments.  A mismatch stops all copper additions before modifying BOARD.
EXPECTED_NETS = {
    "F1": {"1": "BUS_24V", "2": "24V_FUSED"},
    "D1": {"1": "24V_CLAMPED", "2": "24V_FUSED"},
    "D2": {"1": "24V_CLAMPED", "2": "GND"},
    "R1": {"1": "24V_CLAMPED", "2": "VIN_BUCK"},
    "U2": {"1": "GND", "2": "VIN_BUCK", "3": "EN_5V", "5": "FB_5V",
           "6": "VCC_5V", "7": "BOOT_5V", "8": "SW_5V", "9": "GND"},
    "C1": {"1": "VIN_BUCK", "2": "GND"},
    "C2": {"1": "VIN_BUCK", "2": "GND"},
    "C3": {"1": "VIN_BUCK", "2": "GND"},
    "C4": {"1": "VCC_5V", "2": "GND"},
    "C5": {"1": "BOOT_5V", "2": "SW_5V"},
    "L1": {"1": "SW_5V", "2": "BUS_5V"},
    "C6": {"1": "BUS_5V", "2": "GND"},
    "C7": {"1": "BUS_5V", "2": "GND"},
    "R2": {"1": "BUS_5V", "2": "FB_5V"},
    "R3": {"1": "FB_5V", "2": "GND"},
    "R4": {"1": "VIN_BUCK", "2": "EN_5V"},
    "R5": {"1": "EN_5V", "2": "GND"},
    "U3": {"1": "3V3_PERIPH", "2": "BUS_5V", "3": "BUS_5V", "4": "GND",
           "5": "SW_PERIPH", "6": "BOOT_PERIPH"},
    "C8": {"1": "BUS_5V", "2": "GND"},
    "C9": {"1": "BUS_5V", "2": "GND"},
    "C10": {"1": "BOOT_PERIPH", "2": "SW_PERIPH"},
    "L2": {"1": "SW_PERIPH", "2": "3V3_PERIPH"},
    "C11": {"1": "3V3_PERIPH", "2": "GND"},
    "C12": {"1": "3V3_PERIPH", "2": "GND"},
}


def add_power_routes(board):
    """Add reviewed power tracks/vias and return counts; do not save BOARD.

    All switch nodes, input hot loops, bootstrap connections, and feedback
    traces stay on F.Cu.  The fixed 3.3 V regulator's feedback takes a separate
    front-layer path to C11, with no plane via at its sense pin.  Ground vias
    connect to the caller's B.Cu ground plane; two output vias provide
    through-layer access to the independent peripheral rail.
    """
    fps = {f.GetReference(): f for f in board.GetFootprints()}
    errors = []
    for ref, (x, y, angle) in POWER_PLACEMENT.items():
        if ref not in fps:
            errors.append(f"Missing footprint {ref}")
            continue
        f = fps[ref]
        p = f.GetPosition()
        delta_angle = (f.GetOrientationDegrees() - angle + 180) % 360 - 180
        if (abs(pcbnew.ToMM(p.x) - x) > 0.005
                or abs(pcbnew.ToMM(p.y) - y) > 0.005
                or abs(delta_angle) > 0.01):
            errors.append(f"{ref}: placement differs from reviewed {x}, {y}, {angle}")
    checked = 0
    for ref, pins in EXPECTED_NETS.items():
        if ref not in fps:
            continue
        for number, name in pins.items():
            pads = [p for p in fps[ref].Pads() if p.GetNumber() == number]
            if not pads:
                errors.append(f"{ref}.{number}: missing pad")
            for p in pads:
                if p.GetNetname().lstrip("/") != name or not p.GetNetCode():
                    errors.append(f"{ref}.{number}: expected {name}, got {p.GetNetname()}")
            checked += 1
    if errors:
        raise ValueError("Power-route preflight failed:\n" + "\n".join(errors))

    def pad(ref, number):
        found = [p for p in fps[ref].Pads() if p.GetNumber() == str(number)]
        # The exposed pad has duplicate number 9 for its thermal holes.  Use
        # its central SMD land when a pad endpoint is requested.
        return next((p for p in found if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD), found[0])

    def xy(p):
        q = p.GetPosition()
        return ActualPoint((pcbnew.ToMM(q.x), pcbnew.ToMM(q.y)))

    def vec(p):
        return pcbnew.VECTOR2I(pcbnew.FromMM(p[0]), pcbnew.FromMM(p[1]))

    def transformed(anchor, position):
        if isinstance(position, ActualPoint):
            return position
        return position[0], position[1] + SHIFT_Y[anchor.GetParentFootprint().GetReference()]

    existing = set()
    existing_vias = set()
    for t in board.GetTracks():
        if isinstance(t, pcbnew.PCB_VIA):
            p = t.GetPosition()
            existing_vias.add((t.GetNetCode(), p.x, p.y))
        else:
            a, b = t.GetStart(), t.GetEnd()
            existing.add((t.GetNetCode(), t.GetLayer(),
                          tuple(sorted(((a.x, a.y), (b.x, b.y))))))
    counts = {"tracks": 0, "vias": 0, "checked_pad_numbers": checked}

    def path(anchor, points, width, layer=pcbnew.F_Cu):
        net = anchor.GetNetCode()
        for start, end in zip(points, points[1:]):
            a, b = vec(transformed(anchor, start)), vec(transformed(anchor, end))
            if a == b:
                continue
            key = (net, layer, tuple(sorted(((a.x, a.y), (b.x, b.y)))))
            if key in existing:
                continue
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(a)
            t.SetEnd(b)
            t.SetWidth(pcbnew.FromMM(width))
            t.SetLayer(layer)
            t.SetNetCode(net)
            t.SetLocked(True)
            board.Add(t)
            existing.add(key)
            counts["tracks"] += 1

    def connect(a, b, waypoints=(), width=0.4):
        p, q = pad(*a), pad(*b)
        if p.GetNetCode() != q.GetNetCode():
            raise ValueError(f"Refusing cross-net power route {a} -> {b}")
        path(p, [xy(p), *waypoints, xy(q)], width)

    def via_at(anchor, position):
        p = vec(transformed(anchor, position))
        key = anchor.GetNetCode(), p.x, p.y
        if key in existing_vias:
            return
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(p)
        v.SetWidth(pcbnew.FromMM(0.6))
        v.SetDrill(pcbnew.FromMM(0.3))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNetCode(anchor.GetNetCode())
        v.SetLocked(True)
        board.Add(v)
        existing_vias.add(key)
        counts["vias"] += 1

    def stitch(ref, number, position, width=0.6, waypoints=()):
        p = pad(ref, number)
        path(p, [xy(p), *waypoints, position], width)
        via_at(p, position)

    # Protected branch.  No pass-through conductor is routed through these
    # components; F1.1's connection to the qualified branch tap is the caller's.
    connect(("F1", 2), ("D1", 2), width=1.0)
    connect(("D1", 1), ("D2", 1), width=1.0)
    connect(("D1", 1), ("R1", 1), [(19, 21.5)], width=0.8)
    connect(("R1", 2), ("C1", 1), [(18.5, 26), (18.5, 38.475)], width=0.9)
    connect(("C1", 1), ("C2", 1), [(18.5, 31.475), (18.5, 36.475)], width=0.9)
    connect(("C1", 1), ("C3", 1), [(18.5, 31.475), (18.5, 32.65)], width=0.6)
    connect(("C3", 1), ("U2", 2), [(21.3, 32.65), (21.585, 32.365)], width=0.6)
    stitch("D2", 2, (9.3, 19.4), 1.0, [(9.3, 20)])
    stitch("D2", 2, (9.3, 20.6), 1.0, [(9.3, 20)])
    stitch("C1", 2, (16, 27.5), 0.8)
    stitch("C2", 2, (14, 33.525), 0.8)

    # U2 input ceramic returns directly to pin 1 and the exposed ground pad.
    # Eight thermal holes are already part of the selected TI footprint.
    connect(("C3", 2), ("U2", 1), [(21.8, 30.75), (22.145, 31.095)], width=0.6)
    path(pad("U2", 1), [xy(pad("U2", 1)), (25, 31.095)], 0.6)
    stitch("C3", 2, (20.2, 29.9), 0.6)

    # Short, entirely front-layer switch/inductor/bootstrap paths.  The final
    # vertical segment is inside L1's large SW land, not extra switch-node area.
    connect(("U2", 8), ("L1", 1), [(33.9, 31.095)], width=0.65)
    path(pad("C5", 2), [xy(pad("C5", 2)), (31.175, 31.095)], 0.45)
    connect(("U2", 7), ("C5", 1), [(29.56, 32.365)], width=0.3)
    connect(("U2", 6), ("C4", 1), [(29.86, 33.635)], width=0.35)
    stitch("C4", 2, (32.6, 34), 0.5)
    connect(("L1", 2), ("C6", 1), [(40.8, 27.8)], width=1.0)
    connect(("C6", 1), ("C7", 1), width=1.0)
    stitch("C6", 2, (47.8, 27.8), 0.8)
    stitch("C7", 2, (47.8, 31.6), 0.8)
    # Join the output-bank return directly to the U2 exposed-pad ground
    # polygon instead of relying on distant header/peripheral return vias.
    stitch("C7", 2, (44.8, 32.9), 0.6, [(46.475, 32.9)])

    # U2 feedback is below the package, away from SW, with a separate 5 V
    # sense branch beginning at the output-capacitor node.
    connect(("U2", 5), ("R2", 2), [(28.3, 34.905), (29.3, 35.905), (30.125, 36.73)], width=0.25)
    connect(("R2", 2), ("R3", 1), width=0.25)
    connect(("R2", 1), ("C7", 1), [(28.475, 38.3), (43.525, 38.3), (43.525, 35.5)], width=0.25)
    stitch("R3", 2, (35.2, 36.0), 0.35)
    connect(("C2", 1), ("R4", 1), [(17.725, 38.2)], width=0.25)
    connect(("R4", 2), ("R5", 1), width=0.25)
    path(pad("U2", 3), [xy(pad("U2", 3)), (21.5, 33.635),
                         (20.8, 34.335), (20.8, 39)], 0.25)
    stitch("R5", 2, (24.7, 39), 0.35)

    # Feed U3 from the U2 output bank, then close its input loop on F.Cu.
    connect(("C7", 1), ("C8", 1), [(43.525, 34), (50.725, 34)], width=1.0)
    connect(("C8", 1), ("C9", 1), [(51.525, 36.25)], width=0.6)
    connect(("C9", 1), ("U3", 3), [(51.8625, 35.1875)], width=0.45)
    connect(("U3", 2), ("U3", 3), width=0.3)
    connect(("C9", 2), ("U3", 4), [(54.1375, 35.1875)], width=0.45)
    connect(("C9", 2), ("C8", 2), [(54.475, 36.25)], width=0.7)
    stitch("C9", 2, (54.6, 35.55), 0.5)
    stitch("C8", 2, (55.7, 38.2), 0.8)

    connect(("U3", 5), ("L2", 1), width=0.6)
    path(pad("C10", 2), [xy(pad("C10", 2)), (57.375, 33)], 0.45)
    connect(("U3", 6), ("C10", 1), [(54.775, 32.05)], width=0.3)
    connect(("L2", 2), ("C11", 1), [(65.825, 33)], width=0.9)
    connect(("C11", 1), ("C12", 1), width=0.9)
    stitch("C11", 2, (69.9, 31), 0.8)
    stitch("C12", 2, (69.9, 35), 0.8)

    # Kelvin route around, rather than through, the U3 switch/inductor region.
    # No via at U3.FB; retain a separate low-current sense trace from its output bank.
    connect(("U3", 1), ("C11", 1),
            [(50.3, 32.05), (50.3, 28), (64.925, 28), (65.825, 28.9)], width=0.2)
    stitch("C12", 1, (65.825, 36.9), 0.8)
    stitch("C12", 1, (66.8, 36.9), 0.8, [(65.825, 36.9)])
    path(pad("C12", 1), [(65.825, 36.9), (66.8, 36.9)], 0.8, pcbnew.B_Cu)

    return counts
