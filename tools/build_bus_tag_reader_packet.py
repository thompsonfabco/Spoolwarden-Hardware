"""Build the Rev B review PDF, exact-data illustrations and standalone ZIP.

Requires Python reportlab, pandoc and DejaVu fonts. This is a documentation
builder; it neither generates nor validates manufacturing CAD.
Run from any directory: python tools/build_bus_tag_reader_packet.py
"""

import functools
import html
import json
import math
import re
import subprocess
import zipfile
from pathlib import Path

from reportlab.graphics import renderSVG
from reportlab import rl_config
from reportlab.graphics.shapes import Circle, Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageBreak, PageTemplate, Paragraph,
    Spacer, Table, TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents


ROOT = Path(__file__).resolve().parent.parent
PACKET = ROOT / "devices/bus-tag-reader/rev-b-packet"
PDF = PACKET / "bus-tag-reader-rev-b-packet.pdf"
ZIP = PACKET.parent / "bus-tag-reader-rev-b-packet.zip"
REPO_URL = "https://github.com/thompsonfabco/Spoolwarden-Hardware/blob/design/bus-tag-reader/"
SOURCES = ["README.md", "power-and-interfaces.md", "mechanical.md",
           "implementation-and-validation.md"]
INK = colors.HexColor("#162B3A")
TEAL = colors.HexColor("#007F83")
BLUE = colors.HexColor("#1B5E9A")
LIGHT = colors.HexColor("#EAF4F4")
PALE = colors.HexColor("#F1F5F8")
AMBER = colors.HexColor("#9B5C00")
WIDTH = letter[0] - 88


def normalize(text):
    return (text.replace("\u2014", " - ").replace("\u2013", "-")
            .replace("\u2011", "-").replace("\u00a0", " ")
            .replace("ESP32-C3尺寸图.png", "ESP32-C3 dimension image (vendor PNG)"))


def register_fonts():
    fonts = Path("/usr/share/fonts/truetype/dejavu")
    for name, file in [("Packet", "DejaVuSans.ttf"),
                       ("PacketBold", "DejaVuSans-Bold.ttf"),
                       ("PacketItalic", "DejaVuSans-Oblique.ttf"),
                       ("PacketMono", "DejaVuSansMono.ttf")]:
        if not (fonts / file).exists():
            raise SystemExit(f"Missing DejaVu font: {fonts / file}")
        pdfmetrics.registerFont(TTFont(name, str(fonts / file)))
    pdfmetrics.registerFontFamily("Packet", normal="Packet", bold="PacketBold",
                                  italic="PacketItalic", boldItalic="PacketBold")
    pdfmetrics.registerFontFamily("PacketMono", normal="PacketMono", bold="PacketMono",
                                  italic="PacketMono", boldItalic="PacketMono")


def label(d, x, y, text, size=15, color=INK, bold=False, anchor="start"):
    d.add(String(x, y, normalize(text), fontName="PacketBold" if bold else "Packet",
                 fontSize=size, fillColor=color, textAnchor=anchor))


def rect(d, x, y, w, h, fill=PALE, stroke=INK, radius=7):
    d.add(Rect(x, y, w, h, rx=radius, ry=radius, fillColor=fill,
               strokeColor=stroke, strokeWidth=1.3))


def arrow(d, points, color=INK, width=2):
    for a, b in zip(points, points[1:]):
        d.add(Line(*a, *b, strokeColor=color, strokeWidth=width))
    a, b = points[-2:]
    angle = math.atan2(b[1] - a[1], b[0] - a[0])
    length, spread = 8, 0.48
    verts = [*b, b[0] - length * math.cos(angle - spread),
             b[1] - length * math.sin(angle - spread),
             b[0] - length * math.cos(angle + spread),
             b[1] - length * math.sin(angle + spread)]
    d.add(Polygon(verts, fillColor=color, strokeColor=color))


def box(d, x, y, w, h, lines, color=TEAL, fill=LIGHT, size=15):
    rect(d, x, y, w, h, fill, color)
    lead = size + 6
    for i, line in enumerate(lines):
        label(d, x + w / 2, y + h / 2 + (len(lines) - 1) * lead / 2 - 5 - i * lead,
              line, size, color, i == 0, "middle")


