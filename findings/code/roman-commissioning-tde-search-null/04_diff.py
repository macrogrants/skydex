"""Epoch-to-epoch differential nuclear photometry of every sample object, with its controls.
usage: 04_diff.py <field> [--tag name]
1. good measurement: no never-use pixel inside the 0.3-arcsec aperture, registered detector-exposure, finite sky.
2. zero points: per detector-exposure and aperture radius, a quadratic surface in detector position fitted to the ratio of flux to the object's
   all-date median (objects brighter than AB 22.5 in the 0.4-arcsec aperture, ratio within 30%, 3-sigma clipping), two iterations; a single
   number when fewer than 60 such objects.  Coefficients and the scatter of the ratios are kept (expmeta_zp.csv).
   After the pair statistics: a cross-date floor c_sys per filter and date pair from the bright galaxies (see the code), added to sigma_D.
3. noise model per filter from the SAME-EPOCH scatter of the measurements of each object (residuals about the date mean, in bins of flux):
   var(single) = A^2 * skyrms^2 * npix + B * F + (C * F)^2   (A: correlated sky noise factor; B: source shot noise; C: flat-field/PSF floor)
   fitted jointly with non-negative coefficients (version 2; see the comment in the code for why version 1 was replaced)
4. for every object, filter and ordered pair of epochs (a earlier than b) with >= 2 good measurements in each:
   D = mean_b - mean_a at 0.3 arcsec (also 0.2, 0.4, 0.6), sigma_D from the model, z = D / sigma_D,
   gap = signed distance between the two sets (min of the higher set minus max of the lower set) in units of the single-measurement sigma,
   rng_a, rng_b = (max - min) within each epoch in units of sqrt(2) x single-measurement sigma, clean counts (no suspect pixel).
   Controls computed with the same code:
     scramble: set S = alternate measurements of a and of b (time order), set R = the others (a source that changed between the epochs is in both)
     split:    the two halves (alternate measurements) of ONE epoch with >= 4 good measurements (same-night difference; must be null)
     disp_d1, disp_d2: the real epoch comparison with all apertures displaced by 0.6 arcsec from the object (two positions); measures changes that are
               not point sources at the nucleus (diffraction spikes that turn with the roll angle, ghosts, neighbours)
   Bright-star mask and Gaia labels of 01b_gaia.py are attached to every row (masked, gaia_any, gaia_star).
Output: work/tde/<field>/pairs[_tag].parquet (kind = real / scramble / split), noise_model[_tag].json, expmeta_zp[_tag].csv, epochs[_tag].csv"""
import sys, argparse, tdelib as L
from tdelib import np, pd, os, json
ap = argparse.ArgumentParser(); ap.add_argument("field"); ap.add_argument("--tag", default=""); ap.add_argument("--model", default="", help="reuse the zero points/noise model of this tag (injection runs)")
a = ap.parse_args(); OUT = L.field_dir(a.field); sfx = "_" + a.tag if a.tag else ""; msfx = "_" + a.model if a.model else sfx
P = pd.read_parquet(OUT + "/phot%s.parquet" % sfx); S = pd.read_parquet(OUT + "/sample.parquet").set_index("oid")
P["filt"] = P.filt.astype(str); P["exp"] = P.exp.astype(str)
RAD = ["02", "03", "04", "06"]
P["good"] = (P.nbad03 == 0) & P.registered.fillna(False).astype(bool) & np.isfinite(P.sky) & np.isfinite(P.f03) & (P.nring > 100)
P["clean"] = P.good & (P.nsus03 == 0)
P["de"] = P.exp + "_" + P.det.astype(str)
# ---- zero points (version 3, 2026-12-12: a quadratic surface over each detector instead of one number per detector-exposure; see the
#      docstring.  Reason: the F062 calibration differs between dates by 7-10% and the difference varies across a detector by a few per cent.)
if a.model and a.model != a.tag:
    Z = pd.read_csv(OUT + "/expmeta_zp%s.csv" % ("_" + a.model if a.model != "base" else ""))
    for r in RAD: P["zp" + r] = L.zp_eval(P, Z, r)
