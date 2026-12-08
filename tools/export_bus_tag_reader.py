#!/usr/bin/env python3
"""Export review drawings from the checked-in Bus Tag Reader CAD with KiCad 10."""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DEVICE = ROOT / "devices/bus-tag-reader"
CAD = DEVICE / "kicad"
IMAGES = DEVICE / "images"


def run(*args):
    subprocess.run(["kicad-cli", *map(str, args)], check=True)


def main():
    IMAGES.mkdir(exist_ok=True)
    run("sch", "export", "pdf", "--output", IMAGES / "bus-tag-reader-schematic.pdf",
        CAD / "bus-tag-reader.kicad_sch")
    views = {
        "pcb-top-copper": ("F.Cu,F.SilkS,Edge.Cuts", []),
        "pcb-bottom-copper": ("B.Cu,Edge.Cuts", []),
        "pcb-assembly": ("F.Fab,Edge.Cuts", ["--black-and-white",
                                             "--crossout-DNP-footprints-on-fab-layers"]),
    }
    for name, (layers, extra) in views.items():
        output = IMAGES / f"{name}.svg"
        run("pcb", "export", "svg", "--mode-single", "--fit-page-to-board",
            "--exclude-drawing-sheet", "--layers", layers, *extra,
            "--output", output, CAD / "bus-tag-reader.kicad_pcb")
        # KiCad's board-area page clips the deliberate module antenna overhang.
        # Expand only the SVG viewport: all plotted CAD geometry and its scale
        # remain unchanged. Bottom copper is shown from the top, without mirror.
        svg = output.read_text()
        svg, count = re.subn(
            r'width="[^"]+mm" height="[^"]+mm" viewBox="[^"]+"',
            'width="104mm" height="79mm" viewBox="-2 -7 104 79"',
            svg, count=1,
        )
        if count != 1:
            raise ValueError(f"Unexpected KiCad SVG viewport in {output}")
        # The default pale-yellow silk is hard to read on a white review page.
        svg = svg.replace("#F2EDA1", "#52525B")
        output.write_text("\n".join(line.rstrip() for line in svg.splitlines()) + "\n")


if __name__ == "__main__":
    main()
