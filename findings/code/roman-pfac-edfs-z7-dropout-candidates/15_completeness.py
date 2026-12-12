"""Completeness of the dropout selection as a function of magnitude and redshift, and the catalogue-stage factors.
C(m, z) = C_cat(m) x C_pix(m, z)
C_pix : injection at the aperture level.  Noise realisations are the companion blank positions ('~b') measured in the same coadds as the
        pass-2 sources (all filters).  For each blank, redshift and magnitude, model fluxes of a Lyman-break template (EAZY tweak_fsps
        template 7, UV slope about -2, Inoue+14 absorption) normalised to magnitude m in the first filter redward of the break (F106 for
        z < 7.6, F129 for 7.6 <= z < 9.5, F158 above; CHANGED 2026-12-12: always F158, the continuum magnitude) are added to the blank's stacked r = 0.2 and 0.4 arcsec sums (scaled by the
        encircled-energy fractions), and the stage-B rules B1-B5 (08_select.classify) plus the pass-1 rule (drop filter undetected) are applied.  C_pix = fraction passing in one of the
        searched classes.  Only blank positions measured in the drop filter and >= 2 redder filters are used (the area is defined the
        same way); blanks that fall on another source count as losses, as they would for a real source.
C_cat : measured on ordinary catalogue sources of the same field, as a function of the catalogue magnitude in the reference filter:
        (1) fraction with two red filters at S/N >= 5 each present in >= min(2, covering visits) visit catalogues, FWHM >= fwhm_min,
        r50 >= r50_min and catalogued in >= detfrac_min of the covering visits of the reference filter (stage-A conditions that do not
        involve the blue filters), among sources catalogued in the reference filter;
        (2) fraction of random positions with no S/N >= 5 catalogue source within 0.6 arcsec in the drop filter or a bluer one
        and with the drop filter covered on all four sides (05c_quadcov);
        (3) only where the Euclid match is required: fraction of ordinary sources of that magnitude with a Euclid counterpart.
usage: 15_completeness.py <prog> <stack tag> <classes, e.g. f087 or f087,f106,f129> <label> [euclid]
output: work/highz/sel/completeness_<label>.csv (z, mag, C, C_pix, C_cat), completeness_<label>_cat.csv, depth_<label>.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, json, importlib.util, numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, "code/highz"); import sedlib, cellwcs
spec = importlib.util.spec_from_file_location("sel", "code/highz/08_select.py"); sel = importlib.util.module_from_spec(spec); spec.loader.exec_module(sel)
qc = importlib.util.spec_from_file_location("qc", "code/highz/05c_quadcov.py"); qcm = importlib.util.module_from_spec(qc); qc.loader.exec_module(qcm)
prog, tag, classes, label = sys.argv[1], sys.argv[2], sys.argv[3].split(","), sys.argv[4]; EUC = len(sys.argv) > 5 and sys.argv[5] == "euclid"
RA = json.load(open("work/highz/RULES_stageA.json")); EE = json.load(open("work/highz/ee_fractions.json")); ORDER = sel.ORDER
rng = np.random.default_rng(15)
# ---------- depth and blank statistics
S = pd.read_parquet("work/highz/phot/%s_stack.parquet" % tag); B = S[S.cid.str.endswith("~b")]
have = [f for f in ORDER if (B.filt == f).any()]
dep = []
for f in have:
    b = B[B.filt == f]; sn = b.f2 / b.e2
    dep.append(dict(prog=prog, filt=f, n_blank=len(b), sigma_r02_nJy_median=round(float(b.e2.median()), 2), depth5_ee_corrected_mag=round(31.4 - 2.5 * np.log10(5 * b.e2.median() / EE[f][1]), 2),
                    blank_sn_robust_sd=round(float(1.4826 * np.median(np.abs(sn - sn.median()))), 2), blank_frac_sn_gt5=round(float((sn > 5).mean()), 4), nvis_median=float(b.nvis.median())))
pd.DataFrame(dep).to_csv("work/highz/sel/depth_%s.csv" % label, index=False); print(pd.DataFrame(dep).to_string(index=False))
# ---------- C_pix by injection
ZG = np.arange(6.0, 10.01, 0.25); MG = np.arange(22.5, 25.76, 0.25)
G = sedlib.galaxy_grid(["Roman_WFI." + f.upper() for f in have], ZG, with_qso=False)[:, 6, :]       # template 7 (index 6)
blanks = {}
for cid, g in B.groupby("cid"):
    ph = sel.phot_dict(g)                      # EE-corrected dict per filter
    if classes[0] in ph and sum(ORDER.index(f) > ORDER.index(classes[0]) for f in ph) >= 2: blanks[cid] = ph          # blank positions measured in the drop filter and >= 2 redder filters (the area definition)
print("blank positions with photometry:", len(blanks), "| with every filter:", sum(len(v) == len(have) for v in blanks.values()))
rows = []; base = 0
nb0 = len(blanks); passing = [cid for cid, ph in blanks.items() if sel.classify(ph, classes).get("status") == "pass"]
for cid in passing: blanks.pop(cid)          # a blank position that passes by itself sits on a source or a spike: counted as a loss (stays in the denominator)
print("blank positions passing B1-B5 without injection:", len(passing), "of", nb0, "(counted as losses)")
for iz, z in enumerate(ZG):
    refn = "f158"          # normalisation: continuum magnitude (F158 lies redward of the break for every z <= 10), the magnitude the luminosity function predicts
    for m in MG:
        scale = 10 ** (-0.4 * (m - 31.4)) / G[iz, have.index(refn)]; npass = 0
        for cid, ph in blanks.items():
            q = {}
            for f, d in ph.items():
                add = scale * G[iz, have.index(f)]; dd = dict(d); ee2, ee4 = EE[f][1], EE[f][2]
                dd["f"] = d["f"] + add; dd["fA"] = d["fA"] + add; dd["fB"] = d["fB"] + add; dd["f4"] = d["f4"] + add      # all in EE-corrected units
                q[f] = dd
            r = sel.classify(q, classes)
            # pass-1 rule of the two-pass photometry (08a_pass1.py): the drop filter itself must be undetected (S/N < 2 at r = 0.2, < 2.5 at r = 0.4 arcsec)
            dq = q.get(r.get("drop", ""), None)
            p1ok = dq is not None and dq["f"] / dq["e"] < sel.RU["sn_blue"] and not (np.isfinite(dq["f4"]) and dq["e4"] > 0 and dq["f4"] / dq["e4"] >= sel.RU["sn_blue4"])
            npass += (r.get("status") == "pass") and p1ok
        rows.append(dict(z=round(float(z), 2), mag=round(float(m), 2), C_pix=npass / max(nb0, 1)))
C = pd.DataFrame(rows)
# ---------- C_cat
M = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob("work/highz/master/%s_*.parquet" % prog))], ignore_index=True)
D0 = classes[0]; red = [f for f in ORDER if "ncov_" + f in M and ORDER.index(f) > ORDER.index(D0)]
M = M[M["ncov_" + D0] > 0]
sn = np.array([np.where(M["ndet_" + f] > 0, M["f2_" + f] / M["e2_" + f], 0) for f in red]); ib = sn.argmax(axis=0); ar = np.arange(len(M))
pick = lambda pre: np.array([M[pre + f].to_numpy("f8") for f in red])[ib, ar]
fref = pick("f2_") / np.array([EE[f][1] for f in red])[ib]; mag = 31.4 - 2.5 * np.log10(np.clip(fref, 1e-9, None))
rep = np.array([(sn[i] >= RA["sn_red"]) & (M["ndet_" + f] >= np.minimum(2, M["ncov_" + f])) for i, f in enumerate(red)]).sum(axis=0) >= 2
okc = rep & (pick("fwhm_") >= RA["fwhm_min"]) & (pick("r50_") >= RA["r50_min"]) & (pick("ndet_") >= RA["detfrac_min"] * pick("ncov_"))
cat = []
if EUC:
    E = pd.concat([pd.read_parquet(f, columns=["ra", "dec"]) for f in glob.glob("work/highz/ext/euclid/*.parquet")], ignore_index=True); cd = np.cos(np.radians(M.dec.median()))
    de = cKDTree(np.c_[E.ra * cd, E.dec]).query(np.c_[M.ra * cd, M.dec])[0] * 3600; eum = de < 0.3
for m in MG:
    k = (mag > m - 0.125) & (mag <= m + 0.125) & (sn.max(axis=0) >= 5)
    r = dict(mag=round(float(m), 2), n_sources=int(k.sum()), frac_stageA_red=round(float(okc[k].mean()), 4) if k.any() else np.nan)
    if EUC: r["frac_euclid_match"] = round(float(eum[k].mean()), 4) if k.any() else np.nan
    cat.append(r)
cat = pd.DataFrame(cat)
# random positions: neighbour veto and four-sided coverage of the drop filter (60 cells, 200 positions each)
cells = rng.choice(np.array(sorted(M.cell.unique())), size=min(60, M.cell.nunique()), replace=False); nok = 0; ntot = 0; ncovd = 0
blue = [f for f in ORDER if ORDER.index(f) <= ORDER.index(D0)]
for cell in cells:
    c = pd.read_parquet("work/highz/cat/%s/%s.parquet" % (prog, cell), columns=["x_centroid", "y_centroid", "visit", "filt", "aper02_flux", "aper02_flux_err"])
    c["visit"] = c.visit.astype(str); c["filt"] = c.filt.astype(str); c = c[np.isfinite(c.x_centroid)]; p = rng.uniform(100, 4900, (200, 2)); nq = np.zeros(200, int); nn = np.zeros(200, int)
    for (visit, filt), g in c.groupby(["visit", "filt"]):
        if filt not in blue or len(g) < 8: continue
        if filt == D0: nq += qcm.quadcov(g, p)
        b = g[g.aper02_flux >= 5 * g.aper02_flux_err]
        if len(b): nn += np.isfinite(cKDTree(b[["x_centroid", "y_centroid"]].to_numpy("f8")).query(p, distance_upper_bound=0.6 / 0.055)[0])
    ncovd += int((nq >= 1).sum()); nok += int(((nq >= 1) & (nn == 0)).sum()); ntot += 200
f_free = nok / max(ncovd, 1)
cat["frac_no_blue_neighbour"] = round(f_free, 4); cat["C_cat"] = cat.frac_stageA_red * f_free * (cat.frac_euclid_match if EUC else 1.0)
cat.loc[cat.mag > RA["mag_ref_max"] + 1e-6, "C_cat"] = 0.0          # bright limit of the search (catalogue magnitude of the reference filter)
cat.to_csv("work/highz/sel/completeness_%s_cat.csv" % label, index=False); print(cat.to_string(index=False))
print("random positions: drop filter covered on four sides %d of %d ; of these without blue neighbour within 0.6 arcsec: %.4f" % (ncovd, ntot, f_free))
C = C.merge(cat[["mag", "C_cat"]], on="mag"); C["C"] = (C.C_pix * C.C_cat).round(4); C.to_csv("work/highz/sel/completeness_%s.csv" % label, index=False)
print(C.pivot(index="z", columns="mag", values="C").round(2).iloc[:, ::2].to_string())
