"""Generate a CV PDF in the "scan-first" layout.

An alternative to generate_cv.py. Same cv-data.json, different rendering.

Where generate_cv.py reproduces the established template (blue headings, summary
first, skills last, plain body text), this one follows the layout that recruiters
skim: skills at the top as scannable lists, black rules, and bolding so the eye
lands on the right words without reading the sentence. What gets bolded is chosen
by the author: wrap it in **double asterisks** in cv-data.json. Figures are bolded
automatically.

Both scripts read the same JSON, so any company folder can be rendered either way.

Usage:
    python generate_cv_scan.py --output "Company/Your Name CV.pdf" --file "Company/cv-data.json"
    python generate_cv_scan.py --output "sample-scan.pdf" --sample

Options:
    --no-summary          drop the summary block (skills become the first section)
    --no-emphasis         render body text plain, ignoring ** ** and figures
    --underline-numbers   underline figures as well as bolding them
"""

from __future__ import annotations

import argparse
import logging
import re
from dataclasses import dataclass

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

logging.basicConfig(level=logging.INFO, format="%(message)s")
from cv_core import (
    MARKED_RE,
    PAGE_SIZES,
    CVData,
    Education,
    Job,
    PersonalInfo,
    add_source_arguments,
    escape,
    load_cv,
)
from fonts import register_document_fonts

logger = logging.getLogger(__name__)

# ── font registration ─────────────────────────────────────────────────────────
_substituted = register_document_fonts()
if _substituted:
    logger.warning(
        "Calibri not installed, using Helvetica for: %s. "
        "The PDF is still fine, just check the page count.",
        ", ".join(_substituted),
    )

FONT_BODY = "Calibri"
FONT_BOLD = "Calibri-Bold"
FONT_ITALIC = "Calibri-Italic"

# ── colours ───────────────────────────────────────────────────────────────────
C_BODY = black
C_LINK = HexColor("#1155CC")
C_MUTED = HexColor("#444444")
C_RULE = black  # solid black rule under section headings

# ── page geometry ─────────────────────────────────────────────────────────────
PAGE_W, PAGE_H = PAGE_SIZES["letter"]  # switch with --page-size
MARGIN_LEFT = 1.1 * cm
MARGIN_RIGHT = 1.1 * cm
MARGIN_TOP = 1 * cm
MARGIN_BOTTOM = 1 * cm
CONTENT_W = PAGE_W - MARGIN_LEFT - MARGIN_RIGHT


# ── emphasis ──────────────────────────────────────────────────────────────────
# Emphasis is authored, not guessed. Wrap anything worth a skim-reader's eye in
# **double asterisks** in cv-data.json and it renders bold. There is deliberately
# no list of "important technologies": a dictionary bolds a term because it is in
# the list, which is not the same as the term mattering in that sentence.
_MARKED_RE = MARKED_RE

# A figure: digits, optional separators or decimals, optional magnitude suffix.
_NUMBER = (
    r"\d[\d,]*(?:\.\d+)?\s*(?:%|\+|x\b|M\b|K\b|B\b|million\b|billion\b|thousand\b)?"
)

_EMPHASIS_RE = re.compile(
    rf"(?P<num>(?<![\w.]) (?: {_NUMBER} ))",
    re.IGNORECASE | re.VERBOSE,
)

# Bare years ("2016", "2025") read as dates, not achievements. Leave them alone.
_YEAR_RE = re.compile(r"^(?:19|20)\d{2}$")

# Split on markup so emphasis never fires inside <b> or <link href="...">.
_TAG_SPLIT_RE = re.compile(r"(<[^>]+>)")

