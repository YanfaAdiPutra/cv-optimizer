# Project Rules: CV and Cover Letter Generation

**This folder is self-contained and portable.** Everything needed to generate CVs and cover letters lives here: this file, `background.md`, the generator scripts, and `.claude/commands/`. Copying the folder to another machine carries the whole setup. Do not put CV or cover letter rules anywhere outside this folder.

Throughout this file, "you" means the person this CV belongs to, the owner of this folder.

---

## First Run

If `background.md` still contains the template placeholders (lines wrapped in `<!-- FILL: ... -->`, or headings with no content under them), stop before generating anything and say so. Offer to run `/setup-background`, which interviews the owner and fills the file in properly. A CV built on an unfilled background will be generic and wrong, and worse, it will invent things.

---

## Capture Every Steer

Whenever the owner gives feedback on how CVs or cover letters should read (voice, structure, an opening they like, a phrase they hate, a summary they approve), **write it into this file in the same turn**. Do not just apply it to the document in front of you.

This is the whole point of the setup. The rules below are a starting kit, written from one person's hard-won corrections; within a few applications this file should be mostly the owner's own preferences.

New facts about experience go into `background.md`. Rules about how to write go here.

---

## Source of Truth

- **`background.md`**: every fact about your experience, skills, projects, and constraints. **Always read it before generating anything.** Never invent a biographical detail that is not in it. If a compelling angle needs a fact that is missing, ask rather than fill it in.
- **`CLAUDE.md`** (this file): how to write.
- **`.claude/commands/`**: the workflows. `/setup-background` fills in `background.md`, `/tailor-cv` builds one application, `/cover-letter` writes the letter, `/screen-cv` scores a finished CV the way an automated screener would.
- `generate_cv.py` and `generate_cv_scan.py`: the two CV layouts, reading the same JSON.
- `generate_cover_letter.py`, `generate_company_profile.py`: the other generators.
- `build_tracker.py`: rebuilds `Job Applications.csv` from your application folders.

---

## Before Building: Is This Application Winnable?

Building a tailored CV and letter costs real time. Spend it where it can pay off.

**Volume is not a strategy.** Broad matches mostly fail at the CV screen, and they fail most often for a candidate who needs a work permit or is changing country. A posting that names, as a must-have, something few other candidates have and the owner has exactly is a better use of an evening than five postings that ask for what everyone has.

Before building, check and say in one or two lines:

1. **Hard blockers stated in the posting**: a required language, "no visa sponsorship", a work permit the owner lacks, a location they cannot reach. Do not infer a blocker that is not written down, but do not build past one that is
2. **Sponsorship, if the owner needs it**: many countries publish a register of employers allowed to sponsor work permits. A company not on it is close to a guaranteed no
3. **A rare match**: does the posting ask for one of the **Key Differentiators** in `background.md`? If it only asks for skills that hundreds of local candidates also have, say plainly that it will probably be screened out, then build it if the owner still wants it
4. **Level**: an application far below or above the owner's current scope reads as a flight risk or a stretch. Say so

Postings reviewed and not built go in `_skipped-postings.json` with the reason, so they are not reconsidered by accident.

---

## Writing Style---

## Writing Style

Applies to CVs, cover letters, application messages, interview answers, and `background.md` itself.

### No em dashes, ever

Never use "—". Use a colon, comma, semicolon, or period, or restructure. En dashes in date ranges ("2012–2016", "Oct 2025–present") are fine.

Recruiters read em dashes as a sign the text came out of a chatbot, fairly or not.

### No self-congratulatory framing

Not "after successfully driving X, I was promoted to Y". State it flat: "I joined as X in [date]; by [date] the role expanded to Y."

### Use company names, not pronouns

Write "Acme's engineering strategy", not "their engineering strategy".

### Never invent personal facts

No invented dates, motivations, hobbies, routines, or family details. This is the single most common way these documents go wrong: a plausible-sounding "two years ago", an invented reason for building something, a hobby nobody has. If it is not in `background.md`, ask.

### Numbers must survive scrutiny

State a result in the form that stays true when someone asks the follow-up question. If volume changed while the metric changed, give a rate or a before-and-after pair, not a bare percentage.

Bad: "cut reopened support tickets by 60%."
Good: "reopened tickets went from 9 per 100 to 3 per 100, while ticket volume doubled."

The bare percentage can be arithmetically true and still misleading, because it hides whatever was changing underneath it. Assume the interviewer will do the division.

---

## Keep It Lean, Especially the Summary

The failure mode is stacking: adding one more technology, one more number, one more clause explaining why something mattered. Each addition looks like an improvement on its own; together they turn bullets into paragraphs.

