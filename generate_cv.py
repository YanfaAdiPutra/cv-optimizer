"""Generate a tailored CV PDF from a JSON file.

Usage:
    python generate_cv.py --output "Company/Your Name CV.pdf" --file "Company/cv-data.json"
    python generate_cv.py --output "sample.pdf" --sample

The JSON schema is documented in README.md and in examples/cv-data.example.json.
"""

from __future__ import annotations

import argparse
import logging

from reportlab.lib.colors import HexColor, black
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    KeepTogether,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from cv_core import (
    PAGE_SIZES,
    CVData,
    Education,
    Job,
    PersonalInfo,
    add_source_arguments,
    escape,
    load_cv,
    marked,
)
from fonts import register_document_fonts

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

# ── font registration ─────────────────────────────────────────────────────────
_substituted = register_document_fonts()
if _substituted:
    logger.warning(
        "Calibri/Arial not installed, using Helvetica for: %s. "
        "The PDF is still fine, just check the page count.",
        ", ".join(_substituted),
    )

# ── colours ───────────────────────────────────────────────────────────────────
C_NAME = black  # template uses pure black for name
C_BLUE = HexColor("#1155CC")  # section headings / links — matches template
C_BODY = black  # template uses pure black for body text
C_MUTED = black  # template uses pure black for contact/location
C_RULE = HexColor("#BDC3C7")

# ── page geometry ─────────────────────────────────────────────────────────────
PAGE_W, PAGE_H = PAGE_SIZES["letter"]  # 612 × 792 pt, switch with --page-size
MARGIN_LEFT = 1 * cm  # 1 cm ≈ 28.35 pt — matches template
MARGIN_RIGHT = 1 * cm
MARGIN_TOP = 1 * cm
MARGIN_BOTTOM = 1 * cm
CONTENT_W = PAGE_W - MARGIN_LEFT - MARGIN_RIGHT

FONT_CALIBRI = "Calibri"
FONT_CALIBRI_BOLD = "Calibri-Bold"
FONT_ARIAL = "Arial"
FONT_ARIAL_BOLD = "Arial-Bold"

# Aliases used in shared `base` dict
FONT_BODY = FONT_CALIBRI
FONT_BOLD = FONT_CALIBRI_BOLD


# ── paragraph styles ──────────────────────────────────────────────────────────
def _styles() -> dict[str, ParagraphStyle]:
    base = dict(fontName=FONT_CALIBRI, textColor=C_BODY, leading=12)
    return {
        # Header — name at 19 pt Calibri regular (NOT bold), centered
        "name": ParagraphStyle(
            "name",
            fontName=FONT_CALIBRI,
            fontSize=19,
            textColor=C_NAME,
            alignment=TA_CENTER,
            leading=24,
            spaceAfter=0,
        ),
        # Header — optional title below name
        "title": ParagraphStyle(
            "title",
            fontName=FONT_CALIBRI,
            fontSize=11,
            textColor=C_MUTED,
            alignment=TA_CENTER,
            leading=14,
            spaceAfter=0,
        ),
        # Header — left column contact info
        "contact_left": ParagraphStyle(
            "contact_left",
            fontName=FONT_CALIBRI,
            fontSize=10,
            textColor=C_MUTED,
            alignment=TA_LEFT,
            leading=12,
        ),
        # Header — right column links
        "contact_right": ParagraphStyle(
            "contact_right",
            fontName=FONT_CALIBRI,
            fontSize=10,
            textColor=C_BLUE,
            alignment=TA_RIGHT,
            leading=12,
        ),
        # Section headings: 14 pt Calibri-Bold, blue
        "section": ParagraphStyle(
            "section",
            fontName=FONT_CALIBRI_BOLD,
            fontSize=14,
            textColor=C_BLUE,
            alignment=TA_LEFT,
            spaceBefore=6,
            spaceAfter=1,
            leading=18,
        ),
        # Job row — role: 11 pt Calibri-Bold
        "role": ParagraphStyle(
            "role",
            fontName=FONT_CALIBRI_BOLD,
            fontSize=11,
            textColor=C_BODY,
            alignment=TA_LEFT,
            leading=14,
        ),
        # Job row — company: 11 pt Arial-Bold
        "company": ParagraphStyle(
            "company",
            fontName=FONT_ARIAL_BOLD,
            fontSize=11,
            textColor=C_BODY,
            alignment=TA_CENTER,
            leading=14,
        ),
        # Job row — dates: 11 pt Arial regular
        "dates": ParagraphStyle(
            "dates",
            fontName=FONT_ARIAL,
            fontSize=11,
            textColor=C_BODY,
            alignment=TA_RIGHT,
            leading=14,
        ),
        # Location line under job header
        "location": ParagraphStyle(
            "location",
            fontName=FONT_CALIBRI,
            fontSize=10,
            textColor=C_MUTED,
            alignment=TA_CENTER,
            leading=13,
        ),
        # Company context paragraph
        "context": ParagraphStyle(
            "context",
            **{**base, "fontSize": 10, "spaceBefore": 3, "spaceAfter": 3},
        ),
        # Bullet points — leftIndent=18 puts continuation at x0=46.3 (matches template)
        "bullet": ParagraphStyle(
            "bullet",
            **{
                **base,
                "fontSize": 10,
                "leftIndent": 18,
                "firstLineIndent": -18,
                "spaceBefore": 1,
                "spaceAfter": 1,
            },
        ),
        "body": ParagraphStyle("body", **{**base, "fontSize": 10}),
        "body_bold": ParagraphStyle(
            "body_bold", **{**base, "fontName": FONT_CALIBRI_BOLD, "fontSize": 10}
        ),
        "tech_label": ParagraphStyle(
            "tech_label",
            **{**base, "fontName": FONT_CALIBRI_BOLD, "fontSize": 10},
        ),
        "summary": ParagraphStyle(
            "summary",
            **{
                **base,
                "fontSize": 10,
                "spaceBefore": 3,
                "spaceAfter": 6,
                "leading": 14,
            },
        ),
        "edu_degree": ParagraphStyle(
            "edu_degree",
            **{**base, "fontName": FONT_CALIBRI_BOLD, "fontSize": 10},
        ),
        "edu_year": ParagraphStyle(
            "edu_year",
            **{**base, "fontSize": 10, "alignment": TA_RIGHT},
        ),
    }


