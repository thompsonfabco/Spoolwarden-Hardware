# Weigh Station display design notes

Maintainer notes for the [build guide](guide.md): why the boards and circuits are the way they are, datasheet
figures and open items. The guide holds every build step. UNCONFIRMED identifies values that still require verification.

## Pins and names

GPIO 20 and 21 are the C3's default UART. The firmware doesn't use it, because its serial link is native USB. The
ROM's boot text on GPIO 21 is harmless, because the amplifier stays silent with no I2S clock.

"Lamp" in the firmware's pin and net names (`PIN_LAMP_HOLD`, `LAMP_HOLD`, `HOLD_LAMP-` and the like) means the LED
built into each button; the names stay as the firmware has them.

## Boards

`kicad/intake-panel.kicad_sch` is the source of truth, and `kicad-smt/intake-panel-smt.kicad_sch` is its JLCPCB copy: a
schematic with surface-mount footprints and an LCSC part number on each board part.

Both wire the same pins together, except the amplifier: the through-hole board plugs in the MAX98357 module (U2), and
the JLCPCB board carries the MAX98357A chip as U2, with its own parts RSD2, C2, C3, FB1 and FB2 and a speaker header J6,
and it has no RSD1, RI1 or RI2.
`python tools/netlist_parity.py` with the two schematics and
`--exceptions devices/intake-panel/kicad-smt/parity-exceptions.txt` checks that: the exceptions file lists every net of
the amplifier block on each board in full, and every other net must match exactly. On the JLCPCB board the resistors
are 0603, Q1 and Q2 are AO3400A in SOT-23 and C1 is a 6.3 mm surface-mount electrolytic, fitted by JLCPCB. The JST-XH headers and the
female headers for U1 stay through-hole on both, so the two boards take the same plugs and the same ESP32-C3. The end
user fits the JST-XH headers and the female headers on either board: JLCPCB fits surface-mount parts only, and
fitting these yourself is cheaper than paying JLCPCB to solder them.

