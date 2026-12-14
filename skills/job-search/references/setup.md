# Setup: build the candidate's context workspace

The whole skill depends on a verified facts base. Spend real effort here once; every later step gets faster and safer.

## 1. Create the workspace

```bash
bash <skill>/scripts/init_workspace.sh "$HOME/JobSearch"
```

This copies `templates/context/*` into `$WS/context/`, creates `resumes/{base,slots,tailored}`, `job-descriptions/`, `prep/`, and an empty `leads.xlsx` (needs `pip install openpyxl`).

## 2. Ingest what the candidate already has

Ask the candidate to drop into `$WS/inbox/` (or point you at) anything they have:

- Current and old resumes (PDF/DOCX/LaTeX), cover letters, LinkedIn export (PDF of profile)
- Transcripts, offer letters, project READMEs, GitHub/portfolio links
- Past application answers, interview notes, recruiter emails

Read all of it. Then fill `context/candidate-profile.md`:

- Education: school, degree (exact official wording), field, start/end dates, GPA (only if they want it used), honors, relevant coursework
- Every role: employer, exact title(s), location, start/end month, 3-6 verified bullets with metrics *and where each metric came from* (A/B test, dashboard, estimate)
- Projects: what it is, the candidate's own part (vs. team), stack, measured results, links (only real ones)
- Skills: only things they have actually used, grouped
- Links: LinkedIn, GitHub, portfolio, name pronunciation if they want it on forms

## 3. Resolve conflicts before they bite

Different resumes usually disagree (team size, metrics, titles, dates). List every conflict you find in `context/claim-ledger.md` and ask the candidate to settle them in one batched question. Until settled, a claim stays out of new material. Typical ones:

- A metric that appears as "20-30%" in one place and "up to 30%" in another
- "Led a team of five" vs. a three-person team
- A target or pilot result written as if achieved
- A promotion: which title to use on forms vs. the resume

## 4. Interview the candidate for form defaults

Fill `context/form-defaults.md` by asking, in one message, for everything forms ask repeatedly:

- Legal name, preferred name, pronouns, email, phone, city/state (street only if a form requires it)
- Work authorization: authorized to work in the country? need sponsorship now or later? visa type and dates (for students: e.g. F-1 / CPT / OPT / STEM OPT end dates; the official document end date for "visa expiration" questions)
- Availability / earliest start / internship season dates; notice period
- Graduation date(s) - some candidates use different dates for internship vs. full-time applications; record which goes where
- Pay expectation (or "open"), willingness to relocate, remote/hybrid
- Voluntary self-ID answers (gender, race/ethnicity, veteran, disability) or "decline to answer" - their choice
- "How did you hear about us" default (usually the company careers site)
- Standard no's: former employee, government official, relatives at company, non-compete
- Test scores, languages, high school (some forms ask)
- How to enter a promotion at one employer on structured forms (commonly one entry, one title, combined dates)
- Which roles and degrees to always enter on structured forms (e.g. always add the bachelor's as a second education entry)

## 5. Preferences and targeting

Fill `context/preferences.md`: target role families, seniority (intern / new grad / experienced), locations, pay floor, sponsorship rule (e.g. drop postings that exclude sponsorship unless the company is top-tier), companies to avoid, application caps they know of, batch size, ranking order.

## 6. Voice

Collect 2-3 things the candidate wrote themselves (emails, an essay, a LinkedIn post) and fill `context/writing-playbook.md` with their tone, words they use, words they hate. Start from the template's defaults.

## 7. Base resumes

One base resume per target role family (e.g. Software Engineer, ML Engineer, Data/Forward-Deployed), written as a senior recruiter for that family would want: strongest relevant result first, one page. If the candidate uses different grad dates for internships vs. full-time, keep an intern and a full-time variant of each. Put them in `resumes/base/`. `templates/resume/resume-template.tex` is a clean one-page ATS-friendly starting point.

## 8. Persist the standing rules

If the host supports persistent memory (Claude Code memory, Projects instructions), save a pointer: "Job search workspace is at $WS; read context/README.md first." This is what keeps rules alive across sessions.

## Done when

- Every template file is filled or explicitly marked "not applicable"
- `claim-ledger.md` lists every unresolved conflict
- At least one base resume per role family compiles to one page
- The candidate has reviewed `candidate-profile.md` and `form-defaults.md`
