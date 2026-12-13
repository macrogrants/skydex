"""Rule FA5 (a), third route, retried on the CfA VizieR mirror (note of 2026-12-13T01:57Z in RULES_followup):
4XMM-DR13 (VizieR IX/69/xmm4d13s) within 30 arcsec of a control (3C 273) and of F42_00075 primary and companion.
usage: 34_xmm_vizier_mirror.py -> work/qsopair/sel/open_cases/f42_xmm/vizier_cfa_mirror.csv"""
import os, csv, datetime, requests
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "work/qsopair/sel/open_cases/f42_xmm/vizier_cfa_mirror.csv")
URL = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
POS = [("CONTROL_3C273", 187.27792, 2.05239), ("F42_00075_primary", 322.2138719, -25.0284847),
       ("F42_00075_companion", 322.2135273, -25.0286259)]
rows, ok = [], True
for name, ra, dec in POS:
    utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if not ok:
        rows.append([name, "not checked (control failed)", 0, utc, ""]); continue
    p = {"-source": "IX/69/xmm4d13s", "-c": "%.7f %+.7f" % (ra, dec), "-c.rs": "30", "-out.max": "200",
         "-out": "_RAJ2000,_DEJ2000", "-out.add": "_r", "-sort": "_r"}
    try:
        r = requests.get(URL, params=p, timeout=60, headers={"User-Agent": "generic-astro-client"}); r.raise_for_status()
        if "#INFO\tError" in r.text or "#INFO Error" in r.text: raise RuntimeError("VizieR error line")
        data = [l.split("\t") for l in r.text.splitlines() if l and not l.startswith("#")][3:]
        seps = sorted(float(d[0]) for d in data if d and d[0].strip())
        st = "found" if seps else "none"
        rows.append([name, st, len(seps), utc, "%.3f" % seps[0] if seps else ""])
    except Exception as e:  # noqa
        st = "failed: %s" % str(e)[:120]; rows.append([name, st, 0, utc, ""])
    if name.startswith("CONTROL") and st != "found": ok = False
with open(OUT, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["route", "pos", "status", "n", "utc", "nearest_sep_arcsec"])
    for r in rows: w.writerow(["vizier_IX69_cfa_mirror"] + r)
print(open(OUT).read())
