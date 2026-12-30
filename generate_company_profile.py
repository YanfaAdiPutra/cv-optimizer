"""Generate a career history as a designed "company profile" style PDF.

Unlike generate_cv.py (a job-tailored, text-first CV), this produces a
multi-page branded profile document: cover page, stats, service lines,
career timeline as case studies, industries served, tech stack, and
credentials. Content comes from a JSON file you write out of background.md.

Usage:
    python generate_company_profile.py --file profile-data.json \\
        --output "Your Name - Professional Profile.pdf"

See examples/profile-data.example.json for the shape of the input.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from dataclasses import dataclass, field
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

# ── palette ───────────────────────────────────────────────────────────────────
INK = HexColor("#0E2A47")  # primary navy
INK_DARK = HexColor("#081826")  # cover background
ACCENT = HexColor("#14B8A6")  # teal accent
ACCENT_DARK = HexColor("#0D9488")
TEXT = HexColor("#1F2937")
MUTED = HexColor("#5B6472")
LIGHT_BG = HexColor("#F1F6F5")
RULE = HexColor("#D8DEE2")
WHITE = white

# ── geometry ──────────────────────────────────────────────────────────────────
PAGE_W, PAGE_H = letter
MARGIN = 54.0
BAND_H = 92.0
CONTENT_W = PAGE_W - 2 * MARGIN
TOP_Y = PAGE_H - BAND_H - 30.0
BOTTOM_LIMIT = 74.0

F_REG = "Helvetica"
F_BOLD = "Helvetica-Bold"
F_ITALIC = "Helvetica-Oblique"


def _styles() -> dict[str, ParagraphStyle]:
    """Build the paragraph styles used across profile pages.

    Returns:
        Mapping of style name to ParagraphStyle.
    """
    return {
        "body": ParagraphStyle(
            "body", fontName=F_REG, fontSize=10, textColor=TEXT, leading=15
        ),
        "bullet": ParagraphStyle(
            "bullet",
            fontName=F_REG,
            fontSize=9.7,
            textColor=TEXT,
            leading=14,
            leftIndent=14,
            firstLineIndent=-14,
            spaceAfter=4,
        ),
        "muted": ParagraphStyle(
            "muted", fontName=F_ITALIC, fontSize=9.3, textColor=MUTED, leading=13
        ),
        "case_role": ParagraphStyle(
            "case_role", fontName=F_BOLD, fontSize=13, textColor=INK, leading=16
        ),
        "service_title": ParagraphStyle(
            "service_title", fontName=F_BOLD, fontSize=12.5, textColor=INK, leading=15
        ),
        "tile_label": ParagraphStyle(
            "tile_label",
            fontName=F_REG,
            fontSize=9.3,
            textColor=TEXT,
            leading=12,
            alignment=TA_LEFT,
        ),
        "industry_title": ParagraphStyle(
            "industry_title", fontName=F_BOLD, fontSize=11.5, textColor=INK, leading=14
        ),
    }


@dataclass
class CaseStudy:
    company: str
    role: str
    dates: str
    bullets: list[str]
    metric: str


@dataclass
class Service:
    title: str
    description: str
    reference: str


@dataclass
class Industry:
    title: str
    description: str


@dataclass
class ProfileMeta:
    """Cover page and closing page content: who this document is about."""

    name: str = ""
    subtitle: str = ""
    tagline: str = ""
    contact: str = ""
    education: str = ""
    certifications: list[str] = field(default_factory=list)
    languages: str = ""
    availability: str = ""
    email: str = ""
    linkedin: str = ""
    location: str = ""


@dataclass
class ProfileData:
    meta: ProfileMeta = field(default_factory=ProfileMeta)
    stats: list[tuple[str, str]] = field(default_factory=list)
    bio: str = ""
    services: list[Service] = field(default_factory=list)
    cases: list[CaseStudy] = field(default_factory=list)
    industries: list[Industry] = field(default_factory=list)
    skills: dict[str, str] = field(default_factory=dict)


class ProfileDoc:
    """Vertical-flow page engine for the branded profile document."""

    def __init__(self, path: str, footer_name: str = "") -> None:
        self.footer_text = (
            f"{footer_name}  |  Professional Profile"
            if footer_name
            else "Professional Profile"
        )
        self.c = canvas.Canvas(path, pagesize=letter)
        self.st = _styles()
        self.page_num = 1
        self.section_kicker = ""
        self.section_title = ""
        self.section_page_count = 0
        self.has_content = False
        self.y = TOP_Y

    def _draw_band(self, continued: bool) -> None:
        c = self.c
        c.setFillColor(INK)
        c.rect(0, PAGE_H - BAND_H, PAGE_W, BAND_H, fill=1, stroke=0)
        c.setFillColor(ACCENT)
        c.rect(0, PAGE_H - BAND_H - 3, PAGE_W, 3, fill=1, stroke=0)

        kicker = self.section_kicker
        c.setFont(F_BOLD, 9.5)
        c.setFillColor(ACCENT)
        c.drawString(MARGIN, PAGE_H - 34, _tracked(kicker))

        title = self.section_title + (" (continued)" if continued else "")
        c.setFont(F_BOLD, 22)
        c.setFillColor(WHITE)
        c.drawString(MARGIN, PAGE_H - 60, title)

    def _draw_footer(self) -> None:
        c = self.c
        c.setStrokeColor(RULE)
        c.setLineWidth(0.6)
        c.line(MARGIN, 50, PAGE_W - MARGIN, 50)
        c.setFont(F_REG, 8.3)
        c.setFillColor(MUTED)
        c.drawString(MARGIN, 36, self.footer_text)
        c.drawRightString(PAGE_W - MARGIN, 36, f"Page {self.page_num}")

    def new_page(self, draw_band: bool = True) -> None:
        """Advance to a new page, drawing footer/band as needed."""
        if self.has_content:
            self._draw_footer()
            self.c.showPage()
            self.page_num += 1
        self.has_content = True
        if draw_band:
            continued = self.section_page_count > 0
            self._draw_band(continued)
            self.section_page_count += 1
            self.y = TOP_Y
        else:
            self.y = PAGE_H - MARGIN

    def start_section(self, kicker: str, title: str) -> None:
        """Begin a new labeled section, starting on a fresh page."""
        self.section_kicker = kicker
        self.section_title = title
        self.section_page_count = 0
        self.new_page(draw_band=True)

    def ensure(self, height: float) -> None:
        """Start a new page if `height` more points won't fit above the footer."""
        if self.y - height < BOTTOM_LIMIT:
            self.new_page(draw_band=True)

    def para(
        self,
        text: str,
        style_name: str,
        x: float | None = None,
        w: float | None = None,
        gap_after: float = 6.0,
    ) -> None:
        """Draw a wrapped paragraph at the current cursor, advancing it down."""
        p = Paragraph(text, self.st[style_name])
        width = w if w is not None else CONTENT_W
        _, h = p.wrap(width, 9999)
        self.ensure(h)
        p.drawOn(self.c, x if x is not None else MARGIN, self.y - h)
        self.y -= h + gap_after

    def gap(self, height: float) -> None:
        self.y -= height

    def finish(self) -> None:
        self._draw_footer()
        self.c.save()


