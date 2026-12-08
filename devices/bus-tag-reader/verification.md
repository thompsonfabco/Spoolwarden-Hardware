> **Superseded — rev A reference only.** The current design is the [rev B packet](rev-b-packet/README.md): standard board layout, socketed Super Mini and mechanical USB/Bambu interlock. The specifications, CAD links and test results below describe rev A and do not validate rev B.

# Rev A prototype verification record

Date: **2026-12-07**. Tools: **KiCad 10.0.8**, Python 3.12 for repository tests and the installed
KiCad Python environment for PCB checks. This record describes completed static design verification.
The board has **not been fabricated or bench tested**. Physical gates remain open in
[validation.md](validation.md).

## Completed checks

| Check | Scope and result |
|---|---|
| Repository tests | **832 passed**. One environment/plugin deprecation warning concerns a future pytest API rename; no test failed. |
| Owner-data scan | **0 findings**. The local owner-term file was absent, as in CI, so the scan used generic patterns; owner-term behavior is covered by explicit tests. |
| Repository paper check | **0 findings**, using a checkout of the software repository for the existing devices' firmware comparisons. The new target is explicitly pending rather than falsely attributed to existing firmware. |
| Schematic ERC | **All five repository projects: 0 errors, 0 warnings.** Installed official global library tables supplied the same library environment as the CI workflow. |
| New PCB DRC | **0 violations, 0 unconnected items, 0 schematic-parity issues.** No individual DRC exclusions are recorded in the project. |
| New circuit invariants | **67 components** match the actual exported schematic, including values, footprints, DNP intent and physical pin nets. Six distinct direct bus paths, four open local taps, hardware-disabled TX, fused local power and USB VBUS isolation pass. |
| Circuit fault injections | All **five** mutations rejected: swapped downstream bus contact, populated qualification tap, MCU-connected driver enable, USB VBUS joined to local supply, and bypassed branch fuse. |
| PCB current-path guard | Required locked **1.50 mm F.Cu** supply and **1.00 mm B.Cu** return paths exist without routing vias. Filled bus-return zone present. Both **0.15 mm neckdown** fault injections are rejected; test leaves the board file unchanged. |
| Existing protoboards | Both pass: Printer Station **18 nets**, Intake Panel **24 nets**, **0 problems**. The existing Intake Panel report includes an informational note about five insulated-wire crossings. |
| Existing THT/SMT parity | Both pass. Printer Station **20 nets** match. Intake Panel **26 nets** match outside its existing documented exceptions; all **12 THT and 15 SMT** exception nets match their declared definitions. No exception was added. |
| BOM reconciliation | **67 unique PCB references**, **61 populated** and **6 DNP**; footprint names and population intent match the manifest. All **24 power-part MPNs** agree with the power BOM. External assemblies are separate. |
| Drawing review | All six A4 schematic pages and PCB review views were rendered and inspected. The assembly view includes the module antenna overhang. |
| Existing-device scope | No files in `devices/printer-station/` or `devices/intake-panel/` were changed. |

The owner-data scanner has a narrowly scoped exception for the exact public TI ordering part
`TPD2EUSB30ADRTR`, whose spelling otherwise resembles its generic printer-serial pattern. Sixteen
regression cases exercise text, XML and PDF handling; other serials, altered MPN spellings, emails and
owner terms remain findings. The exception does not disable those other detectors.

## Power-routing review beyond ordinary DRC

An independent comparison of the final board against the deliberate regulator routes found all
**82 segments and 16 vias** retained with their endpoints, layers, widths, drill sizes and locked state.
The vias remain **0.60 mm diameter / 0.30 mm drill**. U2's footprint retains **eight 0.20 mm thermal holes**.

`RAW_BUS_3` connects J1.3 to J2.3 through three locked 1.50 mm top tracks, **36 mm total**, without routing
vias. `RAW_BUS_2` connects J1.2 to J2.2 through three locked 1.00 mm bottom tracks, **23.6 mm total**,
reinforced by a filled return zone within its **32 × 8 mm outline**. The 0.50 mm tracks are separate local
taps, not sections of the through path. The proposed stackup specifies 70 µm outer and 35 µm inner copper.

The 3.3 V feedback trace still senses the output-capacitor bank directly. The internal GND and 3V3
planes are filled, and both output-bank vias feed the 3V3 plane. These checks establish the intended CAD
geometry; they do not validate thermal limits, converter stability or a fabricator's finished stackup.

## Reproduce the principal checks

Run from the hardware repository root. Supply a separate software checkout as `path/to/Spoolwarden`.
Use the Python interpreter that includes `pcbnew` for the PCB guard.

```sh
python -m pytest tests -q
python -I tools/check_owner_data.py
python tools/paper_check.py --kit path/to/Spoolwarden
python devices/bus-tag-reader/check_design.py --self-test
/usr/bin/python3 devices/bus-tag-reader/check_pcb.py --self-test
kicad-cli sch erc --exit-code-violations devices/bus-tag-reader/kicad/bus-tag-reader.kicad_sch
kicad-cli pcb drc --schematic-parity --exit-code-violations devices/bus-tag-reader/kicad/bus-tag-reader.kicad_pcb
```

The repository workflow also runs all project ERCs, protoboard checks and existing THT/SMT comparisons.
The new circuit and current-path guards and PCB DRC are added to that workflow.

## Limits of this result

The Bambu connector mating and physical contact map remain unmeasured; R40–R43 stay DNP until that
gate is closed. The **0.3 A local input allocation** and **5 A through-path target** are design values,
not a measured rating or available printer-port capacity. Exact purchase parts remain to be selected
for 14 BOM placements; the other 53 placements have selected MPNs but procurement is not qualified.

USB power-state behavior and full-speed signal integrity, bus loading and polarity, current and thermal
limits, F1's qualified assembly process, NFC/Wi-Fi coexistence, enclosure fit and firmware capture all
require the documented physical work. A new software target and capture firmware are specified, not
implemented by this hardware change. No printer-model compatibility certification or production release
is implied by passing the static checks.
