# Rev B power and interface contract

**Status: electrical contract implemented in the separate Rev B engineering CAD project.**
This document, `electrical.json` and `bom.csv` define the circuit. Actual native
schematics, PCB and exported-netlist/CAD evidence are supplied in the hardware
bundle; see [the hardware file guide](board-design/README.md). These documents
alone are not an ERC/DRC result or a fabrication release. The original USB reader
remains separate and unchanged. Physical qualification remains final acceptance
work; no measured module or cable compatibility is asserted.
The primary implementation is a custom 89 × 52 mm carrier with the standard
mounting pattern and module sockets; literal stock-protoboard construction is
not established by this electrical contract. The two bus connectors and the
module USB use a common edge with a captive interlock in the mechanical plan.
The 60-reference baseline uses one carrier PCB.
The selected controller is a socketed **ESP32-C3 SuperMini in the repository's
power-right pin arrangement**. ESP32-S3 and other boards sold as “SuperMini” are
not interchangeable substitutions.

The electrical baseline has **60 circuit references: 54 fitted and six DNP**.
U1 is one circuit assembly consisting of a module and two sockets. Its two
procurement-only BOM rows order one module and two socket strips; they must not
be counted as additional circuit references or as an additional U1 purchase.
There are 62 CSV rows after the header. The fitted circuit expands to 56 physical
component pieces when U1 is replaced by its module and two sockets, excluding
external peripheral modules, cables, enclosure and mounting hardware. The module
procurement specification includes installed male headers; buying a bare module
requires adding those headers explicitly before procurement release.

## Power architecture

Retain the protected local 24 V branch and the existing LMR36510 power stage.
Its approximately 5.016 V output becomes `BUS_5V`. Feed the SuperMini through an
LM66100 ideal diode. Keep the existing AP63203 as an independent peripheral
regulator, and isolate I²C with a TCA9517 buffer. The module's onboard regulator
supplies the MCU domain. **Never join the two 3.3 V outputs.** [LMR36510][lmr]
[AP63203][ap] [LM66100][ideal] [TCA9517][i2c]

![Rev B power domains and exclusive operating modes](power-architecture.svg)

The USB and Bambu inputs in this diagram are **mutually exclusive operating
modes**. The mechanical interlock must prevent both sources being connected.

| Rail | Source | Loads | USB-only service |
|---|---|---|---|
| `BUS_5V` | U2/L1 from the protected local bus branch | U3 input, buzzer, U6 input, Q2 gate detector | Off |
| `C3_5V` | U6 output in bus mode, or native USB VBUS in service mode | U1 onboard regulator | On |
| `3V3_MCU` | U1 onboard regulator, socket pad 11 | MCU, U4 receiver, encoder, U7 A reference, MCU-side pullups, Q2 drain pullup | On |
| `3V3_PERIPH` | U3/L2 from `BUS_5V` | PN532, OLED, U7 B side, peripheral-side pullups | Off |

Keep C22 (10 µF) and C23 (100 nF) as local decoupling on `3V3_MCU` at the
socket. U4 has C20 locally. C24/C25 remain on `3V3_PERIPH` at the peripheral
harnesses. The external rail is not connected to the SuperMini 3V3 pin.

### Native USB, the module diode and backfeed

The [WMNologo reference board documentation][supermini] explicitly requires
mutually exclusive USB and external power. Its published schematic puts header
5V and USB VBUS on the same net, followed by a BAT60J diode to `VSYS`, then an
ME6211 regulator to 3.3 V. This evidence establishes a reference topology; it
does not qualify every purchased clone. Verify the actual board before use.

U6 blocks reverse current **from `C3_5V` toward `BUS_5V`**. In USB service this
prevents the host supply from feeding the bus-side converter and peripheral
branch through the module's 5V pin. It does **not** block bus-derived power from
reaching a connected USB host through the module's common header/VBUS node.
A diode upstream of that shared node cannot separate the two connections.
[LM66100 reverse-current operation][ideal]

Either Bambu plug must physically exclude USB electrical contact, and an
inserted USB plug must exclude electrical contact at either Bambu connector.
Check both insertion orders, partial insertion, the actual socket height and
the intended cable overmolds. A powered-off printer with a cable still connected
does not grant permission to attach USB. The mechanical layout is accepted only
after these checks; this electrical packet asserts no validated connector
position, module stack height or enclosure fit.