def _tracked(text: str) -> str:
    """Fake letter-tracking for small uppercase eyebrow labels."""
    return " ".join(text.upper())


# ── cover page ────────────────────────────────────────────────────────────────
def draw_cover(doc: ProfileDoc, meta: ProfileMeta) -> None:
    """Draw the dark cover page from the profile metadata."""
    doc.new_page(draw_band=False)
    c = doc.c

    c.setFillColor(INK_DARK)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    c.setFillColor(ACCENT)
    c.rect(0, 0, 10, PAGE_H, fill=1, stroke=0)

    c.setFillColorRGB(ACCENT.red, ACCENT.green, ACCENT.blue, alpha=0.10)
    c.circle(PAGE_W - 60, 120, 160, fill=1, stroke=0)
    c.setFillColorRGB(ACCENT.red, ACCENT.green, ACCENT.blue, alpha=0.16)
    c.circle(PAGE_W - 40, 90, 80, fill=1, stroke=0)

    c.setFont(F_BOLD, 10.5)
    c.setFillColor(ACCENT)
    c.drawString(MARGIN, PAGE_H - 140, _tracked("Professional Profile"))

    c.setFont(F_BOLD, 34)
    c.setFillColor(WHITE)
    c.drawString(MARGIN, PAGE_H - 195, meta.name)

    c.setStrokeColor(ACCENT)
    c.setLineWidth(1.6)
    c.line(MARGIN, PAGE_H - 212, MARGIN + 90, PAGE_H - 212)

    c.setFont(F_REG, 15)
    c.setFillColor(HexColor("#CFEAE6"))
    c.drawString(MARGIN, PAGE_H - 236, meta.subtitle)

    p = Paragraph(
        meta.tagline,
        ParagraphStyle(
            "cover_tagline",
            fontName=F_REG,
            fontSize=11.5,
            leading=17,
            textColor=HexColor("#B9C6D2"),
        ),
    )
    w = CONTENT_W - 40
    _, h = p.wrap(w, 9999)
    p.drawOn(c, MARGIN, PAGE_H - 270 - h)

    c.setFont(F_REG, 10)
    c.setFillColor(HexColor("#8FA3B3"))
    c.drawString(MARGIN, 70, meta.contact)