def layout_drawing():
    data = json.loads((PACKET / "mechanical.json").read_text())
    d = Drawing(950, 850)
    d.add(Rect(0, 0, 950, 850, fillColor=colors.white, strokeColor=None))
    label(d, 30, 817, "STANDARD CARRIER + CAPTIVE PORT INTERLOCK", 23, bold=True)
    label(d, 30, 790, "Engineering concept. Exact outline and holes; port depth and fixture dimensions remain unqualified.", 14)
    ox, top, scale = 70, 672, 7
    w, h = data["board"]["width"] * scale, data["board"]["height"] * scale
    rect(d, ox, top - h, w, h, colors.white, TEAL, 0)
    d.add(Line(ox, top + 69, ox + w, top + 69, strokeColor=INK))
    for x in [ox, ox + w]:
        d.add(Line(x, top + 60, x, top + 78, strokeColor=INK))
    label(d, ox + w / 2, top + 80, "89.00 mm", 15, bold=True, anchor="middle")
    d.add(Line(ox - 27, top, ox - 27, top - h, strokeColor=INK))
    for y in [top, top - h]:
        d.add(Line(ox - 35, y, ox - 19, y, strokeColor=INK))
    label(d, 9, top - h / 2 + 8, "52", 16, bold=True)
    label(d, 6, top - h / 2 - 13, "mm", 12)
    ports = [(p["id"], p["axis_x_candidate"]) for p in data["bus_connectors"]["ports"]]
    ports.insert(1, ("USB", data["controller"]["usb_axis_x_candidate"]))
    for name, axis in ports:
        x = ox + axis * scale
        d.add(Line(x, top + 8, x, top + 43, strokeColor=BLUE, strokeWidth=1.7))
        rect(d, x - 18, top - 7, 36, 14, LIGHT, BLUE, 1)
        label(d, x, top + 48, f"{name}  X={axis:g}", 14, BLUE, True, "middle")
    for hole in data["board"]["mounting_holes"]:
        x, y = ox + hole["x"] * scale, top - hole["y"] * scale
        reserve = hole.get("copper_keepout_radius", 3.5 if hole["type"] == "M3" else 2.5)
        d.add(Circle(x, y, reserve * scale, fillColor=PALE, strokeColor=TEAL,
                     strokeWidth=1, strokeDashArray=[3, 3]))
        d.add(Circle(x, y, hole["drill"] / 2 * scale, fillColor=colors.white,
                     strokeColor=INK, strokeWidth=1.4))
        dx = 30 if hole["x"] < 44 else -30
        label(d, x + dx, y - 4, hole["id"], 12, anchor="start" if dx > 0 else "end")
    label(d, ox + w / 2, 568, "CUSTOM 89 x 52 mm PCB", 23, TEAL, True, "middle")
    for i, line in enumerate([
        "Six standard mounting holes and copper exclusions",
        "Socketed C3: 2 x 1x8 strips; 15.24 mm row spacing",
        "Target: 1.6 mm board, 2 layers, 2 oz outer copper",
        "Actual component placement and routing: see the native Rev B PCB",
        "Native USB face Y/Z and installed stack height: unmeasured",
    ]):
        label(d, ox + w / 2, 529 - i * 30, line, 13.5, anchor="middle")
    label(d, ox + w / 2, 337, "Top view - dimensions in mm; port markers indicate axes only", 12, anchor="middle")
    label(d, 720, 667, "HOLE CENTRES", 16, TEAL, True)
    for x, title in [(720, "ID"), (755, "X"), (825, "Y"), (895, "Drill")]:
        label(d, x, 642, title, 12, bold=True)
    for i, hole in enumerate(data["board"]["mounting_holes"]):
        y = 614 - i * 27
        label(d, 720, y, hole["id"], 13)
        label(d, 755, y, f'{hole["x"]:.3f}', 13)
        label(d, 825, y, f'{hole["y"]:.2f}', 13)
        label(d, 895, y, f'{hole["drill"]:.1f}', 13)
    for i, line in enumerate(["Keepout radii:", "M3: 3.5 mm", "M2: 2.5 mm", "All copper excluded", "on both layers."]):
        label(d, 720, 420 - i * 22, line, 13, bold=i == 0)
    for x, state, available in [(30, "BUS", [True, False, True]),
                                (485, "SERVICE", [False, True, False])]:
        rect(d, x, 72, 435, 205, colors.white, TEAL)
        label(d, x + 18, 248, state, 21, TEAL, True)
        for j, (name, opened) in enumerate(zip(["J1", "USB", "J2"], available)):
            bx = x + 25 + j * 135
            rect(d, bx, 155, 115, 59, LIGHT if opened else INK, TEAL if opened else INK)
            label(d, bx + 57.5, 190, name, 15, TEAL if opened else colors.white, True, "middle")
            label(d, bx + 57.5, 169, "OPEN" if opened else "BLOCKED", 11,
                  TEAL if opened else colors.white, anchor="middle")
        lines = ["Either bus plug alone traps this state.", "USB cannot reach first electrical contact."] if state == "BUS" else ["An inserted USB plug traps this state.", "Neither bus plug can reach first contact."]
        for i, line in enumerate(lines):
            label(d, x + 18, 127 - i * 24, line, 13)
    label(d, 30, 41, "State views are functional illustrations, not guard CAD. Captive vertical slider + fixed tunnels + module retainer required.", 12)
    label(d, 30, 21, "Candidate travel: 16 mm. First-contact / last-break measurements, tolerance analysis and physical tests are pending.", 12, AMBER)
    return d


