# Bus Tag Reader — Rev B KiCad project

Open `bus-tag-reader-rev-b.kicad_pro` in **KiCad 10**. This is the separate
89 × 52 mm bus-powered reader project, with a socketed power-right ESP32-C3
Super Mini. The native USB connector belongs to that removable module. There
is no carrier USB connector or USB data circuit in this design.

The six-sheet schematic implements the maintained
[`electrical.json`](../rev-b-packet/electrical.json) contract: **60 circuit
references, 54 initially fitted and six DNP**. The four bus branch links
R40–R43 remain DNP until the actual connector/cable pin mapping is qualified.
J1 and J2 retain all six direct pass-through connections. The receiver's
`/RE`, `DE` and `D` pins are hard-wired to ground, leaving no firmware
transmit path.

This is engineering CAD for review and prototype preparation. The physical
USB/Bambu exclusion, module/socket stack, cable geometry, bus polarity,
power budget and assembled-board electrical behavior still require the
qualification described in the accompanying packet. Schematic ERC and netlist
agreement do not prove those physical properties.

## Files and dependencies

| File | Role |
|---|---|
| `bus-tag-reader-rev-b.kicad_pro` | Project settings, PCB rules and the one documented ERC exclusion |
| `bus-tag-reader-rev-b.kicad_sch` | Root sheet: direct bus pass-through and receive-only tap |
| `power.kicad_sch` | Protected nominal-24-V local branch and 5-V converter |
| `logic-power.kicad_sch` | Independent 3.3-V peripheral converter |
| `controller.kicad_sch` | C3 socket, LM66100 isolation and GPIO7 bus-presence detector |
| `user-interface.kicad_sch` | PN532, OLED, encoder and buzzer interfaces |
| `i2c-isolation.kicad_sch` | TCA9517 between the two independent 3.3-V domains |
| `bus_tag_reader_revb.kicad_sym` | Project-local component symbols, regenerated from the circuit contract |
| `components.json` | Generated component/UUID manifest for the PCB generator |
| `bus-tag-reader.pretty/` | Maintained custom fuse and inductor footprint source inputs |
| `spoolwarden.pretty/` | Local copies of the shared socket and standard carrier outline footprints |
| `sym-lib-table`, `fp-lib-table` | Project-local library resolution |

Install the standard KiCad 10 footprint libraries. Project-specific footprints
are included locally; their dimension sources remain in their descriptions.
The project can be opened without the older Rev A project. Regeneration uses
the repository-relative layout retained in the hardware ZIP, the included
`tools/` scripts, the circuit contract and the shared `kicad/spoolwarden.pretty/`
inputs. Do not remove the local fuse/inductor footprint files: these are
maintained source inputs, not disposable generated outputs.

## Schematic regeneration and checks

Run these commands from the repository root or the equivalent root of the
extracted hardware ZIP:

```sh
python tools/generate_bus_tag_reader_revb.py
kicad-cli sch erc --severity-error --severity-warning --exit-code-violations \
  --output /tmp/bus-tag-reader-revb-erc.rpt \
  devices/bus-tag-reader/kicad-rev-b/bus-tag-reader-rev-b.kicad_sch
python tools/check_bus_tag_reader_revb.py --self-test
```

The schematic generator uses Python's standard library and its companion
`tools/bus_tag_reader_revb_drawing.py`. It reads the circuit contract, preserves
unrelated project settings, writes the six sheets, local symbols and manifest,
and installs the exact ERC exception described below. It does not generate or
modify the PCB. `tools/generate_bus_tag_reader_revb_pcb.py` is the separate
PCB generator and requires KiCad's Python `pcbnew` module.

The independent netlist checker invokes KiCad's XML exporter and checks the
exported circuit against the maintained contract. It verifies every physical
pin/net, component value, footprint, MPN, no-connect and DNP flag, plus separately
stated architecture conditions. Its five mutation probes confirm that it
rejects representative wiring/assembly errors without changing source files.

The accompanying `../rev-b-packet/board-design/reports/` directory contains
the actual exported netlist, ERC report, all-severities ERC JSON and checker
output. The six-page schematic PDF is in
`../rev-b-packet/board-design/images/bus-tag-reader-rev-b-schematic.pdf`.

## One explicit ERC exclusion

U6 pin 5 (`ST`) is an open-drain status output and is unused. The
[TI LM66100 datasheet, SLVSEZ8A, Pin Functions, page 3](https://www.ti.com/lit/ds/symlink/lm66100.pdf)
directs grounding an unused ST output. Accordingly, the actual circuit connects
U6.5 to `GND`; U6.3 (`CE`) connects to U6.6 (`VOUT`/`C3_5V`).

KiCad represents ST's electrical type as `open_collector`, its ERC equivalent
of an open-drain output. A GND `PWR_FLAG` represents the ground supply for ERC
and produces an output-versus-output conflict with ST. The project excludes
**only the U6.5 versus #FLG01.1 `pin_to_pin` item**, identified by both pin UUIDs,
its location and specific/main/auxiliary sheet paths. It preserves the real
ST pin type, the normal pin-conflict matrix and every pin-to-pin rule. The
exception carries the manufacturer citation and is visible with:

```sh
kicad-cli sch erc --severity-all --format json \
  --output /tmp/bus-tag-reader-revb-erc-all.json \
  devices/bus-tag-reader/kicad-rev-b/bus-tag-reader-rev-b.kicad_sch
```

The ordinary gate is **zero errors and zero warnings**, with this one
documented excluded item. The independent netlist checker separately requires
U6.5 to be grounded. No all-category rule suppression or passive ST modeling
override is used.

## Manifest and identity schema

`components.json` retains every source component field, including the approved
`pins`, `pin_names` and `pin_types`. For generator compatibility it adds:

| Field | Meaning |
|---|---|
| `sheet` | Generated schematic filename stem |
| `xy` | Drawing position in millimetres; not PCB placement |
| `names` | Copy of the source physical pin names |
| `types` | KiCad electrical types; `open_drain_output` becomes `open_collector`, and the module's dual-mode 5V/VBUS pin becomes `passive` |
| `uuid` | Stable component UUID |
| `right`, `datasheet`, `vmax`, `imax`, `note` | Drawing/metadata compatibility fields; source data remains present |

The UUID namespace is `5f1704a9-f6e2-41e2-85cc-9305d8be9c40`. UUIDv5 keys are
`bus-tag-reader-rev-b` for the root, `part:<reference>` for components,
`sheet:<stem>` for subsheet instances, `document:<stem>` for sheet documents
and `<reference>:pin:<number>` for component pins. The root UUID is
`93328cd0-6e77-56ac-ad0e-b3758f457115`.

The manifest's `connector_pin_map_status` remains `UNVALIDATED` and
`physical_interlock_qualification` remains `NOT_RUN`. Neither is inferred
from successful software checks.