def draw_stat_tile(
    doc: ProfileDoc, x: float, y: float, w: float, number: str, label: str
) -> None:
    c = doc.c
    h = 62.0
    c.setFillColor(LIGHT_BG)
    c.roundRect(x, y - h, w, h, 5, fill=1, stroke=0)
    c.setFillColor(ACCENT)
    c.rect(x, y - h, 3.2, h, fill=1, stroke=0)

    c.setFont(F_BOLD, 20)
    c.setFillColor(ACCENT_DARK)
    c.drawString(x + 14, y - 27, number)

    p = Paragraph(label, doc.st["tile_label"])
    _, ph = p.wrap(w - 28, 9999)
    p.drawOn(c, x + 14, y - h + 10)


def draw_about(doc: ProfileData, engine: ProfileDoc) -> None:
    engine.start_section("Profile", "About")
    engine.para(doc.bio, "body", gap_after=16)

    cols = 2
    gutter = 16.0
    tile_w = (CONTENT_W - gutter * (cols - 1)) / cols
    row_h = 62.0 + 14.0
    for i, (number, label) in enumerate(doc.stats):
        col = i % cols
        if col == 0:
            engine.ensure(row_h)
        x = MARGIN + col * (tile_w + gutter)
        draw_stat_tile(engine, x, engine.y, tile_w, number, label)
        if col == cols - 1 or i == len(doc.stats) - 1:
            engine.y -= row_h


def draw_services(doc: ProfileData, engine: ProfileDoc) -> None:
    engine.start_section("Expertise", "Service Lines")
    for i, svc in enumerate(doc.services, start=1):
        engine.ensure(70)
        c = engine.c
        badge_r = 13
        cy = engine.y - 12
        c.setFillColor(ACCENT)
        c.circle(MARGIN + badge_r, cy, badge_r, fill=1, stroke=0)
        c.setFont(F_BOLD, 11)
        c.setFillColor(WHITE)
        c.drawCentredString(MARGIN + badge_r, cy - 4, f"{i:02d}")

        text_x = MARGIN + badge_r * 2 + 14
        text_w = CONTENT_W - badge_r * 2 - 14

        p = Paragraph(svc.title, engine.st["service_title"])
        _, h1 = p.wrap(text_w, 9999)
        p.drawOn(engine.c, text_x, engine.y - h1)
        engine.y -= h1 + 3

        engine.para(svc.description, "body", x=text_x, w=text_w, gap_after=3)
        engine.para(
            f"Reference: {svc.reference}", "muted", x=text_x, w=text_w, gap_after=14
        )


def draw_track_record(doc: ProfileData, engine: ProfileDoc) -> None:
    engine.start_section("Track Record", "Career Timeline")
    line_x = MARGIN + 6
    for case in doc.cases:
        engine.ensure(90)
        c = engine.c
        c.setFillColor(ACCENT)
        c.circle(line_x, engine.y - 6, 4.5, fill=1, stroke=0)
        c.setStrokeColor(RULE)
        c.setLineWidth(1)

        text_x = line_x + 22
        text_w = CONTENT_W - (text_x - MARGIN)

        p_role = Paragraph(f"{case.role}  |  {case.company}", engine.st["case_role"])
        _, hr = p_role.wrap(text_w, 9999)
        p_role.drawOn(c, text_x, engine.y - hr)

        c.setFont(F_ITALIC, 9.5)
        c.setFillColor(MUTED)
        c.drawRightString(MARGIN + CONTENT_W, engine.y - 10, case.dates)

        engine.y -= hr + 6

        for b in case.bullets:
            engine.para(f"● {b}", "bullet", x=text_x, w=text_w)

        engine.ensure(30)
        box_h = 26.0
        c = engine.c
        c.setFillColor(LIGHT_BG)
        c.roundRect(text_x, engine.y - box_h, text_w, box_h, 4, fill=1, stroke=0)
        c.setFont(F_BOLD, 9.5)
        c.setFillColor(ACCENT_DARK)
        c.drawString(text_x + 10, engine.y - box_h + 9, case.metric)
        engine.y -= box_h + 20


def draw_industries(doc: ProfileData, engine: ProfileDoc) -> None:
    engine.start_section("Clients and Industries", "Where the Work Has Shipped")
    for ind in doc.industries:
        engine.ensure(56)
        c = engine.c
        c.setFillColor(ACCENT)
        c.rect(MARGIN, engine.y - 40, 3.2, 40, fill=1, stroke=0)
        text_x = MARGIN + 14
        text_w = CONTENT_W - 14

        p = Paragraph(ind.title, engine.st["industry_title"])
        _, h1 = p.wrap(text_w, 9999)
        p.drawOn(c, text_x, engine.y - h1)
        engine.y -= h1 + 3

        engine.para(ind.description, "body", x=text_x, w=text_w, gap_after=18)


