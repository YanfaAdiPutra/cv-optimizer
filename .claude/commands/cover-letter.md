# Write a Cover Letter

Write a cover letter for a specific role. `$ARGUMENTS` is a company name, a posting URL, or both.

## Before Anything Else

1. Read `CLAUDE.md`, in particular the Cover Letter Rules. They override anything here that conflicts.
2. Read `background.md`, in particular **Working Philosophy** and **Career Preferences**.
3. If a CV was already generated for this company, read `[Company]/[Date - Position]/cv-data.json`. Everything in it is off-limits as letter content: the reader already has it.

## What This Letter Is For

Say hi, and say the things that are not in the CV. That is the whole job.

If a paragraph could be deleted without losing anything the CV does not already carry, delete it. A short letter that says something new beats a long one that restates the CV.

Belongs here: who the owner is in one line, why this role in their own words, how they think about problems, judgment and opinions, anything human (relocation, family, why this move), anything practical the company needs to know.

Does not belong: metrics already on the CV, project descriptions the CV carries, the owner's own bugs and failures, anecdotes reached for because the posting used a keyword.

## Structure

1. Who I am: name, current role, company, scope
2. Why this company, in the owner's own words: a real fact about what the company does, connected to their work, ending on what they bring. Never invent the motivation; if `background.md` has none for this company, flag the draft for the owner to confirm
3. Why I am writing about this specific role
4. What I have built that is relevant, with the reasoning visible
5. Where I align, framed as the owner's own qualities rather than a reading of their words
6. Anything practical that is genuinely a constraint: relocation, visa, availability
7. Close

Never open by quoting the company's tagline or posting language. Reference the posting late and lightly, if at all.

## Non-Negotiables

- Work the owner's **Working Philosophy** from `background.md` into the letter, in their own words, not paraphrased into something blander.
- Write what the owner **contributes**, never what appeals to them about the company's situation.
- Relocation is a wish, not a plan: "I would like to relocate to X", never "I am relocating".
- Disclose hard constraints (location, visa, time zone) in one short paragraph near the end. Never volunteer a missing preferred qualification.
- No defensive padding. State the fact and stop.
- No opening devices that announce a point ("Here is what I believe"). If the owner rejects the same paragraph three times, delete it.
- Never write "not mentioned on my CV". Just say it.
- Use the writing checks in `CLAUDE.md`: no "X rather than Y" habit, one idea per sentence.
- No em dashes.
- One page.

## File Format

The generator reads everything before the first blank line as the letterhead. The `.txt` must start exactly like this:

```
[Owner Full Name]
City, Country
email
linkedin.com/in/handle

Dear [Company] Team,

<first body paragraph>
```

and end:

```
Sincerely,

[Owner Full Name]
```

The salutation is not optional. Open the body with "I am [First name], and I ..." rather than repeating the full name the letterhead already carries.

## Generate and Verify

```bash
python generate_cover_letter.py --output "[Company]/[Date - Position]/Cover Letter - [Company].pdf" --file "[Company]/[Date - Position]/Cover Letter - [Company].txt"
```

Then **read the PDF text back**. A page count of 1 does not prove the letter is intact: if the letterhead block was malformed, the first paragraph gets rendered as the name and the letter comes out broken. Check that the name, the contact line, the salutation, and the signature are all where they should be, and that the signature has not spilled onto a second page.