else:
    BAS = L.zp_basis(P.x.values, P.y.values); groups = P.groupby("de").indices; coef = {}
    for r in RAD: P["zp" + r] = 1.0
    for it in range(2):
        for r in RAD:
            v = P["f" + r] / P["zp" + r]; ref = v.where(P.good).groupby([P.oid, P.filt]).transform("median")
            bright = P.good & (ref > 0) & ((P.f04 / P.zp04).where(P.good).groupby([P.oid, P.filt]).transform("median") > 10 ** ((31.4 - 22.5) / 2.5))
            ratio = (P["f" + r] / ref).where(bright); ratio = ratio.where((ratio > 0.7) & (ratio < 1.3)).values; zp = np.ones(len(P)); sd = np.full(len(P), np.nan); nn = np.zeros(len(P), int)
            for de, idx in groups.items():
                rr = ratio[idx]; ok = np.isfinite(rr); Bm = BAS[idx]
                if ok.sum() >= 60:
                    for _ in range(3):
                        c, *_ = np.linalg.lstsq(Bm[ok], rr[ok], rcond=None); res = rr - Bm @ c; sg = L.mad(res[ok]); ok = np.isfinite(rr) & (np.abs(res) < 3 * sg + 1e-9)
                elif ok.sum() >= 5: c = np.array([np.median(rr[ok]), 0, 0, 0, 0, 0.0])
                else: c = np.array([1, 0, 0, 0, 0, 0.0])
                zp[idx] = Bm @ c; coef[(de, r)] = c
                if ok.sum() >= 5: sd[idx] = L.mad((rr / zp[idx])[ok]); nn[idx] = ok.sum()
            P["zp" + r] = zp
            if it == 1 and r == "03": P["zpsd03"] = sd; P["zpn03"] = nn
    Z = P.groupby(["de", "filt"]).agg(**{k: (k, "first") for k in ["date", "epoch", "zpsd03", "zpn03"]}, **{"zp" + r: ("zp" + r, "median") for r in RAD}).reset_index()
    for r in RAD:
        for k in range(L.ZPN): Z["zp%s_c%d" % (r, k)] = [coef[(de, r)][k] for de in Z.de]
    Z.to_csv(OUT + "/expmeta_zp%s.csv" % sfx, index=False)
for r in RAD: P["c" + r] = P["f" + r] / P["zp" + r]
G = P[P.good].copy()
# epoch table
ep = G.groupby(["filt", "epoch"]).agg(date=("date", lambda v: str(v.astype(str).min())), mjd=("mjd", "mean"), n_de=("de", "nunique"), n_obj=("oid", "nunique")).reset_index(); ep.to_csv(OUT + "/epochs%s.csv" % sfx, index=False)
print(ep.to_string(index=False))
# ---- noise model from same-epoch pairs
G = G.sort_values(["oid", "filt", "epoch", "mjd", "de"]).reset_index(drop=True)
G["k"] = G.groupby(["oid", "filt", "epoch"]).cumcount(); G["n"] = G.groupby(["oid", "filt", "epoch"]).k.transform("size")
NM = {}
if a.model and a.model != a.tag: NM = json.load(open(OUT + "/noise_model%s.json" % ("_" + a.model if a.model != "base" else "")))
else:
    # version 2 (2026-12-12): all three terms fitted together to the binned variance, each bin weighted by 1 / variance (relative residuals).
    # Version 1 took A from the faintest quartile and fitted B, C to the remainder with weights 1/|remainder|; in fields whose faintest sample
    # objects already carry source shot noise (deep exposures, red reference filter) the remainder was ~0 in the faint bins, their weights
    # exploded, and B and C came out ~0 (c1020: bright objects had a scatter 2 to 9 times the model).
    from scipy.optimize import nnls
    for f, g in G[G.n >= 2].groupby("filt"):
        mu = g.groupby(["oid", "epoch"]).c03.transform("mean"); r = ((g.c03 - mu) * np.sqrt(g.n / (g.n - 1))).values      # unbiased single-measurement residual
        F = np.clip(mu.values, 0, None); sv = (g.skyrms ** 2 * g.npix03).values; ok = np.isfinite(r) & np.isfinite(sv) & (sv > 0); r, F, sv = r[ok], F[ok], sv[ok]
        edges = np.unique(np.percentile(F, np.r_[np.linspace(1, 90, 24), np.linspace(91, 99.9, 16)])); M = []; y = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            m = (F >= lo) & (F < hi)
            if m.sum() < 60: continue
            v = L.mad(r[m]) ** 2; M.append([np.median(sv[m]) / v, np.median(F[m]) / v, np.median(F[m]) ** 2 / v]); y.append(1.0)
        co, _ = nnls(np.array(M), np.array(y))
        NM[f] = dict(A2=float(co[0]), B=float(co[1]), C=float(np.sqrt(co[2])), n_resid=int(len(r)), version=2)
    json.dump(NM, open(OUT + "/noise_model%s.json" % sfx, "w"), indent=1)