def draw_capabilities(doc: ProfileData, engine: ProfileDoc) -> None:
    engine.start_section("Capabilities", "Technology and Tools")
    for label, items in doc.skills.items():
        engine.ensure(20)
        engine.para(f"<b>{label}</b>", "body", gap_after=4)
        tags = [t.strip() for t in items.split(",")]

        x = MARGIN
        row_h = 22.0
        engine.ensure(row_h)
        pad_x = 10.0
        c = engine.c
        c.setFont(F_REG, 9)
        for tag in tags:
            tw = c.stringWidth(tag, F_REG, 9) + pad_x * 2
            if x + tw > MARGIN + CONTENT_W:
                engine.y -= row_h + 6
                engine.ensure(row_h)
                x = MARGIN
                c = engine.c
                c.setFont(F_REG, 9)
            c.setFillColor(LIGHT_BG)
            c.roundRect(x, engine.y - 18, tw, 18, 9, fill=1, stroke=0)
            c.setFillColor(INK)
            c.drawString(x + pad_x, engine.y - 13, tag)
            x += tw + 8
        engine.y -= row_h + 16


def draw_credentials_and_contact(engine: ProfileDoc, meta: ProfileMeta) -> None:
    """Draw the closing section: education, certifications, and contact card."""
    engine.start_section("Credentials and Contact", "Let's Talk")

    engine.para(f"<b>Education</b><br/>{meta.education}", "body", gap_after=14)
    if meta.certifications:
        engine.para("<b>Certifications</b>", "body", gap_after=4)
        for cert in meta.certifications:
            engine.para(f"● {cert}", "bullet")
        engine.gap(10)
    engine.para(f"<b>Languages</b><br/>{meta.languages}", "body", gap_after=20)

    engine.para(f"<b>Availability</b><br/>{meta.availability}", "body", gap_after=18)

    c = engine.c
    engine.ensure(70)
    c.setFillColor(LIGHT_BG)
    c.roundRect(MARGIN, engine.y - 70, CONTENT_W, 70, 6, fill=1, stroke=0)
    c.setFillColor(ACCENT)
    c.rect(MARGIN, engine.y - 70, 3.2, 70, fill=1, stroke=0)
    c.setFont(F_BOLD, 10.5)
    c.setFillColor(INK)
    c.drawString(MARGIN + 16, engine.y - 24, meta.location)
    c.setFont(F_REG, 10)
    c.setFillColor(TEXT)
    c.drawString(MARGIN + 16, engine.y - 41, meta.email)
    c.setFillColor(ACCENT_DARK)
    c.drawString(MARGIN + 16, engine.y - 58, meta.linkedin)
    engine.y -= 90


# ── content ───────────────────────────────────────────────────────────────────
def load_profile_data(path: str) -> ProfileData:
    """Load profile content from a JSON file.

    Args:
        path: Path to a JSON file shaped like examples/profile-data.example.json.

    Returns:
        The parsed profile content, ready to draw.

    Raises:
        KeyError: A required key is missing from the JSON.
        TypeError: A section has the wrong shape.
    """
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return ProfileData(
        meta=ProfileMeta(**raw.get("meta", {})),
        bio=raw.get("bio", ""),
        stats=[(s["number"], s["label"]) for s in raw.get("stats", [])],
        services=[Service(**s) for s in raw.get("services", [])],
        cases=[CaseStudy(**c) for c in raw.get("cases", [])],
        industries=[Industry(**i) for i in raw.get("industries", [])],
        skills=raw.get("skills", {}),
    )


def build_profile(data_path: str, output_path: str) -> None:
    """Build the full multi-page profile PDF and write it to `output_path`."""
    data = load_profile_data(data_path)
    engine = ProfileDoc(output_path, footer_name=data.meta.name)

    draw_cover(engine, data.meta)
    draw_about(data, engine)
    draw_services(data, engine)
    draw_track_record(data, engine)
    draw_industries(data, engine)
    draw_capabilities(data, engine)
    draw_credentials_and_contact(engine, data.meta)

    engine.finish()
    logger.info("Profile saved to: %s", output_path)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a career history as a company-profile-style PDF"
    )
    parser.add_argument(
        "--file",
        default="profile-data.json",
        help="Path to the profile JSON (default: profile-data.json)",
    )
    parser.add_argument(
        "--output",
        default="Professional Profile.pdf",
        help="Output .pdf filename",
    )
    args = parser.parse_args()

    try:
        build_profile(args.file, args.output)
    except FileNotFoundError:
        logger.error(
            "No profile data at %s. Copy examples/profile-data.example.json "
            "and fill it in first.",
            args.file,
        )
        sys.exit(1)
    except (KeyError, TypeError) as exc:
        logger.error("Invalid profile data: %s", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
