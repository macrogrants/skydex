"""Channel A steps 2-5: parent sample in the Roman footprint, AllWISE match, photospheric locus, excess statistic,
selection, and the three controls (negative tail N, displaced match C1, blend injection C2). Rules: cuts_A_2026-12-11.md.
usage: a05_excess.py build   (concatenate cells, footprint filter, write parent/wise parquet)
       a05_excess.py run     (everything else)"""
import sys, os, glob, json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, "code/dyson"); from a_lib import *
F0 = dict(w1=309.54, w2=171.787, w3=31.674, w4=8.363, k=666.7)
OFFS = [(3, 0), (-3, 0), (0, 3), (0, -3), (5, 0), (-5, 0), (0, 5), (0, -5)]   # arcmin (east, north)

def build():
    P = pd.read_csv(OUT + "/pointings.csv")
    G = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(OUT + "/gaia/cell_*.csv"))], ignore_index=True).drop_duplicates("source_id")
    print("Gaia rows (parallax_over_error>5) in query cells:", len(G))
    G["region"] = ""
    for reg in ("CLEAN", "ORION", "SMC"):
        n, ip, idet = Footprint(P[P.region == reg]).cover(G.ra.values, G.dec.values); m = (n > 0) & (G.region == "")
        G.loc[m, "region"] = reg; G.loc[m, "n_point"] = n[m]; print(reg, "in footprint:", m.sum())
    G = G[G.region != ""].copy()
    m13 = sep_arcsec(G.ra.values, G.dec.values, 250.423, 36.461) < 0.15 * 3600; print("removed within 0.15 deg of M13:", m13.sum()); G = G[~m13]
    G.to_parquet(OUT + "/parent.parquet"); print("parent sample:", G.region.value_counts().to_dict())
    W = pd.concat([pd.read_csv(f, dtype={"cc_flags": str, "ph_qual": str, "var_flg": str}) for f in sorted(glob.glob(OUT + "/wise/cell_*.csv"))], ignore_index=True).drop_duplicates("designation")
    W.to_parquet(OUT + "/allwise.parquet"); print("AllWISE rows:", len(W))

def wise_fluxes(W):
    """Jy fluxes and errors for W1..W4 from w?flux (DN) with a zero point fitted on S/N>20 rows; Ks from 2MASS association."""
    zp = {}
    for b in ("w1", "w2", "w3", "w4"):
        m = (W[b + "snr"] > 20) & (W[b + "flux"] > 0) & W[b + "mpro"].notna() & (W[b + "sat"] == 0)
        zp[b] = float(np.median(W.loc[m, b + "mpro"] + 2.5 * np.log10(W.loc[m, b + "flux"]))); s = F0[b] * 10 ** (-0.4 * zp[b])
        W["F" + b[1]] = W[b + "flux"] * s; W["e" + b[1]] = W[b + "sigflux"] * s
    W["Fk"] = F0["k"] * 10 ** (-0.4 * W.k_m_2mass); W["ek"] = W.Fk * 0.921 * W.k_msig_2mass
    return zp

def match(ra, dec, W, tree, rad):
    d, i = tree.query(unit(ra, dec), distance_upper_bound=chord(rad / 3600.0)); ok = np.isfinite(d)
    return ok, np.where(ok, i, 0), np.degrees(2 * np.arcsin(np.clip(d, 0, 2) / 2)) * 3600

def running_locus(x, y, lo=-0.2, hi=5.0, step=0.1, nmin=40):
    """median of y in bins of x, bins widened until nmin; returns bin centres and medians"""
    xs = []; ys = []; ns = []; a = lo
    while a < hi:
        b = a + step
        while b <= hi and ((x >= a) & (x < b)).sum() < nmin: b += step
        m = (x >= a) & (x < b)
        if m.sum() >= nmin: xs.append(np.median(x[m])); ys.append(np.median(y[m])); ns.append(int(m.sum()))
        a = b
    return np.array(xs), np.array(ys), np.array(ns)

