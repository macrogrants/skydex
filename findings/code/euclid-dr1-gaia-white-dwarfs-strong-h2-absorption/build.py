"""Build the attached catalogues and plot points of the three Skydex entries from the published Euclid Oddities v1.2
tables and the 2026-12-20 controls. Usage: python build.py <euclid-oddities checkout> <control dir> <skydex checkout>"""
import json, math, sys
from pathlib import Path
import pandas as pd

EO, CT, SK = (Path(a) for a in sys.argv[1:4])
M2 = EO / "track-m-moving-faint" / "stage2"
A = "euclid-dr1-gaia-white-dwarfs-strong-h2-absorption"
B = "euclid-dr1-faint-infrared-faint-white-dwarf-candidates"
C = "euclid-dr1-racs-infrared-faint-radio-sources"
for i in (A, B, C):
    (SK / "findings" / "code" / i).mkdir(parents=True, exist_ok=True)
out = {}

# ---- A: the five Gaia white dwarfs
G = pd.read_csv(M2 / "gaia_strong_absorption.csv", dtype={"GaiaEDR3": str})
import csv as _csv, io as _io, requests as _rq
_q = ("SELECT source_id, parallax, parallax_error, ruwe FROM gaiadr4.gaia_source WHERE source_id IN (" + ",".join(G.GaiaEDR3) + ")")
_r = _rq.post("https://gea.esac.esa.int/tap-server/tap/sync", data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=_q), timeout=120)
DR4 = {d["source_id"]: d for d in _csv.DictReader(_io.StringIO(_r.text))}
assert len(DR4) == 5, _r.text[:200]
G["plx_dr4"] = G.GaiaEDR3.map(lambda s: float(DR4[s]["parallax"])); G["e_plx_dr4"] = G.GaiaEDR3.map(lambda s: float(DR4[s]["parallax_error"]))
G["ruwe_dr4"] = G.GaiaEDR3.map(lambda s: float(DR4[s]["ruwe"]))
G["d_dr4_pc"] = (1000 / G.plx_dr4).round(1)
CAL_TF = dict(Y=0.08, J=0.09, H=0.07)      # calibration of Euclid template-fit magnitudes (RESULTS_M2.md)
for b, z in CAL_TF.items():
    G[f"{b}_euclid_cal"] = (G[f"{b}_euclid_tf"] - z).round(3)
cols = ["GaiaEDR3", "WDJname", "ra_gaia_2016", "dec_gaia_2016", "right_ascension", "declination", "Gmag", "Plx", "plx_dr4",
        "e_plx_dr4", "ruwe_dr4", "d_dr4_pc", "d_best_model", "g_ls", "r_ls", "i_ls", "z_ls", "VIS_euclid_psf", "Y_euclid_cal", "J_euclid_cal",
        "H_euclid_cal", "e_Y_euclid_tf", "e_J_euclid_tf", "e_H_euclid_tf", "J_vhs_vega", "e_J_vhs", "comp_best", "teff_best", "chi2_best",
        "chi2_ordinary", "chi2_pureH", "chi2_pureHe", "z_y", "z_j", "z_h"]
G[cols].rename(columns={"right_ascension": "ra_euclid", "declination": "dec_euclid", "Plx": "plx_dr3"}).to_csv(
    SK / "findings/code" / A / "gaia_white_dwarfs.csv", index=False)
WL = dict(g=0.48, r=0.62, i=0.78, z=0.91, Y=1.08, J=1.37, H=1.77)
series = []
for _, r in G.sort_values("Gmag").iterrows():
    pts = [[WL[b], float(r[f"{b}_ls"])] for b in "griz"] + [[WL[b], float(r[f"{b}_euclid_cal"]), float(r[f"e_{b}_euclid_tf"])] for b in "YJH"]
    series.append(dict(label=f"Gaia DR3 {r.GaiaEDR3} (G = {r.Gmag:.2f})", points=pts))
out["A_series"] = series
out["A_table"] = G[["GaiaEDR3", "Gmag", "Plx", "plx_dr4", "e_plx_dr4", "d_dr4_pc", "d_best_model", "comp_best", "teff_best", "z_j", "z_h"]].to_dict("records")

