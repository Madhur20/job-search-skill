# Automation: background sweeps, scheduled syncs, unattended runs

Optional. Use only when the host supports scheduled tasks / background sessions, and keep every automated job inside clear limits.

## Background sweeper (keep the lead pool full)

A separate long-running session or scheduled task that only sweeps and vets, never applies:

- Cadence the candidate picks (e.g. 2-4 times a day), plus immediately when the ready pool drops below ~10 PASS leads.
- Sweeps sources per `lead-sourcing.md`, dedupes against the tracker (read a copy) and its own queue, vets per `vetting-and-ranking.md`.
- Writes to an append-only queue file, e.g. `context/lead-queue.json`, with statuses `ready / picked / dropped / closed`, plus a ranked markdown view. It never edits the workbook, so it can't collide with the application session.
- The application session picks `ready` leads, copies them into the tracker, and marks them `picked`.

Queue entry shape:
```json
{"company": "", "title": "", "link": "", "ats": "", "location": "", "pay_hr": null, "pay": "",
 "auth_text": "", "grad_req": "", "season": "", "role_summary": "", "why_fit": "",
 "prior_apps_at_company": 0, "posted_date": "", "verdict": "PASS", "reason": "", "status": "ready"}
```

## Daily newsletter / list sync

For a job newsletter or tracker the candidate follows: a daily scheduled task that reads issues not yet processed (keep a state file of processed issue IDs), extracts postings, dedupes via `tracker.py add`, and reports what was added. It must not apply, submit, or change account settings. If the source needs the candidate's login, run it in their own browser and keep it to a few page views.

## Unattended application runs (e.g. overnight)

Only when the candidate explicitly asks, **for that run**, and states the scope. Default scope that has worked:

- Only forms with no sign-in, password, verification code or CAPTCHA (Greenhouse, Ashby, Lever usually qualify).
- Same selection rules as normal; newest postings first, walking back no more than ~6 weeks.
- Whether you may tick consent boxes, type the legal name in acknowledgment fields, and press Submit must be **explicitly** authorized by the candidate for that run. Without it, fill and park for the morning.
- Forms that hit a blocked step: fill as far as possible and park them.
- A watchdog (e.g. a cron every 15-20 minutes during the window) re-prompts the loop if idle; delete it at the end time.
- Log each submission as "SUBMITTED by assistant (authorized <date>)".
- Morning report: submitted, parked (with what's needed), skipped (with reasons).
- Authorization does not carry over to the next night.

## Things automation must never do

Create accounts, enter passwords or codes, solve CAPTCHAs, scrape signed-in boards in bulk, send messages to people, or invent answers to questions without a verified fact.
