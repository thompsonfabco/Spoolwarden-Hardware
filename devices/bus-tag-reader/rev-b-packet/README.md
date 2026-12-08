# Bus Tag Reader - Rev B replacement design packet

**Updated 8 December 2026. Status: engineering prototype CAD and design packet; physical qualification and manufacturing release pending.**

This packet replaces the original Bus Tag Reader proposal with a **standard-size carrier, socketed ESP32-C3 Super Mini, bus-derived power and a captive USB/Bambu mechanical interlock**. It remains the separate `bus-tag-reader` device in Spoolwarden Hardware. The existing USB Tag Reader in `devices/printer-station/` is unchanged.

Actual Rev B schematic, PCB and editable guard/retainer CAD are supplied in the hardware bundle, with their sources, review exports and digital verification records. Measured module/cable geometry and bench qualification remain separate final acceptance work. The retained Rev A 100 x 70 mm PCB, integrated ESP32 module and USB service circuit are superseded; those older files are not included as the Rev B board.

## Read this packet

| File | Purpose |
|---|---|
| [Complete hardware ZIP](https://github.com/thompsonfabco/Spoolwarden-Hardware/blob/design/bus-tag-reader/devices/bus-tag-reader/bus-tag-reader-rev-b-hardware.zip) | Actual KiCad project, schematic/PCB, editable mechanical CAD, Gerber/drill candidate, libraries, generators, BOM and evidence |
| [Hardware files and opening instructions](board-design/README.md) | File locations, reproduction commands and exact qualification boundary |
| [Orchestrator handoff](orchestrator-handoff.md) | Current work, canonical plan/ledger locations, resume procedure and final user testing |
| [bus-tag-reader-rev-b-packet.pdf](bus-tag-reader-rev-b-packet.pdf) | Collected, illustrated design packet for review and handoff |
| [power-and-interfaces.md](power-and-interfaces.md) | Power architecture, all controller pins, receiver, harnesses and operating modes |
| [mechanical.md](mechanical.md) | Standard mounting pattern, port arrangement, captive shutter, measurement and exclusion requirements |
| [implementation-and-validation.md](implementation-and-validation.md) | Concrete CAD/firmware work sequence and release acceptance tests |
| [bom.csv](bom.csv) | Full replacement component BOM and separate module/socket procurement rows |
| [electrical.json](electrical.json) | Complete proposed pin/net contract, operating constraints, load allocations and sources |
| [mechanical.json](mechanical.json) | Dimensions, candidate placements, interlock equations and explicitly unresolved measurements |
| [layout-and-interlock.svg](layout-and-interlock.svg) | Standard board geometry and conceptual port-state illustration |
| [power-architecture.svg](power-architecture.svg) | Power domains and the permitted BUS/SERVICE states |

The **hardware ZIP** is the complete hardware handoff. The smaller `bus-tag-reader-rev-b-packet.zip` is a documentation-only archive; it must not be mistaken for the board package. The detailed CSV, JSON and native CAD are part of the handoff; the PDF does not reproduce every procurement field or machine-readable netlist. References outside the packet link to the repository.

## Selected design

| Requirement | Rev B decision |
|---|---|
| Standard protoboard layout | Custom 89 x 52 mm carrier with the exact standard two M3 and four M2 mounting holes; two-layer, 2 oz copper is a routing target |
| Socketed Super Mini | Power-right ESP32-C3 Super Mini on two 1x8 female strips, 2.54 mm pitch, 15.24 mm row separation |
| Two Bambu ports | Two six-contact Molex Micro-Fit 43045-0600 connector candidates; all six contacts pass straight through J1 to J2 |
| Bus-powered operation | Protected nominal 24 V local branch feeding the existing 5 V and peripheral 3.3 V converter architecture |
| USB physically excluded | One captive BUS/SERVICE slider; either bus plug must independently trap BUS, and USB must trap SERVICE |
| Diagnostic receiver | THVD1450 at 3.3 V, with its transmitter hard-disabled and its receiver feeding C3 GPIO20 |
| Existing peripherals | PN532, OLED, encoder and buzzer harness orders preserved |
| Device identity | New bus-reader device; no revision to the original USB reader |

**Layout interpretation:** the main design uses the standard outline and mounting pattern with custom copper. It is not yet a hole-for-hole stock ElectroCookie build. This interpretation is an explicit assumption, not a recorded user confirmation. A conditional literal-protoboard appendix explains the extra breakouts and mechanical work that would be needed. The Bambu headers' 3 mm contact pitch does not fit the 2.54 mm grid directly. A different S3 board is also not a drop-in substitution: its sockets, power topology, pins and USB geometry need their own qualified design.

![Standard outline and conceptual USB/Bambu interlock](layout-and-interlock.svg)

## Physical exclusion is part of the device

J1, native USB and J2 face the same long edge, at candidate X axes of 20, 44.5 and 69 mm. Their final depth and installed heights depend on the purchased module, sockets and connectors. The slider moves vertically in a fixed escutcheon; a mandatory module retainer prevents the socketed C3 from lifting or tilting around the guard.

In BUS, both Bambu mouths are open and USB is covered. In SERVICE, USB is open and both Bambu mouths are covered. The rigid inserted plug must prevent transition before its first electrical contact and continue to prevent transition until its final contact opens. This must work with J1 alone, J2 alone, either plug partly withdrawn, both bus plugs and USB inserted first. Software, detent friction, a loose cap and a presumed cable-boot width do not meet the requirement.

The proposed 16 mm slider travel and port windows are starting dimensions. No measured first-contact depths, qualified cable set or physical exclusion result is available yet. The packet records measured unknowns as `null` and physical qualification flags as `false`. The editable mechanical CAD uses separately identified candidate parameter values; generating a solid model is not a measured-fit or contact-exclusion result.

## Power and operation

The bus converter supplies `BUS_5V`. An LM66100 feeds the module's `C3_5V` input and blocks reverse current from USB toward the bus converter. The module's onboard regulator supplies `3V3_MCU`; the separate AP63203 supplies `3V3_PERIPH` for PN532 and OLED. A TCA9517 separates the I2C power domains. The two 3.3 V regulator outputs must never be joined.

The reference Super Mini has a common header-5V/USB-VBUS net. Consequently, the ideal diode cannot prevent bus-derived power from reaching an attached USB host. **The captive physical interlock is required for this architecture.** Its effectiveness remains a hardware release gate, not a feature proved by a schematic review. The source evidence and exact U6/U7 connections are in [the power contract](power-and-interfaces.md).

| State | Available functions | Required connector state |
|---|---|---|
| BUS | Controller, RFID reader, OLED, encoder, buzzer and receive-only diagnostics | One or both Bambu cables connected; USB physically blocked |
| SERVICE | USB programming/console, controller and encoder | Both Bambu mouths physically blocked; peripheral rail off |
| Unpowered | Passive J1-to-J2 copper remains continuous | Mechanical exclusion still operates without power |

BUS/SERVICE detection uses GPIO7 and the repurposed Q2 network. It reports bus-supply presence; it does not make the device safe, switch the power paths or certify supply quality. The future firmware must remove the original PN532 constructor's GPIO7/GPIO10 claims, handle service mode without waiting for unpowered I2C peripherals, and leave GPIO21 unused.

## Diagnostics and limits

The receive-only tap has no additional termination or bias and no MCU path to driver-enable or transmit data. The proposed capture target is UART1 RX on GPIO20 at 1,228,800 baud, 8 data bits, even parity and one stop bit, subject to confirmation on the intended printer and cable segment. Capture records should retain timestamps, raw bytes, UART errors, buffer-overrun counts and parser/CRC outcomes; decoded fields must remain tied to observed message types and printer/AMS versions. The receiver can observe traffic that reaches this cable segment; it does not grant access to all printer state or authorize transmitting control commands.

Live collection/export uses Wi-Fi while BUS power remains connected. USB cannot be used for simultaneous live bus capture. Removing the bus supply to enable USB service causes a power gap, so RAM-only captures disappear. Export them before unplugging. Persistent post-unplug retrieval would require a separate, implemented storage feature; this packet does not claim one exists.

All four bus branch links R40-R43 remain DNP until genuine-cable connector fit, continuity, voltage and differential polarity have been qualified. This leaves the six direct passthrough paths intact. A 5 A passthrough goal and 0.3 A nominal-24-V local allocation are design targets, not measured ratings or a printer-granted power budget. There is no qualified four-pin adapter in this packet.

## BOM and handoff status

The replacement circuit has **60 references: 54 initially fitted and six DNP**. U1 is one circuit assembly expanded in two procurement-only rows into one qualified C3 module and two female socket strips. Do not purchase U1 a second time as an additional assembly. The populated circuit contains 56 component pieces after that expansion, excluding peripheral modules, cables, enclosure and hardware. Module vendor/revision, socket stack and the mechanical fixture still need procurement qualification.

The current hardware files and remaining work are reconciled in [implementation-and-validation.md](implementation-and-validation.md). The new project has its own actual-netlist and PCB checks; the retained Rev A checks remain historical regressions. Dedicated device firmware and physical electrical/mechanical qualification are separately identified work. Consult the hardware evidence files for the exact digitally checked source hashes; do not infer physical readiness from a generated model or a passing CAD check.

## Check and regenerate the packet

From a full repository checkout, run:

```sh
python tools/check_bus_tag_reader_packet.py
python -m pytest tests -q
python tools/build_bus_tag_reader_packet.py
```

The checker uses only the Python standard library and compares the packet with the shared socket symbol, footprint and standard outline. The builder requires ReportLab, Pandoc and DejaVu fonts; it creates the two SVGs, collected PDF and standalone ZIP from the maintained sources. These are documentation commands, not schematic/PCB generators. Actual CAD generation, checking and hardware packaging commands are in [the hardware file guide](board-design/README.md). Final qualification must still follow the implementation and validation sequence.

## Execution and persistence rules

All testing requiring user participation belongs **after the entire authorized implementation scope and all available AI verification**. These cases are `USER_FINAL / NOT_RUN / QUEUED_FOR_FINAL` until performed. Missing physical measurements do not create an early user-testing checkpoint; proceed on identified candidate dimensions and keep qualification/release claims open.

The implementing orchestrator must maintain `C:\coding\ledgers\spoolwarden-bus-tag-reader-implementation-ledger.md`. Canonical plans live at `C:\CODING\.claude\scratch\plans\spoolwarden-bus-tag-reader-rev-b\`, beginning with `README.md`. No confirmed Windows mount was accessible during this work. The supplied [ledger](spoolwarden-bus-tag-reader-implementation-ledger.md) and packet are transferable, unsynchronized copies; no Windows save is claimed.

Repository: [Spoolwarden Hardware, design/bus-tag-reader](https://github.com/thompsonfabco/Spoolwarden-Hardware/tree/design/bus-tag-reader). Change review: [draft PR #1](https://github.com/thompsonfabco/Spoolwarden-Hardware/pull/1). Documentation-only baseline corrected by this hardware package: `f28bec98fafff8ba80773a1d520be500c1985f18`. Historical Rev A baseline: `533945ea6d0bef8a41a5d1eb9f7f1fd9c282ef36`. Primary manufacturer sources and the repository standard are linked in the electrical and mechanical sections. Repository code/design licensing remains GPL-3.0-only; this packet grants no additional rights to third-party source documents.
