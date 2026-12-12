"""UCD-field constant-star ensemble through identical screen (RULES sec.6).
Per field: sample master objects near each target's F129 magnitude (excl. targets),
link det rows lab==rid (verified by row counts), apply frozen screen per filter.
Outputs: results/ucd_ensemble_stats.csv, results/ucd_ensemble_summary.txt
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd
import pyarrow as pa
pa.set_cpu_count(1); pa.set_io_thread_count(1)
from scipy import stats as st

ROOT = "."; OUT = f"{ROOT}/work/muse_ucdvar/results"
tg = pd.read_csv(f"{OUT}/targets.csv")
log = []
def say(s): print(s, flush=True); log.append(str(s))

def wmean(f, e):
    w = 1.0/e**2; return float(np.sum(w*f)/np.sum(w)), float(np.sqrt(1/np.sum(w)))

def screen_filter(g, tier):
    f = g.flux.values; e = g.err.values; n = len(f)
    if n < 3: return None
    mu, _ = wmean(f, e); med = float(np.median(f))
    chi2_all = float(np.sum(((f-mu)/e)**2)); p_all = float(st.chi2.sf(chi2_all, n-1))
    eps = sorted(g.epoch.unique()); em, ee = [], []
    for ep in eps:
        gg = g[g.epoch == ep]; m_, e_ = wmean(gg.flux.values, gg.err.values); em.append(m_); ee.append(e_)
    em = np.array(em); ee = np.array(ee)
    if len(eps) >= 2:
        p_ep = float(st.chi2.sf(float(np.sum(((em-mu)/ee)**2)), len(eps)-1))
        amp_ep = float((em.max()-em.min())/med) if med > 0 else np.nan
    else:
        p_ep, amp_ep = np.nan, np.nan
    amp_pt = float((f.max()-f.min())/(2*med)) if med > 0 else np.nan
    dev = (f-mu)/e
    if tier.startswith("A"):
        ok = bool(len(eps) >= 2 and np.isfinite(p_ep) and p_ep < 1e-4 and np.isfinite(amp_ep) and amp_ep >= 0.15)
    else:
        ok = bool(p_all < 1e-4 and amp_pt >= 0.20 and (np.sum(dev > 3.5) >= 2 or np.sum(dev < -3.5) >= 2))
    return dict(n=n, n_epoch=len(eps), p_all=p_all, p_epoch=p_ep, amp_epoch=amp_ep, amp_point=amp_pt, screen=ok)

rng = np.random.default_rng(20261212)
all_rows = []
import sys
_ucd_all = sorted(tg[tg.source == "ucd"].field.unique())
ucd_fields = sys.argv[1:] if len(sys.argv) > 1 else _ucd_all
_only = len(sys.argv) > 1
for f in ucd_fields:
    sub = tg[(tg.source == "ucd") & (tg.field == f) & (tg.role == "target")]
    tier = sub.tier.iloc[0] if len(sub) else "B1"
    mast = pd.read_parquet(f"{ROOT}/work/ucd/{f}/master.parquet")
    # target F129 mags from candidates file
    cand = pd.read_csv(f"{ROOT}/work/ucd/final/candidates_b1.csv")
    cand = cand[cand.field == f]
    # master F129 mag (f_f129 flux nJy); fall back to any filter with flux
    if "f_f129" in mast.columns:
        mf = mast["f_f129"].values
    else:
        mf = np.full(len(mast), np.nan)
    mmag = 31.4 - 2.5*np.log10(np.where(mf > 0, mf, np.nan))
    # detections in F129 filter count
    nf129 = mast["n_f129"].values if "n_f129" in mast.columns else np.full(len(mast), 99)
    # exclude masters within 2 arcsec of any target
    tra, tdec = sub.ra.values, sub.dec.values
    keep_idx = []
    cand_rids = set()
    # candidates mags (m_f129); skip targets with nan
    for _, cr in cand.iterrows():
        if not np.isfinite(cr.get("m_f129", np.nan)): continue
        sel = np.where(np.isfinite(mmag) & (np.abs(mmag - cr.m_f129) <= 0.75) & (nf129 >= 2))[0]
        if len(sel) == 0: continue
        # nearest in mag, up to 20
        order = sel[np.argsort(np.abs(mmag[sel] - cr.m_f129))][:20]
        for k in order:
            if k in cand_rids: continue
            d = np.hypot((mast.ra.values[k]-cr.ra)*np.cos(np.radians(cr.dec))*3600, (mast.dec.values[k]-cr.dec)*3600)
            if d < 2.0: continue  # target itself / neighbour
            cand_rids.add(int(k)); keep_idx.append(int(k))
    if len(keep_idx) > 300:
        keep_idx = list(rng.choice(keep_idx, 300, replace=False))
    rids = mast.rid.values[keep_idx] if len(keep_idx) else np.array([])
    say(f"{f} tier={tier}: ensemble masters={len(keep_idx)}")
    if len(rids) == 0: continue
    det = pd.read_parquet(f"{ROOT}/work/ucd/{f}/det.parquet",
                          columns=["lab", "ie", "det", "filt", "epoch", "psf_flux", "psf_flux_err", "image_flags", "psf_flags"])
    expdf = pd.read_csv(f"{ROOT}/work/ucd/{f}/exposures.csv")
    # verify lab==rid linkage: det rows for first rid vs master nrow sum
    r0 = int(rids[0]); k0 = keep_idx[0]
    ndet0 = int((det.lab.values == r0).sum())
    nrow_cols = [c for c in mast.columns if c.startswith("nrow_")]
    nsum0 = int(mast[nrow_cols].iloc[k0].sum()) if nrow_cols else -1
    say(f"  linkage check rid={r0}: det rows={ndet0} master sum(nrow_*)={nsum0}")
    subdet = det[det.lab.isin(set(rids.tolist()))].copy()
    subdet["mjd"] = expdf.mjd.values[subdet.ie.values]
    subdet["sn"] = subdet.psf_flux/subdet.psf_flux_err
    subdet = subdet[np.isfinite(subdet.psf_flux) & np.isfinite(subdet.psf_flux_err) & (subdet.psf_flux_err > 0) & (subdet.sn >= 3)]
    for (rid, filt), g in subdet.groupby(["lab", "filt"]):
        s = screen_filter(g.rename(columns={"psf_flux": "flux", "psf_flux_err": "err"}), tier)
        if s is None: continue
        s.update(field=f, tier=tier, rid=int(rid), filt=str(filt).lower())
        all_rows.append(s)
    npass = sum(r["screen"] for r in all_rows if r["field"] == f)
    nrow_f = sum(1 for r in all_rows if r["field"] == f)
    say(f"  {f}: filter tests={nrow_f} screen pass={npass} rate={npass/max(nrow_f,1):.4f}")

ens = pd.DataFrame(all_rows)
if _only and os.path.exists(f"{OUT}/ucd_ensemble_stats.csv"):
    old = pd.read_csv(f"{OUT}/ucd_ensemble_stats.csv")
    ens = pd.concat([old, ens], ignore_index=True)
ens.to_csv(f"{OUT}/ucd_ensemble_stats.csv", index=False)
with open(f"{OUT}/ucd_ensemble_summary.txt", "a") as fh:
    fh.write("\n".join(log) + "\n")
ny = len(ens[ens.screen]) if len(ens) else 0
say(f"ENSEMBLE total filter tests={len(ens)} screen pass={ny} rate={ny/max(len(ens),1):.4f}")
for (f, tier), g in ens.groupby(["field", "tier"]):
    say(f"ENS {f} {tier}: tests={len(g)} pass={int(g.screen.sum())} rate={g.screen.mean():.4f}")
say("DONE03")
with open(f"{OUT}/ucd_ensemble_summary.txt", "w") as fh:
    fh.write("\n".join(log) + "\n")
