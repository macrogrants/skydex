"""Channel A summary: per-planet table, real versus control, subsets, injection limits, timing.
usage: python -I code/exomoon/21_moon_summary.py     (from the project root)
Outputs in work/exomoon/moon_summary/: planets.csv, controls.csv, injections.csv, timing.csv, summary.json"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"   # shared machine: one thread per process
import glob, json, os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, "code/exomoon")
import xlib as X
D = X.W + "/moon"; O = X.W + "/moon_summary"; os.makedirs(O, exist_ok=True)
rows, crow, irow, trow = [], [], [], []
for fn in sorted(glob.glob(D + "/*.json")):
    o = json.load(open(fn))
    if "error" in o:
        rows.append(dict(pl_name=o["pl_name"], error=o["error"])); continue
    r = o["real"]; tg = o["timing"]; Rs_e = o["Rs"] * X.RSUN / X.RE
    cD = np.array([c["D"] for c in o["controls"]], float)
    d = dict(pl_name=o["pl_name"], tic=o["tic"], P=o["P_ref"], T14_h=o["T14_h"], Rp_e=o["Rp_e"], Mp_e=o["Mp_e"], e=o["e"], tmag=o["tmag"], nsec=o["nsec"],
             RH_Rp=o["RH_Rp"], amax_Rp=o["amax_Rp"], aroche_Rp=o["aroche_Rp"], moon_window_halfwidth_h=o["H_h"], flank_h=o["F_h"],
             ntr=r["ntr"], timing_mode=r["timing_mode"], k_fit=r["k"], k_cat=o["k_cat"], b_fit=r["b"],
             D=r["D"], A_ppm=r["A"] * 1e6, eA_ppm=r["eA"] * 1e6, a_best_Rp=r["asR"] * Rs_e / o["Rp_e"] if np.isfinite(r["asR"]) else np.nan,
             R_moon_equiv_Re=float(np.sqrt(max(r["A"], 0)) * Rs_e),
             Dneg=r["Dneg"], Aneg_ppm=r["Aneg"] * 1e6, n_controls=o["n_controls"], control_max_D=o["control_max_D"],
             control_median_D=float(np.median(cD)) if cD.size else np.nan, control_n_ge25=int(np.sum(cD >= 25)),
             control_rank=int(np.sum(cD >= r["D"])), above_threshold=o["above_threshold"])
    for nm in ("odd", "even", "first", "second"):
        s = o["subsets"].get(nm)
        if s: d["D_" + nm] = s["D"]; d["A_%s_ppm" % nm] = s["A"] * 1e6 if s["D"] > 0 else s["Aneg"] * 1e6; d["ntr_" + nm] = s["ntr"]
    # limits recomputed from the injection records. Registered wording: smallest radius with >= 50% recovery.
    inj = o.get("inj", [])
    def lim(sel, rule):
        radii = sorted(set(q["R"] for q in inj)); fr = {}
        for R in radii:
            qq = [q for q in inj if q["R"] == R and sel(q)]
            if qq: fr[R] = float(np.mean([rule(q) for q in qq]))
        good = [R for R in radii if fr.get(R, 0) >= 0.5]
        if not good: return None, None, fr
        return min(good), all(fr.get(R, 0) >= 0.5 for R in radii if R > min(good)), fr
    reg = lambda q: q["rec"]; d25 = lambda q: (q["D"] >= 25 and q["A"] > 0)
    d["lim_all"], d["lim_all_monotonic"], fr = lim(lambda q: True, reg)
    d["recovery_by_R"] = json.dumps(fr)
    d["lim25_all"], d["lim25_all_monotonic"], fr25 = lim(lambda q: True, d25)
    if r["D"] >= 25 and r["A"] > 0: d["lim25_all"], d["lim25_all_monotonic"] = None, None     # fixed threshold already exceeded without any injection
    d["recovery25_by_R"] = json.dumps(fr25)
    for fr_ in (0.25, 0.6, 1.0):
        d["lim_a%.2f" % fr_] = lim(lambda q, fr_=fr_: q["afrac"] == fr_, reg)[0]
        d["lim25_a%.2f" % fr_] = None if (r["D"] >= 25 and r["A"] > 0) else lim(lambda q, fr_=fr_: q["afrac"] == fr_, d25)[0]
    d["max_radius_tested"] = max([q["R"] for q in inj], default=None)
    for k_ in ("n_timed", "ttv_chi2", "ttv_dof", "ttv_p", "ttv_rms_min", "ttv_med_err_min", "ttv_rms95_min", "tdv_chi2", "tdv_dof", "tdv_p", "tdv_rms_frac",
               "tdv_med_err_frac", "moon_mass_limit_amax_Me", "ttv_amp_1Me_amax_min", "joint_period_cycles", "ttv_tdv_phase_deg", "moon_phase_test"):
        d[k_] = tg.get(k_)
    rows.append(d)
    for c in o["controls"]: crow.append(dict(pl_name=o["pl_name"], **c))
    for q in o.get("inj", []): irow.append(dict(pl_name=o["pl_name"], **q))
    for q in tg.get("table", []): trow.append(dict(pl_name=o["pl_name"], epoch=q[0], t_btjd=q[1], sig_t_d=q[2], dur_scale=q[3], sig_dur=q[4], ttv_min=q[5] * 1440))
T = pd.DataFrame(rows); C = pd.DataFrame(crow); I = pd.DataFrame(irow); TT = pd.DataFrame(trow)
T.to_csv(O + "/planets.csv", index=False); C.to_csv(O + "/controls.csv", index=False); I.to_csv(O + "/injections.csv", index=False); TT.to_csv(O + "/timing.csv", index=False)
ok = T[T.D.notna()] if "D" in T else T.iloc[0:0]
S = dict(n_planets=len(T), n_analysed=len(ok), errors=T[T.get("error").notna()].pl_name.tolist() if "error" in T else [],
         real=dict(n=len(ok), ge25=int((ok.D >= 25).sum()), median_D=float(ok.D.median()), max_D=float(ok.D.max()),
                   neg_ge25=int((ok.Dneg >= 25).sum()), median_Dneg=float(ok.Dneg.median())),
         controls=dict(n=len(C), ge25=int((C.D >= 25).sum()), frac_ge25=float((C.D >= 25).mean()), median_D=float(C.D.median()), max_D=float(C.D.max()),
                       neg_ge25=int((C.Dneg >= 25).sum())),
         above_threshold=ok[ok.above_threshold].pl_name.tolist(),
         real_ge25=ok[ok.D >= 25][["pl_name", "D", "A_ppm", "eA_ppm", "a_best_Rp", "control_max_D", "control_n_ge25", "n_controls", "above_threshold"]].to_dict("records"),
         limits=dict(n_with_limit=int(ok.lim_all.notna().sum()), median=float(ok.lim_all.astype(float).median()), best=float(ok.lim_all.astype(float).min()),
                     n_none=int(ok.lim_all.isna().sum()), n_with_limit_D25_only=int(ok.lim25_all.notna().sum()), median_D25_only=float(ok.lim25_all.astype(float).median())),
         ttv_significant=ok[(ok.ttv_p < 1e-3)].pl_name.tolist(), tdv_significant=ok[(ok.tdv_p < 1e-3)].pl_name.tolist())
if len(I):
    I["rec25"] = (I.D >= 25) & (I.A > 0); g = I.groupby(["afrac", "R"]).rec.mean().unstack(); g25 = I.groupby(["afrac", "R"]).rec25.mean().unstack(); S["injection_recovery_D25_only_by_afrac_R"] = {str(a): {str(b): float(v) for b, v in r.items()} for a, r in g25.iterrows()}; S["injection_recovery_by_afrac_R"] = {str(a): {str(b): float(v) for b, v in r.items()} for a, r in g.iterrows()}
    S["injection_amp_ratio_median"] = float((I[I.D > 9].A / I[I.D > 9].A_true).median())
json.dump(S, open(O + "/summary.json", "w"), indent=1)
print(json.dumps(S, indent=1))
