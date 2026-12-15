# Job Search Copilot: a Claude skill for the whole job hunt

A Claude skill that runs the busywork of a job or internship search: it finds postings, checks whether you qualify, tailors a one-page resume for each one, drafts answers in your own voice, fills out application forms, tracks every application, finds people who could refer you, and helps you prepare for interviews.

I built it while applying to Summer 2027 internships. I had a few hundred applications going through Workday, Greenhouse, Ashby, iCIMS, SmartRecruiters and more. Every rule in this skill comes from a real mistake or a real fix from that search. Some examples: a form marked "done" whose last page was still blank; a scraped job board that got my account restricted; a resume upload that wiped every field I had already filled.

> **Made by [Madhur Jajoo](https://github.com/Madhur20).** MIT licensed. Issues and pull requests are welcome.

---

## What it does

| Stage | What Claude does | What you do |
|---|---|---|
| **Setup** | Reads your old resumes and notes, interviews you, and builds a `context/` folder of verified facts, form answers, voice rules and stories | Check the facts and settle any conflicts |
| **Find leads** | Pulls postings from public ATS APIs (Greenhouse, Ashby, Lever, SmartRecruiters, Workday), career pages and public lists. Removes duplicates and adds the rest to `leads.xlsx` | Tell it what you're looking for |
| **Vet and rank** | Reads each posting. Records pay, the exact work-authorization wording, the degree or graduation window, the season, a summary and a PASS/SKIP reason. Ranks leads newest first, then by fit, pay and company tier | Approve the batch |
| **Tailor** | Writes one resume per job in reusable numbered slots, using only verified claims, and checks that each one fits on exactly one page | Spot-check it |
| **Write** | Drafts short answers, cover letters, recruiter emails and LinkedIn notes in your voice, under 100 words by default | Edit anything you want |
| **Apply** | Fills each form completely in your browser, stops at **Submit**, and tells you what's left. While you review one batch, it fills the next | Sign in, solve CAPTCHAs, press Submit |
| **Track** | Updates the spreadsheet status and a dated application log the moment you confirm a submission | Say "submitted" |
| **Referrals** | Finds the company's email format and five or more people from public sources (alumni first) and drafts the messages | Send them yourself |
| **Interview prep** | Builds prep docs for recruiter screens, one-way video interviews, and behavioral and technical rounds | Practice |
| **Gaps** | Compares your profile with real postings and suggests unusual projects that close the gaps | Choose which to build |

## Ground rules it follows

1. **It never invents anything.** Every claim must come from your context files or from you. Claims that are disputed or still in progress go in `claim-ledger.md` and stay out of your applications until you clear them.
2. **You press the final Submit.** It only submits for you if you say so for that specific run.
3. **Passwords, new accounts, verification codes, CAPTCHAs and signatures are yours.** It opens the page, asks you, and continues once you're done.
4. **It doesn't bulk-scrape sites you're signed into** (LinkedIn, Handshake, Indeed and similar). It uses public ATS APIs instead.
5. **It writes the way you write.** No em dashes, no buzzwords, no "I'm passionate about".

---

## Install

You need one of: **Claude Code** (CLI, desktop or IDE), the **Claude apps** with Skills enabled, or the **Claude Agent SDK**.

### Option A: Claude Code plugin (easiest to keep updated)

```
/plugin marketplace add Madhur20/job-search-skill
/plugin install job-search@job-search-skill
```

### Option B: Copy the skill folder (Claude Code)

```bash
git clone https://github.com/Madhur20/job-search-skill.git
mkdir -p ~/.claude/skills
cp -r job-search-skill/skills/job-search ~/.claude/skills/
```

Restart Claude Code. Use `~/.claude/skills/` to make the skill available in every project, or `<project>/.claude/skills/` to make it available in one project only.

### Option C: Claude.ai / Claude desktop app

1. Download this repository as a ZIP, or run `cd skills && zip -r job-search.zip job-search`.
2. In Claude, go to **Settings → Capabilities → Skills** (code execution must be turned on) and upload `job-search.zip`.
3. In the web app, scripts that need your local files (the resume builder and the tracker) run in Claude's sandbox. Upload your files to the chat, or use Claude Code to work with local files.

### Requirements

| For | Install |
|---|---|
| Lead tracker (`tracker.py`) | Python 3.9+ and `pip install openpyxl` |
| ATS fetcher (`ats_fetch.py`) | Python 3.9+ (standard library only) |
| Resume builder (`build_resume.sh`) | A LaTeX engine: [MacTeX](https://tug.org/mactex/) / TeX Live (`xelatex`) or [tectonic](https://tectonic-typesetting.github.io/) |
| Filling forms in the browser | A browser tool for Claude: [Claude in Chrome](https://claude.ai/chrome) (recommended, because it uses your existing logins), the Claude desktop app's built-in browser, or a Playwright MCP server |
| Background sweeps (optional) | Claude Code scheduled tasks or `/loop` |

---

## Quick start (about 30 minutes, once)

**1. Create your workspace**

```bash
bash ~/.claude/skills/job-search/scripts/init_workspace.sh ~/JobSearch
```

This creates:

```
~/JobSearch/
  context/        your facts, form answers, preferences, voice, stories (templates to fill)
  resumes/base/   one base resume per role family (a LaTeX template is included)
  resumes/slots/  reusable tailoring slots
  resumes/tailored/Slot N - Company/Resume.pdf
  job-descriptions/  cover-letters/  prep/  inbox/
  leads.xlsx      the tracker
```

**2. Add your material.** Put your current and old resumes, transcripts, cover letters, LinkedIn PDF, project READMEs and any past application answers in `~/JobSearch/inbox/`.

**3. Run setup.** Open Claude in `~/JobSearch` and say:

> Set up my job search workspace at ~/JobSearch.

Claude reads everything, fills `context/candidate-profile.md`, lists any conflicts it finds, and asks you one batch of questions to fill `context/form-defaults.md`. Those questions cover work authorization, availability, voluntary self-identification answers and links.

**4. Review two files yourself.** Check `candidate-profile.md` and `form-defaults.md` carefully, because every application will use them.

**5. Set your preferences** in `context/preferences.md`: target roles, level, locations, pay floor, sponsorship rule, batch size.

**6. Make the rules stick across sessions.** In Claude Code, add this line to your `CLAUDE.md` (or project instructions): `Job search workspace: ~/JobSearch. Read context/README.md, preferences.md and form-defaults.md before any job-search task.`

---

## Everyday use: things to say

| Say | What happens |
|---|---|
| "Find new SWE and ML internships posted this week" | Runs a sweep, removes duplicates, adds the rest to `leads.xlsx`, then vets and reports the top new leads |
| "Vet the unvetted leads" | Writes a full vetting record on every row, including the ones it skips |
| "Give me the next 5 to apply to" | Ranks the unapplied PASS leads (newest first, then fit, pay and tier) and shows a table |
| "Tailor resumes for these" | Assigns each job a slot, tailors in parallel, and builds a one-page PDF for each |
| "Fill them" | Opens each application in your browser, fills it completely, and reports each one as it's done |
| "Submitted. Next 5." | Marks them Applied, logs them, and starts the next batch |
| "Answer this for Acme: Why do you want to work here?" | Writes an answer under 100 words in your voice, drawing on your story bank |
| "Find referral contacts for the top 10 leads" | Finds email formats and people from public sources, and drafts messages for you to send |
| "I have a recruiter call with Acme tomorrow" | Researches the company and the call, and writes a prep doc |
| "What am I missing for ML engineer roles?" | Writes a gap report from real postings and suggests projects to close the gaps |
| "What resume did we send to Acme?" | Looks up the slot and the saved job description |

## Scripts (usable on their own)

```bash
S=~/.claude/skills/job-search/scripts

# Pull internships from public ATS boards
python3 $S/ats_fetch.py greenhouse stripe --match "\bintern(ship)?s?\b" --json new.json
python3 $S/ats_fetch.py --boards $S/../examples/boards.csv --match "\bintern(ship)?s?\b" --json new.json

# Tracker
python3 $S/tracker.py add   ~/JobSearch/leads.xlsx new.json     # dedupes on URL, req ID, company+title+location
python3 $S/tracker.py list  ~/JobSearch/leads.xlsx --n 10       # ready leads, newest first
python3 $S/tracker.py set   ~/JobSearch/leads.xlsx 14 "Application Status" "Applied 2027-01-05"
python3 $S/tracker.py stats ~/JobSearch/leads.xlsx              # verdicts, statuses, applications per company

# Build a tailored resume slot (checks it is 1 page with no overflow)
RESUME_NAME="Jane_Doe_Resume" bash $S/build_resume.sh ~/JobSearch 3 "Acme"
```

To find a company's board name, look at the URL of any of its postings: `job-boards.greenhouse.io/<board>/...`, `jobs.ashbyhq.com/<board>`, `jobs.lever.co/<board>`, or `<tenant>.wd5.myworkdayjobs.com/<site>` (for Workday, use `tenant/wd5/site`).

## Repository layout

```
skills/job-search/
  SKILL.md                 entry point: golden rules, workspace layout, which reference to read for each request
  references/              loaded only when needed
    setup.md               building the context workspace
    lead-sourcing.md       public ATS APIs, trackers, removing duplicates, staying unbanned
    vetting-and-ranking.md vetting record, PASS/SKIP rules, ranking
    resume-tailoring.md    slots, hard rules, parallel tailoring, critique mode
    writing.md             answers, cover letters, emails, voice
    application-forms.md   filling forms in one pass, hand-offs, batches
    ats-gotchas.md         Workday, Greenhouse, Ashby, Lever, iCIMS, SmartRecruiters, Eightfold, Oracle, caps
    tracking.md            statuses, the log, reconciling
    referrals.md           public-source contacts and message templates
    interview-prep.md      recruiter screens, one-way video, technical and behavioral prep
    skill-gaps-and-projects.md
    automation.md          background sweeper, daily list sync, opt-in unattended runs
  scripts/                 init_workspace.sh, ats_fetch.py, tracker.py, build_resume.sh
  templates/context/       the 10 context files you fill in
  templates/resume/        one-page LaTeX resume template
  examples/boards.csv
```

## Privacy

All your data stays in your own workspace folder, and nothing in this repository collects it. Keep your workspace **out of public repositories**: it holds your work-authorization details, voluntary self-identification answers and contact information. The `.gitignore` here excludes a `context/` folder and `leads.xlsx` at the repository root, in case you keep your workspace inside a clone.

## Disclaimer

This tool helps you apply. It doesn't replace your judgment. Read what goes out under your name, follow each site's terms of service, and check immigration or legal questions with your school's international office or an attorney.