**The summary is where this matters most.** Four sentences, no more:

1. The career arc: how long, from what to what
2. Two or three signature builds
3. What you are responsible for now
4. Optional: one line of direction

**Do not add a fifth editorialising sentence.** Commentary on yourself ("most of it was correctness-critical, where a quietly wrong answer costs more than a crash") reads as self-narration on a CV. That observation is cover letter material.

Keep bullets to one idea each. When tempted to add a clause explaining why something mattered, stop: one or two bullets in the whole CV can carry that, not every one. Detail that gets cut is not lost, it belongs in the cover letter or the interview.

---

## Voice: Write Like a Person, Not a Bot

The dense keyword-packed register reads like a machine. Write like someone explaining their work to a colleague.

- **Vary sentence length.** Let some bullets end on a short sentence that lands the point: "Nobody had read those logs in a year." Uniform bullet length is the strongest bot tell.
- **Cut the lists.** Three plain items beat seven formal ones. "codebase, tickets, docs", not the full enterprise inventory.
- **Say why, not just what.** "Rewrote the nightly import because it was failing silently on bad rows, not because it was slow" beats "refactored the nightly data import for improved reliability and performance".
- **Kill abstract nouns.** No "synergistic enablement layer", no "enterprise-grade delivery". Use concrete verbs.
- **Write plainly, not well.** The failure mode is not robotic any more, it is _writerly_. Cut these on sight; they are a language model's habits, not the owner's:
  - **Balanced antithesis**: "matters less at launch and more at scale". Split it into two short sentences
  - **Aphoristic closers**: "the code speaks for itself". One per letter at most, and none on a CV
  - **Clever openers**: "Spreadsheets were my first programming language". State the fact instead
  - **Rhythmic triples with literary cadence**. Three plain sentences beat one elegant list
  - **The stacked clause**: one sentence doing three jobs, often ending in a comparison such as "more than any tool ever did". Count the ideas in a sentence. More than one means split it
- **The "X rather than Y" tic.** "Rather than", "instead of", "not X but Y": each is fine once. A dozen in two pages is a machine signature, and a reader notices it before they can name it. Allow one per CV. The fix is never to delete the fact: state what is true and drop the alternative it is being compared against
- **Read the owner's own messages for the register.** However they write to you in this session is closer to their real voice than any rule here
- **Target register:** average sentence around 12 to 14 words, ranging from 3 to about 35. Plain connectives (so, because, and) rather than elegant ones (which is why, and it is that). If a sentence sounds good read aloud, check whether it is doing work or performing.
- Trade-off: slightly less ATS keyword density, much better with a human reader. Worth it for judgment-led roles, less so for a big-company portal that screens on keywords first. Adjust per posting, do not abandon.

**Check before shipping any CV:**

```bash
python -c "
import fitz, re
t = ''.join(p.get_text() for p in fitz.open(r'[Company]/[Date - Position]/[Your Name] CV.pdf'))
for pat in ['rather than', 'instead of', 'not just', 'the difference between']:
    print(pat, len(re.findall(pat, t)))
"
```

Two or more hits on `rather than` means rewrite.

---

## CV Rules

### Contact block

Every CV carries name, title, location, email, LinkedIn, phone and, for technical roles, GitHub. The generators support all of them; a field left empty is simply omitted, so an empty `phone` silently ships a CV nobody can call.

### Never change the title

`personal.title` is always the owner's real current title. Never swap it to match the posting. Role titles inside `experience` are historical fact and equally off-limits.

Tailoring happens in the summary, the bullets, and the skills. Never in the titles.

### Keep the CV company-neutral

Never write the target company's name, product, city, or relocation intent in the CV. A reader should not be able to tell which posting it was written for. Mirror the company's language and priorities through which projects lead and how bullets are worded, not through explicit references. Company-specific hooks belong in the cover letter.

### A bullet opens with the build

Write what was built, how it worked, and the number. Nothing after the number.

Bad, because it opens on the posting's abstraction and closes on a maxim:

> Use automation where it adds value and keep people where judgment matters. On a support
> system most tickets were routine, so a rule closed those. Knowing what not to automate is
> the real skill.

Good:

> Built automatic ticket routing for 40,000 tickets a month, with a rule deciding which ones
> skip the queue. Password resets and invoice copies go straight to self-service, and agents
> keep the rest. First reply time fell from 9 hours to 2.

### No war stories, and a fix is not a bullet

