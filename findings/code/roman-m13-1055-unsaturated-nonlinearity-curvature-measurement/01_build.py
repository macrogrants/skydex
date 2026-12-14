import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
# Build per-(source,detector,date) units from startable + own Gaia DR4 match (both dates).
# Frozen RULES.md cuts. No residuals computed here.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W = os.path.join(ROOT, "work/muse_m13nonlin"); os.makedirs(W, exist_ok=True)
CRA, CDEC = 250.4218, 36.4599
EPOCH = {0: 2026.75, 1: 2026.85}
def tp(ra, dec):
    return np.c_[(np.asarray(ra)-CRA)*np.cos(np.radians(CDEC))*3600.0, (np.asarray(dec)-CDEC)*3600.0]
# 1-arcsec self-check (known pair by construction)
dchk = float(np.hypot(*(tp([CRA+1/3600/np.cos(np.radians(CDEC))],[CDEC])[0]-tp([CRA],[CDEC])[0])))
assert abs(dchk-1.0) < 1e-6, dchk
print("separation self-check PASS (1 arcsec by construction)", flush=True)

g = pd.read_csv(os.path.join(ROOT, "work/muse_gaiadr4m13/results/dr4_cone_classified.csv"),
                usecols=["source_id","ra","dec","pmra","pmdec","phot_g_mean_mag","bp_rp","phot_variable_flag","ref_epoch"])
cols = ["sid","ra","dec","x","y","mag","m_f146","e_f146","med_psf","med_ap02","med_ap04","nn","sat_frac","qual","is_ext","sharp","det","date","r_arcmin","gid","both_dates","nvalid"]
st = pd.read_parquet(os.path.join(ROOT, "work/m13/results/startable.parquet"), columns=cols)
print(f"startable {len(st)} rows", flush=True)

parts = []
cutflow = []
def addflow(stage, date, n):
    cutflow.append(dict(stage=stage, date=int(date), n=int(n)))
for date in (0,1):
    dt = EPOCH[date] - 2017.5
    gra = g.ra.values + np.nan_to_num(g.pmra.values)*dt/3.6e6/np.cos(np.radians(g.dec.values))
    gdec = g.dec.values + np.nan_to_num(g.pmdec.values)*dt/3.6e6
    tree = cKDTree(tp(gra, gdec))
    m = (st.date.values == date)
    d, j = tree.query(tp(st.ra.values[m], st.dec.values[m]), k=2)
    sub = st[m].copy().reset_index(drop=True)
    sub["gsep"] = d[:,0]; sub["gsep2"] = d[:,1]
    sub["G"] = g.phot_g_mean_mag.values[j[:,0]]
    sub["bp_rp"] = g.bp_rp.values[j[:,0]]
    sub["dr4_id"] = g.source_id.values[j[:,0]]
    sub["dr4_vari"] = g.phot_variable_flag.values[j[:,0]]
    addflow("rows", date, len(sub))
    def step(name, mask):
        addflow(name, date, int(mask.sum())); return mask
    ok = np.ones(len(sub), bool)
    ok = step("m_f146 finite", ok & np.isfinite(sub.m_f146.values)); sub = sub[ok].reset_index(drop=True)
    ok = np.ones(len(sub), bool)
    ok = step("+G/bp_rp finite", ok & np.isfinite(sub.G.values) & np.isfinite(sub.bp_rp.values)); sub = sub[ok].reset_index(drop=True)
    ok = step("bp_rp in [-0.5,3.5]", (sub.bp_rp.values>=-0.5)&(sub.bp_rp.values<=3.5)); sub = sub[ok].reset_index(drop=True)
    ok = step("gsep<=0.10", sub.gsep.values<=0.10); sub = sub[ok].reset_index(drop=True)
    # tiers are flags on the sep<=0.10 base (T2/T3/T5) and the loose base (T4 built separately below)
    base = sub.copy()
    parts.append(base)
    print(f"date{date}: sep<=0.10 base {len(base)}", flush=True)
    # loose-sep diagnostic sample (T4)
    mall = (st.date.values == date)
    # recompute loose from full sub before sep cut is lost; simpler: derive from parts pre-cut saved below
# T4 loose sample: rebuild from st with sep in (0.10,0.50]
loose_parts = []
for date in (0,1):
    dt = EPOCH[date] - 2017.5
    gra = g.ra.values + np.nan_to_num(g.pmra.values)*dt/3.6e6/np.cos(np.radians(g.dec.values))
    gdec = g.dec.values + np.nan_to_num(g.pmdec.values)*dt/3.6e6
    tree = cKDTree(tp(gra, gdec))
    m = (st.date.values == date)
    d, j = tree.query(tp(st.ra.values[m], st.dec.values[m]), k=2)
    sub = st[m].copy().reset_index(drop=True)
    sub["gsep"] = d[:,0]; sub["gsep2"] = d[:,1]
    sub["G"] = g.phot_g_mean_mag.values[j[:,0]]; sub["bp_rp"] = g.bp_rp.values[j[:,0]]
    sub["dr4_id"] = g.source_id.values[j[:,0]]; sub["dr4_vari"] = g.phot_variable_flag.values[j[:,0]]
    keep = np.isfinite(sub.m_f146.values) & np.isfinite(sub.G.values) & np.isfinite(sub.bp_rp.values) & (sub.bp_rp.values>=-0.5)&(sub.bp_rp.values<=3.5) & (sub.gsep.values>0.10)&(sub.gsep.values<=0.50)
    loose_parts.append(sub[keep].copy())
    addflow("loose sep (0.10,0.50] base", date, int(keep.sum()))
U = pd.concat(parts, ignore_index=True)
L = pd.concat(loose_parts, ignore_index=True)
def flags(df):
    f = {}
    f["sat0"] = df.sat_frac.values==0
    f["qual"] = df.qual.values==True
    f["sharp"] = (df.sharp.values>=0.3)&(df.sharp.values<=1.3)
    f["nn25"] = df.nn.values>=2.5
    f["nn15"] = (df.nn.values>=1.5)&(df.nn.values<2.5)
    f["giso"] = df.gsep2.values>=2.5
    f["sep05"] = df.gsep.values<=0.05
    return f
fu = flags(U); fl = flags(L)
common = fu["sat0"]&fu["qual"]&fu["sharp"]
U["tier_headline"] = common & fu["nn25"] & fu["giso"]
U["tier_T2_nn15"] = common & fu["nn15"] & fu["giso"]
U["tier_T3_sep05"] = U["tier_headline"] & fu["sep05"]
U["tier_T5_nogiso"] = common & fu["nn25"] & (~fu["giso"])
L["tier_T4_loose"] = fl["sat0"]&fl["qual"]&fl["sharp"]&fl["nn25"]&fl["giso"]
for t in ["tier_headline","tier_T2_nn15","tier_T3_sep05","tier_T5_nogiso"]:
    for date in (0,1):
        addflow(t, date, int((U[t].values & (U.date.values==date)).sum()))
for date in (0,1):
    addflow("tier_T4_loose", date, int((L.tier_T4_loose.values & (L.date.values==date)).sum()))
U.to_parquet(os.path.join(W, "units_base.parquet"))
L.to_parquet(os.path.join(W, "units_loose.parquet"))
pd.DataFrame(cutflow).to_csv(os.path.join(W, "cutflow.csv"), index=False)
print(pd.DataFrame(cutflow).to_string(), flush=True)
print(f"headline total {int(U.tier_headline.sum())} (date0 {int((U.tier_headline&(U.date==0)).sum())}, date1 {int((U.tier_headline&(U.date==1)).sum())})", flush=True)
print("DONE build", flush=True)