def power_drawing():
    d = Drawing(950, 690)
    d.add(Rect(0, 0, 950, 690, fillColor=colors.white, strokeColor=None))
    label(d, 30, 655, "FOUR RAILS, TWO EXCLUSIVE OPERATING MODES", 23, bold=True)
    label(d, 30, 627, "BUS supplies the whole reader. Native USB SERVICE supplies only the controller domain.", 15)
    box(d, 35, 530, 220, 58, ["24 V tap candidate", "R40/R41 initially DNP"], size=14)
    box(d, 305, 530, 300, 58, ["F1 / D1 / D2 / R1 + U2", "Protected branch to BUS_5V"], size=15)
    arrow(d, [(255, 559), (305, 559)])
    box(d, 740, 530, 175, 58, ["BUS_5V loads", "Buzzer + detector"], size=13)
    arrow(d, [(605, 559), (740, 559)])
    arrow(d, [(455, 530), (455, 497), (255, 497), (255, 470)])
    arrow(d, [(455, 497), (697, 497), (697, 470)])
    box(d, 135, 405, 240, 65, ["U6: LM66100", "VIN = BUS_5V; CE = VOUT"], size=14)
    box(d, 575, 405, 245, 65, ["U3: AP63203", "Independent 3V3_PERIPH"], size=14)
    box(d, 235, 295, 255, 65, ["C3_5V / USB VBUS", "U1 module 5 V header"], size=15)
    arrow(d, [(255, 405), (255, 380), (362, 380), (362, 360)])
    label(d, 32, 382, "Blocks USB -> BUS_5V", 12, AMBER)
    box(d, 30, 295, 165, 65, ["Native USB", "SERVICE only"], BLUE, PALE, 14)
    arrow(d, [(195, 328), (235, 328)], BLUE)
    arrow(d, [(235, 328), (195, 328)], BLUE)
    box(d, 235, 200, 255, 65, ["U1 onboard regulator", "3V3_MCU"], size=15)
    arrow(d, [(362, 295), (362, 265)])
    box(d, 575, 295, 280, 65, ["3V3_PERIPH loads", "PN532 + OLED + I2C B side"], size=14)
    arrow(d, [(697, 405), (697, 360)])
    box(d, 35, 75, 310, 80, ["3V3_MCU loads", "C3 + THVD1450 + encoder", "I2C A side + presence pullup"], size=14)
    arrow(d, [(362, 200), (362, 176), (190, 176), (190, 155)])
    box(d, 505, 105, 350, 80, ["U7: TCA9517 I2C buffer", "A = MCU; B / EN = PERIPH", "Powered-off isolation required"], size=14)
    arrow(d, [(490, 232), (520, 232), (520, 185)])
    arrow(d, [(715, 295), (715, 185)])
    label(d, 730, 245, "Never join the", 14, AMBER, True)
    label(d, 730, 224, "3.3 V outputs", 14, AMBER, True)
    label(d, 30, 43, "The module's common header-5V / VBUS net still exposes an attached host to bus power.", 15, AMBER, True)
    label(d, 30, 19, "The captive mechanical interlock must prevent concurrent USB and Bambu contact. It has not yet been physically qualified.", 13)
    return d


