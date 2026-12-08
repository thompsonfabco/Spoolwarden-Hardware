# Rev B implementation and release plan

**This is work to perform, not a record of completed fabrication or testing.**
The current deliverable is a coherent design packet. The existing routed
KiCad project and its verification record describe Rev A. Their passing results
do not qualify this socketed controller, power architecture or mechanical
interlock.

Use [electrical.json](electrical.json) as the circuit contract,
[bom.csv](bom.csv) as its replacement carrier BOM,
[power-and-interfaces.md](power-and-interfaces.md) for power/firmware behavior,
and [mechanical.json](mechanical.json) with [mechanical.md](mechanical.md) for
geometry, tolerance equations and unresolved measurements. This plan does not
repeat those pin maps or primary-source tables.

The primary design is a **custom 89 × 52 mm, two-layer carrier with the standard
six-hole pattern, a socketed C3 and all three ports facing the same long edge**.
The mechanical packet records that this interpretation of “standard
protoboard layout” is not yet user-confirmed. Resolve that interpretation before
freezing fabrication geometry. Its literal-ElectroCookie appendix is a
feasibility note, not a second released architecture or a second BOM.

## 1. Freeze the purchased parts and the mechanical inputs

Procure samples before assigning the module USB face, installed height or
interlock contact margins. Record manufacturer, seller, orderable part, board
revision, photographs and sample identifiers for the C3, both socket strips,
bus headers and every supported cable family.

For the C3, confirm all 16 header positions, row pitch/separation, native USB
orientation, reset/boot access, regulator marking and the header-5V-to-VBUS
connection. Measure the actual socketed stack and its allowable lift/tilt.
Determine regulator input/output limits and qualify its MCU-domain load; the
reference SuperMini schematic is not a certificate for a different clone.
Freeze male-pin and female-socket mating dimensions together. If the selected
module arrives without male headers, add those parts to procurement explicitly.

For the bus connectors, verify mating and latch operation with real Bambu
cables and map the complete intended cable chain with no printer or USB host
attached. Reconcile the footprint/body-width discrepancy and local-board-edge
constraint identified in the mechanical packet. Do not populate R40–R43 on the
basis of the provisional raw-contact numbers alone.

Measure first electrical make and last electrical break separately for every
relevant contact. Obtain the smallest rigid plug sections and largest complete
plug envelopes, including supported right-angle and low-profile cables. Define
the supported cable list; an untested cable shape must not silently inherit a
fit claim. Freeze test forces, allowed insertion angles, manufacturing
tolerances, wear-cycle requirement and measurement uncertainty before testing
the gate.

**Exit evidence:** identified samples; measured module/socket/connector data;
verified cable map; an agreed layout interpretation; and a mechanical parameter
record with explicit remaining unknowns. No prototype-to-printer connection is
authorized by a successful document consistency check.

## 2. Implement the actual Rev B schematic and its checks

Keep the Rev A source revision identifiable in Git, then replace the bus-reader
implementation on its own development branch. Do not alter
`devices/printer-station/`, `devices/intake-panel/` or their enclosure designs.
Their existing hardware/firmware references remain regression baselines.

| Repository target | Concrete change |
|---|---|
| `tools/generate_bus_tag_reader.py` | Replace the integrated-module/USB-switch circuit with the 60-reference contract. Adapt packet data into the generator's schema; do not blindly copy JSON with different coordinate/UUID requirements. Keep full physical pin maps and DNP fields. |
| `tools/bus_tag_reader_drawing.py` | Draw readable module, source-isolation, presence-detector and separated I²C-domain circuits; retain explicit source/rail labels. |
| `devices/bus-tag-reader/kicad/bus_tag_reader.kicad_sym` | Add a 16-contact socketed-C3 assembly symbol with carrier pad numbering; verify U6/U7 pin functions against their exact packages. |
| `devices/bus-tag-reader/kicad/bus-tag-reader.kicad_sch` | Replace the old sheet hierarchy and bus-reader controller connections. |
| `devices/bus-tag-reader/kicad/controller.kicad_sch` | Socketed U1, C22/C23 and the new GPIO allocation; remove the external reset/boot/strap group. |
| `devices/bus-tag-reader/kicad/power.kicad_sch` and `logic-power.kicad_sch` | Preserve the retained front-end part selections; rename the buck rails and make the AP63203 output exclusively `3V3_PERIPH`. Hardware qualification remains pending. |
| `devices/bus-tag-reader/kicad/user-interface.kicad_sch` | Put U7, its two rail bypasses, MCU pullups and peripheral-side DNP pullups between the correct domains; keep the distinct NFC/OLED harness ordering. |
| New `devices/bus-tag-reader/kicad/source-isolation.kicad_sch` | U6 with CE tied to VOUT and ST grounded; C30/C31; Q2/R32/R33/R34 repurposed as bus-supply presence. Remove `usb-service.kicad_sch` from the active hierarchy. |
| `devices/bus-tag-reader/kicad/components.json` | Regenerate from the implemented schematic source. Expected circuit count is 60; procurement-only module/socket rows are not extra circuit symbols. |
| `devices/bus-tag-reader/check_design.py` | Replace Rev A's integrated-controller and USB-switch assertions with independent checks on the actual exported Rev B netlist. Update catalogue generation as well as checking. |
| `devices/bus-tag-reader/catalogue.xml`, `bom.csv` and `power-bom.csv` | Reconcile active interfaces, all 60 references, six DNP positions, selected parts and independent power domains against the implemented circuit and packet. |