A CV bullet is not a narrative. Cut the setup line ("Found why the import kept failing"), the twist ("it turned out to be the clock, not the code") and the comparative boast ("further than any rewrite did"). Fold a fix into the bullet for the system it fixed, as a clause, and stop at the outcome.

### When the company's product mirrors one of your systems, lead with it

Ask what the company's **product** does, not only what the **role** does. If one of the owner's systems is that product in another setting, put it in the first bullets and the summary, and make it the letter's link to the company. A generic strength that matches the job title loses to the one system that matches what the company actually sells.

### Put every bullet under the employer it happened at

Check this on every CV. A bullet filed under the wrong employer reads as a lie the moment an interviewer asks a follow-up question.

### Show the whole range, do not narrow the CV to the posting

A CV tuned to one job description throws away the reason to hire someone who covers several areas. A company has more than one problem. Keep the posting's subject in the first bullets, then give the owner's other domains real space, and keep a skills group for a domain the company works in even when the posting never names it. **Test:** if a reader finishes the CV able to describe only one thing the owner can do, it is over-tailored.

**Keep the fact, lose the answer-the-posting shape.** A standalone bullet for one keyword from the posting reads like a form answer, and so does a skills block that mirrors the posting's own list. Do not delete the true fact: fold it into the bullet for the system it belongs to. A gap found by `/screen-cv` is information for the owner, not a to-do list for the CV.

### Reverse-chronological order, always

Most recent role first. Do not reorder roles by relevance; it reads as an error and breaks ATS parsing. Surface relevant work by leading the _bullets_ and the summary with it instead.

### The summary summarises the career, not the job

The `summary` is about the owner: the span, the arc, the signature builds, where they are now. Adjust emphasis and swap which projects are named per role. **Never mirror the job description.**

Two ways this reliably goes wrong:

1. **Opening with the job's framing instead of the career.** "I help teams ship faster with better tooling" is the _posting's_ angle, not a career summary. The first sentence is always the arc.
2. **Adding editorialising sentences** about what kind of engineer you are. Cover letter material.

**Tinker by swapping which builds get named** and by naming the employer's domain. Change nothing else.

### Never talk down the current role

Banned in every form: anything saying the owner wants to get away from what their current job involves, such as "I want to step back from leading people". These tell an employer you do not want the job you have, and read as a complaint. If a posting is an IC role and the seniority needs explaining, that belongs in the cover letter, in the owner's own words, not stamped on every CV.

### Never mention remote / hybrid / onsite

Not yours, not a past employer's. Describe an employer by size, product, and client base only. Working arrangements are a negotiation, not a CV fact.

### Always convey growth potential

Every application should carry that the owner knows they can do more than they have done. Show it through trajectory (junior title in year X to current title in year Y). **Never** frame a move as preferring unsolved problems over solved ones, or as being tired of past work. Frame it as a new direction they are ready for.

---

## Always recommend a layout before generating

There are two CV layouts. Never silently pick one: say which this posting calls for and why, in one line, generate it, and give the command to switch.

- **`generate_cv_scan.py`** (skills at the top, figures bolded) when a filter or a recruiter skims it first: agencies, job boards, large companies with an applicant tracking system, postings that are a checklist of technologies, individual-contributor titles
- **`generate_cv.py`** (summary first, skills last) when one person reads it end to end: leadership titles, startups where a founder reads it, postings written in prose about judgment and ownership
- **Tie-break**: scan layout if a filter sees it first, template if a person does. When genuinely split, pick the scan layout, because its skills block survives a skim

The layout is never a reason to change the content. Same `cv-data.json` either way.

---

## Cover Letter Rules

### Never open by quoting the company's own copy

Do not open by quoting their tagline, value, or posting language and commenting on it. It reads as grading their marketing and delays saying who is writing.

### Structure

1. **Who I am**: name, current role, company, scope
2. **Why I am writing** about this specific role
3. **What I have built** that is relevant, with the reasoning visible
4. **Where I align**, framed as the owner's own qualities rather than a reading of their words
5. **Anything practical that is genuinely a constraint**: relocation, residency, availability
6. **Close**

Referencing the posting is fine, but late and lightly, never as the opening move.

### Say what you contribute, not what appeals to you

When explaining why you want a role, write what you can **contribute**, not what you find attractive about the company's situation. The second is an observation about them; the first is an offer.

"What attracts me is how fast you are growing" became "growing a team this fast is work I can help with directly." Same fact. The first version makes you a spectator commenting on their situation; the second puts you in the work.

### Every letter says why this company

A short, plain paragraph near the top, in the owner's own words, saying why they want this company. Use a real fact about what the company does, connect it to the owner's work, and end on what they bring. Wanting to join is fine; being a spectator commenting on the company's situation is not. **Never invent a motivation.** If `background.md` has no reason for this company, ask, or draft one from the owner's general motivation and flag it for them to confirm.

