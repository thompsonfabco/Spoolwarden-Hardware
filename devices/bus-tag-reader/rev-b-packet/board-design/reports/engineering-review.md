# Rev B targeted electrical and layout review

Reviewed 8 December 2026. This is an independent, read-only review of the actual routed Rev B board, its physical pad connections, and the final corrections to the converter sense paths and ground returns. It supplements the automated checks; it does not establish physical qualification or fabrication release.

## Reviewed source and result

Source: `devices/bus-tag-reader/kicad-rev-b/bus-tag-reader-rev-b.kicad_pcb`

PCB SHA-256:

```text
3eadfac6dc6a8fc2a725ed15d4d21eb60c592333113dc068d31cb3419d1eb00e
```

The reviewed board contains 575 track/via objects and 66 footprints, including six mounting holes. No unresolved issue was found within the targeted digital review scope. The final source hash matches `cad-status.json`.

| Review item | Observed result |
| --- | --- |
| Physical component contract | All 60 circuit references match `electrical.json` in physical pad numbers, pad nets, values and DNP flags. There are 54 fitted references and six DNP references: R27, R28 and R40–R43. Pins specified as unconnected retain distinct unconnected nets. |
| U6 package and power path | LM66100DCKR uses the SC-70-6/DCK pin order: 1 VIN = BUS_5V; 2 GND; 3 CE = C3_5V; 4 NC; 5 ST = GND; 6 VOUT = C3_5V. The footprint pitch and pad order agree with that package. C30/C31 are placed at their respective supply sides. |
| U7 rail separation | TCA9517DR has VCCA on 3V3_MCU, VCCB and EN on 3V3_PERIPH, and separate MCU/peripheral SDA/SCL nets. C32/C33 serve the corresponding supply domains. The final U7 ground repair described below is present. |
| Receive-only diagnostics | U4 pins 2 (/RE), 3 (DE) and 4 (D) are hard-connected to GND. Its receiver is powered by 3V3_MCU and reaches GPIO20 through R20. No transmit control, termination or bus-bias network was added. |
| Pass-through and local fuse | J1/J2 raw contacts 1–6 remain direct pass-through connections. Local power branches through DNP R40 into BUS_24V and then F1; F1 is absent from the through path. R41 is the local ground tap, and R42/R43 are the diagnostic bus taps. Both power/return trunks are locked, no-via, 1.5 mm B.Cu paths. |
| Mechanical exclusions | The 89 × 52 mm outline, six standard mounting holes and their copper exclusions remain present. The C3 antenna rule area prohibits copper tracks, vias and pours on both layers; inspected placements do not put numbered pads inside it. |

## Corrections confirmed in final geometry

**U2 feedback and load current.** The unwanted autorouted load attachment near R2 was removed. The four locked 0.25 mm BUS_5V sense segments now run from R2 to C7.1 without that branch. The remaining contact at `(43.525, 41)` is the intended 1.0 mm C7-to-C8 power feed, with a corresponding 1.0 mm connection back to C7.1. It therefore does not force that load current through the narrow sense connection.

**U3 feedback and load current.** None of the five locked 0.2 mm 3V3_PERIPH sense segments has an additional track or via attachment outside the output capacitor pad. The peripheral load route now uses locked 0.5 mm F.Cu segments from `(63.0852, 32.187)` through `(63.8982, 33)` to C11.1 at `(65.825, 33)`. The earlier load connection onto the narrow sense branch has been removed. These final endpoint changes are reproduced by `finish_routing()` in `tools/generate_bus_tag_reader_revb_pcb.py` after session import.

**Converter ground returns.** U2 retains eight grounded thermal through holes with 0.2 mm drills. C3 has an explicit return to U2 PGND and the exposed ground pad. Final filled-polygon inspection places U2's exposed-pad region, C3's return, the existing C6/C7 output stitches and the U3 output-bank stitches in the same main B.Cu GND polygon. The additional locked 0.6 mm C7 ground connection and 0.6/0.3 mm via at `(44.8, 39.9)` are also present. This extra stitch is not itself relied upon as proof of membership in the main back polygon; the existing output stitches provide that verified connection.

**U7 ground continuity.** The previously isolated front ground region containing U7.4 is joined to connected ground by two locked 0.6 mm copper / 0.3 mm drill vias at `(26.9, 6.3)` and `(26.9, 5.0)`, linked by a locked 0.4 mm B.Cu trace. Filled-polygon inspection confirms the path from U7's front region, through this back bridge, into the connected neighboring front region. The source generator includes this repair, and final DRC reports no remaining ground disconnection.

## Check evidence and exception scope

KiCad 10.0.8 reports **0 DRC violations, 0 unconnected items and 0 schematic-parity issues** in `drc.json`; `drc-command.txt` records the successful check. The project has no DRC exclusions or custom blanket rule-severity suppression. `board-contract-check.txt` also records both through-path neckdown mutation probes passing.

Schematic ERC has **0 unexcluded errors and 0 warnings**. Its single documented exclusion is the exact U6.5 ST versus #FLG01.1 GND-flag collision, identified by the two pin UUIDs and sheet paths in `schematic-erc-all.json`. U6 ST retains its open-collector electrical type; no pin-matrix or global severity override masks other errors. Grounding unused ST follows the LM66100 datasheet pin-function instruction (TI SLVSEZ8A, page 3), and the independent netlist checker separately requires U6.5 = GND. See `schematic-netlist-check.txt` for the 60-reference comparison and five rejected circuit mutations.

`paste-dnp-check.json` verifies that the six DNP references have no stencil apertures in the exported paste variant while the native board and copper remain unchanged.

## Physical qualification boundary

All physical cases remain **USER_FINAL / NOT_RUN / QUEUED_FOR_FINAL** under `implementation-and-validation.md`. This review establishes neither a 5 A thermal rating nor measured power integrity, receiver behavior, RF performance, exact module/cable fit or USB-contact exclusion. U6's reverse-current block does not replace the physical Bambu/USB interlock: the socketed module's 5 V header and native USB VBUS share a node. Guard retention, contact sequencing, hot-plug behavior and current/temperature limits require the queued physical qualification. Dedicated device firmware remains a separately identified dependency; firmware-dependent physical cases wait until it is ready.
