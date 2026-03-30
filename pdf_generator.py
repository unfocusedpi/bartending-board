"""
pdf_generator.py
Generates a clean A4 one-pager PDF with four equal coloured sections.
Uses ReportLab — pure Python, no external binaries needed on Windows.
"""

import logging
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
pt = 1  # ReportLab's native unit IS the point; no import needed
from reportlab.platypus import Paragraph
from reportlab.pdfgen import canvas as pdf_canvas

from config import SECTIONS

logger = logging.getLogger(__name__)

# ── Page geometry ────────────────────────────────────────────────────────────
PAGE_W, PAGE_H = A4          # 595.27 x 841.89 pt
MARGIN = 22 * pt

USABLE_W = PAGE_W - 2 * MARGIN
USABLE_H = PAGE_H - 2 * MARGIN

HEADER_H = 42 * pt           # Top title bar height
GAP = 3 * pt                 # Gap between section boxes
N_SECTIONS = 4

SECTION_H = (USABLE_H - HEADER_H - (N_SECTIONS - 1) * GAP) / N_SECTIONS
SECTION_HEADER_H = 20 * pt   # Coloured band at the top of each section box
BODY_PAD = 7 * pt            # Internal padding inside section body

# ── Fonts / colours ──────────────────────────────────────────────────────────
TITLE_FONT = "Helvetica-Bold"
SECTION_FONT = "Helvetica-Bold"
BODY_FONT = "Helvetica"
SMALL_FONT = "Helvetica-Oblique"

BG_COLOR = colors.HexColor("#F7F8FA")
TITLE_BG = colors.HexColor("#1A1A2E")
TITLE_TEXT_COLOR = colors.white
SECTION_TEXT_COLOR = colors.white
BODY_TEXT_COLOR = colors.HexColor("#222222")
META_TEXT_COLOR = colors.HexColor("#666666")
BULLET = "\u2022"


def _rgb(r: int, g: int, b: int):
    return colors.Color(r / 255, g / 255, b / 255)


def _draw_rounded_rect(c, x, y, w, h, radius=4, fill_color=None, stroke_color=None):
    """Draw a rectangle with rounded corners."""
    p = c.beginPath()
    p.roundRect(x, y, w, h, radius)
    if fill_color:
        c.setFillColor(fill_color)
    if stroke_color:
        c.setStrokeColor(stroke_color)
    else:
        c.setStrokeColor(colors.HexColor("#CCCCCC"))
    c.setLineWidth(0.5)
    c.drawPath(p, fill=1 if fill_color else 0, stroke=1)


def _wrap_text(c, text: str, x: float, y: float, max_width: float,
               font: str, font_size: float, line_height: float,
               text_color=None, max_lines: int = 99) -> float:
    """
    Draws wrapped text. Returns the y position after the last line drawn.
    Stops after max_lines lines.
    """
    if text_color:
        c.setFillColor(text_color)
    c.setFont(font, font_size)
    words = text.split()
    line = ""
    lines_drawn = 0
    for word in words:
        test = (line + " " + word).strip()
        if c.stringWidth(test, font, font_size) <= max_width:
            line = test
        else:
            if lines_drawn >= max_lines:
                break
            c.drawString(x, y, line)
            y -= line_height
            lines_drawn += 1
            line = word
    if line and lines_drawn < max_lines:
        c.drawString(x, y, line)
        y -= line_height
    return y


def _draw_page_header(c, today_str: str):
    """Draw the top title bar."""
    x, y = MARGIN, PAGE_H - MARGIN - HEADER_H
    # Background
    _draw_rounded_rect(c, x, y, USABLE_W, HEADER_H, radius=5,
                       fill_color=TITLE_BG, stroke_color=TITLE_BG)
    # Title
    c.setFillColor(TITLE_TEXT_COLOR)
    c.setFont(TITLE_FONT, 16)
    c.drawString(x + 14, y + HEADER_H - 28, "BARTENDING DAILY BRIEF")
    # Date (right-aligned)
    c.setFont(BODY_FONT, 11)
    date_w = c.stringWidth(today_str, BODY_FONT, 11)
    c.drawString(x + USABLE_W - date_w - 14, y + HEADER_H - 27, today_str)


def _draw_section(c, section_cfg: dict, articles: list[dict], box_y: float):
    """
    Draws one section box (coloured header + article list).
    box_y is the bottom-left y coordinate of the entire box.
    """
    x = MARGIN
    w = USABLE_W
    h = SECTION_H
    color = _rgb(*section_cfg["color"])

    # Outer box background
    _draw_rounded_rect(c, x, box_y, w, h, radius=5,
                       fill_color=colors.HexColor("#FFFFFF"),
                       stroke_color=colors.HexColor("#D0D0D0"))

    # Coloured section header band
    header_y = box_y + h - SECTION_HEADER_H
    _draw_rounded_rect(c, x, header_y, w, SECTION_HEADER_H, radius=0,
                       fill_color=color, stroke_color=color)
    # Header title text
    c.setFillColor(SECTION_TEXT_COLOR)
    c.setFont(SECTION_FONT, 9.5)
    c.drawString(x + 10, header_y + 6, section_cfg["title"])

    if not articles:
        c.setFillColor(META_TEXT_COLOR)
        c.setFont(SMALL_FONT, 8)
        c.drawString(x + 10, header_y - 14, "No articles found today. Check logs for details.")
        return

    # Body — list articles
    body_top = header_y - BODY_PAD
    body_x = x + 10
    body_w = w - 20
    cur_y = body_top
    min_y = box_y + BODY_PAD

    for art in articles:
        if cur_y < min_y + 20:
            break

        # Bullet + title
        cur_y -= 1
        title_line = f"{BULLET}  {art['title']}"
        cur_y = _wrap_text(c, title_line, body_x, cur_y, body_w,
                           BODY_FONT, 8.2, 11,
                           text_color=BODY_TEXT_COLOR, max_lines=2)

        # Meta: Source · Date
        if art.get("source") or art.get("date"):
            meta = "  "
            if art.get("source"):
                meta += art["source"]
            if art.get("date"):
                meta += f"  ·  {art['date']}"
            c.setFillColor(META_TEXT_COLOR)
            c.setFont(SMALL_FONT, 7)
            c.drawString(body_x + 8, cur_y, meta)
            cur_y -= 10

        cur_y -= 3   # spacing between articles


def generate_pdf(sections_data: dict[str, list[dict]], output_path: str, today_str: str):
    """
    sections_data: {section_key: [formatted article dicts]}
    output_path:   full path to the output PDF file
    today_str:     human-readable date string for the header, e.g. '20 February 2026'
    """
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    c = pdf_canvas.Canvas(output_path, pagesize=A4)
    c.setTitle(f"Bartending Daily Brief — {today_str}")

    # Page background
    c.setFillColor(BG_COLOR)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)

    _draw_page_header(c, today_str)

    # Draw each section box from top to bottom
    for i, section_cfg in enumerate(SECTIONS):
        box_y = (PAGE_H - MARGIN - HEADER_H - GAP
                 - (i + 1) * SECTION_H - i * GAP)
        articles = sections_data.get(section_cfg["key"], [])
        _draw_section(c, section_cfg, articles, box_y)

    c.save()
    logger.info("PDF saved to %s", output_path)