print("noise model", NM)
def sig1(filt, F, skyrms, npix):
    m = NM[filt]; F = np.clip(F, 0, None); return np.sqrt(m["A2"] * skyrms ** 2 * npix + m["B"] * F + (m["C"] * F) ** 2)
G["s1"] = np.nan
for f in G.filt.unique():
    m = G.filt == f; Fm = G.c03.where(m).groupby([G.oid, G.epoch]).transform("mean")
    G.loc[m, "s1"] = sig1(f, Fm[m].values, G.skyrms[m].values, G.npix03[m].values)
# ---- pair statistics
def setstats(g, key):
    """per-set statistics for sets defined by column `key` within (oid, filt)"""
    return g.groupby(["oid", "filt", key]).agg(n=("c03", "size"), ncl=("clean", "sum"), m02=("c02", "mean"), m03=("c03", "mean"), m04=("c04", "mean"), m06=("c06", "mean"),
                                               lo=("c03", "min"), hi=("c03", "max"), s1=("s1", "mean"), mjd=("mjd", "mean"), npixset=("pixset", "nunique"),
                                               njump=("njump03", "sum"), mx=("mx", "mean"), my=("my", "mean")).reset_index()
def compare(A, B):
    j = A.merge(B, on=["oid", "filt"], suffixes=("_a", "_b"))
    j = j[(j.n_a >= 2) & (j.n_b >= 2)].copy()
    for r in RAD: j["D" + r] = j["m%s_b" % r] - j["m%s_a" % r]
    j["sD"] = np.sqrt(j.s1_a ** 2 / j.n_a + j.s1_b ** 2 / j.n_b); j["z"] = j.D03 / j.sD
    s = np.sqrt((j.s1_a ** 2 + j.s1_b ** 2) / 2)
    j["gap"] = np.where(j.D03 > 0, j.lo_b - j.hi_a, j.lo_a - j.hi_b) / s
    j["rng_a"] = (j.hi_a - j.lo_a) / (np.sqrt(2) * j.s1_a); j["rng_b"] = (j.hi_b - j.lo_b) / (np.sqrt(2) * j.s1_b)
    j["frac"] = j.D03 / np.where(j.D03 > 0, j.m03_a, j.m03_b)
    return j
out = []
E_ = sorted(G.epoch.unique())
st = setstats(G, "epoch")
for i, ea in enumerate(E_):
    for eb in E_[i + 1:]:
        j = compare(st[st.epoch == ea], st[st.epoch == eb]); j["kind"] = "real"; j["ea"] = ea; j["eb"] = eb; out.append(j)
        # scramble: alternate measurements of each epoch go to S and R
        g = G[G.epoch.isin([ea, eb])].copy(); g["half"] = g.k % 2
        hs = setstats(g, "half"); j = compare(hs[hs.half == 0], hs[hs.half == 1]); j["kind"] = "scramble"; j["ea"] = ea; j["eb"] = eb
        # keep only objects measured >= 2 times at BOTH epochs (as the real comparison requires)
        both = set(zip(out[-1].oid, out[-1].filt)); j = j[[k in both for k in zip(j.oid, j.filt)]]; out.append(j)
for ea in E_:
    g = G[(G.epoch == ea) & (G.n >= 4)].copy(); g["half"] = g.k % 2
    if len(g) == 0: continue
    hs = setstats(g, "half"); j = compare(hs[hs.half == 0], hs[hs.half == 1]); j["kind"] = "split"; j["ea"] = ea; j["eb"] = ea; out.append(j)
