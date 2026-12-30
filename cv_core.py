"""Shared core for the CV generators: data model, validation, loading and text.

Both layouts (generate_cv.py and generate_cv_scan.py) read the same cv-data.json.
Keeping the model and the text handling here means a fix lands in both at once:
the two layouts used to carry their own copies, and they drifted (one escaped
ampersands and the other printed "R&D;").
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field, fields
from pathlib import Path

from reportlab.lib.pagesizes import A4, letter

PAGE_SIZES: dict[str, tuple[float, float]] = {"letter": letter, "a4": A4}


# ── data model ────────────────────────────────────────────────────────────────
@dataclass
class PersonalInfo:
    """Contact block printed at the top of every CV."""

    name: str
    email: str = ""
    linkedin: str = ""
    location: str = ""
    title: str = ""
    github: str = ""
    phone: str = ""
    stackoverflow: str = ""


@dataclass
class Job:
    """One role in the employment history.

    ``domain`` is a short tag shown on the role line by the scan layout only;
    the template layout ignores it, so one file works in both.
    """

    role: str
    company: str
    dates: str
    bullets: list[str] = field(default_factory=list)
    location: str = ""
    context: str = ""
    domain: str = ""


@dataclass
class Education:
    """A degree entry."""

    degree: str
    institution: str
    years: str = ""


@dataclass
class CVData:
    """Everything a rendered CV needs. Mirrors the cv-data.json schema."""

    personal: PersonalInfo
    experience: list[Job] = field(default_factory=list)
    education: list[Education] = field(default_factory=list)
    skills: dict[str, str | list[str]] = field(default_factory=dict)
    certifications: list[str] = field(default_factory=list)
    summary: str = ""


TOP_LEVEL_KEYS = {
    "personal",
    "summary",
    "experience",
    "education",
    "skills",
    "certifications",
}


class CVDataError(ValueError):
    """cv-data.json does not match the expected shape. The message says where."""


def _names(cls: type) -> set[str]:
    return {f.name for f in fields(cls)}


def _required(cls: type) -> list[str]:
    from dataclasses import MISSING

    return [
        f.name
        for f in fields(cls)
        if f.default is MISSING and f.default_factory is MISSING
    ]


def _build(cls: type, raw: object, where: str):
    """Build one dataclass from a JSON object, with errors a person can act on.

    Keys starting with an underscore (such as ``_comment``) are notes and are
    ignored.
    """
    if not isinstance(raw, dict):
        raise CVDataError(f"{where} should be an object {{...}}, got {type(raw).__name__}")
    data = {k: v for k, v in raw.items() if not k.startswith("_")}
    unknown = sorted(set(data) - _names(cls))
    if unknown:
        allowed = ", ".join(sorted(_names(cls)))
        raise CVDataError(
            f"{where} has unknown field(s): {', '.join(unknown)}. "
            f"Allowed: {allowed}. Check the spelling."
        )
    missing = [k for k in _required(cls) if not str(data.get(k, "")).strip()]
    if missing:
        raise CVDataError(f"{where} is missing required field(s): {', '.join(missing)}")
    for key, value in data.items():
        if key == "bullets":
            if not isinstance(value, list) or not all(isinstance(b, str) for b in value):
                raise CVDataError(f"{where}.bullets should be a list of strings")
        elif not isinstance(value, str):
            raise CVDataError(f"{where}.{key} should be text, got {type(value).__name__}")
    return cls(**data)


def parse_cv_data(raw: object) -> CVData:
    """Validate a decoded cv-data.json and convert it to :class:`CVData`.

    Raises:
        CVDataError: With the path of the first problem, e.g.
            ``experience[1] is missing required field(s): dates``.
    """
    if not isinstance(raw, dict):
        raise CVDataError("cv-data.json should contain one JSON object {...}")
    data = {k: v for k, v in raw.items() if not k.startswith("_")}
    unknown = sorted(set(data) - TOP_LEVEL_KEYS)
    if unknown:
        raise CVDataError(
            f"Unknown top-level field(s): {', '.join(unknown)}. "
            f"Allowed: {', '.join(sorted(TOP_LEVEL_KEYS))}."
        )
    if "personal" not in data:
        raise CVDataError('Missing the "personal" block (name, email, linkedin, ...)')

    for key in ("experience", "education", "certifications"):
        if not isinstance(data.get(key, []), list):
            raise CVDataError(f"{key} should be a list [...]")
    skills = data.get("skills", {})
    if not isinstance(skills, dict):
        raise CVDataError('skills should be an object like {"Category": "a, b, c"}')
    for label, items in skills.items():
        ok = isinstance(items, str) or (
            isinstance(items, list) and all(isinstance(i, str) for i in items)
        )
        if not ok:
            raise CVDataError(f'skills["{label}"] should be text or a list of strings')
    certs = data.get("certifications", [])
    if not all(isinstance(c, str) for c in certs):
        raise CVDataError("certifications should be a list of strings")
    if not isinstance(data.get("summary", ""), str):
        raise CVDataError("summary should be text")

    return CVData(
        personal=_build(PersonalInfo, data["personal"], "personal"),
        experience=[
            _build(Job, j, f"experience[{i}]") for i, j in enumerate(data.get("experience", []))
        ],
        education=[
            _build(Education, e, f"education[{i}]")
            for i, e in enumerate(data.get("education", []))
        ],
        skills=skills,
        certifications=certs,
        summary=data.get("summary", ""),
    )


# ── text ──────────────────────────────────────────────────────────────────────
# A bare & breaks reportlab's paragraph parser, and < starts a tag. Existing
# entities (&amp;, &nbsp;) must survive.
_BARE_AMP_RE = re.compile(r"&(?!#?\w+;)")
_LT_RE = re.compile(r"<(?![/a-zA-Z])")

# Authored emphasis: **like this** renders bold in both layouts.
MARKED_RE = re.compile(r"\*\*(?P<marked>.+?)\*\*", re.DOTALL)


def escape(text: str) -> str:
    """Make plain text safe for a reportlab Paragraph.

    Escapes bare ampersands and a ``<`` that cannot start a tag (as in "<5ms").
    """
    return _LT_RE.sub("&lt;", _BARE_AMP_RE.sub("&amp;", text or ""))


def marked(text: str) -> str:
    """Escape text, then render ``**marked**`` spans as bold."""
    return MARKED_RE.sub(lambda m: f"<b>{m.group('marked')}</b>", escape(text))


# ── command line ──────────────────────────────────────────────────────────────
def add_source_arguments(parser: argparse.ArgumentParser) -> None:
    """The options every CV generator shares."""
    parser.add_argument("--output", required=True, help="Output .pdf filename")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--file", help="Path to cv-data.json")
    source.add_argument("--json", help="CV data as a JSON string")
    source.add_argument("--sample", action="store_true", help="Render the built-in sample")
    parser.add_argument(
        "--page-size",
        choices=sorted(PAGE_SIZES),
        default="letter",
        help="Paper size (default: letter; most countries outside North America use a4)",
    )


def load_cv(args: argparse.Namespace) -> CVData:
    """Load and validate the CV named on the command line, or exit with a clear message."""
    try:
        if args.sample:
            raw = SAMPLE_CV_RAW
        elif args.file:
            path = Path(args.file)
            if not path.is_file():
                sys.exit(f"Error: file not found: {path}")
            raw = json.loads(path.read_text(encoding="utf-8"))
        elif args.json:
            raw = json.loads(args.json)
        else:
            sys.exit("Error: provide --file, --json or --sample")
        return parse_cv_data(raw)
    except json.JSONDecodeError as exc:
        sys.exit(f"Error: not valid JSON (line {exc.lineno}, column {exc.colno}): {exc.msg}")
    except CVDataError as exc:
        sys.exit(f"Error in CV data: {exc}")


# ── sample CV ─────────────────────────────────────────────────────────────────
# Used by --sample in both layouts. It shows the shape of the JSON and proves
# the install works. Real content belongs in an application folder as
# cv-data.json, built from background.md.
SAMPLE_CV_RAW: dict = {
    "personal": {
        "name": "Your Name",
        "title": "Your Current Job Title",
        "location": "City, Country",
        "email": "you@example.com",
        "linkedin": "linkedin.com/in/yourhandle",
        "github": "github.com/yourhandle",
        "phone": "+00 000 000 000",
    },
    "summary": (
        "One paragraph about your career: how long you have been doing this, "
        "the arc from your first role to your current one, two or three builds "
        "you are known for, and what you are responsible for today. Written the "
        "way you would say it out loud, not the way a job description reads."
    ),
    "experience": [
        {
            "role": "Your Current Role",
            "company": "Current Employer",
            "domain": "Payroll software",
            "dates": "Mon Year–present",
            "location": "City, Country",
            "context": "One sentence on what this employer does and how big it is.",
            "bullets": [
                "**What you built or led**, at what scale, with the number that makes it real.",
                "A second thing you own, and why it mattered. One idea per bullet.",
                "Team size, scope, or responsibility if you lead people.",
            ],
        },
        {
            "role": "A Previous Role",
            "company": "Previous Employer",
            "dates": "Mon Year–Mon Year",
            "location": "City, Country",
            "bullets": [
                "The project this role is remembered for, with its result as a rate or a before-and-after pair.",
                "A second project, ideally in a different area, to show range.",
            ],
        },
    ],
    "education": [
        {
            "degree": "B.Sc. Your Field",
            "institution": "Your University, Country",
            "years": "Year–Year",
        }
    ],
    "skills": {
        "Category One": ["tool", "tool", "tool"],
        "Category Two": "tool, tool, tool",
        "Languages": "language, language",
    },
    "certifications": ["Certification Name (Year)"],
}