def inline(nodes):
    out = []
    for node in nodes:
        kind, value = node["t"], node.get("c")
        if kind == "Str":
            out.append(html.escape(normalize(value)))
        elif kind in ("Space", "SoftBreak"):
            out.append(" ")
        elif kind == "LineBreak":
            out.append("<br/>")
        elif kind in ("Strong", "Emph"):
            tag = "b" if kind == "Strong" else "i"
            out.append(f"<{tag}>{inline(value)}</{tag}>")
        elif kind == "Code":
            out.append('<font name="PacketMono" size="8.6">' + html.escape(normalize(value[1])) + "</font>")
        elif kind == "Link":
            target = value[2][0]
            if not target.startswith(("https://", "http://", "mailto:")):
                target = REPO_URL + "devices/bus-tag-reader/rev-b-packet/" + target
            out.append(f'<link href="{html.escape(target, quote=True)}" color="#1B5E9A">{inline(value[1])}</link>')
        elif kind == "Quoted":
            out.append('"' + inline(value[1]) + '"')
        elif kind == "Math":
            out.append(html.escape(normalize(value[1])))
        elif kind == "Image":
            out.append(inline(value[1]))
        elif kind == "Strikeout":
            out.append("<strike>" + inline(value) + "</strike>")
        elif kind == "Superscript":
            out.append("<super>" + inline(value) + "</super>")
        elif kind == "Subscript":
            out.append("<sub>" + inline(value) + "</sub>")
        else:
            raise ValueError(f"Unsupported Pandoc inline: {kind}")
    return "".join(out)


def styles():
    s = getSampleStyleSheet()
    s.add(ParagraphStyle("PacketBody", fontName="Packet", fontSize=9.5, leading=14,
                         textColor=INK, spaceAfter=7, splitLongWords=True,
                         allowWidows=0, allowOrphans=0))
    for n, size, lead in [(1, 22, 27), (2, 14, 18), (3, 11, 15), (4, 10, 14)]:
        s.add(ParagraphStyle(f"PacketH{n}", parent=s["PacketBody"], fontName="PacketBold",
                             fontSize=size, leading=lead, textColor=TEAL,
                             spaceBefore=14 if n > 1 else 0, spaceAfter=9, keepWithNext=True))
    s.add(ParagraphStyle("PacketTable", parent=s["PacketBody"], fontSize=8.2,
                         leading=11.5, spaceAfter=0))
    s.add(ParagraphStyle("PacketCode", parent=s["PacketBody"], fontName="PacketMono",
                         fontSize=8.1, leading=11, backColor=PALE, borderPadding=7,
                         spaceBefore=5, spaceAfter=10))
    s.add(ParagraphStyle("PacketBullet", parent=s["PacketBody"], leftIndent=13,
                         firstLineIndent=-11, spaceAfter=5))
    return s


def plain_cell(blocks):
    parts = []
    for block in blocks:
        if block["t"] in ("Plain", "Para"):
            parts.append(inline(block["c"]))
        else:
            raise ValueError(f"Unsupported table-cell block {block['t']}")
    return "<br/>".join(parts)