### U6: LM66100DCKR

Use the exact DCK six-pin package. **CE connects to VOUT; it is not grounded.**
That connection implements the reverse-current behavior described in datasheet
§8.3.2. Connect unused ST to ground as the pin table recommends. [TI pin table
and reverse-current connection][ideal]

| Pin | Name | Net |
|---|---|---|
| 1 | VIN | `BUS_5V` |
| 2 | GND | GND |
| 3 | CE | `C3_5V`, directly to pin 6 |
| 4 | NC | Open |
| 5 | ST | GND |
| 6 | VOUT | `C3_5V`, U1 pad 9 |

Fit C30/C31, 1 µF 16 V X7R, at the input/output respectively. The selected TDK
part is reused from C4. The ideal diode avoids adding an external Schottky drop
ahead of the module's existing diode and regulator. Its 1.5 A device capability
is not a board load allowance. [LM66100][ideal]

## Independent I²C power domains

U7 is **TCA9517DR**, SOIC-8. It accommodates independent nominal 3.3 V supplies;
its A supply range is 0.9–5.5 V and B range 2.7–5.5 V. Its I/O pins tolerate an
unpowered supply on either side, and its internal power-good gating keeps its
drivers off until both supplies meet the device thresholds. This protects the
unpowered NFC/OLED domain during USB service and the MCU domain during supply
sequencing. It does not depend on firmware reading the presence detector.
[TCA9517 electrical and power-supply sections][i2c]

| U7 pin | Name | Net |
|---|---|---|
| 1 | VCCA | `3V3_MCU` |
| 2 | SCLA | `SCL_MCU`, GPIO6 |
| 3 | SDAA | `SDA_MCU`, GPIO5 |
| 4 | GND | GND |
| 5 | EN | `3V3_PERIPH` |
| 6 | SDAB | `SDA_PERIPH` |
| 7 | SCLB | `SCL_PERIPH` |
| 8 | VCCB | `3V3_PERIPH` |

EN is tied to the B rail because it has an internal pullup to VCCB. Connecting
EN to the MCU rail would create an unnecessary small backfeed path when that
rail is off. Fit C32/C33 (100 nF) on the A/B supplies and R50/R51 (4.7 kΩ) from
MCU SDA/SCL to `3V3_MCU`. [TCA9517 enable and supply recommendations][i2c]

Both sides need pullups. R27/R28 remain DNP until the actual PN532/OLED pullups
and combined bus rise time are measured. Every peripheral-side pullup must go
to `3V3_PERIPH`. Start at 100 kHz; U7 supports up to 400 kHz. Its B-side static
low offset must be compatible with both modules' input thresholds; do not
cascade incompatible static-offset buffers B-to-B. [TCA9517 application
information][i2c]

## Bus-supply presence detector

**Q2, R32, R33 and R34 are retained references with a new function.** They no
longer sense USB VBUS or control a USB switch. Q2 is the retained onsemi
BSS138LT1G, with gate on pin 1, source on pin 2 and drain on pin 3. [onsemi
package and electrical data][sense]

| Connection | Contract |
|---|---|
| R33, 10 kΩ | `BUS_5V` to `BUS_SENSE_GATE` |
| R34, 100 kΩ | `BUS_SENSE_GATE` to GND |
| Q2 pin 1 | `BUS_SENSE_GATE` |
| Q2 pin 2 | GND |
| Q2 pin 3 | `BUS_SUPPLY_PRESENT_N` |
| R32, 10 kΩ | `3V3_MCU` to `BUS_SUPPLY_PRESENT_N` |
| U1 pad 3 / GPIO7 | Input `BUS_SUPPLY_PRESENT_N` |

The gate is about 0.909 × `BUS_5V` when steady. Q2 pulls the output low when bus
power is present; R32 pulls it high when the bus supply is absent and the MCU
rail is powered. GPIO7 has no direct connection to the 5 V divider. This is an
uncalibrated **presence detector**, not a voltage supervisor, brownout detector
or proof that `3V3_PERIPH` is regulated. Its transition has no specified
hysteresis. Treat it as a mode hint, debounce startup, and confirm the
peripherals respond. U7's hardware isolation remains effective without it.

