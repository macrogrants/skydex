"""Multi-epoch table for candidates: for every candidate position, the magnitudes of every archival survey and the
difference Roman minus archive in that survey's own system (taken from the real selection runs), and a consensus label.
usage: 12_epochs.py <field> <survey1,survey2,...>
Reads work/irvar/cand/<field>_{A,D}.csv (carried rows) and, if present, the triage survivors of B and C.
Writes work/irvar/cand/<field>_epochs.csv and prints a compact table.

Consensus label (lead band = band of the candidate):
  roman-epoch   every eligible comparison in any survey and band has the sign of the candidate and |Delta| >= 0.5,
                and at least two different surveys (two archival epochs) show |Delta| >= 1.0
  one-archive   only one survey supports it and no other survey has an eligible comparison
  archival-epoch  at least one other survey agrees with Roman (|Delta| < 0.5) in a band where the candidate survey
                deviates: the excursion (or a catalogue error) belongs to that archival epoch, not to 2026
  mixed         anything else
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, arch
from scipy.spatial import cKDTree

field = sys.argv[1]; surveys = sys.argv[2].split(",")
CD = os.path.join(W, "cand")
rows = []
for ch in ("A", "D"):
    p = os.path.join(CD, "%s_%s.csv" % (field, ch))
    if os.path.exists(p):
        d = pd.read_csv(p, low_memory=False)
        # amendment 7.5: channel-A rows removed ONLY by the ext veto are carried along provisionally (ext_only) and kept
        # at the end only with the roman-epoch consensus in at least three surveys and a 2MASS point-source entry
        eo = np.zeros(len(d), bool)
        if ch == "A":
            other = d.nebbkg | d.edge | d.halo | d.moved | (d.weak1band & (d.A_dlead > 0))
            eo = (~d.carry.values) & d.rext.values & ~other.values
        d = d.assign(ext_only=eo); d = d[d.carry | d.ext_only]
        for _, r in d.iterrows():
            sign = np.sign(r.A_dlead) if ch == "A" else -1.0
            rows.append(dict(ch=ch, survey=r.survey, id=r.id, ra=r.ra_p, dec=r.dec_p, band=r.band, sign=sign, ext_only=bool(r.ext_only)))
for ch in ("B", "C"):
    p = os.path.join(CD, "%s_%s_triage.csv" % (field, ch))
    if os.path.exists(p):
        d = pd.read_csv(p, low_memory=False); d = d[d.stay == True] if "stay" in d else d.iloc[:0]
        for _, r in d.iterrows():
            rows.append(dict(ch=ch, survey=r.survey, id=r.id if ch == "B" else "R%d" % r.mi, ra=r.ra_p if ch == "B" else r.ra,
                             dec=r.dec_p if ch == "B" else r.dec, band=r.band if "band" in r else "", sign=1.0 if ch == "B" else -1.0))
K = pd.DataFrame(rows)
if not len(K): print("no carried candidates"); sys.exit()
dec0 = float(K.dec.median()); cd = np.cos(np.radians(dec0))
kxy = np.c_[K.ra.values * cd * 3600, K.dec.values * 3600]
for sv in surveys:
    p = os.path.join(W, "sel", "%s_%s_real.parquet" % (field, sv))
    if not os.path.exists(p): continue
    R = pd.read_parquet(p); bands = [b for b in arch.BANDS[sv] if "d_" + b in R]
    tr = cKDTree(np.c_[R.ra_p.values * cd * 3600, R.dec_p.values * 3600])
    dd, ii = tr.query(kxy, distance_upper_bound=arch.RBEAM[sv]); ok = np.isfinite(dd); ii = np.where(ok, ii, 0)
    K[sv + "_sep"] = np.where(ok, dd, np.nan).round(2)
    K[sv + "_yr"] = np.where(ok, 1858.879 + R.epoch.values[ii] / 365.25 if R.epoch.values.max() > 3000 else R.epoch.values[ii], np.nan).round(1)
    for b in bands:
        K["%s_m%s" % (sv, b)] = np.where(ok, R["m_" + b].values[ii], np.nan).round(2)
        K["%s_d%s" % (sv, b)] = np.where(ok & R["elig_" + b].values[ii], R["d_" + b].values[ii], np.nan).round(2)
        K["%s_s%s" % (sv, b)] = np.where(ok, R["msyn_" + b].values[ii], np.nan).round(2)      # Roman in that system
lab = []; nsup = []
for n in range(len(K)):
    sup = set(); agree = set(); contra = 0; nel = 0
    for sv in surveys:
        for b in arch.BANDS[sv]:
            c = "%s_d%s" % (sv, b)
            if c not in K or not np.isfinite(K[c].values[n]): continue
            d = K[c].values[n] * K.sign.values[n]; nel += 1
            if d >= 1.0: sup.add(sv)
            if abs(K[c].values[n]) < 0.5: agree.add(sv)
            if d < 0.5: contra += 1
    own = K.survey.values[n]
    if len(agree - {own}) >= 1 and own not in agree - sup: l = "archival-epoch"
    elif len(sup) >= 2 and contra == 0: l = "roman-epoch"
    elif len(sup) <= 1 and nel <= 3 and contra == 0 and not (agree - {own}): l = "one-archive"
    else: l = "mixed"
    lab.append(l); nsup.append(len(sup))
K["consensus"] = lab; K["n_surveys_supporting"] = nsup
K["ext_only"] = K.ext_only.fillna(False).astype(bool) if "ext_only" in K else False
resc = K.ext_only & (K.consensus == "roman-epoch") & (K.n_surveys_supporting >= 3) & (np.isfinite(K["tmass_sep"]) if "tmass_sep" in K else False)
print("ext-only channel-A rows examined: %d ; rescued(A7): %d" % (int(K.ext_only.sum()), int(resc.sum())))
K["rescued_A7"] = resc; K = K[~K.ext_only | resc].reset_index(drop=True)
K.to_csv(os.path.join(CD, field + "_epochs.csv"), index=False)
pd.set_option("display.width", 300); pd.set_option("display.max_columns", 80); pd.set_option("display.max_rows", 500)
show = ["ch", "survey", "id", "band", "sign", "consensus"] + [c for c in K.columns if "_d" in c or c.endswith("_yr")]
print(K[show].to_string())
print(K.groupby(["ch", "survey", "consensus"]).size().to_string())
