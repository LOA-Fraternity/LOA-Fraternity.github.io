#!/usr/bin/env python3
"""Download the public LOA Google Calendar ICS and write docs/data/events.json
with every occurrence in the next 180 days. Plain Python, no extra packages.
Usage: python3 scripts/build_events.py [path/to/local.ics]"""
import json, sys, re, pathlib, subprocess, datetime as dt
from zoneinfo import ZoneInfo

URL = "https://calendar.google.com/calendar/ical/loa%40utcatholic.org/public/basic.ics"
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "data" / "events.json"
CT = ZoneInfo("America/Chicago")
UTC = dt.timezone.utc
DAYS = 180
DOW = {"MO": 0, "TU": 1, "WE": 2, "TH": 3, "FR": 4, "SA": 5, "SU": 6}

def category(title, desc):
    """One tag per event. Alumni is checked first so an alumni tailgate is Alumni, not Sports."""
    t = title.upper()
    if "alumni" in (title + " " + desc).lower(): return "Alumni"
    if re.match(r"^(TEXAS |SEC |SUPER BOWL|MEN'S MARCH|WOMEN'S MARCH)", t): return "Sports"
    if re.search(r"(LENT|EASTER|ASH WED|HOLY|PALM|PENTECOST|DIVINE MERCY|GOOD FRIDAY)", t): return "Faith"
    if re.match(r"^(UT |FINALS|FIRST DAY|LAST DAY|STUDY DAYS|MLK|MOTHER)", t): return "Campus"
    return "Chapter"

def get_text():
    if len(sys.argv) > 1:
        return pathlib.Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
    try:
        r = subprocess.run(["curl", "-fsSL", "--max-time", "60", URL], capture_output=True, check=True)
        t = r.stdout.decode("utf-8", errors="replace")
        if "BEGIN:VCALENDAR" in t: return t
    except Exception as e:
        print("download failed:", e, file=sys.stderr)
    local = ROOT / "calendar.ics"
    if local.exists():
        print("using local copy", local, file=sys.stderr)
        return local.read_text(encoding="utf-8", errors="replace")
    sys.exit("no calendar available")

def unfold(t):
    return re.sub(r"\r?\n[ \t]", "", t).splitlines()

def unesc(s):
    return s.replace("\\n", " ").replace("\\N", " ").replace("\\,", ",").replace("\\;", ";").replace("\\\\", "\\").strip()

def parse_dt(name, params, val):
    """returns (aware datetime in CT or date, is_all_day)"""
    if "VALUE=DATE" in params or (len(val) == 8 and val.isdigit()):
        return dt.date(int(val[:4]), int(val[4:6]), int(val[6:8])), True
    d = dt.datetime.strptime(val.rstrip("Z"), "%Y%m%dT%H%M%S")
    m = re.search(r"TZID=([^;:]+)", params)
    if val.endswith("Z"): d = d.replace(tzinfo=UTC)
    else: d = d.replace(tzinfo=ZoneInfo(m.group(1)) if m else CT)
    return d.astimezone(CT), False

def events(lines):
    cur = None
    for ln in lines:
        if ln == "BEGIN:VEVENT": cur = []
        elif ln == "END:VEVENT":
            if cur is not None: yield cur
            cur = None
        elif cur is not None: cur.append(ln)

def props(block):
    d = {}
    for ln in block:
        if ":" not in ln: continue
        left, val = ln.split(":", 1)
        name, _, params = left.partition(";")
        d.setdefault(name.upper(), []).append((params, val))
    return d

def rule(s):
    return dict(p.split("=", 1) for p in s.split(";") if "=" in p)

