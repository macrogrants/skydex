"""Check of channel-D candidates (and of channel-A brightenings) against split master sources: a saturated star is
sometimes linked into two master sources (centroids of different filters more than 0.08 arcsec apart), and the beam sum
then counts its flux twice.  For every candidate the comparison is repeated with the brightest single master source
in the beam (single-filter transformation of the calibration): Delta_prim = AB_prim + a0 - m_arch.
A channel-D candidate whose Delta_prim is above -1.0 mag in its band is labelled `split` and not carried.
usage: 15_dcheck.py <field>   -> work/irvar/cand/<field>_D_checked.csv, prints the survivors"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, cmp, arch
from scipy.spatial import cKDTree
field = sys.argv[1]; CD = os.path.join(W, "cand")
D = pd.read_csv(os.path.join(CD, field + "_D.csv"), low_memory=False)
filts = sorted(set(cmp.ONEFILT[field].values()))
M = pd.read_parquet(os.path.join(W, "master", field + "_master.parquet"), columns=["ra", "dec"] + ["f_" + f for f in filts] + ["nexp_" + f for f in filts])
dec0 = float(D.dec_p.median()); cd = np.cos(np.radians(dec0))
tr = cKDTree(np.c_[M.ra.values * cd * 3600, M.dec.values * 3600])
cal = {s: json.load(open(os.path.join(W, "calib", "%s_%s_calib.json" % (field, s)))) for s in D.survey.unique()}
dp = []; nsrc = []; mp = []
for r in D.itertuples():
    f = cmp.ONEFILT[field][r.band]; a0 = cal[r.survey]["bands"][r.band]["one"]["a0"]
    ii = tr.query_ball_point([r.ra_p * cd * 3600, r.dec_p * 3600], arch.RBEAM[r.survey])
    fl = np.nan_to_num(M["f_" + f].values[ii].astype(float)); fl = fl[fl > 0]
    if not len(fl): dp.append(np.nan); nsrc.append(0); mp.append(np.nan); continue
    m = float(ab(fl.max())) + a0; mp.append(m); dp.append(m - getattr(r, "m_" + r.band)); nsrc.append(int((fl > 0.2 * fl.max()).sum()))
D["m_prim"] = np.round(mp, 2); D["d_prim"] = np.round(dp, 2); D["n_comparable_in_beam"] = nsrc
D["split"] = ~(D.d_prim <= -1.0)
D["carry2"] = D.carry & ~D.split
D.to_csv(os.path.join(CD, field + "_D_checked.csv"), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
print(D.groupby("survey")[["carry", "split", "carry2"]].sum().to_string())
print(D[D.carry2][["survey", "id", "ra", "dec", "band", "m_J", "m_H", "m_K", "m_prim", "d_prim", "n_comparable_in_beam", "halo"]].round(3).to_string())
