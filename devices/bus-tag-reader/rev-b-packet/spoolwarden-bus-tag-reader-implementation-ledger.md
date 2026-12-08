# Spoolwarden Bus Tag Reader - implementation ledger

**Transferable checkpoint. The canonical Windows ledger has not been written.**

- Canonical ledger: `C:\coding\ledgers\spoolwarden-bus-tag-reader-implementation-ledger.md`
- Canonical plan root: `C:\CODING\.claude\scratch\plans\spoolwarden-bus-tag-reader-rev-b\`
- Canonical entry plan: `C:\CODING\.claude\scratch\plans\spoolwarden-bus-tag-reader-rev-b\README.md`
- Actual checkout: `/workspace/scratch/96e6ac3a2804/Spoolwarden-Hardware`
- Branch: `design/bus-tag-reader`
- Starting commit for this correction: `f28bec98fafff8ba80773a1d520be500c1985f18`
- Orchestrator: root; this file has one writer. Workers report changes and evidence.
- Windows access: no Windows drive or confirmed mount is available in this environment. The packet and ledger are transferable, unsynchronized copies.

## Binding scope and execution rules

The owner requested a separate bus-powered RFID reader with two Bambu-compatible passthrough connectors and an RS-485 diagnostic receiver, then required the standard board format, socketed C3/S3 Super Mini and physical USB/Bambu exclusion. The latest correction is that the updated packet omitted the ZIP containing board design files.

The authorized correction is to supply actual Rev B schematic, PCB and editable mechanical design files with a complete hardware ZIP. Do not present the superseded Rev A board as the new design. Keep the original USB reader unchanged. Use the existing 60-reference electrical contract and standard mounting pattern. The selected custom-carrier interpretation remains explicit; the owner has not separately confirmed a literal stock-protoboard build.

**All user-required testing belongs at the end of the entire authorized implementation scope and available AI verification.** Cases needing physical parts, measurements, wiring or user observations are `USER_FINAL`, `NOT_RUN`, `QUEUED_FOR_FINAL`. Work continues on documented candidate dimensions; missing physical measurements are qualification/release conditions, not requests for an early user test round. Never mark unperformed tests passed.

**The implementing orchestrator must maintain the canonical ledger above.** On resumption, verify actual Windows access, read any existing canonical ledger and reconcile it with the checkout before editing. If it remains inaccessible, continue the explicitly temporary transferable checkpoint. Do not create a Linux directory that merely resembles a Windows path or claim a canonical save.

## Task ledger

| ID | Outcome / owner | Execution dependencies | Status | AI evidence / final cases |
|---|---|---|---|---|
| BTR-B01 | New schematic and circuit export; revb_schematic | Existing electrical contract | DONE | Exported netlist parity and ERC; USER_FINAL electrical cases later |
| BTR-B02 | Standard-size routed PCB; revb_pcb | BTR-B01 net/UUID manifest; placement can proceed independently | DONE | DRC, schematic parity, board geometry/current-path checks; physical fit/thermal cases later |
| BTR-B03 | Editable captive guard and module retainer; revb_guard | Existing mechanical contract and candidate PCB port coordinates | DONE | CAD generation and collision/access review; first-contact/last-break qualification later |
| BTR-B04 | Complete source/review/manufacturing-candidate ZIP; root | BTR-B01 through BTR-B03 outputs | DONE | Archive member/dependency checks, CRC, hashes, independent extraction/opening |
| BTR-B05 | Reconciled packet, evidence and handoff; root | Actual BTR-B01 through BTR-B04 results | DONE | Consistent status, final-only user testing, current links and required paths |
| BTR-B06 | Publish updated branch/PR and verify CI; root | BTR-B04/B05 and available AI checks | READY_FOR_PUBLISH | Git tree parity, CI results; no merge or fabrication order |

## Preserved contracts

The standard carrier is 89 x 52 mm, with six exact mounting holes, 1.6 mm target thickness and a two-layer/2 oz target. U1 is a power-right C3 Super Mini on two 1x8 sockets. J1 and J2 pass all six contacts directly through. The local branch taps R40-R43 remain DNP until qualified. U4 is receive-only, with /RE, DE and D grounded. U6 CE connects to VOUT; U7 separates `3V3_MCU` and `3V3_PERIPH`, with EN on the peripheral rail. GPIO7 is the bus-presence input, not PN532 IRQ. USB service and bus connection are mechanically exclusive. RAM-only captures do not survive the bus-to-USB power transition.

## Evidence boundary and assumptions

The earlier packet's JSON/BOM checks and 840 repository tests passed, and its 34-page PDF was reviewed. Those were document/regression checks. This correction adds actual Rev B CAD and must record its own results.

Native USB face position, installed socket/module heights, exact cable envelopes, first make/last break, insertion forces, wear and thermal performance are unmeasured. Candidate CAD dimensions must remain distinguishable from measurements. CAD existence and successful digital checks do not establish cable compatibility, current rating, physical exclusion or a fabrication release. Dedicated device firmware is outside this hardware-file correction and remains separately identified work.

## Final user test queue

All applicable electrical cases E1-E13 and mechanical cases M1-M11 in `implementation-and-validation.md` remain `USER_FINAL / NOT_RUN / QUEUED_FOR_FINAL`. Consolidate them into one ordered checklist after hardware-file implementation and AI verification. Cases requiring a dedicated firmware target remain blocked by that separately identified dependency; do not ask the owner to perform an impossible test. Qualification is required before connecting a prototype to a printer or USB host in a potentially conflicting state.

## Dated history

- 2026-12-08: Owner identified that the delivered ZIP contained planning documents but omitted the board/schematic package. Confirmed that only Rev A CAD existed; started actual Rev B CAD generation and a complete hardware bundle. Windows destination access was checked and is unavailable. Assigned schematic, PCB and guard work to separate workers; root owns integration, packaging and this ledger.

- 2026-12-08: Actual six-sheet schematic and independent exported-netlist check passed, including five representative rejected mutations. ERC has zero unexcluded errors/warnings and one exact manufacturer-directed U6 ST-to-GND exception. No global rule suppression.
- 2026-12-08: Guard/retainer source, four part STEP/STL pairs, assembly STEP and views completed. Four valid single solids, nominal motion/capture checks, STEP round trips and STL integrity passed. Input hashes are recorded. Candidate fixture is 92 x 63 mm; physical qualification remains unperformed.
- 2026-12-08: Repository regression suite passed (840 tests); generic owner-data scan found zero findings. Original USB reader and retained Rev A native CAD paths are unchanged. Packet PDF regenerated and reviewed (38 pages, no out-of-margin text). Final PCB review is resolving feedback-route load attachments and local converter return continuity before export.

- 2026-12-08: Final native PCB passed KiCad 10.0.8 DRC/parity with zero violations, zero unconnected items and zero schematic mismatches. Independent board/pin/outline/hole/antenna/path checks and both neckdown probes passed. Both feedback load attachments and local converter/U7 ground returns were reviewed and corrected in reproducible generator code. Reviewed board SHA-256: `3eadfac6dc6a8fc2a725ed15d4d21eb60c592333113dc068d31cb3419d1eb00e`.
- 2026-12-08: Final CAD exports completed. Six DNP references are absent from paste-layer Gerbers and placement outputs; native copper retains their pads. The current CAD status records 23 native/project/contract input hashes. All physical flags remain false/unmeasured.

- 2026-12-08: Complete hardware ZIP was independently extracted into a fresh folder with no Rev A project or original USB device. All member hashes and CRC passed. The native project passed circuit/board checks and ERC/DRC; both source generators then rebuilt it using only packaged dependencies, and all checks passed again. All 504 track segments and 71 vias match in net, geometry, width/diameter and drills. KiCad object IDs can change, so byte-identical board regeneration is not claimed. Evidence: `board-design/reports/bundle-smoke-test.json`.
- 2026-12-08: Final independent electrical/layout review passed and is bound to the actual PCB hash in `board-design/reports/engineering-review.md`. The archive verifier is now a CI step; it rejects missing or stale native CAD, dependencies, source hashes or ZIP contents.

## Publication checkpoint and next executable actions

This copy is the pre-publication checkpoint packaged with the design. Task BTR-B06 is ready; its live publication/CI result belongs to the current branch and draft PR checks rather than an invented future commit hash in this archive. On resumption, inspect those live records before repeating work.

1. Publish the reviewed source tree and complete hardware ZIP to `design/bus-tag-reader`, starting from the verified remote lease `f28bec98fafff8ba80773a1d520be500c1985f18`.
2. Update draft PR #1 with direct hardware/project links and the exact digital/physical qualification boundary; verify push and pull-request CI. Do not merge or order fabrication.
3. Keep the final user queue consolidated. No physical test is recorded as passed, and firmware-dependent cases remain queued behind the separately identified dedicated firmware implementation.
4. Reconcile this checkpoint with the canonical Windows ledger when that destination becomes accessible; the current packet does not claim that save.
