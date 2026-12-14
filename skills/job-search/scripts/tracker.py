#!/usr/bin/env python3
"""Lead tracker: one Excel workbook that holds every lead, its vetting record and its status.

Commands:
  init   PATH.xlsx                         create the workbook with the standard columns
  add    PATH.xlsx LEADS.json [--via SRC]  append leads, skipping duplicates (URL, req ID, company+title)
  list   PATH.xlsx [--status ready] [--n 10]
                                           show leads, newest postings first, then highest pay
  set    PATH.xlsx ROW COLUMN VALUE        set one cell, e.g. set leads.xlsx 14 "Application Status" "Applied 2027-01-05"
  stats  PATH.xlsx                         counts by verdict and status, and applications per company

LEADS.json is a list of objects. Recognized keys (all optional except company/title/link):
  posted, company, title, link, ats, location, role_type, pay_hr, pay_text, auth_text, grad_window,
  season, summary, verdict, reason, fit, req_id
ats_fetch.py --json writes this shape.

Every write makes a timestamped backup next to the workbook (backups/), and refuses to run while
Excel has the file open (a ~$ lock file exists), since openpyxl would silently clobber unsaved edits.
Requires: pip install openpyxl
"""
import argparse, datetime, json, pathlib, re, shutil, sys
from collections import Counter

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
except ImportError:
    sys.exit("tracker.py needs openpyxl: pip install openpyxl")

TAB = "Leads"
COLS = [  # (header, width, json key)
    ("Posted", 11, "posted"), ("Company", 22, "company"), ("Job Title", 44, "title"), ("Link", 40, "link"),
    ("ATS", 14, "ats"), ("Location", 22, "location"), ("Role Type", 14, "role_type"),
    ("Pay ($/hr)", 10, "pay_hr"), ("Pay as Posted", 22, "pay_text"), ("Work Auth Text", 36, "auth_text"),
    ("Degree / Grad Window", 26, "grad_window"), ("Season / Dates", 16, "season"),
    ("Role Summary", 50, "summary"), ("Verdict", 9, "verdict"), ("Vetting Reason", 44, "reason"),
    ("Fit Notes", 36, "fit"), ("Found Via", 18, "via"), ("Req ID", 14, "req_id"),
    ("Resume Used", 22, None), ("Application Status", 20, None), ("Notes", 30, None),
]
HEAD = [c[0] for c in COLS]
STATUS_FILL = {"applied": "C6EFCE", "ready": "FFF2CC", "skip": "E7E6E6", "interview": "BDD7EE",
               "rejected": "F8CBAD", "offer": "A9D08E"}
ID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|\b[A-Z]{0,4}-?\d{5,}\b", re.I)
SUFFIX = re.compile(r"\b(inc|llc|ltd|corp|corporation|co|company|technologies|technology|labs|group|holdings)\b")
STOP = set("intern internship summer the a an of and for in on at us usa remote program 2025 2026 2027 2028".split())


TRACKING = re.compile(r"^(utm_\w+|gh_src|source|src|ref|referrer|lever-source.*|lever-origin|t|iis|iisn)$")


def norm_url(u):
    u = str(u or "").strip().lower().split("#")[0]
    base, _, query = u.partition("?")
    keep = sorted(kv for kv in query.split("&") if kv and not TRACKING.match(kv.split("=")[0]))
    base = re.sub(r"^https?://(www\.)?", "", base.rstrip("/"))
    return base + ("?" + "&".join(keep) if keep else "")


def ids(u):
    return {m.lower() for m in ID_RE.findall(str(u or ""))}


def norm_co(c):
    c = re.sub(r"[^a-z0-9 ]", " ", str(c or "").lower())
    return " ".join(w for w in c.split() if not SUFFIX.fullmatch(w))


def norm_title(t):
    return " ".join(sorted(w for w in re.findall(r"[a-z0-9]+", str(t or "").lower()) if w not in STOP))


def norm_loc(l):
    return " ".join(re.findall(r"[a-z0-9]+", str(l or "").lower()))


def guard(path):
    lock = path.parent / ("~$" + path.name)
    if lock.exists():
        sys.exit(f"{path.name} looks open in Excel ({lock.name} exists). Close it first.")


def backup(path):
    b = path.parent / "backups"
    b.mkdir(exist_ok=True)
    dst = b / f"{path.stem}-{datetime.datetime.now():%Y%m%d-%H%M%S}{path.suffix}"
    shutil.copy2(path, dst)


def sheet(path):
    wb = openpyxl.load_workbook(path)
    if TAB not in wb.sheetnames:
        sys.exit(f"no '{TAB}' tab in {path}; run init first")
    ws = wb[TAB]
    head = [c.value for c in ws[1]]
    return wb, ws, {h: i for i, h in enumerate(head) if h}


