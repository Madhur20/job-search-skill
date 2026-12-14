# Resume tailoring

Never upload an untailored base resume. Every application gets a copy tailored to its job description, built from verified facts only.

## Slots: reuse, don't multiply

Tailoring 100+ jobs makes 100+ files nobody can find. Use numbered slots instead:

- Source: `resumes/slots/slot<N>.tex`
- Output: `resumes/tailored/Slot <N> - <Company>/<Name>_Resume.pdf`
- Assigning a new job to a slot overwrites it and renames the folder, so the folder always shows which company holds it. The recruiter-facing file name is always the same clean `<Name>_Resume.pdf`.
- Record the slot in the tracker's "Resume Used" column *and* save the JD to `job-descriptions/Slot<N>-<Company>.txt`, so "what resume did we send X?" is answerable later. Slots that were already sent should not be reused until the candidate's process with that company is over, or keep the PDF copy in the log.

## Steps

1. **Read the JD.** Note: intern vs full-time, must-have vs nice-to-have skills, repeated keywords, team/product, seniority signals.
2. **Pick the closest base** from `resumes/base/` (by role family; intern vs full-time variant if grad dates differ). Copy it over the slot file. Never edit the base.
3. **Tailor:**
   - Reorder bullets so the most relevant come first; swap in the best-matching project(s).
   - Reword using the posting's vocabulary **only where the claim stays true**.
   - Reorder the skills line to lead with what the JD asks for; never add a skill the candidate hasn't used.
   - Adjust coursework to the role. Set the PDF title metadata to company + role.
4. **Build:** `bash scripts/build_resume.sh "$WS" <N> "<Company>"`. It must say `pages=1 overfull=0`. Fix and rebuild until it does (tighten wording; don't shrink fonts below ~10pt or margins below ~0.5in).
5. **Look at the PDF** once for layout and wording.
6. **Report:** base used, main changes, keywords matched, and every requirement the candidate does **not** meet. Never cover a gap with an invented claim.

## Hard rules

- One page, single column, ATS-friendly (no tables for layout, no images, standard section names).
- Bullets: at most two lines, strongest result first, a number where one is verified ("cut p99 latency 30%" with the source on file).
- Only claims from `context/candidate-profile.md` or the base resumes, minus anything open in `claim-ledger.md`.
- In-progress work says "in progress"; team work says team; development-set results are not called held-out results.
- Keep promotion history on the resume (both titles) even if forms use one combined entry.

## Parallel tailoring

When several jobs are queued, give each to its own subagent (3+ at once) with: the JD path, the slot number, the base to start from, and the paths to `candidate-profile.md`, `claim-ledger.md` and this file. Each returns the build line and its report. Check each PDF before uploading.

## Critique mode

"Review my resume as <Company>'s senior recruiter": score it against the JD (must-haves covered, evidence strength, clarity, length), list the top 5 changes by impact, then apply only the ones the candidate accepts.

## Non-LaTeX candidates

If the candidate keeps resumes in DOCX or Google Docs, the same slot idea applies: copy the base doc per slot, edit, export PDF to the slot folder, and check page count by opening the PDF.
