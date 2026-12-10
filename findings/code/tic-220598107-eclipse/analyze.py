"""Reproduce the TIC 220598107 single-eclipse finding from public TESS + Gaia data.

Steps: (1) SPOC S30 light curve of the bright TIC 220598108 shows a ~1.3% dip at BTJD 2138.20;
(2) TESSCut difference image is fit with the target PRF shifted to each Gaia DR3 star -> source = Gaia DR3
4835648428107203200 (TIC 220598107), target excluded; (3) pixel light curves (neighbour / far-side / sky);
(4) trapezoid fit; (5) periods excluded by all TESS coverage (SPOC S4, S30, S31 + QLP S97);
(6) TIC/Gaia parameters, QLP S30 cross-check, depth on the M dwarf, duration-implied period.
Writes results.json and plot_points.json next to this script.

Requires: numpy scipy astropy astroquery requests  (python3 analyze.py)
"""
import io, json, os, urllib.request
import numpy as np, requests
from astropy.io import fits
from astropy.coordinates import SkyCoord
from astropy.wcs import WCS
from astroquery.mast import Tesscut
from scipy.ndimage import shift as nshift
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
TGT = SkyCoord(58.82048843, -44.22160765, unit="deg")      # TIC 220598108 (G=13.45)
NB_ID = 4835648428107203200                                  # Gaia DR3 = TIC 220598107 (G=17.36)
TC0, HW = 2138.25, 0.08
MAST = "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HLSP/"
SPOC = {s: f"tess-spoc/s{s:04d}/target/0000/0002/2059/8108/hlsp_tess-spoc_tess_phot_0000000220598108-s{s:04d}_tess_v1_lc.fits" for s in (4, 30, 31)}
QLP97 = "qlp/s0097/0000/0002/2059/8108/hlsp_qlp_tess_ffi_s0097-0000000220598108_tess_v01_llc.fits"
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"

def fetch(uri):
    with urllib.request.urlopen(MAST + uri, timeout=300) as r:
        return fits.open(io.BytesIO(r.read()))

def spoc(sector):
    d = fetch(SPOC[sector])[1].data
    m = np.isfinite(d["TIME"]) & np.isfinite(d["PDCSAP_FLUX"]) & (d["QUALITY"] == 0)
    return d["TIME"][m], d["PDCSAP_FLUX"][m] / np.nanmedian(d["PDCSAP_FLUX"][m]), d, m

def gaia_neighbours(radius_deg=60 / 3600):
    q = (f"SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),"
         f"CIRCLE({TGT.ra.deg},{TGT.dec.deg},{radius_deg}))")
    r = requests.post(GAIA_TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), timeout=300)
    r.raise_for_status()
    rows = [l.split(",") for l in r.text.strip().splitlines()[1:]]
    return [(int(a), float(b), float(c), float(dd)) for a, b, c, dd in rows if dd]

