"""Earlier-year microlensing alerts at the candidate positions: OGLE-III EWS 2002-2009, OGLE-IV EWS 2011-2019 and
2022-2026 (lenses.par per year), KMTNet 2016-2025 event tables (downloaded 2026-12-11 into work/bulge2/ext/alerts_prev
with a generic client).  Cone 3 and 10 arcsec around every object of a list.
Control of the parsing: number of OGLE events of a year that have a KMTNet event of the same year within 2 arcsec.
Usage: 27_prev_alerts.py list.csv out.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, re, glob, numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
D = os.path.join(EXT, "alerts_prev")


def hms(s, d):
    a = [float(x) for x in s.split(":")]; b = [float(x) for x in d.replace("+", "").replace("-", "").split(":")]
    return 15 * (a[0] + a[1] / 60 + a[2] / 3600), (-1 if d.strip().startswith("-") else 1) * (b[0] + b[1] / 60 + b[2] / 3600)


rows = []
for f in sorted(glob.glob(os.path.join(D, "ogle*_*.par"))):
    for line in open(f, errors="ignore"):
        p = line.split()
        if len(p) >= 5 and re.match(r"\d{4}-(BLG|GD|DG|LMC|SMC)-\d+", p[0]) and ":" in p[3]:
            try:
                ra, dec = hms(p[3], p[4]); rows.append(dict(name="OGLE-" + p[0], year=int(p[0][:4]), survey="OGLE", ra=ra, dec=dec))
            except Exception:
                pass
for f in sorted(glob.glob(os.path.join(D, "kmt_*.html"))):
    h = open(f, errors="ignore").read()
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", h, flags=re.S):
        m = re.search(r"KMT-(\d{4})-BLG-\d+", tr); c = re.search(r"(\d{2}:\d{2}:\d{2}\.\d+).*?([+-]\d{2}:\d{2}:\d{2}\.\d+)", re.sub(r"<[^>]+>|&nbsp;", " ", tr), flags=re.S)
        if m and c:
            ra, dec = hms(c.group(1), c.group(2)); rows.append(dict(name=m.group(0), year=int(m.group(1)), survey="KMT", ra=ra, dec=dec))
E = pd.DataFrame(rows).drop_duplicates("name").reset_index(drop=True)
print(E.groupby(["survey", "year"]).size().unstack(0).fillna(0).astype(int).T.to_string())
for y in (2017, 2019, 2024):          # control
    o = E[(E.survey == "OGLE") & (E.year == y)]; k = E[(E.survey == "KMT") & (E.year == y)]
    d, _ = cKDTree(np.c_[k.ra * C0, k.dec] * 3600).query(np.c_[o.ra * C0, o.dec] * 3600)
    print(f"control {y}: {len(o)} OGLE events, {int((d < 2).sum())} have a KMTNet event of that year within 2 arcsec")
L = pd.read_csv(sys.argv[1]); t = cKDTree(np.c_[E.ra * C0, E.dec] * 3600); out = []
for r in L.itertuples():
    ii = t.query_ball_point([r.ra * C0 * 3600, r.dec * 3600], 10.0)
    d = [float(np.hypot((E.ra[i] - r.ra) * np.cos(np.radians(r.dec)), E.dec[i] - r.dec) * 3600) for i in ii]
    dn, jn = t.query([r.ra * C0 * 3600, r.dec * 3600])
    out.append(dict(id=r.id, n_within_3as=int(sum(x < 3 for x in d)), n_within_10as=len(ii), matches="; ".join(f"{E.name[i]} {x:.1f}\"" for i, x in zip(ii, d)), nearest=E.name[jn], nearest_arcsec=round(float(dn), 1)))
O = pd.DataFrame(out); O.to_csv(sys.argv[2], index=False)
print("events in the lists:", len(E), "; objects:", len(O), "; with an event within 3 arcsec:", int((O.n_within_3as > 0).sum()), "; within 10 arcsec:", int((O.n_within_10as > 0).sum()))
print(O[O.n_within_10as > 0].to_string(index=False))
