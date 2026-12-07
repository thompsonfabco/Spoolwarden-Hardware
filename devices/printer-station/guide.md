# Tag Reader build guide (ESP32-C3)

The Tag Reader is a small box by the printer. Tap a spool's NFC tag, pick the printer and slot with a knob, and the
Hub links that spool to the slot. It has a PN532 NFC module, a 128x64 OLED, a rotary encoder with a push switch and a
buzzer, on an ESP32-C3 Super Mini. It reaches the Hub over Wi-Fi and HTTPS, and takes signed firmware updates over the
air.

The Tag Reader's Hub API, firmware build and update steps are in
[reader/README.md](https://github.com/thompsonfabco/Spoolwarden/blob/main/reader/README.md). This guide covers the
build, wiring, case, first flash and bench checks. The parts to buy are in [bom.md](bom.md), the checked data is in
[catalogue.xml](catalogue.xml), and the circuit is the KiCad schematic in [kicad/](kicad/), exported as
[images/schematic.svg](images/schematic.svg) and [images/schematic.pdf](images/schematic.pdf).

![Tag Reader schematic](images/schematic.svg)

## The C3 module

Get a right-side power ESP32-C3 Super Mini: 5V, GND and 3V3 on the right row, seen from above with the USB socket up.
Every board in this guide is made for it. Check a module before you solder:

1. Hold it with its USB-C socket at the top and its chip facing you.
2. Read the labels printed beside the pins: 5V, G and 3V3 must be the top three pins of the right row.

> **Warning:** a module with a different pin order feeds 5 V into a GPIO pin and can destroy the C3 and the modules on
> the board. Before you plug U1 in, check that the 5V label on the module sits over the 5V label on the board's
> socket, at the USB end.

## Choose your build

| Build | Who fits what | Board files |
|---|---|---|
| Through-hole board | You fit every part | [board/](board/) `*-tht-power-right*` |
| JLCPCB board | JLCPCB fits Q1 (AO3400A), RG1, RP1 and D1 (M7). You fit J1-J4 and the U1 sockets | [board/](board/) `*-smt-power-right*` |
| Protoboard | You fit every part, with no plugs | [protoboard/](protoboard/) |
| No board | Modules wired straight to the C3, the buzzer driver on a scrap of protoboard | None |

Buy the parts in [bom.md](bom.md). The through-hole board takes a BS170 and a 1N4001 and axial resistors; the JLCPCB
board's driver parts are surface-mount (AO3400A, M7, 0603).

## Pins

| Function | C3 GPIO | Constant |
|---|---|---|
| I2C SDA (PN532, OLED) | 5 | `PIN_SDA` |
| I2C SCL (PN532, OLED) | 6 | `PIN_SCL` |
| Encoder CLK (A) | 3 | `PIN_ENC_CLK` |
| Encoder DT (B) | 4 | `PIN_ENC_DT` |
| Encoder push switch, other side to 3V3 | 1 | `PIN_ENC_SW` |
| Buzzer driver (Q1's gate, through RG1); high = on | 0 | `PIN_BUZZER` |

Leave the PN532's IRQ and RSTO unconnected. Never use GPIO 2, 8 or 9 (strapping pins) or GPIO 18 and 19 (the USB
pair).

### Connectors

Board builds only. Every off-board module plugs into a JST-XH header along the bottom edge. The silkscreen names each
header's function and each pin above it, and puts its reference and a dot under pin 1 below it.

| Ref | Type | Pin order (pin 1 first) | To |
|---|---|---|---|
| J1 | JST-XH 4-pin | GND 3V3 SDA SCL | PN532 (U2): GND, VCC, SDA, SCL |
| J2 | JST-XH 4-pin | GND 3V3 SCL SDA | OLED (U3): GND, VCC, SCL, SDA |
| J3 | JST-XH 5-pin | A C B SW 3V3 | Encoder (SW1): A, C, B, S1, S2 |
| J4 | JST-XH 2-pin | 5V BZ- | Buzzer (BZ1): +, - |

J1 is turned round, so its pin 1 (GND) is the end nearest J2: follow the silkscreen, not the position. J1 and J2
are both 4-pin but differ in their last two pins, so put each plug in its own header. J3 is the only 5-pin header.

1. Crimp each harness with the header's pin order at the plug.
2. Wire the other end to the module by name, not by position.
3. Buzzer: 5V to its + lead and BZ- to its - lead.
4. Encoder: A and B to its A and B pins, C to its common, SW to switch leg S1 and 3V3 to switch leg S2. J3's order is
   the EC11's leg order: A C B, then S1 S2.

## Order the board

Through-hole board:

1. On jlcpcb.com, or at any board maker that takes Gerbers, upload
   [board/gerbers-tht-power-right.zip](board/gerbers-tht-power-right.zip): 2 layers, 1.6 mm.
2. Leave assembly off.
3. Buy the driver parts, the headers and the harness parts from [bom.md](bom.md).

JLCPCB board:

1. On jlcpcb.com, upload [board/gerbers-smt-power-right.zip](board/gerbers-smt-power-right.zip): 2 layers, 1.6 mm.
2. Turn on assembly, top side. Every part is a JLCPCB basic part, so the economic assembly service is enough.
3. Upload [board/jlcpcb-bom-smt-power-right.csv](board/jlcpcb-bom-smt-power-right.csv) and
   [board/jlcpcb-cpl-smt-power-right.csv](board/jlcpcb-cpl-smt-power-right.csv).
4. In the placement preview, check D1: its band (cathode) must be at the end toward the top of the board, the 5V
   side, away from J4. A diode turned round puts 5 V through it and Q1 whenever the buzzer is driven.
5. In the same preview, check Q1: its single drain pin is on the side toward D1 and J4 (the BZ- track), and its gate
   and source pins are on the other side. RG1 and RP1 have no polarity. Correct a rotation in the preview if a part
   shows otherwise.
6. Pay for the order. [bom.md](bom.md#jlcpcb-assembly-board) lists what JLCPCB fits and what you still buy.

Both boards are 89 x 52 mm, the ElectroCookie full-board outline and holes
([hole positions](../../standard.md#assembly-and-enclosures)), so they fit cases made for it.

| View | Through-hole board | JLCPCB board |
|---|---|---|
| Top | [board-tht-power-right-top.svg](board/board-tht-power-right-top.svg) | [board-smt-power-right-top.svg](board/board-smt-power-right-top.svg) |
| Bottom (mirrored) | [board-tht-power-right-bottom.svg](board/board-tht-power-right-bottom.svg) | [board-smt-power-right-bottom.svg](board/board-smt-power-right-bottom.svg) |
| Both, with the title block | [board-tht-power-right.pdf](board/board-tht-power-right.pdf) | [board-smt-power-right.pdf](board/board-smt-power-right.pdf) |
| 3D model | [board-tht-power-right.step](board/board-tht-power-right.step) | [board-smt-power-right.step](board/board-smt-power-right.step) |
| Gerbers and drill files | [gerbers-tht-power-right.zip](board/gerbers-tht-power-right.zip) | [gerbers-smt-power-right.zip](board/gerbers-smt-power-right.zip) |
| Assembly files | | [jlcpcb-bom-smt-power-right.csv](board/jlcpcb-bom-smt-power-right.csv), [jlcpcb-cpl-smt-power-right.csv](board/jlcpcb-cpl-smt-power-right.csv) |

## Build the board

U1 plugs into two 1x8 female headers and is never soldered. It sits at one short end of the board with its USB-C
facing off that edge, so a cable reaches it in a case. An M3 hole sits under the module, between its socket rows.

On the JLCPCB board Q1, RG1, RP1 and D1 come fitted: skip step 2.

1. Solder the two 1x8 female headers. Plug U1 into them while soldering so the rows stay square and 15.24 mm apart,
   then take U1 out.
2. Solder RG1 (220 Ω) and RP1 (100 kΩ), then D1 (1N4001) with its band at the end marked K, then Q1 (BS170) with its
   flat face matching its outline on the silkscreen.
3. Solder J1-J4, each with its body over its outline on the silkscreen.
4. With a meter, check that 3V3 and GND are not shorted (J1 pins 2 and 1), and that 5V and GND are not shorted
   (J4 pin 1 to J1 pin 1).
5. Crimp the four harnesses (see [Connectors](#connectors)).
6. Fit the M3 screw or standoff under U1. Then plug U1 in with its USB-C socket at the board edge, by the "USB"
   arrows, and its 5V pin over the socket's 5V label (the silkscreen reads "C3 POWER-RIGHT").
7. Plug in each harness, pin 1 to pin 1.
8. Follow [First build and flash](#first-build-and-flash), then work through the [bench checks](#bench-checks).

## Protoboard build

Build the Tag Reader on one ElectroCookie full board. There are no plugs: each device's wires (PN532, OLED, encoder,
buzzer) are soldered straight into numbered holes. The step list and the hole list are in
[power-right-steps.md](protoboard/power-right-steps.md); print the sheet from
[A4](protoboard/power-right-a4.pdf) or [Letter](protoboard/power-right-letter.pdf).

![Protoboard, top view](protoboard/power-right-top.svg)

![Protoboard, solder side, mirrored](protoboard/power-right-solder.svg)

- Holes are named as printed on the board: a letter A to J and a number 1 to 30. At each number, holes F to J are
  joined by one copper strip and A to E by another.
- Circles are parts, each with a number. Rounded squares are the device wires, one per wire, numbered and named for
  their signal. Wire links between holes carry no number.

Order of work:

1. Fit the M3 screw or standoff. The M3 hole and the link pads are under U1's USB end, so fit it, and every wire there,
   before U1 goes in.
2. Build the board from [power-right-steps.md](protoboard/power-right-steps.md), in its order. Use solid-core insulated
   wire, solder each device wire from the top, then tie each device's bundle to the board edge. Leave the + link pads
   open.
3. Plug U1 in last.
4. Follow [First build and flash](#first-build-and-flash), then work through the [bench checks](#bench-checks).

## No-board build

1. Wire each module straight to the C3 as in [Wire the modules](#wire-the-modules).
2. Build the buzzer driver (Q1, RG1, RP1, D1) on a scrap of protoboard, as in [Buzzer driver](#buzzer-driver).
3. Follow [First build and flash](#first-build-and-flash), then work through the [bench checks](#bench-checks).

## Wire the modules

All modules run from the C3's 3V3 pin and every GND goes to the C3's G. The buzzer runs from the C3's 5V pin through
its driver stage. The C3 itself is powered from its USB-C socket. Wire each module from its own silkscreen, not from
the pin tables here.

| Module | Connections |
|---|---|
| U2 PN532 (GND VCC SDA SCL on the 4-pin header) | GND to G, VCC to 3V3, SDA to GPIO 5, SCL to GPIO 6 |
| U3 OLED (GND VCC SCL SDA) | GND to G, VCC to 3V3, SDA to GPIO 5, SCL to GPIO 6 (shares the bus with the PN532) |
| SW1 encoder (EC11: A C B on the three-pin side, S1 S2 on the two-pin side) | A (CLK) to GPIO 3, B (DT) to GPIO 4, C to G; S1 to GPIO 1, S2 to 3V3 |
| BZ1 buzzer (+ and -, follow the + mark) | + to the C3's 5V pin, - to Q1's drain |
| U1 ESP32-C3 Super Mini, USB up | Right row: 5V GND 3V3 GPIO4 GPIO3 GPIO2 GPIO1 GPIO0. Other row: GPIO5 GPIO6 GPIO7 GPIO8 GPIO9 GPIO10 GPIO20 GPIO21 |

### PN532 I2C mode

1. Switch the power off.
2. Set the module's two switches to the I2C setting on its silkscreen. On the Elechouse NFC Module V3, set switch 1
   ON and switch 2 OFF.
3. Follow the module's own silkscreen, not a table from another board. A module left in HSU (UART) mode gives no
   answer at 0x24, and the serial log at boot says `PN532 not found`.

### Encoder

1. Turn the knob: if it moves the wrong way, swap the CLK and DT wires.
2. The push switch goes between GPIO 1 and 3V3. A stock KY-040 module joins its switch to its own GND pin, so a press is
   never seen: if you use one, rewire its switch to 3V3. The EC11 in the [BOM](bom.md) has separate switch legs and
   needs no change.

### Buzzer driver

The driver switches the buzzer on the low side. Wire it as follows (the board builds already have it):

1. Buzzer + to 5V, buzzer - to Q1's drain (D), Q1's source (S) to G.
2. Q1's gate (G) to GPIO 0 through RG1 (220 Ω), and RP1 (100 kΩ) from the gate to G, so the buzzer stays silent while
   the C3 resets.
3. D1 across the buzzer: cathode (the banded end) to 5V, anode to Q1's drain.
4. BS170 legs, flat face toward you: D G S, left to right.

The C3 drives Q1's gate at only 3.3 V, so check the buzzer on the bench:

1. With the buzzer beeping it should sound clear and loud.
2. If it is weak, measure the voltage from Q1's drain to its source while a tone plays: a reading well above 0.3 V means
   the MOSFET isn't fully on.
3. Replace a BS170 with a logic-level N-MOSFET whose datasheet gives RDS(on) at a gate voltage of 2.5 V or lower, wired
   by its G, D and S labels, with the same 220 Ω and 100 kΩ.

## Case

The case is in [enclosures/printer-station/](../../enclosures/printer-station/). It has three parts, and the 3MF is the
print file for all three; the STEP files are for editing the design.

| Part | File |
|---|---|
| Body | [printer scan station-Body.step](../../enclosures/printer-station/printer%20scan%20station-Body.step) |
| Face | [printer scan station-Face.step](../../enclosures/printer-station/printer%20scan%20station-Face.step) |
| Retainer | [printer scan station-Retainer.step](../../enclosures/printer-station/printer%20scan%20station-Retainer.step) |
| Print file for all three | [printer scan station.3mf](../../enclosures/printer-station/printer%20scan%20station.3mf) |

Before printing, check that the C3's USB-C plug, the OLED window, the encoder shaft and the PN532 antenna area line
up. The models are licensed CC BY-NC-SA 4.0 ([licence](../../enclosures/LICENSE)).

## First build and flash

The firmware needs the Wi-Fi details, the Hub's base URL, the reader token and the update public key compiled in. The
steps are in [reader/README.md](https://github.com/thompsonfabco/Spoolwarden/blob/main/reader/README.md):

1. Create `src/secrets.h` from `src/secrets.example.h` and fill it in. Never commit it.
2. Create the update signing key once, and put its public key in `secrets.h`.
3. Build and flash over USB once: `pio run -e esp32-c3-supermini -t upload`.

After that, updates go over Wi-Fi: publish a signed build, then hold the knob 4 s on the Tag Reader.

## Bench checks

- [ ] Board builds: the 5V label on U1 sits over the board's 5V label, checked before U1 is first powered on the
  board.
- [ ] The PN532's switches are at the I2C setting on its silkscreen. The serial log at boot prints the idle level of SDA
  and SCL (`I2C idle: ...`): both must read 1 in the "no pull" pair, which means the modules' own pull-ups hold the
  bus high. The log also shows `PN532 found`, and lists the I2C addresses that answer: 0x24 is the PN532 and 0x3C the
  OLED.
- [ ] The OLED shows the printer name, the slot label and the slot's contents.
- [ ] **Tap:** a known tag sends to the shown slot. The screen and the beeps show the result (`set`: two short
  beeps).
- [ ] **Turn:** each detent moves one slot, in the expected direction, on the screen.
- [ ] **Press:** sends the last tag again to the shown slot.
- [ ] **Hold 1 s:** a tick sounds, and letting go opens the printer list. Turn and press to pick a printer.
- [ ] **Hold 4 s:** the Tag Reader checks for an update and installs a newer signed build, then restarts and keeps it.
- [ ] The buzzer is silent when idle, including during reset and boot.
- [ ] The beeps are clear and loud (see [Buzzer driver](#buzzer-driver)).
- [ ] USB current during a tag read is measured, and the 3V3 rail holds.
- [ ] The build fits the case, with the USB-C plug, the OLED, the knob and the PN532 in place.

Record the firmware build, date and measured current in [catalogue.xml](catalogue.xml) (`validated` and `power`), and
the result in the [bench results](#bench-results) table below.

## Bench results

| Date | Firmware | Result | Measured mA | Notes |
|---|---|---|---|---|
| | | | | |

The reasoning, datasheet figures and open points behind this guide are in [design-notes.md](design-notes.md).
