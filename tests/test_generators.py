"""End-to-end checks: render real PDFs, then read the text back.

A page count proves nothing about content. These tests do what the README tells
a person to do by hand: generate, extract the text, and look for what should
and should not be there.
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

import fitz
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cv_core import CVDataError, parse_cv_data  # noqa: E402

CV_LAYOUTS = ["generate_cv.py", "generate_cv_scan.py"]
SPECIAL = "Led R&D at AT&T scale, latency <5ms, **bold part** kept."


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(ROOT / script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def pdf_text(path: Path) -> str:
    with fitz.open(path) as doc:
        return " ".join(" ".join(page.get_text() for page in doc).split())


def example_cv() -> dict:
    return json.loads((ROOT / "examples" / "cv-data.example.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("layout", CV_LAYOUTS)
def test_sample_renders(layout: str, tmp_path: Path) -> None:
    out = tmp_path / "sample.pdf"
    result = run(layout, "--sample", "--output", str(out))
    assert result.returncode == 0, result.stderr
    text = pdf_text(out)
    assert "Your Name" in text
    assert "**" not in text


@pytest.mark.parametrize("layout", CV_LAYOUTS)
def test_example_renders(layout: str, tmp_path: Path) -> None:
    out = tmp_path / "example.pdf"
    result = run(layout, "--file", str(ROOT / "examples" / "cv-data.example.json"), "--output", str(out))
    assert result.returncode == 0, result.stderr
    assert "Your Name" in pdf_text(out)


@pytest.mark.parametrize("layout", CV_LAYOUTS)
def test_special_characters_survive(layout: str, tmp_path: Path) -> None:
    """Regression: the template layout once printed "R&D;" and "AT&T;"."""
    data = example_cv()
    data["experience"][0]["bullets"] = [SPECIAL]
    data["skills"] = {"Research & development": "A&B testing"}
    src = tmp_path / "cv-data.json"
    src.write_text(json.dumps(data), encoding="utf-8")
    out = tmp_path / "cv.pdf"
    result = run(layout, "--file", str(src), "--output", str(out))
    assert result.returncode == 0, result.stderr
    text = pdf_text(out)
    assert "R&D at AT&T scale" in text
    assert "<5ms" in text
    assert "Research & development" in text
    assert "&;" not in text
    assert "**" not in text


@pytest.mark.parametrize("layout", CV_LAYOUTS)
def test_a4_page_size(layout: str, tmp_path: Path) -> None:
    out = tmp_path / "a4.pdf"
    result = run(layout, "--sample", "--page-size", "a4", "--output", str(out))
    assert result.returncode == 0, result.stderr
    with fitz.open(out) as doc:
        width, height = doc[0].rect.width, doc[0].rect.height
    assert (round(width), round(height)) == (595, 842)


@pytest.mark.parametrize("layout", CV_LAYOUTS)
def test_bad_data_gives_a_readable_error(layout: str, tmp_path: Path) -> None:
    data = example_cv()
    data["personal"]["emial"] = data["personal"].pop("email")
    src = tmp_path / "cv-data.json"
    src.write_text(json.dumps(data), encoding="utf-8")
    result = run(layout, "--file", str(src), "--output", str(tmp_path / "x.pdf"))
    assert result.returncode != 0
    assert "emial" in result.stderr
    assert "Traceback" not in result.stderr


def test_validation_messages_name_the_problem() -> None:
    with pytest.raises(CVDataError, match="personal"):
        parse_cv_data({"summary": "x"})
    with pytest.raises(CVDataError, match=r"experience\[0\].*dates"):
        parse_cv_data({"personal": {"name": "A"}, "experience": [{"role": "r", "company": "c"}]})
    with pytest.raises(CVDataError, match="bullets"):
        parse_cv_data(
            {
                "personal": {"name": "A"},
                "experience": [{"role": "r", "company": "c", "dates": "d", "bullets": "one"}],
            }
        )
    with pytest.raises(CVDataError, match="Unknown top-level"):
        parse_cv_data({"personal": {"name": "A"}, "experiance": []})


def test_comment_keys_are_ignored() -> None:
    data = parse_cv_data({"_comment": "note", "personal": {"name": "A", "_why": "x"}})
    assert data.personal.name == "A"


def test_cover_letter_renders_and_escapes(tmp_path: Path) -> None:
    src = tmp_path / "letter.txt"
    src.write_text(
        "Your Name\nCity, Country\nyou@example.com\n\n"
        "Dear R&D Team,\n\nWe cut latency to <5ms at AT&T.\n\nSincerely,\n\nYour Name\n",
        encoding="utf-8",
    )
    out = tmp_path / "letter.pdf"
    result = run("generate_cover_letter.py", "--file", str(src), "--output", str(out))
    assert result.returncode == 0, result.stderr
    text = pdf_text(out)
    assert "Dear R&D Team" in text
    assert "<5ms at AT&T" in text
    assert "&;" not in text


def test_example_cover_letter_renders(tmp_path: Path) -> None:
    out = tmp_path / "example-letter.pdf"
    result = run(
        "generate_cover_letter.py",
        "--file",
        str(ROOT / "examples" / "cover-letter.example.txt"),
        "--output",
        str(out),
    )
    assert result.returncode == 0, result.stderr
    with fitz.open(out) as doc:
        assert doc.page_count == 1


def test_cover_letter_rejects_prose_letterhead(tmp_path: Path) -> None:
    """Regression: a letter that opens with prose renders its first paragraph as the name."""
    src = tmp_path / "bad.txt"
    src.write_text(
        "I am writing to apply for the senior engineer role because I have built similar systems.\n\n"
        "Sincerely,\n\nYour Name\n",
        encoding="utf-8",
    )
    result = run("generate_cover_letter.py", "--file", str(src), "--output", str(tmp_path / "bad.pdf"))
    assert result.returncode != 0
    assert "letterhead" in result.stderr


def test_profile_example_renders(tmp_path: Path) -> None:
    out = tmp_path / "profile.pdf"
    result = run(
        "generate_company_profile.py",
        "--file",
        str(ROOT / "examples" / "profile-data.example.json"),
        "--output",
        str(out),
    )
    assert result.returncode == 0, result.stderr
    assert out.stat().st_size > 0


def test_tracker_reads_status(tmp_path: Path) -> None:
    position = tmp_path / "Acme" / "2026-03-04 - Engineer"
    position.mkdir(parents=True)
    (position / "job-posting.txt").write_text(
        "GIVEN: 2026-03-04\nLINK: https://example.com/job\nSTATUS: sent 2026-03-05\n",
        encoding="utf-8",
    )
    (position / "Your Name CV.pdf").write_bytes(b"%PDF-1.4")
    result = run("build_tracker.py", "--root", str(tmp_path))
    assert result.returncode == 0, result.stderr
    with open(tmp_path / "Job Applications.csv", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    assert rows[0]["Company"] == "Acme"
    assert rows[0]["Position"] == "Engineer"
    assert rows[0]["Status"] == "sent 2026-03-05"
    assert rows[0]["CV"] == "yes"
