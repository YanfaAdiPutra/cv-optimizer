# Changelog

## 0.2.0 (2026-12-30)

- Removed the optional company profile generator and its example, the
  undocumented `stackoverflow` contact field, and unused styles and constants.

- Removed `_build/` and the zip packaging. Get the kit from the GitHub repo
  instead ("Code > Download ZIP" or `git clone`).

- The template layout lists certifications under "Education and Certifications"
  instead of a separate section, and escapes their text.

- Both CV layouts now share one data model, loader and escaping in `cv_core.py`.
- Fixed: the template layout printed "R&D" as "R&D;" and broke on other special
  characters. The cover letter now escapes them too.
- `cv-data.json` is validated with messages that name the field and position, for
  example `experience[1] is missing required field(s): dates`, instead of a Python
  traceback.
- New `--page-size a4|letter` option on both CV layouts and the cover letter.
  Letter stays the default.
- The cover letter generator stops with a clear message when the first block of
  the file is a paragraph instead of a letterhead.
- `build_tracker.py` accepts `--root` to track any folder.
- Tests (`tests/`) that render every generator and read the text back, run on
  every push by GitHub Actions on Python 3.11 and 3.13. Python 3.10 or newer is
  required.
- MIT license.

## 0.1.0 (2026-12-30)

- First version in git: two CV layouts, cover letter and profile generators, the
  setup, tailoring, cover letter and screening commands, and the application
  tracker with a status column.
