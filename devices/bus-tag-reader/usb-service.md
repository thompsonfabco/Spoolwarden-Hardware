> **Superseded — rev A reference only.** The current design is the [rev B packet](rev-b-packet/README.md): standard board layout, socketed Super Mini and mechanical USB/Bambu interlock. The specifications, CAD links and test results below describe rev A and do not validate rev B.

# USB service interface

The bus tag reader runs from its bus-derived power rails. USB provides a service
data connection for the ESP32-C3's native Serial/JTAG interface. `USB_VBUS` is a
sense net only: it has no power connection to `BUS_24V`, `5V`, or `3V3`.

## Selected circuit

Use **TI TS3USB221DRCR**, a DRC VSON switch, powered from the same `3V3` rail as
the ESP32-C3. A BSS138 enables its selected data path when host VBUS is present.
This hardware gate also disconnects the MCU's data pull-up when host VBUS is
absent. USB ground and board ground are common; this is not galvanic isolation.

The initially considered `TS3USB221ADGSR` is not the documented package for the
221A. `TS3USB30EDGSR` is a real VSSOP alternative, but its data-pin absolute
maximum depends on VCC while powered. The selected TS3USB221 instead specifies
5.5 V data tolerance and powered-off leakage of at most +/-2 uA for 0–3.6 V
signals. Those properties suit a USB cable that remains connected during bus
power cycling. [1][2]

### U5 connections

| U5 pin | Function | Connection |
|---|---|---|
| 1 | 1D+ | `USB_DP_SWITCH` to R30 |
| 2 | 1D- | `USB_DM_SWITCH` to R31 |
| 3 | 2D+ | Unused; no connect |
| 4 | 2D- | Unused; no connect |
| 5 | GND | `GND` |
| 6 | /OE | `USB_OE_N` |
| 7 | D- | `USB_DM_HOST` |
| 8 | D+ | `USB_DP_HOST` |
| 9 | S | `GND`, selecting port 1 |
| 10 | VCC | `3V3` |
| 11 | Exposed pad | Soldered ground land |

Use **`Package_SON:Texas_DRC0010J`**: 3 x 3 mm body, 0.5 mm pin pitch,
1.65 x 2.4 mm central exposed pad with the drawing's small corner extensions.
Pad 11 must appear in the schematic symbol. Grounding its board land is the
layout choice; do not assume that it replaces the separate ground pin. TI's
package drawing identifies pad 11 and requires solder attachment, but its pin
function table does not specify an internal electrical bond. C26 is 100 nF
between pins 10 and 5, close to U5. [1]

### VBUS gate

| Component | Connection |
|---|---|
| R32, 10 kohm | `3V3` to `USB_OE_N` |
| Q2, onsemi BSS138, SOT-23 | Pin 1 gate = `USB_VBUS_GATE`; pin 2 source = `GND`; pin 3 drain = `USB_OE_N` |
| R33, 10 kohm | `USB_VBUS` to `USB_VBUS_GATE` |
| R34, 100 kohm | `USB_VBUS_GATE` to `GND` |

The BSS138 pin assignment follows the onsemi drawing. [3] At nominal 5 V VBUS,
the divider sets the gate to approximately 4.55 V and draws approximately
45 uA. Its insulated gate does not provide a VBUS-to-3V3 supply path. The gate
network is a presence detector, not a precision USB undervoltage supervisor.

| Bus-derived 3V3 | Host VBUS | Data path |
|---|---|---|
| Off | Absent | Disconnected |
| Off | Present | Disconnected by the switch's powered-off behavior; MCU remains off |
| On | Absent | Q2 off; /OE pulled high; disconnected |
| On | Present | Q2 on; /OE low; common port connected to port 1 |

### USB data and connector

R30 and R31 start at **22 ohms**, with R30 going to ESP32-C3-MINI-1 module pad
27 / GPIO19 / USB D+, and R31 to module pad 26 / GPIO18 / USB D-. Place them
close to the module. Espressif recommends starting at 22 or 33 ohms and
reserving optional, initially unpopulated, shunt capacitors for tuning; the
switch's added resistance means the final fitted value needs board-level USB
signal validation. Module pad numbers differ from bare-chip pin numbers. [4][5]

J7's two D+ contacts join `USB_DP_HOST`; its two D- contacts join
`USB_DM_HOST`. Its VBUS contacts join only `USB_VBUS`. R35 and R36 provide
separate 5.1 kohm pull-downs on CC1 and CC2. The connector pin mapping must
match the selected GCT USB4105-GF-A drawing and footprint.

## D4 ESD protection

Fit **TI TPD2EUSB30ADRTR**, symbol `Power_Protection:TPD2EUSB30A`, footprint
**`Package_TO_SOT_SMD:Texas_DRT-3`**. Its pins are **1 = D+, 2 = D-, 3 = GND**.
Connect pins 1 and 2 to `USB_DP_HOST` and `USB_DM_HOST` at the connector side
of U5; give pin 3 a short ground return. This is a rail-less protector: neither
USB VBUS nor the board's 3V3 rail connects to it. [6]

The A variant has a 3.6 V working range for these USB data lines, approximately
0.7 pF typical capacitance, and an IEC 61000-4-2 contact rating of +/-8 kV.
The 1.00 x 0.80 mm DRT body is not an ordinary SOT-23 footprint. It does not
protect VBUS or CC; those nets do not acquire ESD protection merely because D4
is installed. [6]

## Prototype verification

Verify both USB-C orientations, ROM download/recovery with bus power present,
and repeated USB attachment and bus power cycling. With only USB attached,
measure the board power rails to check for unintended power injection. With
the board powered and host VBUS removed, verify physical data disconnection.
Check USB full-speed waveforms before freezing the series resistor values.
The circuit is a design proposal until these measurements are recorded; device
ESD ratings alone do not establish product-level USB or ESD compliance.

## Primary references

1. [TI TS3USB221 datasheet, Rev. M](https://www.ti.com/lit/ds/symlink/ts3usb221.pdf): pin table, powered-off leakage, data voltage range, truth table, DRC0010J land pattern. [Orderable TS3USB221DRCR](https://www.ti.com/product/TS3USB221/part-details/TS3USB221DRCR).
2. [TI TS3USB30E datasheet](https://www.ti.com/lit/ds/symlink/ts3usb30e.pdf) and [TS3USB221A datasheet](https://www.ti.com/lit/ds/symlink/ts3usb221a.pdf): alternative package and voltage-limit comparison.
3. [onsemi BSS138LT1G datasheet](https://www.onsemi.com/download/data-sheet/pdf/bss138lt1-d.pdf): SOT-23 pinout and gate ratings for the selected orderable part.
4. [Espressif ESP32-C3 hardware schematic checklist, USB section](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/schematic-checklist.html#usb): native USB pins and initial series resistor values.
5. [Espressif ESP32-C3-MINI-1 module datasheet](https://documentation.espressif.com/esp32-c3-mini-1_datasheet_en.pdf): module pad mapping. For new assembly, the current recommended 4 MB module is ESP32-C3-MINI-1-N4X; the older N4 is marked NRND.
6. [TI TPD2EUSB30/A datasheet](https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf): DRT pinout, working voltage, capacitance and ESD ratings. [Orderable TPD2EUSB30ADRTR](https://www.ti.com/product/TPD2EUSB30A/part-details/TPD2EUSB30ADRTR).