### No defensive padding

State the fact and stop. Do not add reassurance against a doubt the reader has not raised.

Cut: "and I plan to stay for the long term", "this is not a decision I made lightly". Each was pre-empting a flight-risk worry, and each made the letter sound like it was arguing with an objection nobody made.

"I am in [city] and would like to relocate to [city] with my family." is complete. Anything after that is defending.

### Relocation is a wish, not a plan

Write relocation as something you **want**, not something already happening. "I would like to relocate to [city]" or "I hope to move to [region]", never "I am relocating" or "I would be relocating".

Stating it as a done deal overclaims, and it removes the implicit question worth leaving open: whether the company can support a move. Phrasing it as a desire invites them to answer that.

### Disclose hard constraints, never volunteer missing nice-to-haves

There is a real difference:

- **Disclose**: location, visa, residency, work authorization, time zone. These surface anyway, hiding them wastes everyone's time, and raising them early signals you read the terms. Keep it to a short paragraph near the end, with an easy way for them to say no.
- **Do not volunteer**: a missing _preferred_ qualification. Nobody is screened out for a nice-to-have, no competing candidate confesses theirs, and it ends the letter on what you lack.

A letter once closed by admitting the writer had never published on the topic, which was a preferred qualification only. The letter's job is to advocate. Honesty means not claiming false things, not listing every shortfall.

If a gap is genuinely central to the role, it can be named once, briefly, framed as the reason to take the role rather than an apology. Confirm with the owner before including it.

### What a cover letter is for

**Say hi, and say the things that are not in the CV.** That is the whole job.

Letters keep drifting back into narrating CV content. If a fact is on the CV, the reader already has it. Repeating it in prose wastes the one document that can say something a CV cannot hold.

**Belongs in the letter:**

- Who you are, briefly
- Why this role, in your own words
- How you work and how you think: your principles, what you find interesting about a class of problem
- Judgment and opinions, not achievements
- Anything human: relocation, family, why this move
- Anything practical they need to know

**Does not belong:**

- Metrics already on the CV
- Project descriptions the CV already carries
- Your own bugs and failures. Volunteering a mistake in a document meant to advocate for you reads as confessional. It is a good interview answer when asked, and strange to raise unprompted
- Anecdotes reached for because the posting used a keyword. Say the plain relevant fact instead

A short letter that says something new beats a long one that restates the CV. If a paragraph could be deleted without losing anything the CV does not already say, delete it.

### Never announce that something is not on the CV

Do not open a paragraph with "Not mentioned on my CV:" or any variant. Just say it.

### Three rewrites of one paragraph means the paragraph has no job

If the owner has rejected the same paragraph three times, stop polishing it and delete it, then check whether the letter lost anything. The tell is an opening device that announces a point instead of making it: "Let me share three lessons", "Here is what I believe", "What few people realise". A paragraph that needs that scaffolding has no single idea, and no rewrite will give it one.

### Always work in the owner's core philosophy

`background.md` has a **Working Philosophy** section. Whatever is written there goes into every cover letter and every application answer, in the owner's own words, not paraphrased into something blander.

This is what makes the letter sound like a person rather than a template. If that section is empty, ask for it before writing a letter.

### One page

Cover letters must fit one page. Check with the generator and trim if the signature spills.

---

## Confidentiality: the current employer's internals

If the owner is still employed, the CV and letters will be read by other companies, sometimes competitors. Write **what the owner owns, what it achieves and what they decided**. Do not explain **how the employer's advantage is built**: internal architecture, unannounced products, named internal tools, client identities, internal methods.

- **The test is whether it is public.** Anything on the employer's own website, a published case study or a press item can be quoted freely, in the employer's wording
- **Give a hint, not the mechanism.** "Built the internal search the support team uses" stays. How it ranks results goes. If a cut would leave the reader unable to tell what the owner did, it is too deep: shorten to the capability instead
- These details remain fine in an interview, where the owner controls what they say. The rule is about documents that get forwarded and filed
- Record anything the owner marks as confidential in `background.md`, with a note never to write it

---

## Salary Questions

**Never disclose current salary.** Disclosing anchors offers to what the owner already earns instead of to the role's budget, and the gap is often large.

- Where a form demands current salary: leave blank, "prefer not to disclose", or redirect to expected salary
- Anchor desired-salary answers on **the posted range and the owner's years of experience**, never on what feels like a raise to them
- If `background.md` records a target range, use it

