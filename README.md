If you enjoy what I do, consider supporting me! Every little bit means the world! https://ko-fi.com/thompsonfabco

# Spoolwarden Hardware

Hardware designs for the peripheral devices of [Spoolwarden](https://github.com/thompsonfabco/Spoolwarden): the
standard they share, build guides, wiring, parts, enclosures and bench results.

Firmware and Weigh Station device integration are maintained in the Spoolwarden repository.

## Devices

Each device links to its build guide or current design packet; repository directory names are in parentheses.

| Device | What it is | Boards and status |
|---|---|---|
| [Weigh Station display](devices/intake-panel/guide.md) (`intake-panel`) | Illuminated buttons (LEDs), OLED, speaker and room-air sensor for the Weigh Station | ESP32-C3 (Spoolwarden firmware 11). Three builds: through-hole board, JLCPCB board, protoboard |
| [Tag Reader](devices/printer-station/guide.md) (`printer-station`) | NFC reader with a knob that loads a spool into a printer slot | ESP32-C3. Four builds: through-hole board, JLCPCB board, protoboard, or wired module to module with no board. Case (Body, Face, Retainer and a 3MF print file) in `enclosures/printer-station/`, CC BY-NC-SA 4.0; fit unchecked |
| [Bus Tag Reader](devices/bus-tag-reader/rev-b-packet/README.md) (`bus-tag-reader`) | Bus-powered NFC reader with two six-contact Bambu connector candidates and a receive-only RS-485 diagnostic tap | Rev B native KiCad and editable guard/retainer CAD: standard 89 × 52 mm board, socketed ESP32-C3 Super Mini and mechanical USB/Bambu interlock. [Complete hardware ZIP](devices/bus-tag-reader/bus-tag-reader-rev-b-hardware.zip). Physical qualification and dedicated firmware remain pending |
| [Weigh Station NFC reader](devices/station-nfc/guide.md) (`station-nfc`) | PN532 NFC reader on the Weigh Station's USB | Bought (Teyleten PN532 V2.0, USB); no board |
| [Weigh Station scale](devices/scale/guide.md) (`scale`) | DYMO M10 USB postal scale | Bought; no board; guide and parts list |
| [Weigh Station webcam](devices/webcam/guide.md) (`webcam`) | USB camera that photographs new spools | Bought; no board; guide and parts list |

The peripheral standard is in [standard.md](standard.md). The design record is
[specs/2026-11-09-peripheral-standard-design.md](specs/2026-11-09-peripheral-standard-design.md).

## Releases

Each release (a `vX.Y.Z` tag) carries the enclosure models from `enclosures/`:

- one zip per enclosure folder, `<device>-step-<version>.zip`, holding that folder's STEP files and the model `LICENSE` inside a folder named `<device>`;
- each print file (3MF), copied out as `<name>-<version>.3mf`.

Names are lowercase with hyphens. `python -I tools/make_release.py --version vX.Y.Z --out <dir>` builds the same files locally.

A tag `<group>-vX.Y` (for example `intake-station-v1.0`) releases one group: only the enclosure folders named `<group>` or `<group>-...` are built, and the version in the file names is the `vX.Y` part. Locally, add `--only <group>`.

## License

Everything outside `enclosures/` is licensed under GPL-3.0-only ([LICENSE](LICENSE)), (c) 2026 thompsonfabco.

Included third-party library files retain their stated licenses; the Bus Tag Reader's Espressif footprint
and model provenance is recorded in [its library notices](devices/bus-tag-reader/kicad/THIRD-PARTY.md).

The model files in `enclosures/` are licensed under CC BY-NC-SA 4.0 ([enclosures/LICENSE](enclosures/LICENSE)). You are free to use, share and adapt them for any non-commercial purpose, with attribution, and adaptations must be shared under the same licence. No commercial use without permission.

## Project website

Visit [Spoolwarden — Thompson FabCo](https://thompsonfabco.com/) for feature overviews, documentation and project architecture.
