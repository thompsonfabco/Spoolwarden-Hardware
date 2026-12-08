> **Superseded — rev A reference only.** The current design is the [rev B packet](rev-b-packet/README.md): standard board layout, socketed Super Mini and mechanical USB/Bambu interlock. The specifications, CAD links and test results below describe rev A and do not validate rev B.

# Prototype validation plan

**Status: not built or bench-qualified. Every unchecked item below is an
unperformed test or unresolved release gate.** CAD checks belong in their own
generated reports and do not substitute for these measurements. No H2D or AMS
2 Pro compatibility approval is claimed.

For each result, record board revision and assembly variant, firmware commit,
printer/AMS models and firmware versions, exact cables/adapters and port,
instrument/setup, enclosure/ambient conditions, and measured values or capture
files. A compatibility result applies only to the recorded configuration.

## 1. Connector and cable qualification

The prototype uses Molex **43045-0600** headers. The mapping below is derived
from the [Molex drawing][molex] and [heavydms's metered notch-up port view][bench];
it is **not a physical measurement of this PCB with the user's printer**.

| Molex / CAD pad | Proposed function | Reader branch |
|---:|---|---|
| 1 | RS-485 inverting line / Bambu sig-A | R43, 10 ohms, to U4 pin 7 B |
| 2 | Ground | R41, 0 ohms, to board GND |
| 3 | Nominal +24 V | R40, 0 ohms, to BUS_24V and local fuse |
| 4 | AUX2 | Pass-through only |
| 5 | AUX1 | Pass-through only |
| 6 | RS-485 non-inverting line / Bambu sig-B | R42, 10 ohms, to U4 pin 6 A |

The notebook-style positions in the metered source are not Molex pad numbers.
With the port notch up, the proposed Molex face order is top row **3, 2, 1**,
bottom row **6, 5, 4**. The corresponding four-pin derivation gives Molex
1 = +24 V, 2 = ground, 3 = RS+, 4 = RS-. Treat that consistency as a cross-check,
not a substitute for a meter. AUX names are deliberately generic.

- [ ] Confirm exact connector fit, keying, latch clearance, seating, mating
  retention, PCB edge clearance and enclosure access with stock cables.
- [ ] With power off, map the complete printer-to-board-to-AMS cable chain,
  including adapters. Photograph the mating face and molded pin-1 reference;
  record continuity at the actual PCB pads.
- [ ] Verify all six J1 contacts connect directly to the same-numbered J2
  contacts, with no cross-shorts. Confirm this remains true with the reader
  branch fuse removed and the MCU unpowered.
- [ ] Identify ground and supply using a qualified fixture before connecting
  the reader branch. Confirm voltage polarity and RS+/RS- against the actual
  installation; do not rely on A/B naming alone.
- [ ] Keep **R40, R41, R42 and R43 unpopulated** until the mapping is qualified.
  Record the qualification before fitting the four branch links. These links
  do not interrupt the six pass-through conductors.

## 2. Local power and fault behavior

[power-design.md](power-design.md) defines an initial **0.3 A local input
allowance at nominal 24 V**, with 0.8 A allocated on 3V3 and a shared 5 V budget.
These are design allocations, not current granted by a Bambu port. The 0.5 A
branch fuse is not an electronic current limiter.

- [ ] Establish accessory current available at the selected printer port after
  its existing AMS/load allocation. Approve the measured reader load against
  that allowance, including startup and RF bursts.
- [ ] On a current-limited bench supply, verify startup, 5V_LOCAL/3V3 regulation,
  ripple and rising/falling UVLO. Include low-voltage startup and repeated
  brownout recovery. Keep printer power disconnected during bench injection.
- [ ] Measure idle, NFC scan, full display, Wi-Fi burst, buzzer and combined
  loads. Record local input current and all hot-component temperatures in the
  intended enclosure/ambient.
- [ ] Capture input attachment/removal and representative cable-induced
  overshoot. Check actual peaks and pulse energy against regulator, capacitors,
  diode, TVS, resistor and fuse limits.
- [ ] Test reverse polarity and a local branch short using an isolated,
  current-limited fixture. Check that branch protection operates as intended
  and that all pass-through conductors remain continuous. Do not use a printer
  as the source for deliberate fault tests.
- [ ] Define and qualify the intended transient envelope. No sustained
  overvoltage or system-level ESD claim follows from component ratings alone.

## 3. Pass-through current and receive-only loading

**5 A is the pass-through design target, pending thermal and voltage-drop
testing. It is not a board rating or a permitted printer-port draw.**

- [ ] Use a separate load fixture to increase pass-through current to the
  intended limit, up to the 5 A target. Include local branch load; measure both
  supply and return paths, connector/contact temperatures, copper/via hot
  spots, and end-to-end voltage drop to thermal equilibrium.
- [ ] Record cable gauge, length, contact resistance, assembly quality and
  ambient. Establish the allowed continuous current from those results and
  the actual mating hardware; reduce the target if required.
- [ ] Confirm U4 pin 3 DE, pin 4 D and pin 2 /RE are grounded, with no MCU TX or
  direction-control route. Check absence of added termination or bias loads.
- [ ] Compare bus waveforms with the branch absent, present, powered and
  unpowered. Verify correct polarity, fail-safe idle behavior, and acceptable
  tap loading. Check reader rails for unintended bus back-powering.

## 4. USB service

Apply all four states in [usb-service.md](usb-service.md):

- [ ] Board off, USB absent: no powered rails or active data path.
- [ ] Board off, USB present: MCU remains off; record board-rail voltages and
  USB current to exclude unintended supply injection.
- [ ] Board on, host VBUS absent: U5 disabled and connector data disconnected
  from the MCU pull-up.
- [ ] Board on, USB present: reliable enumeration, data and ROM flashing in both
  cable orientations; USB supplies no board operating power.
- [ ] Repeat power-up/down with USB already connected, boot/reset recovery,
  cable attachment/removal and an unpowered host. Verify full-speed signal
  quality before freezing R30/R31 values.

## 5. Firmware, bus and NFC coexistence

These tests depend on the **future firmware target** described in
[diagnostics.md](diagnostics.md); none has been run for this hardware change.

- [ ] Replay independently checked 8E1 traffic at 1,228,800 baud, including
  short frames, long frames above 255 bytes and 1,069-byte frames. Verify CRC8,
  CRC16, 16-bit lengths and exact byte/frame counts against the source.
- [ ] Exercise malformed headers, CRC failures, truncated and oversized frames,
  unknown commands and both polarities. Verify bounded memory use, recovery and
  truthful error/overrun counters; no bus transmission is possible.
- [ ] Stress reception while NFC polling blocks for 80 ms, Wi-Fi is active,
  display/buzzer/encoder are used, and an HTTP or USB client stalls for seconds.
  UART service must continue. Account for every deliberate capture overwrite
  separately from acquisition loss.
- [ ] Verify the 32 KiB raw snapshot bound, export metadata and loss indicators.
  Confirm no continuous raw flash writes and no automatic upload.
- [ ] After electrical qualification, compare direct-cable and interposer
  operation during actual printer boot, idle, RFID scans, loads, unloads and
  repeated multicolor changes. Preserve all six conductors, including AUX.
- [ ] Repeat applicable tests on the intended **H2D/AMS configuration** and each
  supported firmware version. Published X2D + AMS 2 Pro results do not qualify
  H2D compatibility or guarantee full printer-state visibility.

## Release record

Document each result and residual limitation before manufacturing release.
Leave unperformed gates open. Keep the derived connector map, the local power
allowance, the pass-through current rating and model/firmware compatibility
separate: evidence for one does not establish the others.

[molex]: https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/430/43045/430450600_sd.pdf
[bench]: https://github.com/heavydms/bambu-bus-reference/blob/main/README.md
