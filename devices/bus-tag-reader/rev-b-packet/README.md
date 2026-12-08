# Bus Tag Reader - Rev B replacement design packet

**Issued 8 December 2026. Status: design and implementation packet; not a fabrication release.**

This packet replaces the original Bus Tag Reader proposal with a **standard-size carrier, socketed ESP32-C3 Super Mini, bus-derived power and a captive USB/Bambu mechanical interlock**. It remains the separate `bus-tag-reader` device in Spoolwarden Hardware. The existing USB Tag Reader in `devices/printer-station/` is unchanged.

The electrical specification is complete at the proposed pin/net level. The board, module retainer and port guard still require new CAD, measured cable geometry and bench qualification. The retained Rev A 100 x 70 mm PCB, integrated ESP32 module, USB service circuit and their passing checks describe the superseded design. They are not manufacturing files or qualification evidence for Rev B.

## Read this packet

| File | Purpose |
|---|---|
| [bus-tag-reader-rev-b-packet.pdf](bus-tag-reader-rev-b-packet.pdf) | Collected, illustrated design packet for review and handoff |
| [power-and-interfaces.md](power-and-interfaces.md) | Power architecture, all controller pins, receiver, harnesses and operating modes |
| [mechanical.md](mechanical.md) | Standard mounting pattern, port arrangement, captive shutter, measurement and exclusion requirements |
| [implementation-and-validation.md](implementation-and-validation.md) | Concrete CAD/firmware work sequence and release acceptance tests |
| [bom.csv](bom.csv) | Full replacement component BOM and separate module/socket procurement rows |
| [electrical.json](electrical.json) | Complete proposed pin/net contract, operating constraints, load allocations and sources |
| [mechanical.json](mechanical.json) | Dimensions, candidate placements, interlock equations and explicitly unresolved measurements |
| [layout-and-interlock.svg](layout-and-interlock.svg) | Standard board geometry and conceptual port-state illustration |
| [power-architecture.svg](power-architecture.svg) | Power domains and the permitted BUS/SERVICE states |

The standalone ZIP contains these packet files and the repository license. References outside the packet link to the repository. The detailed CSV and JSON are part of the handoff; the PDF does not reproduce every procurement field or the full machine-readable netlist.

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

The proposed 16 mm slider travel and port windows are starting dimensions. No measured first-contact depths, qualified cable set or physical exclusion result is available yet. The packet records unknowns as `null` and qualification flags as `false`, rather than inventing a finished fixture.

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

The next implementation is described in [implementation-and-validation.md](implementation-and-validation.md). It must regenerate the schematic and board from the new contract, route within the standard envelope, build the measured interlock, implement the bus-reader firmware target, and complete electrical/mechanical qualification. Existing Rev A CAD checks are retained as historical regression checks; a separate packet checker validates the proposed files' internal consistency only.

## Check and regenerate the packet

From a full repository checkout, run:

```sh
python tools/check_bus_tag_reader_packet.py
python -m pytest tests -q
python tools/build_bus_tag_reader_packet.py
```

The checker uses only the Python standard library and compares the packet with the shared socket symbol, footprint and standard outline. The builder requires ReportLab, Pandoc and DejaVu fonts; it creates the two SVGs, collected PDF and standalone ZIP from the maintained sources. These are documentation commands, not schematic/PCB generators. New fabrication evidence must come from the implementation and validation sequence.

Repository: [Spoolwarden Hardware, design/bus-tag-reader](https://github.com/thompsonfabco/Spoolwarden-Hardware/tree/design/bus-tag-reader). Change review: [draft PR #1](https://github.com/thompsonfabco/Spoolwarden-Hardware/pull/1). Source baseline for this rework: `533945ea6d0bef8a41a5d1eb9f7f1fd9c282ef36`. Primary manufacturer sources and the repository standard are linked in the electrical and mechanical sections. Repository code/design licensing remains GPL-3.0-only; this packet grants no additional rights to third-party source documents.
