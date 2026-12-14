import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
# Counts-only sizing of frozen candidate cuts. Own DR4 match to cached cone. NO residuals/flux ratios.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W = os.path.join(ROOT, "work/muse_m13nonlin"); os.makedirs(W, exist_ok=True)
lines = []
def p(s=""):
    print(s, flush=True); lines.append(str(s))
CRA, CDEC = 250.4218, 36.4599
def tp(ra, dec):
    return np.c_[(np.asarray(ra)-CRA)*np.cos(np.radians(CDEC))*3600.0, (np.asarray(dec)-CDEC)*3600.0]
# self-check 1 arcsec
assert abs(float(np.hypot(*(tp([CRA+1/3600/np.cos(np.radians(CDEC))],[CDEC])[0]-tp([CRA],[CDEC])[0])))-1.0) < 1e-6
p("tangent-plane 1arcsec self-check PASS")
g = pd.read_csv(os.path.join(ROOT, "work/muse_gaiadr4m13/results/dr4_cone_classified.csv"),
                usecols=["source_id","ra","dec","pmra","pmdec","phot_g_mean_mag","bp_rp","phot_variable_flag","ref_epoch"])
p(f"DR4 cone n={len(g)} ref_epoch unique={g.ref_epoch.unique()[:5]}")
st = pd.read_parquet(os.path.join(ROOT, "work/m13/results/startable.parquet"),
                     columns=["sid","ra","dec","x","y","mag","m_f146","e_f146","nn","sat_frac","qual","is_ext","sharp","det","date","r_arcmin","gid"])
p(f"startable n={len(st)}")
# propagate Gaia to per-date Roman epoch: date0 2026-10-02 ~2026.75, date1 2026-11-04 ~2026.85 (ref 2017.5)
EPOCH = {0: 2026.75, 1: 2026.85}
for date in (0,1):
    dt = EPOCH[date] - 2017.5
    gra = g.ra.values + np.nan_to_num(g.pmra.values)*dt/3.6e6/np.cos(np.radians(g.dec.values))
    gdec = g.dec.values + np.nan_to_num(g.pmdec.values)*dt/3.6e6
    tree = cKDTree(tp(gra, gdec))
    m = (st.date.values == date)
    d, j = tree.query(tp(st.ra.values[m], st.dec.values[m]), k=2)
    sep = d[:,0]; sep2 = d[:,1]
    sub = st[m].copy()
    sub["gsep"] = sep; sub["gsep2"] = sep2
    sub["G"] = g.phot_g_mean_mag.values[j[:,0]]; sub["bp_rp"] = g.bp_rp.values[j[:,0]]
    sub["gid_dr4"] = g.source_id.values[j[:,0]]
    fin = np.isfinite(sub.m_f146.values)
    base = fin & np.isfinite(sub.G.values) & np.isfinite(sub.bp_rp.values)
    def cnt(mask): return int((mask).sum())
    p(f"date{date}: rows={m.sum()} m_f146 finite={fin.sum()} +G/bp finite={base.sum()}")
    for lab, mk in [("sep<=0.10", sub.gsep.values<=0.10), ("sep<=0.05", sub.gsep.values<=0.05),
                    ("sep in (0.10,0.50]", (sub.gsep.values>0.10)&(sub.gsep.values<=0.50))]:
        p(f"  {lab}: {cnt(base & mk)}")
    m01 = base & (sub.gsep.values<=0.10)
    p(f"  sep<=0.10 & Gaia iso(second>=2.5): {cnt(m01 & (sub.gsep2.values>=2.5))}")
    p(f"  sep<=0.10 & Roman nn>=2.5: {cnt(m01 & (sub.nn.values>=2.5))}")
    p(f"  sep<=0.10 & sat0: {cnt(m01 & (sub.sat_frac.values==0))}")
    p(f"  sep<=0.10 & sat0 & nn>=2.5 & Gaiaiso2.5: {cnt(m01 & (sub.sat_frac.values==0) & (sub.nn.values>=2.5) & (sub.gsep2.values>=2.5))}")
    p(f"  ... & nn>=1.5 (instead): {cnt(m01 & (sub.sat_frac.values==0) & (sub.nn.values>=1.5) & (sub.gsep2.values>=2.5))}")
    p(f"  ... & qual: {cnt(m01 & (sub.sat_frac.values==0) & (sub.nn.values>=2.5) & (sub.gsep2.values>=2.5) & (sub.qual.values==True))}")
    p(f"  ... & qual & sharp[0.3,1.3]: {cnt(m01 & (sub.sat_frac.values==0) & (sub.nn.values>=2.5) & (sub.gsep2.values>=2.5) & (sub.qual.values==True) & (sub.sharp.values>=0.3) & (sub.sharp.values<=1.3))}")
    hl = m01 & (sub.sat_frac.values==0) & (sub.nn.values>=2.5) & (sub.gsep2.values>=2.5) & (sub.qual.values==True) & (sub.sharp.values>=0.3) & (sub.sharp.values<=1.3) & (sub.bp_rp.values>=-0.5) & (sub.bp_rp.values<=3.5)
    p(f"  HEADLINE-candidate total: {cnt(hl)}  anchor G>=19.5 within: {cnt(hl & (sub.G.values>=19.5))}  G>=19.0: {cnt(hl & (sub.G.values>=19.0))}")
    p(f"  headline m_f146 quantiles: {np.round(np.nanpercentile(sub.m_f146.values[hl],[0,5,25,50,75,95,100]),2) if cnt(hl) else []}")
    p(f"  headline G quantiles: {np.round(np.nanpercentile(sub.G.values[hl],[0,5,25,50,75,95,100]),2) if cnt(hl) else []}")
    p(f"  headline by det: {sub[hl].det.value_counts().sort_index().to_dict()}")
    p(f"  headline by r_arcmin strata [<2,2-5,5-15,>=15]: {[int(((sub.r_arcmin.values[hl]>=a)&(sub.r_arcmin.values[hl]<b)).sum()) for a,b in [(0,2),(2,5),(5,15),(15,1e9)]]}")
    # cross-check vs sibling date1 matched file (date1 only, counts agreement)
    if date == 1:
        dr = pd.read_parquet(os.path.join(ROOT, "work/muse_gaiadr4m13/results/roman_dr4_matched.parquet"),
                             columns=["sid","det","dr4_source_id","dr4_sep","dr4_matched03","dr4_ambig"])
        # sibling matched file order = startable date1 order (brightflux asserted); align by sid+det
        s1 = st[m].reset_index(drop=True)
        assert len(dr)==len(s1)
        agree_sid = (dr.sid.values==s1.sid.values).all(); agree_det=(dr.det.values==s1.det.values).all()
        p(f"  sibling-match alignment sid={agree_sid} det={agree_det}")
        both = (dr.dr4_matched03.values==True) & (sep<=0.10)
        id_agree = (dr.dr4_source_id.values[both].astype("int64") == sub.gid_dr4.values[both].astype("int64"))
        p(f"  sep03 both n={both.sum()} same DR4 id frac={id_agree.mean() if both.sum() else np.nan:.4f} sibling-only={int(((dr.dr4_matched03.values==True)&(sep>0.10)).sum())} mine-only={int(((dr.dr4_matched03.values!=True)&(sep<=0.10)).sum())}")
    sub.to_parquet(os.path.join(W, f"matched_date{date}.parquet"))
    p(f"  saved matched_date{date}.parquet")
open(os.path.join(W, "counts.txt"), "w").write("\n".join(lines)+"\n")
p("DONE counts")
