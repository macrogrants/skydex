"""Channel A step 5: run the excess statistic (same code, locus and calibration as the search) on the positive and
negative control stars. The saturation part of the quality cut (w1mpro>=8, w2mpro>=7) is waived for controls and the
column 'sat_waived' says where that mattered. Output: controls_excess.csv"""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import *; import a05_excess as A
cal0 = json.load(open(OUT + "/calib.json")); cal = cal0["cal"]; widths = {b: (np.array(e), np.array(w)) for b, (e, w) in cal0["widths"].items()}; L = A.Locus().load(OUT + "/locus.csv")
G = pd.read_csv(OUT + "/controls_gaia.csv"); W = pd.read_csv(OUT + "/controls_wise.csv", dtype={"cc_flags": str, "ph_qual": str, "var_flg": str}); C = pd.read_csv(OUT + "/controls_list.csv")
s = {b: A.F0[b] * 10 ** (-0.4 * cal0["zp"][b]) for b in ("w1", "w2", "w3", "w4")}
for b in ("w1", "w2", "w3", "w4"): W["F" + b[1]] = W[b + "flux"] * s[b]; W["e" + b[1]] = W[b + "sigflux"] * s[b]
W["Fk"] = A.F0["k"] * 10 ** (-0.4 * W.k_m_2mass); W["ek"] = W.Fk * 0.921 * W.k_msig_2mass
rows = []
for g in G.itertuples():
    dt = 2010.5 - 2016.0; ra = g.ra + (g.pmra if np.isfinite(g.pmra) else 0) * dt / 3.6e6 / np.cos(np.radians(g.dec)); dec = g.dec + (g.pmdec if np.isfinite(g.pmdec) else 0) * dt / 3.6e6
    w = W[W.name == g.name].copy()
    if not len(w): rows.append(dict(name=g.name, note="no AllWISE source within the cone")); continue
    w["sep"] = sep_arcsec(w.ra.values, w.dec.values, ra, dec); w = w.sort_values("sep").iloc[[0]]
    T = pd.DataFrame([g._asdict()]).drop(columns=["Index"]).reset_index(drop=True)
    for c in w.columns:
        if c in ("ra", "dec"): T["w_" + c] = w[c].values
        elif c != "name": T[c] = w[c].values
    rows.append(T)
T = pd.concat([r for r in rows if isinstance(r, pd.DataFrame)], ignore_index=True); T = A.stats(T, L, cal, widths)
cc = T.cc_flags.fillna("XXXX").astype(str).str.zfill(4); T["cc_flags"] = cc; T["sat_waived"] = (T.w1mpro < 8.0) | (T.w2mpro < 7.0)
T["q12"] = (cc.str[0] == "0") & (cc.str[1] == "0") & (T.ext_flg == 0); T["q3"] = T.q12 & (cc.str[2] == "0") & (T.w3rchi2 <= 3); T["q4"] = T.q12 & (cc.str[3] == "0") & (T.w4rchi2 <= 3)
T = A.select(T); T["ex3_noqual"] = (T.S3 >= 5) & (T.R3 >= 1.3) & (T.R3k >= 1.3) & (T.F3 / T.e3 >= 5); T["ex4_noqual"] = (T.S4 >= 4) & (T.R4 >= 2.0) & (T.R4k >= 2.0) & (T.F4 / T.e4 >= 5)
T = T.merge(C[["name", "kind"]], on="name"); T["passes"] = T.ex3 | T.ex4
cols = ["name", "kind", "sep", "phot_g_mean_mag", "bp_rp", "MG", "giant", "locus_ext", "w1mpro", "w2mpro", "w3mpro", "w4mpro", "w3snr", "w4snr", "w3rchi2", "w4rchi2", "cc_flags", "ext_flg", "nb", "R3", "R3k", "S3", "R4", "R4k", "S4", "d12", "dk1", "sat_waived", "ex3", "ex4", "ex3_noqual", "ex4_noqual", "passes"]
T.to_csv(OUT + "/controls_excess_full.csv", index=False); T[cols].to_csv(OUT + "/controls_excess.csv", index=False); pd.set_option("display.width", 300); print(T[cols].round(2).to_string(index=False))
for k, g in T.groupby("kind"): print(k, "selected (with quality cuts, saturation waived): %d of %d; excess thresholds alone: %d of %d" % (g.passes.sum(), len(g), (g.ex3_noqual | g.ex4_noqual).sum(), len(g)))
for r in rows:
    if isinstance(r, dict): print(r)