class Locus:
    def __init__(self): self.t = {}
    def fit(self, key, cls, x, y):
        xs, ys, ns = running_locus(x, y); self.t[(key, cls)] = (xs, ys, ns)
    def __call__(self, key, giant, x):
        out = np.full(len(x), np.nan); ext = np.zeros(len(x), bool)
        for cls in (0, 1):
            m = giant == cls
            if (key, cls) not in self.t or len(self.t[(key, cls)][0]) == 0: continue
            xs, ys, ns = self.t[(key, cls)]; out[m] = np.interp(x[m], xs, ys); ext[m] = (x[m] < xs[0] - 0.1) | (x[m] > xs[-1] + 0.1)
        return out, ext
    def load(self, fn):
        t = pd.read_csv(fn)
        for (k, c), g in t.groupby(["colour", "giant"]): self.t[(k, int(c))] = (g.bp_rp.values, g.value.values, g.n.values)
        return self
    def dump(self, fn):
        rows = [dict(colour=k, giant=c, bp_rp=a, value=b, n=n) for (k, c), (xs, ys, ns) in self.t.items() for a, b, n in zip(xs, ys, ns)]; pd.DataFrame(rows).to_csv(fn, index=False)

def assemble(G, W, ok, iw, sep):
    """one row per Gaia star with a matched AllWISE row"""
    T = G[ok].reset_index(drop=True).copy(); w = W.iloc[iw[ok]].reset_index(drop=True)
    for c in w.columns:
        if c in ("ra", "dec"): T["w_" + c] = w[c].values
        else: T[c] = w[c].values
    T["sep"] = sep[ok]; return T

def stats(T, L, cal, widths=None):
    """adds photospheric predictions and Sigma for W3, W4 (W1 anchor) and K-anchored ratios. cal: dict of s_cal."""
    T["MG"] = T.phot_g_mean_mag + 5 * np.log10(T.parallax.clip(lower=1e-3) / 100.0)
    T["giant"] = ((T.bp_rp > 0.95) & (T.MG < 2.5 * T.bp_rp + 1.6)).astype(int)
    x = T.bp_rp.values; g = T.giant.values
    c13, e1 = L("w1w3", g, x); c34, e2 = L("w3w4", g, x); ck3, e3 = L("kw3", g, x); c12, _ = L("w1w2", g, x); ck1, _ = L("kw1", g, x)
    T["locus_ext"] = e1 | e2 | np.isnan(x)
    T["F3p"] = T.F1 * F0["w3"] / F0["w1"] * 10 ** (0.4 * c13); T["F4p"] = T.F3p * F0["w4"] / F0["w3"] * 10 ** (0.4 * c34)
    T["F3pk"] = T.Fk * F0["w3"] / F0["k"] * 10 ** (0.4 * ck3); T["F4pk"] = T.F3pk * F0["w4"] / F0["w3"] * 10 ** (0.4 * c34)
    for b in ("3", "4"):
        Fp = T["F" + b + "p"]; T["R" + b] = T["F" + b] / Fp; T["R" + b + "k"] = T["F" + b] / T["F" + b + "pk"]
        T["S" + b] = (T["F" + b] - Fp) / np.sqrt(T["e" + b] ** 2 + (cal[b] * Fp) ** 2 + (Fp * T.e1 / T.F1) ** 2)
        T["m" + b + "p"] = -2.5 * np.log10((Fp / F0["w" + b]).clip(lower=1e-12))
        if widths is not None:
            edges, wd = widths[b]; k = np.clip(np.digitize(T["m" + b + "p"].values, edges) - 1, 0, len(wd) - 1); T["S" + b + "raw"] = T["S" + b]; T["S" + b] = T["S" + b] / np.maximum(1.0, np.array(wd)[k])
    with np.errstate(all="ignore"):
        T["d12"] = -2.5 * np.log10(T.F1 / F0["w1"]) + 2.5 * np.log10(T.F2 / F0["w2"]) - c12; T["dk1"] = T.k_m_2mass + 2.5 * np.log10(T.F1 / F0["w1"]) - ck1
    return T

