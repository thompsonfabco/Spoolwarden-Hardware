# Rev B routing source

The editable board is generated from the actual exported six-sheet KiCad
schematic. `components.json` supplies stable references/UUIDs; its electrical
pin assignments are checked against the exported schematic before any copper
is generated. `board-rules.json` is an independent Rev B rules input.

## Rebuild

From the supplied repository root, with KiCad 10.0.8 and its system Python:

```sh
/usr/bin/python3 tools/generate_bus_tag_reader_revb.py
/usr/bin/python3 tools/generate_bus_tag_reader_revb_pcb.py
```

The default PCB build replays the included `.ses` routing session, applies
`finish_routing()`'s reviewed final connections, then refills both ground
planes. The final connections move the U3 load from its sense trace to the
C11 output bank and join U7 ground to the main plane with two 0.6/0.3 mm vias
and a 1.3 mm long, 0.4 mm wide back-layer bridge. The exact session attachment
point is checked before editing; a different session requires a fresh review
of that final connection. Use the generator to reproduce the complete PCB. To make a fresh autorouter input instead, use:

```sh
/usr/bin/python3 tools/generate_bus_tag_reader_revb_pcb.py --unrouted
```

Manual copper in `tools/bus_tag_reader_revb_power_routes.py` closes both
converter input loops, bootstrap connections, switch/inductor connections,
output capacitor paths and feedback sense branches. The PCB generator adds
locked 1.5 mm B.Cu power and return through paths between the same-numbered
J1/J2 pins; the local fused branch does not interrupt either through path.

`tools/bus_tag_reader_revb_routing.py` conditions only the autorouter working
model. It inserts conservative 0.5 mm edge barriers because the native DSN
export does not preserve the KiCad edge-clearance rule. It replaces the two
narrow feedback sense branches with temporary obstacles and removes their
already connected sense pins from the router worklist. This prevents new
loads from attaching to a feedback trace. The actual PCB retains the original
locked copper and complete net assignments; SES contains only newly routed
copper. `routing-input-constraints.json` records every protected segment. Final
KiCad DRC and schematic parity are checked on the complete physical board.

General routing uses the local native Freerouting 2.6.0 CLI. The offline
wrapper denies all socket creation and network operations with an inherited
Linux seccomp filter, checks that IPv4/IPv6/Unix socket attempts fail, closes
non-stdio file descriptors, and removes proxy environment variables before
starting the program. It requires Linux and libseccomp. It fails closed if
the filter cannot be installed. A typical command is:

```sh
python3 tools/run_bus_tag_reader_revb_offline_router.py /path/to/freerouting-cli \
  --profile.allow_telemetry=false --profile.allow_contact=false \
  --usage_and_diagnostic_data.disable_analytics=true \
  -de devices/bus-tag-reader/kicad-rev-b/bus-tag-reader-rev-b.dsn \
  -do devices/bus-tag-reader/kicad-rev-b/routing/bus-tag-reader-rev-b.ses \
  -mp 80 -mt 4 --router.optimizer.enabled=false
```

## Geometry and qualification

The 89 x 52 mm carrier retains six standard mounting holes. Each mounting
exclusion is a true annulus on both outer layers: a circumscribed 72-sided
outer boundary covers the required 3.5 mm (M3) or 2.5 mm (M2) radius; a small
inner cutout admits only the non-plated drill object. The inner cutout remains
inside the normal drill-to-copper clearance. Tracks, vias, pads and filled
copper are all forbidden in the annulus. The module antenna rule area is
retained on both copper layers.

Only edge-exterior front silkscreen is removed from project-local copies of
the standard Molex header footprint and shared C3 socket footprint. Electrical
pads, drills, body drawings, courtyards, antenna keepout and 3D model references
are preserved. This keeps footprint comparisons valid without hiding DRC
issues or changing the selected manufacturer part.

The native USB face, module/socket stack height and cable/guard contact geometry
remain unmeasured. The board uses the explicit candidate coordinates recorded
in `../placement-assumptions.json`. The 5 A through-current target and physical
USB interlock are not certified by CAD or DRC; release requires the packet's
physical qualification steps.

## Recorded verification

The complete generated board passed KiCad 10.0.8 with **zero DRC violations,
zero unconnected items, and zero schematic-parity issues**. The independent
board-contract checker verified all 60 reference/pin maps and DNP flags,
89 x 52 mm outline, six mounting holes and both-layer exclusions, 1.6 mm /
2 oz targets, antenna restriction, and locked 1.5 mm through-power/return
paths. Its mutation probes rejected a required path neckdown on each trunk.
The final exporter regenerates its own reports in the packet's board-design
reports folder; those reports and hashes define the exported snapshot.

`freerouting-offline.log` is the raw routing working-model log. It records
11 pre-existing model warnings: the native DSN header-peg geometry includes
hole clearance before the router adds its own clearance, and the temporary
sense barriers deliberately overlap fixed output-node copper. These are
not PCB rule exclusions. The complete physical PCB is checked separately
with all normal KiCad rules active and no board DRC waivers. The raw session
is an intermediate routing asset; the final generator applies the reviewed
load-attachment and ground-bridge corrections described above.
