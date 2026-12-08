> **Superseded — rev A reference only.** The current design is the [rev B packet](rev-b-packet/README.md): standard board layout, socketed Super Mini and mechanical USB/Bambu interlock. The specifications, CAD links and test results below describe rev A and do not validate rev B.

# Bus Tag Reader — rev A prototype

Bus Tag Reader is a **new device** in the Spoolwarden hardware family. It combines the Tag Reader's
PN532 NFC interface, OLED, rotary encoder and buzzer with two six-contact bus connectors, power from the
printer's nominal 24 V bus, and a receive-only RS-485 diagnostic input.

Device ID: `bus-tag-reader`. The electrical source is the [KiCad project](kicad/bus-tag-reader.kicad_pro),
with a [six-sheet schematic](kicad/bus-tag-reader.kicad_sch). The [catalogue](catalogue.xml),
[BOM](bom.md), [power design](power-design.md), [USB service circuit](usb-service.md),
[diagnostic contract](diagnostics.md) and [validation record](validation.md) describe this device.

For review, open the [schematic PDF](images/bus-tag-reader-schematic.pdf),
[PCB assembly view](images/pcb-assembly.svg), [top copper](images/pcb-top-copper.svg),
or [bottom copper](images/pcb-bottom-copper.svg). Both copper views look down from the component side;
the bottom view is not mirrored. The [routed PCB](kicad/bus-tag-reader.kicad_pcb) is the editable source.

**Status:** engineering prototype. The hardware design is reviewable, but no physical board, cable fit,
H2D installation, printer current allocation, NFC performance or capture firmware has been bench validated.
R40–R43 are deliberately unpopulated in the initial assembly. They connect the reader's electronics to
the bus only after the connector mapping has been checked. Every one of the six pass-through conductors
is present regardless of those links or the firmware state.

## What connects where

| Reference | Connection | Use |
|---|---|---|
| J1, J2 | Molex 43045-0600, two-row six-contact right-angle headers | Insert into a qualified six-wire Bambu cable link; the two board ports are electrically symmetric |
| J3 | JST-XH, four contacts | PN532 module, I²C mode, powered at 3.3 V |
| J4 | JST-XH, four contacts | SSD1306 128×64 OLED, I²C, powered at 3.3 V |
| J5 | JST-XH, five contacts | Bare EC11 quadrature encoder and independent push switch |
| J6 | JST-XH, two contacts | Passive magnetic buzzer, 5 V coil drive |
| J7 | USB-C, USB 2.0 service data | Flashing and diagnostics while the board is powered from the bus or a bench supply |

The proposed stock-cable mate is the Micro-Fit 3.0 family. The exact selected header is a **candidate
requiring a genuine-cable fit check**, rather than an OEM-certified component. Verify the latch, key,
contact engagement and complete added-cable chain. A generic six-wire assembly is not automatically a
Bambu-compatible cable. The mating housing is Molex 43025-0600; its pin numbering is a physical contact
identifier, not a visual left-to-right wiring recipe. See [connector qualification](validation.md).

Both bus ports carry all six contacts directly, J1.1 to J2.1 through J1.6 to J2.6. There is no controller,
fuse or switch in that through path. The four local links branch off the through wiring. The two extra
contacts are preserved because measured recent AMS links carry buffer-related signals on them.

### Provisional bus assignment

The following mapping is **derived**, not metered on this board. It reconciles the published notch-up
port view with the Molex numbering convention and the independent four-pin OpenAMS mapping. The
qualification procedure takes precedence over this table if the actual hardware differs.

| Molex physical contact | Provisional function | Local connection |
|---:|---|---|
| 1 | RS-485 inverting, Bambu `sig-A` | R43, 10 Ω, to transceiver B |
| 2 | Bus ground | R41, 0 Ω, to local ground |
| 3 | Nominal +24 V | R40, 0 Ω, to the fused local power branch |
| 4 | Auxiliary/buffer conductor | Direct pass only |
| 5 | Auxiliary/buffer conductor | Direct pass only |
| 6 | RS-485 non-inverting, Bambu `sig-B` | R42, 10 Ω, to transceiver A |

Do not equate Bambu's `sig-A`/`sig-B` names with a transceiver manufacturer's A/B labels. The metered
reverse-engineering source reports the opposite naming convention. No four-pin adaptation is released
with this device; a four-pin harness requires a separate mapping and power-budget qualification.

## Power and service USB

The local branch is: bus supply → R40 → 0.5 A fuse → reverse-blocking diode → TVS clamp → R1 jumper →
65 V rated LMR36510 regulator. That produces nominal 5.016 V for the buzzer and the AP63203 regulator,
which supplies the MCU, PN532, OLED and receiver at 3.3 V. R41 connects the local return to bus ground.
The branch fuse does not sit in the downstream AMS power path.

The design allocates **0.3 A at a nominal 24 V input** to the reader pending measurement and printer
budget confirmation. This is an allocation, not an electronic 0.3 A current limit. The upstream buck
has a 5 W output ceiling; the 3.3 V regulator's 2 A component rating does not increase that ceiling.
The through path has a **5 A design target**, subject to copper, connector, cable and thermal validation.
It is not a measured assembly rating or a claim that a printer grants that amount of current.

USB VBUS only senses the presence of a powered host. A TS3USB221 switch connects D+/D− when that host
is present and isolates them when it is absent. USB cannot supply the 5 V or 3.3 V rails. A USB cable
alone therefore cannot power or flash this board. Full connection details and the four power states
are in [usb-service.md](usb-service.md).

