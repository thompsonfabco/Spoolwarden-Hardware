# Rev B implementation and release plan

**The updated handoff includes actual Rev B hardware CAD. Physical qualification remains unperformed.**

The separate `devices/bus-tag-reader/kicad-rev-b/` project contains the socketed
C3 schematic, standard-size PCB, local libraries and generated component
manifest. Editable guard/retainer geometry and STEP/STL outputs are in
`rev-b-packet/board-design/mechanical/`. The complete hardware ZIP includes these
sources and their reproduction dependencies. The smaller packet ZIP contains
documentation; it is not the board-design bundle.

The existing `devices/bus-tag-reader/kicad/` project, its generators and its
verification records remain identifiable as **Rev A historical material**.
They have not been relabeled as Rev B evidence. The original USB reader in
`devices/printer-station/` and the other device designs remain unchanged.

Use [electrical.json](electrical.json) as the 60-reference circuit contract,
[bom.csv](bom.csv) as the Rev B carrier BOM,
[power-and-interfaces.md](power-and-interfaces.md) for power and interface
behavior, and [mechanical.json](mechanical.json) with
[mechanical.md](mechanical.md) for geometry and qualification requirements.
[The hardware file guide](board-design/README.md) identifies the native files,
outputs and review evidence. This plan preserves the E1–E13, M1–M11 and G1–G8
acceptance IDs; the presence of a requirement does not mean it has passed.

## 1. Implementation state and execution order

| Workstream | Current implementation and evidence boundary |
|---|---|
| Rev B circuit | Six native KiCad sheets and project-local symbols implement the complete contract. Actual exported-netlist checks and schematic ERC have their own Rev B evidence. |
| Rev B PCB | A distinct 89 × 52 mm native board, placement, routing sources, stackup targets and board checks exist. Final routing/DRC acceptance comes only from the current exported reports and their source hashes; this plan does not assert a final DRC pass. |
| Guard and retainer | Editable parameterized CAD, nominal assembly views, STEP/STL exports and digital geometry checks exist. Candidate component envelopes and reference gauges do not establish physical cable/contact behavior. |
| Dedicated firmware | Separately identified software work; not supplied or completed by this hardware-file correction. |
| Physical qualification | Every E1–E13 and M1–M11 case remains `USER_FINAL / NOT_RUN / QUEUED_FOR_FINAL`. No purchased-part measurement, bench test, thermal rating or contact-exclusion result is inferred from CAD. |

Complete the authorized hardware implementation, correct available digital
issues, regenerate the evidence and verify the complete archive **before any
user-required test round**. Continue design work with explicitly labeled
candidate dimensions. Unmeasured socket heights, connector faces or cable
strokes are release conditions; they are not reasons to pause CAD and request
an early measurement session.

The selected layout is a **custom 89 × 52 mm carrier with the standard six-hole
pattern, a socketed C3 and all three ports facing the same long edge**. This
interpretation of “standard protoboard layout” remains an explicit assumption,
not a recorded user confirmation of a literal stock-ElectroCookie build. The
conditional literal-protoboard appendix remains a feasibility note. Continue
on the selected carrier architecture; reconcile any requested interpretation
change before a manufacturing release.

