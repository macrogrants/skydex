"""Field B third epoch from pixels. The Legacy Surveys Tractor catalogue holds Gaia stars at their Gaia positions, so the
catalogue test of 22_euclid_third_epoch.py is not an independent positive control for Gaia stars. Here the position is a
Gaussian-windowed centroid measured on the DR10 DECam coadd (g, r, i, z inverse-variance sum; 0.262 arcsec pixels),
tied to the Roman frame with the other sources in a 63 arcsec cutout, for every object of third_epoch.csv:
Gaia stars above threshold (positive control, now independent of Gaia), S >= 5 compact galaxies (negative control) and
the S >= 5 stars without a Gaia motion. The coadd has no single date: its effective epoch is measured from the Gaia stars.
usage: 32_decam_pixel_epoch.py <name> [tag]   Output: work/pm/<name>/decam_pixel<tag>.csv, decam_pixel<tag>.txt
With a tag, the objects come from third_epoch<tag>.csv and the effective epoch is the one measured in the main run."""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
from astropy.io import fits
from astropy.wcs import WCS
from astropy.table import Table
name = sys.argv[1]; O = W + "/" + name; TAG = sys.argv[2] if len(sys.argv) > 2 else ""
T = pd.read_csv(O + "/third_epoch%s.csv" % TAG); P = pd.read_parquet(O + "/pm_all.parquet").drop_duplicates("fid").set_index("fid")
M = pd.read_parquet(O + "/roman_master.parquet", columns=["rid", "xi", "eta", "ra0", "dec0", "nexp", "ext"]); M = M[M.nexp >= 2]; ra0, dec0 = M.ra0.values[0], M.dec0.values[0]
S = 240


def wcentroid(img, x, y, sig=1.7, it=15):
    Y, X = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    for _ in range(it):
        w = np.exp(-0.5 * ((X - x) ** 2 + (Y - y) ** 2) / sig ** 2) * img; s = w.sum()
        if not np.isfinite(s) or s <= 0: return np.nan, np.nan
        nx = x + 2 * ((w * (X - x)).sum() / s); ny = y + 2 * ((w * (Y - y)).sum() / s)
        done = np.hypot(nx - x, ny - y) < 1e-3; x, y = nx, ny
        if done: break
    return x, y


rows = []
for n, t in T.iterrows():
    p = P.loc[t.fid]; ra, dec = t.ra, t.dec; cd = np.cos(np.radians(dec)); row = dict(fid=t.fid, grp=t.grp, pmx=t.pmx, pmy=t.pmy, g_pmra=t.g_pmra, g_pmdec=t.g_pmdec, m1=t.m1)
    try:
        t0 = time.time(); r = requests.get("https://www.legacysurvey.org/viewer/fits-cutout", params=dict(ra="%.6f" % ra, dec="%.6f" % dec, layer="ls-dr10", pixscale="0.262", bands="griz", size=S), headers=UA, timeout=300)
        log_query("ls_dr10_cutout", "legacysurvey viewer fits-cutout", "%.5f %.5f" % (ra, dec), r.status_code, len(r.content), time.time() - t0)
        with fits.open(io.BytesIO(r.content)) as hd: cube = hd[0].data.astype(float); w = WCS(hd[0].header).celestial
        sig = np.array([mad_sigma(q[np.isfinite(q)]) for q in cube]); ok = np.isfinite(sig) & (sig > 0)
        img = (cube[ok] / sig[ok][:, None, None] ** 2).sum(0) / (1 / sig[ok] ** 2).sum(); img = np.nan_to_num(img - np.nanmedian(img)); noise = mad_sigma(img)
        b = 0.262 * S / 2 / 3600
        k = Table.read(io.BytesIO(requests.get("https://www.legacysurvey.org/viewer/ls-dr10/cat.fits", params=dict(ralo="%.6f" % (ra - b / cd), rahi="%.6f" % (ra + b / cd), declo="%.6f" % (dec - b), dechi="%.6f" % (dec + b)), headers=UA, timeout=120).content)).to_pandas()
        kx, ky = tan_project(k.ra.values, k.dec.values, ra0, dec0); tx, ty = p.rx, p.ry
        m = M[(np.abs(M.xi - tx) < 45) & (np.abs(M.eta - ty) < 45)]; d, i = cKDTree(np.c_[m.xi, m.eta]).query(np.c_[kx, ky], distance_upper_bound=0.4)
        res = []
        for j in np.where(np.isfinite(d))[0]:
            sep = np.hypot(m.xi.values[i[j]] - tx, m.eta.values[i[j]] - ty)
            if sep < 2.0: continue
            x0, y0 = w.all_world2pix(k.ra.values[j], k.dec.values[j], 0); cx, cy = wcentroid(img, float(x0), float(y0))
            if not np.isfinite(cx) or np.hypot(cx - x0, cy - y0) > 2 or not (3 < cx < S - 4 and 3 < cy < S - 4): continue
            if img[int(round(cy)), int(round(cx))] < 8 * noise: continue
            cra, cdec = w.all_pix2world(cx, cy, 0); ex, ey = tan_project(float(cra), float(cdec), ra0, dec0); res.append((ex - m.xi.values[i[j]], ey - m.eta.values[i[j]]))
        res = np.array(res); ox, oy = np.median(res, axis=0); oe = 1.2533 * np.sqrt(0.5 * (mad_sigma(res[:, 0]) ** 2 + mad_sigma(res[:, 1]) ** 2)) / np.sqrt(len(res))
        # target: start from the middle of the Roman position and the position predicted for 2016.4, so neither hypothesis is favoured
        sx = tx - 0.5 * t.pmx * 10.4 / 1e3; sy = ty - 0.5 * t.pmy * 10.4 / 1e3; sra, sdec = tan_deproject(sx, sy, ra0, dec0)
        x0, y0 = w.all_world2pix(sra, sdec, 0); cx, cy = wcentroid(img, float(x0), float(y0)); cra, cdec = w.all_pix2world(cx, cy, 0); ex, ey = tan_project(float(cra), float(cdec), ra0, dec0)
        peak = img[int(round(cy)), int(round(cx))] / noise if np.isfinite(cx) else np.nan
        own = k.iloc[np.argmin(np.hypot(kx - ex, ky - ey))]
        row.update(dx=ex - ox - tx, dy=ey - oy - ty, tie_n=len(res), tie_err=oe, tie_ox=ox, tie_oy=oy, tie_sc=np.sqrt(0.5 * (mad_sigma(res[:, 0]) ** 2 + mad_sigma(res[:, 1]) ** 2)), peak_sn=peak,
                   ref_cat=(own.ref_cat.decode() if isinstance(own.ref_cat, bytes) else str(own.ref_cat)).strip(), ls_type=(own.type.decode() if isinstance(own.type, bytes) else str(own.type)).strip(), mjd_min=own.mjd_min, mjd_max=own.mjd_max,
                   n_dr10_3as=int((np.hypot(kx - tx, ky - ty) < 3).sum()))
    except Exception as e: row.update(err=str(e)[:80])
    rows.append(row); print(n, t.grp, {a: (round(float(b), 3) if isinstance(b, (float, np.floating)) else b) for a, b in row.items() if a in ("dx", "dy", "tie_n", "peak_sn", "ref_cat", "err")}, flush=True)