def quality(T):
    cc = T.cc_flags.fillna("XXXX").astype(str).str.pad(4, fillchar="X")
    T["q12"] = (cc.str[0] == "0") & (cc.str[1] == "0") & (T.w1mpro >= 8.0) & (T.w2mpro >= 7.0) & (T.ext_flg == 0)
    T["q3"] = T.q12 & (cc.str[2] == "0") & (T.w3rchi2 <= 3); T["q4"] = T.q12 & (cc.str[3] == "0") & (T.w4rchi2 <= 3)
    return T

def select(T):
    T["ex3"] = T.q3 & (T.S3 >= 5) & (T.R3 >= 1.3) & (T.R3k >= 1.3) & (T.F3 / T.e3 >= 5)
    T["ex4"] = T.q4 & (T.S4 >= 4) & (T.R4 >= 2.0) & (T.R4k >= 2.0) & (T.F4 / T.e4 >= 5)
    return T

def cutflow(T, tag):
    r = []
    a = T.q3; r.append((tag, "W3", "quality (cc, rchi2<=3, ext 0, W1>=8, W2>=7)", int(a.sum())))
    a = a & (T.F3 / T.e3 >= 5); r.append((tag, "W3", "+ S/N>=5", int(a.sum()))); a = a & (T.S3 >= 5); r.append((tag, "W3", "+ Sigma3>=5", int(a.sum())))
    a = a & (T.R3 >= 1.3); r.append((tag, "W3", "+ F3/F3p>=1.3 (W1 anchor)", int(a.sum()))); a = a & (T.R3k >= 1.3); r.append((tag, "W3", "+ F3/F3p>=1.3 (Ks anchor)", int(a.sum())))
    a = T.q4; r.append((tag, "W4", "quality", int(a.sum()))); a = a & (T.F4 / T.e4 >= 5); r.append((tag, "W4", "+ S/N>=5", int(a.sum()))); a = a & (T.S4 >= 4); r.append((tag, "W4", "+ Sigma4>=4", int(a.sum())))
    a = a & (T.R4 >= 2.0); r.append((tag, "W4", "+ F4/F4p>=2 (W1 anchor)", int(a.sum()))); a = a & (T.R4k >= 2.0); r.append((tag, "W4", "+ F4/F4p>=2 (Ks anchor)", int(a.sum())))
    r.append((tag, "any", "EXCESS-W3 or EXCESS-W4", int((T.ex3 | T.ex4).sum())))
    return r