def cmd_init(a):
    p = pathlib.Path(a.path)
    if p.exists():
        sys.exit(f"{p} already exists")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = TAB
    ws.append(HEAD)
    for i, (h, w, _) in enumerate(COLS, 1):
        cell = ws.cell(1, i)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="305496")
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws.column_dimensions[cell.column_letter].width = w
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:{ws.cell(1, len(COLS)).column_letter}1"
    legend = wb.create_sheet("How To Read")
    for row in [
        ["Column", "Meaning"],
        ["Verdict", "PASS = apply, MAYBE = check something first, SKIP = not applying (reason is recorded)"],
        ["Vetting Reason", "Why it passed or failed: pay, work authorization quote, degree window, season, fit"],
        ["Application Status", "blank = not started; Ready; Applied YYYY-MM-DD; Interview; Rejected; Offer; Closed"],
        ["Resume Used", "Which tailored resume slot went to this company"],
        ["Rule", "Write the vetting record for SKIPs too, so you know later why you passed"],
    ]:
        legend.append(row)
    legend.column_dimensions["A"].width = 20
    legend.column_dimensions["B"].width = 100
    wb.save(p)
    print(f"created {p}")


def cmd_add(a):
    p = pathlib.Path(a.path)
    guard(p)
    wb, ws, col = sheet(p)
    seen_url, seen_id, seen_ct = set(), set(), set()
    for r in ws.iter_rows(min_row=2, values_only=True):
        link = r[col["Link"]]
        seen_url.add(norm_url(link))
        seen_id |= ids(link)
        if r[col.get("Req ID", 0)] and "Req ID" in col:
            seen_id.add(str(r[col["Req ID"]]).lower())
        seen_ct.add((norm_co(r[col["Company"]]), norm_title(r[col["Job Title"]]), norm_loc(r[col["Location"]])))
    leads = json.load(open(a.leads))
    added = dup = 0
    for L in leads:
        link = L.get("link", "")
        rid = str(L.get("req_id") or "").lower()
        key = (norm_co(L.get("company")), norm_title(L.get("title")), norm_loc(L.get("location")))
        if norm_url(link) in seen_url or (ids(link) & seen_id) or (rid and rid in seen_id) or key in seen_ct:
            dup += 1
            continue
        L.setdefault("via", a.via or L.get("ats", ""))
        ws.append([L.get(k, "") if k else "" for _, _, k in COLS])
        seen_url.add(norm_url(link))
        seen_id |= ids(link) | ({rid} if rid else set())
        seen_ct.add(key)
        added += 1
    if added:
        backup(p)
        wb.save(p)
    print(f"added {added}, skipped {dup} duplicates")


def pay_of(v):
    try:
        return float(re.findall(r"[\d.]+", str(v))[0])
    except (IndexError, ValueError):
        return 0.0


def cmd_list(a):
    wb, ws, col = sheet(pathlib.Path(a.path))
    rows = []
    for n, r in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        status = str(r[col["Application Status"]] or "").lower()
        verdict = str(r[col["Verdict"]] or "").lower()
        if a.status == "ready" and (status.startswith("applied") or verdict == "skip"):
            continue
        if a.status not in ("ready", "all") and not status.startswith(a.status.lower()):
            continue
        rows.append((n, r))
    rows.sort(key=lambda x: (str(x[1][col["Posted"]] or ""), pay_of(x[1][col["Pay ($/hr)"]])), reverse=True)
    for n, r in rows[: a.n]:
        print(f"row {n:>4} | {r[col['Posted']] or '?':>10} | {r[col['Company']]} | {r[col['Job Title']]} | "
              f"${r[col['Pay ($/hr)']] or '?'}/hr | {r[col['Verdict']] or 'unvetted'} | {r[col['Link']]}")
    print(f"({len(rows)} matching)")


def cmd_set(a):
    p = pathlib.Path(a.path)
    guard(p)
    wb, ws, col = sheet(p)
    if a.column not in col:
        sys.exit(f"unknown column {a.column!r}; columns: {', '.join(col)}")
    c = ws.cell(a.row, col[a.column] + 1, a.value)
    if a.column == "Application Status":
        for k, hexcol in STATUS_FILL.items():
            if a.value.lower().startswith(k):
                c.fill = PatternFill("solid", fgColor=hexcol)
    backup(p)
    wb.save(p)
    print(f"row {a.row} {a.column} = {a.value}")


def cmd_stats(a):
    wb, ws, col = sheet(pathlib.Path(a.path))
    v, s, applied = Counter(), Counter(), Counter()
    for r in ws.iter_rows(min_row=2, values_only=True):
        v[str(r[col["Verdict"]] or "unvetted")] += 1
        st = str(r[col["Application Status"]] or "not started")
        s[re.sub(r"\s*\d{4}-\d\d-\d\d.*$", "", st)] += 1
        if st.lower().startswith("applied"):
            applied[norm_co(r[col["Company"]])] += 1
    print("verdicts:", dict(v))
    print("status:  ", dict(s))
    print("applied per company (watch company caps):", dict(applied.most_common(15)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("init"); s.add_argument("path"); s.set_defaults(f=cmd_init)
    s = sub.add_parser("add"); s.add_argument("path"); s.add_argument("leads"); s.add_argument("--via")
    s.set_defaults(f=cmd_add)
    s = sub.add_parser("list"); s.add_argument("path"); s.add_argument("--status", default="ready")
    s.add_argument("--n", type=int, default=20); s.set_defaults(f=cmd_list)
    s = sub.add_parser("set"); s.add_argument("path"); s.add_argument("row", type=int)
    s.add_argument("column"); s.add_argument("value"); s.set_defaults(f=cmd_set)
    s = sub.add_parser("stats"); s.add_argument("path"); s.set_defaults(f=cmd_stats)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
