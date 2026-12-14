# Vetting and ranking leads

Tracker labels and board summaries are often wrong. Vet every lead **on the actual posting** (the ATS page or its API), and write the record back to the tracker, for skips too, so there is always a reason on file.

## The vetting record (one per lead)

| Field | What to write |
|---|---|
| Pay ($/hr) | Hourly equivalent (annual / 2080, monthly x 12 / 2080). Blank if not posted. |
| Pay as Posted | The posted range verbatim |
| Work Auth Text | **Quote** the sentence about sponsorship / citizenship / clearance, or "None stated" |
| Degree / Grad Window | e.g. "BS/MS, graduating Dec 2027 - Jun 2028" |
| Season / Dates | e.g. "Summer 2027, 12 weeks" or "Co-op Jan-Aug" |
| Role Summary | 1-2 sentences: team, what you'd build, stack |
| Verdict | PASS / MAYBE / SKIP |
| Vetting Reason | Why, in one line (the rule that decided it) |
| Fit Notes | Which of the candidate's experiences match, and the main gap |

Subagents work well here: give each a slice of unvetted rows and require exactly these fields back.

## Default rules (override with `context/preferences.md`)

SKIP when the posting:
- excludes the candidate's work authorization (e.g. "no sponsorship", "US citizens only", clearance, ITAR / "US person") - unless preferences say to keep top-tier companies flagged
- has a degree or grad window the candidate can't meet (PhD-only, undergrad-only, freshman/sophomore programs) - **but** a posting asking for a slightly later grad date is still worth applying to; keep the true date in every field
- is the wrong season or a co-op that overlaps school
- caps experience below what the candidate has, or is clearly a different track (sales, hardware) 
- is below the pay floor (MAYBE instead if everything else is strong and the floor has been relaxed)
- was posted more than ~6 weeks ago (low odds)

MAYBE when pay isn't posted (pass at well-known companies, flag it), or one requirement is unclear.

## Ranking "the next N"

Pick from the top of the **whole** unapplied PASS pool, not the next rows in sheet order:

1. **Recency** - newest postings first; early applicants have better odds.
2. **Odds** - eligibility clearly met, strong profile match, location preference.
3. **Pay**.
4. **Company tier** - include at least one big-tech / top-tier company in every batch.
5. **Company caps** - check how many applications the candidate already has at that company (`tracker.py stats`) and known caps (some firms allow only 2-10 active applications; some boards cap weekly). Don't re-pick the same req under a different brand name.

Present the batch as a short table: rank, company, title, posted, pay, ATS, why it fits, any red flag. Then start tailoring unless the candidate wants to change the picks.

## Keep the pool full

If fewer than ~10 PASS leads remain, start a sweep (or a background sweeper, see `automation.md`) *before* the candidate asks for the next batch. Running dry mid-session wastes their time.
