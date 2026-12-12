"""Field B same-band test of the first epoch. The search pairs a Euclid VIS position (0.55-0.90 um) with a Roman position
averaged over six filters. Here the first-epoch position is instead a Gaussian-windowed centroid on the Euclid NISP
Y+J+H mosaic (MER, 0.1 arcsec pixels, same date as VIS), tied to the Roman frame with the other sources of a 60 arcsec
cutout, and compared with the Roman position: a near-infrared to near-infrared motion over the same 2.08 years. NISP
gives no new date; it tests whether the VIS-Roman displacement is an effect of the band.
Run for the S >= 5 stars of third_epoch.csv (Gaia stars as control, and the stars without a Gaia motion).
usage: 35_nisp_epoch.py <name>   Output: work/pm/<name>/nisp_epoch.csv, nisp_epoch.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
import re
from astropy.io import fits
from astropy.wcs import WCS
name = sys.argv[1]; O = W + "/" + name
T = pd.read_csv(O + "/third_epoch.csv"); T = T[T.grp != "galaxy control"]; P = pd.read_parquet(O + "/pm_all.parquet").drop_duplicates("fid").set_index("fid")
M = pd.read_parquet(O + "/roman_master.parquet", columns=["rid", "xi", "eta", "ra0", "dec0", "nexp"]); M = M[M.nexp >= 2]; ra0, dec0 = M.ra0.values[0], M.dec0.values[0]
E = pd.read_parquet(W + "/ext/euclid_q1_%s.parquet" % name, columns=["object_id", "ra", "dec", "flux_h_templfit"]); E = E[E.flux_h_templfit > 3.6]      # H < 22.5 AB
ex_, ey_ = tan_project(E.ra.values, E.dec.values, ra0, dec0); HALF = 30


def wcentroid(img, x, y, sig=2.2, it=15):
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
    p = P.loc[t.fid]; ra, dec = t.e_ra, t.e_dec; row = dict(fid=t.fid, grp=t.grp, ra=t.ra, dec=t.dec, m1=t.m1, pmx=t.pmx, pmy=t.pmy, g_pmra=t.g_pmra, g_pmdec=t.g_pmdec, base=p.base_yr)
    try:
        sia = requests.get("https://irsa.ipac.caltech.edu/SIA", params=dict(COLLECTION="euclid_DpdMerBksMosaic", POS="circle %.6f %.6f 0.0005" % (ra, dec), RESPONSEFORMAT="CSV"), headers=UA, timeout=120)
        tile = str(int(p.tile)); stack = []; w = None
        for b in "YJH":
            urls = [u for u in sorted(set(re.findall(r"https[^,]*BGSUB-MOSAIC-NIR-%s[^,]*fits" % b, sia.text))) if ("/" + tile + "/") in u] or sorted(set(re.findall(r"https[^,]*BGSUB-MOSAIC-NIR-%s[^,]*fits" % b, sia.text)))
            url = urls[0].replace("irsacloud.ipac.caltech.edu", "irsa.ipac.caltech.edu"); t0 = time.time()
            r = requests.get(url, params=dict(center="%.6f,%.6f" % (ra, dec), size="%darcsec" % (2 * HALF), gzip="false"), headers=UA, timeout=300); log_query("euclid_nisp_cutout", url, "", r.status_code, len(r.content), time.time() - t0)
            with fits.open(io.BytesIO(r.content)) as hd: d = hd[0].data.astype(float); wb = WCS(hd[0].header)
            if w is None: w = wb; shape = d.shape
            if d.shape != shape: continue
            s = mad_sigma(d[np.isfinite(d) & (d != 0)]); stack.append((d - np.nanmedian(d)) / s ** 2); row["sig_" + b] = s
        img = np.nan_to_num(sum(stack) / sum(1 / row["sig_" + b] ** 2 for b in "YJH" if "sig_" + b in row)); noise = mad_sigma(img[img != 0])
        tx, ty = p.rx, p.ry; k = np.where((np.abs(ex_ - p.fx) < HALF - 3) & (np.abs(ey_ - p.fy) < HALF - 3))[0]
        m = M[(np.abs(M.xi - tx) < HALF + 5) & (np.abs(M.eta - ty) < HALF + 5)]; d_, i = cKDTree(np.c_[m.xi, m.eta]).query(np.c_[ex_[k], ey_[k]], distance_upper_bound=0.4); res = []
        for a, j in enumerate(k):
            if not np.isfinite(d_[a]) or np.hypot(ex_[j] - p.fx, ey_[j] - p.fy) < 2.0: continue
            x0, y0 = w.all_world2pix(E.ra.values[j], E.dec.values[j], 0); cx, cy = wcentroid(img, float(x0), float(y0))
            if not np.isfinite(cx) or np.hypot(cx - x0, cy - y0) > 3 or not (5 < cx < shape[1] - 6 and 5 < cy < shape[0] - 6): continue
            if img[int(round(cy)), int(round(cx))] < 10 * noise: continue
            cra, cdec = w.all_pix2world(cx, cy, 0); gx, gy = tan_project(float(cra), float(cdec), ra0, dec0); res.append((gx - m.xi.values[i[a]], gy - m.eta.values[i[a]]))
        res = np.array(res); ox, oy = np.median(res, axis=0); sc = np.sqrt(0.5 * (mad_sigma(res[:, 0]) ** 2 + mad_sigma(res[:, 1]) ** 2)); oe = 1.2533 * sc / np.sqrt(len(res))
        x0, y0 = w.all_world2pix(ra, dec, 0); cx, cy = wcentroid(img, float(x0), float(y0)); cra, cdec = w.all_pix2world(cx, cy, 0); gx, gy = tan_project(float(cra), float(cdec), ra0, dec0)
        sn = img[int(round(cy)), int(round(cx))] / noise
        row.update(n_pmx=-1e3 * (gx - ox - tx) / p.base_yr, n_pmy=-1e3 * (gy - oy - ty) / p.base_yr, tie_n=len(res), tie_sc=sc, peak_sn=sn, n_err=1e3 * np.sqrt(oe ** 2 + (0.6 * 0.5 / max(sn, 3)) ** 2 + 0.01 ** 2) / p.base_yr)
    except Exception as e: row["err"] = str(e)[:80]
    rows.append(row); print(n, t.grp, {a: (round(float(b), 1) if isinstance(b, (float, np.floating)) else b) for a, b in row.items() if a in ("pmx", "pmy", "n_pmx", "n_pmy", "n_err", "tie_n", "peak_sn", "err")}, flush=True)
R = pd.DataFrame(rows); R.to_csv(O + "/nisp_epoch.csv", index=False); out = []
g = R[(R.grp == "Gaia star") & R.n_pmx.notna()]; gp = np.hypot(g.g_pmra, g.g_pmdec) >= 30
out.append("Gaia stars (n %d measured of %d): NISP-Roman motion minus Gaia, median (%+.1f, %+.1f) mas/yr, robust scatter (%.1f, %.1f); for comparison VIS-Roman minus Gaia: scatter (%.1f, %.1f)" % (
    len(g), (R.grp == "Gaia star").sum(), (g.n_pmx - g.g_pmra).median(), (g.n_pmy - g.g_pmdec).median(), mad_sigma(g.n_pmx - g.g_pmra), mad_sigma(g.n_pmy - g.g_pmdec), mad_sigma(g.pmx - g.g_pmra), mad_sigma(g.pmy - g.g_pmdec)))
out.append("   real movers among them (Gaia motion >= 30 mas/yr, n %d): NISP-Roman size / Gaia size median %.2f; the %d with Gaia motion < 30 (false VIS-Roman motions): NISP-Roman size median %.0f mas/yr against VIS-Roman %.0f" % (
    gp.sum(), (np.hypot(g.n_pmx, g.n_pmy) / np.hypot(g.g_pmra, g.g_pmdec))[gp].median(), (~gp).sum(), np.hypot(g.n_pmx, g.n_pmy)[~gp].median(), np.hypot(g.pmx, g.pmy)[~gp].median()))
s = R[R.grp == "star, no Gaia motion"].copy(); s["dpm"] = np.hypot(s.n_pmx - s.pmx, s.n_pmy - s.pmy); s["n_pm"] = np.hypot(s.n_pmx, s.n_pmy); s["pm"] = np.hypot(s.pmx, s.pmy)
s["nisp_verdict"] = np.where(s.n_err.isna(), "not measured", np.where(s.n_err > 0.5 * s.pm, "uninformative", np.where((s.n_pm < s.dpm) & (s.dpm > 3 * s.n_err), "FAILS", "consistent")))
pd.set_option("display.width", 250); out.append(s[["ra", "dec", "m1", "pmx", "pmy", "n_pmx", "n_pmy", "n_err", "dpm", "peak_sn", "tie_n", "nisp_verdict"]].round(2).to_string())
s.to_csv(O + "/nisp_candidates.csv", index=False)
open(O + "/nisp_epoch.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
