> **Superseded — rev A reference only.** The current design is the [rev B packet](rev-b-packet/README.md): standard board layout, socketed Super Mini and mechanical USB/Bambu interlock. The specifications, CAD links and test results below describe rev A and do not validate rev B.

# Bus tag reader power design

**Status: schematic prototype; not built or qualified.** This is the power subsystem for the separate
`bus-tag-reader` device. Its controller is the integrated ESP32-C3-MINI-1-N4X module. The local supply comes
from the nominal 24 V peripheral cable; USB carries data and presence sensing only. This device-specific
power architecture is an intentional exception to the general USB-powered Super Mini arrangement in
[the peripheral standard](../../standard.md).

Component selections, connections, and calculations below are design inputs. They do not establish the
printer port's available accessory current, connector pinout, or permissible pass-through current.
Confirm those separately before connecting a prototype to a printer. The companion
[power BOM](power-bom.csv) records exact orderable parts and rating provenance; it is not an assembly order.

## Architecture and power boundaries

All six connector conductors pass directly between the two bus connectors. Identify their functions
from the connector verification record; this document deliberately assigns no connector pin numbers.
The two confirmed power conductors become `BUS_24V` and `GND`. The pass-through must remain electrically
continuous if the local fuse opens or the controller is absent.

Only the local branch contains F1, D1, D2, and R1. Never put them in series with the printer-to-AMS
power path. The branch and pass-through share ground; neither USB nor RS-485 is galvanically isolated.

| Rail or node | Meaning |
|---|---|
| BUS_24V | Confirmed nominal 24 V conductor, before the local branch fuse |
| 24V_FUSED | F1 output; D1 anode |
| 24V_CLAMPED | D1 cathode; D2 cathode; R1 input |
| VIN_BUCK | R1 output; U2 VIN; input capacitors; UVLO divider top |
| EN_5V | U2 enable divider midpoint |
| SW_5V, BOOT_5V, VCC_5V, FB_5V | U2 local switching, bootstrap, internal bias, and feedback nodes |
| 5V_LOCAL | U2 output; buzzer supply; U3 input |
| SW_3V3, BOOT_3V3 | U3 switching and bootstrap nodes |
| 3V3 | U3 output; MCU, PN532, OLED, receiver, and USB interface supply |
| GND | Common signal and power return, directly continuous through the cable |

## Branch protection

| Ref | Exact part | Connection | Relevant specification |
|---|---|---|---|
| F1 | Bourns SF-2410FP050T-2 | Pin 1 BUS_24V; pin 2 24V_FUSED | 0.5 A fast fuse, 125 VDC, 2410 package |
| D1 | Nexperia PMEG10010ELRX | Pin 2 anode 24V_FUSED; pin 1 cathode 24V_CLAMPED | 100 V reverse rating, 1 A average rating, SOD123W |
| D2 | Diodes SMBJ33A-13-F | Pin 1 cathode 24V_CLAMPED; pin 2 anode GND | 33 V stand-off; 53.3 V specified maximum clamp; SMB |
| R1 | Vishay CRCW12060000Z0EAHP | Pin 1 24V_CLAMPED; pin 2 VIN_BUCK | 0 ohm 1206 jumper; 10 A rating; at most 5 milliohm |

D1 blocks reversed local input polarity. D2 clamps positive transients after D1. The 53.3 V clamp
specification has margin below U2's 65 V operating ceiling; C1-C3 are rated 100 V. The clamp figure
applies to the manufacturer's specified pulse, and trace inductance can add overshoot. F1 isolates a
local short according to its time-current curve; 0.5 A is a fuse rating, not an electronic current limit.

R1 is fitted as a high-current zero-ohm jumper. At 0.26 A its specified maximum resistance gives
0.338 mW dissipation and 1.3 mV drop. With C1+C2+C3 = 4.62 uF nominal, stored energy at 24 V is
1.33 mJ. U2's output soft start does not limit the initial charging of these input capacitors, and the
default branch has no electronic inrush limit. Its 65 V regulator, 100 V capacitors, and TVS provide
voltage margin while cable ringing and inrush remain validation items. The TVS/fuse combination is
not qualified as protection against an arbitrary sustained overvoltage.

The same footprint can support a 2.2 ohm pulse-rated resistor (CRCW12062R20FKEAHP) for damping
experiments, but that resistor is **not fitted in the default design**. F1's typical melting I-squared-t
of 0.358 A-squared-seconds corresponds to about 0.788 J in a 2.2 ohm resistor during a downstream
short, before allowing for fuse arcing. This has not been qualified against that resistor's pulse curve.
The fitted jumper's corresponding energy estimate is at most 1.79 mJ. These are screening calculations,
not a complete fuse-coordination test. Validate both hot-plug and fault energy before adopting damping.