def table(block, s):
    c = block["c"]
    rows = list(c[3][1])
    for body in c[4]:
        rows.extend(body[2])
        rows.extend(body[3])
    rows.extend(c[5][1])
    text_rows = [[plain_cell(cell[4]) for cell in row[1]] for row in rows]
    count = len(text_rows[0])
    weights = []
    for col in range(count):
        values = [len(re.sub("<[^>]+>", "", row[col])) for row in text_rows]
        weights.append(max(9, min(48, max(values) ** .82)))
    widths = [WIDTH * weight / sum(weights) for weight in weights]
    # Keep short electrical net names intact; long paths may still wrap.
    minimums = []
    for col in range(count):
        code = [html.unescape(token) for row in text_rows
                for token in re.findall(r'<font[^>]*>(.*?)</font>', row[col])]
        minimums.append(min(100, max([40] + [pdfmetrics.stringWidth(token, "PacketMono", 8.6) + 14
                                            for token in code])))
    fixed = set()
    for _ in range(count):
        undersized = [i for i in range(count) if i not in fixed and widths[i] < minimums[i]]
        if not undersized:
            break
        for i in undersized:
            widths[i] = minimums[i]
            fixed.add(i)
        free = [i for i in range(count) if i not in fixed]
        if free:
            remaining = WIDTH - sum(widths[i] for i in fixed)
            total = sum(weights[i] for i in free)
            for i in free:
                widths[i] = remaining * weights[i] / total
    paragraphs = [[Paragraph(("<b>" + cell + "</b>") if i == 0 else cell, s["PacketTable"])
                   for cell in row] for i, row in enumerate(text_rows)]
    t = Table(paragraphs, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), LIGHT),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, 0), (-1, 0), .8, TEAL),
        ("LINEBELOW", (0, -1), (-1, -1), .5, colors.HexColor("#CBD5DF")),
    ]))
    return [t, Spacer(1, 10)]


def drawing_for_pdf(d):
    factor = WIDTH / d.width
    d.scale(factor, factor)
    d.width *= factor
    d.height *= factor
    return d


def blocks_to_flowables(blocks, s):
    result = []
    for block in blocks:
        kind, c = block["t"], block.get("c")
        if kind == "Header":
            result.append(Paragraph(inline(c[2]), s[f"PacketH{min(c[0], 4)}"]))
        elif kind in ("Para", "Plain"):
            if len(c) == 1 and c[0]["t"] == "Image":
                name = c[0]["c"][2][0]
                maker = {"layout-and-interlock.svg": layout_drawing,
                         "power-architecture.svg": power_drawing}[name]
                result.extend([Spacer(1, 7), drawing_for_pdf(maker()), Spacer(1, 12)])
            else:
                result.append(Paragraph(inline(c), s["PacketBody"]))
        elif kind == "Table":
            result.extend(table(block, s))
        elif kind in ("BulletList", "OrderedList"):
            items = c if kind == "BulletList" else c[1]
            start = 1 if kind == "BulletList" else c[0][0]
            for index, item in enumerate(items):
                lead = "•" if kind == "BulletList" else f"{start + index}."
                if item and item[0]["t"] in ("Para", "Plain"):
                    result.append(Paragraph(lead + " " + inline(item[0]["c"]), s["PacketBullet"]))
                    result.extend(blocks_to_flowables(item[1:], s))
                else:
                    result.extend(blocks_to_flowables(item, s))
        elif kind == "CodeBlock":
            result.append(Paragraph(html.escape(normalize(c[1])).replace("\n", "<br/>"), s["PacketCode"]))
        elif kind == "BlockQuote":
            result.extend(blocks_to_flowables(c, s))
        elif kind == "HorizontalRule":
            result.append(Spacer(1, 12))
        else:
            raise ValueError(f"Unsupported Pandoc block: {kind}")
    return result


