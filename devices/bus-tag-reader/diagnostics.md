> **Superseded — rev A reference only.** The current design is the [rev B packet](rev-b-packet/README.md): standard board layout, socketed Super Mini and mechanical USB/Bambu interlock. The specifications, CAD links and test results below describe rev A and do not validate rev B.

# Passive bus diagnostics contract

**Status: hardware provision and firmware requirements; no firmware target is
implemented by this hardware change.** A separate `bus-tag-reader` firmware
target remains to be added and tested. This document defines its interface to
the new board; it does not claim that the existing USB reader firmware already
provides these diagnostics.

## Hardware and GPIO contract

These assignments follow [the component manifest](kicad/components.json).

| Function | ESP32-C3 GPIO | MINI-1 module pad | Behavior |
|---|---:|---:|---|
| Shared PN532/OLED SDA | 5 | 19 | I2C, 3.3 V logic |
| Shared PN532/OLED SCL | 6 | 20 | I2C, 3.3 V logic |
| Encoder CLK | 3 | 6 | Digital input |
| Encoder DT | 4 | 18 | Digital input |
| Encoder switch | 1 | 13 | Active high; switch connects to 3V3 |
| Buzzer | 0 | 12 | Output to Q1 gate |
| Bus receive | 20 | 30 | UART1 RX through R20 |

Those are the seven application GPIOs. Native USB separately uses GPIO18/19
(module pads 26/27). GPIO2/8/9 retain their boot-strapping roles. GPIO21 has no
application connection. The PN532 uses I2C, not a second UART; there is no NFC
power-control GPIO. Module numbering is from Espressif's [module datasheet][esp].

U4 is a THVD1450DR with pin 2 `/RE`, pin 3 `DE`, and pin 4 `D` connected to
ground. Its driver is disabled by copper, independently of firmware. Pin 1 `R`
feeds the MCU; no MCU transmit or direction-control signal reaches U4. All six
bus conductors remain direct pass-throughs. AUX1/AUX2 have no MCU tap, so this
board cannot measure their PWM waveform. [Receiver pin functions][rx]

## UART and acquisition

Configure UART1 for **1,228,800 baud, eight data bits, even parity, one stop bit
(8E1)**, RX on GPIO20, with no hardware flow control and no bus TX assignment.
The ESP32-C3 UART GPIO matrix allows that routing despite GPIO20's default
UART0 function. Record the configured and achieved baud rates. [UART API][uart]
[Bambu Bus reference][bus]

Acquisition must run independently of NFC polling, display refresh, USB logs,
and HTTP requests. UART FIFO/driver-ring service cannot wait for an 80 ms NFC
operation or a network transaction lasting seconds. Use an interrupt-backed RX
buffer and a dedicated drain path; network export consumes a bounded snapshot.
An absent or slow USB console must never block capture.

Reserve a **32 KiB raw-byte RAM ring**, with metadata budgeted separately.
At full wire utilization, 8E1 consumes eleven bits per byte:

`32768 bytes * 11 bits / 1228800 bit/s = 0.2933 seconds`.

Actual history is longer when the bus is idle. This is a short diagnostic
window, not a multi-second lossless recording guarantee. Distinguish intentional
old-history overwrite from UART FIFO overflow, RX driver overflow, and parser
rejection. Report all of them rather than silently presenting incomplete data
as a complete capture.

## Framing requirements

| Item | Required handling |
|---|---|
| Start | `0x3D` |
| Header selection | Byte 1 bit 7 set: short; clear: long |
| Total length | Short: byte 2. Long: bytes 4–5, unsigned 16-bit little-endian. Includes CRC16. |
| Header CRC8 | Polynomial `0x39`, initial `0x66`, no reflection or final XOR; short covers bytes 0–2, long covers bytes 0–5. |
| Frame CRC16 | Polynomial `0x1021`, initial `0x913D`, no reflection or final XOR; covers all bytes except the final CRC; stored low byte first. |
| Frame storage | Bound each assembled frame to 1,536 bytes; reject oversize/impossible lengths before indexing or allocation. |

The framing and CRC definitions come from [Bambu-Research-Group][bus]. The
1,536-byte cap is a design allocation: heavydms observed **1,069-byte firmware
update frames** on **X2D + AMS 2 Pro**, demonstrating why an 8-bit long-length
parser is insufficient. This is not an observed H2D limit. Preserve unknown
valid types and count oversized frames so future traffic changes remain
visible. Validate CRCs and each decoder's length requirements before reading
fields; use bounded resynchronization after malformed input. [Bench reference,
sections 4 and 10][bench]

## Meaning and limits of the diagnostic output

| Output | Scope |
|---|---|
| Byte/frame rate, last activity, CRC/parity/framing errors, overruns, maximum frame length | Proposed local acquisition metrics, available without decoding application meaning |
| Long-frame source/destination, command, length and timestamp; short-frame type | Parse only validated headers; retain raw address bytes and document display byte order |
| AMS discovery/version, load/unload activity, tray/material records, debug text | Candidate decoders for traffic actually observed; show last-seen age and decoder confidence |
| Material temperature limits | Filament profile metadata, not live nozzle/bed temperature measurements |
| Authentication exchange types | Presence/counts of messages; not proof that authentication succeeded |
| Job name, print percentage/ETA, XYZ position, complete printer faults, live heater readings | No established decoder or external-port coverage in this design; do not synthesize these from AMS activity |
| Buffer PWM | Passed through electrically; not sampled by this board |

The concrete AMS examples above are reported in [heavydms's X2D captures][bench],
not measurements on this board or an H2D. A published list of internal Bambu
device addresses does not establish which messages appear at every external
port. Short frames do not always identify a unique sender; one passive receiver
cannot independently measure physical transmit direction. An idle stream means
“no traffic observed,” not “printer idle” or “AMS disconnected.”

## Local access and retention

The future firmware should expose counters and a user-triggered bounded raw
capture over the local network. Exact API routes remain unspecified. Include
board/firmware identity, UART settings, capture timing, byte sequence range,
overflow counts, parser version, and the user-supplied printer/AMS versions in
an export. Raw data stays in RAM by default; do not continuously write it to
flash or automatically upload it. Persist configuration separately from raw
capture. Raw frames can contain device and tag identifiers, so an export is an
explicit user action. [Capture provenance][bench]

Firmware acceptance includes sustained burst replay, malformed/oversized
frames, slow/disconnected clients, NFC reads, Wi-Fi activity and display/buzzer
load together. Results belong in [validation.md](validation.md); this contract
does not mark those tests complete.

## Sources

- [Bambu-Research-Group/Bambu-Bus][bus], protocol header and CRC documentation.
- [bambu-bus-reference by heavydms][bench], especially sections 3, 4, 6 and 10;
  captures on X2D + AMS 2 Pro during 2026-11-20 to 2026-11-23. Documentation
  licensed CC BY 4.0. Interpretations remain model/firmware dependent.
- [ESP32-C3 UART driver][uart], pin routing, driver rings and receive events.
- [ESP32-C3-MINI-1 datasheet][esp] and [TI THVD1450 datasheet][rx].

[bus]: https://github.com/Bambu-Research-Group/Bambu-Bus
[bench]: https://github.com/heavydms/bambu-bus-reference/blob/main/README.md
[uart]: https://docs.espressif.com/projects/esp-idf/en/stable/esp32c3/api-reference/peripherals/uart.html
[esp]: https://documentation.espressif.com/esp32-c3-mini-1_datasheet_en.pdf
[rx]: https://www.ti.com/lit/ds/symlink/thvd1450.pdf
