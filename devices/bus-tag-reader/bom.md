> **Superseded — rev A reference only.** The current design is the [rev B packet](rev-b-packet/README.md): standard board layout, socketed Super Mini and mechanical USB/Bambu interlock. The specifications, CAD links and test results below describe rev A and do not validate rev B.

# Bus Tag Reader — rev A prototype bill of materials

This BOM describes the separate **bus-tag-reader rev A prototype** in `kicad/components.json`. [bom.csv](bom.csv) contains **67 individual PCB-component rows**, each with its exact footprint, population state, pin nets, specification, source and procurement status. **61 placements are populated initially; six are DNP.** The 24 selected power components are incorporated from [power-bom.csv](power-bom.csv), including the current **R1 = 0 ohm** selection.

This is a prototype design BOM, not an approved production or JLCPCB assembly order. 53 placements have a selected manufacturer part; the remaining 14 have explicit purchase requirements and require an exact ordering part. Stock, price, assembly-library availability, complete material/process compatibility and assembled-board performance have not been qualified. Inherited LCSC identifiers in the CSV are sourcing leads, not current-stock assertions. Every quantity is per board; ordering spares are additional.

## Population and assembly rules

| References | Initial state | Condition for fitting |
|---|---|---|
| R40, R41 | **DNP** | Local 24 V and GND taps. Fit only after connector mating, actual manufacturer-pin orientation and the complete cable chain are verified. |
| R42, R43 | **DNP** | Local RS-485 A/B taps. Fit after the same physical mapping gate and differential-polarity check. |
| R27, R28 | **DNP** | Optional 4.7 kohm I2C pullups. Fit only after checking the PN532/OLED modules' existing pullups and measuring combined pullup resistance and rise time. |
| F1 | Populate in a qualified operation | The 0.5 A member's package-peak reflow requirement is **235 +/-5 degrees C**. Use a compatible qualified profile or a controlled second operation. A general 250–260 degrees C reflow is not accepted for this part. |
| R1 | Populate | Fit **CRCW12060000Z0EAHP**, 0 ohm. The earlier 2.2 ohm experiment is not the assembly default. |

The four local tap links do not interrupt the six J1-to-J2 copper connections. The initial assembly therefore has no local bus power or diagnostic connection. USB VBUS is sense-only and cannot power the board; bring-up uses the separately controlled supply procedure in [validation.md](validation.md). The derived Molex map is **pin 3 = 24 V, 2 = GND, 1 = RS−, 6 = RS+, 5 = AUX1, 4 = AUX2**, and remains **physically unvalidated**. Do not populate the taps from this inference alone. The **5 A passthrough figure is a design target pending thermal and cable-chain validation**, not an approved current rating or a claim of H2D compatibility.