# displaced-aperture control: the real epoch comparison repeated 0.6 arcsec away from the object (two positions); zero points, sky and noise model as for the nucleus
for tag in ("d1", "d2"):
    if "f03_" + tag not in P.columns: continue
    Gd = P[P.good & (P["nbad03_" + tag] == 0)].copy(); Gd["clean"] = Gd.clean & (Gd["nsus03_" + tag] == 0)
    for r in RAD: Gd["c" + r] = Gd["f%s_%s" % (r, tag)] / Gd["zp" + r]
    Gd = Gd.sort_values(["oid", "filt", "epoch", "mjd", "de"]).reset_index(drop=True); Gd["s1"] = np.nan
    for f in Gd.filt.unique():
        m = Gd.filt == f; Fm = Gd.c03.where(m).groupby([Gd.oid, Gd.epoch]).transform("mean"); Gd.loc[m, "s1"] = sig1(f, Fm[m].values, Gd.skyrms[m].values, Gd.npix03[m].values)
    std = setstats(Gd, "epoch")
    for i, ea in enumerate(E_):
        for eb in E_[i + 1:]:
            j = compare(std[std.epoch == ea], std[std.epoch == eb]); j["kind"] = "disp_" + tag; j["ea"] = ea; j["eb"] = eb; out.append(j)
R = pd.concat(out, ignore_index=True)
for c in ("ext", "m04", "conc", "fwhm"): R[c] = S[c].reindex(R.oid).values
if os.path.exists(OUT + "/sample_gaia.parquet"):
    Gm = pd.read_parquet(OUT + "/sample_gaia.parquet").set_index("oid")
    for c in ("masked", "gaia_any", "gaia_star"): R[c] = Gm[c].reindex(R.oid).values
# ---- cross-date floor (version 3): what remains between DATES after the zero points, measured on bright galaxies assumed not to vary.
#      c_sys(filter, date pair) = sqrt( MAD-scatter(D/F)^2 - median(model sigma_D/F)^2 ) over the brightest 15% (in nuclear flux) of the extended,
#      unmasked objects; added in quadrature to sigma_D of the real and displaced comparisons (not of the scramble/split controls, which mix dates).
R["Fm"] = (R.m03_a + R.m03_b) / 2; R["sD_stat"] = R.sD
if a.model and a.model != a.tag: SYS = NM.get("sys", {})
else:
    SYS = {}; un = ~R.masked.fillna(False).astype(bool) if "masked" in R.columns else np.ones(len(R), bool)
    for (fl, ea, eb), q in R[(R.kind == "real") & (R.ext > 0.5) & un & (R.Fm > 0)].groupby(["filt", "ea", "eb"]):
        b = q[q.Fm >= q.Fm.quantile(0.85)]; tot = L.mad(b.D03 / b.Fm); stat = float(np.median(b.sD / b.Fm))
        SYS["%s:%d-%d" % (fl, ea, eb)] = dict(c_sys=float(np.sqrt(max(tot ** 2 - stat ** 2, 0.0))), total_scatter=float(tot), model_scatter=stat, n=int(len(b)), flux_min_nJy=float(b.Fm.min()))
    NM["sys"] = SYS; json.dump(NM, open(OUT + "/noise_model%s.json" % sfx, "w"), indent=1)
print("cross-date floor:", {k: round(v["c_sys"], 4) for k, v in SYS.items()})
cs = np.array([SYS.get("%s:%d-%d" % (fl, ea, eb), {}).get("c_sys", 0.0) if k != "scramble" and k != "split" else 0.0 for fl, ea, eb, k in zip(R.filt, R.ea, R.eb, R.kind)])
R["c_sys"] = cs; R["sD"] = np.sqrt(R.sD_stat ** 2 + (cs * R.Fm.clip(lower=0)) ** 2); R["z"] = R.D03 / R.sD
for c in R.columns:
    if R[c].dtype == np.float64: R[c] = R[c].astype(np.float32)
R.to_parquet(OUT + "/pairs%s.parquet" % sfx, index=False)
print("pairs:", R.groupby(["kind", "filt", "ea", "eb"]).size().to_string())
# summary of the null distributions
for kind in ("real", "scramble", "split", "disp_d1", "disp_d2"):
    q = R[(R.kind == kind) & ~R.masked] if "masked" in R.columns else R[R.kind == kind]
    if len(q): print("%-8s n %7d  z: median %+.3f  MAD-sigma %.3f  |z|>5: %d  |z|>8: %d" % (kind, len(q), q.z.median(), L.mad(q.z), int((q.z.abs() > 5).sum()), int((q.z.abs() > 8).sum())))