R = pd.DataFrame(rows); tr = decyear(np.nanmedian(P.r_mjd))
# effective epoch of the coadd from the Gaia stars: displacement along the Gaia motion / Gaia motion
g = (pd.read_csv(O + "/decam_pixel.csv") if TAG else R); g = g[(g.grp == "Gaia star") & g.dx.notna()].copy(); gp = np.hypot(g.g_pmra, g.g_pmdec)
g["dt"] = -1e3 * (g.dx * g.g_pmra + g.dy * g.g_pmdec) / gp ** 2; g["perp"] = 1e3 * (g.dx * g.g_pmdec - g.dy * g.g_pmra) / gp
dt = float(np.median(g.dt)); out = []
out.append("Gaia stars above threshold (positive control, pixel centroids, n %d): displacement along the Gaia motion corresponds to a baseline of median %.2f yr (robust scatter %.2f, range %.1f-%.1f), i.e. an effective DECam epoch of %.1f; perpendicular offset median %+.0f mas, robust scatter %.0f mas" % (
    len(g), dt, mad_sigma(g.dt), g.dt.min(), g.dt.max(), tr - dt, g.perp.median(), mad_sigma(g.perp)))
out.append("   catalogue reference flag of these Gaia stars in DR10: %s" % g.ref_cat.value_counts().to_dict())
R["exp"] = np.hypot(R.pmx, R.pmy) * dt / 1e3; R["along"] = -(R.dx * R.pmx + R.dy * R.pmy) / np.hypot(R.pmx, R.pmy); R["perp"] = (R.dx * R.pmy - R.dy * R.pmx) / np.hypot(R.pmx, R.pmy)
R["ratio"] = R.along / R.exp; R["pos_err"] = np.sqrt(R.tie_err ** 2 + (0.6 * 1.1 / R.peak_sn.clip(lower=3)) ** 2 + 0.02 ** 2)
R["pix_on_track"] = (R.ratio > 0.5) & (R.ratio < 1.5) & (np.abs(R.perp) < np.maximum(0.10, 0.35 * R.exp)); R["pix_static"] = (R.ratio < 0.5) & (np.hypot(R.dx, R.dy) < np.maximum(0.10, 0.35 * R.exp))
R["decam_pmx"] = -1e3 * R.dx / dt; R["decam_pmy"] = -1e3 * R.dy / dt
R.to_csv(O + "/decam_pixel%s.csv" % TAG, index=False)
out.append("criterion (written before the output was seen): on track if the displacement along the Euclid-Roman motion is 0.5-1.5 of the expected one and the sideways offset is below max(0.10 arcsec, 0.35 x expected); static if the ratio is below 0.5 and the total offset is below the same limit")
for grp in (sorted(R.grp.unique()) if TAG else ["Gaia star", "galaxy control", "star, no Gaia motion"]):
    r = R[(R.grp == grp) & R.dx.notna()]
    out.append("%-22s measured %d of %d: on track %d, static %d, neither %d; ratio measured/expected median %.2f, robust scatter %.2f" % (grp, len(r), (R.grp == grp).sum(), r.pix_on_track.sum(), r.pix_static.sum(), (~r.pix_on_track & ~r.pix_static).sum(), r.ratio.median(), mad_sigma(r.ratio)))
pd.set_option("display.width", 250)
r = R[R.grp == ("star, no Gaia motion" if not TAG else "none")].merge(T[["fid", "ra", "dec", "on_track"]], on="fid")
out.append(r[["ra", "dec", "m1", "pmx", "pmy", "decam_pmx", "decam_pmy", "exp", "along", "perp", "ratio", "pos_err", "peak_sn", "tie_n", "ls_type", "ref_cat", "n_dr10_3as", "on_track", "pix_on_track"]].round(3).to_string())
open(O + "/decam_pixel%s.txt" % TAG, "w").write("\n".join(out) + "\n"); print("\n".join(out))
