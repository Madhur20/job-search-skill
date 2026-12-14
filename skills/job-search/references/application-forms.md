# Filling application forms in the browser

Works with any browser-control tool (Claude in Chrome, a built-in browser pane, Playwright MCP). The candidate's real browser profile is best for sites where they're already signed in.

## Before the batch

1. Re-read `context/form-defaults.md` and `context/preferences.md`.
2. Re-check the batch against the tracker and `application-log.md` for duplicates, including applications the candidate made by hand or in another chat. Ask if unsure.
3. Check required uploads up front (tailored resume built? transcript? cover letter? work sample?) and ask for missing files **before** you start filling.
4. Tab setup (Chrome tab groups): keep the **first tab of your group blank** as an anchor (closing a group's first tab can dissolve the group), open each application in a new tab on the right, and **never close tabs** - the candidate closes what they've submitted. If the group disappears, recreate it with a blank first tab.

## Per application: fill completely, in one pass

1. Open the apply page. If it needs sign-in or a new account: open the sign-in page, tell the candidate, move to the next application, and come back when they say "signed in". Never create passwords or type them.
2. **Upload the tailored resume first.** Many ATSs re-parse the resume and overwrite fields; filling before uploading means redoing work. Remove any old autofilled resume.
3. After parsing, **fix the parsed entries**: merge split roles per `form-defaults.md`, delete duplicates, add missing roles and degrees (e.g. always add the bachelor's as a second education entry when there's "Add another").
4. Fill every field from `form-defaults.md` and `candidate-profile.md`:
   - Contact, links (LinkedIn, GitHub, portfolio in every links/websites section), pronouns, pronunciation
   - Work authorization exactly as recorded; be consistent across forms
   - Every work-experience description (short bullets from verified resume bullets), reason for leaving when facts support it
   - Source: the company's own careers site option unless a referral applies
   - Self-ID answers as the candidate chose
   - Optional fields count: fill them when a verified answer exists
5. Short-answer questions: draft per `writing.md`; show unverified claims to the candidate first.
6. Click Next / Save & Continue through every page yourself. The **last page** often hides screening questions (see `ats-gotchas.md`); screenshot and scroll the whole page.
7. **Verify** before reporting: re-read every field and every dropdown (wrong picks are common: "Male" substring-matches "Female", "not a protected veteran" vs "not a veteran", school autocomplete picking the wrong campus). Confirm the right resume file name is attached.
8. Stop at the final Submit. Leave legal attestations, e-signatures and consent boxes for the candidate unless they've told you otherwise.

## Report each one immediately

As soon as one form is done, post one line and move on:

> **Acme - SWE Intern** (tab 4): ready to submit. Left for you: e-signature, the "relatives at company" box. Blank: supervisor name (no verified answer).

Don't hold notes until the whole batch finishes.

## Pipeline batches

- Batch size is the candidate's call (5 or 10 is typical); store it in `preferences.md`.
- When batch N is filled, post "Batch N ready" (tabs, parked sign-in/CAPTCHA tabs) and **immediately start batch N+1** in new tabs while the candidate reviews and submits. Don't idle.
- At the start of each new ready note, check the previous batch's confirmation pages / candidate portals and update the tracker.
- If the candidate says a tab needs refilling (session timed out, form reset after upload), refill it before continuing.

## When things go wrong

- **Form reset / timeout:** refill; don't assume it saved. Workday drafts can usually be reopened from the job's apply URL after "Save and Continue".
- **Can't reach an element (iframe, shadow DOM, custom dropdown):** try the page's accessibility tree, then real clicks + typing + Enter, then ask the candidate to do that one field. Don't leave it silently.
- **Site maintenance or outage:** note it, try later; don't mark the lead failed.
- **Account creation fails:** skip, note it in the log, retry next day.