def run():
    G = pd.read_parquet(OUT + "/parent.parquet"); W = pd.read_parquet(OUT + "/allwise.parquet"); zp = wise_fluxes(W); print("fitted instrumental zero points:", zp)
    # Gaia positions at 2010.5
    dt = 2010.5 - 2016.0; G["ra10"] = G.ra + G.pmra.fillna(0) * dt / 3.6e6 / np.cos(np.radians(G.dec)); G["dec10"] = G.dec + G.pmdec.fillna(0) * dt / 3.6e6
    tree = cKDTree(unit(W.ra.values, W.dec.values))
    # units check on a known pair: two points 1 arcsec apart in Dec must give 1.000
    print("separation unit check (1 arcsec pair):", round(float(sep_arcsec(10.0, 20.0, 10.0, 20.0 + 1 / 3600.0)), 4))
    ok, iw, sep = match(G.ra10.values, G.dec10.values, W, tree, 1.5); print("parent %d, with AllWISE within 1.5 arcsec: %d (median sep %.2f)" % (len(G), ok.sum(), np.median(sep[ok])))
    T = assemble(G, W, ok, iw, sep)
    # keep, per AllWISE source, the brightest parent star
    T = T.sort_values("phot_g_mean_mag").drop_duplicates("designation").reset_index(drop=True); print("after one star per AllWISE source:", len(T))
    T = quality(T); T["MG"] = T.phot_g_mean_mag + 5 * np.log10(T.parallax / 100.0); T["giant"] = ((T.bp_rp > 0.95) & (T.MG < 2.5 * T.bp_rp + 1.6)).astype(int)
    # ---- locus (main regions only) ----
    main = T.region == "CLEAN"; L = Locus(); m3 = main & T.q3 & (T.w3snr >= 15) & T.bp_rp.notna()
    cc = T.cc_flags.astype(str).str.pad(4, fillchar="X")
    m34 = main & (T.w4snr >= 15) & (T.w3snr >= 15) & (cc.str[2] == "0") & (cc.str[3] == "0") & (T.w3mpro >= 3.8) & (T.w4mpro >= -0.4) & (T.ext_flg == 0) & T.bp_rp.notna() & (T.w4rchi2 <= 3)
    mk = m3 & T.k_m_2mass.notna() & (T.k_msig_2mass < 0.05)
    for cls in (0, 1):
        s = m3 & (T.giant == cls); L.fit("w1w3", cls, T.bp_rp[s].values, (T.w1mpro - T.w3mpro)[s].values); L.fit("w1w2", cls, T.bp_rp[s].values, (T.w1mpro - T.w2mpro)[s].values)
        s = mk & (T.giant == cls); L.fit("kw3", cls, T.bp_rp[s].values, (T.k_m_2mass - T.w3mpro)[s].values); L.fit("kw1", cls, T.bp_rp[s].values, (T.k_m_2mass - T.w1mpro)[s].values)
        s = m34 & (T.giant == cls); L.fit("w3w4", cls, T.bp_rp[s].values, (T.w3mpro - T.w4mpro)[s].values)
        print("locus class %d: n(W3 S/N>=15)=%d, n(Ks)=%d, n(W3,W4 S/N>=15)=%d" % (cls, (m3 & (T.giant == cls)).sum(), (mk & (T.giant == cls)).sum(), (m34 & (T.giant == cls)).sum()))
    if ("w3w4", 0) not in L.t or len(L.t[("w3w4", 0)][0]) == 0:   # too few bright dwarfs: use the pooled (all classes) W3-W4 locus for dwarfs
        L.fit("w3w4", 0, T.bp_rp[m34].values, (T.w3mpro - T.w4mpro)[m34].values); print("W3-W4 locus for dwarfs taken from the pooled sample")
    L.dump(OUT + "/locus.csv")
    # ---- calibration scatter from the bulk ----
    T = stats(T, L, cal={"3": 0.0, "4": 0.0}); mad = lambda v: 1.4826 * np.median(np.abs(v - np.median(v)))
    s3 = main & T.q3 & (T.w3snr >= 30) & ~T.locus_ext; cal3 = float(mad(np.log(T.R3[s3])))
    s4 = m34 & (T.w4snr >= 30); r34 = (T.w3mpro - T.w4mpro)[s4].values - L("w3w4", T.giant[s4].values, T.bp_rp[s4].values)[0]; cal4 = float(np.hypot(mad(r34) * 0.921, cal3)) if s4.sum() >= 20 else float("nan")
    print("s_cal W3 = %.4f (n=%d); s_cal W4 = %.4f (n=%d; scatter of W3-W4 in quadrature with s_cal W3)" % (cal3, s3.sum(), cal4, s4.sum())); cal = {"3": cal3, "4": cal4}
    T = stats(T, L, cal)
    # ---- empirical width of Sigma in bins of predicted magnitude ----
    widths = {}; rows = []
    for b, q in (("3", "q3"), ("4", "q4")):
        edges = np.arange(4, 17.01, 1.0); wd = []
        for a in edges[:-1]:
            m = main & T[q] & ~T.locus_ext & (T["m" + b + "p"] >= a) & (T["m" + b + "p"] < a + 1) & np.isfinite(T["S" + b]); v = T.loc[m, "S" + b].values
            w = mad(v) if len(v) >= 30 else np.nan; wd.append(w); rows.append(dict(band="W" + b, mpred_lo=a, n=len(v), median_Sigma=np.median(v) if len(v) else np.nan, robust_width=w, frac_gt5=np.mean(v > 5) if len(v) else np.nan, frac_lt_m5=np.mean(v < -5) if len(v) else np.nan))
        wd = pd.Series(wd).ffill().bfill().fillna(1.0).values; widths[b] = (edges, wd)
    pd.DataFrame(rows).to_csv(OUT + "/sigma_widths.csv", index=False); print(pd.DataFrame(rows).round(3).to_string(index=False))
    T = stats(T, L, cal, widths); T = select(T)
    json.dump(dict(zp=zp, cal=cal, widths={b: [list(map(float, e)), list(map(float, w))] for b, (e, w) in widths.items()}), open(OUT + "/calib.json", "w"))
    T.to_parquet(OUT + "/matched.parquet")
    cf = []
    for reg in ("CLEAN", "ORION", "SMC"): cf += cutflow(T[T.region == reg], "real " + reg)
    # ---- control N: negative tail ----
    Tm = T[main]; neg = []
    for b, thr, rr, q in (("3", 5, 1.3, "q3"), ("4", 4, 2.0, "q4")):
        qq = Tm[q]; Fp = Tm["F" + b + "p"]; F = Tm["F" + b]; S = Tm["S" + b]
        neg.append(dict(band="W" + b, n_quality=int(qq.sum()), pos_Sigma=int((qq & (S >= thr)).sum()), neg_Sigma=int((qq & (S <= -thr)).sum()),
                        pos_Sigma_ratio=int((qq & (S >= thr) & (F / Fp >= rr)).sum()), neg_Sigma_ratio=int((qq & (S <= -thr) & (F / Fp <= 1 / rr)).sum()),
                        pos_Sigma_absdiff=int((qq & (S >= thr) & (F - Fp >= (rr - 1) * Fp)).sum()), neg_Sigma_absdiff=int((qq & (S <= -thr) & (Fp - F >= (rr - 1) * Fp)).sum()),
                        n_pred_detectable=int((qq & (Fp / Tm["e" + b] >= 5)).sum())))
    pd.DataFrame(neg).to_csv(OUT + "/control_negative_tail.csv", index=False); print(pd.DataFrame(neg).to_string(index=False))
    # ---- controls C1 (displaced match) and C2 (blend injection) ----
    Gm = G[G.region == "CLEAN"].reset_index(drop=True); c1 = []; c2 = []; c2b = []; c1w = []; own = Tm.reset_index(drop=True); c1rows = []; c2rows = []; c2brows = []
    for (de, dn) in OFFS:
        ra = Gm.ra10.values + de / 60.0 / np.cos(np.radians(Gm.dec10.values)); dec = Gm.dec10.values + dn / 60.0
        ok, iw, sep = match(ra, dec, W, tree, 1.5); C = assemble(Gm, W, ok, iw, sep); C = C.sort_values("phot_g_mean_mag").drop_duplicates("designation").reset_index(drop=True)
        C = select(stats(quality(C), L, cal, widths)); n = cutflow(C, "C1 offset %+d,%+d arcmin" % (de, dn)); cf += n; c1.append(int((C.ex3 | C.ex4).sum())); c1w.append(int(((C.q3 & (C.S3 >= 5) & (C.R3 >= 1.3) & (C.F3 / C.e3 >= 5)) | (C.q4 & (C.S4 >= 4) & (C.R4 >= 2.0) & (C.F4 / C.e4 >= 5))).sum())); k = C[C.ex3 | C.ex4].copy(); k["offset"] = "%+d,%+d" % (de, dn); c1rows.append(k)
        # C2: add fluxes of all AllWISE sources within 3 arcsec (C2, as first written) or 6 arcsec (C2b, amendment A5) of the displaced position
        ra = own.ra10.values + de / 60.0 / np.cos(np.radians(own.dec10.values)); dec = own.dec10.values + dn / 60.0
        for rad, store, rowsto, lab in ((3.0, c2, c2rows, "C2"), (6.0, c2b, c2brows, "C2b")):
            nb = tree.query_ball_point(unit(ra, dec), chord(rad / 3600.0)); has = np.array([len(x) > 0 for x in nb]); B = own[has].copy().reset_index(drop=True); idx = [x for x in nb if len(x)]
            for b in "1234":
                add = np.array([np.nansum(W["F" + b].values[i]) for i in idx]); var = np.array([np.nansum(W["e" + b].values[i] ** 2) for i in idx]); B["F" + b] = B["F" + b].fillna(0) + add; B["e" + b] = np.sqrt(B["e" + b].fillna(0) ** 2 + var)
            pre = (B.ex3 | B.ex4).values; B = select(stats(B, L, cal, widths)); new = (B.ex3 | B.ex4) & ~pre
            store.append(int(new.sum())); cf.append(("%s offset %+d,%+d arcmin" % (lab, de, dn), "any", "stars with a source within %.0f arcsec of displaced position" % rad, int(has.sum()))); cf.append(("%s offset %+d,%+d arcmin" % (lab, de, dn), "any", "new EXCESS after adding its fluxes", int(new.sum())))
            k = B[new].copy(); k["offset"] = "%+d,%+d" % (de, dn); rowsto.append(k)
    pd.DataFrame(cf, columns=["sample", "band", "cut", "n"]).to_csv(OUT + "/cutflow_A.csv", index=False)
    pd.concat(c1rows).to_csv(OUT + "/control_C1_selected.csv", index=False); pd.concat(c2rows).to_csv(OUT + "/control_C2_selected.csv", index=False); pd.concat(c2brows).to_csv(OUT + "/control_C2b_selected.csv", index=False)
    sel = T[T.ex3 | T.ex4].copy(); sel["cls"] = np.where(sel.ex3 & sel.ex4, "W3+W4", np.where(sel.ex3, "W3-only", "W4-only"))
    ev = lambda b: 1.0  # placeholder for empirical sigma of near-IR colours, filled below
    s12 = mad(Tm.d12[Tm.q3 & (Tm.w3snr >= 15) & np.isfinite(Tm.d12)]); sk1 = mad(Tm.dk1[Tm.q3 & (Tm.w3snr >= 15) & np.isfinite(Tm.dk1)])
    sel["dyson_like"] = (np.abs(sel.d12) < 3 * s12) & (np.abs(sel.dk1) < 3 * sk1) & (sel.ruwe < 1.4) & (sel.phot_variable_flag != "VARIABLE")
    sel.to_csv(OUT + "/excess_selected.csv", index=False)
    print("empirical sigma of W1-W2 residual %.3f, Ks-W1 residual %.3f" % (s12, sk1))
    print("REAL selected:", sel.groupby(["region", "cls"]).size().to_dict()); print("C1 selected per offset:", c1, "mean %.1f" % np.mean(c1)); print("C1 without the Ks-anchor cut per offset:", c1w, "mean %.1f" % np.mean(c1w)); print("C2 (3 arcsec) new per offset:", c2, "mean %.1f" % np.mean(c2)); print("C2b (6 arcsec) new per offset:", c2b, "mean %.1f" % np.mean(c2b))
    json.dump(dict(real=sel.groupby(["region", "cls"]).size().reset_index().values.tolist(), C1=c1, C1_noKs=c1w, C2_3arcsec=c2, C2b_6arcsec=c2b, offsets=OFFS), open(OUT + "/control_counts.json", "w"))
    print("cut flow written")
if __name__ == "__main__":
    {"build": build, "run": run}[sys.argv[1]]()