The old checker currently expects the integrated module, `3V3`, `5V_LOCAL`, J7
and U5. Its success cannot be reused by changing only an expected count.
Check the exported netlist against the packet and against independent invariants:
six one-to-one through contacts, local fuse outside the trunk, four initially
open qualification taps, no receiver TX path, U6 reverse-current connection,
two separate regulator outputs, correct U7 domains/EN, and GPIO7 detector
connectivity. Null pins must remain individually unconnected.

Make fault injections demonstrate that these checks reject concrete failures:
a swapped downstream contact; a fuse in the through path or bypassed local
fuse; a populated qualification tap; an MCU-controlled DE; a new terminator or
bias network; U6 CE grounded; joined 3.3 V outputs; U7 EN assigned to the MCU
rail; receiver power moved to the peripheral domain; or a direct 5 V connection
to GPIO7. Assert the intended receiver-output series path and unused carrier
GPIO21. Run these mutations in temporary/in-memory copies.

**Exit evidence:** readable Rev B schematic, regenerated component manifest,
matching full BOM, passing ERC and exported-netlist checks with the stated
mutations rejected. Record actual tool versions and output; do not carry the
old result text forward.

## 3. Co-design the PCB, socket retention and interlock

Resolve the unknown Y/Z positions and installed heights in the mechanical packet
before routing the front-edge region. Its J1/USB/J2 lateral coordinates and
16 mm slider travel are starting values, not measured acceptance results.
Generate a real three-dimensional assembly with the actual socket stack, bus
headers, cable mating/withdrawal sweeps, all mounting screws, antennas, latches
and enclosure walls.

Use positive module retention and a captive BUS/SERVICE mask with fixed tunnels,
two guides and hard end stops. Each individual bus plug must trap BUS before
its first electrical contact and until its last contact opens. USB must do the
same for SERVICE. Detent friction, flexible wires and an assumed bulky cable
boot are not the exclusion mechanism. The bare PCB is not a compliant assembled
device without its guard and module retainer.

| Repository target | Concrete change |
|---|---|
| `tools/generate_bus_tag_reader_pcb.py` | Replace old placement, outline, hole layout and stackup with the new 89 × 52 mm design. The current generator still describes a 100 × 70 mm board and defaults to the old routing session. |
| `devices/bus-tag-reader/kicad/bus-tag-reader.kicad_pcb` and `.kicad_pro` | New two-layer, 2 oz outer-copper target; exact six mounting holes and 3.5/2.5 mm M3/M2 copper exclusions; qualified socket/port geometry; separate rail zones; new constraints and routing. Finished thickness target is 1.6 mm; freeze tolerance and verify actual thickness/fit before release. |
| `kicad/spoolwarden.pretty/ESP32-C3_SuperMini_Socket.kicad_mod` | Treat as the existing shared pad-map reference. If measured body/USB or mating details require a corrected footprint, create a device-local qualified variant under `devices/bus-tag-reader/kicad/bus-tag-reader.pretty/` and update the bus device only. |
| `tools/bus_tag_reader_power_routes.py` | Rework regulator loops and current paths for new placement and two layers; old segment/via coordinates and old internal planes cannot be inherited. |
| `devices/bus-tag-reader/check_pcb.py` | Derive and enforce the new through-path and local-power geometry; cover pads, neckdowns, vias, zones and actual layer stack. Add mutations that narrow a required path or introduce an unqualified layer transition. |
| `devices/bus-tag-reader/kicad/bus-tag-reader.dsn` and `routing/bus-tag-reader.ses` | Generate a new routing problem/session after placement. Do not load the old session into the new outline or component set. |
| New `enclosures/bus-tag-reader/` | Add editable guard/retainer CAD and released STEP/3MF outputs only when measured geometry is frozen. Include the fixed escutcheon, mask, module retainer and mounting/retention hardware in the assembly BOM. |
| `tools/export_bus_tag_reader.py` | Remove the old hardcoded 104 × 79 mm review viewport/antenna-overhang assumption; export bounds appropriate to the new board and assembly. |

