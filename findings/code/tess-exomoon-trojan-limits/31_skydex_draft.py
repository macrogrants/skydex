"""Small tables and the plot-series JSON for the Skydex draft (skydex/exomoon/tess-exomoon-trojan-limits/).
usage: python -I code/exomoon/31_skydex_draft.py   (from the project root). The entry text (entry.md) is written by hand."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"   # shared machine: one thread per process
import json, os, shutil, sys
import numpy as np, pandas as pd
sys.path.insert(0, "code/exomoon")
import xlib as X
O = "skydex/exomoon/tess-exomoon-trojan-limits"; os.makedirs(O + "/code", exist_ok=True)
TS, MS = X.W + "/trojan_summary", X.W + "/moon_summary"
cat = pd.read_csv(X.W + "/cat/predicted.csv")[["pl_name", "ra", "dec"]]
# Trojan table
T = pd.read_csv(TS + "/planets.csv").merge(cat, on="pl_name", how="left")
cols = ["pl_name", "tic", "ra", "dec", "tmag", "P", "T14_h", "Rp_e", "Rs", "e", "nsec", "n_orbits", "planet_recovered", "planet_Z", "planet_depth_ppm",
        "planet_depth_cat_ppm", "halfwidth_deg", "Z_L4", "Z_L5", "Z_C4", "Z_C5", "Zinv_L4", "Zinv_L5", "wrongZ_max", "depth_L4_ppm", "depth_L5_ppm",
        "noise_D0_ppm", "noise_w10_ppm", "noise_w30_ppm", "lim_body", "lim_lib10", "lim_swarm5", "lim_void_real_above_threshold",
        "eph_source", "P_cat", "P_toi", "n_extra_tois_masked"]
T[cols].round(5).to_csv(O + "/trojan_planets.csv", index=False)
# Moon tables
M = pd.read_csv(MS + "/planets.csv").merge(cat, on="pl_name", how="left")
M.round(5).to_csv(O + "/moon_planets.csv", index=False)
pd.read_csv(MS + "/timing.csv").round(6).to_csv(O + "/moon_timing.csv", index=False)
pd.read_csv(MS + "/controls.csv").round(4).to_csv(O + "/moon_controls.csv", index=False)
I = pd.read_csv(MS + "/injections.csv")
I.groupby(["pl_name", "afrac", "R"]).agg(n=("rec", "size"), recovered=("rec", "mean"), recovered_D25=("D", lambda d: float(np.mean(d >= 25))), median_D=("D", "median")).reset_index().round(3).to_csv(O + "/moon_injections.csv", index=False)
shutil.copy(X.W + "/cat/targets_A_expected.csv", O + "/moon_expected_signals.csv")
shutil.copy(TS + "/summary.json", O + "/trojan_summary.json"); shutil.copy(MS + "/summary.json", O + "/moon_summary.json")
if os.path.exists(TS + "/vet.json"): shutil.copy(TS + "/vet.json", O + "/trojan_vet.json")
if os.path.exists(TS + "/injection_recovery_by_radius.csv"): shutil.copy(TS + "/injection_recovery_by_radius.csv", O + "/trojan_injection_recovery_by_radius.csv")
shutil.copy(X.W + "/PREREG_2026-12-11.md", O + "/PREREG_2026-12-11.md"); shutil.copy(X.W + "/LITERATURE.md", O + "/LITERATURE.md")
for f in ("xlib.py", "01_targets.py", "02_select.py", "03_download.py", "04_expected.py", "10_trojan.py", "11_trojan_summary.py", "12_trojan_vet.py",
          "20_moon.py", "21_moon_summary.py", "30_figures.py", "31_skydex_draft.py", "run_all.sh"):
    if os.path.exists("code/exomoon/" + f): shutil.copy("code/exomoon/" + f, O + "/code/" + f)
# plot series: stacked folded flux versus longitude offset (6-degree bins), registered and harmonic-subtracted
S = pd.read_csv(TS + "/stack.csv"); series = []
for unit, lab, colr in (("flux", "Stack of 281 planets, 6-deg bins", "#257de0"), ("flux_harm", "Same after per-planet harmonic subtraction", "#f47230")):
    s = S[(S.subset == "all") & (S.unit == unit)].sort_values("lam_deg")
    lam = s.lam_deg.values.reshape(-1, 3).mean(1); w = 1 / s.err.values.reshape(-1, 3) ** 2; v = s.value.values.reshape(-1, 3)
    good = np.isfinite(w) & np.isfinite(v); w = np.where(good, w, 0); v = np.where(good, v, 0)
    pts = [[round(float(l), 1), round(float((vv * ww).sum() / ww.sum()), 3), round(float(1 / np.sqrt(ww.sum())), 3)] for l, vv, ww in zip(lam, v, w) if ww.sum() > 0]
    series.append(dict(label=lab, color=colr, style="points", points=pts))
json.dump(dict(mode="scatter", x_label="Longitude offset from the planet (deg; L4 = -60, L5 = +60)", y_label="Stacked relative flux (ppm)",
               highlight_x=[-60, 60], y_ref=0, series=series), open(O + "/plot_series.json", "w"), indent=1)
for f in os.listdir(X.W + "/fig"):
    if f.endswith(".png"): shutil.copy(X.W + "/fig/" + f, O + "/" + f)
print(sorted(os.listdir(O)), {f: os.path.getsize(O + "/" + f) for f in os.listdir(O) if os.path.isfile(O + "/" + f)})
