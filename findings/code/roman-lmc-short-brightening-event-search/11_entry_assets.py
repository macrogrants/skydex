#!/usr/bin/env python
"""Step 11 (LMC): numbers and plot series of the Skydex draft (skydex/lmcshort/).  Every number quoted in the
entry is read from a result file here and written to numbers.json, so the text can be checked against it.
Outputs: skydex/lmcshort/numbers.json, plot_series.json, survivors.csv (one row per survivor with the verdict),
asymmetric_list.csv (events failing only the symmetry cut; reported, not vetted)."""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
RES = os.path.join(WORK, "results"); OUT = os.path.join(ROOT, "skydex", "lmcshort"); os.makedirs(OUT, exist_ok=True)
N = {}
sc = pd.read_csv(os.path.join(RES, "star_counts.csv"))
for d, nm in ((0, "A"), (1, "B")):
    g = sc[sc.date == d]
    N[f"date{nm}"] = dict(n_sets=int(len(g)), n_ref=int(g.n_ref.sum()), n_quality=int(g.n_quality.sum()), n_searched=int(g.n_searched.sum()), n_exp=int(g.n_exp.max()), span_h=float(g.span_h.median()),
                          star_hours=float(g.star_hours.sum()), mag_p01=float(g.mag_p01.median()), mag_p50=float(g.mag_p50.median()), mag_p99=float(g.mag_p99.median()), sig_eff_p50=float(g.sig_eff_p50.median()),
                          n_searched_min=int(g.n_searched.min()), n_searched_max=int(g.n_searched.max()))
N["star_hours_raw"] = float(sc.star_hours.sum()); N["star_years_raw"] = N["star_hours_raw"] / 8766.0; N["light_curves"] = int(sc.n_searched.sum())
cf = pd.read_csv(os.path.join(RES, "cutflow_E.csv"), index_col=0); N["cutflow"] = {k: {c: int(v) for c, v in r.items()} for k, r in cf.iterrows()}
last = [k for k in cf.index if k.startswith("E11")][0]
N["survivors"] = {c: int(cf.loc[last, c]) for c in cf.columns}; N["pretrigger"] = {c: int(cf.loc["pre-trigger", c]) for c in cf.columns}
N["asymmetric_only"] = {c: int(cf.loc[[k for k in cf.index if k.startswith("fails only E8")][0], c]) for c in cf.columns}
cd = pd.read_csv(os.path.join(RES, "cutflow_E_by_date.csv"), header=[0, 1], index_col=0)
N["survivors_by_date"] = {f"{a}_{b}": int(cd.loc[last, (a, b)]) for a, b in cd.columns}
E = pd.read_csv(os.path.join(RES, "eff_E_star_hours.csv")); N["efficiency"] = E.to_dict("records")
mid = lambda s: float(np.sqrt(float(s.split("-")[0]) * float(s.split("-")[1])))
ser = [dict(label=f"{lab}, {N['date' + nm]['n_searched']:,} stars, {N['date' + nm]['span_h']:.1f} h: injected in the catalogue fluxes", color=c, style="line+points",
            points=[[round(mid(a), 4), round(float(b), 4)] for a, b in zip(E.tE_h, E[f"eff_date{nm}"])])
       for lab, c, nm in (("2026-11-17", "#257de0", "A"), ("2026-11-29/30", "#f47230", "B"))]
ij = os.path.join(RES, "imginj_summary.json")
if os.path.exists(ij):
    N["image_level"] = json.load(open(ij))
    for d, nm, c, lab in ((0, "A", "#257de0", "2026-11-17"), (1, "B", "#f47230", "2026-11-29/30")):
        f = os.path.join(RES, f"imginj_eff_date{d}.csv")
        if not os.path.exists(f): continue
        T = pd.read_csv(f); N[f"image_level_date{nm}"] = T.replace({np.nan: None}).to_dict("records")
        T = T.dropna(subset=["eff_image"]) if "eff_image" in T else T.iloc[:0]
        if len(T): ser.append(dict(label=f"{lab}: same events injected in the images (two detector strips, {int(T.n.sum()):,} events)", color=c, style="points",
                                   points=[[round(mid(a), 4), round(float(b), 4)] for a, b in zip(T.tE_h, T.eff_image)]))
json.dump(ser, open(os.path.join(OUT, "plot_series.json"), "w"), indent=1)
le = os.path.join(RES, "lens_expect.csv")
if os.path.exists(le):
    L = pd.read_csv(le); k = "N_finite_cut_R1p5_f1"; b = L.loc[L[k].idxmax()]; p = L.loc[L.N_point_source_f1.idxmax()]
    N["lens"] = dict(best_mass_finite=float(b.M_Msun), N_best_finite=float(b[k]), mean_tE_h_best=float(b.mean_tE_h), best_mass_point=float(p.M_Msun), N_best_point=float(p.N_point_source_f1),
                     masses_with_N_finite_above_1=[float(L.M_Msun[L[k] >= 1].min()), float(L.M_Msun[L[k] >= 1].max())] if (L[k] >= 1).any() else None,
                     masses_with_N_finite_above_3=[float(L.M_Msun[L[k] >= 3].min()), float(L.M_Msun[L[k] >= 3].max())] if (L[k] >= 3).any() else None,
                     table=L[["M_Msun", "M_Mearth", "mean_tE_h", "frac_rate_rho_below_1_R1p5", "N_point_source_f1", k, "N_finite_cut_R1_f1", "N_finite_cut_R3_f1"]].to_dict("records"))
ct = os.path.join(RES, "candidates_table.csv")
if os.path.exists(ct):
    T = pd.read_csv(ct); N["verdicts"] = T.verdict.value_counts().to_dict(); N["positive_control_recovered"] = bool(T.is_positive_control.any())
    N["n_new_candidates"] = int(((T.verdict == "candidate") & ~T.is_positive_control).sum())
    T.to_csv(os.path.join(OUT, "survivors.csv"), index=False)
a = os.path.join(RES, "asymmetric_real.csv")
if os.path.exists(a):
    A = pd.read_csv(a); keep = [c for c in ("det", "date", "sid", "ra", "dec", "mag", "nn", "S_pos", "peak_frac", "fwhm_h", "t0_h", "asym", "dchi2_skew", "dchi2_flare_minus_pspl") if c in A.columns]
    A[keep].round(6).to_csv(os.path.join(OUT, "asymmetric_list.csv"), index=False); N["n_asymmetric_real"] = int(len(A))
json.dump(N, open(os.path.join(OUT, "numbers.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in N.items() if k not in ("cutflow", "efficiency", "lens", "image_level_dateA", "image_level_dateB")}, indent=1)[:3000])
