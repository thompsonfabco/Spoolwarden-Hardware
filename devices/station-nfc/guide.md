# Weigh Station NFC reader guide (Teyleten PN532 V2.0, USB)

The external USB reader for the Weigh Station is the Teyleten PN532 V2.0. It is a commercially available USB device that does not run Spoolwarden firmware: it has a mini USB socket and an on-board CH340E, so it plugs straight into the Weigh Station and
needs no adapter or wiring. The Weigh Station talks to it with nfcpy. The checked data is in
[catalogue.xml](catalogue.xml), and the parts to buy, with Amazon listing links, are in [bom.md](bom.md).

It is used alongside or instead of the Weigh Station display's reader, which is the PN532 on the display's I2C bus (U7
on header J7, in the [Weigh Station display guide](../intake-panel/guide.md)). Both may be connected at the same time;
the Weigh Station counts the same tag from either reader within 2 s as one tap.

## Parts

| Ref | Part | Qty | Use |
|---|---|---|---|
| U1 | Teyleten PN532 V2.0 USB NFC reader, on-board CH340E | 1 | Tag reader and USB link to the Weigh Station |

U1's datasheet limits remain UNCONFIRMED; see [catalogue.xml](catalogue.xml). It is
bus-powered from the Weigh Station's USB 5 V.

## Setup

1. Unplug the board. The listing names I2C, SPI and HSU as interfaces. The USB link uses the board's serial (HSU)
   path, so check the board's silkscreen for any mode switch and set it for HSU.
2. Plug the board's mini USB socket into a USB port on the Weigh Station.

## Mounting

The reader mounts in a slot on top of the Weigh Station Camera Stand, on the RFID Arm. The RFID Arm carries the Reader
Status Lens, printed as a separate part. The Simple Arm is the same arm without the reader slot or lens. The stand's
parts are the Base, Column, two Legs, Camera Mount, Simple Arm and RFID Arm (the files are in
[`enclosures/intake-station/Camera Stand/`](../../enclosures/intake-station/Camera%20Stand/)):

| Part | File |
|---|---|
| Base | `intake station camera stand-Base.step` |
| Column | `intake station camera stand-Column.step` |
| Legs (two) | `intake station camera stand-Legs.step` |
| Camera Mount | `intake station camera stand-Mount.step` |
| Simple Arm | `intake station camera stand-Arm.step` |
| RFID Arm | `intake station camera stand with reader-Arm.step` |
| Reader Status Lens (part of the RFID Arm) | `intake station camera stand with reader-Lens.step` |

![Weigh Station Camera Stand parts: Base, Column, two Legs, Camera Mount, Simple Arm and RFID Arm](images/camera-stand-parts.webp)

## Checks

- `lsusb` shows vendor `1a86`, and a `ttyUSB` port appears.
- The Weigh Station log says "NFC reader open".
- One tag tap starts one "Add spools", and the tag id matches the one in Spoolman.
- With the Weigh Station display's reader also connected, a tap seen by both readers within 2 s is still one "Add spools".
- After a restart of the Weigh Station service, the reader opens again without being unplugged.
- Supply current measured and recorded (UNCONFIRMED until measured).

## How the Weigh Station finds it

The Weigh Station opens the first `ttyUSB` port that the Weigh Station display isn't on (`nfc_path` in
`server/filament_kit/station/nfc.py` in the Spoolwarden repository). It does not check the USB vendor. With the
Teyleten board that port is the on-board CH340E's (vendor `1a86`), but any other `ttyUSB` adapter would be taken the
same way. The display is an ESP32-C3 on a native USB port, so it doesn't appear as a `ttyUSB` port. To pin a port, set
`NFC_DEVICE` to an nfcpy path such as `tty:USB0:pn532`.

<a id="baud-rate-and-the-921600-wedge"></a>

## Baud rate recovery

The PN532 keeps its UART speed until it loses power. nfcpy opens it at 115200, moves it to 921600 baud, and sets it
back to 115200 when it closes. If the Weigh Station stops without that close, the reader stays at 921600 and every
later open at 115200 times out (Errno 110). The Weigh Station closes nfcpy first when it is stopped, and if an open
fails with a timeout (`ETIMEDOUT`) or a missing device (`ENODEV`) it tries 921600, 460800, 230400 and 115200 to set
the chip back (`pn532_unwedge` in `server/filament_kit/station/nfc.py`). Any other open error is only logged and
retried after 5 seconds. If a reader still won't open, unplug and replug the adapter, which cuts the board's power.

## Bench results

| Date | Result | Measured mA | Notes |
|---|---|---|---|
| | | | |

## Alternative: a PN532 V3 in HSU mode on a separate adapter

Any PN532 board in HSU mode on a CH340 or PL2303 USB serial adapter works, because the Weigh Station takes any
`ttyUSB` port that isn't the display's. The parts are in [bom.md](bom.md): the board, an adapter with 3.3 V logic, and
four female to female jumper wires.

1. With the board unpowered, set its interface switches (usually labelled SEL0 and SEL1 or I0 and I1) both OFF (0) for
   HSU. Verify the setting against the module's silkscreen; switch assignments vary by board.
2. Wire the board to the adapter, crossing TX and RX (the adapter's TX goes to the board's RX, and the adapter's RX
   goes to the board's TX). On an Elechouse NFC Module V3 the back of its 4-pin header is labelled GND VCC TXD RXD: TXD
   goes to the adapter's RX, and RXD goes to the adapter's TX.

   | Adapter | PN532 board |
   |---|---|
   | GND | GND |
   | 5V or 3V3 (the supply the board's label asks for) | VCC |
   | TX | RX |
   | RX | TX |

3. Use the adapter's 3.3 V logic setting if it has a jumper for it.
4. Plug the adapter into the Weigh Station. If the reader never opens, swap TX and RX first.

A CH340 adapter shows as vendor `1a86`; a PL2303 cable shows as `067b`, which the Weigh Station also accepts.
