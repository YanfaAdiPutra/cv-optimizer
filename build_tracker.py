"""Rebuild "Job Applications.csv" from the folder structure.

Layout this reads:

    [Company]/[YYYY-MM-DD - Position]/
        job-posting.txt     first two lines are "GIVEN: <date>" and "LINK: <url>",
                            plus an optional "STATUS: <text>" line you update
                            yourself (not sent / sent / rejected / interview / offer)
        <Your Name> CV.pdf
        Cover Letter - *.pdf
        Answers - * / Application Message - * / Outreach * / Motivation *

Nothing is hardcoded: a new application appears in the tracker the moment its folder
exists. Postings that were reviewed and skipped (no folder) live in
_skipped-postings.json and are listed in a second block.

Usage:
    python build_tracker.py                 # tracks the folder this script is in
    python build_tracker.py --root PATH     # tracks another folder
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re


NOT_COMPANIES = {"__pycache__", "site", "examples", "_build"}
POSITION_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}) - (.+)$")


def read_header(folder: str) -> tuple[str, str, str, str]:
    """Return the given date, link, status and any no-link note from job-posting.txt.

    Args:
        folder: Absolute path of a position folder.

    Returns:
        A (given, link, status, note) tuple; empty strings where the file says
        nothing.
    """
    path = os.path.join(folder, "job-posting.txt")
    if not os.path.exists(path):
        return "", "", "", "job-posting.txt missing"
    text = io.open(path, encoding="utf-8", errors="replace").read()
    given = re.search(r"^GIVEN:\s*(\S+)", text, re.M)
    link = re.search(r"^LINK:\s*(\S+)", text, re.M)
    status = re.search(r"^STATUS:\s*(.+)$", text, re.M)
    note = re.search(r"^No public link:\s*(.+)$", text, re.M)
    url = link.group(1) if link else ""
    return (
        given.group(1) if given else "",
        "" if url == "none" else url,
        status.group(1).strip() if status else "",
        note.group(1).strip() if note else "",
    )


def has(files: list[str], pattern: str) -> str:
    """Return "yes" when any filename matches the pattern.

    Args:
        files: Filenames in the position folder.
        pattern: Regular expression to test against each filename.

    Returns:
        "yes" or an empty string.
    """
    return "yes" if any(re.search(pattern, f, re.I) for f in files) else ""


def main(root: str | None = None) -> None:
    """Walk the company folders under root and write the tracker there."""
    BASE = os.path.abspath(root or os.path.dirname(os.path.abspath(__file__)))
    OUT = os.path.join(BASE, "Job Applications.csv")
    SKIPPED = os.path.join(BASE, "_skipped-postings.json")
    rows = []
    for company in sorted(os.listdir(BASE), key=str.lower):
        cdir = os.path.join(BASE, company)
        if (
            not os.path.isdir(cdir)
            or company.startswith(".")
            or company in NOT_COMPANIES
        ):
            continue
        for position in sorted(os.listdir(cdir)):
            pdir = os.path.join(cdir, position)
            m = POSITION_RE.match(position)
            if not os.path.isdir(pdir) or not m:
                continue
            files = os.listdir(pdir)
            given, link, status, note = read_header(pdir)
            rows.append(
                [
                    company,
                    m.group(2),
                    given or m.group(1),
                    link,
                    status,
                    has(files, r"CV.*\.(pdf|docx)$"),
                    has(files, r"^Cover Letter.*\.pdf$"),
                    has(
                        files,
                        r"^(Answers|Answer|Application Message|Outreach|Motivation|Enquiry)",
                    ),
                    note,
                ]
            )

    with open(OUT, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(
            [
                "Company",
                "Position",
                "Date given",
                "Job link",
                "Status",
                "CV",
                "Cover letter",
                "Form answers / message",
                "Notes",
            ]
        )
        w.writerows(rows)
        if os.path.exists(SKIPPED):
            skipped = json.load(io.open(SKIPPED, encoding="utf-8"))
            w.writerow([])
            w.writerow(["-- Reviewed and skipped, no application built --"])
            for s in skipped:
                w.writerow(
                    [s["company"], "", "", s["link"], "", "", "", "", s["reason"]]
                )

    print(
        f"{len(rows)} applications across "
        f"{len({r[0] for r in rows})} companies -> {OUT}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Rebuild Job Applications.csv")
    parser.add_argument("--root", help="Folder holding the company folders (default: here)")
    main(parser.parse_args().root)
