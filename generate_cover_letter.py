"""Generate a nicely formatted cover letter PDF.

Usage:
    python generate_cover_letter.py --output "Cover Letter - Company.pdf" --file "Cover Letter - Company.txt"
"""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from reportlab.lib.colors import HexColor, black
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    PageTemplate,
    Paragraph,
    Spacer,
)

from cv_core import PAGE_SIZES, escape
from fonts import register_document_fonts

_substituted = register_document_fonts()
if _substituted:
    print(
        "Note: Calibri not installed, using Helvetica instead. "
        "The letter is still fine, just check it fits one page."
    )

C_NAME = black
C_BLUE = HexColor("#1155CC")
C_BODY = black
C_RULE = HexColor("#BDC3C7")

PAGE_W, PAGE_H = PAGE_SIZES["letter"]  # switch with --page-size
MARGIN = 2.54 * cm  # 1 inch
CONTENT_W = PAGE_W - 2 * MARGIN

CLOSING_TRIGGERS = {
    "sincerely,",
    "best regards,",
    "kind regards,",
    "regards,",
    "yours sincerely,",
}


class _Doc(BaseDocTemplate):
    def __init__(self, filename: str, **kw):
        super().__init__(filename, **kw)
        frame = Frame(
            MARGIN,
            MARGIN,
            CONTENT_W,
            PAGE_H - 2 * MARGIN,
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
        )
        self.addPageTemplates([PageTemplate(id="main", frames=[frame])])


def _styles() -> dict[str, ParagraphStyle]:
    return {
        "name": ParagraphStyle(
            "name",
            fontName="Calibri",
            fontSize=18,
            textColor=C_NAME,
            alignment=TA_CENTER,
            leading=22,
            spaceAfter=2,
        ),
        "contact": ParagraphStyle(
            "contact",
            fontName="Calibri",
            fontSize=10,
            textColor=C_BODY,
            alignment=TA_CENTER,
            leading=13,
            spaceAfter=0,
        ),
        "date": ParagraphStyle(
            "date",
            fontName="Calibri",
            fontSize=10,
            textColor=C_BODY,
            alignment=TA_RIGHT,
            leading=13,
        ),
        "salutation": ParagraphStyle(
            "salutation",
            fontName="Calibri",
            fontSize=11,
            textColor=C_BODY,
            alignment=TA_LEFT,
            leading=15,
            spaceBefore=4,
            spaceAfter=0,
        ),
        "body": ParagraphStyle(
            "body",
            fontName="Calibri",
            fontSize=11,
            textColor=C_BODY,
            alignment=TA_LEFT,
            leading=16,
            spaceBefore=10,
            spaceAfter=0,
        ),
        "closing": ParagraphStyle(
            "closing",
            fontName="Calibri",
            fontSize=11,
            textColor=C_BODY,
            alignment=TA_LEFT,
            leading=15,
            spaceBefore=18,
            spaceAfter=0,
        ),
        "signature": ParagraphStyle(
            "signature",
            fontName="Calibri",
            fontSize=11,
            textColor=C_BODY,
            alignment=TA_LEFT,
            leading=15,
            spaceBefore=2,
        ),
    }


def _parse(text: str) -> tuple[list[str], list[str]]:
    """Return (sender_lines, body_paragraphs)."""
    lines = text.strip().split("\n")

    # Sender block: lines until first blank line
    sender: list[str] = []
    i = 0
    while i < len(lines) and lines[i].strip():
        sender.append(lines[i].strip())
        i += 1

    # Skip blank lines
    while i < len(lines) and not lines[i].strip():
        i += 1

    # Remaining lines → paragraphs separated by blank lines
    paragraphs: list[str] = []
    current: list[str] = []
    for line in lines[i:]:
        if line.strip():
            current.append(line.strip())
        else:
            if current:
                paragraphs.append(" ".join(current))
                current = []
    if current:
        paragraphs.append(" ".join(current))

    return sender, paragraphs


def set_page_size(name: str) -> None:
    """Switch the page size before building. Widths are read at build time."""
    global PAGE_W, PAGE_H, CONTENT_W
    PAGE_W, PAGE_H = PAGE_SIZES[name]
    CONTENT_W = PAGE_W - 2 * MARGIN


def check_letterhead(sender: list[str]) -> None:
    """Stop before rendering a letter whose first paragraph became the letterhead.

    Everything before the first blank line is the letterhead. A file that opens
    straight into prose turns the whole first paragraph into the name block.
    """
    if not sender:
        sys.exit("Error: the letter is empty or starts with a blank line.")
    looks_like_prose = len(sender[0]) > 60 or any(len(line) > 120 for line in sender)
    if looks_like_prose:
        sys.exit(
            "Error: the first block of the letter looks like a paragraph, not a "
            "letterhead. Start the file with your name, then one line each for "
            "city, email and LinkedIn, then a blank line, then 'Dear ... Team,'. "
            "See examples/cover-letter.example.txt."
        )


def build(txt_path: str, output_path: str) -> None:
    path = Path(txt_path)
    if not path.is_file():
        sys.exit(f"Error: file not found: {path}")
    text = path.read_text(encoding="utf-8")
    sender, paragraphs = _parse(text)
    check_letterhead(sender)
    sender = [escape(line) for line in sender]
    paragraphs = [escape(para) for para in paragraphs]
    st = _styles()
    story: list = []

    # ── header ────────────────────────────────────────────────────────────────
    name = sender[0] if sender else ""
    story.append(Paragraph(name, st["name"]))

    if len(sender) > 1:
        contact = " | ".join(sender[1:])
        story.append(Paragraph(contact, st["contact"]))

    story.append(Spacer(1, 6))
    story.append(HRFlowable(width=CONTENT_W, thickness=1.2, color=C_BLUE, spaceAfter=6))

    # ── date ─────────────────────────────────────────────────────────────────
    today = date.today().strftime("%B %d, %Y")
    story.append(Paragraph(today, st["date"]))
    story.append(Spacer(1, 8))

    # ── body ─────────────────────────────────────────────────────────────────
    after_closing = False
    for para in paragraphs:
        low = para.lower().strip()

        if para.lower() == name.lower():
            # Repeated name at end = signature
            story.append(Paragraph(para, st["signature"]))
        elif low in CLOSING_TRIGGERS:
            story.append(Paragraph(para, st["closing"]))
            after_closing = True
        elif after_closing:
            story.append(Paragraph(para, st["signature"]))
        elif low.startswith("dear ") or low.startswith("to whom"):
            story.append(Paragraph(para, st["salutation"]))
        else:
            story.append(Paragraph(para, st["body"]))

    doc = _Doc(
        output_path,
        pagesize=(PAGE_W, PAGE_H),
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN,
    )
    doc.build(story)
    print(f"Cover letter saved to: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a cover letter PDF from a .txt file")
    parser.add_argument("--output", required=True, help="Output PDF filename")
    parser.add_argument("--file", required=True, help="Input .txt cover letter file")
    parser.add_argument(
        "--page-size",
        choices=sorted(PAGE_SIZES),
        default="letter",
        help="Paper size (default: letter; most countries outside North America use a4)",
    )
    args = parser.parse_args()
    set_page_size(args.page_size)
    build(args.file, args.output)
