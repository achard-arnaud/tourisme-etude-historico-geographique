"""Typeset the narrative Markdown subset as a deterministic, bookmarked PDF.

    python scripts/render_narrative.py INPUT.md OUTPUT.pdf

Requires ReportLab (tested with 4.4.9) and the static DejaVu Sans/Serif fonts
from Linux fonts-dejavu-core and fonts-dejavu-extra. No network or image fetch.
"""
import argparse
from pathlib import Path
import re
from xml.sax.saxutils import escape
from xml.etree import ElementTree

from reportlab.graphics.shapes import Circle, Drawing, Polygon, PolyLine, Rect, String

from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, CondPageBreak, Frame, PageBreak, PageTemplate, Paragraph,
    Table, TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents


W, H, M = 480, 690, 48
WIDTH = W - 2 * M
INK, DEEP, TEAL, CLAY, PAPER, RULE = map(
    HexColor, ("#172732", "#143649", "#076763", "#A24225", "#FAF7EF", "#BCDBD8")
)


def fonts():
    root = Path("/usr/share/fonts/truetype/dejavu")
    for face, slant in (("Serif", "Italic"), ("Sans", "Oblique")):
        variants = ("", "Bold", slant, "Bold" + slant)
        names = [face + suffix for suffix in variants]
        for name, suffix in zip(names, variants):
            file = "DejaVu" + face + ("-" + suffix if suffix else "") + ".ttf"
            pdfmetrics.registerFont(TTFont(name, str(root / file)))
        pdfmetrics.registerFontFamily(face, *names)


def style(name, face, size, leading, color=INK, **options):
    return ParagraphStyle(name, fontName=face, fontSize=size, leading=leading,
                          textColor=color, allowWidows=False, allowOrphans=False, **options)


CHAPTER = style("chapter", "SerifBold", 20, 25, DEEP, spaceBefore=19, spaceAfter=12, keepWithNext=True)
SUB = style("sub", "SansBold", 12, 16, TEAL, spaceBefore=10, spaceAfter=7, keepWithNext=True)
DETOUR = style("detour", "SansBold", 12, 16, CLAY, spaceBefore=10, spaceAfter=7, keepWithNext=True)
TEXT = style("text", "Serif", 11.1, 16.4, spaceAfter=9)
ASIDE = style("aside", "Serif", 10.7, 15.8, leftIndent=13, rightIndent=7, spaceAfter=9)
CELL = style("cell", "Sans", 9.0, 12)
HEADER = style("header", "SansBold", 9.2, 12.5, PAPER)


def inline(raw):
    safe = escape(raw)
    safe = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", safe)
    return re.sub(r"\*([^*]+)\*", r"<i>\1</i>", safe)


def grid(lines):
    rows = [[c.strip() for c in r.strip("|").split("|")] for r in lines]
    if (len(rows) < 3 or any(len(row) != 3 for row in rows)
            or not all(re.fullmatch(r":?-+:?", c) for c in rows[1])):
        raise ValueError(f"Expected a three-column Markdown table: {lines[0]}")
    data = [[Paragraph(inline(c), HEADER if not i else CELL) for c in row]
            for i, row in enumerate([rows[0], *rows[2:]])]
    table = Table(data, colWidths=[WIDTH * x for x in (.25, .36, .39)], repeatRows=1,
                  spaceBefore=5, spaceAfter=14)
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (-1, 0), DEEP),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#EBF4F3"), PAPER]),
        ("LINEBELOW", (0, -1), (-1, -1), .6, TEAL),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def diagram(path, label):
    """Draw the flat, self-contained diagram subset. Reject unsupported SVG."""
    svg = ElementTree.parse(path).getroot()
    x, y, w, h = map(float, svg.attrib["viewBox"].split())
    if (x, y, w) != (0, 0, WIDTH) or not 0 < h < H - 105:
        raise ValueError(f"Bad diagram dimensions: {path}")
    if svg.findtext("{http://www.w3.org/2000/svg}title") != label:
        raise ValueError(f"Unexpected diagram title: {path}")
    figure = Drawing(w, h + 17)
    figure.translate(0, 13)
    for node in svg:
        tag = node.tag.split("}")[-1]
        a = node.attrib
        if tag in {"title", "desc"}:
            continue
        if len(node) or "transform" in a or "style" in a:
            raise ValueError(f"Unsupported SVG formatting in {path}")
        fill = None if a["fill"] == "none" else HexColor(a["fill"])
        if tag == "text":
            font = "SansBold" if a.get("font-weight") == "bold" else "Sans"
            item = String(float(a["x"]), h - float(a["y"]), node.text, fontName=font,
                          fontSize=float(a["font-size"]), textAnchor=a.get("text-anchor", "start"),
                          fillColor=fill)
        elif tag == "rect":
            height = float(a["height"])
            item = Rect(float(a["x"]), h - float(a["y"]) - height, float(a["width"]),
                        height, fillColor=fill, strokeColor=None)
        elif tag == "circle":
            item = Circle(float(a["cx"]), h - float(a["cy"]), float(a["r"]),
                          fillColor=fill, strokeColor=None)
        elif tag in {"polygon", "polyline"}:
            points = []
            for point in a["points"].split():
                px, py = map(float, point.split(","))
                points.extend([px, h - py])
            if tag == "polygon":
                item = Polygon(points, fillColor=fill, strokeColor=None)
            else:
                item = PolyLine(points, strokeColor=HexColor(a["stroke"]),
                                strokeWidth=float(a["stroke-width"]))
        else:
            raise ValueError(f"Unsupported SVG element: {tag}")
        figure.add(item)
    return figure


