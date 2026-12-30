"""Cross-platform font registration for the PDF generators.

The templates were designed around Calibri and Arial. Those ship with Windows
and Microsoft Office, but not with Linux or a plain macOS install, so this
module looks for each face in the usual places, accepts the metric-compatible
open substitutes (Carlito for Calibri, Liberation Sans for Arial), and falls
back to the PDF built-in Helvetica when nothing is found.

The fallback still produces a clean document. Spacing shifts slightly, so check
the page count before sending anything out.
"""

from __future__ import annotations

from pathlib import Path

from reportlab.lib.fonts import addMapping
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFError, TTFont

# Candidate files per logical face, in preference order.
FONT_CANDIDATES: dict[str, tuple[str, ...]] = {
    "Calibri": (
        "C:/Windows/Fonts/calibri.ttf",
        "/Library/Fonts/Microsoft/Calibri.ttf",
        "/Library/Fonts/Calibri.ttf",
        "~/Library/Fonts/Calibri.ttf",
        "/usr/share/fonts/truetype/msttcorefonts/Calibri.ttf",
        "/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf",
        "/usr/share/fonts/carlito/Carlito-Regular.ttf",
    ),
    "Calibri-Bold": (
        "C:/Windows/Fonts/calibrib.ttf",
        "/Library/Fonts/Microsoft/Calibri Bold.ttf",
        "/Library/Fonts/Calibri Bold.ttf",
        "~/Library/Fonts/Calibri Bold.ttf",
        "/usr/share/fonts/truetype/msttcorefonts/Calibri_Bold.ttf",
        "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf",
        "/usr/share/fonts/carlito/Carlito-Bold.ttf",
    ),
    "Calibri-Italic": (
        "C:/Windows/Fonts/calibrii.ttf",
        "/Library/Fonts/Microsoft/Calibri Italic.ttf",
        "/Library/Fonts/Calibri Italic.ttf",
        "~/Library/Fonts/Calibri Italic.ttf",
        "/usr/share/fonts/truetype/msttcorefonts/Calibri_Italic.ttf",
        "/usr/share/fonts/truetype/crosextra/Carlito-Italic.ttf",
        "/usr/share/fonts/carlito/Carlito-Italic.ttf",
    ),
    "Calibri-BoldItalic": (
        "C:/Windows/Fonts/calibriz.ttf",
        "/Library/Fonts/Microsoft/Calibri Bold Italic.ttf",
        "/Library/Fonts/Calibri Bold Italic.ttf",
        "~/Library/Fonts/Calibri Bold Italic.ttf",
        "/usr/share/fonts/truetype/msttcorefonts/Calibri_Bold_Italic.ttf",
        "/usr/share/fonts/truetype/crosextra/Carlito-BoldItalic.ttf",
        "/usr/share/fonts/carlito/Carlito-BoldItalic.ttf",
    ),
    "Arial": (
        "C:/Windows/Fonts/arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/liberation-sans/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ),
    "Arial-Bold": (
        "C:/Windows/Fonts/arialbd.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "/usr/share/fonts/truetype/msttcorefonts/Arial_Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ),
}

# Built-in PDF face used when no file on disk matches.
FALLBACK_FACE: dict[str, str] = {
    "Calibri": "Helvetica",
    "Calibri-Bold": "Helvetica-Bold",
    "Calibri-Italic": "Helvetica-Oblique",
    "Calibri-BoldItalic": "Helvetica-BoldOblique",
    "Arial": "Helvetica",
    "Arial-Bold": "Helvetica-Bold",
}


def _register_one(name: str) -> bool:
    """Register a single logical face.

    Args:
        name: Logical font name, one of the keys in `FONT_CANDIDATES`.

    Returns:
        True if a real font file was found and used, False if the name was
        aliased onto a built-in Helvetica face instead.
    """
    for candidate in FONT_CANDIDATES[name]:
        path = Path(candidate).expanduser()
        if not path.is_file():
            continue
        try:
            pdfmetrics.registerFont(TTFont(name, str(path)))
            return True
        except (TTFError, OSError):
            continue  # unreadable or malformed file: try the next candidate

    pdfmetrics.registerFont(
        pdfmetrics.Font(name, FALLBACK_FACE[name], "WinAnsiEncoding")
    )
    return False


def register_document_fonts() -> list[str]:
    """Register Calibri and Arial, or the closest stand-ins available.

    Safe to call more than once. Also maps the bold variants so `<b>` inside a
    paragraph resolves correctly.

    Returns:
        The faces that fell back to Helvetica, so the caller can warn. Empty
        when every face was found on disk.
    """
    substituted = [name for name in FONT_CANDIDATES if not _register_one(name)]

    addMapping("Calibri", 0, 0, "Calibri")
    addMapping("Calibri", 1, 0, "Calibri-Bold")
    addMapping("Calibri", 0, 1, "Calibri-Italic")
    addMapping("Calibri", 1, 1, "Calibri-BoldItalic")
    addMapping("Arial", 0, 0, "Arial")
    addMapping("Arial", 1, 0, "Arial-Bold")

    return substituted
