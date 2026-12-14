import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, "code/muse_lmcnonlin")
"""Headline bins/slopes + controls C1/C2b/C3/C4/C6. Frozen RULES 2026-12-14."""
import json
import numpy as np, pandas as pd
from common_fit import clipped_slope, bin_medians

W = "work/muse_lmcnonlin"
U = pd.read_parquet(f"{W}/units_fit.parquet")
H = U[U["meas"]].copy()
FREF = 10.0 ** ((31.4 - 19.5) / 2.5)
H["x"] = (10.0 ** ((31.4 - H["mag_pred"].to_numpy(float)) / 2.5)) / FREF
H["pf"] = H["prog"] + "_" + H["filt"]
H["group"] = H["prog"] + "_" + H["filt"] + "_" + H["epoch"]
results = {"n_units_total": int(len(U)), "n_headline": int(len(H)),
           "n_sat_excluded": int((U["sat_frac"] > 0).sum())}

# --- bins ---
b_pf = pd.DataFrame(bin_medians(H, ["prog", "filt"]))
b_pf.to_csv(f"{W}/bins_progfilt.csv", index=False)
b_gr = pd.DataFrame(bin_medians(H, ["prog", "filt", "epoch"]))
b_gr.to_csv(f"{W}/bins_group.csv", index=False)
b_gd = pd.DataFrame(bin_medians(H, ["prog", "filt", "epoch", "det"]))
b_gd.to_csv(f"{W}/bins_groupdet.csv", index=False)

# --- slopes k ---
def slope_table(group_cols, min_n=100):
    rows = []
    for keys, g in H.groupby(group_cols, sort=True):
        if not isinstance(keys, tuple): keys = (keys,)
        if len(g) < min_n: continue
        k, se, nu, al = clipped_slope(g["x"].to_numpy(), g["logR"].to_numpy())
        row = {c: kk for c, kk in zip(group_cols, keys)}
        row.update({"n": int(len(g)), "n_used": nu, "k": k, "se_k": se, "alpha": al})
        rows.append(row)
    return pd.DataFrame(rows)

k_pf = slope_table(["prog", "filt"]); k_pf.to_csv(f"{W}/k_progfilt.csv", index=False)
k_gr = slope_table(["prog", "filt", "epoch"]); k_gr.to_csv(f"{W}/k_group.csv", index=False)
k_gd = slope_table(["prog", "filt", "epoch", "det"]); k_gd.to_csv(f"{W}/k_groupdet.csv", index=False)
print(k_pf.to_string()); print(k_gr.to_string())

# --- C1 faint offsets ---
c1rows = []
for (pf, det), g in H.groupby(["pf", "det"]):
    m = g["mag_pred"].between(19, 20)
    v = g.loc[m, "logR"].to_numpy(float)
    if len(v) < 20: continue
    med = float(np.median(v)); mad = float(np.median(np.abs(v - med)))
    c1rows.append({"pf": pf, "det": int(det), "n_faint": int(len(v)), "median_logR_faint": med,
                   "sigma_median": float(1.4826 * mad / np.sqrt(len(v)))})
C1 = pd.DataFrame(c1rows); C1.to_csv(f"{W}/c1_faint_offsets.csv", index=False)
c1sum = {}
for pf, g in C1.groupby("pf"):
    w = 1.0 / np.maximum(g["sigma_median"].to_numpy() ** 2, 1e-12)
    mu = float(np.average(g["median_logR_faint"], weights=w))
    chi2 = float(np.sum(((g["median_logR_faint"] - mu) ** 2) * w))
    c1sum[pf] = {"n_det": int(len(g)), "chi2": chi2, "dof": int(len(g) - 1),
                 "offset_range": [float(g["median_logR_faint"].min()), float(g["median_logR_faint"].max())]}
results["C1"] = c1sum
print("C1", c1sum)

# --- C3 colour split ---
med_bp = {}
rows = []
for (prog, filt), g in H.groupby(["prog", "filt"]):
    mb = float(g["bp_rp"].median()); med_bp[f"{prog}_{filt}"] = mb
    out = {}
    for lab, sel in (("blue", g["bp_rp"] < mb), ("red", g["bp_rp"] >= mb)):
        gg = g[sel]
        k, se, nu, al = clipped_slope(gg["x"].to_numpy(), gg["logR"].to_numpy())
        out[lab] = {"k": k, "se": se, "n": int(len(gg))}
    diff = abs(out["blue"]["k"] - out["red"]["k"])
    comb = float(np.hypot(out["blue"]["se"], out["red"]["se"]))
    out.update({"prog": prog, "filt": filt, "bp_median": mb, "diff": diff, "se_diff": comb,
                "z_diff": float(diff / comb) if comb > 0 else np.nan,
                "attribution_blocked": bool(comb > 0 and diff > 3 * comb)})
    rows.append(out)
C3 = pd.DataFrame([{k: v for k, v in r.items() if not isinstance(v, dict)} |
                   {f"{lab}_{kk}": vv for lab in ("blue", "red") for kk, vv in r[lab].items()} for r in rows])
C3.to_csv(f"{W}/c3_colour_split.csv", index=False)
results["C3"] = {f"{r['prog']}_{r['filt']}": {"k_blue": r["blue"]["k"], "se_blue": r["blue"]["se"],
             "k_red": r["red"]["k"], "se_red": r["red"]["se"], "z_diff": r["z_diff"],
             "attribution_blocked": r["attribution_blocked"]} for r in rows}