# ── section builders ──────────────────────────────────────────────────────────
def _rule() -> HRFlowable:
    return HRFlowable(
        width="100%",
        thickness=0.75,
        color=C_RULE,
        spaceAfter=4,
        spaceBefore=1,
    )


def _section_heading(title: str, st: dict[str, ParagraphStyle]) -> list:
    return [Paragraph(title, st["section"]), _rule()]


def _build_header(info: PersonalInfo, st: dict[str, ParagraphStyle]) -> list:
    linkedin_text = (
        f'<link href="https://{info.linkedin}" color="#1155CC">{info.linkedin}</link>'
        if info.linkedin
        else ""
    )
    github_text = (
        f'<link href="https://{info.github}" color="#1155CC">{info.github}</link>'
    )
    if info.github:
        linkedin_text = (
            (linkedin_text + "<br/>" + github_text) if linkedin_text else github_text
        )
    right_para = Paragraph(linkedin_text, st["contact_right"])
    name_para = Paragraph(escape(info.name), st["name"])

    # 20/50/30 split: center 50% fits name; right 30% fits LinkedIn URL
    col_w = [CONTENT_W * 0.20, CONTENT_W * 0.50, CONTENT_W * 0.30]

    if info.title:
        # 2-row layout: row0 = location|name|linkedin (MIDDLE), row1 = email|title|phone (TOP)
        # This puts the title directly below the name in the same center column.
        row0 = [
            Paragraph(escape(info.location), st["contact_left"]),
            name_para,
            right_para,
        ]
        row1 = [
            Paragraph(escape(info.email), st["contact_left"]),
            Paragraph(escape(info.title), st["title"]),
            Paragraph(escape(info.phone), st["contact_right"]),
        ]
        data = [row0, row1]
        style = TableStyle(
            [
                ("VALIGN", (0, 0), (-1, 0), "MIDDLE"),
                ("VALIGN", (0, 1), (-1, 1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, 0), 0),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 0),
                ("TOPPADDING", (0, 1), (-1, 1), 1),
                ("BOTTOMPADDING", (0, 1), (-1, 1), 4),
            ]
        )
    else:
        # 1-row layout: location+email stacked in left cell
        left_lines = []
        if info.location:
            left_lines.append(escape(info.location))
        if info.email:
            left_lines.append(escape(info.email))
        if info.phone:
            left_lines.append(escape(info.phone))
        data = [
            [
                Paragraph("<br/>".join(left_lines), st["contact_left"]),
                name_para,
                right_para,
            ]
        ]
        style = TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )

    table = Table(data, colWidths=col_w)
    table.setStyle(style)
    return [table]


