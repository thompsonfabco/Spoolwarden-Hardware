#!/usr/bin/env python3
"""Check the Rev B proposal's documents, not a schematic, PCB or physical assembly.

Uses only the Python standard library. Run from any directory:
    python tools/check_bus_tag_reader_packet.py [--root REPOSITORY] [--packet DIRECTORY]

The shared socket footprint and symbol establish carrier pad positions/functions;
ElectroCookie_Full establishes the standard outline and mounting holes. Candidate
connector positions and interlock dimensions remain unqualified by this check.
"""

import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
PACKET = Path("devices/bus-tag-reader/rev-b-packet")
BOUNDARY = "packet consistency only; actual Rev B CAD has separate checks; physical qualification pending"


class PacketError(ValueError):
    """A required input could not be read as the declared document structure."""


def read_sexpr(path):
    """Read the small subset of KiCad S-expressions needed for shared libraries."""
    stack, result = [], []
    for token in re.findall(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()"]+',
                            path.read_text(encoding="utf-8")):
        if token == "(":
            node = []
            (stack[-1] if stack else result).append(node)
            stack.append(node)
        elif token == ")":
            if not stack:
                raise PacketError(f"{path}: unmatched closing parenthesis")
            stack.pop()
        else:
            if not stack:
                raise PacketError(f"{path}: atom outside an S-expression")
            stack[-1].append(json.loads(token) if token.startswith('"') else token)
    if stack or len(result) != 1:
        raise PacketError(f"{path}: expected one complete S-expression")
    return result[0]


def children(node, tag):
    return [part for part in node if isinstance(part, list) and part and part[0] == tag]


def child(node, tag):
    found = children(node, tag)
    if len(found) != 1:
        raise PacketError(f"KiCad {node[0]}: expected one {tag}, found {len(found)}")
    return found[0]


def descendants(node, tag):
    for part in node:
        if isinstance(part, list):
            if part and part[0] == tag:
                yield part
            yield from descendants(part, tag)


def read_inputs(root=ROOT, packet=None):
    root = Path(root)
    packet = Path(packet) if packet is not None else root / PACKET
    electrical = json.loads((packet / "electrical.json").read_text(encoding="utf-8"))
    mechanical = json.loads((packet / "mechanical.json").read_text(encoding="utf-8"))
    with (packet / "bom.csv").open(encoding="utf-8", newline="") as stream:
        bom = list(csv.DictReader(stream))
    library = root / "kicad"
    return (electrical, bom, mechanical,
            read_sexpr(library / "spoolwarden.pretty/ESP32-C3_SuperMini_Socket.kicad_mod"),
            read_sexpr(library / "spoolwarden.pretty/ElectroCookie_Full.kicad_mod"),
            read_sexpr(library / "spoolwarden.kicad_sym"))


def indexed(rows, label, errors):
    result = {}
    for row in rows:
        ref = row["ref"]
        if ref in result:
            errors.append(f"{label}: duplicate reference {ref}")
        result[ref] = row
    return result


def parse_csv_pins(text):
    result = {}
    for entry in text.split(";"):
        pin, separator, net = entry.partition("=")
        pin, net = pin.strip(), net.strip()
        if not separator or not pin or not net or pin in result:
            raise PacketError(f"invalid or duplicate CSV pin entry {entry!r}")
        result[pin] = None if net == "NC" else net
    return result