class PacketDocument(BaseDocTemplate):
    def __init__(self, path):
        super().__init__(str(path), pagesize=letter, leftMargin=44, rightMargin=44,
                         topMargin=54, bottomMargin=47, title="Bus Tag Reader - Rev B design packet",
                         author="Spoolwarden Hardware", subject="Socketed C3, standard board and USB/Bambu interlock")
        self.addPageTemplates(PageTemplate(id="packet", frames=[Frame(44, 47, WIDTH, 691,
                                           leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)],
                                           onPage=self.decorate))

    def beforeDocument(self):
        self.heading_count = 0

    def decorate(self, canvas, doc):
        canvas.saveState()
        canvas.setFont("Packet", 8)
        canvas.setFillColor(TEAL)
        canvas.drawString(44, 764, "SPOOLWARDEN HARDWARE / BUS TAG READER")
        canvas.setFillColor(INK)
        canvas.drawRightString(568, 764, "REV B / 8 DEC 2026")
        canvas.setStrokeColor(colors.HexColor("#CBD5DF"))
        canvas.line(44, 754, 568, 754)
        canvas.line(44, 37, 568, 37)
        canvas.setFont("Packet", 7.3)
        canvas.drawString(44, 24, "ENGINEERING CAD - physical qualification and release pending")
        canvas.drawRightString(568, 24, str(doc.page))
        canvas.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name in ("PacketH1", "PacketH2"):
            level = 0 if flowable.style.name == "PacketH1" else 1
            text = flowable.getPlainText()
            key = f"section-{self.heading_count}"
            self.heading_count += 1
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, level=level, closed=False)
            if text != "Contents":
                self.notify("TOCEntry", (level, text, self.page, key))


def build():
    # Plain Flate streams are supported by the repository's PDF content scan.
    # Avoid the additional ASCII85 encoding used by ReportLab's default writer.
    rl_config.useA85 = 0
    register_fonts()
    for filename, maker in [("layout-and-interlock.svg", layout_drawing),
                             ("power-architecture.svg", power_drawing)]:
        svg = renderSVG.drawToString(maker()).replace("font-family: PacketBold", "font-family: DejaVu Sans; font-weight: bold")
        svg = svg.replace("font-family: Packet", "font-family: DejaVu Sans")
        (PACKET / filename).write_text(svg)
    s = styles()
    story = [Spacer(1, 38), Paragraph("BUS TAG READER", ParagraphStyle("Cover", fontName="PacketBold",
              fontSize=34, leading=41, textColor=INK)),
              Spacer(1, 10), Paragraph("Rev B replacement design packet", ParagraphStyle("CoverSubtitle", parent=s["PacketH2"])),
              Paragraph("Standard 89 x 52 mm carrier · socketed ESP32-C3 Super Mini · bus power · receive-only diagnostics", s["PacketBody"]),
              Spacer(1, 20), drawing_for_pdf(power_drawing()), Spacer(1, 18),
              Paragraph("A separate device in Spoolwarden Hardware. The complete hardware ZIP includes the new Rev B KiCad schematic and PCB, editable guard/retainer CAD, libraries, sources and review exports. The original USB reader is unchanged.", s["PacketBody"]),
              Paragraph("Engineering prototype status: actual CAD checks are recorded with source hashes. Real cable/module fit, physical interlock and bench qualification remain pending. Dedicated device firmware remains separate work.", s["PacketBody"]),
              PageBreak(), Paragraph("Contents", s["PacketH1"])]
    toc = TableOfContents()
    toc.levelStyles = [ParagraphStyle("TOC0", fontName="PacketBold", fontSize=10.5, leading=14,
                                     spaceBefore=6, textColor=INK),
                       ParagraphStyle("TOC1", fontName="Packet", fontSize=9, leading=11,
                                      leftIndent=12, textColor=INK)]
    story.append(toc)
    for source in SOURCES:
        story.append(PageBreak())
        parsed = json.loads(subprocess.check_output(["pandoc", "-f", "gfm", "-t", "json", str(PACKET / source)]))
        story.extend(blocks_to_flowables(parsed["blocks"], s))
    PacketDocument(PDF).multiBuild(story, canvasmaker=functools.partial(Canvas, invariant=1))
    members = [PACKET / name for name in SOURCES + [
        "electrical.json", "mechanical.json", "bom.csv", "layout-and-interlock.svg",
        "power-architecture.svg", PDF.name, "orchestrator-handoff.md",
        "final-user-tests.md", "spoolwarden-bus-tag-reader-implementation-ledger.md"]]
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path in sorted(members + [ROOT / "LICENSE"], key=lambda p: p.name):
            info = zipfile.ZipInfo("bus-tag-reader-rev-b-packet/" + path.name, (2026, 12, 8, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, path.read_bytes())
    print(PDF)
    print(ZIP)


if __name__ == "__main__":
    build()
