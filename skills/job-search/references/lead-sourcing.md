# Lead sourcing: finding postings without getting blocked

Goal: a steady stream of *new* postings that match `context/preferences.md`, deduped against everything already in the tracker.

## Source priority (safest and freshest first)

1. **Public ATS job-board APIs** - structured JSON, posting dates, no login. Use `scripts/ats_fetch.py`.
   - Greenhouse: `https://boards-api.greenhouse.io/v1/boards/<board>/jobs` (add `/<id>?questions=true` for one job's full description and form questions)
   - Ashby: `https://api.ashbyhq.com/posting-api/job-board/<board>?includeCompensation=true` (often includes pay)
   - Lever: `https://api.lever.co/v0/postings/<board>?mode=json`
   - SmartRecruiters: `https://api.smartrecruiters.com/v1/companies/<id>/postings`
   - Workday: `POST https://<tenant>.wd<N>.myworkdayjobs.com/wday/cxs/<tenant>/<site>/jobs` with `{"searchText":"intern","limit":20,"offset":0}`; one job: `GET .../wday/cxs/<tenant>/<site>/job/<path>`
   - Find a company's board name from the URL of any of its postings (`job-boards.greenhouse.io/<board>/jobs/...`, `jobs.ashbyhq.com/<board>`, `jobs.lever.co/<board>`).
2. **Company career pages** for big companies with their own portals (Amazon, Google, Microsoft, Apple, Meta, banks on Oracle HCM, Eightfold sites). Many expose a JSON search endpoint the page itself calls; check the browser's network tab once and reuse it politely.
3. **Public trackers and lists** - e.g. community-maintained GitHub internship/new-grad lists (SimplifyJobs-style READMEs), newsletters the candidate subscribes to, a16z/YC portfolio job boards' public pages, Levels.fyi intern pay lists for "top paying companies".
4. **Signed-in boards** (LinkedIn, Handshake, Indeed, Wellfound, TrueUp, Work at a Startup) - **titles and links only, a few pages, human pace, with the candidate's OK.** Look up the full description on the company's own ATS instead. One real account got restricted for automated reading; caps exist (e.g. Work at a Startup blocked after ~6 applications in a week).

## Build a company list once, reuse it

Keep a `Companies` list (in `preferences.md` or a tracker tab): company, ATS, board slug, tier, typical pay, notes (application caps, sponsorship history). Grow it each sweep. A sweep is then just `ats_fetch.py --boards boards.csv --match "<regex>" --json new.json` plus the career-page and tracker checks.

Good title regex starting points:
- Internships: `\bintern(ship)?s?\b|co-?op|summer 20\d\d` (the closing `\b` keeps "Internal Audit" and "Internationalisation" out; a bare `\bintern` matches both)
- New grad: `new grad|university grad|early career|graduate|entry level|engineer i\b`
- Exclude obvious misses after fetching (PhD-only, hardware, sales) in vetting, not in the regex, so nothing is silently lost.

## Dedupe (before anything else)

`tracker.py add` skips a lead when any of these match an existing row:
- normalized URL (tracking parameters and trailing slash removed; job-ID parameters like `gh_jid` kept)
- job/req ID found in the URL (long number or UUID) or the `req_id` field
- normalized company + title (suffixes like Inc/LLC removed, filler words removed)

Also watch brand variants by hand ("Activision Blizzard" vs "Blizzard", "Meta" vs "Facebook", parent vs subsidiary). The same req ID across brands is the same job.

## Sweep hygiene

- Record every source checked and its result (a `Sources` tab or a line in the sweep report), so the next sweep knows what's covered.
- Put each sweep's raw output in a dated JSON file before adding, so nothing is lost if a write fails.
- Close the workbook in Excel before writing; `tracker.py` refuses if a lock file exists and always backs up first.
- Postings older than ~6 weeks are low value; note the posted date for every lead (verify on the job page when the source lacks one).
- Report at the end: how many found, how many new after dedupe, how many PASS after vetting, top 5 new by rank.
