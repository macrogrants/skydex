"""Small tables for the Skydex draft in skydex/lens/j1734p7318/, built from the search products in work/lens/.
usage: 13_draft_tables.py
Writes search_counts.csv, injection_efficiency.csv, known_recovery_cosmos.csv, survivors.csv, graded_1049.csv, graded_1084.csv,
j1734_model.txt and a copy of the rules file. Image positions and redshifts of the survivors are entered below as measured."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, shutil, importlib, warnings
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.filterwarnings("ignore")
mod = importlib.import_module("09_model")
OUT = "skydex/lens/j1734p7318"
CAP = {"1049": None, "1084": 25.3}     # priority of the 300th viewed real target (1084); all 281 flagged targets were viewed in 1049
FIELD = {"1049": "COSMOS (program 1049, F158+F062)", "1084": "deep field (program 1084, F158+F129/F106/F087)"}
os.makedirs(OUT, exist_ok=True)

# ---- counts per stage, real against controls
rows = []
for p in ("1049", "1084"):
    s = pd.read_parquet("work/lens/score_%s.parquet" % p)
    for samp in ("red", "blue"):
        t = s[s["sample"] == samp]
        for mode, nm in (("g_real", "real"), ("g_Q", "control Q: bluest residual turned 90 deg"), ("g_R", "control R: radial instead of tangential"),
                         ("g_X", "control X: red instead of blue")):
            v = t[mode].value_counts()
            rows.append(dict(field=FIELD[p], stage="machine", sample=samp, kind=nm, n=len(t), A=int(v.get("A", 0)), B=int(v.get("B", 0)), C="", N=int(v.get("N", 0)) + int(v.get("U", 0))))
    g = pd.read_csv("work/lens/view/%s/graded.csv" % p)
    kn = {"real": "real: machine A/B red targets", "blue": "control: machine A/B targets of the blue (non-deflector) sample",
          "rednull": "control: machine N red targets", "inj": "injected lenses that passed the machine stage", "known": "published lenses and candidates (any machine grade)"}
    for k in ("real", "blue", "rednull", "inj", "known"):
        t = g[g.kind == k]
        if len(t):
            v = t.final.value_counts()
            rows.append(dict(field=FIELD[p], stage="eye, blind (final grade)", sample="red" if k != "blue" else "blue", kind=kn[k], n=len(t),
                             A=int(v.get("A", 0)), B=int(v.get("B", 0)), C=int(v.get("C", 0)), N=int(v.get("N", 0))))
    g.drop(columns=[c for c in ("injfile",) if c in g]).to_csv("%s/graded_%s.csv" % (OUT, p), index=False)
pd.DataFrame(rows).to_csv(OUT + "/search_counts.csv", index=False)

# ---- injections
rows = []
for p in ("1049", "1084"):
    inj = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob("work/lens/inject_%s_?.parquet" % p))], ignore_index=True)
    ok = inj.grade.isin(["A", "B"]); cap = ok & (inj.pri >= CAP[p]) if CAP[p] else ok
    g = pd.read_csv("work/lens/view/%s/graded.csv" % p); gi = g[g.kind == "inj"].copy()
    k = inj.assign(k1=inj.thE.round(6), k2=inj.mag.round(6))[["k1", "k2", "pri"]]
    gi = gi.assign(k1=gi.thE.round(6), k2=gi.mag.round(6)).merge(k, on=["k1", "k2"], how="left")
    gi["viewcap"] = gi.pri >= CAP[p] if CAP[p] else True
    gi["ab"] = gi.final.isin(["A", "B"])
    bins = dict(all=(None, [0]), lensed_F158_mag=("mag", [21.5, 22.5, 23.5, 24.5, 25.5]), einstein_radius_arcsec=("thE", [0.4, 0.7, 1.0, 1.5, 2.0, 3.0]),
                source_colour_bluest_minus_F158=("col", [0, 0.6, 1.2, 1.8]))
    for bn, (col, edges) in bins.items():
        for lo, hi in ([(None, None)] if col is None else zip(edges[:-1], edges[1:])):
            m = np.ones(len(inj), bool) if col is None else ((inj[col] > lo) & (inj[col] <= hi)).values
            mv = np.ones(len(gi), bool) if col is None else ((gi[col] > lo) & (gi[col] <= hi)).values
            if not m.sum():
                continue
            v = gi[mv & gi.viewcap.values]
            fm, fc = ok[m].mean(), cap[m].mean(); fe = v.ab.mean() if len(v) else np.nan
            rows.append(dict(field=FIELD[p], bin=bn, lo=lo, hi=hi, n_injected=int(m.sum()), machine_AB=round(fm, 4), machine_AB_above_view_cap=round(fc, 4),
                             n_viewed_blind_above_cap=len(v), eye_AB_of_viewed=int(v.ab.sum()), end_to_end=round(fc * fe, 4) if len(v) else ""))
pd.DataFrame(rows).to_csv(OUT + "/injection_efficiency.csv", index=False)

# ---- known lenses in COSMOS
k = pd.read_csv("work/lens/known/known_1049_graded.csv"); k = k[k.in_area]
t = k.groupby(["src", "tier"]).agg(in_area=("name", "size"), with_stored_target=("has", "sum"), machine_AB=("mAB", "sum"), viewed_blind=("viewed", "sum"),
                                   eye_AB=("eAB", "sum"), eye_ABC=("eABC", "sum"), machine_and_eye_AB=("pipe", "sum")).reset_index()
t.to_csv(OUT + "/known_recovery_cosmos.csv", index=False)

# ---- survivors: positions of the images used in the model are (west, north) offsets in arcsec in the cutout frame
SURV = [
    dict(id="J1734+7318 (A1)", field="1084", cell="261p72x40y69", idx=13, ra=263.570746, dec=73.300260, grade_blind="A", machine="B", zl=0.775, zl_err=0.065,
         pos="1.41,0.75;-0.70,-0.69", q=0.90, pa=-62.9, colours="arc 0.57+-0.07, counter-image 0.50+-0.10, galaxy 1.30 (F087-F158)",
         note="thin arc 1.60 arcsec WNW and curved counter-image 0.98 arcsec SE; in four filters and both half-stacks; drafted"),
    dict(id="B1", field="1084", cell="261p72x38y67", idx=24, ra=264.025855, dec=73.153050, grade_blind="B", machine="A", zl=0.960, zl_err=0.111,
         pos="1.2,2.35;-1.39,-0.23", q=0.60, pa=-86.0, colours="arc+knot 0.43+-0.03, east image 0.13+-0.04, galaxy 1.14 (F087-F158)",
         note="thin arc 2.6 arcsec N, not perpendicular to the radius (about 40 deg off), compact image 1.4 arcsec E of a different colour; no counter-image; not drafted"),
    dict(id="B2", field="1084", cell="261p72x42y68", idx=11, ra=263.022871, dec=73.226240, grade_blind="B", machine="B", zl=1.034, zl_err=0.109,
         pos="0.54,-0.56;-1.50,0.18;1.64,0.91;-1.25,-0.45", q=0.70, pa=-61.4, colours="knots 0.56+-0.11, 0.86+-0.08, 0.11+-0.09, galaxy 1.50 (F087-F158)",
         note="four round compact knots with different colours; group of satellites favoured; not drafted"),
    dict(id="B3", field="1084", cell="261p72x41y64", idx=36, ra=263.333206, dec=72.978319, grade_blind="B", machine="B", zl=0.806, zl_err=0.070,
         pos="-0.95,-0.37;1.55,-1.16", q=0.80, pa=-58.4, colours="inner arc 0.83+-0.07, SW image 0.16+-0.03, galaxy 1.28 (F087-F158)",
         note="curved inner arc 1.0 arcsec ESE and two tangential galaxies at 1.9 and 2.8 arcsec, second nucleus 0.9 arcsec N, group light; colours differ; not drafted"),
    dict(id="B4", field="1084", cell="261p72x40y63", idx=19, ra=263.373326, dec=72.874020, grade_blind="B", machine="B", zl=1.492, zl_err=0.382,
         pos="-0.38,-0.45;1.72,-0.47", q=0.90, pa=46.1, colours="inner arc 0.33+-0.18, west knots 0.35+-0.05, galaxy 0.51 (F106-F158)",
         note="inner arc may be model residual or an arm; neighbours of the same colour within 3 arcsec; not drafted"),
    dict(id="COSMOS v0207", field="1049", cell="152p03x72y41", idx=57, ra=150.714762, dec=2.293333, grade_blind="B", machine="B", zl=1.09, zl_err=0.02,
         pos="", q=None, pa=None, colours="arc 0.48, galaxy 3.37 (F062-F158)",
         note="blue arc at 1.38 arcsec on a faint red ring of 1.7 arcsec; COSMOS2020 lists a source at the arc with z_phot 1.21, close to the galaxy's 1.08-1.11: arm or ring of the host favoured; not drafted"),
    dict(id="COSMOS v0244", field="1049", cell="149p03x28y43", idx=28, ra=150.478800, dec=2.404454, grade_blind="B", machine="B", zl=0.879, zl_err=0.03,
         pos="", q=None, pa=None, colours="arclet 0.89, galaxy 2.32 (F062-F158)",
         note="two red clumps, row of three blue knots and a tangential arclet 2.5 arcsec N (catalogued separately with z_phot 1.73); clumpy merger favoured; not drafted"),
]
rows = []; txt = []
for s in SURV:
    r = {k: s[k] for k in ("id", "field", "cell", "idx", "ra", "dec", "grade_blind", "machine", "zl", "zl_err", "colours")}
    if s["pos"]:
        pos = np.array([[float(v) for v in p.split(",")] for p in s["pos"].split(";")])
        f1 = mod.fit(pos, 1.0, 0.0); f2 = mod.fit(pos, s["q"], np.radians(s["pa"]))
        best = min(f1["rms"], f2["rms"])
        sg = {zs: mod.sigma_sis(f1["thE"], s["zl"], zs) for zs in (1.5, 2.0, 3.0) if zs > s["zl"] + 0.05}
        r.update(n_images=len(pos), thE_sis=round(f1["thE"], 3), rms_sis=round(f1["rms"], 3), thE_sie_light=round(f2["thE"], 3), rms_sie_light=round(f2["rms"], 3),
                 sigma_sis_zs2=round(sg.get(2.0, np.nan)), sigma_sis_zs3=round(sg.get(3.0, np.nan)),
                 consistent=bool(best <= 0.15 and sg.get(2.0, 999) <= 400))
        if s["id"].startswith("J1734"):
            from astropy.cosmology import Planck18 as cosmo
            txt.append("J1734+7318: images (west, north) arcsec = %s; light axis ratio %.2f, major axis %.1f deg from +x (west) towards north" % (s["pos"], s["q"], s["pa"]))
            txt.append("SIS: %s" % {a: (round(float(b), 3) if not isinstance(b, (bool, int)) else b) for a, b in f1.items()})
            txt.append("SIE with the light's axis ratio and angle: %s" % {a: (round(float(b), 3) if not isinstance(b, (bool, int)) else b) for a, b in f2.items()})
            for pa in (0, 30, 60, 90, 120, 150):
                f = mod.fit(pos, s["q"], np.radians(pa)); txt.append("  SIE q=%.2f, angle %3d deg: thE %.3f rms %.3f" % (s["q"], pa, f["thE"], f["rms"]))
            rng = np.random.default_rng(1); th = []
            for _ in range(200):
                f = mod.fit(pos + rng.normal(0, 0.08, pos.shape), 1.0, 0.0); th.append(f["thE"])
            txt.append("SIS Einstein radius with 0.08 arcsec Gaussian scatter added to both image positions (200 draws): %.3f +- %.3f" % (np.mean(th), np.std(th)))
            kpc = cosmo.kpc_proper_per_arcmin(s["zl"]).value / 60
            for zl in (s["zl"] - s["zl_err"], s["zl"], s["zl"] + s["zl_err"]):
                o = []
                for zs in (1.2, 1.5, 2.0, 3.0):
                    sg_ = mod.sigma_sis(f1["thE"], zl, zs)
                    RE = f1["thE"] * cosmo.kpc_proper_per_arcmin(zl).value / 60 * 3.0857e19
                    o.append("zs %.1f: sigma %3.0f km/s, M(<thE) %.1fe11 Msun" % (zs, sg_, np.pi * (sg_ * 1e3) ** 2 * RE / 6.674e-11 / 1.989e30 / 1e11))
                txt.append("zl %.3f: %s" % (zl, "; ".join(o)))
            txt.append("scale at zl %.3f: %.2f kpc per arcsec; thE %.2f arcsec = %.1f kpc" % (s["zl"], kpc, f1["thE"], f1["thE"] * kpc))
            txt.append("SIS flux ratio expected (outer/inner) = r_outer/r_inner = %.2f" % (np.hypot(*pos[0]) / np.hypot(*pos[1])))
    r["note"] = s["note"]; rows.append(r)
pd.DataFrame(rows).to_csv(OUT + "/survivors.csv", index=False)
open(OUT + "/j1734_model.txt", "w").write("\n".join(txt) + "\n")
shutil.copy("work/lens/RULES_2026-12-11.md", OUT + "/RULES_2026-12-11.md")
print("\n".join(txt)); print(pd.DataFrame(rows).drop(columns=["note", "colours"]).to_string())
print(pd.read_csv(OUT + "/injection_efficiency.csv").to_string()); print(t.to_string()); print(pd.read_csv(OUT + "/search_counts.csv").to_string())
