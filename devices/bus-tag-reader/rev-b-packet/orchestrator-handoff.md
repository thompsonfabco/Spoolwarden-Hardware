# Rev B orchestrator handoff

## Current scope

The owner reported that the updated packet omitted the ZIP containing the
board design. The correction supplies actual Rev B schematic/PCB sources,
editable guard/retainer CAD, their dependencies, review exports and a complete
hardware ZIP. It preserves the separate bus-reader device and leaves the
original USB reader unchanged. The older Rev A board is historical material,
not the implementation inside the new ZIP.

Start with [the hardware file guide](board-design/README.md), then
[`kicad-rev-b/README.md`](../kicad-rev-b/README.md). The native project is
`devices/bus-tag-reader/kicad-rev-b/bus-tag-reader-rev-b.kicad_pro`.
The downloadable archive is `bus-tag-reader-rev-b-hardware.zip`; the similarly
named `bus-tag-reader-rev-b-packet.zip` is documentation only.

## Two mandatory execution rules

1. **All testing requiring user participation belongs at the end of the entire
   authorized implementation scope and all available AI verification.** Keep
   physical tests `USER_FINAL / NOT_RUN / QUEUED_FOR_FINAL` until performed.
   Missing measurements are qualification/release conditions; use explicit
   candidate dimensions for available CAD work instead of stopping for an
   early user measurement round. Firmware-dependent final tests also require
   their separate firmware implementation to be ready.
2. **The implementing orchestrator must maintain the implementation ledger at
   `C:\coding\ledgers\spoolwarden-bus-tag-reader-implementation-ledger.md`.**
   Read and reconcile the existing ledger before resuming; keep a single
   writer, stable task IDs, dependencies, actual evidence, blockers and next
   executable actions. Never treat a planned test as a completed one.

## Plan and ledger locations

Canonical plan root:

`C:\CODING\.claude\scratch\plans\spoolwarden-bus-tag-reader-rev-b\`

Canonical entry plan:

`C:\CODING\.claude\scratch\plans\spoolwarden-bus-tag-reader-rev-b\README.md`

Canonical ledger:

`C:\coding\ledgers\spoolwarden-bus-tag-reader-implementation-ledger.md`

No confirmed Windows drive/mount was accessible while this packet was created.
The included plan and [ledger](spoolwarden-bus-tag-reader-implementation-ledger.md)
are **transferable, unsynchronized checkpoints**. No save to those Windows
locations is claimed. On a Windows-capable handoff, inspect existing files
before transferring/reconciling these copies. Do not overwrite newer records.

## Evidence and remaining work

| Area | Authoritative record / boundary |
|---|---|
| Circuit | `electrical.json`, actual schematic, exported XML and independent netlist check |
| PCB | Native PCB, placement assumptions, DRC/parity report and board-contract check |
| Digital source identity | `board-design/reports/cad-status.json` input SHA-256 values; ZIP `SHA256SUMS.json` |
| Mechanical model | `board-design/mechanical/parameters.json`, editable source and `cad-checks.json`; candidate values only |
| Physical qualification | E1–E13 and M1–M11 in the implementation plan; all NOT_RUN |
| Firmware | Dedicated bus-reader target still separate; no build/capture claim in this correction |
| Publishing | Existing `design/bus-tag-reader` branch and draft PR #1; no merge or fabrication order |

The custom carrier is 89 × 52 mm with the standard six holes. A stock
protoboard interpretation was not separately confirmed. Do not silently
change to that alternate layout or claim the S3 is interchangeable. Socket
and cable identities, real USB face/height, first make/last break and force/
wear tolerances remain unmeasured. The guard has a substantial front height;
no existing enclosure fit is asserted.

The four local taps R40–R43 stay DNP. All six J1/J2 contacts pass through.
U4 is permanently receive-only; U6 CE is tied to VOUT; U7 EN follows the
peripheral rail. MCU and peripheral 3.3 V outputs must remain separate.
The C3 native USB and Bambu connections must be physically exclusive.

## Resume sequence

1. Read the canonical ledger if accessible; reconcile the transferable record,
   current branch/commit, worktree and artifact hashes before editing.
2. Read the actual digital reports. If inputs changed, regenerate affected CAD
   and rerun its checks before relying on previous outputs.
3. Complete any authorized implementation and available AI verification.
   Use the task IDs BTR-B01–BTR-B06; keep unrelated reader files unchanged.
4. Rebuild both documentation and hardware archives after changes. Extract
   the hardware ZIP into a clean folder, verify hashes and resolve its local
   libraries. Confirm that no Rev A project dependency remains.
5. If firmware implementation is subsequently authorized, create its distinct
   target, remove legacy GPIO7/GPIO10 PN532 claims, implement service mode,
   UART error/overrun accounting and BUS-mode export, then run available
   build/logic checks. Do not represent it as already implemented.
6. Once all implementation dependencies are ready, present the single ordered
   [final user test queue](final-user-tests.md), with equipment, exact actions,
   expected evidence and recovery steps. Close release gates only from
   recorded results.