### Operating states

| Condition | Presence input with valid MCU supply | Available functions |
|---|---|---|
| Qualified bus supply, USB empty | Low | Tag reader, display, encoder, buzzer, receive-only diagnostics and Wi-Fi export |
| Both Bambu ports empty, USB attached | High | Flashing/service console, MCU and encoder; receiver is powered but has no attached bus; PN532/OLED/buzzer unavailable |
| Bus supply starting or collapsing | May transition before rails are valid | Defer/retry peripheral initialization; U7 independently isolates invalid domains |
| No supply | Undefined | Hardware passthrough only; firmware and RAM capture are off |
| USB plus either attached Bambu cable | Forbidden by interlock | No supported operating mode |

USB-only mode must not loop forever initializing unpowered I²C modules or report
their absence as a reader fault. Do not inject bench power into `BUS_5V` while
native USB is attached; the interlock guards cable occupancy, not arbitrary
test-lead injection.

## Controller socket and application pins

Use `spoolwarden:ESP32-C3_SuperMini_Socket`: two 1×8 female rows, 2.54 mm pitch,
15.24 mm between rows. These are **carrier pad numbers**, not the vendor's
separate H1/H2 numbering. View the module component side with USB at the top.
The left row is pads 1–8 top to bottom and the right row pads 9–16 top to bottom.
The repository's [printer-station protoboard map][socket] is the source.

| Pad | Module signal | Rev B connection |
|---|---|---|
| 1 | GPIO5 | `SDA_MCU` |
| 2 | GPIO6 | `SCL_MCU` |
| 3 | GPIO7 | `BUS_SUPPLY_PRESENT_N` |
| 4 | GPIO8 | Unconnected on carrier; onboard LED/strap |
| 5 | GPIO9 | Unconnected on carrier; BOOT/strap |
| 6 | GPIO10 | Unused |
| 7 | GPIO20 | `BUS_RX` through R20 |
| 8 | GPIO21 | Unused; default ROM TX must not reach bus |
| 9 | 5V | `C3_5V` |
| 10 | GND | GND |
| 11 | 3V3 | Onboard regulator **output**, `3V3_MCU` |
| 12 | GPIO4 | Encoder DT |
| 13 | GPIO3 | Encoder CLK |
| 14 | GPIO2 | Unconnected on carrier; strap |
| 15 | GPIO1 | Encoder switch, active high |
| 16 | GPIO0 | Buzzer gate through R25 |

The native USB interface stays on the module; there is no carrier USB
receptacle, data switch or USB D+/D− routing in this proposal.

**Firmware prerequisite:** the old PN532 constructor's dummy GPIO7 IRQ and
GPIO10 reset assignments must be removed before GPIO7 is used for the detector.
Use a PN532 I²C transport that does not claim those unwired signals. Do not retain
the old constructor while merely adding `pinMode(7, INPUT)`. GPIO10 remains
unused. This packet specifies the interface contract; it does not claim that the
firmware adaptation has been implemented or tested.

## Receive-only bus tap and data collection

The THVD1450DR remains physically unable to transmit: `/RE`, DE and D are all
hard-wired to GND. Power it from `3V3_MCU`, the same domain as its receiver-output
destination. That avoids driving the MCU from a separately powered receiver
during power sequencing. Its receive-only current is approximately 700 µA
typical, 960 µA maximum under the datasheet's unloaded test conditions.
[THVD1450 electrical characteristics][rs485]

| U4 pin | Signal | Net |
|---|---|---|
| 1 | RO | `BUS_RO` → R20, 33 Ω → `BUS_RX` / GPIO20 |
| 2 | `/RE` | GND |
| 3 | DE | GND |
| 4 | D | GND |
| 5 | GND | GND |
| 6 | A | `BUS_A`, through qualified R42 tap |
| 7 | B | `BUS_B`, through qualified R43 tap |
| 8 | VCC | `3V3_MCU`, C20 nearby |

Do not fit a 120 Ω terminator or add bias resistors. Retain UART1 on GPIO20 at
**1,228,800 baud, eight data bits, even parity, one stop bit**, without a TX pin
or flow control, following the existing diagnostic contract. Record configured
and achieved baud rates and capture overruns. The device's unpowered bus input
behavior is specified by the transceiver, but is not zero loading; qualify the
tap on the actual bus. [THVD1450 power-off characteristics][rs485]