Route all six through contacts independently of local device power or firmware.
The provisional 5 A through-current target applies to the complete qualified
power/return path and connector chain. It is separate from the local 0.3 A
input allocation. Establish permitted voltage drop and thermal rise from the
printer/cable budget and selected materials before layout acceptance; an old
track width or a zero-error DRC report is not a 5 A rating.

Give the RS-485 tap short branches without termination or bias. Place the two
converter loops and bypass networks according to their component guidance;
keep switching currents away from NFC, the antenna and the bus input pair.
Verify antenna clearance with the actual retained module and final guard.

**Exit evidence:** new schematic/PCB parity and DRC results, current-path review,
reviewed 3D assembly and a dimensioned gate prototype. Record the two transverse
deadbands separately and the blocked-port axial margins; all measured gate
results are still required before a compliant assembly is claimed.

## 4. Implement a distinct firmware target

Firmware belongs in the separate `Spoolwarden` software repository. The existing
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

**Exit evidence:** a reproducible dedicated firmware build, original-reader
regression result, GPIO ownership review, repeatable UART fixture captures,
service-mode behavior and measured capture/export limits.

## 5. Prototype qualification matrix

Start with an isolated current-limited supply and an unpowered continuity jig.
Perform powered fault measurements on the bench, not on a user's printer or
USB host. Complete the contact-exclusion tests before permitting any test that
attaches those external systems. Record sample IDs, PCB/BOM/firmware revisions,
instrument details, limits, traces and pass/fail for every row below.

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
drop, temperature limits and measurement uncertainty to be written down before
the test. Derive them from the frozen components, module, enclosure and printer
budget. Missing numeric limits are an open release gate, not a passing result.
Do not substitute absolute-maximum component limits for normal operating limits.

### Mechanical and contact-exclusion tests

Use an isolated continuity fixture to record contact make/break versus insertion
depth and slider position. Test unpowered; repeat under the declared operating
and abuse forces, worst-case tolerances, wear allowance and permitted angles.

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
These are project acceptance requirements, not results already obtained or
universal connector guarantees. Use swept-solid checks in addition to the
simplified equations.

## 6. Release gates and evidence ownership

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

Store dated qualification records and raw traces in a new
`devices/bus-tag-reader/qualification/rev-b/` evidence set, with a concise index
in `devices/bus-tag-reader/verification.md`. Replace the old record only when the
new evidence exists; keep historical Rev A results explicitly identifiable.

Update `devices/bus-tag-reader/guide.md`, `design-notes.md`, `power-design.md`,
`diagnostics.md`, `usb-service.md` and `validation.md` from the implemented and
qualified design. A service-mode page must describe MCU-only USB power rather
than the former bus-only USB switch. Export fresh review drawings under
`devices/bus-tag-reader/images/`; review actual rendered pages and board views.

Replace the retained Rev A CAD guards in `.github/workflows/check.yml` only
after the replacement checks exercise the new circuit and PCB. Existing
repository tests, owner-data checks, paper checks and other-device
ERC/protoboard/parity checks remain applicable regressions. The additive
`tools/check_bus_tag_reader_packet.py` check already reconciles the Rev B
references, pin/net parity, counts, DNP intent, socket geometry and standard
mounting constants. Its eight fault-mutation/baseline tests check that contract;
they do not establish analog performance, CAD correctness or physical fit.

After the generators and checks are adapted, the following commands are useful
parts of verification; running the current legacy versions only verifies Rev A:

```sh
python devices/bus-tag-reader/check_design.py --self-test
/usr/bin/python3 devices/bus-tag-reader/check_pcb.py --self-test
kicad-cli sch erc --exit-code-violations devices/bus-tag-reader/kicad/bus-tag-reader.kicad_sch
kicad-cli pcb drc --schematic-parity --exit-code-violations devices/bus-tag-reader/kicad/bus-tag-reader.kicad_pcb
python tools/paper_check.py --kit path/to/Spoolwarden
python -m pytest tests -q
```

`tools/make_release.py` currently packages STEP/3MF files from `enclosures/`.
It does not automatically create a PCB manufacturing release. Add an explicit
revisioned fabrication bundle containing Gerbers, drills, assembly drawings,
placement/BOM data, stackup/fabrication notes and qualification status when
those outputs exist. Keep the implementation packet visibly distinct from
that manufacturing bundle.

The present packet's JSON/CSV reconciliation is complete, but it establishes
only internal document consistency. New Rev B KiCad implementation, firmware,
mechanical fabrication and the electrical/contact-exclusion matrices above
remain pending.
