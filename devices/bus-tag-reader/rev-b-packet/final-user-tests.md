# Final user qualification queue

**Executor: USER_FINAL. Status: NOT_RUN. Phase: QUEUED_FOR_FINAL.**

This is the consolidated queue for the end of the complete authorized
implementation and available AI verification. It is not a request to begin
measurements during CAD work. The detailed case definitions and acceptance
criteria remain E1–E13, M1–M11 and G1–G8 in
[implementation-and-validation.md](implementation-and-validation.md).
No physical test in this queue has passed yet.

The current correction provides hardware files. Dedicated bus-reader
firmware remains separate work; tests requiring it are not executable until
that target and the necessary export/capture behavior exist. Keep those cases
queued with that dependency, rather than substituting the USB reader firmware.

## Equipment and preconditions

Use identified C3/module/socket/header samples and every supported cable
family, an assembled prototype with its guard/retainer, an isolated continuity
fixture, current-limited bench supplies, a DMM, scope/logic analyzer, known
UART source, load equipment and temperature measurement. Exact input ranges,
rail bands, maximum ambient, voltage-drop/temperature limits, forces, wear
cycles and measurement uncertainty must be declared from the chosen parts
before the corresponding test. Candidate CAD values are not measurements.

Keep all four bus branch links R40–R43 absent during initial isolated mapping.
The final interlock procedure tests unpowered contact continuity. Do not use
an attached printer or host as the mapping fixture or simultaneously power
both source paths to test whether the guard works.

## Ordered execution and evidence

| Order | Cases | Action and required record |
|---|---|---|
| 1 | E1–E2, G1/G7 | Identify exact samples; record photographs, module regulator/header/VBUS topology, all six cable contacts and differential polarity. Reconcile candidate connector-body discrepancy and socket/module geometry. Record the supported cable list and permitted BOM/link variant. |
| 2 | M1–M8 | On isolated continuity fixtures, test J1 alone, J2 alone, both, USB first, both Type-C orientations, partial insertion/withdrawal and every intermediate slider state. Record contact make/break versus depth/state, smallest rigid plug sections, tolerances and attempted angles. Each bus plug independently traps BUS; USB independently traps SERVICE. No simultaneous contact event is permitted. |
| 3 | M9–M11 | Exercise module retention, guides, end stops, wear/force cases and all screws/cable/latch sweeps. Include the q = 8 mm neutral assembly/release position: no electrically connected plug may permit movement into release. Record whether lift, tilt, partial seating or disassembly can bypass the barrier. Confirm antenna and enclosure clearances using the actual assembly. |
| 4 | E3–E7 | With declared limits and isolated bench supply, measure both operating modes, rail startup/shutdown and transitions, reverse current, GPIO7 levels, module regulator margin and I²C-domain power-off behavior. Record scope traces and instrumentation settings. |
| 5 | E11–E13 | Exercise declared local-load, through-load, temperature and branch-protection cases. Record voltages, currents, drop, temperatures, ambient, uncertainty and fuse assembly inspection. The 5 A through-current goal is not a rating before this passes. |
| 6 | E8–E10, G6 | After dedicated firmware is built and identified, apply known UART traffic, simultaneous reader/UI/Wi-Fi activity and export/transition cases. Compare raw captures with the reference; record UART/parity/overrun/loss counters. Export before bus removal and confirm documented RAM loss across the power gap. |
| 7 | G1–G8 | Reconcile BOM/links, source and firmware revisions, raw evidence, supported samples/cables and every open result. Release only the assembly variant supported by the evidence. |

## Acceptance and failure recovery

Each case needs its own dated result, operator, sample IDs, setup and raw
evidence. Record measured numbers and units, not just “works.” The exact
electrical and mechanical acceptance criteria are in the implementation plan.
The interlock invariant is `C_USB AND (C_J1 OR C_J2) = false`. Both bus-port
transverse deadbands must stay positive and each blocked-port axial margin
must be at least 1.0 mm after uncertainty and deflection allowances.

If any contact-overlap, reverse feed, unexpected rail rise, excessive heating,
bus driving or unreported capture loss occurs, stop that case, disconnect
energy sources, preserve the traces and mark the corresponding gate open.
Return the failed dimension, circuit or firmware behavior to implementation.
Recheck affected digital evidence and rerun only the relevant physical cases
plus necessary regressions. Never close a gate by editing a status flag alone.

Store results and raw traces under `devices/bus-tag-reader/qualification/rev-b/`
with an index identifying exact hardware, firmware, cable and guard revisions.
The orchestrator updates the canonical implementation ledger and links that
evidence. No release, purchase, merge or order is implied by this checklist.
