# Weigh Station display build guide (ESP32-C3)

The Weigh Station display is the screen and button unit of the Weigh Station. It has a yellow (Hold) and a red
(Discard) illuminated button, a 128x64 OLED, a buzzer, a speaker on a MAX98357 amplifier, a room-air sensor and an
optional PN532 tag reader. It is built on an ESP32-C3 Super Mini and plugs into the Weigh Station's USB. This guide
covers firmware 11 and later.

The display's behaviour, its serial protocol, the speech format and the firmware update notes are in Spoolwarden's
[station/PANEL.md](https://github.com/thompsonfabco/Spoolwarden/blob/main/station/PANEL.md). This guide covers the
parts, wiring, assembly, first flash and bench checks. The checked data for this device is in
[catalogue.xml](catalogue.xml), and the parts to buy, with Amazon listing links, are in [bom.md](bom.md). The
through-hole board's circuit is the KiCad schematic in [kicad/](kicad/), exported as
[images/schematic.svg](images/schematic.svg) and [images/schematic.pdf](images/schematic.pdf): those drawings show the
through-hole board, not the JLCPCB board. The JLCPCB board's circuit is
[kicad-smt/intake-panel-smt.kicad_sch](kicad-smt/intake-panel-smt.kicad_sch). [images/wiring.svg](images/wiring.svg) is
an overview drawing, not a full circuit.

![Weigh Station display wiring overview](images/wiring.svg)

## Before you start

**The C3 module (U1).** Get a right-side power ESP32-C3 Super Mini: 5V, GND and 3V3 on the right row, seen from above
with the USB socket up. To check a module before soldering, hold it component side up with the USB-C socket at the
top and read the labels printed on the module: 5V, G and 3V3 must be the top three pins of the right row.

> **Warning:** a module with its power pins elsewhere puts 5V on a GPIO pin and can destroy the C3 and the modules on
> the board. Before you plug U1 in, check that the 5V label on the module sits over the 5V label on the board's
> socket, at the USB end.

## Choose your build

| Build | What you order | Amplifier and speaker |
|---|---|---|
| Through-hole board | The bare board, from any maker that takes Gerbers; you solder every part | Amplifier module U2 in socket XU2; the speaker goes into the module's screw terminal |
| JLCPCB board | The board with assembly: JLCPCB fits the surface-mount parts, you fit the headers | MAX98357A chip U2 with C2, C3, RSD2, FB1 and FB2, fitted by JLCPCB; the speaker plugs into J6 |
| Protoboard | One ElectroCookie full-size board (BRD1), no custom board; device wires are soldered in, with no plugs | Amplifier module U2 in socket XU2; the speaker goes into the module's screw terminal |

The board's silkscreen reads "C3 POWER-RIGHT", with 5V, GND and 3V3 marked beside the power-row holes of U1's socket.

| File | Through-hole board | JLCPCB board |
|---|---|---|
| Top and bottom views (PDF, with the title block) | [board-tht-power-right.pdf](board/board-tht-power-right.pdf) | [board-smt-power-right.pdf](board/board-smt-power-right.pdf) |
| Top view, bottom view (mirrored) | [top](board/board-tht-power-right-top.svg), [bottom](board/board-tht-power-right-bottom.svg) | [top](board/board-smt-power-right-top.svg), [bottom](board/board-smt-power-right-bottom.svg) |
| 3D model | [board-tht-power-right.step](board/board-tht-power-right.step) | [board-smt-power-right.step](board/board-smt-power-right.step) |
| Gerbers and drill files | [gerbers-tht-power-right.zip](board/gerbers-tht-power-right.zip) | [gerbers-smt-power-right.zip](board/gerbers-smt-power-right.zip) |
| Assembly files | none | [jlcpcb-bom-smt-power-right.csv](board/jlcpcb-bom-smt-power-right.csv), [jlcpcb-cpl-smt-power-right.csv](board/jlcpcb-cpl-smt-power-right.csv) |

### Parts

[bom.md](bom.md) has each part's listing and, for the JLCPCB board, its LCSC number. Quantities per build:

| Ref | Part | Through-hole board | JLCPCB board | Protoboard |
|---|---|---|---|---|
| BRD1 | ElectroCookie full-size board | none | none | 1 |
| U1 | ESP32-C3 Super Mini, right-side power | 1 | 1 | 1 |
| XU1 | 8-pin female header: socket for U1, so its USB-C plug clears the M3 screw head | 2 | 2 | 2 |
| U2 | MAX98357 amplifier: module, or the MAX98357A chip | module | chip, fitted by JLCPCB | module |
| XU2 | 7-pin female header: socket for the U2 module | 1 | none | 1 |
| C2, C3, RSD2 | Supply bypass and SD_MODE pull-up for the U2 chip | none | required, fitted by JLCPCB | none |
| RSD1 | SD pull-up to 3V3 | 0 or 1: only if SD reads near 0 V | none: not on this board | 0 or 1: only if SD reads near 0 V |
| FB1, FB2 | Ferrite beads in series with the speaker outputs: the speaker connects to U2 only through them, so they stay in the JLCPCB order | none | 2, fitted by JLCPCB | none |
| Q1, Q2 | LED switches | BS170 | AO3400A, fitted by JLCPCB | BS170 |
| RG1, RG2, RP1, RP2 | Gate resistors (2) and gate pull-downs (2), so the LEDs stay dark during reset | 4 | fitted by JLCPCB | 4 |
| RI1, RI2 | I2C pull-ups, only if no I2C board has them | 0 or 2 | none: not on this board; whether the modules carry their own is UNVERIFIED, so [check them before wiring](#i2c-pull-ups) | none: keep the sensor board's |
| C1 | 470 µF on the 5 V rail | 0 or 1: only if 5 V sags on speech peaks | 1, fitted by JLCPCB | none |
| J1-J5 | JST-XH headers and plugs: 4-pin x4 (J1-J4), 3-pin x1 (J5) | 5 | 5 | none |
| J6 | JST-XH 2-pin header and plug: the speaker | none | 1, required | none |
| J7 | JST-XH 4-pin header and plug, for U7 | 0 or 1: only with U7 | 0 or 1: only with U7 | none |
| F1, F2 | Wire ferrules for the speaker wire | 2 | none | 2 |
| LS1 | Speaker, 8 Ω, 3 W, sealed | 1 | 1 | 1 |
| U3, U4, BZ1, SW1, SW2 | OLED, air sensor, buzzer module, yellow and red illuminated buttons | 1 each, 2 buttons | same | same |
| U7 | PN532 NFC module, optional tag reader | 0 or 1 | 0 or 1 | 0 or 1 |

The datasheet limits for each active part, with their sources, are in [catalogue.xml](catalogue.xml).

## Pins

| Function | C3 GPIO | Constant |
|---|---|---|
| I2C SDA (OLED, air sensor, PN532) | 5 | `PIN_SDA` |
| I2C SCL (OLED, air sensor, PN532) | 6 | `PIN_SCL` |
| Buzzer signal | 0 | `PIN_BUZZER` |
| Yellow (Hold) switch, other side to G | 3 | `PIN_BTN_HOLD` |
| Red (Discard) switch, other side to G | 4 | `PIN_BTN_DISCARD` |
| Yellow LED MOSFET gate | 1 | `PIN_LAMP_HOLD` |
| Red LED MOSFET gate | 7 | `PIN_LAMP_DISCARD` |
| Amplifier BCLK | 10 | `PIN_I2S_BCLK` |
| Amplifier LRC | 20 | `PIN_I2S_LRC` |
| Amplifier DIN | 21 | `PIN_I2S_DIN` |

Never use GPIO 2, 8 or 9, which are strapping pins, or GPIO 18 and 19, which are the USB pair. The buttons use the C3's
internal pull-ups, so each switch goes between its pin and G with nothing else.

## Connectors

On the boards, every part off the main board plugs in through a JST-XH connector (2.50 mm pitch), so the board can come
out of its case without desoldering. The protoboard build uses no plugs: each device's wires are soldered into the
board, in the holes [power-right-steps.md](protoboard/power-right-steps.md) lists.

| Ref | Type | Pin order (pin 1 first) | To |
|---|---|---|---|
| J1 | JST-XH 4-pin | GND 3V3 SCL SDA | OLED U3 (header OLED) |
| J2 | JST-XH 4-pin | 3V3 GND SCL SDA | Air sensor U4, or U5 and U6 (header AIR) |
| J3 | JST-XH 4-pin | GND SW 5V LED- | Yellow button SW1: SW to GPIO 3, LED- to Q1's drain (header YELLOW) |
| J4 | JST-XH 4-pin | GND SW 5V LED- | Red button SW2: SW to GPIO 4, LED- to Q2's drain (header RED) |
| J5 | JST-XH 3-pin | 3V3 S GND | Buzzer BZ1: S to GPIO 0 (header BUZZER) |
| J6 | JST-XH 2-pin, JLCPCB board only | + - | Speaker LS1 (header SPEAKER). On the other builds the speaker goes into the amplifier module's screw terminal |
| J7 | JST-XH 4-pin | GND 3V3 SDA SCL | PN532 reader U7, optional (header NFC) |

Make each harness with the header's pin order at the plug.

> **Warning:** a plug fits any header with the same pin count, and a smaller XH plug can also be forced into a larger
> header offset by one pin. Any plug in a header of another function connects the wrong wires. A buzzer plug in a button
> header (J3 or J4) puts 5 V on the buzzer's GND pin, or on its S pin if it is offset by one. An OLED or sensor plug in a
> button header puts 5 V on a 3.3 V part. A button plug in an I2C header (J1, J2 or J7) puts 3V3 and G across the button's
> switch, so pressing the button shorts them. An air sensor plug in J1 or J7, or an OLED or PN532 plug in J2, reverses the
> module's power. Before you plug any harness in, check each plug against its header's label.

1. Read each header's label on the board (OLED, AIR, NFC, YELLOW, RED, BUZZER, and SPEAKER on the JLCPCB board).
2. Find pin 1 on the header: the pin at the header's pin-1 dot (J5 is turned round, so its pin 1 is its rightmost pin).
   Find pin 1 on the plug: the triangle or the cavity number 1 moulded on the housing. It takes the wire the table lists
   first: 3V3 on J2 and J5, GND on J1, J3, J4 and J7. If the header has no mark, mate a plug before soldering and solder
   that wire under the plug's cavity 1.
3. Plug each harness into its labelled header with pin 1 to pin 1.

J3 and J4 carry the same signals. J1, J2 and J7 each have their own pin order. If the buttons end up swapped, set `panel_swap` as
[PANEL.md](https://github.com/thompsonfabco/Spoolwarden/blob/main/station/PANEL.md) describes instead of rewiring.

## Order the through-hole board

1. Upload [board/gerbers-tht-power-right.zip](board/gerbers-tht-power-right.zip) to a board maker that takes Gerbers: 2
   layers, 1.6 mm.
2. Buy the parts in the through-hole column of the [parts table](#parts), from [bom.md](bom.md).

## Order the JLCPCB board

1. On jlcpcb.com, upload [board/gerbers-smt-power-right.zip](board/gerbers-smt-power-right.zip): 2 layers, 1.6 mm. JLCPCB
   reads the size from the Gerbers. Order revision D: the silkscreen reads "JLCPCB rev D".
2. Turn on assembly, top side. Every part in the BOM is surface-mount, so the economic assembly service is enough.
3. Upload [board/jlcpcb-bom-smt-power-right.csv](board/jlcpcb-bom-smt-power-right.csv) and
   [board/jlcpcb-cpl-smt-power-right.csv](board/jlcpcb-cpl-smt-power-right.csv).
4. Check each part in the placement preview against the silkscreen:
   - Q1 and Q2: the single drain pin points down, toward J3 and J4, and the gate and source pins point up.
   - C1, the electrolytic: its polarity mark (the stripe or minus sign on the part) goes on the GND side, the right pad
     with the board's USB end at the left and the header edge at the bottom, away from the silkscreen's + mark. A
     reversed electrolytic on 5 V can fail. The CPL turns C1 by 180°; that rotation is UNCONFIRMED against JLCPCB's
     preview, so correct it if the mark is on the + side.
   - FB1 and FB2 are symmetric: no check.
   - U2, the MAX98357A: its pin 1 corner sits at the silkscreen's pin 1 mark. With the board's USB end at the left and
     the header edge at the bottom, that is the chip's lower right corner. Correct the rotation if the chip's pin 1 dot
     shows elsewhere: a chip turned the wrong way has every pin on the wrong net.
5. If JLCPCB's design check flags via-in-pad on U2, accept it: the four vias in its exposed pad are thermal vias, and
   the board needs no via filling.

The board is powered from 5 V USB, and the [standard's](../../standard.md#power) 500 mA budget applies. C1 (470 µF) is
always fitted and charges when power is applied, so the USB source has to handle that inrush on top of the amplifier
load; the bench checklist measures the running current, and nothing here has measured the inrush.

The positions are each part's centre. JLCPCB fits only the parts in the BOM file. What it leaves to you, and the LCSC
number of each part, are in [bom.md](bom.md#jlcpcb-assembly-board).

## Build the board

For the JLCPCB board, C1, C2, C3, FB1, FB2, Q1, Q2, RG1, RG2, RP1, RP2, RSD2 and U2 come fitted: start at step 3. Steps
1 and 2 are for the through-hole board. On the through-hole board, RI1, RI2, C1 and RSD1 are not fitted: steps 8 and 12
say when to fit them.

Keep parts and wires clear of the area around each M3 mounting hole, where the standoff and screw head go.

1. Solder RG1 and RG2 (220 Ω) and RP1 and RP2 (100 kΩ).
2. Solder Q1 and Q2 (BS170), each with its flat face matching its outline on the silkscreen. A 2N7000 has its pins
   mirrored: turn it round against the outline.
3. Solder the two 1x8 female headers (XU1) for U1. Plug U1 into them while soldering so the rows stay square and
   15.24 mm apart, then take U1 out. On the through-hole board, solder the 1x7 female header (XU2) for U2 the same way,
   with U2 plugged in. Fit the M3 screw or standoff at the left mounting hole before U1 goes in: it sits under the
   module.
4. Solder J1-J5, J6 on the JLCPCB board, and J7 if the PN532 reader is fitted, each with its body over its outline on
   the silkscreen and its pin 1 over the silkscreen dot. J7, J1, J2, J3 and J4 have pin 1 on the left; J5 has its pin 1
   on the right; J6 has its pin 1 (+) on the left. A header turned the wrong way reverses the plug's pin order: on J3
   and J4 it puts 5 V on the button's switch wire and GND on the LED's - wire, and pressing a lit button then shorts
   5 V to GND through the MOSFET.
5. Before fitting anything else, check with a meter that 3V3, 5V and GND are not shorted to each other (on J5: pin 1
   3V3, pin 3 GND; on J3: pin 3 5V). On the JLCPCB board C1 (470 µF) is always on the 5 V rail, so with the meter in
   resistance or continuity mode the 5 V to GND reading starts near 0 Ω and climbs as the capacitor charges: that is
   not a short. A short is a steady near-zero reading that does not climb.
6. Check the silkscreen reads "C3 POWER-RIGHT" like your module, then plug in U1 with its USB-C socket at the board edge,
   by the "USB" arrows, and its 5V pin over the socket's 5V label. On the through-hole board plug in U2 with its terminal
   toward the left edge.
7. With no harness plugged in, run [First flash](#first-flash).
8. With the board still powered and no harness plugged in, run the amplifier's [SD check](#amplifier). On the
   through-hole board, fit RSD1 (10 kΩ) if SD reads near 0 V. The JLCPCB board has no RSD1: RSD2 sets SD.
9. Measure each button's LED alone, before its harness is plugged in: [LED stages](#led-stages), step 1. On the powered
   board, pin 3 of J3 and J4 is 5 V and pin 1 is G.
10. Before you wire the OLED, air sensor and PN532 modules, do the [I2C pull-up check](#i2c-pull-ups): on the JLCPCB
    board the bus has no pull-ups of its own. Then crimp the harnesses ([Connectors](#connectors), with the pin orders
    in [Module pin orders](#module-pin-orders)), connect the speaker ([Speaker](#speaker)) and plug each harness into
    its labelled header.
11. Put the board in the case and mount the parts: [Mounting](#mounting).
12. Work through the [bench checklist](#bench-checklist). Fit only the parts a check calls for:
    - Through-hole board: RI1 and RI2 (4.7 kΩ) if neither the OLED nor the air sensor board has I2C pull-ups; C1
      (470 µF, + to the + mark) if 5 V sags on speech peaks.
    - JLCPCB board: nothing to fit for C1, which is already on it, and it has no RI1 or RI2. If the OLED or air sensor
      is not found on the I2C bus, redo the [I2C pull-up check](#i2c-pull-ups) and fit the two 2.2 kΩ pull-up
      resistors it describes if no module has them.

## Build the protoboard version

Build the Weigh Station display on one ElectroCookie full-size board. There are no plugs: each off-board device's wires
(OLED, air sensor, buttons, buzzer and the optional PN532 reader) are soldered straight into numbered holes. RI1, RI2
and C1 are not on this build, so keep the sensor board's I2C pull-ups ([I2C pull-ups](#i2c-pull-ups)). The board's measurements are in the
[standard](../../standard.md#assembly-and-enclosures).

![Protoboard, top view](protoboard/power-right-top.svg)

![Protoboard, solder side, mirrored](protoboard/power-right-solder.svg)

The build order and the hole list are in [power-right-steps.md](protoboard/power-right-steps.md); the same sheets, with
the drawings, are [power-right-a4.pdf](protoboard/power-right-a4.pdf) and
[power-right-letter.pdf](protoboard/power-right-letter.pdf).

Reading the drawing:

- Holes are named as printed on the board: a letter A to J and a number 1 to 30, so C12 is letter C at number 12. At each
  number, holes F to J are joined by one copper strip and A to E by another; nothing crosses the channel.
- Circles are parts, each numbered. Rounded squares are the device wires, each numbered and named for its signal; the
  legend under the board lists every number. Wire links between holes carry no number.
- RSD1 is marked on the drawing as fitted only when needed: leave its holes free unless the SD check calls for it.
- The - rails are ground. The two + rails carry 5V and 3V3.

Order of work:

1. Measure each button's LED alone ([LED stages](#led-stages), step 1) before its wires go into the board. For the 5 V
   source use any 5 V supply, or U1's 5V and G pins with U1 powered over its USB-C cable and nothing else connected.
2. Fit the M3 screw or standoff at the left mounting hole. The M3 hole and the left link pads are under U1's USB end, so
   fit it, and every wire there, before U1 goes in.
3. Build the board from [power-right-steps.md](protoboard/power-right-steps.md), in its order, keeping parts and wires
   clear of the area around each M3 hole, where the standoff and screw head go. It joins the - rails with
   the - link, solders the 1x8 sockets for U1 (USB-C end at number 1) and the 1x7 socket for U2, and leaves the + link
   pads open: linking them would short 5V to 3V3. Use solid-core insulated wire, solder each device wire from the top,
   then tie each device's bundle to the board edge.
4. Plug U1 and U2 in last.
5. Connect the speaker to U2's screw terminal: [Speaker](#speaker), steps 1, 2 and 4 (red to +, black to -).
6. Run [First flash](#first-flash), then the amplifier
   [SD check](#amplifier-module-through-hole-board-and-protoboard). Fit RSD1 only if SD reads near 0 V.
7. Put the board in the case and mount the parts: [Mounting](#mounting).
8. Work through the [bench checklist](#bench-checklist).

## Wire the devices

### LED stages

Each button has a 5 V LED built in, switched by a MOSFET on the low side, because a GPIO pin can't drive it directly.
The button's own resistor is the LED's series resistor, so the board adds none. Each LED draws 10 to 20 mA.

- LED + to 5 V, LED - to the MOSFET's drain (D), source (S) to G.
- Gate (G) to the LED's GPIO through 220 Ω (RG1, RG2). 100 kΩ (RP1, RP2) from gate to G keeps the LED dark while the
  C3 resets.
- BS170 legs, flat face toward you: D G S, left to right. A 2N7000 is S G D: fit it turned round.
- The JLCPCB board carries an AO3400A (SOT-23) in place of each BS170, on pads wired the same way.

Each LED may draw at most 50 mA: the C3 drives the gate at only 3.3 V, and the BS170 barely conducts there. Check each
LED in two steps:

1. Before wiring it to Q1 or Q2, measure the LED alone: LED + to 5 V, LED - to G, with the meter in series. It must draw
   50 mA or less; 10 to 20 mA is expected. If it draws more, use a logic-level MOSFET for that LED.
2. After the [first flash](#first-flash), in circuit, with the LED lit by the Weigh Station (at the flow's ready step both
   LEDs are on), measure the voltage from the MOSFET's drain to its source. It should be under 0.3 V. A higher reading
   means the MOSFET isn't fully on, so swap it for a logic-level one. Use the Weigh Station to light the LEDs, not a
   manual `L 1 1` over serial: with no further `L` line, the display's 5 s watchdog turns the LEDs off.

A logic-level replacement is an N-MOSFET whose datasheet gives RDS(on) at a gate voltage of 2.5 V or lower, for example
an AO3400A on a SOT-23 adapter. Keep the same 220 Ω and 100 kΩ, wire it by the adapter's G, D and S labels, not the
BS170's leg order, and add it to [catalogue.xml](catalogue.xml) with its datasheet limits. A 2N7000 is not a fix: its
gate ratings are about the same as the BS170's.

### Amplifier

The amplifier has to match your build: [module](#amplifier-module-through-hole-board-and-protoboard) or
[chip](#amplifier-chip-jlcpcb-board).

#### Amplifier module, through-hole board and protoboard

The module sits in socket XU2 on the main board next to U1, so it needs no JST-XH connector.

1. VIN to 5 V, GND to G.
2. BCLK to GPIO 10, LRC to GPIO 20, DIN to GPIO 21.
3. Leave GAIN unconnected: that gives 9 dB of gain.
4. Leave SD unconnected at first.

SD check, once the display is powered and with SD unconnected: the chip pulls SD down internally through 100 kΩ, and with SD low
the amplifier stays shut down and silent. The chip's SD trip points, min / typ / max:

| SD voltage | Mode |
|---|---|
| Below 0.08 / 0.16 / 0.355 V | Shutdown: no sound |
| Up to 0.65 / 0.77 / 0.825 V | Left and right mixed |
| Up to 1.245 / 1.4 / 1.5 V | Right channel |
| Above that | Left channel |

1. Measure SD to G.
2. Any reading above shutdown is fine: the firmware writes every sample to both channels, so every mode but shutdown
   plays correctly.
3. If SD reads near 0 V, tie SD to 3V3 through a 10 kΩ resistor (RSD1) and measure again: it should read near 3.0 V,
   in the left-channel range.
4. Record the voltage you measured in the [bench results](#bench-results).

If there is no sound and SD is not in shutdown, swap the two wires on GPIO 10 and GPIO 20 at the module and try again.

#### Amplifier chip, JLCPCB board

U2 is the MAX98357A chip, with C2, C3, RSD2, FB1 and FB2, all fitted by JLCPCB; J6, the speaker header, you fit. The
speaker connects to U2 through FB1 and FB2, so they must be fitted. Only the speaker is wired. GAIN is open (9 dB) and RSD2 sets SD_MODE. SD check:

1. Power the display and measure U2's SD pin (pin 4) to G.
2. It should read about 0.45 V (0.40 to 0.52 V), the left-and-right-mixed band of the [SD trip-point table](#amplifier-module-through-hole-board-and-protoboard).
3. A reading near 0 V means RSD2 or U2 is open or badly soldered: inspect and rework them.

### Speaker

Neither amplifier output is a ground: never connect either speaker wire to G or to anything else.

1. Cut off the speaker's 2-pin plug.
2. Through-hole board and protoboard: crimp a ferrule onto each bare wire (F1, F2), or leave the wires twisted and
   untinned. Don't tin them: solder creeps under a screw terminal and the joint loosens. Red to +, black to -, in the
   module's screw terminal.
3. JLCPCB board: crimp a JST-XH 2-pin housing on instead, red to pin 1 (+) and black to pin 2 (-), and plug it into J6.
4. Fit no capacitor, and keep the leads short, because the outputs switch at high speed.

### OLED, air sensor and buzzer

- **OLED (SSD1306 128x64, 0x3C) and air sensor:** both on the I2C bus through J1 and J2, VCC to 3V3 and GND to G, SDA to
  GPIO 5 and SCL to GPIO 6. The bus needs pull-ups: see [I2C pull-ups](#i2c-pull-ups) below. The BMP280 board gives temperature and pressure only, so humidity reads "-";
  the BMP280 + AHT20 combination board (the AHT20 answers at 0x38) adds humidity. Leave the BMP280 board's CSB and SDO
  pins unconnected: its own pull-ups put CSB high (I2C) and set the address to 0x76 or 0x77, and the firmware tries
  both.
- **Buzzer:** VCC to 3V3, GND to G, S (the signal pin) to GPIO 0. The module is marked low-level trigger: a transistor
  switches it, so S low means on. The display's firmware holds GPIO 0 high when silent. Use 3V3, not 5 V: a 3.3 V signal
  can't turn off a module whose input is pulled up to 5 V.

### I2C pull-ups

The I2C bus (SDA, SCL) needs pull-up resistors to 3V3; one set on the bus serves every module.

- **Through-hole board:** keep the sensor board's, or fit RI1 and RI2 (4.7 kΩ) if no module has any.
- **Protoboard:** keep the sensor board's. The build has no RI1 or RI2.
- **JLCPCB board:** the board has no pull-ups and no pull-up pads. It relies on the OLED, air sensor and PN532 modules
  carrying their own, and whether the modules you have do is UNVERIFIED: nothing in this repo has checked them.

Check each module before you wire it, SDA and SCL separately. With the module unpowered and not connected to the board,
put a multimeter on resistance, the red lead on the module's VCC (or VIN) pin and the black lead on SDA, read it, then
swap the leads and read again. The modules label that pin VCC or VIN; on the board it is 3V3. A pull-up resistor reads
the same value both ways, in the kilohm range (a typical value is 4.7 kΩ to 10 kΩ). A reading that differs with the
lead polarity (a chip's protection diode reads differently one way), is far above 100 kΩ or is open means no pull-up.
The pass range is the builder's rule of thumb and UNVERIFIED against the real modules; the typical module value is not
known, as the BOM listings do not state it. A module with its own regulator may pull up to its regulated rail, not its power pin: power it from 3V3 and measure
SDA and SCL to G instead, where about 3.3 V means pulled up (inference, not tested).

If no module has pull-ups, solder one 2.2 kΩ resistor from SDA to 3V3 and one from SCL to 3V3, once on the bus: two
resistors serve the whole bus. Solder them at any module's header pins, or at the board's J1 pins 2 (3V3), 3 (SCL)
and 4 (SDA). The value is for the 400 kHz bus the firmware runs: the bus capacitance is estimated at 60 to 100 pF
(estimate, not measured), where 4.7 kΩ only just meets the 300 ns rise-time limit and 2.2 kΩ covers it. With both lines
low, two 2.2 kΩ pull-ups draw about 1.5 mA at 3.3 V.

### PN532 reader (optional)

U7 is the same PN532 module as the Tag Reader's, an Elechouse NFC Module V3 in I2C mode at address 0x24. Build the
display without it, and the Weigh Station's USB reader ([station-nfc](../station-nfc/guide.md)) reads tags instead. Both
readers may be connected at the same time; the Weigh Station counts the same tag from either reader within 2 s as one
tap.

1. Wire J7: GND to G, VCC to 3V3, SDA to GPIO 5, SCL to GPIO 6. Leave IRQ and RSTO unconnected. J7's pin order, GND 3V3
   SDA SCL, is the module's own 4-pin header order.
2. Set the module to I2C mode, with the power off. On the Elechouse NFC Module V3 the two-position switch is labelled 1
   and 2, with a silkscreen table for HSU, I2C and SPI: for I2C set switch 1 ON and switch 2 OFF (for HSU, both OFF).
   Follow the module's own silkscreen, not a table from another board. A module left in HSU (UART) mode gives no answer
   at 0x24, and the display reports `NFC none`.

U7 shares the I2C bus with the OLED (0x3C) and the air sensor (0x76 or 0x77, and 0x38 for the AHT20). The display sends
`NFC ok` or `NFC none` after every `HELLO`, and `TAG <uid hex>` once per tag presentation.

### Module pin orders

Wire each harness from the module's silkscreen, not from the header order in [Connectors](#connectors). U1's two rows run
top to bottom with the USB connector at the top; U2 and the buzzer name their view in the table. For every other module
the table gives the pin order as printed on the module: check the names before wiring. The
[wiring overview](images/wiring.svg) draws each module the same way.

| Module | Pin order | Notes |
|---|---|---|
| U1 ESP32-C3 Super Mini | Right row: 5V GND 3V3 GPIO4 GPIO3 GPIO2 GPIO1 GPIO0. Left row: GPIO5 GPIO6 GPIO7 GPIO8 GPIO9 GPIO10 GPIO20 GPIO21 | Top view, USB at the top: a right-side power module |
| U2 MAX98357A module | LRC BCLK DIN GAIN SD GND VIN | Header at the bottom, screw terminal at the top: - on the left, + on the right. The module's own SD pull-up gives (L+R)/2 output |
| U3 OLED | GND VCC SCL SDA | Pin order as printed on the module; check the names before wiring |
| U4 GY-BME/P280 (BMP280) | VCC GND SCL SDA CSB SDO | Pin order as printed on the module; check the names before wiring. CSB and SDO use the module's pull-ups. A BMP280 + AHT20 board's pin order is unconfirmed: follow the names printed on the module |
| BZ1 buzzer | VCC S GND | Front view, pins down. S is the signal pin, to GPIO 0. Low-level trigger |
| U7 PN532 | GND VCC SDA SCL on the 4-pin header, as printed on the module (check the names before wiring); the back labels the same holes GND VCC TXD RXD. Side header: SCK MISO MOSI SS VCC GND IRQ RSTO | IRQ and RSTO stay unconnected |

## First flash

A new C3 has no firmware, so it can't answer `HELLO`.

1. Unplug any other ESP32-C3 device, such as a Tag Reader plugged in for power.
2. Plug the display into the Weigh Station and run:

   ```
   sudo spoolwarden weigh-station flash-display
   ```

3. The command stops the Weigh Station service and lists the C3 ports that give no `HELLO`. It names each port and asks
   before flashing it, then checks for `HELLO` and restarts the service. A board that already answers is left alone.

After that, the Weigh Station keeps the display's firmware current by itself.

## Bench checklist

Build checks, before the display goes into service:

- [ ] U1 is a right-side power module: the module's own silkscreen has 5V on the right row (USB up, from above), checked
  before U1 is first powered on the board.
- [ ] SD on the amplifier measured as the [SD check](#amplifier) says: on the through-hole board and protoboard near 0 V
  means fit RSD1; on the JLCPCB board (no RSD1) it reads about 0.45 V, and near 0 V means rework RSD2 or U2.
- [ ] I2C: the [pull-up check](#i2c-pull-ups) was done before wiring (JLCPCB board: a module has pull-ups, or the two
  2.2 kΩ resistors are fitted), and the OLED and the air sensor answer on the I2C bus. An answer alone does not prove
  the pull-ups are enough: the firmware starts the bus with Wire.begin and does not turn the C3's weak internal pull-ups
  off, so they may be helping (UNVERIFIED), and a marginal bus can still answer.
- [ ] Each LED measured alone, before wiring it to its MOSFET: 50 mA or less (10 to 20 mA expected). With both LEDs lit by
  the Weigh Station (the flow's ready step), drain to source on Q1 and on Q2 is under 0.3 V and both LEDs are fully
  bright. If either check fails, use a logic-level MOSFET for that LED.
- [ ] With the board screwed into the case, the USB-C cable plugs into U1 fully without touching the M3 screw or
  standoff.
- [ ] Through-hole and JLCPCB boards: each harness is in its labelled header, pin 1 to pin 1. Protoboard: each device wire is in the hole [power-right-steps.md](protoboard/power-right-steps.md) lists.
- [ ] If U7 is fitted, its mode switches are at the I2C setting on its silkscreen (switch 1 ON, switch 2 OFF), set with
  the power off.

Weigh Station display checklist:

- [ ] A cold boot gives `HELLO intake-panel 11 esp32c3`, with both LEDs dark during reset.
- [ ] The Weigh Station finds the display. With U7 fitted, the display reports `NFC ok` after `HELLO`; without it,
  `NFC none`.
- [ ] With U7 fitted, a tag tapped at the display's reader starts one Add spools. If the USB reader is also connected,
  it opens as the Weigh Station's reader, and the same tag tapped at both readers within 2 s starts one Add spools.
- [ ] Unplugging and replugging the display recovers without a service restart, and the Weigh Station updates the
  display from an older C3 firmware by itself.
- [ ] Each button gives a short and a long press, and each LED shows all modes.
- [ ] The OLED shows all rows, and "Station offline" 5 s after the service stops.
- [ ] Air readings appear in `/state` for the fitted sensor.
- [ ] Beeps play at the flow's frequencies, and a beep during speech leaves the speech intact.
- [ ] Speech is clear at the chosen volume and filter, with no whine, buzzing or rattle from the speaker; power-up,
  reset, phrase start, phrase end and a phrase cut off by a newer one make no thump; idle hiss between phrases is not
  noticeable at working distance.
- [ ] A full Add spools run goes from scan to save with a real spool.
- [ ] USB current with both LEDs lit and speech at the chosen volume is at or under 500 mA, and the 5 V and 3V3 rails
  hold. If 5 V sags on speech peaks, on the through-hole board fit C1, a 470 µF electrolytic rated 10 V or more, in the board's C1 pads (the
  protoboard build has no place for it; the JLCPCB board has C1 already). Then measure again. This reads the running
  current: it does not measure the inrush when power is first applied.

Record the firmware version, date and measured current in [catalogue.xml](catalogue.xml) (`validated` and `power`), and
the result in the [bench results](#bench-results) table below.

## Bench results

| Date | Firmware | Result | Measured mA | Notes |
|---|---|---|---|---|
| | | | | |

## Case

The case for the Weigh Station is in [enclosures/intake-station/](../../enclosures/intake-station/). The Weigh Station
case's speaker grille is 100 x 45 mm, the speaker's size; the Simple Controller variant has no grille.

![Weigh Station case parts: Main Housing, Base Plate, Sensor Hold-down strap, RFID Reader Cover and Speaker Grille with RFID scanner cutout](images/intake-controller-parts.png)

![Simple Weigh Station case parts: Main Housing (shown flipped) with the RFID Scanner cutout, USB Port and Climate Sensor holes, Base Plate with the circuit board's mount points, Sensor Clip and Scanner Clip](images/simple-controller-parts.png)

The STEP files are named differently from the parts:

| Part | `Controller` folder file | `Simple Controller` folder file |
|---|---|---|
| Main Housing | `intake station controller-Body.step` | `intake station controller simple-Body.step` |
| Base Plate | `intake station controller-Base.step` | `intake station controller simple-Base.step` |
| Sensor Hold-down strap / Sensor Clip | `intake station controller-Sensor Strap.step` | `intake station controller simple-Sensor Strap.step` |
| RFID Reader Cover / Scanner Clip | `intake station controller-Scanner Cover.step` | `intake station controller simple-RFID strap.step` |
| Speaker Grille | `intake station controller-Speaker Grille.step` | (none) |

- **Full case, Main Housing:** the front has holes for the Yellow Button, the Buzzer, the OLED Display and the Red
  Button; the sides have the Climate Sensor and USB Port holes; inside are the Speaker mount and the Speaker Grille
  mount.
- **Simple case, Main Housing:** the USB Port and Climate Sensor holes are on one side, and the Yellow Button, the Red
  Button and the OLED Display on the other. The repo does not say where the buzzer or the speaker goes in this case:
  that placement is the builder's choice.
- **Base Plate (both cases):** carries the mount points for the circuit board.
- **PN532 reader (U7):** on the full case it sits on the Speaker Grille, under the RFID Reader Cover, and its cable runs
  down through the grille's cutout to J7. On the simple case it sits inside the Main Housing, against the underside of
  the top at the RFID Scanner cutout, held by the Scanner Clip.
- **Climate sensor:** held at its side hole by the Sensor Clip.
- **USB reader:** the external USB reader ([station-nfc](../station-nfc/guide.md)) is separate and mounts on the camera
  stand's RFID Arm.

### Mounting

1. Screw the board to the Base Plate's mount points on its two M3 holes, each 7.75 mm in from a short edge
   ([standard](../../standard.md#assembly-and-enclosures)), on standoffs. The four M2 holes are free.
2. Put the Yellow Button, the Red Button and the OLED in their holes in the Main Housing. On the full case, put the
   buzzer in its front hole; on the simple case the repo gives no buzzer position, so place it as you choose.
3. Hold the climate sensor at its side hole with the Sensor Clip (simple case) or the Sensor Hold-down strap (full case).
4. On the full case, mount the speaker on the Speaker mount inside the Main Housing and fit the Speaker Grille on its
   mount. On the simple case, which has no Speaker mount or grille, place the speaker as you choose.
5. If U7 is fitted, place it as the [Case](#case) section describes for the PN532 reader (U7).

Why the boards and circuits are the way they are, datasheet figures and open items are in the
[design notes](design-notes.md).