There is no supported live USB-plus-Bambu capture mode. Export captures over
Wi-Fi while bus power remains connected. **RAM-only capture is lost when the
Bambu supply is unplugged.** Unplugging the bus and then attaching USB cannot
retrieve that lost data. Persistent capture storage would need a separately
implemented, validated firmware path before it could be promised.

## Passthrough, qualification links and harnesses

J1/J2 retain the candidate Molex 43045-0600 six-contact connector specification.
All six corresponding contacts pass directly through regardless of local
firmware or device power. Connector selection does not prove mating or the
printer cable-chain pin mapping. The local taps remain isolated by R40–R43 until
the real cable chain is mapped. [Molex connector source][connector]

| Link | Provisional branch mapping | Initial assembly |
|---|---|---|
| R40, 0 Ω | `RAW_BUS_3` → `BUS_24V` | DNP |
| R41, 0 Ω | `RAW_BUS_2` → GND | DNP |
| R42, 10 Ω | `RAW_BUS_6` → `BUS_A` | DNP |
| R43, 10 Ω | `RAW_BUS_1` → `BUS_B` | DNP |
| R27, 4.7 kΩ | `3V3_PERIPH` → `SDA_PERIPH` | DNP until module pullups measured |
| R28, 4.7 kΩ | `3V3_PERIPH` → `SCL_PERIPH` | DNP until module pullups measured |

Raw contacts 4 and 5 are passed through without a local tap. The provisional tap
numbers are a qualification hypothesis, not a verified Bambu pinout. F1 and all
branch protection remain outside the passthrough trunk.

| Harness | Pin order |
|---|---|
| J3 PN532 | 1 GND, 2 `3V3_PERIPH`, 3 `SDA_PERIPH`, 4 `SCL_PERIPH` |
| J4 OLED | 1 GND, 2 `3V3_PERIPH`, 3 `SCL_PERIPH`, 4 `SDA_PERIPH` |
| J5 encoder | 1 CLK, 2 GND, 3 DT, 4 switch, 5 `3V3_MCU` |
| J6 buzzer | 1 `BUS_5V`, 2 switched low |

The NFC/OLED signal ordering difference is intentional. The encoder switch
closes to `3V3_MCU` and is active high. The buzzer and its flyback diode stay on
`BUS_5V`; its gate pulldown keeps it off while the MCU is inactive.

## Load allocation and thermal limits

These are planning allocations, not measured draw, guaranteed clone-regulator
capacity or a claim of compliance with every USB host's power budget.

| Domain | Allocation | Basis |
|---|---:|---|
| Entire MCU 3.3 V domain | 500 mA | MCU, receiver, encoder, pullups and presence detector together |
| Entire peripheral 3.3 V domain | 300 mA | PN532 200 mA allocation, OLED 20 mA estimate, buffer/pullups/margin 80 mA |
| Buzzer on `BUS_5V` | 120 mA | Existing buzzer branch allocation |

The external load added to the module regulator is budgeted at about 5 mA:
receiver about 1 mA, both 4.7 kΩ MCU pullups low about 1.4 mA, detector pullup
about 0.33 mA, plus encoder/reference currents. The 500 mA row is **total domain
capacity**, not 500 mA available to peripherals. [Receiver data][rs485]

[Espressif recommends a supply capable of at least 500 mA][esp-power]. That does
not establish that the purchased module's LDO and tiny PCB can dissipate its
heat continuously. Qualify its 3.3 V droop and temperature with Wi-Fi transmit
bursts and the intended enclosure. Do not move PN532/OLED onto its regulator to
avoid the independent-rail interface.

At 5.016 V, assuming 85% efficiency for U3 and allowing 0.02 W for U6:

```text
P_5V ≈ (5.016 × 0.5) + (3.3 × 0.3) / 0.85
       + (5.016 × 0.12) + 0.02 ≈ 4.30 W
```

With 85% assumed front-end efficiency at 24 V:

```text
I_24V ≈ 4.30 / (24 × 0.85) ≈ 0.21 A
```

