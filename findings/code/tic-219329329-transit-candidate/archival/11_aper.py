"""D11 step 11: does the transit depth depend on the sector or on the aperture? TESSCut 15x15 cutouts of every sector are fetched
again (deleted after use) and reduced with three apertures on the target pixel (1 pixel, 3x3, 5x5) and two background estimates
(median of the faintest 30 per cent of pixels; faintest 10 per cent). For each: box depth on the fitted ephemeris, the aperture's
mean flux in e-/s, the background level, and the fraction of the 5x5 flux inside 3x3. The archive light curves (QLP SAP, TESS-SPOC
SAP) get the same box. A depth that changes with aperture or follows the background level points to dilution or a background
error; one that is the same in every aperture and still differs by sector does not. Usage: 11_aper.py <tic>"""
import sys, os, json, shutil, glob, numpy as np, warnings
warnings.filterwarnings("ignore")
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
from astroquery.mast import Tesscut
import lcm
from stars import STARS
tic = sys.argv[1]; C = STARS[tic]; F_ = json.load(open(f"fit_{tic}.json")); fp = F_.get("density_prior") or F_["density_free"]; P, T0, dur = fp["P_d"][0], fp["T0_btjd"][0], fp["T14_h"][0] / 24
c = SkyCoord(C["ra"], C["dec"], unit="deg"); lcm.BIN = 0.0; out = dict(tic=tic, P=P, T0=T0, T14_h=round(dur * 24, 2), sectors=[])
def depth(t, f):
    t2, y = lcm.detrend(t, f.astype(float)); k = np.abs(y - np.median(y)) < 8 * lcm.rsig(y); d, e, n = lcm.box(t2[k], y[k], P, T0, dur); return [round(1e3 * d, 2), round(1e3 * e, 2), n]
for src, sec in C["lcs"]:
    d_ = f"cube/tmp_{tic}_{sec}"; os.makedirs(d_, exist_ok=True); row = dict(sector=sec)
    try:
        man = Tesscut.download_cutouts(coordinates=c, size=15, sector=sec, path=d_); p = str(man["Local Path"][0])
        with fits.open(p) as h:
            D = h[1].data; w = WCS(h[2].header); t = np.array(D["TIME"], float); F = np.array(D["FLUX"], float); q = np.array(D["QUALITY"]); x0, y0 = [float(v) for v in w.all_world2pix(C["ra"], C["dec"], 0)]
        ok = (q == 0) & np.isfinite(t) & np.isfinite(F).all(axis=(1, 2)); t, F = t[ok], F[ok]; xi, yi = int(round(x0)), int(round(y0)); m = F.mean(0)
        row.update(cadence_min=round(float(np.median(np.diff(t))) * 1440, 1), target_pixel_offset=[round(x0 - xi, 2), round(y0 - yi, 2)])
        for bn, pc in (("bg30", 30), ("bg10", 10)):
            bg = np.median(F[:, m <= np.percentile(m, pc)], axis=1); fl = {}
            for r in (0, 1, 2):
                f = (F[:, yi - r:yi + r + 1, xi - r:xi + r + 1] - bg[:, None, None]).sum(axis=(1, 2)); fl[r] = float(np.median(f)); row[f"{bn}_r{r}"] = depth(t, f / np.median(f))
            row[f"{bn}_level_e_s_pix"] = round(float(np.median(bg)), 1); row[f"{bn}_flux_3x3_e_s"] = round(fl[1], 1); row[f"{bn}_frac_3x3_of_5x5"] = round(fl[1] / fl[2], 3); row[f"{bn}_bg_over_3x3_flux"] = round(9 * float(np.median(bg)) / fl[1], 3)
    except Exception as e: row["error"] = repr(e)[:200]
    finally: shutil.rmtree(d_, ignore_errors=True)
    for prov in ("QLP", "TESS-SPOC"):
        fn = f"lc/{tic}_{prov}_{sec}.npz"
        if os.path.exists(fn): z = np.load(fn); row[prov + "_SAP"] = depth(z["t"], z["f"])
    out["sectors"].append(row); print(row, flush=True)
for key in ("bg30_r0", "bg30_r1", "bg30_r2", "bg10_r1", "QLP_SAP"):
    v = np.array([s[key][:2] for s in out["sectors"] if key in s and s[key][0] == s[key][0] and s.get("cadence_min", 3.3) < 11]); 
    if len(v) > 1: wm = float(np.sum(v[:, 0] / v[:, 1] ** 2) / np.sum(1 / v[:, 1] ** 2)); out["summary_" + key] = dict(n=len(v), weighted_mean_ppt=round(wm, 2), chi2=round(float((((v[:, 0] - wm) / v[:, 1]) ** 2).sum()), 1), min_ppt=float(v[:, 0].min()), max_ppt=float(v[:, 0].max()))
json.dump(out, open(f"aper_{tic}.json", "w"), indent=1); print({k: v for k, v in out.items() if k.startswith("summary")})
