# Screen CV Against a Job Posting

Act as the AI screener sitting between the owner and the hiring manager. Score a CV against a
posting the way an automated first-pass filter does, and report what it would find.

**Your job is to fail the CV, not to pass it.** A screen that comes back positive teaches
nothing. The output is only worth reading if it is uncomfortable.

Input: `$ARGUMENTS` — a posting URL, a company folder name, or both. Pasted posting text
also works.

---

## The one rule everything else follows from

**A requirement is met only if you can quote a line from the CV that proves it.**

Not infer. Not "clearly they must have". Quote. If you cannot produce the citation, the
verdict is Partial or Absent, however obvious the match feels. Real screeners work this
way and so does the human reading their output.

---

## Step 0 – Assemble the inputs

1. **The posting.** If given a URL, fetch it. Extract responsibilities, required
   qualifications, preferred qualifications, years, education, language, location, work
   model, and anything about visa or work permits, in the posting's own wording. If the
   folder has a `job-posting.txt`, read it too, but prefer the live posting: those files
   are usually notes, not the full text.
2. **The CV.** Read `[Company]/[Date - Position]/cv-data.json`. If the folder has no CV yet, say so and
   screen the closest existing one or the default, naming which you used.
3. **`background.md`.** Required, not optional. You cannot classify findings without it
   (see Step 4).

## Step 1 – Hard filters

These run before any scoring and are pass / flag / fail. Report as a table.

Education, years of experience, language, work authorization and visa, location and work
model, and any explicit disqualifier the posting states.

Be specific about what actually bites. A foreign home city is not automatically fatal; a posting
that says it supports work permits is materially different from one that says nothing.
Say which.

## Step 2 – Requirement coverage

One row per requirement, splitting compound requirements into their parts. A line reading
"unit testing, CI pipelines, and cloud cost control" is **three
rows**, because a screener scores them separately and the owner can hold two of three.

| Requirement               | Verdict                | Citation                                       |
| ------------------------- | ---------------------- | ---------------------------------------------- |
| the posting's own wording | Met / Partial / Absent | the exact line from the CV, or what is missing |

Then the count: N met, N partial, N absent.

Nice-to-haves get scored too, but mark them as such. **Never recommend adding a missing
nice-to-have.** Nobody is screened out for one, and a letter that volunteers a shortfall argues the other side's case.

## Step 3 – Level fit

Almost always the finding that matters, and the one a keyword check misses.

Compare the owner's current scope (title and team size from `background.md`) against the
role's level, using the posting's own signals: the title, the salary band, and whether the
responsibilities are written peer-to-peer ("participate in the agile team", "challenge
your teammates") or downward ("own the roadmap", "lead the function").

Both directions are real findings. An IC posting banded below their current level scores
**overqualified with retention risk**. A Director role at a 500-person company scores
**underscoped** when the owner's current team is much smaller than the one the role runs.

The title never changes to fix this. Say plainly that the CV cannot address it and that
the cover letter is the only instrument that can.

## Step 4 – Classify every finding

This is where the command earns its keep. Each gap goes in exactly one bucket:

1. **On the CV already, buried.** The evidence exists but is late in a block, or worded so
   the posting's vocabulary does not match it. Fix: reorder or reword. Cheapest fix there is.
2. **In `background.md`, not on the CV.** A real fact they have not surfaced. Fix: one bullet.
   **Quote the line and give the line number.** This is the highest-value output.
3. **Nowhere, and you cannot verify it.** Do not recommend adding it. Do not soften it into
   an inference. Put it in Step 6 as a question.
4. **A genuine gap.** They have not done this. Say so. Say whether it is central enough to
   change the apply decision.

## Step 5 – Write the rationale in the screener's voice

A short blockquote, written as the screener's own note to the hiring manager. This is what
a human actually reads, and seeing it in that register lands harder than a table.

## Step 6 – Questions for the owner

Anything you could not verify and refused to invent. Be concrete about what you searched
for and did not find, so they can answer in one line.

> Which test framework did the team use? I searched `background.md` for Jest, Cypress,
> Playwright and Selenium and found none.

When the answer would help on more than this one posting, say so: it belongs in
`background.md`, not just in this CV.

## Step 7 – Verdict

One of: **apply as is** / **apply after the fixes above** / **do not apply, and why**.

Give a real recommendation. Do not hedge into a survey.

## Optional – Machine readability

Only when a PDF already exists and the posting suggests a large ATS-driven funnel:

```bash
python -c "
import fitz
d = fitz.open(r'[Company]/[Date - Position]/[Your Name] CV.pdf')
print('first line parsed:', repr(d[0].get_text('text', sort=False).splitlines()[0]))
print('metadata:', {k: d.metadata[k] for k in ('title', 'author', 'subject', 'keywords')})
"
```

Two things to check: the first extracted line should be the owner's name, not their city (the
template layout's header table reverses this; the scan layout does not), and the metadata
should not be `(anonymous)`.

---

## Output

Write to `[Company]/[Date - Position]/CV Screen - [Company].md` and keep it, the same way `cv-data.json` is
kept. When the CV changes, re-running the screen shows whether the gap actually closed.

Summarise in the reply: the count, the level-fit verdict, the ranked fixes, and the
questions. Do not paste the whole file back.

## Rules that override the urge to be helpful

- **A gap is information for the owner, not a to-do list for the CV.** Never fix a finding
  by adding a standalone bullet that answers one posting keyword: it reads like a form answer.
  If a true fact covers the gap, fold it into the bullet for the system it belongs to

- **Never invent a fact to close a gap.** Not a tool, not a date, not a number. If it is
  not in `background.md`, it goes in Step 6 as a question. This has caused real errors.
- **Never suggest changing `personal.title`** or any role title in `experience`. They are
  fact. See CLAUDE.md.
- **Never suggest hidden text, white-on-white, zero-size fonts, off-canvas text, or
  keyword stuffing in metadata.** It is deception, it is detectable, and it gets a silent
  permanent reject. Fix the visible CV instead.
- **Do not congratulate.** No "strong candidate overall" opener. Lead with what fails.
