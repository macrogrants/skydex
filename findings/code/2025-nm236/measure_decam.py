"""Measure 2025 NM236 on archival DECam CCD images (Legacy Surveys DR10 CP images).
For each CCD: predicted position at mid-exposure (W84) with 1-sigma ellipse from 100 fit clones; local astrometric
solution against Gaia DR3 (propagated to the epoch) using stars within 4' of the prediction (2nd-order polynomial
in the tangent plane, 1st order if < 25 stars); source extraction (sep) and windowed centroids; aperture S/N; magnitudes from the pipeline zero point with an aperture correction (0.75 -> 3 FWHM) from stars in the same CCD.
Usage: measure_decam.py fits/2025_NM236.json ls/exposures.json ls/ccd gaia_cache_dir out.json"""
import sys, os, json, glob, numpy as np, requests, sep
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbfit
from tnolib import core
f = json.load(open(sys.argv[1])); x0 = np.array(f['state']); C = np.array(f['cov']); jd0 = f['jd0']
exps = json.load(open(sys.argv[2]))['final']; ccddir = sys.argv[3]; gdir = sys.argv[4]; out = sys.argv[5]
os.makedirs(gdir, exist_ok=True)
rng = np.random.default_rng(5); S = np.vstack([x0, rng.multivariate_normal(x0, C, 100)])
def gaia(ra, dec, rad=0.1):
    p = f"{gdir}/g_{ra:.3f}_{dec:.3f}.json"
    if os.path.exists(p): return json.load(open(p))
    q = (f"SELECT source_id, ra, dec, pmra, pmdec, parallax, ra_error, dec_error, phot_g_mean_mag FROM gaiadr3.gaia_source "
         f"WHERE 1=CONTAINS(POINT(ra,dec), CIRCLE({ra:.6f},{dec:.6f},{rad})) AND phot_g_mean_mag < 20.8")
    for k in range(4):
        try:
            r = requests.post('https://gea.esac.esa.int/tap-server/tap/sync', data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'json', 'QUERY': q}, timeout=300)
            js = r.json(); rows = [dict(zip([c['name'] for c in js['metadata']], d)) for d in js['data']]
            json.dump(rows, open(p, 'w')); return rows
        except Exception as e: err = e
    raise RuntimeError(err)
def tan(ra, dec, ra0, dec0):
    ra, dec, ra0, dec0 = map(np.radians, (ra, dec, ra0, dec0))
    cd = np.sin(dec) * np.sin(dec0) + np.cos(dec) * np.cos(dec0) * np.cos(ra - ra0)
    xi = np.cos(dec) * np.sin(ra - ra0) / cd; eta = (np.sin(dec) * np.cos(dec0) - np.cos(dec) * np.sin(dec0) * np.cos(ra - ra0)) / cd
    return np.degrees(xi) * 3600, np.degrees(eta) * 3600
def untan(xi, eta, ra0, dec0):
    xi, eta = np.radians(np.asarray(xi) / 3600), np.radians(np.asarray(eta) / 3600); ra0, dec0 = np.radians(ra0), np.radians(dec0)
    d = np.cos(dec0) - eta * np.sin(dec0)
    ra = ra0 + np.arctan2(xi, d); dec = np.arctan2(np.sin(dec0) + eta * np.cos(dec0), np.hypot(xi, d))
    return np.degrees(ra) % 360, np.degrees(dec)
def design(x, y, order):
    cols = [np.ones_like(x), x, y]
    if order >= 2: cols += [x * x, x * y, y * y]
    return np.stack(cols, 1)
