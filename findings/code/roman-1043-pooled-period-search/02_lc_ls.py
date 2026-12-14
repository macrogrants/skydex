import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
"""Pooled-normalised LCs, variability pre-filter, batch LS (m13 normalisation),
gates L1. Also 3 scrambles (C1) and time reversal (C2) at the L1 level.
Outputs: varstats.csv (parent), ls_top.csv (LS-searched top3), counts_ls.json"""
import sys, json, warnings
sys.path.insert(0, "code")
warnings.simplefilter("ignore")
import numpy as np, pandas as pd

W = "work/muse_1043deepvar"
d = np.load(f"{W}/matrices_raw.npz", allow_pickle=True)
F, FE, FA, FAE = d["F"], d["FE"], d["FA"], d["FAE"]
sids, t, filt, date = d["sids"], d["t"], d["filt"].astype(str), d["date"].astype(str)
parent = pd.read_csv(f"{W}/parent.csv", index_col=0)
assert len(parent) == len(sids)
is62 = filt == "f062"; is158 = filt == "f158"
med62 = np.nanmedian(F[:, is62], axis=1); med158 = np.nanmedian(F[:, is158], axis=1)
med = np.where(is62[None, :], med62[:, None], med158[:, None])
r = F / med - 1.0
sig = FE / med
# per-exposure (column) common mode: median over sources per column, subtracted (per filter by construction of columns)
cm = np.nanmedian(r, axis=0)
rc = r - cm[None, :]
print("common mode abs median", np.nanmedian(np.abs(cm)), "max", np.nanmax(np.abs(cm)), flush=True)
# aperture version pooled the same way (for confirmation later; store rc_ap and sig_ap)
med62a = np.nanmedian(FA[:, is62], axis=1); med158a = np.nanmedian(FA[:, is158], axis=1)
meda = np.where(is62[None, :], med62a[:, None], med158a[:, None])
ra = FA / meda - 1.0; siga = FAE / meda
cma = np.nanmedian(ra, axis=0); rca = ra - cma[None, :]
# per-star robust scatter on pooled rc
def mad(a, axis=1):
    m = np.nanmedian(a, axis=axis, keepdims=True)
    return 1.4826 * np.nanmedian(np.abs(a - m), axis=axis)
sig_star = mad(rc)
sig_star = np.maximum(sig_star, np.nanmedian(sig, axis=1))
sig_star[~np.isfinite(sig_star)] = np.nan
z = rc / sig_star[:, None]
za = rca / np.maximum(mad(rca), np.nanmedian(siga, axis=1))[:, None]
np.savez_compressed(f"{W}/matrices.npz", rc=rc.astype(np.float32), sig=sig.astype(np.float32),
                    z=z.astype(np.float32), rca=rca.astype(np.float32), siga=siga.astype(np.float32), za=za.astype(np.float32),
                    sig_star=sig_star, cm=cm, sids=sids, t=t, filt=filt, date=date)
# variability stats
valid = np.isfinite(rc)
nv = valid.sum(1)
chi2 = np.nansum((rc / np.maximum(sig, 1e-6)) ** 2, axis=1)
chi2red = chi2 / np.maximum(nv - 2, 1)
p90p10 = np.nanpercentile(rc, 90, axis=1) - np.nanpercentile(rc, 10, axis=1)
vs = parent.copy(); vs["chi2red"] = chi2red; vs["p90p10"] = p90p10; vs["sig_star"] = sig_star; vs["nv"] = nv
sel = (chi2red >= 3.0) | (p90p10 >= 0.10)
print("parent", len(vs), "V1", int((chi2red >= 3).sum()), "V2", int((p90p10 >= .1).sum()), "searched", int(sel.sum()), flush=True)
vs.to_csv(f"{W}/varstats.csv")