For isolated bring-up, disconnect both bus cables, leave R40–R43 open, and use a current-limited nominal
24 V bench supply on the local `BUS_24V` side of R40 and the local `GND` side of R41. This exercises F1
and D1 without driving the bus connector contacts. Do not connect a bench supply across an attached
printer cable. Use insulated test leads; apply power only after polarity and isolation checks.

## Peripheral harnesses

These orders retain the existing Tag Reader harness convention. Find PCB pin 1 using the square pad
and the connector's numbered fabrication drawing. Confirm a cable's order with continuity, viewing the
mating face and wire-entry face as different views.

| Header | Pin 1 | Pin 2 | Pin 3 | Pin 4 | Pin 5 |
|---|---|---|---|---|---|
| J3 — PN532 | GND | 3V3 | SDA | SCL | — |
| J4 — OLED | GND | 3V3 | SCL | SDA | — |
| J5 — encoder | A / CLK | Common / GND | B / DT | Push switch | 3V3 for other switch leg |
| J6 — buzzer | 5V_LOCAL / positive | BZ_MINUS / switched negative | — | — | — |

The OLED and PN532 cable orders differ. Set the PN532 module to I²C mode and verify its actual power
input requirements. Its expected address is `0x24`; the expected OLED address is `0x3C`. Their module
pull-ups must go to 3.3 V. R27/R28 are optional board pull-ups and start unpopulated; select their
population after checking the fitted module pull-ups and measured I²C waveforms.

The encoder switch closes to 3.3 V and is active high; the firmware must provide the appropriate
pull-down. The buzzer is a bare passive coil driven through Q1 with a flyback diode. Q1 uses the normal
AO3400A SOT-23 mapping, **1 gate, 2 source, 3 drain**, rather than the original board's remapped BS170
footprint convention.

### Application pins

| Constant | C3 GPIO | Function |
|---|---:|---|
| `PIN_SDA` | 5 | PN532 and OLED I²C data |
| `PIN_SCL` | 6 | PN532 and OLED I²C clock |
| `PIN_ENC_CLK` | 3 | Encoder A |
| `PIN_ENC_DT` | 4 | Encoder B |
| `PIN_ENC_SW` | 1 | Encoder push switch, active high |
| `PIN_BUZZER` | 0 | Buzzer PWM |
| `PIN_BUS_RX` | 20 | UART1 receive input from U4 |

GPIO18/19 remain native USB. GPIO2/8/9 have boot strapping functions, not application allocations.
SW1 resets EN; SW2 pulls GPIO9 low for download mode. GPIO21, GPIO7 and GPIO10 are unused by this
hardware. The new firmware target must preserve the existing NFC polling behavior and must not infer
that an IRQ/reset signal is wired merely because it appears in the old reader's library constructor.

## Diagnostic operation

U4 is a THVD1450 receiver used at 3.3 V. Its driver enable, transmit input and active-low receiver-enable
pins are hard-wired to ground. There is no GPIO-controlled transmit path. The board adds no termination
or external bus bias. Both UART data capture and the NFC application can stop without opening the
six-wire copper passthrough.

The firmware contract is UART1, GPIO20, **1,228,800 baud, eight data bits, even parity, one stop bit**.
Use an independent receive task and bounded RAM buffering; NFC polls and HTTPS calls must not control
when bytes are drained. The contract in [diagnostics.md](diagnostics.md) specifies framing, CRC checks,
overflow counters and model-dependent decoded fields.

The hardware repository does **not** contain a finished capture firmware or a validated new software
board target. The existing reader application is the functional baseline. A separate `bus-tag-reader`
target in the software repository is required for device identity, diagnostic capture, module/SDK
compatibility, and the final firmware bench test. The catalogue records this status explicitly.

## Assembly and verification

The board is a separate SMT design with through-hole bus and peripheral headers. Its intended outline
is 100 × 70 mm with four M3 holes at (4,4), (96,4), (4,66), (96,66) mm. The ESP32 antenna extends beyond
the upper edge. Reserve antenna clearance and connector retention in a new enclosure; the existing
USB reader's case is not a fit reference.

Use the selected footprints and parts together. In particular, U2's exposed thermal pad, U5's DRC
exposed pad, the Espressif module's ground lands, and F1/L2's custom land patterns are part of the design.
The 0.5 A F1 fuse specifies a **235 ±5 °C peak reflow profile**. Use a qualified compatible profile or
a controlled second assembly operation for F1.

Start with the four qualification links and both optional I²C pull-ups unpopulated. Complete the
[bench checklist](validation.md), including supply qualification, full six-wire cable continuity,
power-state checks, loaded through-path temperature, NFC range, and capture error counts. Record actual
results there. Static CAD checks do not replace those measurements.

## Rebuilding and checking the design

Run from the repository root, using Python with KiCad's `pcbnew` module for PCB generation:

```sh
python tools/generate_bus_tag_reader.py
python devices/bus-tag-reader/check_design.py --self-test
/usr/bin/python3 tools/generate_bus_tag_reader_pcb.py
/usr/bin/python3 devices/bus-tag-reader/check_pcb.py --self-test
kicad-cli sch erc --exit-code-violations devices/bus-tag-reader/kicad/bus-tag-reader.kicad_sch
kicad-cli pcb drc --schematic-parity --exit-code-violations devices/bus-tag-reader/kicad/bus-tag-reader.kicad_pcb
python tools/export_bus_tag_reader.py
```

The schematic generator writes only this device's CAD. The PCB placement/routing procedure and the
verification results are recorded in [design-notes.md](design-notes.md) and
[verification.md](verification.md). The PCB generator imports the checked-in routing session by default.