def emphasise(text: str, enabled: bool = True, underline_numbers: bool = False) -> str:
    """Bold what the author marked, plus figures, so a skim-reader lands on it.

    Emphasis is authored rather than inferred. ``**like this**`` in the source
    text renders bold; nothing else is bolded on the strength of being a
    recognised technology name.

    Args:
        text: Body text, which may already contain reportlab inline markup.
        enabled: When False, only escaping is applied and no markup is added.
        underline_numbers: Underline figures in addition to bolding them.

    Returns:
        The text with ``<b>`` (and optionally ``<u>``) markup inserted around
        marked spans and numeric figures.
    """
    text = escape(text)
    if not enabled:
        # Markers are authoring syntax, never content: strip them either way.
        return _MARKED_RE.sub(lambda m: m.group("marked"), text)

    text = _MARKED_RE.sub(lambda m: f"<b>{m.group('marked')}</b>", text)

    def replace(match: re.Match[str]) -> str:
        raw = match.group("num")
        # "up to 9, technical direction" must not bold the comma along with the 9.
        token = raw.strip().rstrip(",.")
        if not token or _YEAR_RE.match(token):
            return raw
        trailing = raw[raw.index(token) + len(token) :]
        inner = f"<u>{token}</u>" if underline_numbers else token
        return f"<b>{inner}</b>{trailing}"

    # Odd indices from the split are tags; only transform the text between them.
    # Depth tracking keeps a figure inside a marked span from nesting <b> in <b>.
    parts = _TAG_SPLIT_RE.split(text)
    depth = 0
    for index, part in enumerate(parts):
        if index % 2:
            if part.startswith("<b"):
                depth += 1
            elif part.startswith("</b"):
                depth = max(0, depth - 1)
            continue
        if depth == 0:
            parts[index] = _EMPHASIS_RE.sub(replace, part)
    return "".join(parts)


# ── paragraph styles ──────────────────────────────────────────────────────────
def build_styles() -> dict[str, ParagraphStyle]:
    """Build the paragraph styles used across the scan-first layout.

    Returns:
        A mapping of style name to configured ``ParagraphStyle``.
    """
    base = dict(fontName=FONT_BODY, textColor=C_BODY, leading=12)
    return {
        "name": ParagraphStyle(
            "name",
            fontName=FONT_BODY,
            fontSize=19,
            alignment=TA_CENTER,
            leading=22,
            spaceAfter=0,
        ),
        "title": ParagraphStyle(
            "title",
            fontName=FONT_BOLD,
            fontSize=11.5,
            alignment=TA_CENTER,
            leading=14,
            spaceAfter=1,
        ),
        "links": ParagraphStyle(
            "links",
            fontName=FONT_BODY,
            fontSize=10,
            textColor=C_LINK,
            alignment=TA_CENTER,
            leading=13,
        ),
        "contact": ParagraphStyle(
            "contact",
            fontName=FONT_BODY,
            fontSize=9.5,
            textColor=C_MUTED,
            alignment=TA_CENTER,
            leading=12,
        ),
        # Section headings: uppercase, black, with a solid rule beneath.
        "section": ParagraphStyle(
            "section",
            fontName=FONT_BOLD,
            fontSize=10,
            textColor=C_BODY,
            alignment=TA_LEFT,
            spaceBefore=7,
            spaceAfter=0,
            leading=12,
        ),
        "role": ParagraphStyle(
            "role", fontName=FONT_BOLD, fontSize=10.5, alignment=TA_LEFT, leading=13
        ),
        "domain": ParagraphStyle(
            "domain",
            fontName=FONT_BODY,
            fontSize=10.5,
            textColor=C_MUTED,
            alignment=TA_CENTER,
            leading=13,
        ),
        "dates": ParagraphStyle(
            "dates", fontName=FONT_BOLD, fontSize=10.5, alignment=TA_RIGHT, leading=13
        ),
        "context": ParagraphStyle(
            "context",
            **{
                **base,
                "fontName": FONT_ITALIC,
                "fontSize": 9,
                "textColor": C_MUTED,
                "spaceBefore": 1,
                "spaceAfter": 2,
            },
        ),
        "bullet": ParagraphStyle(
            "bullet",
            **{
                **base,
                "fontSize": 10,
                "leftIndent": 12,
                "firstLineIndent": -12,
                "spaceBefore": 1.5,
                "spaceAfter": 0,
                "leading": 12.5,
            },
        ),
        "skill": ParagraphStyle(
            "skill",
            **{
                **base,
                "fontSize": 9.5,
                "leftIndent": 12,
                "firstLineIndent": -12,
                "spaceBefore": 1.5,
                "spaceAfter": 0,
                "leading": 12,
            },
        ),
        "summary": ParagraphStyle(
            "summary",
            **{
                **base,
                "fontSize": 10,
                "spaceBefore": 3,
                "spaceAfter": 2,
                "leading": 13,
            },
        ),
        "edu": ParagraphStyle(
            "edu",
            **{
                **base,
                "fontSize": 9.5,
                "leftIndent": 12,
                "firstLineIndent": -12,
                "spaceBefore": 1.5,
                "leading": 12,
            },
        ),
        "edu_year": ParagraphStyle(
            "edu_year", **{**base, "fontSize": 9.5, "alignment": TA_RIGHT}
        ),
    }