Sources: [F1 datasheet, electrical and time-current tables][fuse],
[D1 datasheet, pinning and limiting values][reverse], [D2 specification][tvs],
[R1 jumper rating and optional resistor pulse curves][pulse-resistor].

## U2: 24 V to 5 V, 1 A design ceiling

U2 is **TI LMR36510ADDAR**, the 400 kHz PFM-capable version in DDA HSOIC-8 with exposed pad.
The power stage follows TI's 5 V application values. The second input ceramic adds capacitance margin.

| U2 pin | Name | Net or treatment |
|---|---|---|
| 1 | PGND | GND; direct electrical connection required |
| 2 | VIN | VIN_BUCK |
| 3 | EN | EN_5V |
| 4 | PG | No connection |
| 5 | FB | FB_5V |
| 6 | VCC | VCC_5V; internal bias only |
| 7 | BOOT | BOOT_5V |
| 8 | SW | SW_5V |
| Exposed pad (CAD pad 9) | Thermal pad | Ground copper and thermal vias; does not replace pin 1 |

| Ref | Value / selection | Pin 1 net | Pin 2 net |
|---|---|---|---|
| C1, C2 | Each 2.2 uF, 100 V, X7R, TDK C3225X7R2A225K230AB, 1210 | VIN_BUCK | GND |
| C3 | 220 nF, 100 V, X7R, KEMET C0805C224K1RACTU, 0805 | VIN_BUCK | GND |
| C4 | 1 uF, 16 V, X7R, TDK C1608X7R1C105K080AC, 0603 | VCC_5V | GND |
| C5 | 100 nF, 50 V, X7R, TDK C1608X7R1H104K080AA, 0603 | BOOT_5V | SW_5V |
| L1 | 22 uH, Bourns SRN1060-220M | SW_5V | 5V_LOCAL |
| C6, C7 | Each 22 uF, 25 V, X7R, TDK C3225X7R1E226M250AB, 1210 | 5V_LOCAL | GND |
| R2 | 100 kohm, 1%, Vishay CRCW0603100KFKEA | 5V_LOCAL | FB_5V |
| R3 | 24.9 kohm, 1%, Vishay CRCW060324K9FKEA | FB_5V | GND |
| R4 | 140 kohm, 1%, Vishay CRCW0603140KFKEA | VIN_BUCK | EN_5V |
| R5 | 10 kohm, 1%, Vishay CRCW060310K0FKEA | EN_5V | GND |

