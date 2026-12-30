# CV and Cover Letter Toolkit

A folder you open with Claude Code to produce a tailored CV and cover letter per job application, as clean PDFs, from one file of facts about you.

It exists because tailoring by hand is slow and tailoring by chatbot is worse: a general-purpose chat has no memory of your career, no idea what you have already corrected, and a habit of inventing plausible details. Here the facts live in `background.md`, the writing rules live in `CLAUDE.md`, and Claude reads both every time.

**This is a starting kit, not a finished product.** The rules in `CLAUDE.md` come from a few dozen real applications, and they are someone else's preferences until you overrule them. The layout is one person's taste. Both are meant to be replaced by yours: what you are really being handed is a working setup and a loop for improving it. `CUSTOMIZING.md` explains how to change any part of it, including throwing out the rules entirely and keeping the machinery.

---

## Start Here: What Goes Where

If you read nothing else, read this. There are only three kinds of file in this folder.

**1. Files you write (once, then keep up to date)**

| File | What you put in it |
| --- | --- |
| `background.md` | Every fact about your career: roles, projects, numbers, skills, what you want next, what must stay confidential. Claude never writes a fact that is not in here. Run `/setup-background` and it interviews you to fill it in |
| `job-posting.txt` (one per application) | Only the `STATUS:` line. Claude creates the file, you change `STATUS: not sent` to `sent 2026-03-05`, `rejected at CV`, `interview` or `offer` as things happen |

**2. Files Claude writes for you (you read them, ask for changes, and send them)**

| Where | What |
| --- | --- |
| `[Company]/[YYYY-MM-DD - Position]/` | One folder per application: the saved posting, `cv-data.json`, your CV and cover letter as PDF, and form answers |
| `CLAUDE.md` | The writing rules. Do not edit it by hand: tell Claude what you dislike ("never open a letter with their tagline") and it writes the rule here so every later application follows it |
| `Job Applications.csv` | The tracker, rebuilt by `python build_tracker.py` from the folders. Open it in a spreadsheet |
| `_skipped-postings.json` | Postings Claude reviewed and you decided not to apply to, with the reason |

**3. Files you leave alone (unless you want to change how the PDFs look)**

`generate_cv.py`, `generate_cv_scan.py`, `generate_cover_letter.py`, `generate_company_profile.py`, `cv_core.py`, `fonts.py`, `build_tracker.py`, `.claude/commands/`, `examples/`, `tests/`. `CUSTOMIZING.md` explains how to change them safely.

**Your first hour, in order:**

1. Install (see Setup below) and render the sample CV to prove it works
2. Start Claude Code in this folder and run `/setup-background`. Hand it your current CV or LinkedIn export to speed it up
3. Run `/tailor-cv <a real job posting URL>`. It tells you first whether the posting is worth applying to
4. Run `/cover-letter <Company>`
5. Read both PDFs, tell Claude what is wrong, and let it fix and remember
6. Send the application yourself, then set `STATUS: sent <date>` in its `job-posting.txt`

**Keep your data private.** Your applications are ignored by git (see `.gitignore`), but `background.md` and `CLAUDE.md` are normal files in this repo. Once you fill them in, they hold your career details, so **never push them to a public repository.** Clone this kit into a private repo of your own, or do not push at all.

---

## What Is In Here

| File                           | What it is                                                                 |
| ------------------------------ | -------------------------------------------------------------------------- |
| `background.md`                | **You fill this in.** Every fact about your career. The source of truth.   |
| `CLAUDE.md`                    | How to write. Loaded automatically when Claude Code starts in this folder. |
| `README.md`                    | This file: setup, what to fill in, everyday use.                           |
| `CUSTOMIZING.md`               | How the pieces fit, and how to make it your own.                           |
| `.claude/commands/`            | `/setup-background`, `/tailor-cv`, `/cover-letter`, `/screen-cv`.          |
| `generate_cv.py`               | Renders a CV PDF from a JSON file: summary first, skills last.             |
| `generate_cv_scan.py`          | Same JSON, scan-first layout: skills at the top, figures bolded.           |
| `build_tracker.py`             | Rebuilds `Job Applications.csv` from your application folders.             |
| `generate_cover_letter.py`     | Renders a cover letter PDF from a text file.                               |
| `generate_company_profile.py`  | Optional: a designed multi-page profile document.                          |
| `cv_core.py`                   | Shared by both CV layouts: the data model, validation and text handling.   |
| `examples/`                    | The shape of each input file.                                              |
| `tests/`                       | Renders every generator and reads the text back. Run `pytest tests`.       |
| `fonts.py`, `requirements.txt` | Plumbing.                                                                  |
| `LICENSE`, `CHANGELOG.md`      | MIT license; what changed in each version.                                 |

Three layers, kept separate on purpose: **facts** in `background.md`, **rules** in `CLAUDE.md`, **rendering** in the Python. Between the rules and the rendering sits one JSON file per application, which is why a fact that turns out to be wrong is an edit and a re-run rather than a rewrite.

---

## Setup

