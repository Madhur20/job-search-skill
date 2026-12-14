# ATS-specific gotchas

Learned the hard way across a few hundred applications. Add new ones to `context/company-notes.md` as you find them.

## Workday
- Needs an account per company tenant: hand sign-in to the candidate.
- Parser usually adds one job and one school. Add every role and every degree from `form-defaults.md`; add the Websites section (LinkedIn, GitHub, portfolio).
- Dropdowns: old listboxes stay in the DOM. Note existing `[role=listbox]` elements, open the button, pick from the newly added listbox only.
- Dates: click the month spinbutton and type `MMYYYY` (e.g. `072023`).
- Multi-page: go through every page, including Voluntary Disclosures and Self Identify. Has maintenance windows (often weekends): retry later.
- Public API for descriptions: `https://<tenant>.wd<N>.myworkdayjobs.com/wday/cxs/<tenant>/<site>/job/<path>`.

## Greenhouse
- Usually no sign-in. MyGreenhouse autofill may insert an old resume and partial education: remove it, upload the tailored PDF, check education rows.
- React-select fields: click, type, press Enter. Discipline/field-of-study dropdowns: choose the closest true field per `form-defaults.md`.
- Embedded forms: `job-boards.greenhouse.io/embed/job_app?for=<board>&token=<id>`.
- `boards-api.greenhouse.io/v1/boards/<board>/jobs/<id>?questions=true` returns every form question in advance, so answers can be drafted before opening the page.

## Ashby
- Usually no sign-in; JD and often pay via the public API.
- Fields live under `[class*=fieldEntry]`. If typing doesn't register, set the value through the native setter and fire input/change/blur; click labels/buttons for choices.

## Lever
- Single page, no sign-in. "Additional information" box is a good place for a 2-3 sentence note when it helps.

## iCIMS
- Resume upload sometimes sits in an iframe and re-parses, wiping fields (and splitting/dropping roles). Upload first (ask the candidate to attach it if you can't reach the iframe), then fill.
- Experience descriptions are often left empty after parsing: fill each one.
- Sessions time out: refill if needed.

## SmartRecruiters
- The final "Preliminary questions" page renders in shadow DOM; text extraction shows almost nothing, so it *looks* done when it isn't. Screenshot and scroll the whole page and answer everything (export control, EEO, essays, disability, veteran). Dropdowns need real clicks; scroll option lists.

## Eightfold (e.g. Netflix, some finance firms)
- `input[role=combobox]`: open with pointer/mouse events, then click the visible `[role=option]`; searchable ones need typing first. Conditional questions shift positions, so match fields by their label text.

## Oracle Cloud HCM (many banks), Phenom, Yello, Rippling, custom portals
- Often an account plus an emailed verification code: the candidate enters it.
- Rippling auto-parses the resume: check every field afterward.

## Company / board limits seen in practice
- Some companies cap active applications (examples seen: 2 on one trading firm's campus site, 10 at a large tech company, 4 at a consulting firm). Track per company in `company-notes.md`.
- YC Work at a Startup: about 6 applications per week before "You've reached your limit". Applications there send the profile plus a founder message, not a resume.
- Signed-in boards police automation: one account was restricted for scraping. Never bulk-read them.

## Universal checks
- Exact option matching for gender/veteran/disability.
- Source/referral field: the company's own careers site option unless there is a referral.
- Inline assessments (SQL puzzles, code samples, proposal uploads, video questions): flag early, prep separately.