The implementing orchestrator maintains the canonical ledger at
`C:\coding\ledgers\spoolwarden-bus-tag-reader-implementation-ledger.md` and plans
under `C:\CODING\.claude\scratch\plans\spoolwarden-bus-tag-reader-rev-b\`, beginning
with `README.md`. No confirmed Windows mount was accessible during this work.
The supplied [ledger](spoolwarden-bus-tag-reader-implementation-ledger.md) and
packet are **transferable, unsynchronized copies**; no canonical Windows save is
claimed. On resumption, reconcile any accessible canonical ledger with the
checkout, using [the orchestrator handoff](orchestrator-handoff.md).

## 2. Native Rev B schematic and independent circuit checks

The new implementation is additive. Its source and output paths are:

| Repository target | Implemented role |
|---|---|
| `tools/generate_bus_tag_reader_revb.py` | Reads the maintained electrical contract and writes the six sheets, symbols and 60-reference manifest with stable component/pin UUIDs. Preserves unrelated project settings. |
| `tools/bus_tag_reader_revb_drawing.py` | Draws the readable bus, power, socket/source-isolation, presence, user-interface and separated I²C-domain circuits. |
| `devices/bus-tag-reader/kicad-rev-b/bus-tag-reader-rev-b.kicad_sch` | Root sheet: six direct through contacts and the receive-only tap. |
| `devices/bus-tag-reader/kicad-rev-b/power.kicad_sch` and `logic-power.kicad_sch` | Protected local 24-to-5-V branch and independent `3V3_PERIPH` regulator. |
| `devices/bus-tag-reader/kicad-rev-b/controller.kicad_sch` | Socketed 16-contact C3 assembly, U6 source isolation and the GPIO7 bus-presence detector. Native USB belongs to the module; no carrier J7/U5 circuit remains. |
| `devices/bus-tag-reader/kicad-rev-b/user-interface.kicad_sch` and `i2c-isolation.kicad_sch` | Preserved peripheral harnesses and TCA9517 separation of MCU/peripheral I²C rails. |
| `devices/bus-tag-reader/kicad-rev-b/bus_tag_reader_revb.kicad_sym`, library tables and `components.json` | Local symbol resolution and documented generator/PCB schema. Procurement-only module/socket rows are not additional circuit symbols. |
| `tools/check_bus_tag_reader_revb.py` | Checks the actual KiCad-exported XML netlist, every physical pin, value, footprint, MPN, no-connect and DNP state against the contract, plus separately stated architecture conditions. |
| `devices/bus-tag-reader/rev-b-packet/bom.csv` | Canonical Rev B BOM: 60 circuit references, 54 initially fitted and six DNP. U1 expands into one module and two socket strips for procurement. |

The independent checks cover six one-to-one through contacts, the local fuse
outside the trunk, four initially open qualification taps, the hard-disabled
transmitter, U6 CE tied to VOUT and ST grounded, two separate regulator outputs,
U7 rail/EN assignments, receiver power from the MCU domain, GPIO7 presence
connectivity, the receiver-output series path and unused carrier GPIO21. Every
source no-connect remains individually unconnected.

The checker’s five in-memory mutation probes reject an enabled transmitter,
grounded U6 CE, joined regulator outputs, a swapped downstream contact and a
populated qualification link. These are the implemented fault probes; no
additional unexecuted probe is claimed as evidence. Full component/pin/net
comparison also guards against changes to the local protection chain, extra
bus termination/bias or other circuit membership.

The schematic ERC gate is zero **unexcluded** errors and warnings. One precise
exception records U6 pin 5’s manufacturer-required unused ST-to-GND connection
against the artificial GND power flag. It retains ST’s open-drain equivalent
electrical type, names both pin UUIDs and sheet paths, and cites the TI LM66100
pin-function table. The independent checker separately requires U6.5 = GND.
No global pin-conflict suppression is used. Inspect
`board-design/reports/schematic-erc-all.json` for the documented exception.

**Digital acceptance evidence:** a readable six-sheet schematic, matching full
BOM/manifest, actual XML netlist, ERC reports, independent checker output and
rejected mutation probes. Current source hashes and tool versions belong in
the exported evidence; old Rev A result text is not reused.

## 3. PCB, retention, interlock and complete hardware package

The candidate front-edge axes and socket placement allow the PCB and guard to
be designed together now. Measured Y/Z positions, installed heights, cable
contact strokes, wear and force margins replace candidate values during the
final qualification phase. A generated nominal assembly is useful review
geometry; it is not a certificate for a purchased module or cable.

| Repository target | Implemented role and acceptance work |
|---|---|
| `tools/generate_bus_tag_reader_revb_pcb.py` | Builds the new standard-size board from the actual exported schematic, new placement and the Rev B routing session. Uses local `board-rules.json`, not the Rev A project. |
| `tools/bus_tag_reader_revb_power_routes.py` | Adds the converter loops and branch copper after checking pad nets and placement; preserves separate regulator outputs and output-capacitor feedback sense paths. |
| `devices/bus-tag-reader/kicad-rev-b/bus-tag-reader-rev-b.kicad_pcb` and `.kicad_pro` | Native Rev B board/project with 89 × 52 mm outline, six standard holes, mounting exclusions, antenna exclusion, two copper layers, 1.6 mm thickness target and 2 oz outer-copper target. |
| `devices/bus-tag-reader/kicad-rev-b/placement-assumptions.json` | Separates candidate socket/port placement from measured heights, USB faces, cable fit and through-current qualification. |
| `devices/bus-tag-reader/kicad-rev-b/` local footprint libraries | Include retained custom footprints, socket geometry and the device-local connector presentation. Copper pads, courtyards, fabrication outlines and antenna rules remain distinct from edge-clipped silkscreen. |
| `devices/bus-tag-reader/kicad-rev-b/bus-tag-reader-rev-b.dsn` and `routing/bus-tag-reader-rev-b.ses` | New routing problem/session for this component set and outline; the old Rev A session is not used. |
| `tools/check_bus_tag_reader_revb_pcb.py` | Checks actual PCB references, pad nets, DNP flags, outline, holes, two-layer stack targets, mounting/antenna exclusions and the required wide pass-through paths. Its in-memory neckdown probes test the path guard. |
| `devices/bus-tag-reader/rev-b-packet/board-design/mechanical/build_guard.py` and `parameters.json` | Editable CadQuery guard, captive slider, front/rear frame and C3 retainer, using explicitly provisional component-stack and manufacturing values. |
| `devices/bus-tag-reader/rev-b-packet/board-design/mechanical/` | STEP/STL parts and assembly, nominal BUS/SERVICE views and `cad-checks.json`; physical interlock validation remains false. |
| `tools/export_bus_tag_reader_revb.py` | Runs the Rev B circuit/board/ERC/DRC/parity gates, then exports current schematic/board reviews, STEP, Gerbers, drills and fitted-reference placement/BOM data. Paste layers use an explicit DNP-excluded variant; native copper remains unchanged. |
| `tools/build_bus_tag_reader_hardware_bundle.py` | Packages native CAD, local libraries, mechanical source, exports, BOM and reproduction dependencies. Requires successful current digital status and matching source hashes before building the hardware ZIP. |

All six pass-through contacts remain independent of local device power and
firmware. The complete mapped power/return pair has a provisional 5 A design
target, separate from the local 0.3 A input allocation. Trace width, copper
weight and a zero-error DRC result do not establish that current rating. The
final test phase records allowed voltage drop and temperature rise from the
selected components, assembly and printer/cable budget.

Review the final routed copper, not only pad assignments: keep the RS-485 tap
short without termination or bias; preserve converter input and bootstrap
loops, thermal-pad/ground stitches and output-capacitor returns; prevent
load-current branches from attaching to a narrow feedback-sense route. Keep
switching copper away from NFC, the module antenna and the bus input pair.
Both copper layers retain the standard mounting restrictions and the selected
socket’s antenna rule area.

The captive BUS/SERVICE mask, fixed tunnels, guides, stops and positive module
retention are part of the assembled device. Each individual bus plug must trap
BUS before first electrical contact and until last break; USB must similarly
trap SERVICE. Detents, flexible wires and a presumed bulky boot do not provide
that exclusion. The bare PCB alone is not the complete interlocked assembly. The modeled q = 8 mm neutral position permits deliberate retainer/front-cover release; final M7/M9/M10 qualification must confirm that no electrically connected cable permits entry into that release interval.

Nominal solid validity, STEP reimport, mesh integrity, sampled collisions and
reference-gauge intervals are digital CAD evidence only. The actual cable
sweeps, retention forces, per-port transverse deadbands and blocked-port axial
margins remain final physical acceptance work.

**Digital acceptance evidence:** current schematic/PCB parity and DRC reports,
board-contract/path checks, routed-copper review, nominal mechanical checks,
rendered drawings and an independently extracted/opened archive. Fabrication
exports are labeled **unreleased fabrication candidates** until the applicable
release gates below close.

## 4. Separate dedicated firmware dependency

A dedicated device firmware target is a separate dependency, **not implemented by this hardware-file correction**. Firmware belongs in the separate `Spoolwarden` software repository. The existing
reader is a useful source, not an already implemented bus-reader target. The
inspected files are `reader/platformio.ini`, `reader/src/main.cpp`,
`reader/src/reader_config.h` and `reader/src/reader_state.h`.

Add a dedicated `bus-tag-reader` build environment and board configuration.
Preserve the existing USB-reader environment's behavior. Update hardware
`catalogue.xml` only when its firmware source paths and target actually exist.
New modules such as `reader/src/bus_capture.cpp` and
`reader/src/bus_power_mode.cpp` are proposed implementation targets, not files
already supplied by this packet.

The existing `reader_config.h` assigns PN532 IRQ to GPIO7 and reset to GPIO10;
`reader_state.h` constructs `Adafruit_PN532` using both. The bus target must use
a verified I²C transport that does not claim these unwired pins. Remove both
claims before using GPIO7 as the detector; merely reconfiguring its pin mode
later is insufficient. Leave GPIO10 unused.

Implement service mode from the presence input as described in the electrical
packet. A low level is a mode hint, not a peripheral power-good assertion.
Debounce startup, tolerate a missing or failed peripheral rail, and keep the
service console responsive when PN532/OLED are unpowered. Do not make firmware
responsible for U7's power-off isolation or for USB exclusion.

Acquire UART1 on GPIO20 at 1,228,800 baud, 8E1, with no TX assignment. Use a
bounded receive path independent of NFC polling, OLED refresh and Wi-Fi request
latency. Record UART errors, ring-buffer overruns, configured/achieved baud,
timestamps and buffer sequence ranges. Test raw capture integrity separately
from any decoder's interpretation.

Live export uses Wi-Fi in bus mode. Specify buffer capacity and overwrite policy
and test export under simultaneous NFC/Wi-Fi activity. RAM-only capture is lost
when bus power is removed; USB service must not suggest it can recover that
data. Nonvolatile capture, if later implemented, needs its own persistence,
capacity and interruption tests before appearing in user-facing instructions.

**Dependency completion evidence:** a reproducible dedicated firmware build, original-reader
regression result, GPIO ownership review, repeatable UART fixture captures,
service-mode behavior and measured capture/export limits.

The hardware-file implementation and its AI checks continue independently of
this software dependency. Do not ask the owner to run a firmware-dependent
physical case until a reproducible dedicated target, fixture procedure and
necessary data/export path exist. E4’s service behavior, E6’s mode handling,
E7–E10 and any representative application-load portions of E3/E11 remain
queued behind that dependency. Hardware-only portions of those cases are not
a reason to request a premature partial user-testing round.

## 5. Final-phase parts and measurement preparation

**Execution classification: `USER_FINAL / NOT_RUN / QUEUED_FOR_FINAL`.**
This section is performed only after the entire authorized hardware
implementation and available AI verification. It records how candidate CAD
parameters become qualified release dimensions; it is not a prerequisite for
creating or completing the supplied CAD.

At that final phase, identify the purchased C3, socket strips, bus headers and
every supported cable family. Record manufacturer, seller, orderable part,
board revision, photographs and sample identifiers. For the C3, confirm all 16
header positions, row pitch/separation, native USB orientation, reset/boot
access, regulator identity and the header-5V-to-VBUS connection. Measure the
socketed stack, mating pin lengths and allowable lift/tilt. Qualify the module
regulator’s input/output limits and MCU-domain load; the reference schematic
is not a certificate for another clone. If male headers are not supplied with
the selected module, account for them explicitly in procurement.

With no printer or USB host attached, qualify connector mating, latches and
the complete intended cable map. Reconcile the connector footprint/body-width
and board-edge assumptions recorded in the mechanical packet. Keep R40–R43
unpopulated until that map and the applicable electrical conditions are
qualified; provisional raw-contact numbering is not population evidence.

Measure first electrical make and last electrical break separately for the
relevant contacts. Record the smallest rigid plug sections and largest full
plug envelopes, including supported right-angle and low-profile cables. Define
the supported cable list, insertion angles, test forces, manufacturing
allowances, wear-cycle requirements and measurement uncertainty before the
contact-exclusion tests. Unmeasured cable shapes do not inherit a fit claim.

**Final-phase preparation evidence:** identified samples, verified cable map,
measured module/socket/connector data, frozen test limits and a parameter record
that distinguishes measurements from remaining unknowns. Manufacturing release
uses the confirmed layout interpretation and qualified geometry. No printer
connection is inferred from a documentation or CAD consistency check.

## 6. Final user qualification matrix

**Every E1–E13 and M1–M11 row below has owner/phase `USER_FINAL`, result
`NOT_RUN`, and execution state `QUEUED_FOR_FINAL`.** These case definitions are
retained for one consolidated final test checklist after implementation and AI
verification. They are not instructions to begin testing now. Firmware-dependent
cases remain queued until the separate dependency in section 4 is ready.

The final checklist starts with unpowered inspection/continuity and an isolated
current-limited supply. Powered fault measurements use bench fixtures, not a
printer or USB host. Complete contact-exclusion qualification before tests that
attach those external systems. Record sample IDs, PCB/BOM/firmware revisions,
instruments, numeric limits, raw traces and pass/fail for every executed row.

### Electrical and functional tests

| ID | Setup and stimulus | Required observation/evidence |
|---|---|---|
| E1 | Initial assembly inspection and continuity, all six DNP positions empty | Correct 60-reference design; R40–R43 and R27/R28 omitted; no shorted rails; all six through contacts map one-to-one with no cross-connection. Document connector viewpoint. |
| E2 | Qualified module alone, socketed and retained | Correct 16-contact map; measured VBUS/header topology; correct regulator identity and 3.3 V behavior; no unqualified socket-height or pin-length substitution. |
| E3 | Local branch bench supply; stepped load up to the packet allocations | Record input range, start/stop waveforms, all four rails, ripple, inrush, steady draw and brownout behavior. Rails remain within the selected parts' allowed operating limits under the declared load/ambient conditions. |
| E4 | USB-only service with both Bambu ports empty | MCU domain works; PN532/OLED/buzzer remain unavailable. Measure reverse current and voltage on `BUS_5V`, `3V3_PERIPH` and the bus-side branch; compare with selected parts' worst-case leakage and reject unintended functional powering. |
| E5 | Power either 3.3 V domain while the other is off; then ramp both in either order | No phantom-powered MCU/peripherals or forbidden input voltage. U7 isolation works independently of GPIO7/firmware. Receiver RO never has an independently powered source driving an unpowered MCU domain. |
| E6 | Sweep `BUS_5V` slowly through startup/shutdown and interrupt it | Record the detector's actual transition and chatter. Confirm high in USB-only service, low with normal bus supply, and robust mode handling; do not relabel the MOSFET threshold as power-good. |
| E7 | I²C through U7, actual NFC/OLED modules, 100 kHz initially | Record both-side pullup values, rise times and low levels; demonstrate module threshold margin and reliable transactions. Fit R27/R28 only if measured pullups require them. |
| E8 | Known UART fixture plus scope/logic-analyzer reference; MCU reset and application activity | Capture known streams with explicit error/overrun accounting. DE/D remain hard low; no device-driven bus pulse, termination or bias network. Measure unpowered/powered tap loading. |
| E9 | Reader scan, display, encoder, buzzer and Wi-Fi traffic together | No resets, NFC malfunction or unreported capture loss. Demonstrate stated buffer/export capacity and mark any controlled overwrite or UART overrun. |
| E10 | Wi-Fi export, then bus power removal and USB service | Previously exported file is intact. RAM data is unavailable after the power interruption; firmware and instructions represent that accurately. |
| E11 | Local worst-case load and declared maximum ambient in final enclosure | Confirm the 5 W local design ceiling and provisional 0.3 A steady input allocation, with inrush separately assessed. Record regulator, diode, fuse, inductor, socket and enclosure temperatures with uncertainty and required rating margin. |
| E12 | Separate through-path load on the mapped power/return pair up to the 5 A design target | Measure end-to-end voltage drop, connector/trace temperature and terminal stress. Meet the predeclared printer/cable voltage-drop and thermal limits; no local branch fuse or thin tap is part of that through-current path. |
| E13 | Bench-only branch overload/reverse polarity and shutdown tests within selected part limits | F1/D1/D2 and converter behavior match the specified protection envelope; no claim of fuse current limiting. Record the qualified F1 assembly profile and physical inspection. |

E11/E12 require the input range, ambient, permitted rail bands, allowable voltage
drop, temperature limits and measurement uncertainty to be recorded before
testing. Derive them from the frozen components, module, enclosure and printer
budget. Missing numeric limits are an open release condition, not a passing
result. Do not substitute absolute-maximum limits for normal operating limits.

### Mechanical and contact-exclusion tests

In the final phase, use an isolated continuity fixture to record electrical
make/break against insertion depth and slider position. Test unpowered; repeat
under declared operating/abuse forces, worst-case tolerances, wear allowances
and permitted angles. The common `USER_FINAL / NOT_RUN / QUEUED_FOR_FINAL`
classification above applies to every row.

| ID | Configuration | Acceptance |
|---|---|---|
| M1 | J1 alone, fully inserted; J2 empty | J1 independently traps BUS. USB cannot make any relevant electrical contact. |
| M2 | J2 alone, fully inserted; J1 empty | J2 independently traps BUS. USB cannot make contact. |
| M3 | Each bus plug separately, from first make through partial insertion and withdrawal | Its rigid section traps BUS before first contact and remains trapping until the last relevant contact opens. Test first make and last break, not just latch engagement. |
| M4 | Both bus plugs inserted; withdraw either first | The remaining plug continues to trap BUS throughout its electrically connected stroke. |
| M5 | USB first, both Type-C orientations; attempt J1 and J2 separately | USB traps SERVICE before first contact and until last break; neither bus connector can make contact. |
| M6 | Each bus plug first; attempt USB at both orientations and declared angles | USB remains blocked with the required axial margin; no thin-plug or angled bypass. |
| M7 | Every intermediate slider position, partial insertion of multiple plugs | No combination closes USB and any bus contact simultaneously. No intermediate position admits both port types. |
| M8 | Smallest rigid plugs, largest overmolds, supported angled cables, tolerance and worn states | Both port types work in their allowed state; both per-port transverse deadbands stay positive; blocked-port axial margin remains at least 1.0 mm after uncertainty/deflection. |
| M9 | Cable insertion/extraction, module lift/tilt, partially seated module | Retainer prevents module extraction or guard bypass; a partially seated module cannot be accepted as completed assembly. |
| M10 | Guide/end-stop loads and normal connected operation | Slider, guard and module retention remain captive; detents are not relied upon for exclusion. Record force and wear-cycle limits and results. |
| M11 | Final board/fixture, all six screws and full cable/latch sweeps | Hole/body reserves, tools, release latches, cable bends and antenna keepout are clear; terminals are not held under lateral load. |

The measurable contact invariant is
`C_USB AND (C_J1 OR C_J2) = false` for all tested insertion and slider positions.
For each bus port separately, report positive remaining transverse deadband
`D_i > 0` after worst-case allowances. For every blocked port report
`d_first_contact_min - d_block_max >= 1.0 mm`, including measurement uncertainty.
These are acceptance requirements, not achieved results or universal connector
guarantees. Use swept-solid checks in addition to the simplified equations.

## 7. Release gates and evidence ownership

The gate IDs and conditions remain unchanged. A completed hardware ZIP is an
engineering handoff; it does not by itself close the physical or firmware
release gates. G2 is supported by the actual circuit evidence. G3/G8 have
digital portions supported only by current reports/archive checks and physical
or firmware portions that remain open. All user-participation portions of
G1 and G3–G8 are `USER_FINAL / NOT_RUN / QUEUED_FOR_FINAL`; G6 also retains the
separate unimplemented firmware dependency.

| Gate | Measurable condition for closing it |
|---|---|
| G1 — purchased assembly | Exact module/socket/header/cable identities frozen; no unmeasured stack/connector parameter used as a released dimension; supported cable list recorded. |
| G2 — circuit integrity | All 60 implemented references and every pin net reconcile; six expected DNP positions; ERC passes; independent topology mutations are rejected. |
| G3 — board implementation | 89 × 52 mm outline and six standard hole coordinates/drills match the model; M3 radius 3.5 mm and M2 radius 2.5 mm exclusions prohibit pads, tracks, vias and zone fills on F.Cu and B.Cu; 1.6 mm thickness target and actual tolerance/fit verified; new stackup/routing documented; DRC reports no unresolved violations/unconnected items/parity issues; current-path guard passes. |
| G4 — mechanical exclusion | M1–M11 pass with traceable samples/forces/tolerances; both `D_i > 0`; all required axial margins at least 1.0 mm; no contact-overlap event; retainer and guard included in the shipped assembly. |
| G5 — power and thermal | E3–E7 and E11–E13 meet limits declared before testing; no prohibited backfeed or phantom powering; module regulator remains stable; 5 A is claimed only if the complete through path passes its load test. |
| G6 — functional/firmware | Dedicated firmware target builds; GPIO7 ownership is exclusive and GPIO10 unused; E8–E10 pass; capture limits and RAM-loss behavior are documented accurately. |
| G7 — qualification links | Initial factory BOM/stencil keeps R40–R43 DNP. Any later fitted-link assembly variant requires the signed-off physical cable map and a recorded variant/BOM change; default files must not silently populate them. R27/R28 population follows measured I²C needs. |
| G8 — reproducible release | CAD, source generators, BOM, fabrication outputs, guard/retainer files, firmware identity and qualification record identify the same revision. Existing printer-station/intake-panel files remain unchanged and their checks still pass. |

Keep current digital evidence in
`devices/bus-tag-reader/rev-b-packet/board-design/reports/`, identifying the
checked source hashes and tool versions. `cad-status.json` is written only
after the export pipeline’s mandatory CAD gates succeed; absence, stale hashes
or a failed command must not be represented as a pass. The all-severities ERC
report retains the exact U6 ST-ground exception for review.

When final physical work is actually performed, add dated records and raw
traces under `devices/bus-tag-reader/qualification/rev-b/`, with a concise
Rev B index. Preserve historical Rev A evidence rather than replacing it with
unperformed results. The Rev B packet and hardware file guide are the current
instructions for this new implementation; older device-level circuit pages
and original generators remain historical references until explicitly updated.

### Reproduce the digital hardware package

Run from the repository root or the equivalent root retained in the extracted
hardware archive. KiCad 10 and its standard libraries are required. The board
commands need Python with `pcbnew`; `/usr/bin/python3` is the executable in the
current Linux environment. Mechanical generation uses a CadQuery 2.7 environment.

```sh
python tools/generate_bus_tag_reader_revb.py
/usr/bin/python3 tools/generate_bus_tag_reader_revb_pcb.py
python tools/check_bus_tag_reader_revb.py --self-test
/usr/bin/python3 tools/check_bus_tag_reader_revb_pcb.py --self-test
python devices/bus-tag-reader/rev-b-packet/board-design/mechanical/build_guard.py
python tools/export_bus_tag_reader_revb.py
python tools/check_bus_tag_reader_packet.py
python tools/build_bus_tag_reader_packet.py
python tools/build_bus_tag_reader_hardware_bundle.py
```

Regenerate the schematic before the PCB: PCB generation applies its local
footprint presentation and rules after the schematic libraries are prepared.
Normal PCB regeneration imports the included Rev B session. `--unrouted`
creates a new routing input deliberately and does not produce a completed
routed handoff. Do not import the old Rev A session. After any electrical,
mechanical or routing change, rerun the affected checks and rebuild exports;
packaging rejects stale digitally checked source hashes.

The export script runs schematic ERC with unexcluded error/warning enforcement,
PCB DRC with schematic parity, actual-netlist reconciliation and the PCB
contract/path checker before producing fabrication candidates. Review the
rendered schematic, top/bottom copper, assembly views and mechanical exports,
then verify archive integrity, hashes and dependencies after extraction.
A generated image or STEP file alone is not a complete review.

In a full repository checkout, keep the existing regressions, including
`python -m pytest tests -q`, owner-data/paper checks and other-device
ERC/protoboard/parity checks. Retained Rev A guards in CI remain historical
regressions; additive Rev B guards must invoke the new paths above. The packet
checker verifies document/contract consistency and its baseline/mutation
cases. It is distinct from the actual exported-netlist and PCB checks and does
not establish analog performance or physical fit.

The complete output is
`devices/bus-tag-reader/bus-tag-reader-rev-b-hardware.zip`. It contains native
CAD, maintained libraries and generators, BOM, mechanical source/exchange
files, review evidence and unreleased fabrication candidates. The packet PDF
and documentation-only ZIP remain companion outputs. Dedicated firmware,
physical fabrication and the final E/M qualification results remain separately
identified work; no completed user test or manufacturing release is claimed.
