# Tag Reader design notes

Maintainer notes for the Tag Reader (`printer-station`): the reasoning, datasheet figures and open points behind
[guide.md](guide.md). The guide holds every build step.

## Pins

The PN532's IRQ and RSTO pins stay unconnected. The firmware polls the PN532 over I2C and never uses IRQ. The
header's RSTO is the chip's reset output, not its reset input. Wiring these pins jammed the bus, with SCL held low.
The firmware still names GPIO 7 and 10 for them (`PN532_IRQ`, `PN532_RESET`), but nothing is wired to those pins.

GPIO 2, 8 and 9 are strapping pins and GPIO 18 and 19 are the USB pair, so none is used. The pins and polarities are in
the CONFIG block at the top of the firmware's `src/main.cpp`.

The I2C bus needs pull-ups. Common PN532 and OLED modules have their own, which is enough (UNCONFIRMED for these
modules). At boot the firmware prints the idle levels of SDA and SCL to the USB serial port (`I2C idle: ...`). Both
must read 1 in the "no pull" pair. It then lists every I2C address that answers: 0x24 is the PN532 and 0x3C the
OLED.

## PN532 I2C mode

The PN532 picks its host interface from two pins, I0 and I1. For I2C the chip needs I0 high and I1 low
([PN532 User Manual UM0701-02, Table 7](https://www.nxp.com/docs/en/user-guide/141520.pdf)). On the Elechouse NFC
Module V3 the two-position switch is labelled 1 and 2, with a silkscreen table for HSU, I2C and SPI. Switch 1 is I0 (its
row reads HSU 0, I2C 1, SPI 0). For I2C set switch 1 ON and switch 2 OFF; for HSU set both OFF. Switch 2 is I1, so its
OFF setting for I2C follows Table 7 (I2C needs I1 low).

## Encoder

The firmware reads the encoder this way:

- A and B use the C3's internal pull-ups, so the encoder's common goes to G.
- The push switch uses the C3's internal pull-down, so the switch goes between GPIO 1 and 3V3, and pressed reads
  high (`ENC_SW_TO_VCC = true`).

A stock KY-040 module joins its switch to its own GND pin, which is also the encoder's common. Wired as it comes,
its switch pulls GPIO 1 to G, which the pull-down already holds low, so a press is never seen. The EC11 in the
BOM is a bare encoder whose switch legs are separate from the common, as the schematic shows. The
[guide](guide.md#encoder) says what to change for a KY-040.

## Buzzer driver

The buzzer is a bare magnetic passive buzzer, type 12085 (12 x 8.5 mm, 42 Ω coil; the listing rates it 3 to 12 V).
Its coil draws 5 V / 42 Ω ≈ 119 mA at its peak, well over what a C3 GPIO pin can give, so a BS170 switches it on
the low side, as the Weigh Station display's LED stages do. It is high-triggered: GPIO 0 high turns it on. The
firmware holds GPIO 0 low when silent (`buzzIdle()`, with `BUZZER_ACTIVE_LOW = false` in the CONFIG block) and plays
beeps as square-wave PWM on the same pin. D1 takes the coil's kick each time Q1 turns off.

The C3 drives the gate at only 3.3 V, and the BS170 barely conducts there:

- Its gate threshold is 0.8 V min, 2.1 V typ and 3 V max, so 3.3 V can be only just above it.
- Its datasheet gives no RDS(on) below VGS = 10 V. At 10 V it is 1.2 Ω typ and 5 Ω max.
- Its output curve stops at VGS = 3.0 V, which carries about 0.05 A. Its transfer curve gives roughly 0.1 A or less at
  3.3 V. Both are estimates read from the curves (UNCONFIRMED as figures), not ratings.
- The 500 mA rating is for full gate drive and doesn't apply here.

So the buzzer's 119 mA peak may be more than a BS170 passes at a 3.3 V gate, and the [bench check](guide.md#buzzer-driver)
settles it. If the BS170 is weak, the [guide](guide.md#buzzer-driver) says how to replace it with a logic-level N-MOSFET, for example an AO3400A
on a SOT-23 adapter. Add the replacement to the catalogue with its datasheet limits. The 2N7000 is not a fix here: its
gate threshold and RDS(on) ratings are about the same as the BS170's.

**AO3400A on the JLCPCB board.** The JLCPCB board carries an AO3400A (SOT-23, LCSC C20917) in place of the BS170: the
JLCPCB schematic (`kicad-smt/printer-station-smt.kicad_sch`) names Q1 AO3400A and the through-hole schematic names the
BS170; the footprint, part number and data differ with it. Its SOT-23 footprint numbers the pads to the BS170's drain,
gate and source, so the wiring is the same. Its LCSC listing gives VDS 30 V, ID 5.7 A, a gate threshold of 1.45 V and RDS(on) 48 mΩ at VGS = 2.5 V, so unlike the BS170 it
is specified below the C3's 3.3 V gate. The bench check still applies to it: nothing here has measured the buzzer on
this board.

## Module pin orders

| Module | Notes |
|---|---|
| U2 PN532 | Confirmed from the board; IRQ and RSTO stay unconnected |
| U3 OLED | The module's order is the one the Weigh Station display uses; this module UNCONFIRMED |
| SW1 encoder | The usual EC11 layout; check the part |

## Boards

`kicad/printer-station.kicad_sch` is the source of truth. `kicad-smt/printer-station-smt.kicad_sch` is a copy that
differs only in Q1, RG1, RP1 and D1: their footprints, LCSC and maker part numbers, and Q1's and D1's datasheet,
description and limits (and D1's value, M7), and the schematic's text note on the buzzer driver, so both boards wire
the same pins to the same nets. The repository's CI checks that the copy's netlist matches the source's exactly, with
no exceptions. The two boards have the same outline, holes and connectors, and the JLCPCB board has the same part
positions as the through-hole board apart from the buzzer driver (Q1, RG1, RP1 and D1), which is surface-mount and sits
near the M3 hole at the end of the board away from U1.

On the JLCPCB board the resistors are 0603, Q1 is an AO3400A in SOT-23 and D1 is an M7 in an SMA package. The JST-XH
headers (J1-J4) and the female headers for U1 stay through-hole on both boards, so the boards take the same plugs and
the same ESP32-C3. JLCPCB's assembly here is surface-mount only.

The board is 89 x 52 mm, the outline and hole pattern of the ElectroCookie full board, so it fits cases made for that
board: M3 holes at (7.75, 26) and (81.25, 26), M2 holes at (5.375, 8.25), (83.625, 8.25), (5.375, 43.75) and
(83.625, 43.75), in mm from one corner. It has two layers with a GND pour on both sides, 0.25 mm signal tracks, and
0.5 mm tracks for 3V3, 5V and the buzzer's switched side (BZ-), which carries up to 119 mA. Both copper layers stay
clear of each mounting hole out to 3.5 mm (M3) and 2.5 mm (M2) from its centre, so a screw head or a metal standoff
can't touch the pour.

Each zip holds the Gerbers and the drill files (plated and unplated holes in separate files); the JLCPCB zip also
holds the top paste layer for the stencil. The files in the through-hole zip are named `printer-station-*` and those
in the JLCPCB zip `printer-station-smt-*`. The silkscreen under the board's name reads "THT rev B" on the through-hole
board and "JLCPCB rev B" on the JLCPCB board.

U1 sits at one short end of the board with its USB-C facing off that edge. The end of U1 away from the USB socket
carries its antenna; the board keeps tracks, vias and the GND pour out from under that end.

## JLCPCB placement rotation

- **D1:** the rotation in the CPL file is KiCad's, and JLCPCB's convention for this package is UNCONFIRMED: neither
  of the two public KiCad rotation tables checked has a correction for it, but correct it in the preview if the band
  shows elsewhere.
- **Q1:** the CPL gives Q1 a rotation of 0 where the KiCad board has 180. The 180° offset is the same correction the
  Weigh Station display's JLCPCB board uses for its SOT-23 parts, and the preview check settles it: correct the
  rotation if a part shows otherwise.

## Protoboard drawing check

The check that the drawing matches the schematic runs in CI and manually (it needs kicad-cli, on PATH or in
`KICAD_CLI`):

```
python tools/protoboard.py check devices/printer-station/protoboard/power-right.xml
```

It reads the placement file, builds the board's connections from its strips, rails, rail links, wires and part pins,
and compares them with the netlist: every net one connected group, no two nets joined, every pin of an on-board part
placed, and no hole holding two leads. `python tools/protoboard.py render <placement>` redraws the views and the step
list from the placement file.

Board facts the drawing assumes (UNCONFIRMED until checked on a board): the rails have one hole per column, in line
with the columns, and the link pads sit beside the M3 holes as drawn.

## Power

Power comes from the USB 5 V into the C3. The C3's 3V3 regulator feeds every module except the buzzer, which
runs from the C3's 5V pin and draws up to 119 mA while it sounds. The PN532 is the largest load on 3V3: its short
form data sheet (Rev. 1.2, Table 1) gives a continuous total current of 91 mA typical and 140 mA at most. The Super
Mini's 3V3 regulator rating is not in the sources found (UNCONFIRMED), so the bench checklist measures the USB
current and the 3V3 rail during a tag read.

## Case

The case's fit against this build is unchecked. Record the result in the [guide's bench results](guide.md#bench-results).

## To confirm

Values marked UNCONFIRMED in these notes, the catalogue or the schematic, and the photos that would settle them:

- **PN532 supply:** which pin VCC feeds on this module (VBAT direct or through a regulator), from a photo of the
  module's back.
- **OLED pin order on this build:** a photo of the module's labels.
- **ESP32-C3 limits:** the per-pin GPIO current limit, the Super Mini's 3V3 regulator rating and its 5 V pin path.
- **SSD1306 current:** no datasheet limit; the OLED's 10 to 20 mA is an estimate.
- **Buzzer:** no datasheet; its 3-12 V rating and 42 Ω coil come from the listing.
- **BS170 at a 3.3 V gate:** whether it passes the buzzer's 119 mA peak ([Buzzer driver](#buzzer-driver)).
- **JLCPCB placement rotation of D1 and Q1:** whether the CPL rotations match JLCPCB's convention for the SMA and
  SOT-23 packages, from the placement preview.
- **M7 datasheet:** not read; its figures come from the LCSC listing.
- **AO3400A datasheet:** not read; its figures come from the LCSC listing.
- **Case fit** against this build.
- **Antenna position** on the Super Mini: the board's keep-out assumes the antenna is at the end away from the
  USB socket.

## ERC notes

`kicad-cli sch erc` reports 0 errors and 0 warnings on both schematics. `kicad-cli pcb drc --schematic-parity` on each
board reports 0 violations, 0 unconnected items and 0 parity issues. `tools/netlist_parity.py` finds the same 20 nets
in both schematics.