1. **Get the kit and Python 3.10 or newer**, then install the two libraries:

   ```bash
   git clone <this repository's URL>
   cd cv-optimizer
   pip install -r requirements.txt
   ```

2. **Claude Code**, opened with this folder as the working directory:

   ```bash
   claude
   ```

   `CLAUDE.md` and the slash commands load automatically because you started the session inside this folder. That is the whole integration; there is nothing to install.

3. **Check it renders:**

   ```bash
   python generate_cv.py --output sample.pdf --sample
   ```

   A `sample.pdf` with placeholder text means everything works. Try the other layout too, then delete both:

   ```bash
   python generate_cv_scan.py --output sample-scan.pdf --sample
   ```

   The templates want Calibri and Arial. On Windows they are already there. On macOS or Linux the generator falls back to Helvetica automatically and tells you it did; the PDF is still clean, spacing shifts slightly, so keep an eye on the page count. Installing the `carlito` and `fonts-liberation` packages on Linux gets you metric-identical output.

---

## Filling In `background.md`

This is the only real work, and it decides the quality of everything after it. Budget an hour.

**The fast way** is to open Claude Code here and run:

```
/setup-background
```

It interviews you section by section and writes as it goes, so an interrupted session keeps what was covered. Have your current CV or a LinkedIn export nearby: hand it over and the interview only has to fill the gaps.

**By hand** works too. Open `background.md` and answer what is there. Each `<!-- FILL: -->` marker is a prompt; delete it when the section is done.

### What each section needs

**Personal info.** Name, city, email, LinkedIn, education. Your **current title, exactly as your employer writes it**, matters more than it sounds: it goes on every CV and is never changed to match a posting. If your university is not internationally known, add a line on its standing, because a recruiter abroad cannot infer it.

**Work experience, newest first.** One block per role, including separate blocks for promotions inside one company, since the progression is itself evidence. For each role:

- **Company context.** One or two sentences on what the employer does, its size, and its clients. Nobody abroad recognises most company names, and "engineer at Acme" tells a reader nothing until they know Acme is a 200-person payroll software vendor selling to mid-size manufacturers.
- **What you owned.** Four to eight plain sentences, one idea each.
- **Projects.** Per project: the problem, what you built, the stack, the scale, the outcome.
- **Numbers.** Users, requests, transactions, documents, revenue, team size, time saved. A CV with numbers and one without are different documents.

The questions that break through CV-speak, when an answer comes out as a job description:

- What would not exist if you had not been there?
- What was it like before you, and after?
- What did _you_ do, as opposed to your team?

**Numbers, stated carefully.** If a metric improved while volume also changed, write the before-and-after pair, not the percentage. "60% fewer reopened tickets" says little if ticket volume doubled at the same time. "9 reopened per 100 down to 3 per 100" survives the follow-up question. Interviewers do the division.

**Skills.** Split honestly into what you have run in production, what you have used on real projects, and what you tried once. Claimed depth gets found out in the first technical round.

**Career preferences.** What you are looking for, whether you would take a role below your current title, your visa and work-authorization situation stated precisely, and your target compensation range. Also the real reason behind the search, even when it is personal and will never appear in a document, because it explains framing decisions later.

**Working philosophy.** The most valuable section, and the one people skip. Cover letters that only list achievements are interchangeable; how you think about the work is not. Write one or two principles you actually hold, in your own words, with the story that taught them. The test: could a colleague who has worked with you recognise you from that paragraph? If it could describe any competent person in your field, it is not there yet.

**Failure and debugging stories.** Three or four. These never go in a cover letter and they are the best interview material you will ever have. The valuable ones are the quiet failures, where the system kept running and produced wrong answers.

**Confidential facts.** Clients you cannot name and the agreed phrasing instead ("a major regional bank"). Numbers you cannot publish and what you can say instead. Your current salary lives here and is never disclosed.

---

## Everyday Use

Start Claude Code in this folder, then:

```
/tailor-cv https://company.com/jobs/senior-engineer
```

It reads your background, fetches the posting, and first tells you whether the application is worth building: a stated blocker (language, sponsorship, location), whether the posting asks for one of your rare strengths, and whether the level fits. Then it researches the company, recommends one of the two CV layouts, writes the CV, and tells you what it changed and why.

**Pick postings, not volume.** Tailored applications are slow to make, and broad matches mostly fail at the CV screen. The postings worth your time are the ones that ask for something few other candidates have and you have exactly. The **Key Differentiators** section of `background.md` is what this check reads, so write it carefully.

```
/cover-letter Company Name
```

It writes the letter, renders the PDF, and checks the result. Cover letters here deliberately do **not** restate the CV: the reader already has it. The letter carries who you are, why this role, how you think, and anything practical they need to know.

```
/screen-cv Company Name
```

Optional, for applications that matter. It reads the finished CV the way an automated screener would, quotes the line that proves each requirement or marks it missing, and tells you what to fix and what to ask yourself. Treat its gaps as information, not a list of things to cram in.

Everything for one application ends up in one folder, named with the date you found it:

