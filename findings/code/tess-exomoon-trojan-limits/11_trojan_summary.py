"""Channel B summary: per-planet table, real versus control counts, stack and stack limits.
usage: python -I code/exomoon/11_trojan_summary.py     (from the project root)
Outputs in work/exomoon/trojan_summary/: planets.csv, summary.json, stack.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"   # shared machine: one thread per process
import glob, json, os, sys
import numpy as np
import pandas as pd
from scipy.stats import ks_2samp
sys.path.insert(0, "code/exomoon")
import xlib as X
D = X.W + "/trojan"; O = X.W + "/trojan_summary"; os.makedirs(O, exist_ok=True)
ZTHR = 5.0
rows = []; prof = {}
for fn in sorted(glob.glob(D + "/*.json")):
    o = json.load(open(fn)); z = np.load(fn[:-5] + ".npz")
    wz = np.array(o["wrong_Z"], float)
    r = dict(pl_name=o["pl_name"], tic=o["tic"], P=o["P_fit"], T14_h=o["T14_h"], D0_h=o["D0_h"], Rp_e=o["Rp_e"], Rs=o["Rs"], e=o["e"], tmag=o["tmag"],
             nsec=o["nsec"], n_orbits=o["n_orbits_obs"], eph_refined=o["eph_refined"], planet_Z=o["planet_Z"], planet_depth_ppm=o["planet_depth_ppm"],
             planet_depth_cat_ppm=o["planet_depth_cat_ppm"], planet_recovered=o["planet_recovered"], eph_source=o.get("eph_source"), P_cat=o["P_cat"], P_toi=o.get("P_toi"),
             n_extra_tois_masked=len(o.get("masked_extra_tois", [])),
             Z_L4=o["Z_L4"], Z_L5=o["Z_L5"], Z_C4=o["Z_C4"], Z_C5=o["Z_C5"], Zinv_L4=o["Zinv_L4"], Zinv_L5=o["Zinv_L5"],
             depth_L4_ppm=o["depth_L4"] * 1e6, depth_L5_ppm=o["depth_L5"] * 1e6, cen_L4=o["cen_L4"], cen_L5=o["cen_L5"], wid_L4=o["wid_L4"], wid_L5=o["wid_L5"],
             wrongZ_max=float(np.nanmax(wz)), wrongZ_n_ge5=int(np.sum(wz >= ZTHR)), noise_D0_ppm=o["noise"][0] * 1e6,
             noise_w10_ppm=o["noise"][1] * 1e6, noise_w30_ppm=o["noise"][2] * 1e6, halfwidth_deg=o["windows_phase"]["L4"][1] * 360)
    for m in ("body", "lib10", "swarm5"): r["lim_" + m] = (o.get("limit_Re") or {}).get(m)
    # a window already above threshold without any injection makes "recovered" trivially true: no limit for that planet (PREREG amendment 7)
    r["lim_void_real_above_threshold"] = bool(max(o["Z_L4"], o["Z_L5"]) >= 5.0)
    if r["lim_void_real_above_threshold"]:
        for m in ("body", "lib10", "swarm5"): r["lim_" + m] = None
    r["wrongZ"] = wz.ravel().tolist()
    rows.append(r); prof[o["pl_name"]] = {k_: z[k_] for k_ in z.files}
T = pd.DataFrame(rows)
T.drop(columns=["wrongZ"]).to_csv(O + "/planets.csv", index=False)
ok = T[T.planet_recovered]
S = dict(n_planets=len(T), n_recovered=int(len(ok)), n_not_recovered=int((~T.planet_recovered).sum()),
         not_recovered=T[~T.planet_recovered].pl_name.tolist())
def cnt(x): x = np.asarray(x, float); return dict(n=int(np.isfinite(x).sum()), ge5=int(np.sum(x >= ZTHR)), ge4=int(np.sum(x >= 4)), median=float(np.nanmedian(x)), max=float(np.nanmax(x)))
realZ = np.concatenate([ok.Z_L4, ok.Z_L5]); ctrlwin = np.concatenate([ok.Z_C4, ok.Z_C5]); inv = np.concatenate([ok.Zinv_L4, ok.Zinv_L5])
wrong = np.concatenate([np.array(w) for w in ok.wrongZ])
S["real_L4L5"] = cnt(realZ); S["control_windows"] = cnt(ctrlwin); S["inverted"] = cnt(inv); S["wrong_period"] = cnt(wrong)
S["ks_real_vs_wrong_p"] = float(ks_2samp(realZ[np.isfinite(realZ)], wrong[np.isfinite(wrong)]).pvalue)
S["ks_real_vs_controlwin_p"] = float(ks_2samp(realZ[np.isfinite(realZ)], ctrlwin[np.isfinite(ctrlwin)]).pvalue)
S["above_threshold"] = T[(T.Z_L4 >= ZTHR) | (T.Z_L5 >= ZTHR)][["pl_name", "Z_L4", "Z_L5", "Z_C4", "Z_C5", "wrongZ_max", "planet_recovered"]].to_dict("records")
for m in ("body", "lib10", "swarm5"):
    v = ok["lim_" + m].astype(float)
    S["limit_" + m] = dict(n_with_limit=int(v.notna().sum()), median=float(v.median()), best=float(v.min()), n_le_0p5=int((v <= 0.5).sum()),
                           n_le_1=int((v <= 1.0).sum()), n_le_2=int((v <= 2.0).sum()), n_none=int(v.isna().sum()))
# ---------------- stack
lam = (np.arange(180) + 0.5) * 2 - 180
def stat(p, lo, hi):
    m = (lam > lo) & (lam < hi); return float(np.nansum(p[0][m]) / np.nansum(p[1][m]))
def deharm(a, b):
    """Subtract a weighted fit of const + first two orbital harmonics from a 2-deg profile given as (sum w f, sum w)."""
    m = b > 0
    if m.sum() < 20: return a
    ph = np.radians(lam); Aall = np.vstack([np.ones(180), np.cos(ph), np.sin(ph), np.cos(2 * ph), np.sin(2 * ph)]).T
    f = a[m] / b[m]; sw_ = np.sqrt(b[m])
    c = np.linalg.lstsq(Aall[m] * sw_[:, None], f * sw_, rcond=None)[0]
    return a - b * (Aall @ c)
def stack(names, key="real", j=None, area=False, replace=None, harm=False):
    swf = np.zeros(180); sw = np.zeros(180)
    for n in names:
        z = prof[n]; Rs = RSE[n]
        if replace and ("inj_" + replace) in z: a, b = z["inj_" + replace]
        elif key == "real": a, b = z["stack_swf"], z["stack_sw"]
        else: a, b = z["wrong_stack"][j]
        if harm: a = deharm(a, b)
        if area: swf += a / Rs ** 2; sw += b / Rs ** 4
        else: swf += a; sw += b
    return swf, sw
RSE = {n: float(v) * X.RSUN / X.RE for n, v in zip(T.pl_name, T.Rs)}
subsets = dict(all=ok.pl_name.tolist(), giants=ok[ok.Rp_e >= 8].pl_name.tolist(), small=ok[ok.Rp_e < 4].pl_name.tolist())
ST = {}; stack_rows = []
for sub, names in subsets.items():
  for harm in (False, True):
    for area in (False, True):
        u = ("area_Re2" if area else "flux") + ("_harm" if harm else "")
        sc = 1.0 if area else 1e6
        p = stack(names, area=area, harm=harm)
        L4 = stat(p, -80, -40) * sc; L5 = stat(p, 40, 80) * sc
        ctrl = [stat(p, -140, -100) * sc, stat(p, 100, 140) * sc]
        for j in range(10):
            q = stack(names, key="wrong", j=j, area=area, harm=harm); ctrl += [stat(q, -80, -40) * sc, stat(q, 40, 80) * sc]
        sd = float(np.std(ctrl, ddof=1))
        d = dict(n=len(names), L4=L4, L5=L5, control_mean=float(np.mean(ctrl)), control_sd=sd, control_values=ctrl,
                 L4_over_sd=L4 / sd, L5_over_sd=L5 / sd, claim=bool(min(L4, L5) < -4 * sd))
        # leave-one-out extremes
        loo = []
        if len(names) > 2:
            for n in names:
                q = stack([m for m in names if m != n], area=area, harm=harm); loo.append((stat(q, -80, -40) * sc, stat(q, 40, 80) * sc))
            loo = np.array(loo); d["loo_L4_range"] = [float(loo[:, 0].min()), float(loo[:, 0].max())]; d["loo_L5_range"] = [float(loo[:, 1].min()), float(loo[:, 1].max())]
        # injected stacks: every planet given the same body radius
        for mode in ("lib10", "swarm5"):
            for R in (0.5, 1.0):
                q4 = stack(names, area=area, replace="%s_%s_L4" % (mode, R), harm=harm); q5 = stack(names, area=area, replace="%s_%s_L5" % (mode, R), harm=harm)
                d4 = stat(q4, -80, -40) * sc - L4; d5 = stat(q5, 40, 80) * sc - L5
                d["inj_%s_%s" % (mode, R)] = dict(dL4=d4, dL5=d5,
                    R_limit_4sd=[float(R * np.sqrt(4 * sd / abs(d4))) if d4 < 0 else None, float(R * np.sqrt(4 * sd / abs(d5))) if d5 < 0 else None],
                    # radius at which the registered claim rule would have fired given the value actually measured (PREREG amendment 7)
                    R_limit_claim=[float(R * np.sqrt((4 * sd + max(L4, 0.0)) / abs(d4))) if d4 < 0 else None,
                                   float(R * np.sqrt((4 * sd + max(L5, 0.0)) / abs(d5))) if d5 < 0 else None])
        ST["%s_%s" % (sub, u)] = d
        prf = p[0] / p[1] * sc
        for i in range(180): stack_rows.append(dict(subset=sub, unit=u, lam_deg=lam[i], value=prf[i], err=sc / np.sqrt(p[1][i]) if p[1][i] > 0 else np.nan))
S["stack"] = ST
pd.DataFrame(stack_rows).to_csv(O + "/stack.csv", index=False)
json.dump(S, open(O + "/summary.json", "w"), indent=1)
print(json.dumps({k: v for k, v in S.items() if k != "stack"}, indent=1))
for k, v in ST.items(): print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items() if a not in ("control_values",)})
