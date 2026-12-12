"""Injection control (rule N4): add a companion or a hot dust blackbody to each white dwarf's observed fluxes (Roman filters, per-visit
fluxes and Gaia G, BP, RP), then run the same prediction, refit and decision code as the real search (wdexcess.predict_one, stats_one) with
the calibration constants frozen from the real data. Vetoes that depend on images (neighbours, shape) are unaffected by an unresolved source.
Companions: absolute magnitudes of the mean dwarf sequence of Pecaut & Mamajek (table version read from the file header): M_J, J-H, H-Ks,
M_Ks (Vega; mapped J -> F129, H -> F158, Ks -> F213 with the 2MASS Vega zero points), M_G and G-RP where given. F184 is a power-law
interpolation in wavelength between H and Ks, F146 between J and H, F087 and F106 between RP and J; F062 takes the G flux. Where the table
has no G (late L, T) the companion contributes nothing below F129 (it is negligible there).
Dust: blackbody of temperature 1000, 1500, 2000 K with fractional luminosity tau = L_dust / L_wd.
-> work/wd/inject_companion.csv (object x spectral type), work/wd/inject_disc.csv, work/wd/limits.csv (per object), inject_summary.json"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd, pickle, json, re
import wdmodel as wm
from wdexcess import *
from wdsyn import synth_fnu, planck_flam
st = pickle.load(open(W + "/excess_state.pkl", "rb")); objs = st["objs"]; C = st["C"]; T = pd.read_csv(W + "/wd_table_blind.csv").set_index("iwd")      # the blind table: no per-object excess statistics are read here
# ---- companion sequence
L = open(W + "/ext/mamajek_EEM_dwarf.txt").read().split("\n"); ver = [l for l in L if "Version" in l][0].strip("# ")
h = [i for i, l in enumerate(L) if l.startswith("#SpT")]; cols = L[h[0]].replace("#", "").split(); seq = []
def num(x):
    x = x.rstrip(":").strip()
    try: return float(x)
    except Exception: return np.nan
for l in L[h[0] + 1:h[1]]:
    p = l.split()
    if len(p) < len(cols) - 1 or not re.match(r"^[MLTY]\d", p[0]): continue
    r = dict(zip(cols, p)); seq.append(dict(spt=r["SpT"].replace("V", ""), teff=num(r["Teff"]), MG=num(r["M_G"]), G_RP=num(r["G-Rp"]), BP_RP=num(r["Bp-Rp"]), MJ=num(r["M_J"]), JH=num(r["J-H"]), HK=num(r["H-Ks"]), MK=num(r["M_Ks"])))
seq = pd.DataFrame(seq); seq = seq[np.isfinite(seq.MJ) & np.isfinite(seq.MK)].reset_index(drop=True)
seq["MH"] = np.where(np.isfinite(seq.JH), seq.MJ - seq.JH, seq.MK + seq.HK)
print("companion sequence:", ver, len(seq), "types", seq.spt.iloc[0], "to", seq.spt.iloc[-1])
lam = dict(G=wm.PIVOT["G"], RP=wm.PIVOT["RP"], BP=wm.PIVOT["BP"], J=wm.PIVOT["J2"], H=wm.PIVOT["H2"], K=wm.PIVOT["K2"])
def comp_fluxes(s, dist_pc):
    """companion flux (nJy) in Roman filters and Gaia bands at distance dist_pc"""
    dm = 5 * np.log10(dist_pc / 10.0); f = {}
    fJ = ab2njy(s.MJ + wm.V2AB["J2"] + dm); fH = ab2njy(s.MH + wm.V2AB["H2"] + dm); fK = ab2njy(s.MK + wm.V2AB["K2"] + dm)
    def interp(l, l1, f1, l2, f2): return float(np.exp(np.log(f1) + (np.log(l / l1) / np.log(l2 / l1)) * (np.log(f2) - np.log(f1))))
    f["f129"] = float(fJ); f["f158"] = float(fH); f["f213"] = float(fK); f["f184"] = interp(PIV["f184"], lam["H"], fH, lam["K"], fK); f["f146"] = interp(PIV["f146"], lam["J"], fJ, lam["H"], fH)
    g = {}
    if np.isfinite(s.MG):
        fG = float(ab2njy(s.MG + wm.V2AB["G"] + dm)); g["G"] = fG; f["f062"] = fG
        if np.isfinite(s.G_RP):
            fR = float(ab2njy(s.MG - s.G_RP + wm.V2AB["RP"] + dm)); g["RP"] = fR; f["f087"] = interp(PIV["f087"], lam["RP"], fR, lam["J"], fJ); f["f106"] = interp(PIV["f106"], lam["RP"], fR, lam["J"], fJ)
            if np.isfinite(s.BP_RP): g["BP"] = float(ab2njy(s.MG - s.G_RP + s.BP_RP + wm.V2AB["BP"] + dm))
    return f, g
def run(o, add, addg):
    flux = {f: v + add.get(f, 0.0) for f, v in o["flux"].items()}; err = o["err"]
    vis = {f: [(fv + add.get(f, 0.0), ev) for fv, ev in vv] for f, vv in o.get("visits", {}).items()}
    gaia = {b: (v[0] + addg.get(b, 0.0), v[1]) for b, v in o["gaia"].items()}
    P = predict_one(o["w"], flux, err, gaia, C["d0"], C["s0"], allow_fit=True); res, dp, dm_ = stats_one(P, flux, err, C, vis, o["progkey"])
    tier = dp["tier"]
    if P["mkind"] != "DA" and tier == 1: tier = 2
    return tier, dp, res, P
search = [i for i in objs if i in T.index and T.loc[i, "status"] == "searched"]      # every object the excess rules are applied to (primary, secondary and rule S2 additions); objects with the Gaia bright-neighbour flag (V7) are kept and marked
print("searched white dwarfs:", len(search), T.loc[search, "sample"].value_counts().to_dict())
# usage: 15_inject.py <k> <n>  (worker k of n: its share of the objects -> part files)   then   15_inject.py merge
MERGE = len(sys.argv) > 1 and sys.argv[1] == "merge"; os.makedirs(W + "/inject_parts", exist_ok=True)
if not MERGE:
    kk, nn = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1); search = sorted(search)[kk::nn]
    rows = []
    for i in search:
        o = objs[i]; w = o["w"]; d = w.get("rgeo", np.nan)
        if not np.isfinite(d) or d <= 0: d = 1000.0 / w["Plx"] if w["Plx"] > 0 else np.nan
        if not np.isfinite(d): continue
        base = run(o, {}, {})[0]
        for s in seq.itertuples():
            add, addg = comp_fluxes(s, d); tier, dp, res, P = run(o, add, addg)
            rows.append(dict(iwd=i, wd=w["WDJname"], dist_pc=d, spt=s.spt, tier=tier, f_i=dp["f_i"], single=dp["single"], base_tier=base, maxA=max(res["A"].values()) if res["A"] else np.nan,
                             frac_f158=add["f158"] / o["flux"]["f158"] if "f158" in o["flux"] else np.nan, frac_red=max(add[f] / o["flux"][f] for f in RED if f in o["flux"]) if any(f in o["flux"] for f in RED) else np.nan, T_fit=P["T_used"]))
    pd.DataFrame(rows).to_csv(W + "/inject_parts/companion_%d_%d.csv" % (kk, nn), index=False)
# ---- dust blackbody
SIG = 5.670374e-5; G = pd.read_csv(W + "/model_grid.csv"); da = G[(G.kind == "DA") & (G.logg == 8.0)].sort_values("teff"); bb = G[G.kind == "BB"].sort_values("teff")
def bol_ratio(T, kind):   # F_bol / F_nu(G)  [Hz]
    t = da if kind == "DA" else bb; return np.exp(np.interp(np.log(T), np.log(t.teff.values), np.log(SIG * t.teff.values ** 4 / 10 ** (-0.4 * (t.G.values + 48.6)))   # the tabulated model flux integrates to sigma T^4 (checked in 07_modelgrid.py), so F_bol = sigma T^4 at the surface
    ))
lamg = np.geomspace(3000, 60000, 3000)
dust = {Td: {f: synth_fnu(lamg, np.pi * planck_flam(lamg, Td), f.upper()) / (SIG * Td ** 4) for f in ALLF} for Td in (1000, 1500, 2000)}   # f_nu per unit bolometric flux [1/Hz]
taus = np.geomspace(1e-4, 1.0, 41); rows = []
if not MERGE:
    for i in search:
        o = objs[i]; w = o["w"]; P0 = predict_one(o["w"], o["flux"], o["err"], o["gaia"], C["d0"], C["s0"], allow_fit=True)
        if P0["pkind"] == "none": continue
        FG = P0.get("fit_scale", o["gaia"]["G"][0]) if P0["pkind"] == "fit" else o["gaia"]["G"][0]; Fbol = FG * 1e-32 * bol_ratio(P0["T_used"], "DA" if P0["mkind"] == "DA" else "BB")   # erg/s/cm2 (reddening ignored)
        for Td in dust:
            tmin = np.nan
            for tau in taus:
                add = {f: tau * Fbol * dust[Td][f] * 1e32 for f in ALLF}; tier = run(o, add, {})[0]
                if tier >= 1: tmin = tau; break
            rows.append(dict(iwd=i, wd=w["WDJname"], T_dust=Td, tau_min=tmin, T_wd=P0["T_used"]))
    pd.DataFrame(rows).to_csv(W + "/inject_parts/disc_%d_%d.csv" % (kk, nn), index=False); print("worker", kk, "of", nn, "done:", len(search), "objects"); sys.exit(0)
import glob
IC = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(W + "/inject_parts/companion_*.csv"))], ignore_index=True); IC.to_csv(W + "/inject_companion.csv", index=False)
ID = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(W + "/inject_parts/disc_*.csv"))], ignore_index=True); ID.to_csv(W + "/inject_disc.csv", index=False)
print("merged: objects with companion injections", IC.iwd.nunique(), "of", len(search), "searched; with dust injections", ID.iwd.nunique())
# ---- per-object limits
order = {s: k for k, s in enumerate(seq.spt)}; lim = []
for i, t in IC.groupby("iwd"):
    t = t.assign(k=t.spt.map(order)).sort_values("k"); det = t[t.tier >= 1]; late = t[t.spt.str[0].isin(list("LT")) | t.spt.isin(["M6", "M7", "M8", "M9", "M6.5", "M7.5", "M8.5", "M9.5"])]
    # latest type such that it and every earlier type back to M6 is recovered
    latest = None
    for r in late.itertuples():
        if r.tier >= 1: latest = r.spt
        else: break
    d = ID[ID.iwd == i].set_index("T_dust").tau_min if len(ID) else {}
    lim.append(dict(iwd=i, wd=t.wd.iloc[0], dist_pc=t.dist_pc.iloc[0], latest_spt=latest, latest_any=det.spt.iloc[-1] if len(det) else None, n_types_detected=len(det), tier_of_detection=int(det.tier.min()) if len(det) else 0,
                    tau_min_1000K=d.get(1000, np.nan), tau_min_1500K=d.get(1500, np.nan), tau_min_2000K=d.get(2000, np.nan), base_tier=int(t.base_tier.iloc[0])))
LIM = pd.DataFrame(lim).merge(T.reset_index()[["iwd", "sample", "G", "T_used", "mkind", "pkind", "filters", "progs", "n_ir", "n_anchor", "v7"]], on="iwd"); LIM.to_csv(W + "/limits.csv", index=False)
eff = IC.assign(det=IC.tier >= 1).groupby("spt").det.mean().reindex(seq.spt); eff1 = IC.assign(det=IC.tier == 1).groupby("spt").det.mean().reindex(seq.spt)
summ = dict(sequence_version=ver, n_objects=int(IC.iwd.nunique()), efficiency_any_tier={k: round(float(v), 3) for k, v in eff.items()}, efficiency_tier1={k: round(float(v), 3) for k, v in eff1.items()},
            latest_spt_counts=LIM.latest_spt.fillna("none").value_counts().to_dict(), disc_tau_median={str(k): float(v) for k, v in ID.groupby("T_dust").tau_min.median().items()} if len(ID) else {},
            disc_frac_detectable_at_tau_0p03={str(k): float((v <= 0.03).mean()) for k, v in ID.groupby("T_dust").tau_min} if len(ID) else {})
json.dump(summ, open(W + "/inject_summary.json", "w"), indent=1); print(json.dumps(summ, indent=1))