No catch diode or feedforward capacitor is fitted. See [TI's pin table and application sections][lmr].
L1 has 3.4 A RMS and saturation ratings, 53 milliohm maximum DCR, and approximately a 10 mm body
([manufacturer table][l1]). The size trades area for saturation margin.

### Feedback and undervoltage calculations

The nominal output is:

`V5 = 1.000 V * (1 + 100000 / 24900) = 5.016 V.`

Using the reference endpoints 0.985/1.015 V and opposing 1% resistor tolerances gives approximately
4.862-5.174 V before dynamic ripple. This is a tolerance calculation, not a measured output range.

The nominal enable threshold at **VIN_BUCK**, not the cable connector, is:

`VON = 1.231 V * (1 + 140000 / 10000) = 18.465 V.`

Using enable-threshold endpoints 1.157/1.300 V and opposing 1% resistor tolerances gives approximately
17.034-19.868 V. With typical 110 mV enable hysteresis, the nominal falling threshold is:

`VOFF = (1.231 - 0.110) V * 15 = 16.815 V.`

The falling threshold calculation uses typical hysteresis and is not a guaranteed bound. The cable
voltage required is higher by D1's forward drop and the F1/R1 drop; the latter increases under load.
A low-current startup with an assumed 0.7 V diode drop needs roughly 19.2 V at the cable nominally.

For nominal 24 V, 5 V output, 22 uH and 400 kHz, calculated inductor ripple is approximately
0.450 A peak-to-peak and full-load peak current is 1.225 A. Confirm ripple, load-step recovery, and
saturation behavior on the actual PCB.

## U3: defined 3.3 V rail

U3 is **Diodes AP63203WU-7**, a fixed-output 3.3 V synchronous buck in TSOT26. A separate converter
avoids relying on an unknown development-board regulator.

| U3 pin | Name | Net |
|---|---|---|
| 1 | FB | 3V3, Kelvin sense from output capacitor |
| 2 | EN | 5V_LOCAL |
| 3 | VIN | 5V_LOCAL |
| 4 | GND | GND |
| 5 | SW | SW_3V3 |
| 6 | BST | BOOT_3V3 |

| Ref | Value / selection | Pin 1 net | Pin 2 net |
|---|---|---|---|
| C8 | 10 uF, 16 V, X7R, TDK C3216X7R1C106K160AC, 1206 | 5V_LOCAL | GND |
| C9 | 100 nF, 50 V, X7R, TDK C1608X7R1H104K080AA, 0603 | 5V_LOCAL | GND |
| C10 | 100 nF, 50 V, X7R, TDK C1608X7R1H104K080AA, 0603 | BOOT_3V3 | SW_3V3 |
| L2 | 4.7 uH, Bourns SRN6045-4R7Y | SW_3V3 | 3V3 |
| C11, C12 | Each 22 uF, 25 V, X7R, TDK C3225X7R1E226M250AB, 1210 | 3V3 | GND |

The datasheet's nominal recommendation is 3.9 uH and its stated design range is 2.2-10 uH.
The selected 4.7 uH gives about 0.217 A peak-to-peak ripple at 5 V input/3.3 V output/1.1 MHz.
L2 has a 3 A RMS rating, 4 A saturation rating, and 37.6 milliohm maximum DCR. Sources:
[U3 datasheet, Table 2 and inductor discussion][ap], [L2 manufacturer table][l2].

The AP63203's 2 A component output rating is not a board allowance. The upstream 5 W ceiling and
shared buzzer load apply. A 0.55 A load on a 5 V to 3.3 V LDO would dissipate 0.935 W; the second buck
avoids that particular heat load, at the expense of another switching loop.

## Load allocation and expected input current

The following are **engineering allocations**, not measurements or semiconductor absolute maxima.
Do not copy these allocations into a part's `imax` metadata.

| Load | Supply | Allocated current | Basis |
|---|---|---|---|
| ESP32-C3-MINI-1-N4X | 3V3 | 500 mA | Supply-design allowance for MCU/RF bursts; not a continuous-current claim |
| PN532 module | 3V3 | 200 mA | Includes margin above the PN532 chip's 140 mA figure; module unmeasured |
| SSD1306 module | 3V3 | 20 mA | Existing device estimate; module/brightness dependence unmeasured |
| Receive-only RS-485 and USB support | 3V3 | 20 mA | Allocation for interface ICs and pull resistors |
| Remaining margin | 3V3 | 60 mA | Unallocated allowance |
| **3.3 V total** | **3V3** | **800 mA** | **2.64 W allocation** |
| Passive buzzer, switched | 5V_LOCAL | 120 mA nominal | 5 V / 42 ohm = 119 mA coil estimate; on continuously for worst power calculation |

PN532/OLED/buzzer figures originate in [existing Tag Reader design notes](../printer-station/design-notes.md)
and remain subject to module measurement. The controller's supply design follows [Espressif hardware guidance][esp-power].

Using 85% as a conservative planning efficiency for each converter, the 3.3 V allocation requires
2.64/0.85 = 3.106 W from 5V_LOCAL. Adding 0.600 W for the buzzer gives **3.706 W, or 0.741 A at 5 V**.
This leaves room below the 1 A upstream design ceiling.

For input estimates, use a 0.7 V diode drop and 0.481 ohm series resistance (R1's maximum 0.005 ohm
plus F1's typical 0.476 ohm cold resistance). Solve:

`P5 = efficiency * I24 * (VBUS - 0.7 - 0.481 * I24).`

| Scenario | Calculated local cable current |
|---|---|
| 3.706 W allocated load, 24 V input, 85% U2 efficiency | 0.188 A |
| Full 5 W rail load, 24 V input, 90% U2 efficiency | 0.240 A |
| Full 5 W rail load, 24 V input, 85% U2 efficiency | 0.254 A |
| Full 5 W rail load, 18 V input, 85% U2 efficiency, if still enabled | 0.343 A |

Thus **about 0.2 A** is a plausible allocation estimate; use **0.3 A at nominal 24 V** as the initial
local-branch design allowance. Neither number is an approved draw from the printer port. The 0.5 A fuse
has room over nominal load but must be checked with ambient derating and startup waveforms. A direct
5 V/1 A output load and the full 3.3 V budget must not be counted as independent additional loads.

## USB and bench power

USB VBUS has **no connection** to 5V_LOCAL, 3V3, or BUS_24V. It supplies only the USB presence-detection
network specified in the main schematic. The USB data switch must disconnect D+ and D- whenever
host VBUS is absent, including when the reader remains powered by the printer. Use the switch's
powered-off isolation behavior for the converse case where the host is powered and this board is not.

The USB connector shares ground with the board and printer. Data-only here means no USB power path;
it does not mean galvanic isolation. A USB cable alone cannot program an unpowered reader: supply
24 V through the verified input or the branch bench-power pads. Apply bench power upstream of F1/D1
so the local protection remains in circuit. Never connect a bench supply while the printer's power
output is also connected.

A 5 V USB/buck power mux is intentionally absent. Adding independent USB power later would require a
new power-path and USB-current review, not a jumper joining the two rails.

## Layout and qualification

Place C3 immediately between U2 VIN and PGND; keep each switching input-current loop small. Place
C5 directly between BOOT and SW. Keep FB_5V, EN_5V, and the U3 sense trace away from both SW nets.
Provide the U2 exposed-pad copper and thermal vias without treating the pad as a substitute for PGND.
The current TI DDA0008B drawing uses a 2.95 x 4.9 mm thermal copper region with a 2.71 x 3.4 mm mask
opening. Match the selected footprint and stencil to that drawing and the assembler's via treatment.
Separate the switch nodes/inductors from the NFC antenna, antenna harness, USB pair, and RS-485 tap.

**F1 has a separate assembly-temperature constraint.** The [Bourns reflow specification][fuse]
limits the less-than-1 A versions, including this 0.5 A part, to a **235 +/- 5 degC peak**. The higher
260 degC allowance in the same datasheet applies to versions rated at least 1 A. Fit F1 using a
qualified compatible reflow profile, or a controlled second assembly operation that follows the
manufacturer's soldering limits. A general 250-260 degC board reflow profile must not be assumed
acceptable for this fuse. Keep F1 fitted in the completed protected branch; this is an assembly
requirement, not permission to replace it with a jumper.

Use the selected capacitors' DC-bias curves when approving substitutions. The initial qualification
target is at least 2.2 uF effective input capacitance at the maximum normal VIN_BUCK, with acceptable
output ripple and transient response. Nominal capacitance and voltage rating alone do not establish
effective capacitance. Keep the TVS current loop short and return it near the local branch ground entry.

Record the following before marking the device validated:

1. Off-state continuity: all pass-through conductors direct; no shorts between conductors; local fuse
   interrupts only the branch.
2. Supply-only startup with a current-limited bench source; measure VIN_BUCK, 5V_LOCAL, 3V3, and
   rising/falling UVLO thresholds.
3. Load steps and sustained worst intended load; measure rail dips, ripple, input current, and hottest
   component temperatures at the intended enclosure ambient.
4. Input attachment and removal with representative cable lengths; capture VIN_BUCK overshoot and
   branch inrush, then check TVS/resistor/fuse pulse ratings against the waveform.
5. USB host powered/unpowered and reader powered/unpowered combinations; verify data isolation and
   absence of any VBUS backfeed path.
6. Actual NFC scan + Wi-Fi transmission + full display + buzzer load. Preserve measured results
   separately from the estimates above.

No PCB assembly, thermal measurement, surge test, printer-current approval, or pass-through connector
qualification is claimed by this document.

## Rating metadata and sources

The CSV uses `kind=active` for ICs and diodes, matching the catalogue convention. This is a component
category, **not a manufacturer lifecycle status**. `vmax` and `imax` are in volts and amperes. Each is
qualified by a basis column: a regulator's output capability is not its input current, a TVS stand-off
voltage is not its clamp voltage, and a fuse's rated current is not its instantaneous trip current.
`UNCONFIRMED` means the relevant limit was not established. Supplier links identify exact parts;
availability must be rechecked before purchase.

[lmr]: https://www.ti.com/lit/ds/symlink/lmr36510.pdf
[ap]: https://www.diodes.com/datasheet/download/AP63200-AP63201-AP63203-AP63205.pdf
[fuse]: https://www.bourns.com/docs/product-datasheets/sf-2410fp-t.pdf
[reverse]: https://assets.nexperia.com/documents/data-sheet/PMEG10010ELR.pdf
[tvs]: https://www.diodes.com/part/view/SMBJ33A
[pulse-resistor]: https://www.vishay.com/docs/20043/crcwhpe3.pdf
[l1]: https://www.bourns.com/docs/Product-Datasheets/SRN1060.pdf
[l2]: https://www.bourns.com/docs/product-datasheets/srn6045.pdf
[esp-power]: https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/schematic-checklist.html#power-supply
