"""Channel B rules B1-B6: red-giant density maps of the NGC 300 field, randomised thresholds, control samples and
catalogue-level injections. Selection numbers are read from work/dwarfgal/n300/b0_params.json (fixed at step B0).
usage: b03_density.py [nrand]     outputs in work/dwarfgal/n300/: maps.npz, thresholds.json, overdensities.csv,
inj_b.csv, completeness_b.csv"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, json, numpy as np, pandas as pd
from scipy import ndimage as ndi
O = "work/dwarfgal/n300"; P = json.load(open(O + "/b0_params.json")); PX = 5.0; KERN = [12.0, 24.0, 48.0]; RA0, DE0 = 13.722702, -37.684212
SUF = ("_" + sys.argv[2]) if len(sys.argv) > 2 else ""      # optional run label and faint limit: b03_density.py <nrand> <label> <dm_faint>
if len(sys.argv) > 3: P["dm_faint"] = float(sys.argv[3])
def itp(x, y, ra0=RA0, dec0=DE0):
    xi, eta, a0, d0 = np.radians(x / 3600), np.radians(y / 3600), np.radians(ra0), np.radians(dec0)
    den = np.cos(d0) - eta * np.sin(d0); ra = a0 + np.arctan2(xi, den); dec = np.arctan2((np.sin(d0) + eta * np.cos(d0)) * np.cos(ra - a0), den); return np.degrees(ra) % 360, np.degrees(dec)
def select(M):
    """B1 point sources matched in F062; B2 red-giant box; also the two control samples"""
    star = (M.sep_062 < 0.1) & (M.is_extended_158 == False) & (M.conc > P["conc_lo"]) & (M.conc < P["conc_hi"]) & (M.fluxfrac_radius_50_158 < P["ffr50_max"])
    col = M.m062 - M.m158; inmag = (M.m158 > P["trgb"] + P["dm_bright"]) & (M.m158 < P["trgb"] + P["dm_faint"])
    ridge = np.interp(M.m158 - P["trgb"], P["ridge_dm"], P["ridge_col"]); rgb = star & inmag & (col > ridge - P["blue_w"]) & (col < ridge + P["red_w"])
    ctrl_star = star & inmag & ~((col > ridge - P["blue_w"]) & (col < ridge + P["red_w"]))
    ctrl_ext = (M.is_extended_158 == True) & inmag
    return rgb, ctrl_star, ctrl_ext
def grid(x, y, ext): return np.histogram2d(y, x, bins=[np.arange(ext[2], ext[3] + PX, PX), np.arange(ext[0], ext[1] + PX, PX)])[0]
RS = float(sys.argv[4]) if len(sys.argv) > 4 else 180.0      # Gaussian sigma (arcsec) of the data/profile ratio in the smooth model
def smooth_model(N, cov, rell, parts=False):
    """smooth background model of the red-giant density (per 5 arcsec pixel): mean profile in elliptical annuli of 0.5 arcmin,
    interpolated, times a Gaussian-smoothed (sigma RS, 180 arcsec by default) ratio of the data to that profile (coverage-normalised)"""
    edges = np.arange(0, np.nanmax(rell[cov > 0]) + 0.5, 0.5); idx = np.clip(np.digitize(rell, edges) - 1, 0, len(edges) - 2); ok = cov > 0
    cnt = np.bincount(idx[ok], weights=N[ok], minlength=len(edges) - 1); ar = np.bincount(idx[ok], minlength=len(edges) - 1); prof = cnt / np.maximum(ar, 1); good = ar > 50
    mid = 0.5 * (edges[:-1] + edges[1:]); m1 = np.interp(rell, mid[good], prof[good]) * ok
    s = RS / PX; den = np.maximum(ndi.gaussian_filter(m1, s, mode="constant"), 1e-6); ratio = ndi.gaussian_filter(N * ok, s, mode="constant") / den
    return (m1 * np.clip(ratio, 0.3, 3.0), m1, den) if parts else m1 * np.clip(ratio, 0.3, 3.0)
FLOOR = 0.0
def zmaps(N, cov, Bm):
    """z = (kernel-weighted counts - kernel-weighted model) / sqrt(Poisson variance of the kernel-weighted model)"""
    out = []
    for ks in KERN:
        s = ks / PX; c1 = ndi.gaussian_filter(cov, s, mode="constant"); S = ndi.gaussian_filter(N, s, mode="constant"); E = ndi.gaussian_filter(Bm, s, mode="constant")
        V = ndi.gaussian_filter(np.maximum(Bm, FLOOR) * (cov > 0), s / np.sqrt(2), mode="constant") / (4 * np.pi * s * s)      # sum of K^2 * model: K^2 is a Gaussian of sigma/sqrt2 times 1/(4 pi sigma^2)
        z = (S - E) / np.sqrt(np.maximum(V, 1e-9)); z[c1 < 0.9] = np.nan; out.append(z)
    return np.array(out)
def peaks(z, thr):
    """local maxima above thr[k] in any kernel -> list of (y, x, zmax, kbest)"""
    exc = np.nanmax(np.where(np.isfinite(z), z - np.array(thr)[:, None, None], -99), axis=0); lab, n = ndi.label(exc > 0); rows = []
    if n == 0: return rows
    for (y, x) in ndi.maximum_position(exc, lab, np.arange(1, n + 1)):
        zz = z[:, y, x]; k = int(np.nanargmax(zz - np.array(thr))); rows.append((y, x, float(zz[k]), k, [float(v) for v in zz]))
    return rows
if __name__ == "__main__":
    nrand = int(sys.argv[1]) if len(sys.argv) > 1 else 200; rng = np.random.default_rng(20261211)
    M = pd.read_parquet(O + "/merged.parquet"); rgb, cst, cex = select(M); print("point-source red giants in box:", int(rgb.sum()), "control stars:", int(cst.sum()), "extended:", int(cex.sum()))
    ext = [np.floor(M.x.min() / PX) * PX, np.ceil(M.x.max() / PX) * PX, np.floor(M.y.min() / PX) * PX, np.ceil(M.y.max() / PX) * PX]
    allN = grid(M.x.values, M.y.values, ext); cov = (ndi.gaussian_filter(allN, 3) > 0.02 * np.median(allN[allN > 0])).astype("f8"); cov = ndi.binary_erosion(ndi.binary_fill_holes(cov), iterations=4).astype("f8")
    N = grid(M.x[rgb].values, M.y[rgb].values, ext)
    # disc / halo classes (B5): ellipse of semi-major axis R25 with the catalogue axis ratio and position angle
    yy, xx = np.mgrid[0:N.shape[0], 0:N.shape[1]]; X = ext[0] + (xx + 0.5) * PX; Y = ext[2] + (yy + 0.5) * PX; pa = np.radians(P["pa_deg"])
    xm = -X * np.cos(pa) + Y * np.sin(pa); ym = X * np.sin(pa) + Y * np.cos(pa)     # ym along the major axis (PA from north through east; x = east offset is negative RA direction handled by tp sign)
    rell = np.hypot(ym, xm / P["axis_ratio"]) / 60.0; halo = rell > P["r25_arcmin"]
    # B3/B4 as amended 2026-12-12 (amendment 6): smooth model background and Poisson mock catalogues drawn from the model
    Bm, M1, DEN = smooth_model(N, cov, rell, parts=True); FLOOR = float(np.percentile(Bm[(cov > 0) & (Bm > 0)], 5)); print("variance floor: model density of %.4f stars per pixel (5th percentile)" % FLOOR); z = zmaps(N, cov, Bm); zraw = z; mx = []; mn = []
    for i in range(nrand):
        Nr = rng.poisson(Bm).astype("f8"); zr = zmaps(Nr, cov, smooth_model(Nr, cov, rell)); mx.append([np.nanmax(np.where(halo, zr[k], np.nan)) for k in range(3)]); mn.append([np.nanmin(np.where(halo, zr[k], np.nan)) for k in range(3)])
    mx = np.array(mx); thr = np.percentile(mx, 95, axis=0)
    print("95th percentile of max z over", nrand, "Poisson mocks of the smooth model (halo region), per kernel:", np.round(thr, 2), "; median:", np.round(np.median(mx, 0), 2), "; max:", np.round(mx.max(0), 2))
    print("real map, halo region: max z per kernel", np.round([np.nanmax(np.where(halo, z[k], np.nan)) for k in range(3)], 2), "; min z per kernel", np.round([np.nanmin(np.where(halo, z[k], np.nan)) for k in range(3)], 2), "; mock median min", np.round(np.median(mn, 0), 2))
    print("real map, halo region: rms of z per kernel", np.round([np.nanstd(z[k][halo & np.isfinite(z[k])]) for k in range(3)], 3), "(1.0 expected for a Poisson field around the model)")
    Nc = grid(M.x[cst].values, M.y[cst].values, ext); Ne = grid(M.x[cex].values, M.y[cex].values, ext); zc = zmaps(Nc, cov, smooth_model(Nc, cov, rell)); ze = zmaps(Ne, cov, smooth_model(Ne, cov, rell))
    np.savez_compressed(O + "/maps" + SUF + ".npz", N=N, cov=cov, z=z.astype("f4"), Bm=Bm.astype("f4"), zc=zc.astype("f4"), ze=ze.astype("f4"), ext=np.array(ext), rell=rell.astype("f4"), randmax=mx)
    rows = []
    for (y, x, zm, k, zz) in peaks(z, thr):
        ra, de = itp(ext[0] + (x + 0.5) * PX, ext[2] + (y + 0.5) * PX)
        rows.append(dict(ra=ra, dec=de, x=ext[0] + (x + 0.5) * PX, y=ext[2] + (y + 0.5) * PX, z=zm, kernel=KERN[k], z12=zz[0], z24=zz[1], z48=zz[2], zraw=float(zraw[k, y, x]), rell_arcmin=float(rell[y, x]), region="halo" if halo[y, x] else "disc",
                         p_global=float(np.mean(mx.max(1) >= zm - thr[k] + thr.max())) if False else float(np.mean((mx - thr).max(1) >= zm - thr[k])),
                         z_ctrl_star=float(np.nanmax(zc[:, max(0, y - 3):y + 4, max(0, x - 3):x + 4])), z_ctrl_ext=float(np.nanmax(ze[:, max(0, y - 3):y + 4, max(0, x - 3):x + 4]))))
    R = pd.DataFrame(rows).sort_values("z", ascending=False) if rows else pd.DataFrame()
    if len(R):      # flag overdensities whose aperture (1.5 kernel sigma) reaches the rule-A6 radius of a Gaia star
        import importlib; a05 = importlib.import_module("a05_candidates"); a01 = importlib.import_module("a01_hosts"); G = a05.load_gaia("N300"); gr = a05.star_radius(G.G.values); G = G[gr > 0]; gr = gr[gr > 0]; fl = []; gm = []
        for r in R.itertuples():
            d = a01.sep(r.ra, r.dec, G.ra.values, G.dec.values) * 3600; m = d < gr + 1.5 * r.kernel; fl.append(bool(m.any())); gm.append(float(G.G.values[m].min()) if m.any() else np.nan)
        R["near_star"] = fl; R["star_G"] = gm
    R.to_csv(O + "/overdensities" + SUF + ".csv", index=False)
    print("overdensities above threshold:", len(R), "halo:", int((R.region == "halo").sum()) if len(R) else 0); print(R.round(4).to_string(index=False) if len(R) else "")
    json.dump(dict(thr=[float(v) for v in thr], nrand=nrand, n_rgb=int(rgb.sum()), halo_area_deg2=float((halo & (cov > 0)).sum() * PX * PX / 3600 ** 2), disc_area_deg2=float((~halo & (cov > 0)).sum() * PX * PX / 3600 ** 2)), open(O + "/thresholds" + SUF + ".json", "w"))
    # B6 injections: stars drawn from the observed halo red giants (positions replaced by a Plummer profile)
    PC = P["pc_per_arcsec"]; inj = []; hy, hx = np.where(halo & (cov > 0) & np.isfinite(z[2]) & np.isfinite(z[0]))
    for rh_pc in (50, 100, 200, 400):
        for nstar in (8, 12, 16, 24, 36, 54, 80):
            for t in range(60):
                j = rng.integers(len(hy)); x0 = ext[0] + (hx[j] + 0.5) * PX; y0 = ext[2] + (hy[j] + 0.5) * PX; a = rh_pc / PC / 1.305   # Plummer scale from the half-light radius
                u = rng.uniform(0, 1, nstar); r = a / np.sqrt(u ** (-2 / 3) - 1); r = np.minimum(r, 8 * a); th = rng.uniform(0, 2 * np.pi, nstar)
                dN = grid(x0 + r * np.cos(th), y0 + r * np.sin(th), ext); Ni = N + dN; sl = (slice(max(0, hy[j] - 120), hy[j] + 121), slice(max(0, hx[j] - 120), hx[j] + 121))
                Bmi = Bm[sl] + M1[sl] * ndi.gaussian_filter(dN[sl], RS / PX, mode="constant") / DEN[sl]      # the injected stars also raise the smooth model (self-subtraction)
                zi = zmaps(Ni[sl], cov[sl], Bmi); cy, cx = hy[j] - sl[0].start, hx[j] - sl[1].start; rr = max(2, int(round(rh_pc / PC / PX)))
                sub = zi[:, max(0, cy - rr):cy + rr + 1, max(0, cx - rr):cx + rr + 1]; zmaxk = [float(np.nanmax(sub[k])) if np.isfinite(sub[k]).any() else np.nan for k in range(3)]
                pre = z[:, max(0, hy[j] - rr):hy[j] + rr + 1, max(0, hx[j] - rr):hx[j] + rr + 1]; already = bool(np.any(np.nanmax(pre.reshape(3, -1), axis=1) > thr))
                inj.append(dict(rh_pc=rh_pc, nstar=nstar, x=x0, y=y0, z12=zmaxk[0], z24=zmaxk[1], z48=zmaxk[2], already=already, rec=bool(np.any(np.array(zmaxk) > thr))))
    I = pd.DataFrame(inj); I.to_csv(O + "/inj_b" + SUF + ".csv", index=False); print("injections placed where the real map already exceeds the threshold (dropped from the completeness):", int(I.already.sum()), "of", len(I)); c = I[~I.already].groupby(["rh_pc", "nstar"]).rec.mean().unstack(); c.to_csv(O + "/completeness_b" + SUF + ".csv"); print(c.round(2).to_string())