The board is 89 x 52 mm, the outline and hole pattern of the ElectroCookie full board, so it fits cases made for that
board: M3 holes at (7.75, 26) and (81.25, 26), M2 holes at (5.375, 8.25), (83.625, 8.25), (5.375, 43.75) and
(83.625, 43.75), in mm from one corner (the [standard](../../standard.md#assembly-and-enclosures) has the hole table).
It has two layers with a GND pour on both sides, 0.25 mm signal tracks, 0.5 mm 3V3 tracks and 0.8 mm 5V tracks (the
amplifier supply and the button LEDs). Both copper layers stay clear of each mounting hole out to 3.5 mm (M3) and
2.5 mm (M2) from its centre, so a screw head or a metal standoff can't touch the pour.

Each zip holds the Gerbers and the drill files (plated and unplated holes in separate files); the JLCPCB zip also
holds the top paste layer for the stencil.

<a id="what-sits-on-the-board-and-why"></a>

## Component placement

- **U1, the C3**, plugs into two 1x8 female headers (XU1) and is never soldered to the board. It sits at the board's
  left end with its USB-C facing off the short edge, by the "USB" arrows inside the socket, so a cable reaches it in a
  case. The silkscreen labels the power-row holes 5V, GND and 3V3 and reads "POWER ROW RIGHT" between the rows. The end
  away from the USB socket carries its antenna; the board keeps tracks, vias and the GND pour out from under that end.
  The left M3 hole sits under the module, between its socket rows, so a screw or standoff there goes in before U1 (the
  [guide's build steps](guide.md#build-the-board) say so). The head clears both socket strips, with about 6 mm of room under the module.
- **U2, the amplifier**, on the through-hole board, plugs into a 1x7 female header (XU2) beside U1, with its screw
  terminal facing U1, toward the left short edge, and its pin row toward the far end of the board. It sits on the board
  because its I2S lines run a short way to U1's pins, it draws the display's largest 5 V current, and the speaker is wired
  to its own screw terminal, so it needs no harness. Its VIN takes 5 V straight from U1's 5V pin over a 0.8 mm track of
  about 50.6 mm, all on the top layer. The I2S lines go round the antenna end of U1 to its left row: only BCLK runs on
  the bottom layer, while LRC and DIN start on the top layer and drop through vias. The module covers none of the
  board's mounting holes, so U2 needs no screw fitted first. The module's outline and the terminal position are
  UNCONFIRMED; nothing else on the board sits under it.
- **U2 on the JLCPCB board** is the MAX98357A chip (TQFN-16, 3 x 3 mm) in the same area, right of U1, about 47 mm from
  the left edge. C2 (100 nF) sits directly above its VDD pins, about 0.5 mm from them, with a GND via beside its GND
  pad; C3 (10 µF) sits next to C2 with its own GND via, and RSD2, the SD_MODE resistor, to their right. The exposed
  pad goes to the bottom GND pour through four 0.3 mm thermal vias, and each GND pin (3, 11 and 15) also runs out into
  the top GND pour and down a via of its own. J6, the speaker header, sits right of U1, about 36 mm from the left edge,
  left of the chip block. The chip block and J6 take about 56 mm² and 58 mm² of courtyard, against the module's
  19 x 17.8 mm (338 mm²). Its I2S lines reach U1 as the module's do on the through-hole board, and its VDD takes 5 V
  from the board's 5 V track through a via.
- **C1**, the 470 µF capacitor, has its pads right of U1's far end, below the amplifier group, by the "C1"
  mark, on both custom boards (the protoboard build has no place for it). It is optional on the through-hole board and
  always fitted by JLCPCB on the JLCPCB board, where its + pad is the left one and its polarity mark goes on the right, GND, pad.
  Its + pad reaches U2's VIN over about 38.6 mm of 0.8 mm track on the through-hole board, and C2,
  beside the chip's VDD pins, over about 24.6 mm on the JLCPCB board, so it steadies the 5 V rail as a whole rather
  than sitting at the amplifier.
- **Off the board**: the OLED, the air sensor, the buzzer, the two buttons and the PN532 reader mount on the case,
  where each one has to be seen, pressed, heard or reach the room air or the tags, so each one plugs into a JST-XH
  header, as the schematic shows.
- **The LED stages** (Q1, RG1, RP1 and Q2, RG2, RP2) sit above J3 and J4, each drain straight above its header's LED-
  pin.

## JLCPCB order

The CPL gives Q1 and Q2 a rotation of 90 where the KiCad board has -90. The 180° offset is intended: it is the usual
correction for JLCPCB's SOT-23 orientation, Verify the rotation using the [placement preview check](guide.md#order-the-jlcpcb-board).

The CPL gives U2 a rotation of 90 where the KiCad board has 180. The -90° offset corrects for JLCPCB's orientation of
this TQFN package: with KiCad's 180 the placement preview showed the chip's pin 1 dot a quarter turn from the
silkscreen's pin 1 mark. No board has been assembled with the corrected file, so verify the rotation using the [placement preview check](guide.md#order-the-jlcpcb-board).

JLCPCB's design check may flag via-in-pad on U2. The four vias in its exposed pad are thermal vias and belong there:
they are open on top, under the chip, and covered by solder mask on the bottom, and the paste stencil keeps 0.05 mm
clear of their drills, so only a little solder runs into them. The board needs no via filling.

## Protoboard drawings

The check that the drawing matches the schematic runs in CI and on request (it needs kicad-cli, on PATH or in
`KICAD_CLI`):

```
python tools/protoboard.py check devices/intake-panel/protoboard/power-right.xml
```

It reads the placement file, builds the board's connections from its strips, rails, rail links, wires and part pins,
and compares them with the netlist: every net one connected group, no two nets joined, every pin of an on-board part
placed, and no hole holding two leads. `python tools/protoboard.py render <placement>` redraws the views and the step
list from the placement file.

Board facts the drawing assumes (UNCONFIRMED until checked on a board): the rails have one hole per column, in line
with the columns, and the link pads sit beside the M3 holes as drawn.

## PN532 I2C mode

The PN532 picks its host interface from two pins, I0 and I1. For I2C the chip needs I0 high and I1 low
([PN532 User Manual UM0701-02, Table 7](https://www.nxp.com/docs/en/user-guide/141520.pdf)). Switch 1 on the Elechouse
NFC Module V3 is I0 (its row on the silkscreen reads HSU 0, I2C 1, SPI 0), so for I2C switch 1 is ON; switch 2 is I1,
so it is OFF.

## Module pin orders

The U7 PN532 pin orders in the [guide's table](guide.md#module-pin-orders) were confirmed from the board.

## Power

The PN532 is the largest 3V3 load: its short form data sheet (Rev. 1.2, Table 1) gives a continuous total current of
91 mA typical and 140 mA at most. An SSD1306 OLED module draws roughly 10 to 20 mA from 3V3, an estimate
(UNCONFIRMED) because the chip's datasheet gives no module figure.

On the JLCPCB board C1 (470 µF) and C3 (10 µF) are always on the 5 V rail, so plugging into a USB port draws an inrush
current. USB 2.0 limits the capacitance a device may present at attach (10 µF, from section 7.2.4.1 of the USB 2.0
specification, not verified against the specification), so hot-plugging into the Weigh Station's port could brown it out: UNVERIFIED, not tested. The
bench checklist measures running current only. The Super Mini's 3V3 regulator rating and USB-to-5V power path remain UNCONFIRMED, so the current and rail check on the bench covers
both.

## LED MOSFET stages

**2N7000.** A 2N7000 (TO-92; Vishay 70226 gives VDS 60 V and ID 200 mA continuous) can take the place of either BS170;
200 mA is ample for a 10 to 20 mA LED. Its pinout is mirrored: flat face toward you, its legs are S G D, left to
right. Turned round, flat face away from you, its drain and source land where the BS170's did; swapping the drain and
source wires does the same. The gate stays in the middle. The [guide](guide.md#led-stages) gives the fitting steps.
Keep the same 220 Ω and 100 kΩ, and run the same two checks.

**AO3400A on the JLCPCB board.** The JLCPCB board carries an AO3400A (SOT-23, LCSC C20917) in place of each BS170: Q1
and Q2 are named AO3400A in the JLCPCB schematic (`kicad-smt/intake-panel-smt.kicad_sch`), and the through-hole
schematic names the BS170. Its SOT-23
footprint numbers the pads to the BS170's drain, gate and source, so the wiring is the same. The figures in its LCSC listing:
VDS 30 V, ID 5.7 A continuous, 1.4 W, VGS ±12 V, gate threshold 1.45 V, RDS(on) 48 mΩ at VGS = 2.5 V. Unlike the
BS170, its on-resistance is specified at a gate voltage below the C3's 3.3 V, so it switches an LED fully on. Step 1 of the
[LED checks](guide.md#led-stages) still applies: it confirms the LED and its built-in resistor draw the expected 10 to
20 mA (the 50 mA limit is set by the BS170; an AO3400A has ample margin). A 2N7002 (SOT-23, LCSC C8545; listing: VDS
60 V, ID 115 mA continuous, gate threshold 2.5 V, RDS(on) 5 Ω at VGS = 10 V) fits the same pads and can go in its
place in the BOM, but its listing gives no RDS(on) at a 3.3 V gate and 3.3 V is only just above its 2.5 V threshold, so
it is driven no better than the BS170 and needs both checks.

**Why 50 mA.** The C3 drives the gate at only 3.3 V, and the BS170 barely conducts there:

- Its gate threshold is 0.8 V min, 2.1 V typ and 3 V max, so 3.3 V can be only just above it.
- Its datasheet gives no RDS(on) below VGS = 10 V. At 10 V it is 1.2 Ω typ and 5 Ω max.
- Its output curve stops at VGS = 3.0 V, which carries about 0.05 A. Its transfer curve gives roughly 0.1 A or less at
  3.3 V. Both are estimates read from the curves (UNCONFIRMED as figures), not ratings.
- The 500 mA rating is for full gate drive and doesn't apply here.

The MOSFET limits the current itself, so an LED measured through it can read under 50 mA even when it would draw more.

**Replacement MOSFET.** The [guide](guide.md#led-stages) says how to pick and wire a logic-level replacement. The 2N7000
is not a fix: its gate threshold and RDS(on) ratings are about the same as the BS170's.

## Amplifier

The module's listing has no schematic and is unreliable on electrical figures. A photo of the board shows the pin
labels LRC BCLK DIN GAIN SD GND VIN, and the back silkscreen says "Default 9db Gain & (L+R)/2 out", so the board has
its own SD pull-up. It gives 5.5 V as both the minimum and maximum supply. The chip's datasheet gives 2.5 to 5.5 V
operating and 6 V absolute maximum, and the display uses 5 V.

The I2C pull-ups: the JLCPCB board has none (no RI1, RI2 and no pad for them), and whether the OLED, air sensor and
PN532 modules carry their own is UNVERIFIED. The [guide](guide.md#i2c-pull-ups) has the check and the remedy: two
2.2 kΩ resistors, one from SDA and one from SCL to 3V3, serve the whole bus. The firmware runs the bus at 400 kHz
(station/panel/src/main.cpp, Wire.setClock(400000)); with an estimated 60 to 100 pF of bus capacitance, 4.7 kΩ only just
meets the 300 ns rise-time limit (about 75 pF at most) and 2.2 kΩ covers about 160 pF. The firmware does not turn the C3's
weak internal pull-ups off, so they may be helping (UNVERIFIED), and a bus that answers is not proof the pull-ups are enough.

The SD pull-up is confirmed by the module's silkscreen; the [SD check](guide.md#amplifier) confirms it on the bench.
The chip pulls SD down internally through 100 kΩ. On the through-hole board and protoboard, RSD1 (10 kΩ) tied to 3V3
puts SD near 3.0 V, in the left-channel range. The JLCPCB board has no RSD1: RSD2 sets SD there, as below.

LRC and BCLK labels (UNCONFIRMED on this module): one user report found the LRC and BCLK labels swapped on another
maker's board. If the swap fixes a silent module, note it in the bench results.

### MAX98357A chip on the JLCPCB board

The JLCPCB board carries the MAX98357A chip in place of the module: MAX98357AETE+T, TQFN-16 3 x 3 mm, LCSC C910544 (a
JLCPCB extended part). With its parts and J6 it takes well under half the module's area. The chip was selected to reduce board area. In estimated parts cost, with the ferrite beads and C1 counted, it costs more than the module at 2 and 3 boards and less at 4
and 5. All figures are estimates. Prices are JLCPCB parts-list prices for 20-piece minimums: chip $1.33 each; C2, C3 and
RSD2 about $1.70 together; two ferrite beads (C14709, $0.0139 each x 20) $0.28; C1 (C335982, $0.0311 each x 20) $0.62; and
one $3.00 extended-part fee each for U2 and C1. The module is $7.99 per 3-pack and its column leaves out the optional
C1. JLCPCB may also bill a minimum placement quantity for a part, so check the quote. A 50-piece minimum for the beads
would cost $0.71 in place of $0.28.

| Boards | Chip: 1.33 x boards, then 1.70 + 3.00 + 0.28 + 0.62 + 3.00 = 8.60 | Module, cash |
|---|---|---|
| 2 | 2.66 + 8.60 = about $11.26 | $7.99 (one pack) |
| 3 | 3.99 + 8.60 = about $12.59 | $7.99 |
| 4 | 5.32 + 8.60 = about $13.92 | $15.98 (two packs) |
| 5 | 6.65 + 8.60 = about $15.25 | $15.98 |

Without C1 and its fee the chip column reads $7.64, $8.97, $10.30 and $11.63, but the JLCPCB board always carries C1.

The schematic for the JLCPCB board names the chip U2 with the circuit from the chip's datasheet (Maxim 19-6779 Rev 7,
the [catalogue's](catalogue.xml) U2 datasheet), set as the module is set:

- **VDD** (pins 7 and 8) from 5 V, bypassed to GND by C2, 100 nF X7R 0603, and C3, 10 µF X5R 0805, the datasheet's
  0.1 µF and 10 µF.
- **SD_MODE** (pin 4) pulled up to 5 V through RSD2, 1 MΩ, for left and right mixed. The datasheet sizes this resistor
  as 222.2 x VDDIO - 100 kΩ, 1011 kΩ for 5 V; with the chip's 100 kΩ pull-down, 1 MΩ puts SD at about 0.45 V (0.40 to
  0.52 V over the pull-down's 92 to 108 kΩ tolerance, a 1% resistor and a 4.75 to 5.25 V rail, computed from the
  datasheet), inside the mixed band of the [trip-point table](guide.md#amplifier-module-through-hole-board-and-protoboard).
- **GAIN_SLOT** (pin 2) unconnected: 9 dB, as on the module.
- **DIN, BCLK, LRCLK** (pins 1, 16, 14) to GPIO 21, 10 and 20, the module's I2S wiring.
- **OUTP and OUTN** (pins 9 and 10) through FB1 and FB2 to J6 pins 1 (+) and 2 (-). The beads are on the board and
  fitted by JLCPCB, and the speaker connects only through them: U2's outputs reach J6 by no other path, so the order
  must include a part for each. They are there as EMI hardening, not because the chip needs a filter: the outputs are filterless,
  and the datasheet's EMI figure is taken with 12 in (30 cm) of speaker cable and no output filtering, longer than the
  speaker's lead. A builder who does not want the beads can order a 0 Ω 0603 resistor in their place: it fits the same pads, so the change
  is the BOM and CPL lines for FB1 and FB2 (same 0603 footprint) and no copper change.
  FB1 and FB2 are Murata BLM18PG121SN1D (120 Ω at 100 MHz, 2 A, 50 mΩ DC resistance, 0603, LCSC C14709, a JLCPCB basic
  part), the one basic bead checked that has at least 2 A and under 0.1 Ω (other basic beads were not checked); the 2 A and 50 mΩ figures come from the LCSC
  listing and are UNVERIFIED against the datasheet table. The board has no output capacitors, because the outputs switch at high speed and the chip needs none.
- **GND** (pins 3, 11 and 15) and the exposed pad to GND; the datasheet says the exposed pad is not connected inside
  the chip and goes to a ground plane for heat.

The footprint is KiCad's TQFN-16 3 x 3 mm land (exposed pad 1.23 mm), checked against the package drawing in the
datasheet, outline 21-0136, code T1633+4, the MAX98357AETE+ package and LCSC C910544's TQFN-16-EP(3x3): 0.5 mm pitch,
terminals 0.20 to 0.30 mm wide (0.25 nominal) and 0.30 to 0.50 mm long, exposed pad 0.95 to 1.25 mm. Its lands are
0.25 x 0.85 mm, reaching from 1.85 mm to 1.0 mm from the centre, so they cover the full terminal length. The paste for
the exposed pad is a cross of two 1.13 x 0.33 mm windows, about 42% of the pad, kept clear of the four via drills.

The [catalogue](catalogue.xml) is checked against the through-hole schematic, so its active parts are that board's:
U2 is the module, Q1 and Q2 are the BS170 and J6 is listed as the speaker connector. A catalogue part has one ref and
no per-board variant, so the MAX98357A chip (also U2) and the AO3400A (also Q1 and Q2) are not listed; the chip's limits
are below and the AO3400A's are above. The passive parts only the JLCPCB board has (C2, C3, RSD2, FB1, FB2 and the JST-XH J6) are
listed with their boards. All of them are in the JLCPCB schematic, the [bill of materials](bom.md) and
[kicad-smt/parity-exceptions.txt](kicad-smt/parity-exceptions.txt). C2 is rated 50 V and C3 25 V, both well above the
5 V rail; RSD2 dissipates about 25 µW at 5 V, against 0.1 W for an 0603 resistor.

The chip's datasheet limits: VDD, LRCLK, BCLK and DIN -0.3 to +6 V absolute maximum, every other pin -0.3 V to
VDD + 0.3 V; ±1.6 A continuous into or out of VDD, GND and the outputs, ±20 mA on the other pins; VDD 2.5 to 5.5 V
operating; output current limit 2.8 A typical; 1666 mW package dissipation at 70 °C; -40 to +85 °C operating. The
display's 5 V supply and 8 Ω speaker stay inside all of them. C3's effective capacitance under 5 V DC bias is
UNVERIFIED.

## Speaker

The listing gives both 10 cm and about 6 inches for the wire length (UNCONFIRMED). Measure it before you lay out the
board.

The speaker is rated 3 W. Its listing also says "maximum power 5W" (UNCONFIRMED), and this design uses the 3 W figure.
At 5 V into 8 Ω the amplifier can put out about 3.1 W in the worst case, a full-scale square wave, and about 1.6 W for
a full-scale sine, so the speaker needs no protection from the volume setting. Current is the tighter limit: 8 Ω at
5 V can peak at about 625 mA, which the bench check measures against the USB limit. The Weigh Station's default volume
of 50 keeps peak speaker current near 310 mA.
