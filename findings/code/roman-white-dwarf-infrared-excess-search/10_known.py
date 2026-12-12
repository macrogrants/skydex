"""Lists of known objects for the controls and the known-object checks (read-only; SIMBAD and VizieR through the CfA mirrors).
 (a) SIMBAD: every object of type WD* (confirmed white dwarf) with spectral type, all sky, in RA slices -> work/wd/ext/simbad_wd.csv
 (b) VizieR whole tables (located by keyword search on 2026-12-11, titles printed and logged): white dwarfs with infrared excess and
     white dwarf + main-sequence binaries -> work/wd/ext/viz_<name>.tsv
Every query is logged in work/wd/queries.log; a failure is recorded as FAILED."""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
from wdq import tap, now, LOG
import pandas as pd, time
SIM = "https://simbad.harvard.edu/simbad/sim-tap/sync"; VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
os.makedirs(W + "/ext", exist_ok=True)
if not os.path.exists(W + "/ext/simbad_wd.csv"):
    fr = []; ok = True
    for a in range(0, 360, 30):
        d, s = tap(SIM, "SELECT main_id, ra, dec, otype, sp_type, pmra, pmdec, plx_value FROM basic WHERE otype = 'WD*' AND ra >= %d AND ra < %d" % (a, a + 30), tag="simbad WD* slice %d" % a, timeout=280)
        print(a, s, None if d is None else len(d), flush=True)
        if d is None: ok = False; continue
        fr.append(d); time.sleep(1)
    d = pd.concat(fr, ignore_index=True)
    if ok: d.to_csv(W + "/ext/simbad_wd.csv", index=False)
    print("SIMBAD WD* rows", len(d), "complete" if ok else "INCOMPLETE (not written)")
CATS = {"xu2020": "J/ApJ/902/127", "wired2": "J/ApJS/197/38", "madurga2024": "J/A+A/688/A168", "murillo2026": "J/A+A/707/A268", "girven2011": "J/MNRAS/417/1210",
        "rebassa2016": "J/MNRAS/458/3808", "rebassa2025": "J/A+A/699/A153", "nayak2026": "J/A+A/709/A114", "ren2018": "J/MNRAS/477/4641", "ren2014": "J/A+A/570/A107", "rebassa2013": "J/MNRAS/433/3398",
        "liu2012": "J/MNRAS/424/1841", "li2014": "J/MNRAS/445/1331"}
s = requests.Session(); s.headers["User-Agent"] = "python-requests"
for name, cat in CATS.items():
    dest = W + "/ext/viz_%s.tsv" % name
    if os.path.exists(dest): continue
    st = "FAILED"
    for att in range(3):
        try:
            r = s.get(VIZ, params={"-source": cat, "-out.max": "unlimited", "-out.add": "_RAJ,_DEJ", "-out": "**"}, timeout=280)
            if r.status_code == 200 and "#RESOURCE" in r.text and "Error" not in r.text[:3000]:
                open(dest, "w").write(r.text); st = "OK"; break
            st = "FAILED: HTTP %d %r" % (r.status_code, r.text[:120])
        except Exception as ex: st = "FAILED: %r" % ex
        time.sleep(5)
    title = ""; ntab = 0; nrow = 0
    if st == "OK":
        for l in open(dest):
            if l.startswith("#Title") and not title: title = l.strip()[8:]
            if l.startswith("#Table"): ntab += 1
            if l.strip() and not l.startswith("#"): nrow += 1
    open(LOG, "a").write("%s\tvizier.cfa.harvard.edu\twhole catalogue %s %s\t%s tables=%d lines=%d\t%s\n" % (now(), name, cat, st, ntab, nrow, title))
    print(name, cat, st, ntab, nrow, title, flush=True); time.sleep(1)