def _build_experience(jobs: list[Job], st: dict[str, ParagraphStyle]) -> list:
    elements: list = [*_section_heading("Work Experience", st)]

    for job in jobs:
        role_p = Paragraph(escape(job.role), st["role"])
        company_p = Paragraph(escape(job.company), st["company"])
        dates_p = Paragraph(escape(job.dates), st["dates"])

        # 30/40/30 split: company center 40% avoids wrapping long names
        job_col_w = [CONTENT_W * 0.30, CONTENT_W * 0.40, CONTENT_W * 0.30]
        header_table = Table([[role_p, company_p, dates_p]], colWidths=job_col_w)
        header_table.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )

        job_elements: list = [header_table]

        if job.location:
            job_elements.append(Paragraph(escape(job.location), st["location"]))

        if job.context:
            job_elements.append(Paragraph(marked(job.context), st["context"]))

        for bullet in job.bullets:
            job_elements.append(Paragraph(f"● {marked(bullet)}", st["bullet"]))

        job_elements.append(Spacer(1, 4))
        elements.append(KeepTogether(job_elements[:3]))
        elements.extend(job_elements[3:])

    return elements


def _build_education(
    entries: list[Education], certs: list[str], st: dict[str, ParagraphStyle]
) -> list:
    elements: list = [*_section_heading("Education and Certifications", st)]

    for edu in entries:
        bullet_text = f"● <b>{escape(edu.degree)}</b>, {escape(edu.institution)}"
        degree_p = Paragraph(bullet_text, st["body"])
        year_p = Paragraph(escape(edu.years), st["edu_year"])
        row_table = Table(
            [[degree_p, year_p]],
            colWidths=[CONTENT_W * 0.78, CONTENT_W * 0.22],
        )
        row_table.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 2),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ]
            )
        )
        elements.append(row_table)

    for cert in certs:
        elements.append(
            Paragraph(
                f"● <b>{cert.split('(')[0].strip()}</b>"
                f"{' (' + cert.split('(')[1] if '(' in cert else ''}",
                st["bullet"],
            )
        )

    return elements


def _build_skills(skills: dict[str, str], st: dict[str, ParagraphStyle]) -> list:
    elements: list = [*_section_heading("Technologies and Languages", st)]

    for label, content in skills.items():
        items = content if isinstance(content, str) else ", ".join(content)
        text = f"● <b>{escape(label)}:</b>  {escape(items)}"
        elements.append(Paragraph(text, st["bullet"]))

    return elements


def _build_achievements(certs: list[str], st: dict[str, ParagraphStyle]) -> list:
    elements: list = [*_section_heading("Projects & Achievements", st)]

    for cert in certs:
        if "(" in cert:
            bold_part, rest = cert.split("(", 1)
            text = f"● <b>{escape(bold_part.strip())}</b> ({escape(rest)}"
        else:
            text = f"● <b>{escape(cert)}</b>"
        elements.append(Paragraph(text, st["bullet"]))

    return elements


# ── document builder ──────────────────────────────────────────────────────────
class _CVDoc(BaseDocTemplate):
    """BaseDocTemplate with Frame padding=0 so content aligns with the page margins."""

    def __init__(self, filename: str, **kwargs):
        BaseDocTemplate.__init__(self, filename, **kwargs)
        frame = Frame(
            self.leftMargin,
            self.bottomMargin,
            self.width,
            self.height,
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
            id="normal",
        )
        self.addPageTemplates([PageTemplate(id="main", frames=[frame])])


def build_cv(data: CVData, output_path: str) -> None:
    st = _styles()

    doc = _CVDoc(
        output_path,
        pagesize=(PAGE_W, PAGE_H),
        leftMargin=MARGIN_LEFT,
        rightMargin=MARGIN_RIGHT,
        topMargin=MARGIN_TOP,
        bottomMargin=MARGIN_BOTTOM,
        title=f"{data.personal.name} - CV",
        author=data.personal.name,
        subject=data.personal.title or "Curriculum Vitae",
    )

    story: list = []

    story.extend(_build_header(data.personal, st))
    story.append(Spacer(1, 4 * mm))

    if data.summary:
        story.extend(_section_heading("Summary", st))
        story.append(Paragraph(marked(data.summary), st["summary"]))

    if data.experience:
        story.extend(_build_experience(data.experience, st))

    if data.education or data.certifications:
        story.extend(_build_education(data.education, [], st))

    if data.skills:
        story.extend(_build_skills(data.skills, st))

    if data.certifications:
        story.extend(_build_achievements(data.certifications, st))

    doc.build(story)
    logger.info("CV saved to: %s", output_path)


# ── CLI ───────────────────────────────────────────────────────────────────────
def set_page_size(name: str) -> None:
    """Switch the page size before building. Widths are read at build time."""
    global PAGE_W, PAGE_H, CONTENT_W
    PAGE_W, PAGE_H = PAGE_SIZES[name]
    CONTENT_W = PAGE_W - MARGIN_LEFT - MARGIN_RIGHT


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a CV as a PDF (template layout)")
    add_source_arguments(parser)
    args = parser.parse_args()
    set_page_size(args.page_size)
    build_cv(load_cv(args), args.output)


if __name__ == "__main__":
    main()
