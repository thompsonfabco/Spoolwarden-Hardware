# Rev B hardware files

Open [`bus-tag-reader-rev-b.kicad_pro`](../../kicad-rev-b/bus-tag-reader-rev-b.kicad_pro)
in **KiCad 10**. The complete downloadable archive is
[`bus-tag-reader-rev-b-hardware.zip`](https://github.com/thompsonfabco/Spoolwarden-Hardware/blob/design/bus-tag-reader/devices/bus-tag-reader/bus-tag-reader-rev-b-hardware.zip).
Its `START-HERE.md` is the entry point after extraction.

This is the actual socketed-C3 Rev B implementation. The six-sheet schematic,
89 × 52 mm PCB, mechanical parts and local libraries are included. The older
100 × 70 mm Rev A project remains historical material in the repository and
is not substituted for the new board in this ZIP. The original USB reader is
unchanged.

## Included files

| Location | Contents |
|---|---|
| `devices/bus-tag-reader/kicad-rev-b/` | Native project, six schematic sheets, PCB, local symbol/footprint libraries, component manifest, placement assumptions, board rules and routing session |
| `board-design/images/` | Six-page schematic PDF, top/bottom copper and assembly SVGs, board rendering and board-only STEP |
| `board-design/fabrication-candidate/` | Gerbers, plated/non-plated drill files, drill map, fitted-part position files and full BOM; unreleased prototype inputs |
| `board-design/mechanical/` | Editable CadQuery source and parameters, four part STEP/STL exports, assembly STEP, BUS/SERVICE views and nominal CAD checks |
| `board-design/reports/` | Actual exported netlist, ERC and DRC/parity reports, independent circuit/board checks and source hashes |
| `devices/bus-tag-reader/rev-b-packet/` | Illustrated packet, electrical/mechanical contracts, BOM, implementation/qualification plan and orchestrator handoff |
| `tools/` and `kicad/` | Reproduction/checking scripts and their shared source dependencies |
| `SHA256SUMS.json` | SHA-256 hashes for every packaged source and output |

Paths beginning with `board-design/` are relative to the packet directory.
The ZIP preserves the repository-relative layout, including `tools/` and
`kicad/`. Keep that layout when regenerating files. The smaller
`bus-tag-reader-rev-b-packet.zip` contains documentation only.

## What the digital checks establish

The actual exported schematic must reconcile all **60 circuit references**,
every physical pin/net, value, footprint, MPN, explicit no-connect and DNP
flag. Independent invariants also check straight-through contacts, disabled
RS-485 transmission, separate power domains, U6/U7 wiring, GPIO7 presence
input and initially open local taps. Five mutation probes exercise the
netlist checker.

The board checker verifies the actual 89 × 52 mm outline, six mounting-hole
coordinates/drills, mounting copper exclusions on both layers, two-layer
1.6 mm/2 oz target, socket position, retained antenna exclusion and locked
power/return paths at least 1.5 mm wide without a via transition. Its two
neckdown probes must fail. KiCad independently checks copper connectivity,
design rules and schematic parity. Annular mounting rules admit only each
mechanical drill; normal drill-to-copper clearance covers the inner void.

[`reports/cad-status.json`](reports/cad-status.json) records the exact
checked input hashes and tool version. Packaging rejects stale hashes.
The ordinary ERC gate has zero unexcluded errors/warnings. Its one narrow
manufacturer-directed ST-to-ground exception is documented in
[the project README](../../kicad-rev-b/README.md) and retained in the
all-severities report. The board has no DRC exclusions or severity overrides.

## Qualification boundary

These are **engineering prototype files, not a manufacturing release**.
The schematic and routed-board checks do not qualify real Bambu cable
mating/polarity, module/socket geometry, reverse-current behavior, bus load,
thermal performance or contact exclusion. All such final cases remain
`USER_FINAL / NOT_RUN / QUEUED_FOR_FINAL`.

The custom carrier follows the standard outline and six mounting holes.
It is not a stock ElectroCookie pad-for-pad build; that remains a conditional
appendix. The selected controller is the power-right C3 Super Mini. An S3 or
different C3 clone needs its own pin, power and physical review.

The mechanical files use explicit candidate Y/Z dimensions. The current
front guide is **92 mm wide and 63 mm tall**, extending 1.5 mm beyond
each board side; compatibility with an existing
enclosure has not been demonstrated. Nominal solid/intersection checks and
dummy plug sections are useful design checks, not measured first-make or
last-break evidence. Read the [mechanical CAD notes](mechanical/README.md)
before using an export as a fit reference.

R27/R28 and R40–R43 remain DNP in the default BOM and are absent from position exports. Their stencil openings are omitted through an explicit paste-only export variant; the native board and copper retain the pads.
The bare carrier does not satisfy the requested USB/Bambu exclusion without
its captive guard and module retainer. The reference C3 module joins its
5V header to USB VBUS; the physical exclusion is required even with U6.
Dedicated bus-reader firmware remains separate implementation work.

## Reproduction

Dependencies are KiCad 10 with its standard footprint and 3D libraries,
Python 3, KiCad's `pcbnew` Python binding, ReportLab, Pandoc, DejaVu fonts,
Inkscape and CadQuery for the mechanical model. Some systems provide
`pcbnew` only to the system Python. Linux commands below use
`/usr/bin/python3` for that environment. A headless render may require Xvfb.

Run from the repository root or equivalent extracted root:

```sh
python tools/generate_bus_tag_reader_revb.py
/usr/bin/python3 tools/generate_bus_tag_reader_revb_pcb.py
python tools/check_bus_tag_reader_packet.py
python tools/check_bus_tag_reader_revb.py --self-test
/usr/bin/python3 tools/check_bus_tag_reader_revb_pcb.py --self-test
python tools/export_bus_tag_reader_revb.py
python tools/build_bus_tag_reader_packet.py
python tools/build_bus_tag_reader_hardware_bundle.py
python tools/build_bus_tag_reader_hardware_bundle.py --check
```

The board generator imports the supplied reviewed routing session by default;
it does not need a network router. Its `--unrouted` option is for deliberately
starting a new routing exercise. Changing placement, nets, rules or footprints
requires a compatible new route and all checks again. Do not blindly reuse a
session after circuit changes.

Mechanical regeneration is separate:

```sh
python devices/bus-tag-reader/rev-b-packet/board-design/mechanical/build_guard.py
```

Consult its README for optional view rendering. The generated board-only STEP
contains the board, not qualified connector or module body models. Standard
library 3D appearances are illustrative. Native KiCad files and the explicit
parameter records remain the editable sources.

## Continuation

Follow [orchestrator-handoff.md](../orchestrator-handoff.md) and the
[implementation ledger](../spoolwarden-bus-tag-reader-implementation-ledger.md).
All user-participation tests belong after the complete authorized
implementation and available AI verification. The current correction covers
hardware files and packaging; it does not claim a firmware build or physical
qualification.