def check_documents(electrical, bom, mechanical, socket, outline, symbols):
    """Return concrete violations; successful reconciliation is not qualification."""
    errors = []

    def expect(actual, expected, label):
        if actual != expected:
            errors.append(f"{label}: expected {expected!r}, found {actual!r}")

    def flag(container, key, expected, label):
        if key not in container or container[key] is not expected:
            errors.append(f"{label}.{key}: must be {expected!r}")

    components = indexed(electrical["components"], "electrical.json", errors)
    procurement = indexed(electrical["procurement_items"], "procurement_items", errors)
    csv_rows = indexed(bom, "bom.csv", errors)
    overlap = set(components) & set(procurement)
    if overlap:
        errors.append(f"procurement references duplicate circuit references: {sorted(overlap)}")
    expect(set(csv_rows), set(components) | set(procurement), "BOM references")

    counts = electrical["counts"]
    dnp = {ref for ref, part in components.items() if part["dnp"] is True}
    expected_dnp = {"R27", "R28", "R40", "R41", "R42", "R43"}
    expect(len(components), 60, "circuit reference count")
    expect(len(components) - len(dnp), 54, "initially fitted circuit references")
    expect(dnp, expected_dnp, "DNP circuit references")
    expect(len(procurement), 2, "procurement-only row count")
    for key, value in {
        "circuit_references": 60, "initially_fitted_circuit_references": 54,
        "dnp_circuit_references": 6, "procurement_only_rows": 2,
        "u1_module_quantity": 1, "u1_socket_strip_quantity": 2,
        "initial_physical_pieces_excluding_external_modules_harnesses_and_hardware": 56,
    }.items():
        expect(counts.get(key), value, f"counts.{key}")
    expect(set(procurement), {"U1-MODULE", "U1-SOCKETS"}, "U1 procurement constituents")
    for ref, quantity in (("U1-MODULE", 1), ("U1-SOCKETS", 2)):
        part = procurement.get(ref, {})
        expect(part.get("quantity"), quantity, f"{ref} quantity")
        expect(part.get("assembly_ref"), "U1", f"{ref} assembly reference")
        flag(part, "circuit_counted", False, ref)

    reconstructed = defaultdict(list)
    for ref, part in components.items():
        if type(part.get("dnp")) is not bool:
            errors.append(f"{ref}.dnp: must be a boolean")
        expect(part.get("quantity"), 1, f"{ref} circuit quantity")
        for pin, net in part["pins"].items():
            if net is not None:
                if not isinstance(net, str) or not net:
                    errors.append(f"{ref}.{pin}: net must be a nonempty name or null")
                else:
                    reconstructed[net].append((ref, pin))
        row = csv_rows.get(ref)
        if row is None:
            continue
        expect(row.get("row_type"), "circuit", f"bom.csv {ref} row type")
        expect(row.get("circuit_counted"), "yes", f"bom.csv {ref} circuit count flag")
        expect(row.get("populate"), "no" if part["dnp"] else "yes", f"bom.csv {ref} population")
        try:
            expect(parse_csv_pins(row["pin_nets"]), part["pins"], f"bom.csv {ref} pin-to-net map")
        except PacketError as exc:
            errors.append(f"bom.csv {ref}: {exc}")

    # Compare procurement facts, not wording of descriptive prose or note fields.
    for ref, part in {**components, **procurement}.items():
        row = csv_rows.get(ref)
        if row is not None:
            for key in ("value", "manufacturer", "mpn", "package", "footprint", "quantity"):
                expect(row.get(key), str(part[key]), f"bom.csv {ref} {key}")
    for ref, part in procurement.items():
        row = csv_rows.get(ref, {})
        expect(row.get("row_type"), "procurement", f"bom.csv {ref} row type")
        expect(row.get("circuit_counted"), "no", f"bom.csv {ref} circuit count flag")
        expect(row.get("assembly_ref"), part["assembly_ref"], f"bom.csv {ref} assembly")

    declared_nets = electrical["nets"]
    for net in sorted(set(reconstructed) | set(declared_nets)):
        declared = [(member["ref"], member["pin"]) for member in declared_nets.get(net, [])]
        if Counter(reconstructed[net]) != Counter(declared):
            errors.append(f"electrical.json nets.{net}: membership differs from component pins")

    def pins(ref, expected):
        if ref not in components:
            errors.append(f"missing required circuit reference {ref}")
            return
        actual = components[ref]["pins"]
        expect(set(actual), set(expected), f"{ref} pin set")
        for pin, net in expected.items():
            expect(actual.get(pin), net, f"{ref}.{pin} net")

    pins("U1", {
        "1": "SDA_MCU", "2": "SCL_MCU", "3": "BUS_SUPPLY_PRESENT_N",
        "4": None, "5": None, "6": None, "7": "BUS_RX", "8": None,
        "9": "C3_5V", "10": "GND", "11": "3V3_MCU", "12": "ENC_DT",
        "13": "ENC_CLK", "14": None, "15": "ENC_SW", "16": "BUZZER",
    })
    pins("U6", {"1": "BUS_5V", "2": "GND", "3": "C3_5V", "4": None,
                "5": "GND", "6": "C3_5V"})
    pins("U7", {"1": "3V3_MCU", "2": "SCL_MCU", "3": "SDA_MCU", "4": "GND",
                "5": "3V3_PERIPH", "6": "SDA_PERIPH", "7": "SCL_PERIPH", "8": "3V3_PERIPH"})
    pins("U4", {"1": "BUS_RO", "2": "GND", "3": "GND", "4": "GND", "5": "GND",
                "6": "BUS_A", "7": "BUS_B", "8": "3V3_MCU"})
    pins("R20", {"1": "BUS_RO", "2": "BUS_RX"})
    pins("U3", {"1": "3V3_PERIPH", "2": "BUS_5V", "3": "BUS_5V", "4": "GND",
                "5": "SW_PERIPH", "6": "BOOT_PERIPH"})
    pins("L2", {"1": "SW_PERIPH", "2": "3V3_PERIPH"})
    pins("Q2", {"1": "BUS_SENSE_GATE", "2": "GND", "3": "BUS_SUPPLY_PRESENT_N"})
    pins("R32", {"1": "3V3_MCU", "2": "BUS_SUPPLY_PRESENT_N"})
    pins("R33", {"1": "BUS_5V", "2": "BUS_SENSE_GATE"})
    pins("R34", {"1": "BUS_SENSE_GATE", "2": "GND"})
    pins("J3", {"1": "GND", "2": "3V3_PERIPH", "3": "SDA_PERIPH", "4": "SCL_PERIPH"})
    pins("J4", {"1": "GND", "2": "3V3_PERIPH", "3": "SCL_PERIPH", "4": "SDA_PERIPH"})
    pins("J5", {"1": "ENC_CLK", "2": "GND", "3": "ENC_DT", "4": "ENC_SW", "5": "3V3_MCU"})
    pins("J6", {"1": "BUS_5V", "2": "BZ_MINUS"})
    for ref, part in components.items():
        if not part["dnp"] and ref.startswith("R") and re.match(r"0(?:R|Ω)\b", part["value"]):
            if set(part["pins"].values()) == {"3V3_MCU", "3V3_PERIPH"}:
                errors.append(f"{ref}: fitted zero-ohm link parallels the two 3.3 V regulator outputs")
    for ref, mpn, footprint in (
        ("U4", "THVD1450DR", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"),
        ("U6", "LM66100DCKR", "Package_TO_SOT_SMD:SOT-363_SC-70-6"),
        ("U7", "TCA9517DR", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"),
    ):
        part = components.get(ref, {})
        expect(part.get("mpn"), mpn, f"{ref} pin-map part identity")
        expect(part.get("footprint"), footprint, f"{ref} footprint for selected pin map")

    raw = {str(pin): f"RAW_BUS_{pin}" for pin in range(1, 7)}
    for ref in ("J1", "J2"):
        pins(ref, raw)
    expect(electrical["bus_passthrough"]["raw_pin_nets"], raw, "passthrough contact map")
    expect(electrical["bus_passthrough"]["connectors"], ["J1", "J2"], "passthrough connectors")
    expect(set(electrical["assembly_gates"]["bus_taps_dnp"]),
           {"R40", "R41", "R42", "R43"}, "bus qualification links")

    firmware = electrical["firmware_interfaces"]
    expect(firmware["bus_uart"]["tx_gpio"], None, "bus UART TX must be unassigned")
    expect(firmware["bus_uart"]["rx_gpio"], 20, "bus UART RX GPIO")
    expect(firmware["i2c"]["sda_gpio"], 5, "I2C SDA GPIO")
    expect(firmware["i2c"]["scl_gpio"], 6, "I2C SCL GPIO")
    expect(firmware["bus_supply_present_n_gpio"], 7, "bus-supply detector GPIO")
    for key, value in (("mcu_gpio", 7), ("u1_pad", "3"), ("active_level", 0),
                       ("net", "BUS_SUPPLY_PRESENT_N")):
        expect(electrical["mode_detection"].get(key), value, f"mode_detection.{key}")
    for key in ("irq_gpio", "reset_gpio", "rst_gpio"):
        for interface in (firmware["i2c"], firmware.get("pn532", {})):
            if interface.get(key) == 7:
                errors.append(f"PN532 {key}: GPIO7 is reserved for bus-supply presence")

    # The footprint provides geometry; the shared symbol provides pad functions.
    u1 = components.get("U1", {})
    expect(u1.get("footprint"), "spoolwarden:ESP32-C3_SuperMini_Socket", "U1 socket footprint")
    symbol = next((s for s in children(symbols, "symbol") if s[1] == "ESP32-C3_SuperMini"), None)
    if symbol is None:
        raise PacketError("shared symbol library: ESP32-C3_SuperMini is missing")
    functions = {child(pin, "number")[1]: child(pin, "name")[1]
                 for pin in descendants(symbol, "pin")}
    expect(set(functions), {str(i) for i in range(1, 17)}, "shared C3 symbol pads")
    expect(set(u1.get("pin_names", {})), set(functions), "U1 named pad set")
    for pad, name in functions.items():
        actual = u1.get("pin_names", {}).get(pad, "").partition(" ")[0]
        expect(actual, name, f"U1 pad {pad} function versus shared C3 symbol")
    socket_pads = children(socket, "pad")
    expect(Counter(pad[1] for pad in socket_pads), Counter(functions.keys()), "shared socket pad numbers")
    controller = mechanical["controller"]
    expect(controller["socket_count"], 2, "controller socket row count")
    expect(controller["socket_positions_each"], 8, "controller positions per row")
    expect(controller["socket_pitch"], 2.54, "controller socket pitch")
    expect(controller["socket_row_spacing"], 15.24, "controller socket row spacing")
    for pad in socket_pads:
        number = int(pad[1])
        x = 0 if number <= 8 else controller["socket_row_spacing"]
        y = ((number - 1) % 8) * controller["socket_pitch"]
        actual = tuple(round(float(value), 5) for value in child(pad, "at")[1:3])
        expect(actual, (round(x, 5), round(y, 5)), f"shared socket pad {number} position")
        expect(pad[2], "thru_hole", f"shared socket pad {number} mounting")

    board = mechanical["board"]
    expect((board["width"], board["height"]), (89.0, 52.0), "standard board dimensions")
    edges = [rect for rect in children(outline, "fp_rect") if child(rect, "layer")[1] == "Edge.Cuts"]
    if len(edges) != 1:
        errors.append("shared standard footprint: expected one rectangular Edge.Cuts outline")
    else:
        expect(tuple(map(float, child(edges[0], "start")[1:3])), (0.0, 0.0), "standard outline origin")
        expect(tuple(map(float, child(edges[0], "end")[1:3])),
               (board["width"], board["height"]), "standard outline versus packet")
    holes = children(outline, "pad")
    standard_holes = Counter((float(child(pad, "at")[1]), float(child(pad, "at")[2]),
                              float(child(pad, "drill")[1]))
                             for pad in holes if pad[2] == "np_thru_hole")
    packet_holes = Counter((hole["x"], hole["y"], hole["drill"]) for hole in board["mounting_holes"])
    expect(sum(standard_holes.values()), 6, "standard footprint mounting-hole count")
    expect(sum(packet_holes.values()), 6, "packet mounting-hole count")
    expect(packet_holes, standard_holes, "packet mounting-hole positions/drills versus standard footprint")
    for hole in board["mounting_holes"]:
        radius = {"M3": 3.5, "M2": 2.5}.get(hole["type"])
        if radius is None:
            errors.append(f"mounting hole {hole['id']}: unsupported standard hole type {hole['type']!r}")
        else:
            expect(hole.get("copper_keepout_radius"), radius, f"mounting hole {hole['id']} copper keepout radius")
    copper = board["mounting_copper_exclusion_policy"]
    expect(set(copper["layers"]), {"F.Cu", "B.Cu"}, "mounting copper exclusion layers")
    for key in ("tracks_allowed", "vias_allowed", "zone_fills_allowed", "pads_allowed"):
        flag(copper, key, False, "mounting_copper_exclusion_policy")
    flag(copper, "rule_areas_implemented_in_rev_b_pcb", True, "mounting_copper_exclusion_policy")

    expect(mechanical["layout_selection"]["selected"], "custom_pcb_standard_outline", "primary carrier design")
    for key in ("selected", "released_alternate_build", "new_branch_connector_in_selected_bom"):
        flag(mechanical["literal_protoboard_appendix"], key, False, "literal_protoboard_appendix")
    if "J8" in components:
        errors.append("J8: no riser/branch connector is part of the selected custom-carrier BOM")
    bus = mechanical["bus_connectors"]
    expect(bus["quantity"], 2, "mechanical bus connector count")
    expect(bus["positions"], 6, "mechanical bus contacts per connector")
    expect(bus["passthrough_contact_mapping"], [[pin, pin] for pin in range(1, 7)], "mechanical passthrough map")
    for key in ("mounted_directly_on_custom_carrier", "passthrough_on_dedicated_custom_pcb_paths"):
        flag(bus, key, True, "bus_connectors")
    for key in ("passthrough_allowed_on_protoboard_power_rails", "additional_branch_connector_added",
                "actual_bambu_cable_qualified", "passthrough_current_and_temperature_qualification_complete"):
        flag(bus, key, False, "bus_connectors")

    # These flags distinguish engineering CAD from fabricated/qualified hardware.
    for key in ("manufacturing_cad_released", "interlock_physically_validated", "complete_enclosure_fit_validated"):
        flag(mechanical, key, False, "mechanical")
    flag(controller, "socketed", True, "controller")
    for key in ("s3_drop_in_qualified", "vendor_and_board_revision_frozen", "longitudinal_outline_conflict_resolved"):
        flag(controller, key, False, "controller")
    unknowns = ("socket_part_number", "mating_pin_part_number", "native_usb_mating_face_x_measured",
                "native_usb_mating_face_y_measured", "native_usb_mating_face_z_measured",
                "usb_x_offset_from_module_centre_measured", "installed_socket_height_range")
    for key in unknowns:
        flag(controller, key, None, "controller")
    expect(board["finished_thickness_target_mm"], 1.6, "standard carrier finished thickness target")
    flag(board, "finished_thickness_tolerance_mm", None, "board")
    flag(board, "finished_thickness_measured_mm", None, "board")
    target = board["fabrication_target"]
    for key in ("new_routing_required", "new_drc_required"):
        flag(target, key, False, "fabrication_target")
    for key in ("current_path_and_thermal_qualification_complete", "inherits_old_board_validation"):
        flag(target, key, False, "fabrication_target")
    interlock = mechanical["interlock"]
    flag(interlock, "travel_qualified", False, "interlock")
    for key, value in interlock["measurements"].items():
        expect(value, None, f"interlock.measurements.{key} remains unmeasured")
    states = {state["state"]: state for state in interlock["state_requirements"]}
    for mode, requirements in {
        "BUS": {"J1_accessible": True, "J2_accessible": True, "USB_accessible": False,
                "J1_alone_traps_state": True, "J2_alone_traps_state": True},
        "SERVICE": {"J1_accessible": False, "J2_accessible": False, "USB_accessible": True,
                    "USB_traps_state": True},
    }.items():
        for key, value in requirements.items():
            flag(states.get(mode, {}), key, value, f"interlock state {mode}")
    for key in ("mechanical_exclusion_independent_of_power", "must_trap_before_first_contact",
                "must_remain_trapped_until_last_contact_opens"):
        flag(interlock, key, True, "interlock")
    consequences = mechanical["diagnostic_consequences"]
    flag(consequences, "simultaneous_live_bus_and_native_usb_allowed", False, "diagnostic_consequences")
    flag(consequences, "ram_capture_survives_bus_to_usb_power_transition", False, "diagnostic_consequences")
    flag(consequences, "usb_snapshot_export_requires_prior_nonvolatile_save", True, "diagnostic_consequences")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT, help="repository containing the shared libraries")
    parser.add_argument("--packet", type=Path, help="packet directory (default: repository's Rev B packet)")
    args = parser.parse_args(argv)
    try:
        errors = check_documents(*read_inputs(args.root, args.packet))
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print(f"Cannot check packet: {exc}", file=sys.stderr)
        print(BOUNDARY, file=sys.stderr)
        return 2
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        print(BOUNDARY, file=sys.stderr)
        return 1
    print("PASS: 60 circuit references, 54 fitted, 6 DNP; BOM, nets and standard socket/outline agree.")
    print(BOUNDARY)
    return 0


if __name__ == "__main__":
    sys.exit(main())
