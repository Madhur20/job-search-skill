# Tracking

Two records, always in sync:

1. **`leads.xlsx`** (via `scripts/tracker.py`): one row per lead with its vetting record, the resume slot used, and Application Status.
2. **`context/application-log.md`**: a dated, human-readable entry per application with the answers actually submitted.

## When the candidate says "submitted"

```bash
python3 scripts/tracker.py set "$WS/leads.xlsx" <row> "Application Status" "Applied 2027-01-05"
python3 scripts/tracker.py set "$WS/leads.xlsx" <row> "Resume Used" "Slot 7 - Acme"
```

Then append to `application-log.md`:

```
### 2027-01-05 | Acme | Software Engineer Intern
- Status: Applied
- Link / req ID: ...
- Resume: Slot 7 - Acme (JD saved at job-descriptions/Slot7-Acme.txt)
- Work authorization answers: as form-defaults
- Questions and final answers: "Why Acme?" -> <final text>
- Left for later / follow-up: ...
```

Don't mark anything Applied until the candidate confirms (or you see the confirmation page).

## Statuses

blank (not started) -> Ready (filled, awaiting submit) -> Applied YYYY-MM-DD -> OA / Recruiter screen / Interviewing -> Offer / Rejected / Withdrawn / Closed. Skips keep Verdict = SKIP with the reason.

## Answering questions fast

- "How many have we submitted / how many left?" -> `tracker.py stats` and `tracker.py list`.
- "What resume did we send X?" -> Resume Used column, then the slot folder / saved JD.
- "Have I applied to Y before?" -> `stats` per company plus a search of `application-log.md` for brand variants.

## Reconcile

At the start of each batch, ask whether the candidate applied anywhere outside this workflow and record it. When rejections or interview invites arrive (email, Handshake, portals), update status the same day; that history is what makes the next ranking smarter.

## Writes

Close the workbook in Excel first (the script refuses while it's open) - every write makes a backup in `backups/`.