# ---- B: 41 faint candidates (+ 22 clean isolated sources that fit no model, listed apart)
I = pd.read_csv(M2 / "interesting_candidates.csv", dtype={"object_id": str})
K = I[I.kept == True].copy()
WEAK = {12, 19, 21, 25, 33, 38, 43}       # RESULTS_M2.md: rest on the pure-hydrogen models
K["tier"] = K.row.map(lambda x: "weaker (pure hydrogen only)" if x in WEAK else "firm")
K["list"] = "candidate"
N = pd.read_csv(M2 / "fits_no_model.csv", dtype={"object_id": str})
N = N[N.group == "clean, clear near-infrared deficit, isolated"].copy()
N["list"] = "fits no model (not counted)"; N["tier"] = ""; N["class"] = "fits no model"
kc = ["list", "tier", "object_id", "right_ascension", "declination", "r", "pm", "class", "comp_best", "teff_best", "dchi2",
      "z_g", "z_r", "z_i", "z_z", "z_y", "z_j", "z_h", "simbad_10as"]
cat = pd.concat([K.reindex(columns=kc + ["d_best_model", "vtan_best_model"]), N.reindex(columns=kc)], ignore_index=True)
cat.to_csv(SK / "findings/code" / B / "catalog.csv", index=False)
out["B_counts"] = dict(kept=len(K), firm=int((K.tier == "firm").sum()), weaker=int((K.tier != "firm").sum()), nomodel=len(N),
                       r=[float(K.r.min()), float(K.r.max())], teff=[float(K.teff_best.min()), float(K.teff_best.max())],
                       d=[float(K.d_best_model.min()), float(K.d_best_model.max())], cls=K["class"].value_counts().to_dict(),
                       comp=K.comp_best.value_counts().to_dict())
lead = K.sort_values("dchi2", ascending=False).iloc[0]
out["B_lead"] = lead[["object_id", "right_ascension", "declination", "r", "comp_best", "teff_best", "dchi2", "d_best_model"]].to_dict()
out["B_series"] = [dict(label=lab, points=[[round(float(x.r), 2), round(float(x.z_h), 2)] for _, x in d.iterrows()])
                   for lab, d in (("firm (34)", K[K.tier == "firm"]), ("weaker, pure hydrogen only (7)", K[K.tier != "firm"]),
                                  ("fits no model, listed apart (22)", N))]

# ---- C: 227 radio sources, with the 2026-12-20 catalogue-neighbour control
R = pd.read_csv(EO / "track-r-radio-dark" / "candidates.csv")
R = R[R.removed.isna()].copy()
cones = [json.loads(l) for l in open(CT / "r_cones.jsonl")]
def nb(kind, name, lo, hi):
    c = next(x for x in cones if x["kind"] == kind and x["name"] == name)
    return sum(lo <= s < hi for s, *_ in c["seps"])
for k in ("source", "control"):
    R[f"euclid_lt1p5_{k}"] = [nb(k, n, 0, 1.5) for n in R.name]
    R[f"euclid_1p5to4_{k}"] = [nb(k, n, 1.5, 4.0) for n in R.name]
R.drop(columns=["removed"]).to_csv(SK / "findings/code" / C / "catalog.csv", index=False)
tab = {}
for cl in ("empty", "faint host"):
    d = R[R.cls == cl]
    tab[cl] = dict(n=len(d), src_lt=int((d.euclid_lt1p5_source > 0).sum()), ctl_lt=int((d.euclid_lt1p5_control > 0).sum()),
                   src_off=int(((d.euclid_1p5to4_source > 0) & (d.euclid_lt1p5_source == 0)).sum()),
                   ctl_off=int(((d.euclid_1p5to4_control > 0) & (d.euclid_lt1p5_control == 0)).sum()))
out["C_control"] = tab
out["C_counts"] = dict(n=len(R), empty=int((R.cls == "empty").sum()), host=int((R.cls == "faint host").sum()),
                       dev=int(R.dev.sum()), peak=[float(R.peak.min()), float(R.peak.max())], alpha_med=float(R.alpha.median()))
leadC = R[(R.cls == "empty") & (~R.dev)].sort_values("peak", ascending=False).iloc[0]
out["C_lead"] = leadC[["name", "ra", "dec", "peak", "alpha", "vis_lim", "h_lim", "known_as"]].to_dict()
out["C_series"] = [dict(label=f"{cl} ({int((R.cls == cl).sum())})", points=[[round(float(x.alpha), 2), round(float(x.peak), 1)]
                    for _, x in R[R.cls == cl].iterrows() if not math.isnan(x.alpha)]) for cl in ("empty", "faint host")]
json.dump(out, open(CT / "build_out.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if not k.endswith("series")}, indent=1, default=str))