print(C3.to_string())

# --- C4 epoch differences (from k_group) ---
c4 = {}
E = {(r.prog, r.filt, r.epoch): (r.k, r.se_k) for r in k_gr.itertuples()}
for (prog, filt) in sorted({(r.prog, r.filt) for r in k_gr.itertuples()}):
    ks = {e: v for (p, f, e), v in E.items() if p == prog and f == filt}
    if len(ks) == 2:
        (e1, (k1, s1)), (e2, (k2, s2)) = sorted(ks.items())
        c4[f"{prog}_{filt}"] = {"e1": e1, "k1": k1, "se1": s1, "e2": e2, "k2": k2, "se2": s2,
                                "diff": float(k2 - k1), "se_diff": float(np.hypot(s1, s2))}
results["C4"] = c4

# --- C6 diagnostics ---
c6 = []
for (prog, filt), g in H.groupby(["prog", "filt"]):
    for lo in range(15, 21):
        m = g["mag_pred"].between(lo, lo + 1)
        if int(m.sum()) < 20: continue
        c6.append({"prog": prog, "filt": filt, "bin_lo": lo, "n": int(m.sum()),
                   "sharp_med": float(g.loc[m, "sharp_med"].median()),
                   "aper_ratio_med": float(g.loc[m, "aper_ratio"].median())})
pd.DataFrame(c6).to_csv(f"{W}/c6_diag.csv", index=False)

# --- C2b permutation on seeded subsample ---
rng = np.random.default_rng(20261214)
SUB_N = 60000
if len(H) > SUB_N:
    sub_idx = rng.choice(len(H), SUB_N, replace=False)
    SUB = H.iloc[np.sort(sub_idx)].copy()
else:
    SUB = H.copy()
SUB.to_parquet(f"{W}/subsample60k.parquet", index=False)
results["subsample_n"] = int(len(SUB))
# strata: group x det x colour tertile (within group)
SUB["terc"] = 0
for _, idxs in SUB.groupby("group").groups.items():
    bp = SUB.loc[idxs, "bp_rp"]
    try: edges = np.percentile(bp, [100/3, 200/3])
    except Exception: continue
    SUB.loc[idxs, "terc"] = np.digitize(bp.to_numpy(), edges)
strata_keys = (SUB["group"].astype(str) + "|" + SUB["det"].astype(str) + "|" + SUB["terc"].astype(str)).to_numpy()
uniq, inv = np.unique(strata_keys, return_inverse=True)
xs = SUB["x"].to_numpy(float); ys = SUB["logR"].to_numpy(float)
pf_arr = SUB["pf"].to_numpy()
def pooled_k_by_pf(y):
    out = {}
    for pf in sorted(set(pf_arr.tolist())):
        m = pf_arr == pf
        k, se, nu, al = clipped_slope(xs[m], y[m])
        out[pf] = k
    return out
real_sub_k = pooled_k_by_pf(ys)
NREP = 200
scr_pooled = {pf: [] for pf in real_sub_k}
scr_maxgd = []
# group-detector real ks on subsample for max statistic
gd_keys = (SUB["group"].astype(str) + "|" + SUB["det"].astype(str)).to_numpy()
gd_uniq = sorted(set(gd_keys.tolist()))
def max_gd_k(y):
    vals = []
    for gk in gd_uniq:
        m = gd_keys == gk
        if m.sum() < 100: continue
        k, se, nu, al = clipped_slope(xs[m], y[m])
        vals.append(abs(k))
    return max(vals) if vals else np.nan
real_maxgd = max_gd_k(ys)
for rep in range(NREP):
    yp = ys.copy()
    for si in range(len(uniq)):
        m = inv == si
        if m.sum() > 1: yp[m] = rng.permutation(ys[m])
    pk = pooled_k_by_pf(yp)
    for pf, kv in pk.items(): scr_pooled[pf].append(kv)
    scr_maxgd.append(max_gd_k(yp))
    if (rep + 1) % 50 == 0: print("C2b rep", rep + 1, flush=True)
c2b = {}
for pf in sorted(real_sub_k):
    arr = np.abs(np.array(scr_pooled[pf]))
    c2b[pf] = {"k_real_sub": float(real_sub_k[pf]),
               "exceedance": float(np.mean(arr >= abs(real_sub_k[pf]))),
               "scr_p99_abs": float(np.percentile(arr, 99)),
               "scr_sd": float(np.std(scr_pooled[pf]))}
c2b["_max_gd"] = {"real_max_abs_k": float(real_maxgd),
                  "exceedance": float(np.mean(np.abs(np.array(scr_maxgd)) >= abs(real_maxgd))),
                  "scr_p99_abs": float(np.percentile(np.abs(scr_maxgd), 99))}
results["C2b"] = c2b
pd.DataFrame([{"pf": k, **v} for k, v in c2b.items() if not k.startswith("_")]).to_csv(f"{W}/c2b_perm.csv", index=False)
print(json.dumps(c2b, indent=1))
results["k_progfilt"] = k_pf.to_dict("records")
results["k_group"] = k_gr.to_dict("records")
with open(f"{W}/results.json", "w") as fh: json.dump(results, fh, indent=1, default=float)
print("DONE 05_analyze")