# ── options ─────────────────────────────────────────────────────────────────
@dataclass
class Options:
    """Rendering switches exposed on the command line."""

    emphasis: bool = True
    underline_numbers: bool = False
    show_summary: bool = True


# ── section builders ──────────────────────────────────────────────────────────
def section_heading(title: str, st: dict[str, ParagraphStyle]) -> list:
    """Return an uppercase section heading followed by a solid black rule.

    Args:
        title: Heading text, uppercased on render.
        st: Style map from :func:`build_styles`.

    Returns:
        The flowables making up the heading.
    """
    return [
        Paragraph(title.upper(), st["section"]),
        HRFlowable(
            width="100%", thickness=1, color=C_RULE, spaceBefore=1.5, spaceAfter=3
        ),
    ]


def build_header(info: PersonalInfo, st: dict[str, ParagraphStyle]) -> list:
    """Build the centred header: name, title, profile links, contact line.

    Args:
        info: The contact block.
        st: Style map from :func:`build_styles`.

    Returns:
        The flowables making up the header.
    """
    elements: list = [Paragraph(escape(info.name), st["name"])]
    if info.title:
        elements.append(Paragraph(escape(info.title), st["title"]))

    links = []
    if info.linkedin:
        links.append(f'<link href="https://{info.linkedin}">LinkedIn</link>')
    if info.github:
        links.append(f'<link href="https://{info.github}">GitHub</link>')
    if info.stackoverflow:
        links.append(f'<link href="https://{info.stackoverflow}">Stack Overflow</link>')
    if links:
        elements.append(Paragraph("&nbsp;|&nbsp; ".join(links), st["links"]))

    contact = [part for part in (info.location, info.email, info.phone) if part]
    if contact:
        elements.append(Paragraph(" &nbsp;·&nbsp; ".join(contact), st["contact"]))

    return elements


def format_skill_items(content: str | list[str]) -> str:
    """Render a skills value: lists become semicolon-separated, prose passes through.

    Args:
        content: Either a list of skill items or a prose string.

    Returns:
        A single line of skill text.
    """
    if isinstance(content, (list, tuple)):
        return "; ".join(str(item).strip().rstrip(";") for item in content)
    return str(content).strip()


def build_skills(
    skills: dict[str, str | list[str]], st: dict[str, ParagraphStyle], opt: Options
) -> list:
    """Build the skills section, which leads the page in this layout.

    Args:
        skills: Category label to items, as string or list.
        st: Style map from :func:`build_styles`.
        opt: Rendering switches.

    Returns:
        The flowables making up the section.
    """
    elements: list = [*section_heading("Skills and Tools", st)]
    for label, content in skills.items():
        items = emphasise(
            format_skill_items(content), opt.emphasis, opt.underline_numbers
        )
        elements.append(Paragraph(f"● <b>{escape(label)}:</b> {items}", st["skill"]))
    return elements


def build_experience(
    jobs: list[Job], st: dict[str, ParagraphStyle], opt: Options
) -> list:
    """Build the employment section in reverse-chronological order.

    Args:
        jobs: Roles, most recent first. Order is taken as given.
        st: Style map from :func:`build_styles`.
        opt: Rendering switches.

    Returns:
        The flowables making up the section.
    """
    elements: list = [*section_heading("Employment", st)]

    for job in jobs:
        centre = job.domain or job.company
        header = Table(
            [
                [
                    Paragraph(escape(job.role), st["role"]),
                    Paragraph(escape(centre), st["domain"]),
                    Paragraph(escape(job.dates), st["dates"]),
                ]
            ],
            colWidths=[CONTENT_W * 0.31, CONTENT_W * 0.42, CONTENT_W * 0.27],
        )
        header.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )

        job_elements: list = [header]

        # When `domain` takes the centre slot the company name still needs saying.
        subtitle = [
            part for part in (job.company if job.domain else "", job.location) if part
        ]
        if subtitle:
            job_elements.append(Paragraph(escape(" · ".join(subtitle)), st["context"]))
        if job.context:
            job_elements.append(Paragraph(escape(job.context), st["context"]))

        for bullet in job.bullets:
            job_elements.append(
                Paragraph(
                    f"● {emphasise(bullet, opt.emphasis, opt.underline_numbers)}",
                    st["bullet"],
                )
            )

        job_elements.append(Spacer(1, 3))
        # Keep the job header with its first bullet; let the rest flow.
        elements.append(KeepTogether(job_elements[:3]))
        elements.extend(job_elements[3:])

    return elements


