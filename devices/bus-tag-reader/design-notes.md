> **Superseded — rev A reference only.** The current design is the [rev B packet](rev-b-packet/README.md): standard board layout, socketed Super Mini and mechanical USB/Bambu interlock. The specifications, CAD links and test results below describe rev A and do not validate rev B.

# Bus Tag Reader design record

## Identity and scope

This is the first design of a separate device, `bus-tag-reader`, rev A. It implements the request for
two Bambu Bus-compatible connector candidates with passthrough, power from the bus, and diagnostic
RS-485 reception. Its functional baseline is the Tag Reader at hardware commit
`81ba71eb69d84de53dbee138d820c530c0a63e98`. Its CAD, catalogue and revision history belong to this directory.

The existing PN532/OLED/encoder/buzzer interface pin orders are retained. The integrated
ESP32-C3-MINI-1-N4X gives this device a defined supply and USB topology; the original Super Mini
module's undocumented 5 V/USB path is not a design assumption. The native USB circuit is self-powered.
All normal energy comes from the protected bus branch. The hardware standard has a device-specific
profile for this implementation.

## Electrical decisions

- Two Molex 43045-0600 right-angle through-hole headers give cable strain a mechanical anchor.
  All six physical contacts pass one-to-one through copper. The entire inserted cable chain still
  requires qualification.
- Bus contact names remain `RAW_BUS_1` through `RAW_BUS_6` in CAD, so their physical numbering is
  distinct from the provisional signal interpretation. R40–R43 isolate the local electronics during
  initial qualification. No automatic population decision is implied by a schematic power flag.
- The selected local supply uses a 0.5 A fuse, 100 V reverse-blocking diode, 33 V standoff TVS and
  a 65 V buck. The voltage ratings leave margin above the TVS's specified 53.3 V clamp under its test
  conditions. They do not establish survival of arbitrary sustained faults or unknown transients.
- R1 is a 10 A zero-ohm jumper by default. A 2.2 Ω damping resistor was considered but rejected as
  the fitted default because its fault-pulse energy was not coordinated with F1. The alternative
  remains documented as an experiment, not an approved substitute.
- A separate efficient 3.3 V converter avoids relying on a small unknown module regulator. The
  initial allocation is 0.8 A at 3.3 V plus the 5 V buzzer load, within the upstream 5 W ceiling.
- THVD1450's receiver and MCU share 3.3 V. `/RE`, `DE` and `D` are tied to ground. No MCU net,
  configuration jumper or service header can enable transmission. No termination or bias is added.
- USB VBUS drives only a transistor presence detector. TS3USB221 disconnects the data pair when
  host VBUS is absent and provides powered-off isolation when the reader is off. TPD2EUSB30A is
  a ground-referenced ESD array with no rail feed path.

Detailed values and calculations are in [power-design.md](power-design.md) and
[usb-service.md](usb-service.md). Diagnostic requirements are in [diagnostics.md](diagnostics.md).

## Source confidence and unresolved measurements

The six-wire bus evidence is from measured X2D/AMS 2 Pro reverse engineering, with earlier X1/P1
references. It is not a Bambu interface specification or an H2D bench result. The provisional mapping
to Molex contact numbers is an orientation inference. Its first release gate is a real stock-cable
fit, continuity, voltage and polarity measurement. That gate is not replaced by the fact that the
four-pin comparison is consistent.

The 5 A pass-through value is a layout/test target. The 0.3 A local input allocation is a design
budget. Neither value is a manufacturer grant of spare printer-port capacity. A printer installation
is qualified only after its actual accessory load and operating modes are known and tested.

No existing enclosure fit, production approval, hot-plug qualification, measured NFC range,
EMC result or finished capture firmware is claimed. [validation.md](validation.md) is the place to
record those results when hardware exists.

## CAD structure and reproducibility

`tools/generate_bus_tag_reader.py` builds six KiCad schematic sheets and a component manifest.
`tools/bus_tag_reader_drawing.py` defines their readable A4 presentation separately from the circuit data.
The root sheet contains the bus connectors and receiver. The child sheets cover the two power
converters, MCU, user interfaces and USB. The generator gives symbols stable IDs and records the
actual physical pad map in `kicad/components.json`.

`tools/generate_bus_tag_reader_pcb.py` places the PCB from that manifest. Local converter loops are
defined by `tools/bus_tag_reader_power_routes.py`. General routing uses a local Specctra session;
the session and final board are reviewed together. An external autorouter is a routing aid, not
electrical validation. Its routes must satisfy KiCad DRC and the documented current/path requirements.

The default PCB rebuild imports [the reviewed session](kicad/routing/bus-tag-reader.ses).
[Routing provenance and commands](kicad/routing/README.md) explain how to rebuild the routed board or
deliberately prepare a new routing candidate. The generator cross-checks the live schematic against the
manifest, copies its component fields, and retains KiCad's explicit no-connect nets for PCB parity.
`tools/export_bus_tag_reader.py` exports the schematic PDF and three exact CAD views. Its SVG viewport
includes the module's antenna overhang; it does not change the board geometry.

The PCB uses four copper layers and a 1.6 mm thickness target. Outer copper is specified at 70 µm
(2 oz), inner copper at 35 µm (1 oz). In1 provides the ground reference; In2 distributes 3.3 V.
The through supply uses a locked 1.5 mm outer-layer track. Its return uses a locked 1.0 mm bottom
track reinforced by a wide local bus-return copper pour, with clearance around the connectors'
3 mm retention holes. The 0.5 mm spurs belong to the local fused branch. General routing must not
replace these current paths with narrow signal tracks. The assembly's 5 A target still requires
a loaded voltage-drop and temperature measurement.
The final fabricator stackup and USB differential geometry must be confirmed before production.
The Espressif antenna keepout comes from the official module footprint; all its ground pads are
included. Primary library provenance is recorded in [kicad/THIRD-PARTY.md](kicad/THIRD-PARTY.md).

The project lives under `kicad/`, the repository's authoritative-project convention, even though
the populated components are primarily SMT. There is no alternate `kicad-smt/` project to compare
against a through-hole design. The new firmware target is explicitly pending in the catalogue.

## Verification record

The final automated results are recorded in [verification.md](verification.md). Physical tests remain unperformed
until observations and measurements are entered in [validation.md](validation.md).

## Primary references

- [Existing Tag Reader](../printer-station/guide.md), [BOM](../printer-station/bom.md) and
  [design notes](../printer-station/design-notes.md), baseline commit above.
- [Espressif ESP32-C3-MINI-1 datasheet](https://documentation.espressif.com/esp32-c3-mini-1_datasheet_en.pdf).
- [TI LMR36510](https://www.ti.com/lit/ds/symlink/lmr36510.pdf),
  [Diodes AP63203](https://www.diodes.com/datasheet/download/AP63200-AP63201-AP63203-AP63205.pdf).
- [TI THVD1450](https://www.ti.com/lit/ds/symlink/thvd1450.pdf).
- [Molex 43045-0600 product](https://www.molex.com/en-us/products/part-detail/430450600) and
  [manufacturer drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/430/43045/430450600_sd.pdf).
- [heavydms Bambu bus reference](https://github.com/heavydms/bambu-bus-reference), physical-layer,
  framing and measured-capture sections. Attribution: heavydms, documentation CC BY 4.0; protocol
  observations are distinguished from this project's design decisions.
- [OpenAMS stock-AMS connector documentation](https://openams.si-forge.com/en/0ams/quick-start),
  four-pin Micro-Fit contact-number cross-check.
