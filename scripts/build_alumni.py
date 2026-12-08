#!/usr/bin/env python3
"""Build docs/data/alumni.json from the private tracker workbook (read only).
Only first, last, class, city, state are written. Never phones or emails."""
import json, sys, pathlib
from openpyxl import load_workbook

SRC = "/Users/octavio/Library/Mobile Documents/com~apple~CloudDocs/Documents/LOA Alumni Tracker/LOA_Alumni_Tracker.xlsx"
OUT = pathlib.Path(__file__).resolve().parent.parent / "site" / "data" / "alumni.json"
src = sys.argv[1] if len(sys.argv) > 1 else SRC

def clean(v):
    if v is None: return ""
    if isinstance(v, float) and v.is_integer(): v = int(v)
    return str(v).strip()

def truthy(v):
    return clean(v).lower() in ("y", "yes", "true", "1", "x", "dnc")

wb = load_workbook(src, read_only=True, data_only=True)
ws = wb["Master Roster"]
rows = ws.iter_rows(values_only=True)
head = [clean(h) for h in next(rows)]
ix = {h: i for i, h in enumerate(head)}
need = ["First Name", "Last Name", "Class", "City", "State", "Do Not Contact"]
for n in need:
    if n not in ix: sys.exit("Missing column: " + n)
out = []
for r in rows:
    g = lambda n: r[ix[n]] if ix[n] < len(r) else None
    last = clean(g("Last Name"))
    first = clean(g("First Name"))
    if not last or truthy(g("Do Not Contact")): continue
    if "unknown" in last.lower() or "unknown" in first.lower(): continue
    cls = clean(g("Class")).split(" (")[0].strip()
    if cls.upper().startswith("UNKNOWN"): cls = ""
    if cls.lower().startswith("alpha (founder"): cls = "Alpha"
    out.append({"first": first, "last": last, "class": cls,
                "city": clean(g("City")), "state": clean(g("State"))})
GREEK = "Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Iota Kappa Lambda Mu Nu Xi Omicron Pi Rho Sigma Tau Upsilon Phi Chi Psi Omega".split()
def class_rank(c):
    parts = c.split()
    if not parts or any(w not in GREEK for w in parts): return 999
    r = [GREEK.index(w) + 1 for w in parts]
    return (r[0] * 25 + r[1]) if len(r) == 2 else r[0]
def key(p):
    return class_rank(p["class"]), p["last"].lower(), p["first"].lower()
out.sort(key=key)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
print("wrote", len(out), "alumni to", OUT)