def cover(canvas, title):
    canvas.setFillColor(DEEP)
    canvas.rect(0, 0, W, H, fill=1, stroke=0)
    canvas.setFillColor(HexColor("#AADDD3"))
    canvas.setFont("SansBold", 10)
    canvas.drawString(M, H - 83, "HISTOIRE   /   GÉOGRAPHIE")
    canvas.setStrokeColor(HexColor("#F2AE78"))
    canvas.setLineWidth(2)
    canvas.line(M, H - 105, M + 47, H - 105)
    display = inline(title)
    if " · " in title and pdfmetrics.stringWidth(title, "SerifBold", 34) > WIDTH:
        display = display.replace(" · ", "<br/>", 1)
    for size in (34, 30, 26, 22):
        heading = Paragraph(display, style("title", "SerifBold", size, size * 1.24, PAPER))
        _, height = heading.wrap(WIDTH, H)
        if height < 240:
            break
    if height >= 240:
        raise ValueError("Title does not fit the cover")
    heading.drawOn(canvas, M - 2, H - 142 - height)
    # A family of curves, ornamental rather than a geographic representation.
    for i in range(34):
        canvas.setStrokeColor(HexColor("#F2AE78" if i == 16 else "#589994"))
        canvas.setLineWidth(1.7 if i == 16 else .65)
        canvas.bezier(-10, 93 + 4*i, 130, 315 - 3*i, 315, -100 + 7*i, W+10, 70 + 6*i)


def furniture(canvas, doc):
    canvas.saveState()
    if doc.page == 1:
        cover(canvas, doc.title)
    else:
        canvas.setFillColor(TEAL)
        canvas.setFont("SansBold", 8)
        header = doc.title
        if pdfmetrics.stringWidth(header, "SansBold", 8) > WIDTH:
            while pdfmetrics.stringWidth(header + "…", "SansBold", 8) > WIDTH:
                header = header[:-1]
            header = header.rstrip() + "…"
        canvas.drawString(M, H - 33, header)
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(.65)
        canvas.line(M, H - 41, W - M, H - 41)
        canvas.setFillColor(CLAY)
        canvas.setFont("SansBold", 9)
        x = W - M - 8 if doc.page % 2 else M + 8
        canvas.drawCentredString(x, 26, str(doc.page))
        canvas.setStrokeColor(RULE)
        canvas.line(M + (0 if doc.page % 2 else 29), 29, W-M - (29 if doc.page % 2 else 0), 29)
    canvas.restoreState()


class Book(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if not hasattr(flowable, "bookmark"):
            return
        level, key = flowable.bookmark
        label = flowable.getPlainText()
        self.canv.bookmarkPage(key)
        self.canv.addOutlineEntry(label, key, level=level)
        if level == 0:
            self.notify("TOCEntry", (0, escape(label), self.page, key))


def table_line(line):
    return line.startswith("|") or line.count("|") >= 2


def parse(markdown):
    """Treat heading, anchor and table lines as boundaries even without blank lines."""
    pending = []
    for line in [*markdown.splitlines(), ""]:
        line = line.strip()
        if pending and (not line or line.startswith(("#", "<a ", "[Sources et preuves]"))
                        or table_line(line) != table_line(pending[0])):
            yield pending
            pending = []
        if not line or line == "[Sources et preuves](matrice.csv)" or re.fullmatch(r'<a id="[^"]+"></a>', line):
            continue
        if line.startswith("#"):
            yield [line]
        else:
            pending.append(line)


def render(markdown, output, folder=Path(".")):
    fonts()
    blocks = list(parse(markdown))
    if not blocks or not blocks[0][0].startswith("# "):
        raise ValueError("Expected # title")
    title = blocks.pop(0)[0][2:]
    book = Book(str(output), pagesize=(W, H), invariant=1, pageCompression=1,
                title=title, author="", showBoundary=0)
    frame = Frame(M, 48, WIDTH, H - 105, leftPadding=0, rightPadding=0,
                  topPadding=0, bottomPadding=0, id="body")
    book.addPageTemplates(PageTemplate(id="book", frames=[frame], onPage=furniture))
    story = [PageBreak()]
    if sum(b[0].startswith("## ") for b in blocks) > 1:
        toc = TableOfContents()
        toc.levelStyles = [style("toc", "Serif", 10.5, 14, DEEP, rightIndent=26, spaceBefore=6)]
        story.extend([Paragraph("Sommaire", CHAPTER), toc, PageBreak()])
    aside = False
    chapter = False
    for i, block in enumerate(blocks):
        line = block[0]
        if line.startswith("!["):
            match = re.fullmatch(r"!\[([^\]]+)\]\((figures/[a-z0-9_-]+\.svg)\)", line)
            if not match or len(block) != 1:
                raise ValueError(f"Invalid standalone illustration: {line}")
            story.append(diagram(folder / match[2], match[1]))
        elif table_line(line):
            story.append(grid(block))
        elif line.startswith(("## ", "### ")):
            main = line.startswith("## ")
            label = line.split(" ", 1)[1]
            aside = not main and label.startswith("Détour")
            if main:
                chapter = True
            story.append(CondPageBreak(154 if main else 95))
            heading = Paragraph(inline(label), CHAPTER if main else DETOUR if aside else SUB)
            heading.bookmark = (0 if main or not chapter else 1, f"section-{i}")
            story.append(heading)
        elif line.startswith("#"):
            raise ValueError(f"Unsupported heading: {line}")
        else:
            story.append(Paragraph(inline(" ".join(block)), ASIDE if aside else TEXT))
    book.multiBuild(story)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    if args.input.resolve() == args.output.resolve():
        cli.error("Input and output must differ")
    render(args.input.read_text(encoding="utf-8"), args.output, args.input.parent)
