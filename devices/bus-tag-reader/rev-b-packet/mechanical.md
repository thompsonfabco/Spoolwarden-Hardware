# Bus Tag Reader Rev B — mechanical design packet

**Status: engineering design packet for a custom 89 × 52 mm carrier.** This packet interprets “standard protoboard layout” as the standard board outline and six mounting-hole positions. That is an explicit design interpretation, not a user confirmation. The carrier uses custom copper and a socketed C3; the literal ElectroCookie alternative is a conditional appendix, not a second released build. Connector depth, installed heights and interlock details remain parameters until the specified parts and cable samples are measured. Editable engineering CAD is now included in the hardware bundle, using explicit candidate values where measurements are missing. It is not a manufacturing release and does not claim a validated USB interlock or a fit in an existing complete enclosure. Machine-readable inputs and unresolved parameters are in [mechanical.json](mechanical.json).

The assembled device uses one **captive BUS/SERVICE slider**. In BUS position, both Bambu connector mouths are accessible and the installed Super Mini's USB mouth is covered. Either Bambu plug alone must prevent movement to SERVICE. In SERVICE position, USB is accessible and both Bambu mouths are covered; an inserted USB plug must prevent movement to BUS. A disconnected, unpowered device must enforce the same behavior. No software state or power detector participates in the interlock.

## Board and coordinate system

Use the repository's full-size outline: **89 × 52 mm**, with the top-left corner as `(0, 0)`, +X toward column 30, +Y toward row A, and +Z above the component side. The selected custom carrier has a **1.6 mm nominal finished-thickness target**. Fabricator thickness tolerance and actual measured thickness remain unset until specified and verified. Molex's header drawing recommends 1.57 mm / 0.062 inch; check the selected stackup's permitted range, retention peg fit and solder-tail protrusion before release. [M1] Actual stock ElectroCookie thickness is a separate procurement measurement for the conditional appendix.

