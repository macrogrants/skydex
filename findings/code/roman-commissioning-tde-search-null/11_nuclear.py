"""Rule N: is the difference source at the host's nucleus?  Compares each candidate's offset (difference source minus host peak) with the
same quantity measured on injected point sources that were placed within 0.03 arcsec of the object's catalogue position.
usage: 11_nuclear.py <field> [--cand cand] [--inj inj]
For each candidate, filter and date pair: matched injections = same filter, difference signal-to-noise within a factor 1.5, host nuclear flux
(low-state 0.3-arcsec flux) within a factor 3 (at least 30 matches, else the signal-to-noise match alone).
  sigma_pos = 68th percentile of the injected offsets / 1.515 (per-axis sigma of a Rayleigh distribution)
  nuclear   = offset <= max(0.05 arcsec, 3 sigma_pos)          (rule N of RULES_tde_2026-12-12.txt)
  pct       = fraction of matched injections with a smaller offset than the candidate's
Offsets against the host peak in the same filter (off_g) and in the field's reference filter (ref_off_g) are both tested; the reference-filter
one is used for the verdict because the hosts are brighter there.
Output: work/tde/<field>/nuclear_<cand>.csv"""
import sys, argparse, tdelib as L
from tdelib import np, pd, os
ap = argparse.ArgumentParser(); ap.add_argument("field"); ap.add_argument("--cand", default="cand"); ap.add_argument("--inj", default="inj"); a = ap.parse_args()
OUT = L.field_dir(a.field); C = pd.read_csv(OUT + "/geom_%s.csv" % a.cand); I = pd.read_csv(OUT + "/geom_%s.csv" % a.inj); rows = []
for r in C.itertuples():
    q = I[(I.filt == r.filt) & (I.diff_sn02 > r.diff_sn02 / 1.5) & (I.diff_sn02 < r.diff_sn02 * 1.5)]
    h = q[(q.low_ap03 > r.low_ap03 / 3) & (q.low_ap03 < r.low_ap03 * 3)] if r.low_ap03 > 0 else q[q.low_ap03 < 300]
    if len(h) >= 30: q = h; how = "S/N and host flux"
    else: how = "S/N only"
    d = dict(oid=r.oid, ea=r.ea, eb=r.eb, filt=r.filt, diff_sn=r.diff_sn02, diff_dE=r.diff_dE, diff_dN=r.diff_dN, n_matched=len(q), matched_on=how)
    for col in ("off_g", "ref_off_g"):
        v = q[col].dropna().values; x = getattr(r, col, np.nan)
        if len(v) < 10 or not np.isfinite(x): d.update({col: x, col + "_sigma": np.nan, col + "_limit": np.nan, col + "_pct": np.nan, col + "_nuclear": None}); continue
        s = np.percentile(v, 68) / 1.515; lim = max(0.05, 3 * s); d.update({col: x, col + "_sigma": s, col + "_limit": lim, col + "_pct": float((v < x).mean()), col + "_nuclear": bool(x <= lim)})
    rows.append(d)
R = pd.DataFrame(rows); R.to_csv(OUT + "/nuclear_%s.csv" % a.cand, index=False); pd.set_option("display.width", 250); print(R.round(3).to_string(index=False))
