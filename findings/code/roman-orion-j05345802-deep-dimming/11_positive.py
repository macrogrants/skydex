"""Positive control (RULES section 8.4): known large-amplitude variables in the footprint and what the blind selection
did with them.  usage: 11_positive.py <field> <survey1,survey2,...>
Lists: VSX and GCVS stars with catalogued range >= 1.5 mag, Rice et al. 2015 stars with a JHK peak-to-peak range >= 1.0
mag (Orion), SIMBAD objects typed FU Ori / EX Lup / Mira / long-period variable / nova, and named eruptive stars.
Output: work/irvar/cand/<field>_positive.csv and a printed summary.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, arch
from scipy.spatial import cKDTree

field = sys.argv[1]; surveys = sys.argv[2].split(",")
K = []
def add(name, ra, dec, src, amp, typ):
    for a in zip(name, ra, dec, amp, typ): K.append(dict(name=str(a[0]).strip(), ra=float(a[1]), dec=float(a[2]), list=src, cat_amp=a[3], type=str(a[4]).strip()))
p = os.path.join(W, "arch", field, "vsx.parquet")
if os.path.exists(p):
    v = pd.read_parquet(p); mx = pd.to_numeric(v["max"], errors="coerce"); mn = pd.to_numeric(v["min"], errors="coerce")
    amp = np.where(v.f_min.astype(str).str.strip() == "(", mn, mn - mx)          # "(" marks an amplitude rather than a minimum magnitude
    s = (amp >= 1.5) & (v.n_max.astype(str).str.strip() == v.n_min.astype(str).str.strip())
    add(v.Name[s], pd.to_numeric(v.RAJ2000, errors="coerce")[s], pd.to_numeric(v.DEJ2000, errors="coerce")[s], "VSX", amp[s], v.Type[s])
p = os.path.join(W, "arch", field, "gcvs.parquet")
if os.path.exists(p):
    g = pd.read_parquet(p); amp = pd.to_numeric(g.Min1, errors="coerce") - pd.to_numeric(g.magMax, errors="coerce")
    s = (amp >= 1.5) & np.isfinite(pd.to_numeric(g.RAJ2000, errors="coerce"))
    add(g.GCVS[s], pd.to_numeric(g.RAJ2000, errors="coerce")[s], pd.to_numeric(g.DEJ2000, errors="coerce")[s], "GCVS", amp[s], g.VarType[s])
p = os.path.join(W, "known", field + "_rice2015.parquet")
if os.path.exists(p):
    r = pd.read_parquet(p); r = r[r._table.str.contains("variables")]
    amp = np.nanmax(np.c_[pd.to_numeric(r.DJmag, errors="coerce"), pd.to_numeric(r.DHmag, errors="coerce"), pd.to_numeric(r.DKmag, errors="coerce")], axis=1)
    s = amp >= 1.0
    add(["Rice2015 " + str(x) for x in r.Star[s]], pd.to_numeric(r._RAJ2000, errors="coerce")[s], pd.to_numeric(r._DEJ2000, errors="coerce")[s], "Rice2015", amp[s], r.Class[s])
p = os.path.join(W, "known", field + "_simbad.parquet")
if os.path.exists(p):
    sb = pd.read_parquet(p); s = sb.otype.isin(["FU*", "FUOr", "Mi*", "LP*", "No*", "Ae*", "EXor", "AB*", "C*", "S*", "OH*", "CV*", "Sy*", "RC*"]) | sb.main_id.str.contains("V1118 Ori|NY Ori|V1143 Ori|V2775 Ori|V883 Ori|HOPS 383|V372 Ori|V846 Ori|V1647 Ori", regex=True)
    add(sb.main_id[s], sb.ra[s], sb.dec[s], "SIMBAD", [np.nan] * int(s.sum()), sb.otype[s])
K = pd.DataFrame(K)
K = K[~K.duplicated(subset=["name", "list", "ra", "dec"])].reset_index(drop=True)   # amendment 10: query-overlap repeats
print(field, "known large-amplitude or eruptive entries:", len(K), dict(K.list.value_counts()))
for sv in surveys:
    p = os.path.join(W, "sel", "%s_%s_real.parquet" % (field, sv))
    if not os.path.exists(p): continue
    R = pd.read_parquet(p); bands = [b for b in arch.BANDS[sv] if "d_" + b in R]
    ra0, dec0 = R.ra.median(), R.dec.median()
    pr = lambda ra, dec: np.c_[(np.asarray(ra) - ra0) * np.cos(np.radians(np.asarray(dec))) * 3600.0, (np.asarray(dec) - dec0) * 3600.0]
    t = cKDTree(pr(R.ra.values, R.dec.values)); dd, ii = t.query(pr(K.ra.values, K.dec.values), distance_upper_bound=1.5)
    ok = np.isfinite(dd); ix = np.where(ok, ii, 0)
    K[sv + "_matched"] = ok
    el = np.zeros(len(K), bool); dbest = np.full(len(K), np.nan)
    for b in bands:
        e_ = ok & R["elig_" + b].values[ix]; el |= e_
        d_ = np.where(e_, R["d_" + b].values[ix], np.nan)
        K[sv + "_d" + b] = np.round(d_, 2)
        dbest = np.where(np.isnan(dbest) | (np.abs(d_) > np.abs(dbest)), d_, dbest)
    K[sv + "_elig"] = el; K[sv + "_dmax"] = np.round(dbest, 2)
    K[sv + "_Acand"] = ok & R.A_cand.values[ix]; K[sv + "_Dcand"] = ok & np.any(np.c_[[R["D_" + b].values[ix] for b in bands]], axis=0)
    K[sv + "_Bcand"] = ok & R.B_cand.values[ix]
    cov = ok & np.any(np.c_[[R["cov_" + b].values[ix] >= 2 for b in bands]], axis=0)
    K[sv + "_cov"] = cov
    print("  %s: in catalogue %d, in Roman coverage %d, eligible comparison %d, |Delta|>=1.5: %d, selected A %d / D %d / B %d ; median |Delta| of eligible %.2f"
          % (sv, ok.sum(), cov.sum(), el.sum(), int((np.abs(dbest) >= 1.5).sum()), K[sv + "_Acand"].sum(), K[sv + "_Dcand"].sum(), K[sv + "_Bcand"].sum(), np.nanmedian(np.abs(dbest))))
os.makedirs(os.path.join(W, "cand"), exist_ok=True)
K.to_csv(os.path.join(W, "cand", field + "_positive.csv"), index=False)
anyel = np.any(np.c_[[K[s + "_elig"].values for s in surveys if s + "_elig" in K]], axis=0)
anysel = np.any(np.c_[[K[s + "_Acand"].values | K[s + "_Dcand"].values | K[s + "_Bcand"].values for s in surveys if s + "_elig" in K]], axis=0)
dm = np.nanmax(np.abs(np.c_[[K[s + "_dmax"].values for s in surveys if s + "_dmax" in K]]), axis=0)
print("summary: entries %d ; with an eligible comparison in any survey %d ; of those with |Delta| >= 1.5 mag: %d ; selected by any channel: %d" % (len(K), anyel.sum(), int((dm >= 1.5).sum()), anysel.sum()))