The hole positions come from [the hardware standard](https://github.com/thompsonfabco/Spoolwarden-Hardware/blob/design/bus-tag-reader/standard.md). Copper exclusions follow the board-level rule areas in the existing [printer-station PCB](https://github.com/thompsonfabco/Spoolwarden-Hardware/blob/design/bus-tag-reader/devices/printer-station/kicad/printer-station.kicad_pcb) and [intake-panel PCB](https://github.com/thompsonfabco/Spoolwarden-Hardware/blob/design/bus-tag-reader/devices/intake-panel/kicad/intake-panel.kicad_pcb), independently of the literal-protoboard body and wire clearances.

| Hole | X, mm | Y, mm | Drill, mm | Custom PCB copper-exclusion radius, mm |
|---|---:|---:|---:|---:|
| H1, M3 | 7.750 | 26.000 | 3.2 | 3.5 |
| H2, M3 | 81.250 | 26.000 | 3.2 | 3.5 |
| H3, M2 | 5.375 | 8.250 | 2.2 | 2.5 |
| H4, M2 | 83.625 | 8.250 | 2.2 | 2.5 |
| H5, M2 | 5.375 | 43.750 | 2.2 | 2.5 |
| H6, M2 | 83.625 | 43.750 | 2.2 | 2.5 |

These radii are measured from the hole centres. New Rev B rule areas must exclude **pads, tracks, vias and copper fills on both copper layers**. The existing boards' mounting rule areas exclude tracks, vias and fills but permit pads; prohibiting pads is an explicit Rev B requirement. The [ElectroCookie footprint](https://github.com/thompsonfabco/Spoolwarden-Hardware/blob/design/bus-tag-reader/kicad/spoolwarden.pretty/ElectroCookie_Full.kicad_mod) supplies the outline and six NPTH holes, but contains no mounting copper rule areas. Importing that footprint alone does not implement these exclusions. The actual Rev B PCB implements these exclusions; its board checker and DRC are recorded with the hardware files. The NPTH drill centre is an intentional void in the annular no-pad rule area; enforced drill-to-copper clearance covers that void. No copper is permitted within the standard exclusion radius.

The M3 holes carry the existing mounting function; the M2 holes remain available. Copper exclusions do not replace three-dimensional screw-head, fixture, tool or cable clearance checks. The smaller component-body and wire-centre reserves used by the literal-protoboard renderer are listed separately in the appendix and must not be used as the custom carrier's copper limits. Fit inaccessible fasteners before installing the socketed module.

## Socketed controller requirements

Select the **ESP32-C3 Super Mini with the power row on the right when viewed from above with USB up**, using two 1×8 female sockets at 2.54 mm pitch and 15.24 mm between rows. The module remains removable. An S3 Super Mini is not a mechanically or electrically qualified drop-in option for this packet.

**Module retention is mandatory.** A screwed fixture or captive clip must hold the module fully seated and control lateral movement and tilt, so the native USB connector cannot be lifted or angled around the guard. Select socket and mating-pin part numbers and control their installed stack height. The retainer must leave the antenna region and required controls clear. Removal requires disconnecting all cables and releasing the fixture; pulling on USB must not extract the module.

NologoTech's primary dimension image shows an 18.00 × 22.50 mm PCB and 15.24 mm row separation; its README uses 22.52 mm length. Freeze the actual board vendor and revision and measure the installed part before assigning the native USB mating face or installed height. Its dimensions do not qualify another seller's clone. The repository socket footprint and protoboard renderer use conflicting longitudinal offsets, detailed in the appendix; neither is a measured USB envelope. Source: [manufacturer repository at commit bb8a46d2e65789ea287f21ef65e9d9b4587dacbe](https://github.com/NologoTech/ESP32C3-Supermini/tree/bb8a46d2e65789ea287f21ef65e9d9b4587dacbe), `Hardware/ESP32-C3尺寸图.png`.

## Selected packet layout: custom PCB in the standard outline

The custom **89 × 52 mm** carrier places both 3.00 mm-pitch Micro-Fit headers directly on its own PCB. Rotate the C3 so all three ports face the same long edge; custom copper does not contain the ElectroCookie's preconnected strips. The starting fabrication target is **two copper layers, 2 oz outer copper, 1.6 mm nominal finished thickness**, implemented in the separate Rev B CAD and checked against its own routing/DRC evidence. Current-path and thermal qualification remain open; no validation is inherited from the older board. Separate connector risers are unnecessary for this interpretation. All six contacts pass through on dedicated PCB current/signal paths; no protoboard power rail carries the passthrough.

| Candidate port | Mating direction | Axis X, mm | Nominal body X range, mm | Nominal gap to C3 body, mm |
|---|---|---:|---:|---:|
| J1 | Toward −Y | 20.00 | 13.675–26.325 | 9.175 |
| Native USB | Toward −Y | 44.50 | C3 body: 35.50–53.50 | — |
| J2 | Toward −Y | 69.00 | 62.675–75.325 | 9.175 |

The C3 socket footprint's candidate X origin is 36.88 mm at 0° rotation. Its engineering-CAD Y origin is provisionally 2.37 mm, placing the shared nominal module body front at Y = 0; this is a candidate placement, not a measured USB-face coordinate. The actual native USB mating-face offset remains unmeasured. Start both Micro-Fit front faces at the Y = 0 board edge and align the C3's measured USB face with the same blocking plane. The stock footprint's front-to-retention-peg distance is 4.60 mm, within Molex's 10.16 mm local-edge limit when the front is at the board edge. Confirm this against the actual ordered header and current manufacturer drawing. [M1][M3]

These nominal lateral positions leave room around the standard mounting holes, but socket heights, screw heads, full plug sweeps, antenna exclusion, controller wiring and the guard still require three-dimensional checks. The proposed 14/16/14 mm port apertures would have 9.50 mm lateral webs here. The board outline and hole pattern can match the standard while its electrical layout remains custom; this is not a hole-for-hole literal protoboard drawing. Current paths and thermal qualification belong to the custom carrier design, not to a protoboard rail assumption.

## Captive BUS/SERVICE slider

The selected custom carrier places the port row along X; the slider moves in Z and meets the rigid mating region of every plug. The conditional literal-build appendix would rotate the port row into Y. Parameterized three-dimensional candidate CAD, STEP/STL parts and nominal geometry checks are included in [the mechanical hardware files](board-design/mechanical/README.md). No passing physical test is claimed.

Do not infer physical exclusion from side-by-side cable boots. Molex specifies a 12.65 mm nominal six-contact header width but only a 9.85 mm bare mating housing width (+0.35/−0.25 mm). An inserted plug is therefore not inherently wider than an empty header, and these drawings do not define the OEM Bambu overmold. [M1][M2]

The mechanism consists of a fixed escutcheon and one translating mask. The escutcheon has three port tunnels aligned with the selected mating axes. It prevents angled access around the mask and hides windows that are not aligned with a port. The mask travels in Z, remains captive between two guides, and has positive end stops. The two hard end stops define BUS and SERVICE. A tuned compliant detent is not included in this candidate model; **the inserted connector's rigid body provides exclusion**, without relying on detent friction.

In BUS, the mask's J1 and J2 windows align with their tunnels and its solid USB land covers the USB mouth. In SERVICE, its USB window aligns with the USB tunnel and solid lands cover both bus mouths. Each bus plug independently traps the BUS position, including partial insertion before the first power contact closes. USB similarly traps SERVICE. The fixture must prevent removal of the slider or module while a cable remains connected; normal operation must not require a loose cap.

| Preliminary CAD input | Candidate value | Meaning and limitation |
|---|---:|---|
| Slider travel `T` | 16.0 mm | Starting value; must satisfy the constraints below after measurements |
| J1/J2 aperture width, along the port row | 14.0 mm each | Fit allowance, not a published plug or overmold dimension |
| J1/J2 aperture height, along Z | 14.0 mm each | Fit allowance; includes no proven latch or finger clearance |
| USB aperture width, along the port row | 16.0 mm | Fit allowance for the qualified cable set |
| USB aperture height, along Z | 10.0 mm | Fit allowance, not a universal USB cable envelope |
| Residual axial margin before first contact | At least 1.0 mm | Project acceptance target after tolerances and deflection; not a connector-standard guarantee |
| Mask thickness | 2.4 mm | Construction candidate only; material/process, stiffness, wear and force are unqualified |
| Guides and hard stops | Modeled in editable CAD | Candidate clearances are recorded in the mechanical parameters; manufactured fit and retention remain unmeasured |

The current fixed guard is **92 × 63 mm**, extending 1.5 mm beyond each PCB side; the thumb reaches 15 mm in front of the board edge. It attaches to the two front M2 holes. This is a fixture envelope, not a claim that the assembly fits an existing enclosure. Its neutral assembly position, q = 8 mm, allows deliberate retainer/front-cover release while both connector families are blocked in the nominal model. Final qualification must confirm that no electrically connected cable permits entry into that release interval.

The selected long-edge arrangement has 9.50 mm nominal material webs between the 14/16/14 mm apertures. This is a two-dimensional comparison, not a strength result or a complete case fit. The conditional literal-build arrangement is tighter and is evaluated separately in the appendix. Mask thickness, material, unsupported span, guide engagement, enclosure height and cable bend room must be solved together.

### Transverse movement constraint

Let `q = 0` be BUS and `q = T` be SERVICE. For a straight, centred insertion at the blocking plane, define:

- `H_i`: actual maximum aperture height for port `i`.
- `h_i`: smallest rigid plug cross-section height present at that plane while any relevant electrical contact remains closed, over the qualified plug set and the withdrawal stroke.
- `E_i`: the added movement permitted by positional tolerance, guide play, module tilt, wear, elastic deflection and permitted insertion angle, projected onto Z. Use worst-case bounds rather than nominal or statistical cancellation.

For each bus port `i`, the maximum possible movement with that plug present is bounded by `q_bus_max_i = (H_i − h_i) / 2 + E_i`. The earliest USB admission is bounded by `q_usb_min = T − (H_usb − h_usb) / 2 − E_usb`. Each port must separately satisfy:

`q_bus_max_i < q_usb_min`, for `i = J1` and `i = J2`.

Equivalently, `T > (H_i − h_i) / 2 + (H_usb − h_usb) / 2 + E_i + E_usb` for both bus ports. Define the remaining deadband as `D_i = q_usb_min − q_bus_max_i`; each independently trapped bus port must have `D_i > 0` after all worst-case terms. Report that remaining margin, not just a Boolean result. The 16 mm candidate is **not a passing result** while `h_i` and `E_i` are unmeasured. Nonrectangular profiles, latch motion and tilted insertion require swept-solid checks in addition to this simplified rectangular bound.

### Axial first-contact and release constraint

For each port, let insertion depth `d` increase toward full mating from a fixture datum. Measure `d_first_contact_min`, the earliest electrical contact across all samples, tolerance extremes and allowed approaches. Measure `d_block_max`, the greatest depth achievable against the closed guard under the specified operating force and worst permitted deflection. The blocked state must satisfy:

`d_block_max + 1.0 mm <= d_first_contact_min`.

Record USB VBUS, USB shell/ground and signal continuity separately, and all bus contacts; a conservative pass blocks before any electrical contact. A housing latch clicking, or a plug failing to seat fully, is not evidence of this condition.

Define `C_usb`, `C_J1` and `C_J2` as the measured contact states. For every slider position and partial insertion/withdrawal state, require:

`C_usb AND (C_J1 OR C_J2) = false`.

On withdrawal, each rigid plug must continue to obstruct the opposing mode until **all of its contacts have opened** and the residual margin has been established. Check insertion and withdrawal separately because their first/last contact depths can differ. A flexible wire or an unspecified cable boot must never be the only obstruction. If the chosen blocking plane falls behind a plug's rigid section before its contacts open, revise the plane and connector positions; increasing detent force does not resolve the failure.

## Final measurements required before manufacturing release

| Input to freeze | Minimum recorded evidence | Effect on design |
|---|---|---|
| C3 vendor and board revision | Board markings, photographs, PCB and USB receptacle dimensions | Establishes which module is supported |
| Native USB mating face | X, Y, Z datum, shell protrusion, mouth envelope and contact depths | Fixes USB tunnel and blocking surface |
| Two female sockets and mating pins | Exact part numbers, seated height range, fit, extraction and tilt behavior | Fixes installed Z and retention fixture |
| Module body and antenna | Measured body outline and source-backed antenna clearance | Resolves conflicting existing outline assumptions |
| J1/J2 headers on the selected carrier | Actual drawing revision, footprint, mating face, local board edge, finished thickness and local elevation | Resolves board-edge and main-board interference |
| Literal-build risers, when selected | Rear anchors, contact labels, terminations, individual boards and full sweep above main-board screws | Provides fixed ports without a rear bridge near the antenna |
| Passthrough on the selected carrier | Exact contact mapping, routed width and copper, return path, load and temperature qualification | Establishes the new current path; old-board checks do not apply |
| Bambu cable families | Actual compatible cable part/revision, rigid mating section, latch sweep, overmold, bend envelope, first/last contact positions | Qualifies each independently trapping bus port |
| USB cable families | Smallest rigid blocking section, largest admitted plug/boot, both orientations, intended right-angle adapters if supported | Prevents reliance on a convenient large USB boot |
| Guard manufacture | Material, minimum web, dimensional tolerance, guide play, stiffness under declared load, wear allowance | Supplies each `E_i` and establishes captive behavior |
| Complete enclosure | Standoffs, screw heads, tunnel approach, operating clearances, slider travel and insertion sweeps | Establishes actual case fit |

The current NologoTech documentation explicitly requires external 5 V and USB power to be used separately. This reinforces the physical exclusion requirement; it does not establish the power-path behavior of an unmeasured clone. [N1]

## Acceptance sequence

All tests below are **USER_FINAL / NOT_RUN / QUEUED_FOR_FINAL**. Perform them after the complete authorized implementation and available AI verification, using the final hardware-file checklist. Candidate CAD can be developed before these measurements; do not turn them into early requests for owner testing. Use an unpowered continuity fixture with sacrificial or appropriately rated test connectors, rather than the printer or a host computer as the contact detector. Observe the connector manufacturer's mating-cycle limits and handling requirements. [M2][M3]

| Case | Required observation |
|---|---|
| No cables, no power | Slider captive; only its intended end states and intermediate travel possible; inactive windows cannot be reached around the escutcheon |
| J1 alone, fully and partially inserted | USB cannot reach first electrical contact; J1 independently prevents SERVICE until its final contact opens |
| J2 alone, fully and partially inserted | Same independent test for J2; J1 need not be occupied |
| Both bus plugs | USB remains blocked; removing either one still leaves USB blocked by the other |
| USB first, each orientation | Neither J1 nor J2 can reach first electrical contact; USB traps SERVICE until its final contact opens |
| Either bus plug first, USB attempted | USB stops before first contact with the required residual margin |
| Intermediate slider position | No state admits USB contact concurrently with a bus contact; record worst observed margin |
| Smallest qualified plugs and allowed insertion angles | Slim or angled approaches do not bypass the solid land or tunnel |
| Largest qualified plugs and cable bends | Allowed ports mate, latch and release without moving the module, blocking the other bus port or loading terminals sideways |
| Tolerance extremes and wear | Repeat first-contact, withdrawal and trapping tests with maximum clearances, minimum rigid sections and a documented worn-condition allowance |
| Socket retention and module tilt | Cable insertion, extraction and declared abuse force do not unseat or lift the module past the guard; a partially seated module cannot masquerade as a completed assembly |
| Fasteners, adapters and board underside | All six hole reserves and installed screws are clear; full cable sweep clears the main board and breakouts |
| Contact detector trace | Record each contact's first make and last break against slider and insertion position, with force and measurement uncertainty |

Set the operating-force and wear-cycle limits from the selected connector and enclosure material data before running this sequence. Record those values and the tested cable set. Do not invent a successful force or cycle rating from the drawing.

## Service and diagnostic consequence

BUS operation cannot provide a simultaneous native USB connection. Live diagnostic capture must leave through Wi-Fi or another separately designed interface. To retrieve a snapshot through USB, save it to nonvolatile storage before removing both bus cables, then move to SERVICE and attach USB. A RAM-only capture disappears when changing from bus power to USB power. The guard and module fixture are mandatory assembled-device parts; a bare carrier without them does not satisfy the physical exclusion requirement.

## Conditional appendix: a literal ElectroCookie build

This appendix records feasibility consequences if “standard layout” is later clarified to mean a literal solderable breadboard. It is not the selected packet architecture, an approved second BOM, or a released alternate build.

### Literal-build clearance inputs

The [protoboard layout tool](https://github.com/thompsonfabco/Spoolwarden-Hardware/blob/design/bus-tag-reader/tools/protoboard.py) uses these separate mechanical reserves. They apply only to the conditional literal build, not to the custom PCB copper rules above.

| Literal-build hole type | Component-body reserve radius, mm | Wire-centre reserve radius, mm |
|---|---:|---:|
| M3 | 2.9 | 3.5 |
| M2 | 2.0 | 2.0 |

Measure the purchased protoboard's actual thickness before designing riser or module fixtures. In the short-edge arrangement below, the left M3 screw lies in front of the USB mouth; its head and the complete plug insertion sweep require a Z-clearance check.

### Preserve the breadboard strips

| Item | Placement |
|---|---|
| U1 GPIO socket, module pins 1–8 | C4 through C11, respectively |
| U1 power socket, module pins 9–16 | G4 through G11, respectively |
| KiCad footprint origin | `(15.29, 34.89)` mm |
| KiCad rotation | 90°, USB toward the left board edge |
| Pin-row extent along X | 15.29 to 33.07 mm |
| Row Y positions | C: 34.89 mm; G: 19.65 mm |
| Module centre in Y | 27.27 mm |
| Nominal 18 mm module width in Y | 18.27 to 36.27 mm |

This placement preserves separate breadboard strips for adjacent module pins. Rotating the module to face a long board edge would join adjacent pins through the protoboard's strips unless a separate adapter changed the wiring. The C4–C11/G4–G11 placement is the literal-protoboard candidate only; it does not constrain a custom carrier.

The repository's [socket footprint](https://github.com/thompsonfabco/Spoolwarden-Hardware/blob/design/bus-tag-reader/kicad/spoolwarden.pretty/ESP32-C3_SuperMini_Socket.kicad_mod) gives a centred 18 × 22.52 mm body, which transforms to X = 12.92–35.44 mm here. Its USB-face position is not dimensioned. The protoboard renderer instead assumes 3.50 mm beyond the USB-end pins and 1.24 mm beyond the far pins, giving X = 11.79–34.31 mm. These are different longitudinal assumptions. Neither is a measured USB mating-face position.

NologoTech's primary dimension image shows an 18.00 × 22.50 mm PCB and 15.24 mm row separation; its README uses 22.52 mm length. Freeze the actual board vendor and revision and measure the installed part before assigning the USB mouth's X or Z coordinates. NologoTech's dimensions do not qualify another seller's clone. Source: [manufacturer repository at commit bb8a46d2e65789ea287f21ef65e9d9b4587dacbe](https://github.com/NologoTech/ESP32C3-Supermini/tree/bb8a46d2e65789ea287f21ef65e9d9b4587dacbe), `Hardware/ESP32-C3尺寸图.png`.

### Two raised Bambu ports on the same short edge

For the literal-protoboard candidate, use two Molex **43045-0600** right-angle, six-contact headers on **two separate raised breakout boards**, positively retained by the interlock fixture. Both ports are fixed parts of the device. Their 3.00 mm contact pitch is incompatible with direct insertion into a 2.54 mm protoboard grid. The risers and fixture are required assembly parts of this candidate; they are not optional enclosure accessories. Their plan projection must stay within the 89 × 52 mm board outline.

A direct six-conductor harness carries each physical contact from J1 to the same contact on J2, bypassing the motherboard and its power rails. **20 AWG for the power/return conductors is a design candidate**, subject to the actual wire, terminations, length, load and temperature qualification; it is not a granted 5 A rating. Keep the RS-485 pair twisted through the harness and make a short receiver branch. The other contacts retain individual one-to-one continuity. The 5 A design target must not be carried by solderless contacts, thin protoboard strips or protoboard power rails.

A future literal build also needs a separately specified local power/receiver branch and a connector scheme that cannot be confused with the existing UI harnesses. This packet does not add a branch connector or change the selected custom carrier's component set.

The primary Molex drawing gives nominal header width **12.65 mm** for six circuits. The corresponding bare **43025-0600** mating housing is **9.85 mm**, with +0.35/−0.25 mm width tolerance. Thus a cable plug is not inherently wider than the empty header. Side-by-side ports alone do not establish that an inserted cable blocks USB. An OEM cable overmold also has no qualified dimensions in these drawings. [M1][M2]

| Candidate port | Direction | Axis Y, mm | Nominal header body Y range, mm | Gap to nominal C3 body, mm |
|---|---|---:|---:|---:|
| J1 | Left, −X | 10.50 | 4.175–16.825 | 1.445 |
| Native USB | Left, −X | 27.27 | C3 body: 18.27–36.27 | — |
| J2 | Left, −X | 44.00 | 37.675–50.325 | 1.405 |

These are nominal body comparisons, not qualified assembly clearances. The installed KiCad 10 stock header footprint uses a 13.15 mm F.Fab width, larger than the current primary drawing's 12.65 mm nominal width. Its courtyard is larger again. Reconcile the actual footprint revision, dimensional tolerances, latch operation, cable overmolds and breakout outlines before freezing the spacing. No 1.4 mm manufacturing clearance is promised.

The header front X positions and breakout Z elevations intentionally remain unset. Begin the fit study near the C3's measured USB face; a header body beginning around X = 12 mm would clear the left M2 planar reserves, whose rightmost extent is X = 7.375 mm. However, that observation alone is insufficient:

- Molex specifies **10.16 mm maximum from the local PCB edge to the retention structure** for a 43045 header mating with a standard 43025 housing. An inboard header on a continuous, uncut main PCB can interfere with its mating housing. [M3]
- The stock footprint places its retention peg 4.60 mm behind its nominal front edge. A front edge at X = 12 mm gives a peg near X = 16.60 mm, beyond the manufacturer's 10.16 mm edge limit if the relevant board edge remains X = 0. This calculation is a feasibility flag, not a replacement for the primary drawing.
- A raised breakout can provide its own appropriate board edge, but the **entire cable insertion sweep** must also clear the main protoboard, screw heads and wires underneath. The required elevation is unknown until the mating housing, cable and installed module are measured.

Consequently the literal-protoboard candidate uses **raised, positively retained connector breakouts whose X and Z placement is parameterized**. Each riser's local PCB edge is at the connector mating face, giving the retention peg an appropriate local edge distance. Adjustable prototype fixture standoffs establish the measured heights; the released assembly must use fixed, controlled dimensions. Raise the risers enough that their entire mating-plug sweeps clear the main board, installed fasteners and wires. Align the front faces and rigid mating regions with the single slider's blocking plane through X/Z placement. Do not move a blocking surface onto flexible cable merely to obtain a flat panel. If the measured parts cannot satisfy this geometry, revise the candidate placement before releasing CAD.

Use **two individual risers**, not a U-shaped adapter board crossing behind the C3. The latter would add copper and structure near its antenna. The riser procurement or fabrication package must specify the exact header footprint and orientation, local board edge, finished thickness accepted by the header, contact-number labels, rear mechanical anchors, strain relief and conductor attachment. Rear anchors avoid consuming the small gaps beside the C3. Do not rely on header solder joints, loose wires or glue alone to resist cable insertion. Keep latch release accessible in BUS, route harnesses away from the qualified antenna region, and confirm the selected module's antenna exclusion before assigning nearby metal or copper. No riser PCB, unspecified socket height or generic breakout listing is approved by this packet alone.

## Sources

- **M1:** [Molex 43045-0600 product](https://www.molex.com/en-us/products/part-detail/430450600) and [sales drawing SD-43045-001, revision H1](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/430/43045/430450600_sd.pdf): six-circuit width, contact pitch, mating family and board-edge note.
- **M2:** [Molex 43025-0600 product](https://www.molex.com/en-us/products/part-detail/430250600) and [sales drawing 430250000-SD, revision A](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/430/43025/430250600_sd.pdf): bare mating housing, six-circuit width and tolerance, mating and handling information.
- **M3:** [Molex application specification 430450001-AS, revision A1](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/applicationspecificationspdf/430/43045/430450001-AS-000.pdf), especially page 12: maximum local edge-to-retention distance; also mating, release and wire strain guidance.
- **N1:** [NologoTech ESP32-C3 Super Mini product documentation](https://www.nologo.tech/product/esp32/esp32c3/esp32c3supermini/esp32C3SuperMini.html) and [manufacturer source at bb8a46d2e65789ea287f21ef65e9d9b4587dacbe](https://github.com/NologoTech/ESP32C3-Supermini/tree/bb8a46d2e65789ea287f21ef65e9d9b4587dacbe): module dimension image and separate-use external-power/USB instruction.
- Repository design inputs: [standard.md](https://github.com/thompsonfabco/Spoolwarden-Hardware/blob/design/bus-tag-reader/standard.md), [tools/protoboard.py](https://github.com/thompsonfabco/Spoolwarden-Hardware/blob/design/bus-tag-reader/tools/protoboard.py) and [ESP32-C3 socket footprint](https://github.com/thompsonfabco/Spoolwarden-Hardware/blob/design/bus-tag-reader/kicad/spoolwarden.pretty/ESP32-C3_SuperMini_Socket.kicad_mod). The installed KiCad stock 43045-0600 footprint was inspected as a secondary CAD comparison; its body width is not substituted for the current manufacturer drawing.