```
Company Name/
  2026-03-04 - Senior Engineer/
    job-posting.txt                     <- the posting, plus GIVEN, LINK and STATUS lines
    Your Name CV.pdf
    cv-data.json                        <- keep this
    Cover Letter - Company Name.txt
    Cover Letter - Company Name.pdf
```

**Keep the `STATUS:` line in `job-posting.txt` current** (`not sent`, `sent 2026-03-05`, `rejected at CV`, `interview`, `offer`) and run `python build_tracker.py`. It rebuilds `Job Applications.csv` from the folders. Without status, there is no way to tell after twenty applications whether you are failing at the screen or after the first call, and those need very different fixes.

`cv-data.json` stays because facts turn out to be wrong. When one does, fixing every affected CV is an edit and a re-run instead of a rewrite.

### Correcting things

When you dislike something, say so in the session: "never open a letter by quoting their tagline", "stop calling me a thought leader", "always lead with the platform work for infrastructure roles". Claude writes the rule into `CLAUDE.md` there and then, and every later application follows it. That accumulation is the point of the folder; a fresh chat window cannot do it.

New _facts_ go to `background.md`, new _rules_ go to `CLAUDE.md`.

This is the loop the whole folder exists for, and it is the step people skip. Fix only the document in front of you and you will fix the same thing again next week. After ten applications your `CLAUDE.md` should be mostly your own rules; if it still reads like the file you unzipped, the loop is not running. `CUSTOMIZING.md` goes into which of the shipped rules are craft and which are just taste, and which are safe to delete first.

---

## Running The Generators Directly

You do not need Claude Code to render a PDF.

```bash
# CV, from JSON shaped like examples/cv-data.example.json (either layout, same file)
python generate_cv.py      --output "Acme/2026-03-04 - Engineer/Your Name CV.pdf" --file "Acme/2026-03-04 - Engineer/cv-data.json"
python generate_cv_scan.py --output "Acme/2026-03-04 - Engineer/Your Name CV.pdf" --file "Acme/2026-03-04 - Engineer/cv-data.json"

# Cover letter, from a text file shaped like examples/cover-letter.example.txt
python generate_cover_letter.py --output "Acme/Cover Letter - Acme.pdf" --file "Acme/Cover Letter - Acme.txt"

# Optional multi-page profile document, from examples/profile-data.example.json
python generate_company_profile.py --file profile-data.json --output "Your Name - Professional Profile.pdf"

# The application tracker
python build_tracker.py
```

Wrap a phrase in `**double asterisks**` in `cv-data.json` to make it bold in either layout.

### The cover letter format trap

`generate_cover_letter.py` treats **everything before the first blank line** as the letterhead: line one becomes the name in large type, the rest becomes the contact line. So the file must open with your name, your details, a blank line, and then `Dear [Company] Team,`.

Open straight into prose and your entire first paragraph is rendered as the name. This has happened for real. After generating, read the PDF text back rather than trusting the page count: one page proves nothing about whether the letterhead parsed.

---

## Troubleshooting

**"No module named reportlab"**: `pip install -r requirements.txt`, in whichever Python you are actually running.

**Warning about Calibri/Arial**: expected off Windows. Helvetica is being used instead. Check the page count; on Linux, `carlito` and `fonts-liberation` restore exact metrics.

**Outside the US and Canada: use A4.** Add `--page-size a4` to any generator command, or tell Claude once and it writes that into `CLAUDE.md`. The default is US Letter.

**"Error in CV data: ..."**: the message names the field and its position, for example `experience[1] is missing required field(s): dates` or an unknown field that is usually a typo. Fix that line in `cv-data.json` and run again.

**"the first block of the letter looks like a paragraph"**: the letter file must start with your name and contact lines, then a blank line, then `Dear ... Team,`. See `examples/cover-letter.example.txt`.

**The CV spilled to a second page**: cut bullets, not font sizes. Two pages is fine for a long career, but let it happen deliberately.

**The cover letter runs past one page**: trim a paragraph. Usually the one restating the CV.

**Claude ignores the rules**: check you started the session inside this folder, not its parent. `CLAUDE.md` only loads for the folder it sits in.

**Applications are not getting replies**: look at the `Status` column in `Job Applications.csv`. If almost nothing gets past the CV, the problem is usually which postings you choose, or a hard constraint such as needing a work permit, more than the wording. Apply where a posting names one of your Key Differentiators, and ask people at the company for referrals.

**Claude invented a detail**: it should never do this, and the guard is `background.md` being complete. Tell it the fact is wrong, add the real one to `background.md`, and re-run. Note it in the Corrections Log at the bottom of that file.

---

## Next

Once you have a CV you are happy with, read `CUSTOMIZING.md`. It covers what each layer does, how to change the PDF (colors, fonts, page size, section order), how to add your own slash commands and document types, and how to replace the renderer entirely while keeping everything else.

If you later pass this folder on to someone else, that file also has the checklist for stripping your own material out first. Your name and email are the easy part; what survives a careless pass is your real numbers left sitting in the examples.