# ---- batch LS identical normalisation to code/m13/lcsearch.ls_batch (oversample=5 here per RULES) ----
def ls_batch(zz, td, fmin=0.02, fmax=20.0, oversample=5, block=2000, ntop=3):
    n, ne = zz.shape
    T = td.max() - td.min()
    df = 1.0 / (oversample * T)
    f = np.arange(fmin, fmax, df)
    arg = 2 * np.pi * np.outer(td - td.mean(), f)
    Cm = np.cos(arg).astype("f4"); Sm = np.sin(arg).astype("f4")
    halfwin = 2 * oversample
    pf = np.zeros((n, ntop), "f4"); pp = np.zeros((n, ntop), "f4")
    for s0 in range(0, n, block):
        zb = zz[s0:s0 + block]
        w = np.isfinite(zb).astype("f4"); y = np.nan_to_num(zb).astype("f4")
        nv_ = np.maximum(w.sum(1, keepdims=True), 1)
        y = (y - y.sum(1, keepdims=True) / nv_) * w
        var = np.maximum((y * y).sum(1) / nv_[:, 0], 1e-12)
        c = y @ Cm; sn = y @ Sm
        cc = w @ (Cm * Cm); ss = w @ (Sm * Sm)
        P = 0.5 * (c * c / np.maximum(cc, 1e-6) + sn * sn / np.maximum(ss, 1e-6)) / var[:, None]
        for k in range(ntop):
            j = P.argmax(1)
            pf[s0:s0 + block, k] = f[j]; pp[s0:s0 + block, k] = P[np.arange(len(j)), j]
            if k < ntop - 1:
                for dd in range(-halfwin, halfwin + 1):
                    P[np.arange(len(j)), np.clip(j + dd, 0, len(f) - 1)] = 0
        print(" ls block", s0, flush=True)
    return f, pf, pp

idx = np.where(sel)[0]
zz = z[idx].astype("f4")
fgrid, pf, pp = ls_batch(zz, t)
out = pd.DataFrame({"row": idx, "sid": sids[idx]})
for k in range(3):
    out[f"freq{k}"] = pf[:, k]; out[f"per{k}"] = 1.0 / pf[:, k]; out[f"pow{k}"] = pp[:, k]
out = out.join(vs.iloc[idx][["ra", "dec", "mag_f062", "mag_f158", "n_f062", "n_f158", "n_dates", "chi2red", "p90p10", "sig_star", "nv"]].reset_index(drop=True))
out.to_csv(f"{W}/ls_top.csv", index=False)
print("L1 pass (pow0>=18):", int((pp[:, 0] >= 18).sum()), "of", len(idx), flush=True)

# C1 scrambles within source+filter (shuffle z values across valid cols of same filter)
rng = np.random.default_rng(1043)
def scramble_counts(zs, tag):
    _, pf2, pp2 = ls_batch(zs, t)
    n18 = int((pp2[:, 0] >= 18).sum())
    print(tag, "L1", n18, flush=True)
    return n18, pf2, pp2
res = {}
for si in range(3):
    zs = zz.copy()
    for ii in range(zs.shape[0]):
        row = zs[ii]
        for m in (is62, is158):
            v = np.where(np.isfinite(row) & m)[0]
            if len(v) > 2: row[v] = row[v][rng.permutation(len(v))]
        zs[ii] = row
    res[f"scramble{si}"], _, _ = scramble_counts(zs, f"C1 scramble{si}")
# C2 reversal: reverse columns? time reversal must map values to reversed times: use reversed t order with same columns reversed
# time reversal: value at time t_j becomes value at time -t_j (LS invariant to time shift, ordering by -t ascending):
zr2 = zz[:, ::-1].copy(); tr = -t[::-1].copy()  # tr ascending; zr2 columns now align with ascending -t? original last col (latest) -> earliest reversed time. yes
_, pfr, ppr = ls_batch(zr2, tr)
res["reversal"] = int((ppr[:, 0] >= 18).sum()); print("C2 reversal L1", res["reversal"], flush=True)
json.dump(dict(n_parent=int(len(vs)), n_searched=int(sel.sum()), n_V1=int((chi2red >= 3).sum()), n_V2=int((p90p10 >= .1).sum()),
               L1_real=int((pp[:, 0] >= 18).sum()), controls=res,
               baseline_days=float(t.max() - t.min()), ncols=int(len(t))), open(f"{W}/counts_ls.json", "w"), indent=1)
print("done")
