# Skill gaps and portfolio projects

Use when the candidate isn't getting interviews, or asks "what am I missing?".

## 1. Measure the gap from real postings

- Take 20-40 recent postings in each target role family (from the tracker).
- Extract required and preferred skills, tools, domains and signals (e.g. "production ML", "Spark", "post-training", "causal inference", "Kubernetes").
- Compare against `candidate-profile.md`. For each family write: strong matches, partial (used but not shown on resume), missing. Rank missing items by how often they appear.
- Write it to `context/skill-gap-report-<date>.md`.

## 2. Propose projects that close the top gaps

Each proposal: the gap it closes, the real problem it attacks (small scale is fine), the public dataset or API, what makes it unusual (not another Titanic / MNIST / todo app / plain dashboard), what is interactive about it, how results will be measured, and done criteria. Prefer projects that produce an honest, measurable finding (including negative ones) over flashy demos.

## 3. Build rules (if the candidate asks you to build)

- One folder and one repo per project; ask for every access you'll need (API keys, data registrations, hosting) up front, then work without stopping for questions, recording assumptions in the docs.
- Plan first: gap, scope, steps, done criteria. Build step by step and verify each step.
- Best practices: tests, CI, pinned dependencies, reproducible scripts, data provenance, no secrets in the repo.
- Document for interview revision: a dated journal (steps, hurdles, fixes), decisions with reasons, learnings and interview talking points, and a `RESULTS.md` that traces every number to the script and run that produced it.
- A small UI or live demo that shows what was done.

## 4. Getting it onto the resume

Only measured results. Each resume bullet's number must appear in `RESULTS.md`. Note caveats (one seed, synthetic data, local mode) in `candidate-profile.md` so interview answers stay honest. Add the project to the base resume for its role family and to the portfolio.
