# Making It Your Own

This folder is a starting kit, not a product. The rules in `CLAUDE.md` are one person's opinions, the PDF layout is one person's taste, and both are meant to be replaced by yours. This file explains how the pieces fit so you can change any of them without breaking the rest.

Read this once you have generated a CV or two and something about them annoys you. That annoyance is the point where this becomes your generator instead of a copy of someone else's.

---

## The Shape Of The System

Three layers, deliberately separate:

| Layer         | Lives in        | Changes when                                   |
| ------------- | --------------- | ---------------------------------------------- |
| **Facts**     | `background.md` | Your career changes, or you remember something |
| **Rules**     | `CLAUDE.md`     | You dislike how something was written          |
| **Rendering** | `generate_*.py` | You want the PDF to look different             |

Between the rules and the rendering sits a contract: a JSON file per application (`cv-data.json`). Claude writes the JSON, Python renders it. Neither knows anything about the other beyond the shape of that file.

That separation is what makes the thing durable. Rewrite the renderer in LaTeX and the rules still apply. Throw out every rule and the renderer still works. Change your job and only `background.md` moves.

**Why not let the model just write a PDF?** Because output you cannot diff is output you cannot correct. A JSON file per application means a wrong fact is a one-line edit and a re-run, six months later, without regenerating prose you had already approved.

---

## The Loop That Actually Matters

Everything else is scaffolding around this:

1. You generate a document
2. Something in it is wrong for you: a phrase, an opening, an emphasis
3. You say so in the session, in whatever words come naturally
4. Claude writes that as a rule into `CLAUDE.md`, in the same turn
5. Every later application inherits it

Step 4 is the one that gets skipped, and skipping it is why chat-based CV writing never improves. If you only fix the document in front of you, you will fix the same thing again next week. `CLAUDE.md` has a **Capture Every Steer** section at the top telling Claude to do this; hold it to that.

After ten applications your `CLAUDE.md` should be mostly your own rules. If it still reads like the file you unzipped, either you are unusually agreeable or the loop is not running.

---

## Making The Rules Yours

`CLAUDE.md` ships with opinions you did not choose. Some will fit, some will not.

Delete freely. Rules worth reconsidering first, because they are matters of taste rather than craft:

- **No em dashes.** A hard ban here. Some people like them.
- **Four-sentence summary.** A limit that suits a long career; a career-changer may want three sentences and more space for why.
- **Cover letters must not restate the CV.** Strongly held here. Some industries expect the opposite.
- **Never state remote/hybrid preference.** Sound advice for most markets, wrong if you are applying exclusively to remote-first companies.
- **The voice rules.** Written for judgment-led roles read by humans. If you are applying through big-company portals that keyword-screen first, you may want denser, more literal keyword matching. `CLAUDE.md` says as much, but the trade-off is yours to set.

Rules worth keeping regardless of taste, because they exist to stop specific failures rather than to express a preference:

- Never invent a fact that is not in `background.md`
- Numbers as rates or before-and-after pairs, not bare percentages
- Never change your job title to match a posting
- Keep the CV free of the target company's name
- Keep `cv-data.json` after generating
- Read the rendered PDF text back before sending

---

## Changing How The CV Looks

There are two CV layouts reading the same `cv-data.json`: `generate_cv.py` (summary first, skills last) and `generate_cv_scan.py` (skills at the top, figures bolded, for postings a screener skims). `CLAUDE.md` has the rule for choosing between them. Change either, or delete the one you never use and remove its rule.

Everything visual lives in `generate_cv.py`. It is one file, about 600 lines, no framework beyond ReportLab.

**Colors** are constants near the top (`C_NAME`, `C_BLUE`, `C_BODY`, `C_RULE`). `C_BLUE` is the accent used for section headings and links. Change one hex value and the whole document follows.

**Page size and margins** are the block just below (`PAGE_W`, `PAGE_H`, `MARGIN_LEFT` and friends). The template is US Letter. For A4, import `A4` from `reportlab.lib.pagesizes` and swap it in. Do the same in `generate_cover_letter.py`, which has its own copy.

**Fonts** come from `fonts.py`, which searches for Calibri and Arial, accepts Carlito and Liberation Sans as metric-compatible substitutes, and falls back to Helvetica. To use a font of your own, add its path to the top of the candidate list for the face you are replacing. Everything downstream refers to the logical names, so nothing else changes.

