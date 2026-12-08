# Reviewed prototype routing

`bus-tag-reader.ses` is the local Specctra session used for the rev A prototype.
It adds general signal routing to the deliberately placed board and its locked bus and regulator paths.
The authoritative editable result is `../bus-tag-reader.kicad_pcb`.

## Rebuild the checked-in board

From the repository root, with KiCad 10 and its Python bindings installed:

```sh
python tools/generate_bus_tag_reader.py
/usr/bin/python3 tools/generate_bus_tag_reader_pcb.py
/usr/bin/python3 devices/bus-tag-reader/check_pcb.py --self-test
python devices/bus-tag-reader/check_design.py --self-test
kicad-cli pcb drc --schematic-parity --exit-code-violations devices/bus-tag-reader/kicad/bus-tag-reader.kicad_pcb
```

Use the Python interpreter that provides `pcbnew` on your installation. The PCB generator defaults to
this session and requires no autorouter to rebuild it. A session is tied to its component placement,
pad identities and net names; after circuit or placement changes, re-evaluate and replace the routing.

To prepare an **unrouted candidate** deliberately, run:

```sh
/usr/bin/python3 tools/generate_bus_tag_reader_pcb.py --unrouted
```

This replaces the working PCB with placement plus the locked critical routes and exports
`../bus-tag-reader.dsn`. The DSN's project identifier is normalized so it does not contain a checkout path.
Run the default build again to restore the reviewed session.

## Routing tool provenance

General routes were produced with the official
[Freerouting v2.6.0 native CLI](https://github.com/freerouting/freerouting/releases/tag/v2.6.0),
Linux x64 archive `freerouting-cli-2.6.0-linux-x64.tar.gz`.
Its downloaded SHA-256 matched the release checksum:

```text
dafccebde17577c6752e755eaba40504a6b37df03842b57be8b1bc9d17132445
```

The tool ran locally with GUI, API server and analytics disabled. No router binary is vendored here.
The command used these parameters, substituting local executable and workspace paths:

```sh
freerouting-cli \
  -de devices/bus-tag-reader/kicad/bus-tag-reader.dsn+devices/bus-tag-reader/kicad/bus-tag-reader.kicad_pro+devices/bus-tag-reader/kicad/bus-tag-reader.kicad_pcb \
  -do candidate.ses \
  --gui.enabled=false --api_server.enabled=false \
  --usage_and_diagnostic_data.disable_analytics=true \
  --router.max_threads=4 --router.autorouter.max_passes=30 \
  --router.autorouter.ignore_net_classes=BusPower \
  --router.optimizer.improvement_threshold=5 \
  --logging.file.enabled=false
```

The `BusPower` exclusion is intentional: the through-power tracks must retain the reviewed wide
outer-layer geometry. `check_pcb.py` independently checks continuous locked paths at the required
widths. Its neckdown fault injections must fail even when ordinary DRC would permit the thinner track.

`tools/bus_tag_reader_power_routes.py` defines the converter loops before general routing. Independent
final-board review found all 82 segments and 16 vias preserved, including their locks and dimensions.
The final fill uses an In1 ground plane, an In2 3.3 V plane and a local bottom bus-return pour.

Routing and DRC establish CAD connectivity and geometric clearances. They do not establish USB signal
integrity, converter stability, connector fit, electromagnetic compatibility or a measured current rating.
The remaining physical tests are recorded in [validation.md](../../validation.md).
