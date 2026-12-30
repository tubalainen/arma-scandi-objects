r"""Ljudnivån vid varje fontän före och efter flytt och rivning.   python tools\miljo\ljudtabell.py <slotlogg> <niva_HHMM.txt>
Nivån kommer från niva.ps1 (Workbenchs egen ljudnivå). Tiderna räknas från raderna FLYTT och RIV i loggen, planen är stad_prov.klocka()."""
import re, sys
import statistics as s


def t(x):
    h, m, y = x.split(":")
    return int(h) * 3600 + int(m) * 60 + float(y)


N = [(t(a), float(b)) for a, b in (r.split() for r in open(sys.argv[2], encoding="utf-8-sig"))]
F, namn = {}, {}
for r in open(sys.argv[1], encoding="utf-8", errors="replace"):
    m = re.match(r"\s*(\d\d:\d\d:[\d.]+).*MI (FLYTT|RIV) (f\d)(?: (\S+))?", r)
    if m and N[0][0] <= t(m[1]) <= N[-1][0]:
        F.setdefault(m[3], {})[m[2]] = t(m[1])
        namn[m[3]] = m[4] or namn.get(m[3], "")
print("bakgrund %.4f" % s.median(y for x, y in N[:80]))
for k, d in F.items():
    f, r = d.get("FLYTT"), d.get("RIV")
    if not f or not r:
        continue
    ut = [f"{k} {namn[k]:9}"]
    for vad, a, b in (("före nära", f - 5.5, f - .5), ("gamla", f + 2, f + 5.2), ("nya", f + 12.6, f + 15.8), ("riven nya", r + 2, r + 5), ("riven gamla", r + 7.4, r + 10.4)):
        v = [y for x, y in N if a <= x <= b]
        ut.append(f"{vad} {s.median(v):.4f}" if v else f"{vad} -")
    print(" | ".join(ut))
