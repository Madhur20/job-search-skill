#!/usr/bin/env python3
"""Pull open postings from public ATS job-board APIs (no login, no scraping).

Supported boards (all are public JSON endpoints the companies publish for their own career pages):
  greenhouse   boards-api.greenhouse.io/v1/boards/<board>/jobs
  ashby        api.ashbyhq.com/posting-api/job-board/<board>
  lever        api.lever.co/v0/postings/<board>
  smartrecruiters  api.smartrecruiters.com/v1/companies/<board>/postings
  workday      <tenant>.wd<N>.myworkdayjobs.com/wday/cxs/<tenant>/<site>/jobs  (board = "tenant/wdN/site")

Usage:
  python3 ats_fetch.py greenhouse stripe --match "\\bintern(ship)?s?\\b"
  python3 ats_fetch.py ashby openai --match "\\bintern(ship)?s?\\b|new grad" --json out.json
  python3 ats_fetch.py workday "nvidia/wd5/NVIDIAExternalCareerSite" --match "\\bintern(ship)?s?\\b"
  python3 ats_fetch.py --boards boards.csv --match "\\bintern(ship)?s?\\b" --json leads.json

boards.csv has two columns, ats,board (one company per row, header optional).
Output: one lead per line on stdout (company | title | location | posted | url), or JSON with --json
in the shape scripts/tracker.py add expects.

Standard library only. Be polite: one request per board, a short pause between boards.
"""
import argparse, csv, datetime, json, re, sys, time, urllib.request, urllib.error

UA = "job-search-skill/1.0 (personal job search; public ATS APIs)"


def get(url, data=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json",
                                               "Content-Type": "application/json"},
                                 data=json.dumps(data).encode() if data is not None else None)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))


def greenhouse(board):
    d = get(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs")
    for j in d.get("jobs", []):
        yield dict(company=board, title=j.get("title", ""), location=(j.get("location") or {}).get("name", ""),
                   posted=(j.get("updated_at") or "")[:10], link=j.get("absolute_url", ""), ats="Greenhouse",
                   req_id=str(j.get("id", "")))


def ashby(board):
    d = get(f"https://api.ashbyhq.com/posting-api/job-board/{board}?includeCompensation=true")
    for j in d.get("jobs", []):
        comp = (j.get("compensation") or {}).get("compensationTierSummary") or ""
        yield dict(company=board, title=j.get("title", ""), location=j.get("location", ""),
                   posted=(j.get("publishedAt") or "")[:10], link=j.get("jobUrl", ""), ats="Ashby",
                   pay=comp, req_id=str(j.get("id", "")))


def lever(board):
    d = get(f"https://api.lever.co/v0/postings/{board}?mode=json")
    for j in d:
        ts = j.get("createdAt")
        yield dict(company=board, title=j.get("text", ""), location=(j.get("categories") or {}).get("location", ""),
                   posted=time.strftime("%Y-%m-%d", time.gmtime(ts / 1000)) if ts else "",
                   link=j.get("hostedUrl", ""), ats="Lever", req_id=str(j.get("id", "")))


def smartrecruiters(board):
    offset = 0
    while True:
        d = get(f"https://api.smartrecruiters.com/v1/companies/{board}/postings?limit=100&offset={offset}")
        for j in d.get("content", []):
            loc = j.get("location") or {}
            yield dict(company=board, title=j.get("name", ""), location=", ".join(
                x for x in (loc.get("city"), loc.get("region"), loc.get("country")) if x),
                posted=(j.get("releasedDate") or "")[:10],
                link=f"https://jobs.smartrecruiters.com/{board}/{j.get('id', '')}", ats="SmartRecruiters",
                req_id=str(j.get("id", "")))
        offset += 100
        if offset >= d.get("totalFound", 0) or offset > 2000:
            break


def wd_date(text):
    """Workday says 'Posted Today', 'Posted Yesterday', 'Posted 5 Days Ago', 'Posted 30+ Days Ago'."""
    t, today = (text or "").lower(), datetime.date.today()
    if "today" in t:
        d = today
    elif "yesterday" in t:
        d = today - datetime.timedelta(days=1)
    else:
        m = re.search(r"(\d+)\+?\s*day", t)
        if not m:
            return text or ""
        d = today - datetime.timedelta(days=int(m.group(1)))
        # "30+ Days Ago" becomes today-30: the posting is at least that old
    return d.isoformat()


def workday(board, search="intern"):
    tenant, wd, site = board.split("/")
    base = f"https://{tenant}.{wd}.myworkdayjobs.com"
    offset = 0
    while True:
        d = get(f"{base}/wday/cxs/{tenant}/{site}/jobs",
                {"appliedFacets": {}, "limit": 20, "offset": offset, "searchText": search})
        posts = d.get("jobPostings", [])
        for j in posts:
            path = j.get("externalPath", "")
            yield dict(company=tenant, title=j.get("title", ""), location=j.get("locationsText", ""),
                       posted=wd_date(j.get("postedOn", "")), link=f"{base}/{site}{path}", ats="Workday",
                       req_id=(j.get("bulletFields") or [""])[0])
        offset += 20
        if not posts or offset >= d.get("total", 0) or offset > 400:
            break


FETCHERS = dict(greenhouse=greenhouse, ashby=ashby, lever=lever, smartrecruiters=smartrecruiters, workday=workday)


def run(ats, board, pattern, search):
    fn = FETCHERS[ats.lower()]
    try:
        rows = list(fn(board, search) if ats.lower() == "workday" else fn(board))
    except urllib.error.HTTPError as e:
        print(f"[{ats}:{board}] HTTP {e.code} (wrong board name?)", file=sys.stderr)
        return []
    except Exception as e:  # network, JSON, etc.
        print(f"[{ats}:{board}] {type(e).__name__}: {e}", file=sys.stderr)
        return []
    return [r for r in rows if not pattern or re.search(pattern, r["title"], re.I)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ats", nargs="?", choices=sorted(FETCHERS))
    ap.add_argument("board", nargs="?")
    ap.add_argument("--boards", help="CSV of ats,board rows")
    ap.add_argument("--match", default="", help="regex on job title, e.g. '\\bintern(ship)?s?\\b|co-?op' (the closing \\b keeps 'Internal' and 'International' out)")
    ap.add_argument("--search", default="intern", help="Workday search text (default: intern)")
    ap.add_argument("--json", help="write leads to this JSON file")
    a = ap.parse_args()

    targets = []
    if a.boards:
        for row in csv.reader(open(a.boards)):
            if len(row) >= 2 and row[0].strip().lower() in FETCHERS:
                targets.append((row[0].strip(), row[1].strip()))
    elif a.ats and a.board:
        targets.append((a.ats, a.board))
    else:
        ap.error("give ATS and BOARD, or --boards FILE")

    leads = []
    for i, (ats, board) in enumerate(targets):
        if i:
            time.sleep(1)
        got = run(ats, board, a.match, a.search)
        print(f"[{ats}:{board}] {len(got)} matching", file=sys.stderr)
        leads += got
    if a.json:
        json.dump(leads, open(a.json, "w"), indent=1)
        print(f"wrote {len(leads)} leads to {a.json}", file=sys.stderr)
    else:
        for r in leads:
            print(" | ".join([r["company"], r["title"], r["location"], r["posted"], r["link"]]))


if __name__ == "__main__":
    main()