res = []
for c in exps:
    name = f"decam-{c['expnum']}-{c['ccd']}"; path = f"{ccddir}/{name}.fits.gz"
    H = fits.open(path); ph = H[0].header; hd = H[1].header; img = H[1].data.astype(np.float64)
    zp = ph.get('MAGZERO') or ((ph.get('MAGZPT') + 2.5 * np.log10(ph['EXPTIME'])) if ph.get('MAGZPT') else None)
    mjd_mid = ph['MJD-OBS'] + ph['EXPTIME'] / 2 / 86400
    ju = np.array([mjd_mid + 2400000.5]); jt = Time(ju, format='jd', scale='utc').tdb.jd
    R = core.observer_bary('W84', ju, jt)[0]
    ra_p, dec_p, dist = nbfit.predict(S, jd0, jt, R)
    rap, decp = np.degrees(ra_p[0, 0]), np.degrees(dec_p[0, 0])
    dxi = ((ra_p[1:, 0] - ra_p[0, 0] + np.pi) % (2 * np.pi) - np.pi) * np.cos(dec_p[0, 0]) / core.ARCSEC; deta = (dec_p[1:, 0] - dec_p[0, 0]) / core.ARCSEC
    cv = np.cov(np.vstack([dxi, deta])); ev, evec = np.linalg.eigh(cv)
    w = WCS(hd); px, py = w.world_to_pixel_values(rap, decp)
    ny, nx = img.shape; rec = dict(name=name, band=ph['FILTER'][0], exptime=ph['EXPTIME'], mjd_mid=mjd_mid, date_obs=ph['DATE-OBS'], propid=ph.get('PROPID'),
        observer=ph.get('OBSERVER'), magzero=zp, pred_ra=rap, pred_dec=decp, pred_cov=cv.tolist(), pred_smaj=float(np.sqrt(ev[1])),
        px=float(px), py=float(py), on_ccd=bool(20 < px < nx - 20 and 20 < py < ny - 20))
    if not rec['on_ccd']: res.append(rec); print(name, 'off ccd', px, py, flush=True); continue
    half = 600
    x0c, x1c = int(max(0, px - half)), int(min(nx, px + half)); y0c, y1c = int(max(0, py - half)), int(min(ny, py + half))
    sub = np.ascontiguousarray(img[y0c:y1c, x0c:x1c]); sub[~np.isfinite(sub)] = 0
    bkg = sep.Background(sub, bw=64, bh=64); d = sub - bkg; rms = bkg.globalrms
    objs = sep.extract(d, 1.5, err=bkg.rms(), minarea=5)
    fw = float(hd.get('FWHM', 4.5)); rad = 0.75 * fw
    xw, yw, flag = sep.winpos(d, objs['x'], objs['y'], np.full(len(objs), fw / 2.355))
    flux, ferr, _ = sep.sum_circle(d, xw, yw, rad, err=bkg.rms())
    X = xw + x0c; Y = yw + y0c
    # Gaia stars, propagate to epoch
    G = gaia(round(rap, 3), round(decp, 3))
    dt = (mjd_mid - 57388.0) / 365.25   # Gaia DR3 epoch 2016.0 = MJD 57388
    gra = np.array([g['ra'] + (g['pmra'] or 0) * dt / 3.6e6 / np.cos(np.radians(g['dec'])) for g in G])
    gde = np.array([g['dec'] + (g['pmdec'] or 0) * dt / 3.6e6 for g in G])
    sra, sde = w.pixel_to_world_values(X, Y)
    gxi, geta = tan(gra, gde, rap, decp); sxi, seta = tan(np.asarray(sra), np.asarray(sde), rap, decp)
    # match within 1.5"
    m_s, m_g = [], []
    for j in range(len(G)):
        dd = np.hypot(sxi - gxi[j], seta - geta[j]); k = np.argmin(dd) if len(dd) else -1
        if k >= 0 and dd[k] < 1.5 and np.hypot(gxi[j], geta[j]) < 240 and flux[k] / max(ferr[k], 1e-9) > 20 and flag[k] == 0 and objs['flag'][k] < 4:
            m_s.append(k); m_g.append(j)
    m_s, m_g = np.array(m_s), np.array(m_g)
    if len(m_s) < 8: rec['note'] = f'only {len(m_s)} Gaia matches'; res.append(rec); print(name, rec['note'], flush=True); continue
    order = 2 if len(m_s) >= 25 else 1
    xs = (X - px) / 1000; ys = (Y - py) / 1000
    A = design(xs[m_s], ys[m_s], order); keep = np.ones(len(m_s), bool)
    for it in range(4):
        cx, *_ = np.linalg.lstsq(A[keep], gxi[m_g][keep], rcond=None); cy, *_ = np.linalg.lstsq(A[keep], geta[m_g][keep], rcond=None)
        rx = gxi[m_g] - A @ cx; ry = geta[m_g] - A @ cy
        s = np.sqrt(np.mean((rx[keep] ** 2 + ry[keep] ** 2) / 2)); keep = np.hypot(rx, ry) < 3 * max(s, 0.03) * 1.414
    nfit = int(keep.sum())
    # aperture correction from the matched stars: flux in r = 3 FWHM over flux in the 0.75 FWHM measuring aperture
    ss = m_s[keep]; ss = ss[(flux[ss] / ferr[ss] > 50) & (objs['peak'][ss] < 0.5 * hd.get('SATURATE', 3e4))]
    fl3, _, _ = sep.sum_circle(d, xw[ss], yw[ss], 3 * fw, err=bkg.rms()) if len(ss) else (np.array([]), 0, 0)
    apcor = float(np.median(fl3 / flux[ss])) if len(ss) >= 3 else np.nan
    apcor_mag = float(2.5 * np.log10(apcor)) if np.isfinite(apcor) and apcor > 0 else 0.0
    # uncertainty of the solution at the target (centre of the expansion): covariance of the constant term
    Ak = A[keep]; covc = np.linalg.inv(Ak.T @ Ak) * s ** 2; sol_err = float(np.sqrt(covc[0, 0]))
    Af = design(xs, ys, order); fxi = Af @ cx; feta = Af @ cy
    # predicted position in the refitted frame is (0,0) by construction of the tangent point
    dpx = np.hypot(fxi, feta)
    R1 = max(4 * np.sqrt(ev[1]), 3.0)
    near = np.where(dpx < R1)[0]
    cands = []
    for k in near:
        snr = float(flux[k] / ferr[k]) if ferr[k] > 0 else 0
        mag = float(zp - 2.5 * np.log10(flux[k]) - apcor_mag) if flux[k] > 0 and zp else None
        cra, cde = untan(fxi[k], feta[k], rap, decp)
        # centroid error: FWHM/(2.355*SNR) in arcsec (pixel 0.262")
        cerr = 0.262 * fw / 2.355 / max(snr, 1) * 1.0
        mah = float(np.sqrt(np.array([fxi[k], feta[k]]) @ np.linalg.inv(cv + np.eye(2) * (cerr ** 2 + s ** 2)) @ np.array([fxi[k], feta[k]])))
        cands.append(dict(dxi=float(fxi[k]), deta=float(feta[k]), sep=float(dpx[k]), snr=snr, mag=mag, ra=float(cra), dec=float(cde), x=float(X[k]), y=float(Y[k]),
                          cerr=float(cerr), mahal=mah, sepflag=int(objs['flag'][k]), a=float(objs['a'][k]), b=float(objs['b'][k])))
    # forced photometry at the prediction (pixel of (0,0) in refitted frame ~ px,py corrected)
    # invert the linear part to find pixel of the prediction
    J = np.array([[cx[1], cx[2]], [cy[1], cy[2]]]) / 1000
    dpix = np.linalg.solve(J, -np.array([cx[0], cy[0]]))
    fx, fy = px + dpix[0], py + dpix[1]
    ff, fe, _ = sep.sum_circle(d, [fx - x0c], [fy - y0c], rad, err=bkg.rms())
    lim5 = float(zp - 2.5 * np.log10(5 * fe[0]) - apcor_mag) if zp else np.nan
    rec.update(apcor_mag=apcor_mag, n_apcor_stars=int(len(ss)), n_gaia=nfit, order=order, sol_rms=float(s), sol_err=sol_err, fwhm_pix=fw, forced_snr=float(ff[0] / fe[0]), forced_pix=[float(fx), float(fy)], lim5=lim5, cands=sorted(cands, key=lambda c: c['mahal']))
    res.append(rec)
    best = rec['cands'][0] if cands else None
    print(f"{name} {rec['band']} {ph['DATE-OBS'][:16]} smaj {np.sqrt(ev[1]):.2f}\" gaia {nfit} rms {s:.3f} forcedSNR {ff[0]/fe[0]:.1f} lim5 {lim5:.2f} | " +
          (f"best sep {best['sep']:.2f}\" mahal {best['mahal']:.1f} snr {best['snr']:.1f} mag {best['mag'] or 0:.2f}" if best else "no source"), flush=True)
json.dump(res, open(out, 'w'), indent=1)
