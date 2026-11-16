# Printer station bill of materials

Parts to buy for one printer station, with Amazon listing links. The JST-XH row (J1-J4) and the PCB rows are
for the board build only (see "Board" in the guide). The protoboard build (see "Protoboard build") uses the ElectroCookie
board, the U1 sockets and no plugs; the no-board build wires the modules straight to the C3 and builds the buzzer driver (Q1, RG1,
RP1, D1) on a scrap of protoboard. The refs and use of each part are in the
[build guide](guide.md); this list adds where to get them. "Reference build: yes" marks the listing used in the
reference build; "suggested" marks a listing chosen to match the part. Most listings are multi-packs.

| Ref | Part | Qty | Brand / listing | Link | Reference build | Notes |
|---|---|---|---|---|---|---|
| U1 | ESP32-C3 Super Mini | 1 | Hiraethge ESP32-C3 Super Mini, 6-pack | [B0HJHW5FDL](https://www.amazon.com/dp/B0HJHW5FDL) | yes | Power-left: 5V, GND and 3V3 on the left row, seen from above with USB up, so it takes the power-left board. Any other C3 listing: check the module, which may be either hand (see "Which C3 module do I have?" in the guide) |
| BRD1 | Solderable breadboard prototype board, full size (89 x 52 mm) | 0 or 1 | ElectroCookie solderable breadboard, 5 full boards + 1 mini board | [B07ZYNWJ1S](https://www.amazon.com/dp/B07ZYNWJ1S) | suggested | Protoboard build only; the layout and hole positions in the guide are measured from it. The project standard lists same-size alternatives |
| U2 | PN532 NFC module, Elechouse-style V3 | 1 | DIANN PN532 V3 kit, 1 piece (also sold as a 4-pack, [B0B7L816YS](https://www.amazon.com/dp/B0B7L816YS)) | [B0B7L47YSZ](https://www.amazon.com/dp/B0B7L47YSZ) | yes | Elechouse-style V3 board, the one photographed. Set to I2C mode |
| U3 | SSD1306 OLED, 0.96", 128x64, I2C 0x3C | 1 | Hosyond 0.96" OLED SSD1306, 5-pack | [B09T6SJBV5](https://www.amazon.com/dp/B09T6SJBV5) | yes | |
| SW1 | EC11 rotary encoder with push switch, 5 pins | 1 | WWZMDiB EC11 rotary encoder with knob caps, 6 pieces | [B0C6Q67V97](https://www.amazon.com/dp/B0C6Q67V97) | yes | A bare encoder: the switch legs are separate from the common, as the schematic shows (switch between GPIO 1 and 3V3) |
| BZ1 | 12085 magnetic passive buzzer, 12 x 8.5 mm, 42 Ω coil, 2 leads | 1 | UMLIFE 12085 passive buzzer, 20 pieces ("20Pcs 12085 Passive Buzzer 12MM*8.5MM 42R Resistance 3V 5V 9V 12V") | [B0F1KFHSNK](https://www.amazon.com/dp/B0F1KFHSNK) | yes | Off the board, on J4. The title gives 42 Ω and 3 to 12 V; the bullets also say "3-5V input" and "Active Buzzer", which do not fit a 42 Ω passive part: the 42 Ω coil is what the design relies on, so measure it (about 42 Ω) before fitting. Mind the + mark: + goes to 5V |
| Q1 | BS170 N-MOSFET, TO-92 | 1 | Fairchild BS170, 10 pieces | [B00MMY1WTK](https://www.amazon.com/dp/B00MMY1WTK) | yes | The intake panel's listing. Legs D G S, flat face toward you. If the buzzer is weak, see "Buzzer driver" in the guide. Not for the JLCPCB assembly board, which carries an AO3400A (see "Ordering from JLCPCB") |
| RG1, RP1 | 220 Ω and 100 kΩ resistors, 1/4 W | 1 + 1 | Joe Knows Electronics 1/4 W 1% metal film kit, 86 E12 values, 10 of each | [B003UC4FSS](https://www.amazon.com/dp/B003UC4FSS) | yes | The intake panel's listing. 220 Ω gate resistor, 100 kΩ gate pull-down. Not for the JLCPCB assembly board, which carries 0603 resistors |
| D1 | 1N4001 rectifier diode, 50 V, 1 A, DO-41 | 1 | BOJACK 1N4001, pack of 125 | [B07Q3HBM63](https://www.amazon.com/dp/B07Q3HBM63) | suggested | Flyback diode across the buzzer. The band marks the cathode, which goes to 5V. Any 1N4001 to 1N4007 fits. Not for the JLCPCB assembly board, which carries an SMA M7 |
| J1-J4 | JST-XH headers and plugs: 4-pin x2, 5-pin x1, 2-pin x1 | 0 or 4 | GeeBat 460-piece JST-XH kit, 2- to 6-pin | [B01MCZE2HM](https://www.amazon.com/dp/B01MCZE2HM) | suggested | Board build only: the protoboard build uses no plugs and solders the device wires into the board. The kit must include 5-pin parts for J3. Crimping needs a crimp tool, not listed here |
| U1 socket | Female pin header, 2.54 mm, cut to 8 pins | 0 or 2 | Haobase 40-pin female headers, 10 pieces | [B01DLX6RSQ](https://www.amazon.com/dp/B01DLX6RSQ) | suggested | Board and protoboard builds; not the no-board build. Cut two 8-pin lengths; a cut loses one pin. U1 plugs in and is never soldered |
| PCB, power-left | Printer station through-hole board, C3 POWER-LEFT, 89 x 52 mm, 2 layers, 1.6 mm | 0 or 1 | Any board maker that takes Gerbers | [gerbers-tht-power-left.zip](board/gerbers-tht-power-left.zip) | suggested | Board build with a power-left C3 (the Hiraethge modules above). Order it bare from JLCPCB or any board maker (see "Board" in the guide) |
| PCB, power-right | Printer station through-hole board, C3 POWER-RIGHT, 89 x 52 mm, 2 layers, 1.6 mm | 0 or 1 | Any board maker that takes Gerbers | [gerbers-tht-power-right.zip](board/gerbers-tht-power-right.zip) | suggested | Board build with a power-right C3 only: 5V, GND and 3V3 on the right row, seen from above with USB up. Order one PCB row, not both |

## Ordering from JLCPCB

There are two ways to order the board (see "Board" in the [build guide](guide.md)): bare, from JLCPCB or any board
maker, with every part fitted by you, using the PCB rows above; or as the JLCPCB assembly board, for a power-right C3
only, with the four buzzer-driver parts fitted by JLCPCB (below). Either way the end user fits the JST-XH headers
(J1-J4) and the U1 sockets: JLCPCB's assembly here is surface-mount only, so JLCPCB fits the SMD parts and you fit the
rest.

### JLCPCB assembly board

The parts JLCPCB fits to the JLCPCB assembly board, with their LCSC part numbers; search a number in JLCPCB's parts
library to see the part. The same rows are in [board/jlcpcb-bom-smt-power-right.csv](board/jlcpcb-bom-smt-power-right.csv).
The board replaces the PCB, Q1, RG1, RP1 and D1 in the list above; U1, the modules, the harness parts, the J1-J4 headers
and the U1 sockets still come from it. Every part is a JLCPCB basic part, so the order pays no extended-part fee. Stock
is JLCPCB's figure from its parts list in November 2026 and changes daily; check it when ordering.

| Ref | Part | Qty | Maker part number | LCSC | Type | Stock (Nov 2026) |
|---|---|---|---|---|---|---|
| Q1 | AO3400A N-MOSFET, SOT-23, logic-level, in place of the BS170 (the intake panel's JLCPCB board uses the same part; see "LED MOSFET stages" in its guide) | 1 | Alpha & Omega AO3400A | C20917 | Basic | 1,251,616 |
| RG1 | 220 Ω resistor, 1%, 0603, gate resistor | 1 | UNI-ROYAL 0603WAF2200T5E | C22962 | Basic | 1,889,956 |
| RP1 | 100 kΩ resistor, 1%, 0603, gate pull-down | 1 | UNI-ROYAL 0603WAF1003T5E | C25803 | Basic | 14,507,755 |
| D1 | M7 rectifier diode, 1 kV, 1 A, SMA (DO-214AC), flyback diode, in place of the 1N4001 | 1 | MDD (Microdiode Semiconductor) M7 | C95872 | Basic | 6,346,690 |
| PCB, power-right | Printer station JLCPCB assembly board, C3 POWER-RIGHT, 89 x 52 mm, 2 layers, 1.6 mm, from [gerbers-smt-power-right.zip](board/gerbers-smt-power-right.zip), for a power-right C3 only | 0 or 1 | - | - | - | - |

The M7 is a 1 kV, 1 A part with a 1.1 V forward drop at 1 A and 5 µA leakage at 1 kV (the figures in its LCSC listing; the
datasheet itself was not read). It is the surface-mount counterpart of the 1N4001 to 1N4007 family, and the buzzer's
0.12 A flyback pulse is well inside it.

The end user fits the through-hole headers on the JLCPCB board, from the main list. The same headers are in
JLCPCB's parts library, to order with the board as loose parts if you prefer. This applies to the bare board too. Stock is
JLCPCB's figure from its October 2026 parts list and changes daily.

| Ref | Part | Qty | Maker part number | LCSC | Type | Stock (Oct 2026) |
|---|---|---|---|---|---|---|
| J1, J2 | JST-XH header, 4-pin, vertical, through-hole | 2 | JST B4B-XH-A(LF)(SN) | C144395 | Extended | 478,892 |
| J3 | JST-XH header, 5-pin, vertical, through-hole | 1 | JST B5B-XH-A(LF)(SN) | C157991 | Extended | 42,371 |
| J4 | JST-XH header, 2-pin, vertical, through-hole | 1 | JST B2B-XH-A(LF)(SN) | C158012 | Extended | 241,293 |
| U1A, U1B | Female header, 1x8, 2.54 mm, socket for U1 | 2 | BOOMELE 2.54-1*8P | C27438 | Extended | 104,134 |