def main():
    res = {}
    # (1) light curve event + centroid/background diagnostics (SPOC S30, target aperture)
    t, f, d, m = spoc(30)
    inw = np.abs(t - TC0) < HW; out = (np.abs(t - TC0) > 0.2) & (np.abs(t - TC0) < 1)
    flags = d["QUALITY"][np.abs(d["TIME"] - TC0) < 1.0]
    res["spoc_s30"] = dict(depth=float(np.median(f[out]) - np.median(f[inw])), n_in=int(inw.sum()),
                           nonzero_quality_flags_within_1d=int((flags != 0).sum()))
    for col in ("MOM_CENTR1", "MOM_CENTR2", "POS_CORR1", "POS_CORR2", "SAP_BKG"):
        a = d[col][m]; s = 1.4826 * np.nanmedian(np.abs(a[out] - np.nanmedian(a[out])))
        res["spoc_s30"][f"{col}_shift_sigma"] = float((np.nanmedian(a[inw]) - np.nanmedian(a[out])) / s * np.sqrt(inw.sum()))

    # (2) difference-image source fit
    h = Tesscut.get_cutouts(coordinates=TGT, size=15, sector=30)[0]
    cd = h[1].data; w = WCS(h[2].header); ct, fl, q = cd["TIME"], cd["FLUX"], cd["QUALITY"]
    g = np.isfinite(ct) & (q == 0) & np.all(np.isfinite(fl.reshape(len(ct), -1)), 1)
    ci = g & (np.abs(ct - TC0) < HW); co = g & (np.abs(ct - TC0) > 2.5 * HW) & (np.abs(ct - TC0) < 1.0)
    out_img = np.median(fl[co], 0); diff = out_img - np.median(fl[ci], 0)
    noise = 1.4826 * np.median(np.abs(fl[co] - out_img), 0) * np.sqrt(1 / ci.sum() + 1 / co.sum()) * 1.2533
    tx, ty = map(float, w.world_to_pixel(TGT)); prf = np.clip(out_img - np.median(out_img), 0, None)
    sl = (slice(round(ty) - 3, round(ty) + 4), slice(round(tx) - 3, round(tx) + 4))
    def fit(dx, dy):
        mod = nshift(prf, (dy, dx), order=3, mode="constant")[sl].ravel(); y, s = diff[sl].ravel(), noise[sl].ravel()
        A = np.vstack([mod, np.ones_like(mod)]).T / s[:, None]; c, *_ = np.linalg.lstsq(A, y / s, rcond=None)
        return float(np.sum((y / s - A @ c) ** 2)), float(c[0])
    best = min(fit(dx, dy)[0] for dx in np.arange(-1.5, 1.51, 0.1) for dy in np.arange(-1.5, 1.51, 0.1))
    cands = []
    for sid, ra, dec, gm in gaia_neighbours():
        sx, sy = map(float, w.world_to_pixel(SkyCoord(ra, dec, unit="deg"))); chi, amp = fit(sx - tx, sy - ty)
        cands.append(dict(gaia_dr3=sid, G=gm, sep_arcsec=float(SkyCoord(ra, dec, unit="deg").separation(TGT).arcsec),
                          chi2=chi, dchi2=chi - best, dip_amp_rel_target=amp))
    cands.sort(key=lambda c: c["chi2"]); res["diff_image_fit"] = dict(free_best_chi2=best, dof=47, candidates=cands[:6])

    # (3) pixel light curves (neighbour pixel / far-side pixel / sky corners)
    nb = next(c for c in cands if c["gaia_dr3"] == NB_ID)
    nbra, nbde = [(ra, dec) for sid, ra, dec, _ in gaia_neighbours() if sid == NB_ID][0]
    nx, ny = map(float, w.world_to_pixel(SkyCoord(nbra, nbde, unit="deg")))
    pix = {"neighbour_pixel": fl[:, round(ny), round(nx)], "far_side_pixel": fl[:, round(ty + 1.5), round(tx - 1.5)],
           "sky_corners": fl[:, 1, 1] + fl[:, 13, 13] + fl[:, 1, 13] + fl[:, 13, 1]}
    win = g & (np.abs(ct - TC0) < 0.8); res["pixel_dips"] = {}
    plot = {}
    for k, v in pix.items():
        base = np.median(v[co]); res["pixel_dips"][k] = float(1 - np.median(v[ci]) / base)
        plot[k] = [[round(float((a - 2138.199) * 24), 3), round(float((b / base - 1) * 100), 3)] for a, b in zip(ct[win], v[win])]
    plot["target_aperture_spoc"] = [[round(float((a - 2138.199) * 24), 3), round(float((b - 1) * 100), 3)]
                                    for a, b in zip(t[np.abs(t - TC0) < 0.8], f[np.abs(t - TC0) < 0.8])]

    # (4) trapezoid fit (SPOC S30, target aperture)
    ww = np.abs(t - TC0) < 1.2; tt, ff = t[ww], f[ww]
    def trap(p, x):
        tc, dep, T14, T23, c0, c1 = p; T23 = min(abs(T23), abs(T14)); dx = np.abs(x - tc); y = np.full_like(x, dep)
        ing = (dx > T23 / 2) & (dx < T14 / 2); y[ing] = dep * (T14 / 2 - dx[ing]) / max((T14 - T23) / 2, 1e-4); y[dx >= T14 / 2] = 0
        return (c0 + c1 * (x - tc)) * (1 - y)
    r = least_squares(lambda p: trap(p, tt) - ff, [2138.22, 0.009, 0.35, 0.1, 1, 0],
                      bounds=([2138.0, 0, 0.05, 0, 0.9, -1], [2138.5, 0.05, 0.8, 0.8, 1.1, 1]))
    cov = np.linalg.pinv(r.jac.T @ r.jac) * np.sum(r.fun ** 2) / (len(ff) - 6); e = np.sqrt(np.diag(cov))
    res["trapezoid"] = {k: [float(v), float(s)] for k, v, s in zip(["tc_btjd", "depth_target_ap", "T14_d", "T23_d"], r.x, e)}

    # (5) period exclusion from all TESS coverage
    segs = [spoc(s)[0] for s in (4, 30, 31)]
    q97 = fetch(QLP97)[1].data; m97 = np.isfinite(q97["TIME"]) & np.isfinite(q97["DET_FLUX"]) & (q97["QUALITY"] == 0)
    segs.append(q97["TIME"][m97]); T = np.sort(np.concatenate(segs)); tc, T14 = r.x[0], r.x[2]
    def observed(tm):
        gr = np.linspace(tm - T14 / 4, tm + T14 / 4, 11); i = np.searchsorted(T, gr)
        dmin = np.minimum(np.abs(T[np.clip(i, 0, len(T) - 1)] - gr), np.abs(T[np.clip(i - 1, 0, len(T) - 1)] - gr))
        return np.mean(dmin < 0.025) >= 0.6
    P = np.exp(np.linspace(np.log(0.5), np.log(3000), 200000)); ok = np.zeros(len(P), bool)
    for i, p in enumerate(P):
        n = np.arange(np.ceil((T.min() - tc) / p), np.floor((T.max() - tc) / p) + 1); n = n[n != 0]
        ok[i] = not any(observed(tc + k * p) for k in n)
    edges = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
    res["period_allowed_ranges_d"] = [[round(float(P[a]), 2), round(float(P[b - 1]), 2)] for a, b in zip(edges[::2], edges[1::2])]
    res["period_min_allowed_d"] = round(float(P[ok].min()), 2)
    for lo, hi in ((P[ok].min(), 92.0), (92.0, 1000.0)):         # share of each period range still allowed (uniform in log P)
        sel = (P >= lo) & (P < hi); res[f"allowed_fraction_{lo:.1f}_to_{hi:.0f}_d"] = round(float(ok[sel].mean()), 3)

    # (6) the two stars, QLP cross-check, depth on the M dwarf, duration-implied period
    import time
    from astroquery.mast import Catalogs
    tic = {}
    for tid in (220598107, 220598108):
        for k in range(5):                                        # MAST catalogue queries fail transiently
            try: row = Catalogs.query_object(f"TIC {tid}", radius=0.001, catalog="TIC")[0]; break
            except Exception:
                if k == 4: raise
                time.sleep(20 * (k + 1))
        tic[tid] = {c: (float(row[c]) if row[c] is not None and np.isfinite(float(row[c])) else None) for c in ("Tmag", "Teff", "rad", "mass")}
    res["tic"] = {str(k): v for k, v in tic.items()}
    q = f"SELECT phot_g_mean_mag, bp_rp, parallax, parallax_error, ruwe FROM gaiadr3.gaia_source WHERE source_id={NB_ID}"
    gg = requests.post(GAIA_TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), timeout=300).text.strip().splitlines()
    gnb = dict(zip(gg[0].split(","), map(float, gg[1].split(","))))
    gnb["dist_pc"] = 1000 / gnb["parallax"]; gnb["M_G"] = gnb["phot_g_mean_mag"] + 5 * np.log10(gnb["parallax"] / 100)
    res["gaia_dr3_neighbour"] = gnb
    q30 = fetch("qlp/s0030/0000/0002/2059/8108/hlsp_qlp_tess_ffi_s0030-0000000220598108_tess_v01_llc.fits")[1].data
    res["qlp_s30_depth"] = {}
    for qcol in ("SAP_FLUX", "KSPSAP_FLUX"):          # QLP raw and spline-detrended flux (the spline can absorb part of a 6.5-h dip)
        mq = np.isfinite(q30["TIME"]) & np.isfinite(q30[qcol]) & (q30["QUALITY"] == 0); tq, fq = q30["TIME"][mq], q30[qcol][mq]
        iq = np.abs(tq - tc) < 0.25 * T14; oq = (np.abs(tq - tc) > T14) & (np.abs(tq - tc) < 1.0)
        res["qlp_s30_depth"][qcol] = float(1 - np.mean(fq[iq]) / np.median(fq[oq]))
    ratio = 10 ** (-0.4 * (tic[220598107]["Tmag"] - tic[220598108]["Tmag"]))
    res["depth_on_m_dwarf"] = dict(tess_flux_ratio=ratio, from_diff_image_amp=nb["dip_amp_rel_target"] / ratio,
                                   from_trapezoid_depth=r.x[1] / ratio)
    R1 = tic[220598107]["rad"]; res["min_companion_radius_rsun_nongrazing"] = R1 * np.sqrt(0.25)
    # central eclipse, circular orbit, M_tot 0.8 Msun, R1+R2 0.8 Rsun: T14 = P/pi * (R1+R2)/a  -> solve for P
    from scipy.optimize import brentq
    a_rs = lambda Pd: 215.032 * (0.8 * (Pd / 365.25) ** 2) ** (1 / 3)
    res["duration_implied_period_d_central_circular"] = float(brentq(lambda Pd: Pd / np.pi * 0.8 / a_rs(Pd) - T14, 1, 5000))
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1, default=float)
    json.dump(plot, open(os.path.join(HERE, "plot_points.json"), "w"))
    print(json.dumps({k: v for k, v in res.items() if k != "period_allowed_ranges_d"}, indent=1))

if __name__ == "__main__":
    main()