def build_education(
    entries: list[Education], certs: list[str], st: dict[str, ParagraphStyle]
) -> list:
    """Build the education and certifications section.

    Args:
        entries: Degree entries.
        certs: Certification lines, optionally with a parenthesised year.
        st: Style map from :func:`build_styles`.

    Returns:
        The flowables making up the section.
    """
    elements: list = [*section_heading("Education and Certifications", st)]

    for edu in entries:
        row = Table(
            [
                [
                    Paragraph(
                        f"● <b>{escape(edu.degree)}</b>, {escape(edu.institution)}",
                        st["edu"],
                    ),
                    Paragraph(escape(edu.years), st["edu_year"]),
                ]
            ],
            colWidths=[CONTENT_W * 0.80, CONTENT_W * 0.20],
        )
        row.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 1.5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
                ]
            )
        )
        elements.append(row)

    for cert in certs:
        name, _, rest = cert.partition("(")
        tail = f" ({rest}" if rest else ""
        elements.append(
            Paragraph(f"● <b>{escape(name.strip())}</b>{escape(tail)}", st["edu"])
        )

    return elements


# ── document builder ──────────────────────────────────────────────────────────
class CVDoc(BaseDocTemplate):
    """Document template with Frame padding=0 so content aligns with the margins."""

    def __init__(self, filename: str, **kwargs) -> None:
        """Set up a single full-page frame.

        Args:
            filename: Output PDF path.
            **kwargs: Passed through to ``BaseDocTemplate``.
        """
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


def build_cv(data: CVData, output_path: str, opt: Options | None = None) -> None:
    """Render the CV to a PDF in the scan-first layout.

    Section order is header, summary, skills, employment, education. Skills sit
    above employment here, which is the main structural difference from
    generate_cv.py.

    Args:
        data: Parsed CV content.
        output_path: Where to write the PDF.
        opt: Rendering switches. Defaults to emphasis on, summary shown.
    """
    opt = opt or Options()
    st = build_styles()

    doc = CVDoc(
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
    story.extend(build_header(data.personal, st))
    story.append(Spacer(1, 2 * mm))

    if data.summary and opt.show_summary:
        story.extend(section_heading("Summary", st))
        story.append(
            Paragraph(
                emphasise(data.summary, opt.emphasis, opt.underline_numbers),
                st["summary"],
            )
        )

    if data.skills:
        story.extend(build_skills(data.skills, st, opt))

    if data.experience:
        story.extend(build_experience(data.experience, st, opt))

    if data.education or data.certifications:
        story.extend(build_education(data.education, data.certifications, st))

    doc.build(story)
    logger.info("CV saved to: %s", output_path)


# ── CLI ───────────────────────────────────────────────────────────────────────
def set_page_size(name: str) -> None:
    """Switch the page size before building. Widths are read at build time."""
    global PAGE_W, PAGE_H, CONTENT_W
    PAGE_W, PAGE_H = PAGE_SIZES[name]
    CONTENT_W = PAGE_W - MARGIN_LEFT - MARGIN_RIGHT


def main() -> None:
    """Parse arguments and render the CV."""
    parser = argparse.ArgumentParser(
        description="Generate a CV as a PDF in the scan-first layout"
    )
    add_source_arguments(parser)
    parser.add_argument("--no-summary", action="store_true", help="Drop the summary block")
    parser.add_argument(
        "--no-emphasis", action="store_true", help="No bolding of marked text and figures"
    )
    parser.add_argument(
        "--underline-numbers", action="store_true", help="Underline figures too"
    )
    args = parser.parse_args()
    set_page_size(args.page_size)
    opt = Options(
        emphasis=not args.no_emphasis,
        underline_numbers=args.underline_numbers,
        show_summary=not args.no_summary,
    )
    build_cv(load_cv(args), args.output, opt)


if __name__ == "__main__":
    main()