def main():
    now = dt.datetime.now(CT)
    start_win = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end_win = start_win + dt.timedelta(days=DAYS)
    items = []
    overrides = {}   # (uid, original start key) -> props
    masters = []
    for blk in events(unfold(get_text())):
        p = props(blk)
        if "DTSTART" not in p: continue
        if p.get("STATUS", [("", "")])[0][1] == "CANCELLED": continue
        if "RECURRENCE-ID" in p:
            rp, rv = p["RECURRENCE-ID"][0]
            k = parse_dt("RECURRENCE-ID", rp, rv)[0]
            overrides[(p["UID"][0][1], k)] = p
        else:
            masters.append(p)
    def build(p, s, e, allday):
        g = lambda n: unesc(p[n][0][1]) if n in p else ""
        title = g("SUMMARY") or "Event"
        return {"title": title, "start": s, "end": e, "allday": allday, "category": category(title, g("DESCRIPTION")),
                "location": g("LOCATION"), "description": g("DESCRIPTION")[:300]}
    def emit(p, s, allday, dur, uid):
        ov = overrides.get((uid, s))
        if ov is not None:
            p = ov
            sp, sv = p["DTSTART"][0]; s, allday = parse_dt("DTSTART", sp, sv)
            if "DTEND" in p:
                ep, ev = p["DTEND"][0]; e = parse_dt("DTEND", ep, ev)[0]
                dur = e - s
        if allday:
            if not (start_win.date() <= s < end_win.date()
                    or (s < start_win.date() and s + dur > start_win.date())): return
            if s + dur <= start_win.date(): return
            sd = s; ed = s + dur - dt.timedelta(days=1)
            items.append(build(p, sd.isoformat(), ed.isoformat(), True))
        else:
            if not (start_win <= s < end_win): return
            items.append(build(p, s.isoformat(timespec="minutes"), (s + dur).isoformat(timespec="minutes"), False))
    for p in masters:
        uid = p["UID"][0][1] if "UID" in p else str(id(p))
        sp, sv = p["DTSTART"][0]; s, allday = parse_dt("DTSTART", sp, sv)
        if "DTEND" in p:
            ep, ev = p["DTEND"][0]; e = parse_dt("DTEND", ep, ev)[0]; dur = e - s
        else:
            dur = dt.timedelta(days=1) if allday else dt.timedelta(0)
        ex = set()
        for xp, xv in p.get("EXDATE", []):
            for v in xv.split(","):
                ex.add(parse_dt("EXDATE", xp, v.strip())[0])
        if "RRULE" not in p:
            emit(p, s, allday, dur, uid); continue
        r = rule(p["RRULE"][0][1]); freq = r.get("FREQ")
        until = None
        if "UNTIL" in r:
            u = parse_dt("UNTIL", "", r["UNTIL"])[0]
            until = u if isinstance(u, dt.datetime) else dt.datetime.combine(u, dt.time(23, 59), CT)
        count = int(r["COUNT"]) if "COUNT" in r else None
        interval = int(r.get("INTERVAL", 1))
        occ = []
        if freq == "WEEKLY":
            days = [DOW[d[-2:]] for d in r["BYDAY"].split(",")] if "BYDAY" in r else [s.weekday()]
            wkst = DOW.get(r.get("WKST", "MO"), 0)
            d0 = s if allday else s.date()
            week0 = d0 - dt.timedelta(days=(d0.weekday() - wkst) % 7)
            n = 0; wk = week0
            while n < 2000:
                for off in range(7):
                    day = wk + dt.timedelta(days=off)
                    if day.weekday() not in days or day < d0: continue
                    occ.append(day)
                wk += dt.timedelta(weeks=interval); n += 1
                if wk > end_win.date() + dt.timedelta(days=7): break
                if count and len(occ) >= count: break
            if count: occ = occ[:count]
            for day in occ:
                if allday: sd = day
                else: sd = dt.datetime.combine(day, s.timetz().replace(tzinfo=None), CT)
                if until and (dt.datetime.combine(sd, dt.time(), CT) if allday else sd) > until: continue
                if sd in ex: continue
                emit(p, sd, allday, dur, uid)
        elif freq in ("YEARLY", "MONTHLY"):
            n = 0; y, mth = s.year, s.month; dayn = s.day
            while n < 400:
                if freq == "YEARLY": y2, m2 = s.year + n * interval, s.month
                else:
                    tot = s.month - 1 + n * interval; y2, m2 = s.year + tot // 12, tot % 12 + 1
                n += 1
                try:
                    sd = s.replace(year=y2, month=m2)
                except ValueError: continue
                if count and n > count: break
                chk = sd if allday else sd.date()
                if chk > end_win.date(): break
                if sd in ex: continue
                if until and (sd if not allday else dt.datetime.combine(sd, dt.time(), CT)) > until: continue
                emit(p, sd, allday, dur, uid)
        else:
            emit(p, s, allday, dur, uid)
    items.sort(key=lambda x: (x["start"][:10], x["allday"] is False, x["start"], x["title"]))
    seen, out = set(), []
    for i in items:
        k = (i["title"], i["start"])
        if k in seen: continue
        seen.add(k); out.append(i)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"generated": now.isoformat(timespec="minutes"), "timezone": "America/Chicago",
                               "events": out}, ensure_ascii=False, indent=1))
    print("wrote", len(out), "events to", OUT)

main()