**Type sizes and spacing** live in `_styles()`, one entry per element: `name`, `title`, `section`, `role`, `company`, `dates`, `bullet`, `summary`, and so on. If bullets feel cramped, that is `leading` in the `bullet` style.

**Section order and headings** are assembled in `build_cv()`. It calls, in order: `_build_header`, then Summary, then `_build_experience`, `_build_education`, `_build_skills`, `_build_achievements`. Reorder those calls to reorder the CV. Section titles are the string literals passed to `_section_heading()` inside each builder.

**A quirk worth knowing:** the `certifications` array renders under a heading called **"Projects & Achievements"** (in `_build_achievements`), while `_build_education` is called with an empty certifications list. If you want a heading that says "Certifications", change that one string. This is inherited behaviour, not a bug you need to work around.

**Adding a field**, say a personal website, takes three edits: add it to the `PersonalInfo` dataclass, render it in `_build_header`, and put it in your JSON. `_parse_cv_data` passes `personal` straight into the dataclass, so an unknown key raises a `TypeError` with the key name in it, which is the error you want.

---

## Adding A New Document Type

The pattern is the same each time. Say you want a reusable answer sheet for application-form questions:

1. **Decide the input format.** Prose in a `.txt` file, or structured data in JSON. Prose is right when a human writes it; JSON when the model does and you want to diff it later.
2. **Write an example** into `examples/`. This is what tells Claude the shape.
3. **Render it, or do not.** Not everything needs a PDF. Application answers get pasted into web forms, so a `.txt` in the company folder is the finished artifact. Only build a generator when someone will receive the file.
4. **Add a slash command** in `.claude/commands/`, following the shape of the existing ones: read `CLAUDE.md` first, read `background.md` first, then the specific job, then how to verify.
5. **Add the rules** for it to `CLAUDE.md`, so they survive into every future session.

Step 5 is the one people skip, and the reason a command works beautifully once and drifts afterwards.

---

## Adding A Slash Command

A file in `.claude/commands/` becomes a command named after the file: `outreach.md` gives you `/outreach`. `$ARGUMENTS` holds whatever the user typed after the command name.

Look at `.claude/commands/cover-letter.md` for the working shape. What makes these reliable:

- Point at `CLAUDE.md` and `background.md` in the first lines, explicitly. Do not assume they were read.
- Say what the document is **for**, not only what it contains. "Say hi, and say the things that are not in the CV" prevents more bad letters than any formatting instruction.
- Put the non-negotiables in their own section, short and imperative.
- End with verification: what to check in the output, and how.

---

## Replacing The Renderer Entirely

If ReportLab is not your tool, the JSON contract is the seam. Anything that reads `cv-data.json` and emits a document works: an HTML template plus a headless browser, Typst, LaTeX, a `.docx` writer.

Keep two things if you do:

- **The same JSON shape**, or update `.claude/commands/tailor-cv.md` and `examples/cv-data.example.json` together with it. Those three drifting apart is the most common way this setup breaks.
- **The verification step.** Whatever renders the file, read the text back out of the result before sending it. The cover letter generator will happily render a malformed file into a broken letter that is exactly one page long.

---

## Testing A Change

Run the test suite after any change to a generator. It renders every generator and reads the text back, so it catches a layout that silently drops or mangles text:

```bash
pip install -r requirements-dev.txt
pytest tests
```

The same tests run on GitHub on every push. Anything both CV layouts share (the data model, validation, escaping, `**bold**`) lives in `cv_core.py`: change it there once rather than in each layout.

There is no test suite. There are three commands, and they take ten seconds:

```bash
python generate_cv.py --output /tmp/t.pdf --sample
python generate_cv.py --output /tmp/t.pdf --file examples/cv-data.example.json
python generate_cover_letter.py --file examples/cover-letter.example.txt --output /tmp/t.pdf
```

Then open the PDF, or read it back:

```bash
python -c "import fitz; d=fitz.open('/tmp/t.pdf'); print(d.page_count); print(d[0].get_text())"
```

Page count alone proves nothing. Read the text.

---

## Passing It On

If you hand this folder to someone else, strip your own material first, or you will be sharing your career along with the tool:

- `background.md` back to the template
- `CLAUDE.md` scrubbed of your metrics, employers, cities, and target salary, including the ones sitting inside examples
- Every company folder deleted
- `examples/` checked, since example files are where real numbers hide

Then grep the whole folder for your name, your employers, your email, and your figures before you send it. The identifiers are easy. What survives a careless pass is your real numbers used as illustrations, and a description of your employer with the name removed but everything else intact.