### If the owner needs a work permit, the permit sets a floor

Many countries attach a minimum salary to skilled work permits. Below it the employer legally cannot sponsor, so a low ask does not make the owner cheaper, it makes them unhireable. Before writing any salary answer for such a country:

1. Look up the current threshold for the owner's age and permit type from the government's own page. They change every year
2. Check what counts toward it. Often only base salary does, so a band quoted "including holiday allowance" or bonus has to be converted first
3. Never write, suggest or accept a figure below the threshold plus a margin for the yearly increase, and flag any posted band whose bottom half falls under it
4. Naming the threshold in a salary answer is fine. It is a public rule, and it is the one salary argument that does not depend on current pay

Wanting to "just get accepted" is not a reason to go below it.

---

## File Organization

One folder per company, then one subfolder per position, named with the date the owner gave you the link:

```
[Company Name]/
  [YYYY-MM-DD - Position Title]/
    job-posting.txt      starts with "GIVEN: YYYY-MM-DD" and "LINK: <url>"
    [Your Name] CV.pdf
    cv-data.json
    Cover Letter - [Company Name].txt
    Cover Letter - [Company Name].pdf
    Answers - Application Form - [Company Name].txt
```

- **Save the posting text in `job-posting.txt`.** Postings disappear. The first two lines are always `GIVEN:` and `LINK:`
- **Record what happened with a `STATUS:` line** in the same file, and keep it current: `not sent`, `sent 2026-03-04`, `rejected at CV`, `interview`, `offer`. Without it there is no way to tell later whether applications are failing at the screen or after a call, and those need different fixes
- **Run `python build_tracker.py`** after adding or updating an application. It rebuilds `Job Applications.csv` from the folders, status included
- **A posting re-listed under a new link keeps its first date.** Add the new link to its `job-posting.txt` instead of making a second folder
- Clean the position title for Windows: no `/ \ : * ? " < > |`, no job IDs
- Postings reviewed and skipped go in `_skipped-postings.json`, never in a folder

**The CV filename is always the same across every application**, exactly `[Your Name] CV.pdf` with no company name, variant label, or date appended. The folder identifies the application; the recruiter gets a clean filename.

**Never overwrite a document the owner has already seen.** When they ask for an alternative version, write it to a new filename (`[Your Name] CV - Short.pdf`) and leave the original. Regenerating the same document after an edit they asked for is fine.

**Always keep `cv-data.json` in the position folder.** Never write to a temp file and delete it. When a fact turns out to be wrong later, every affected CV needs regenerating, and without the source JSON that means rewriting from scratch.

---

## Cover Letter File Format

The generator will silently mangle the letter if this is wrong.

`generate_cover_letter.py` treats **everything before the first blank line as the letterhead**: line 1 becomes the name in large type, every following line is joined with " | " as the contact line. It then stamps today's date. So the `.txt` must always start with:

```
Your Name
City, Country
you@example.com
linkedin.com/in/yourhandle

Dear [Company] Team,

<first body paragraph>
```

**The salutation is not optional.** Every letter opens `Dear [Company] Team,` (or `Dear [Name] and the [Team] team,` when a hiring manager is actually named in the posting).

End with:

```
Sincerely,

Your Name
```

If the file opens straight into prose, the whole first paragraph is rendered as the name block and the letter comes out broken. **Always render the PDF and read back the text after generating**, not just the page count: a page count of 1 does not prove the letter is intact.

Because the letterhead already carries the name, open the body with "I am [First name], and I lead ..." rather than "My name is [Full name]", which repeats it.

---

## Generation Commands

```bash
python generate_cv.py --output "[Company]/[Date - Position]/[Your Name] CV.pdf" --file "[Company]/[Date - Position]/cv-data.json"

python generate_cv_scan.py --output "[Company]/[Date - Position]/[Your Name] CV.pdf" --file "[Company]/[Date - Position]/cv-data.json"

python generate_cover_letter.py --output "[Company]/[Date - Position]/Cover Letter - [Company].pdf" --file "[Company]/[Date - Position]/Cover Letter - [Company].txt"

python build_tracker.py

python generate_company_profile.py --file profile-data.json --output "[Your Name] - Professional Profile.pdf"
```

Requires `reportlab`. `pymupdf` is used to render previews and check page counts. Both are in `requirements.txt`.

Both CV generators read the same JSON. Wrap any phrase in `**double asterisks**` and it renders bold in either layout. The scan layout also bolds figures automatically and uses an optional `experience[].domain` tag; the template ignores it. Scan-layout extras: `--no-summary`, `--no-emphasis`, `--underline-numbers`.