This fits the existing 5 W design ceiling. Retain a provisional 0.3 A
printer-side allocation pending measurements and the printer accessory budget.
It is not a regulated current limit. F1's 0.5 A nameplate does not turn it into
one; retain its actual time/current, thermal and assembly requirements from the
selected [Bourns fuse data][fuse]. USB-only service removes the NFC/OLED/buzzer
loads but still requires checking startup current and host behavior.

## Replacement BOM and verification boundary

Remove carrier USB parts J7, U5, R30, R31, C26, R35, R36 and D4. Remove carrier
MCU support R21, C21, SW1, R22, SW2, R23 and R24 because the module contains its
own reset/boot/strap circuitry. Replace integrated U1 with the socketed assembly.
Keep C22/C23. Repurpose Q2/R32/R33/R34 for bus-supply presence. Add U6, U7,
C30–C33 and R50/R51. Thus **67 − 8 − 7 + 8 = 60 circuit references**.

The CSV is the replacement carrier BOM, not a shopping delta. Every circuit row
matches one `electrical.json` component and carries its full pin-to-net map.
Procurement-only U1 rows are explicitly excluded from the circuit count.
Unqualified exact parts remain labelled as such; particularly the module,
socket stack and the retained 0805 10 µF capacitor selection require completion.
Existing external NFC/OLED/encoder/buzzer modules and harnesses retain their
specifications; they are loads outside the carrier circuit count.

Before applying bus power to a printer-connected assembly, complete the physical
mating and cable mapping, PCB implementation review, isolated branch tests,
USB-only backfeed measurements, both-rail sequencing tests, actual-module
thermal/transient tests and the mechanical contact-exclusion checks. Verify
that the receiver cannot drive the bus, that no termination/bias was added, and
that the full reader still works through U7. These are remaining acceptance
requirements, not results obtained from this proposal. JSON/BOM reconciliation
checks establish document consistency only.

## Primary evidence and local design sources

| Source | What it supports |
|---|---|
| [WMNologo SuperMini page and schematic][supermini] | Reference module power path and USB/external-power exclusivity; not clone qualification |
| [Espressif C3 hardware checklist][esp-power] | Supply capability recommendation |
| [TI LM66100 datasheet][ideal] | Exact pin functions, CE-to-VOUT reverse-blocking connection, unused ST connection |
| [TI TCA9517 datasheet][i2c] | Supply domains, powered-off isolation, EN pullup and B-side offset restrictions |
| [TI THVD1450 datasheet][rs485] | Receiver pin map, supply current and power-off loading |
| [onsemi BSS138LT1 datasheet][sense] | Detector MOSFET pin map and limits |
| [TI LMR36510 datasheet][lmr] | Retained bus buck and recommended operating limits |
| [Diodes AP63203 family datasheet][ap] | Retained independent peripheral buck |
| [Molex 43045-0600][connector] | Candidate connector part, not verified Bambu cable mapping |
| [Bourns SF-2410FP-T datasheet][fuse] | Branch fuse and its assembly/thermal requirements |
| [Printer-station power-right map][socket] | Existing carrier socket pad numbering |
| [Existing bus-reader manifest][old-manifest] and [BOM][old-bom] | Retained selected parts and original reference designators |

[supermini]: https://wiki.nologo.tech/en/product/esp32/esp32c3SuperMini/esp32C3SuperMini.html
[esp-power]: https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/schematic-checklist.html
[ideal]: https://www.ti.com/lit/ds/symlink/lm66100.pdf
[i2c]: https://www.ti.com/lit/ds/symlink/tca9517.pdf
[rs485]: https://www.ti.com/lit/ds/symlink/thvd1450.pdf
[sense]: https://www.onsemi.com/download/data-sheet/pdf/bss138lt1-d.pdf
[lmr]: https://www.ti.com/lit/ds/symlink/lmr36510.pdf
[ap]: https://www.diodes.com/datasheet/download/AP63200-AP63201-AP63203-AP63205.pdf
[connector]: https://www.molex.com/en-us/products/part-detail/43045-0600
[fuse]: https://www.bourns.com/docs/product-datasheets/sf-2410fp-t.pdf
[socket]: ../../printer-station/protoboard/power-right.xml
[old-manifest]: ../kicad/components.json
[old-bom]: ../bom.csv