The fuse profile comes from the [Bourns SF-2410FP-T datasheet](https://www.bourns.com/docs/product-datasheets/sf-2410fp-t.pdf), which gives a different peak for parts rated below 1 A. Through-hole headers and any second-operation components need an assembly process consistent with their own manufacturer limits.

## Connectors, controller and interface parts

| References | Qty / fit initially | Part or purchase requirement | Package |
|---|---:|---|---|
| J1, J2 | 2 / 2 | **43045-0600** — Molex; 2x3 Micro-Fit 3.0 header; 3.00 mm pitch; right angle through-hole; manufacturer contact rating subject to wire, temperature and mating conditions | 2x3 right-angle THT |
| U4 | 1 / 1 | **THVD1450DR** — Texas Instruments; RS-485 transceiver; 3.0-5.5 V supply; 50 Mbps; 1/8 unit load; used at 3.3 V as receive-only | SOIC-8 3.9x4.9 mm; 1.27 mm pitch |
| U1 | 1 / 1 | **ESP32-C3-MINI-1-N4X** — Espressif Systems; ESP32-C3 module; 4 MB flash; PCB antenna; 3.0-3.6 V supply; integrated native USB | ESP32-C3-MINI-1 castellated module |
| SW1, SW2 | 2 / 2 | Momentary SPST normally open; at least 12 V DC and 50 mA contact rating; body, actuator height and paired-contact arrangement must match SW_SPST_TL3342 footprint **Exact MPN pending.** | TL3342-compatible four-pad SMT tactile switch |
| J3, J4 | 2 / 2 | **B4B-XH-A(LF)(SN)** — JST; XH 4-circuit top-entry header; without boss; 2.50 mm pitch; through-hole | 1x4 JST XH vertical THT |
| J5 | 1 / 1 | **B5B-XH-A(LF)(SN)** — JST; XH 5-circuit top-entry header; without boss; 2.50 mm pitch; through-hole | 1x5 JST XH vertical THT |
| J6 | 1 / 1 | **B2B-XH-A(LF)(SN)** — JST; XH 2-circuit top-entry header; without boss; 2.50 mm pitch; through-hole | 1x2 JST XH vertical THT |
| Q1 | 1 / 1 | **AO3400A** — Alpha and Omega Semiconductor; N-channel MOSFET; 30 V VDS; logic-level gate; RDS(on) specified at VGS=2.5 V | SOT-23 |
| D3 | 1 / 1 | **M7** — Diotec Semiconductor; Standard-recovery rectifier; 1000 V repetitive reverse; 1 A average at specified terminal temperature; buzzer flyback | SMA / DO-214AC |
| J7 | 1 / 1 | **USB4105-GF-A** — Global Connector Technology; 16-contact USB Type-C USB 2.0 receptacle; horizontal top mount; SMT contacts with through-hole shell stakes | USB4105-GF-A; top mount horizontal |
| U5 | 1 / 1 | **TS3USB221DRCR** — Texas Instruments; USB 2.0 1:2 switch; 2.3-3.6 V supply; 5.5 V-tolerant signal pins; Ioff protection; operated at 3.3 V | DRC VSON-10; 3x3 mm; exposed pad 11 |
| Q2 | 1 / 1 | **BSS138LT1G** — onsemi; N-channel MOSFET; 50 V VDS; +/-20 V VGS; 200 mA maximum at stated datasheet conditions | SOT-23; onsemi case 318 style 21 |
| D4 | 1 / 1 | **TPD2EUSB30ADRTR** — Texas Instruments; Two-channel rail-less USB ESD protection; A variant 3.6 V working voltage; 0.7 pF typical capacitance; +/-8 kV IEC contact component test | DRT 3-pin; 1.0x0.8 mm |

The selected **Diotec M7** resolves the manufacturer of the schematic's generic M7 value; its [manufacturer page](https://diotec.com/en/product/M7.html) defines the SMA device and material declarations. Confirm those declarations against the intended assembly process. Q2 uses the exact [onsemi BSS138LT1 datasheet](https://www.onsemi.com/download/data-sheet/pdf/bss138lt1-d.pdf). J3–J6 use the no-boss top-entry [JST XH headers](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf); their pitch is **2.50 mm**. The full CSV preserves exact KiCad footprint names, including the custom ESP32 edge-mount footprint, DRC USB-switch package and small DRT ESD package.

## Power components — 24 placements

| References | Qty / fit initially | Part or purchase requirement | Package |
|---|---:|---|---|
| F1 | 1 / 1 | **SF-2410FP050T-2** — Bourns; 0.5 A fast fuse; 125 V: Rated DC interruption voltage; 0.5 A: Rated current; not instantaneous trip; 200 percent clears within 5 s at 25 C | 2410 (6125 metric) |
| D1 | 1 / 1 | **PMEG10010ELRX** — Nexperia; 100 V 1 A Schottky; 100 V: Reverse voltage VR; polarity and temperature conditions per datasheet; 1 A: Average forward-current rating under specified waveform and solder-point temperature; not board load allowance | SOD123W |
| D2 | 1 / 1 | **SMBJ33A-13-F** — Diodes Incorporated; 33 V unidirectional TVS; 33 V: Reverse stand-off voltage VRWM; avalanche clamp is 53.3 V under specified pulse | SMB (DO-214AA) |
| R1 | 1 / 1 | **CRCW12060000Z0EAHP** — Vishay; 0 ohm high-current jumper; 10 A: Manufacturer zero-ohm CRCW1206-HP jumper current rating; resistance at most 5 milliohm | 1206 (3216 metric) |
| U2 | 1 / 1 | **LMR36510ADDAR** — Texas Instruments; 65 V input synchronous buck; 5 V configured; 70 V: VIN absolute maximum; recommended operating ceiling is 65 V; 1 A: Specified maximum output load; not input-current limit; thermal/layout dependent | DDA HSOIC-8 exposed pad |
| L1 | 1 / 1 | **SRN1060-220M** — Bourns; 22 uH 20 percent; 3.4 A: Irms at 40 C rise; Isat also 3.4 A at 30 percent inductance loss; ambient plus rise must remain within rating | SRN1060 approx 10x10x6 mm |
| R2 | 1 / 1 | **CRCW0603100KFKEA** — Vishay; 100 kohm 1 percent; 75 V: Series working-voltage ceiling; also satisfy resistor power limit; 0.1 W standard operating mode | 0603 (1608 metric) |
| R3 | 1 / 1 | **CRCW060324K9FKEA** — Vishay; 24.9 kohm 1 percent; 75 V: Series working-voltage ceiling; also satisfy resistor power limit; 0.1 W standard operating mode | 0603 (1608 metric) |
| R4 | 1 / 1 | **CRCW0603140KFKEA** — Vishay; 140 kohm 1 percent; 75 V: Series working-voltage ceiling; also satisfy resistor power limit; 0.1 W standard operating mode | 0603 (1608 metric) |
| R5 | 1 / 1 | **CRCW060310K0FKEA** — Vishay; 10 kohm 1 percent; 75 V: Series working-voltage ceiling; also satisfy resistor power limit; 0.1 W standard operating mode | 0603 (1608 metric) |
| C1, C2 | 2 / 2 | **C3225X7R2A225K230AB** — TDK; 2.2 uF 10 percent; 100 V: Rated DC voltage; effective capacitance depends on DC bias and temperature; X7R MLCC | 1210 (3225 metric) |
| C3 | 1 / 1 | **C0805C224K1RACTU** — KEMET; 220 nF 10 percent; 100 V: Rated DC voltage; effective capacitance depends on DC bias and temperature; X7R MLCC | 0805 (2012 metric) |
| C4 | 1 / 1 | **C1608X7R1C105K080AC** — TDK; 1 uF 10 percent; 16 V: Rated DC voltage; effective capacitance depends on DC bias and temperature; X7R MLCC | 0603 (1608 metric) |
| C5, C9, C10 | 3 / 3 | **C1608X7R1H104K080AA** — TDK; 100 nF 10 percent; 50 V: Rated DC voltage; effective capacitance depends on DC bias and temperature; X7R MLCC | 0603 (1608 metric) |
| C6, C7, C11, C12 | 4 / 4 | **C3225X7R1E226M250AB** — TDK; 22 uF 20 percent; 25 V: Rated DC voltage; effective capacitance depends on DC bias and temperature; X7R MLCC | 1210 (3225 metric) |
| U3 | 1 / 1 | **AP63203WU-7** — Diodes Incorporated; Fixed 3.3 V synchronous buck; 35 V: VIN DC absolute maximum; recommended operating ceiling is 32 V; used only from 5V_LOCAL; 2 A: Specified continuous output capability under thermal conditions; board allocation is 0.8 A | TSOT26 |
| L2 | 1 / 1 | **SRN6045-4R7Y** — Bourns; 4.7 uH 30 percent; 3 A: Irms at 40 C rise; Isat 4 A at 30 percent inductance loss; ambient plus rise must remain within rating | SRN6045 approx 6x6x4.5 mm |
| C8 | 1 / 1 | **C3216X7R1C106K160AC** — TDK; 10 uF 10 percent; 16 V: Rated DC voltage; effective capacitance depends on DC bias and temperature; X7R MLCC | 1206 (3216 metric) |

The [power BOM](power-bom.csv) and [power design](power-design.md) retain the detailed rating conditions and supply allocations. Component maximum current, fuse current, converter capability and allowed printer-port draw are different quantities. This BOM does not establish additional power available from a printer. Effective MLCC capacitance at operating voltage and temperature, supply start-up, transients and thermal performance remain qualification items.

## Remaining passives — 27 placements

| References | Qty / fit initially | Part or purchase requirement | Package |
|---|---:|---|---|
| R20 | 1 / 1 | 33 ohm; +/-1%; thick film; at least 0.1 W and 50 V working voltage; TCR at most 100 ppm/K **Exact MPN pending.** | 0603 (1608 metric) |
| C20, C23, C25, C26 | 4 / 4 | **C1608X7R1H104K080AA** — TDK; 100 nF 10 percent; 50 V: Rated DC voltage; effective capacitance depends on DC bias and temperature; X7R MLCC | 0603 (1608 metric) |
| R40, R41 | 2 / 0 | **CRCW12060000Z0EAHP** — Vishay; 0 ohm high-current jumper; 10 A: Manufacturer zero-ohm CRCW1206-HP jumper current rating; resistance at most 5 milliohm | 1206 (3216 metric) |
| R42, R43 | 2 / 0 | 10 ohm; +/-1%; thick film; at least 0.25 W and 100 V working voltage; pulse capability to be qualified **Exact MPN pending.** | 1206 (3216 metric) |
| R21, R22, R23, R24, R32, R33 | 6 / 6 | **CRCW060310K0FKEA** — Vishay; 10 kohm 1 percent; 75 V: Series working-voltage ceiling; also satisfy resistor power limit; 0.1 W standard operating mode | 0603 (1608 metric) |
| C21 | 1 / 1 | **C1608X7R1C105K080AC** — TDK; 1 uF 10 percent; 16 V: Rated DC voltage; effective capacitance depends on DC bias and temperature; X7R MLCC | 0603 (1608 metric) |
| C22, C24 | 2 / 2 | 10 uF; +/-20% or tighter; at least 16 V DC; X7R MLCC; 0805; qualify DC-bias and temperature derating at 3.3 V **Exact MPN pending.** | 0805 (2012 metric) |
| R25 | 1 / 1 | 220 ohm; +/-1%; thick film; at least 0.1 W and 50 V working voltage; TCR at most 100 ppm/K **Exact MPN pending.** | 0603 (1608 metric) |
| R26, R34 | 2 / 2 | **CRCW0603100KFKEA** — Vishay; 100 kohm 1 percent; 75 V: Series working-voltage ceiling; also satisfy resistor power limit; 0.1 W standard operating mode | 0603 (1608 metric) |
| R27, R28 | 2 / 0 | 4.7 kohm; +/-1%; thick film; at least 0.1 W and 50 V working voltage; TCR at most 100 ppm/K **Exact MPN pending.** | 0603 (1608 metric) |
| R30, R31 | 2 / 2 | 22 ohm; +/-1%; thick film; at least 0.1 W and 50 V working voltage; TCR at most 100 ppm/K **Exact MPN pending.** | 0603 (1608 metric) |
| R35, R36 | 2 / 2 | 5.1 kohm; +/-1%; thick film; at least 0.1 W and 50 V working voltage; TCR at most 100 ppm/K **Exact MPN pending.** | 0603 (1608 metric) |

The selected 100 nF part **C1608X7R1H104K080AA** is used for C5, C9, C10, C20, C23, C25 and C26. Its 50 V rating exceeds the 16 V minimum marked on the non-power schematic while preserving the 0603 footprint. C21 reuses the selected 1 uF/16 V/0603 part. The 10 kohm and 100 kohm logic resistors reuse the selected Vishay 1% parts.

**C22 and C24 remain 0805 purchase requirements.** The exact 10 uF/16 V part used at C8 is 1206 and cannot be substituted into those footprints. For unqualified resistors and capacitors, the listed tolerance, voltage, power and temperature-characteristic values are required purchasing specifications, not a claim about an unidentified device. R42/R43 additionally need pulse-performance review before the taps are enabled.

## External assemblies and harnesses

These four assemblies are required for a complete reader but are **not PCB placements** and are excluded from the 67-row CSV. Exact module/assembly suppliers, enclosure dimensions, connector mating cables and measured current draw remain to be qualified.

| Assembly | Qty | Required interface and acceptance criteria | Board connector and pin order |
|---|---:|---|---|
| PN532 NFC reader and antenna assembly | 1 | PN532-based assembly configured for I2C; operates from the provided 3.3 V supply and uses 3.3 V logic/pullups. Verify actual module power requirements and NFC performance with the assembled enclosure. No NFC UART or field-power-control wire is provided. | **J3:** 1 GND, 2 3V3, 3 SDA, 4 SCL. |
| I2C OLED assembly | 1 | 3.3 V compatible OLED module; controller, resolution, I2C address and firmware driver must be fixed together when firmware is implemented. Verify existing module pullups and current draw. | **J4:** 1 GND, 2 3V3, 3 SCL, 4 SDA. **Signal order differs from J3.** |
| EC11-style mechanical rotary encoder with push switch | 1 | Passive quadrature A/B contacts and electrically separate momentary push switch; switch wired active high to 3.3 V. Select mechanical dimensions, detents and knob/enclosure fit. | **J5:** 1 ENC_CLK, 2 GND, 3 ENC_DT, 4 ENC_SW, 5 3V3. |
| Passive buzzer/transducer assembly | 1 | Nominal 5 V passive load compatible with low-side PWM drive; design allocation **120 mA** (about 42 ohm DC equivalent for a magnetic type). Verify actual impedance/current, flyback waveform and acoustic response. This allocation is not a selected buzzer's specification. | **J6:** 1 5V_LOCAL, 2 BZ_MINUS. |

Provide four correctly crimped JST XH harnesses with **2.50 mm pitch**: two four-circuit, one five-circuit and one two-circuit. Match housings and contacts to the selected headers and wire size; verify continuity pin by pin before connecting modules. Off-the-shelf module wiring order is not assumed. Provide the physically qualified six-wire Bambu cable chain separately; X1/P1 four-pin or A1 adapters require their own mapping and qualification.

## Procurement and build release checks

1. Assign exact orderable parts to the entries marked **UNQUALIFIED**, including the two 0805 capacitors and both tactile switches. Check body/land pattern, voltage and temperature ratings, actuator height and switch contact pairing against the supplied footprint and enclosure.
2. Confirm the selected manufacturer parts, packaging suffixes and any distributor substitutions against the CSV. A matching short top marking alone is insufficient. Do not substitute a TS3USB221A variant or a different DRT/SOT-23 footprint without a new electrical and layout review.
3. Agree the **F1 235 +/-5 degrees C** process with the assembler, and qualify through-hole/secondary operations. Retain all six DNP placements in the assembly order and inspection record.
4. Perform the physical connector/cable mapping, power, USB-state, bus-loading and thermal checks in [validation.md](validation.md) before enabling the four taps or connecting to a printer. No physical qualification tests are represented as completed by this BOM.

## Source and reconciliation record

The CSV was reconciled against all **67 unique references and footprint names** in `kicad/components.json`; its population flags match the manifest. The **24 power-part MPNs** match `power-bom.csv`. Each selected part includes its primary manufacturer document or product page in the CSV; entries without an exact selected part explicitly cite the design requirement and remain procurement-pending. The four external assemblies are listed only above so the PCB row count remains unambiguous.
