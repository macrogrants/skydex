"""DECam image-level photometry of the three stars: aperture photometry, ensemble differential photometry, decam_phot.csv.

Usage:  uv run --with numpy --with pandas --with astropy --with photutils python decam_photometry.py INPUT_DIR [OUT_CSV [WORKDIR]]
Dependencies: numpy, pandas, astropy, photutils. INPUT_DIR must hold the inputs described below. WORKDIR (default
decam_work) receives the per-star aperture flux tables (aperture_flux_<star>.csv, about 0.1-0.2 MB each); if present they
are reused, so the ensemble stage can be rerun in seconds. Aperture stage: about 15 minutes.
This is the photometry as it was run (aperture stage and ensemble stage were two scripts; they are joined
here, paths are now arguments, and the output rows carry exposure names). The numbers are unchanged.
Not part of this folder: INPUT_DIR (cutouts are about 800 MB, FITS files are not allowed in the repository).

What is downloaded from the NOIRLab Astro Data Archive (https://astroarchive.noirlab.edu), no account needed:
 1. The Simple Image Access service  /api/sia/vohdu  is queried at each target position (POS=ra,dec SIZE=0.003,
    instrument=decam, proctype=instcal, prodtype=image and prodtype=dqmask) and lists every public DECam InstCal
    image HDU (one CCD) and bad-pixel-mask HDU that contains the position. Archive files are named
    <exposure>_ooi_<band>_<version>.fits.fz (image), ..._ood_... (mask); exposure = c4d_<yymmdd>_<hhmmss>.
 2. For each exposure (version priority v1, a1, ls9, vx, v2, ibis1) the image and mask HDU of the CCD holding the star
    are fetched with  /api/retrieve/<md5>/?hdus=0,<hdu>  (md5 taken from the SIA table), and a window of
    +-667 pixels (about +-2.9 arcmin) around the target is saved as <INPUT_DIR>/cut/<star>_<exposure>_<band>_<version>_img.fits
    and _msk.fits (float32 / int16 copies of the pipeline's calibrated image and mask; header keywords kept).
 3. INPUT_DIR/gaia_dr3_<star>.csv: Gaia DR3 sources within 0.07 deg of the target with G < 21 (TAP query on
    gaiadr3.gaia_source: source_id, ra, dec, pmra, pmdec, parallax, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag,
    bp_rp, ruwe, phot_variable_flag, ...); star = J0013, MCT0413 or PG1526.
 4. INPUT_DIR/expo_<star>.csv: one row per cutout with columns name (<star>_<exposure>_<band>_<version>), band, mjd,
    yr (decimal year), exptime (s), read from the cutout headers.

Method. Forced circular-aperture photometry (radii 1.2, 1.6, 2.2 arcsec; sky annulus 7-11 arcsec) at the Gaia DR3
positions propagated with proper motion plus a per-image median shift measured on bright isolated stars.
Comparison stars: isolated (no star within 4 mag inside 8 arcsec), RUWE < 1.4, not flagged variable, G within
[G_target - 1.2, G_target + 2.5], measured at S/N > 50, not saturated, no masked pixels, present in at least half of the
exposures of that band. Per band, instrumental magnitudes m_ij = ZP_j + M_i (grey) or + k_j (c_i - cbar) (colour term in
Gaia BP-RP) are solved by alternating robust means; the target is put on that system and its offset is taken from the
median of the nightly means of its baseline (non-fade) nights. Offsets are positive when the target is fainter.
Six configurations (3 apertures x grey/colour) are reported; the quoted value is their median and the range is their
min and max. Configurations whose ensemble solution fails (NaN, e.g. the 2.2 arcsec solutions of PG 1526 g) are skipped, with nanmedian/nanmin/nanmax,
and the number used is written (n_configs_used). The empirical uncertainty (offset_err_emp) is written to the table; quoted_numbers.py recomputes the significance.
Night flags: after_last_normal_gaia_visit marks the nights listed in FADE (chosen from Gaia DR4 dates: after the last normal
Gaia visit before an onset and before recovery; for MCT 0413 the nights 2018-11-18 and 2018-11-27 fall between Gaia's last normal transit
2018-10-17 and its first faint one 2018-11-30, so Gaia did not select those two). The DECam offsets were not used to choose any night.
comp_colour_extrap_min/max: for each flagged exposure, the comparison-star offsets (against their own baseline) regressed on Gaia BP-RP and
extrapolated to the target colour (TGC), lowest and highest over the six configurations (needs at least 5 comparison stars).
"""
import os
import sys
import warnings
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from astropy.stats import sigma_clipped_stats
from photutils.aperture import CircularAperture, CircularAnnulus, aperture_photometry

warnings.filterwarnings('ignore')
SCALE = 0.263
APS = [1.2, 1.6, 2.2]   # radii in arcsec
TG = {'J0013': 4685207753933299968, 'MCT0413': 4841120770494891520, 'PG1526': 4417843183603168640}
STAR_NAME = {'J0013': 'WD J0013-7518', 'MCT0413': 'MCT 0413-4029', 'PG1526': 'PG 1526+014'}
MCT_COMP = 4841120770494862848      # bound M dwarf 2.7 arcsec from MCT 0413, never used as a comparison star
TGC = {'J0013': -0.27, 'MCT0413': -0.50, 'PG1526': -0.43}   # adopted BP-RP of the targets for the colour term
# nights (yymmdd) excluded from the baseline, picked from Gaia DR4 dates, not from DECam. 230413 (PG 1526) lies in its 2022-23 ZTF fade.
FADE = {'J0013': ['160830'], 'MCT0413': ['161206', '181118', '170119', '181127'], 'PG1526': ['160409', '230413']}
BANDS = {'J0013': ['g', 'r', 'z', 'i'], 'MCT0413': ['g', 'r', 'i', 'z'], 'PG1526': ['r', 'g', 'i']}
CONFIGS = [(ap, col) for col in (False, True) for ap in ('1.2', '1.6', '2.2')]


# ---------------------------------------------------------------- aperture stage
def centroid(img, x, y, h=4, n=3):
    for _ in range(n):
        xi, yi = int(round(x)), int(round(y))
        if not (h < xi < img.shape[1] - h - 1 and h < yi < img.shape[0] - h - 1):
            return np.nan, np.nan
        sub = img[yi - h:yi + h + 1, xi - h:xi + h + 1]
        sub = sub - np.median(sub)
        sub = np.clip(sub, 0, None)
        if sub.sum() <= 0:
            return np.nan, np.nan
        yy, xx = np.mgrid[-h:h + 1, -h:h + 1]
        x = xi + (sub * xx).sum() / sub.sum()
        y = yi + (sub * yy).sum() / sub.sum()
    return x, y


def phot(img, msk, x, y):
    ny, nx = img.shape
    if not (45 < x < nx - 46 and 45 < y < ny - 46):
        return None
    an = CircularAnnulus((x, y), r_in=7 / SCALE, r_out=11 / SCALE)
    m = an.to_mask('center')
    cut = m.cutout(img)
    w = m.data > 0
    if msk is not None:
        w &= (m.cutout(msk) == 0)
    _, sky, sd = sigma_clipped_stats(cut[w], sigma=3, maxiters=5)
    xi, yi = int(round(x)), int(round(y))
    peak = float(np.max(img[yi - 2:yi + 3, xi - 2:xi + 3]) - sky)
    bad = 0
    if msk is not None:
        yy, xx = np.mgrid[yi - 9:yi + 10, xi - 9:xi + 10]
        rr = np.hypot(xx - x, yy - y)
        mm = msk[yi - 9:yi + 10, xi - 9:xi + 10]
        bad = int(np.sum((mm != 0) & (rr <= 2.2 / SCALE)))
    out = dict(sky=sky, skysd=sd, peak=peak, nbad=bad)
    for a in APS:
        ap = CircularAperture((x, y), r=a / SCALE)
        f = float(aperture_photometry(img, ap, method='exact')['aperture_sum'][0]) - sky * ap.area
        out[f'f{a}'] = f
        out[f'e{a}'] = np.sqrt(max(f, 0) / 4.0 + ap.area * sd ** 2
                               + (ap.area * sd) ** 2 / (np.pi * ((11 / SCALE) ** 2 - (7 / SCALE) ** 2)))
    return out


def aperture_stage(obj, indir):
    P = indir + '/'
    g = pd.read_csv(P + f'gaia_dr3_{obj}.csv')
    ex = pd.read_csv(P + f'expo_{obj}.csv')
    tid = TG[obj]
    t = g[g.source_id == tid].iloc[0]
    gt = t.phot_g_mean_mag
    rows = []
    for _, r in g.iterrows():
        d = np.hypot((g.ra - r.ra) * np.cos(np.radians(r.dec)), g.dec - r.dec) * 3600
        o = g[(d > 0.01) & (d < 8.0)]
        rows.append(not (o.phot_g_mean_mag < r.phot_g_mean_mag + 4.0).any())
    g['iso'] = rows
    g['is_t'] = g.source_id == tid
    comp_ok = (g.iso & (g.ruwe < 1.4) & (g.phot_variable_flag != 'VARIABLE') & g.bp_rp.notna() & (~g.is_t)
               & (g.source_id != MCT_COMP) & (g.phot_g_mean_mag > gt - 1.2) & (g.phot_g_mean_mag < gt + 2.5))
    g['comp'] = comp_ok
    use = g[g.comp | g.is_t].copy()
    bright = g[(g.phot_g_mean_mag < 19.0) & g.iso]
    out = []
    for _, e in ex.iterrows():
        f = P + 'cut/' + e['name'] + '_img.fits'
        if not os.path.exists(f):
            continue
        img = fits.getdata(f).astype(float)
        mf = P + 'cut/' + e['name'] + '_msk.fits'
        msk = fits.getdata(mf) if os.path.exists(mf) else None
        hdr = fits.getheader(f)
        w = WCS(hdr)
        dt = e.yr - 2016.0

        def pos(df):
            ra = df.ra + df.pmra.fillna(0) / 3.6e6 * dt / np.cos(np.radians(df.dec))
            de = df.dec + df.pmdec.fillna(0) / 3.6e6 * dt
            return w.world_to_pixel_values(ra.values, de.values)
        bx, by = pos(bright)
        dxs, dys = [], []
        for x0, y0 in zip(bx, by):
            if not (20 < x0 < img.shape[1] - 21 and 20 < y0 < img.shape[0] - 21):
                continue
            xi, yi = int(round(x0)), int(round(y0))
            sub = img[yi - 12:yi + 13, xi - 12:xi + 13]
            if sub.shape != (25, 25):
                continue
            jy, jx = np.unravel_index(np.argmax(sub), sub.shape)
            cx, cy = centroid(img, xi - 12 + jx, yi - 12 + jy)
            if np.isfinite(cx):
                dxs.append(cx - x0)
                dys.append(cy - y0)
        if len(dxs) < 3:
            continue
        dx, dy = np.median(dxs), np.median(dys)
        sx = 1.4826 * np.median(np.abs(np.array(dxs) - dx))
        ux, uy = pos(use)
        for (_, s), x0, y0 in zip(use.iterrows(), ux, uy):
            xf, yf = x0 + dx, y0 + dy
            r = phot(img, msk, xf, yf)
            if r is None:
                continue
            cx, cy = centroid(img, xf, yf, h=3)
            r.update(name=e['name'], band=e.band, yr=e.yr, sid=s.source_id, is_t=bool(s.is_t), G=s.phot_g_mean_mag,
                     bp_rp=s.bp_rp, x=xf, y=yf, dcen=float(np.hypot(cx - xf, cy - yf)) if np.isfinite(cx) else np.nan,
                     shift_scatter_px=sx, nshift=len(dxs))
            out.append(r)
        print(obj, e['name'], 'shift', round(dx, 2), round(dy, 2), 'n', len(dxs), flush=True)
    return pd.DataFrame(out)


# ---------------------------------------------------------------- ensemble stage
def mad(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return 1.4826 * np.median(np.abs(x - np.median(x))) if len(x) > 2 else np.nan


def solve(M, W, col=None, nit=30):
    """M: (nstar, nexp) instrumental mags with nan; returns ZP_j, Mi, k_j, mean colour, residuals."""
    ns, ne = M.shape
    Mi = np.nanmedian(M, axis=1)
    ZP = np.zeros(ne)
    k = np.zeros(ne)
    cb = np.nanmean(col) if col is not None else 0
    for _ in range(nit):
        R = M - Mi[:, None]
        for j in range(ne):
            ok = np.isfinite(R[:, j])
            if ok.sum() < 3:
                ZP[j] = np.nan
                continue
            y = R[ok, j]
            w = W[ok, j]
            if col is None:
                m = np.ones(len(y), bool)
                for _ in range(5):
                    z = np.sum(w[m] * y[m]) / np.sum(w[m])
                    s = max(mad(y[m] - z), 0.003)
                    m = np.abs(y - z) < 3 * s
                ZP[j] = z
            else:
                x = col[ok] - cb
                m = np.ones(len(y), bool)
                for _ in range(5):
                    A = np.vstack([np.ones(m.sum()), x[m]]).T * np.sqrt(w[m])[:, None]
                    sol = np.linalg.lstsq(A, y[m] * np.sqrt(w[m]), rcond=None)[0]
                    r = y - (sol[0] + sol[1] * x)
                    s = max(mad(r[m]), 0.003)
                    m = np.abs(r) < 3 * s
                ZP[j], k[j] = sol
        cterm = (k[None, :] * (col[:, None] - cb)) if col is not None else 0
        Mi = np.nanmedian(M - ZP[None, :] - cterm, axis=1)
    cterm = (k[None, :] * (col[:, None] - cb)) if col is not None else 0
    res = M - ZP[None, :] - cterm - Mi[:, None]
    return ZP, Mi, k, cb, res


def analyse(d, obj, band, ap='1.6', colour=False, snr=50, peak_lim=25000):
    d = d[d.band == band].copy()
    d['night'] = d.name.str.split('_').str[2]
    tg = d[d.is_t]
    names = list(tg[tg.peak > 200].sort_values('yr').name)
    d = d[d.name.isin(names)]
    f = d[f'f{ap}']
    e = d[f'e{ap}']
    d['m'] = -2.5 * np.log10(f.where(f > 0))
    d['sm'] = 1.0857 * e / f
    c = d[(~d.is_t) & (d.sm < 1.0857 / snr) & (d.peak < peak_lim) & (d.nbad == 0)]
    cnt = c.sid.value_counts()
    S = sorted(cnt[cnt >= max(2, int(0.5 * len(names)))].index)
    c = c[c.sid.isin(S)]
    M = np.full((len(S), len(names)), np.nan)
    W = np.zeros_like(M)
    si = {s: i for i, s in enumerate(S)}
    ni = {n: j for j, n in enumerate(names)}
    for r in c.itertuples():
        M[si[r.sid], ni[r.name]] = r.m
        W[si[r.sid], ni[r.name]] = 1 / (r.sm ** 2 + 0.005 ** 2)
    colv = c.drop_duplicates('sid').set_index('sid').reindex(S).bp_rp.values
    ZP, Mi, k, cb, res = solve(M, W, colv if colour else None)
    t = d[d.is_t].set_index('name').reindex(names)
    mt = t.m.values - ZP - ((k * (TGC[obj] - cb)) if colour else 0)
    night = np.array([n.split('_')[2] for n in names])
    yr = t.yr.values
    isf = np.isin(night, FADE[obj])
    df = pd.DataFrame(dict(name=names, night=night, yr=yr, mt=mt, st=t.sm.values, fade=isf))
    bn = df[~df.fade].groupby('night').mt.mean()
    ref = np.median(bn) if len(bn) >= 3 else np.mean(bn)
    df['off'] = df.mt - ref
    bsd = float(np.std(bn - ref, ddof=1)) if len(bn) >= 2 else np.nan   # scatter between baseline nights
    rows = []
    for j in range(len(names)):
        row = dict(name=names[j], off=float(df.off[j]), st=float(df.st[j]), n_comp=int(np.isfinite(res[:, j]).sum()), bsd=bsd)
        if isf[j]:
            co = res[:, j] - np.nanmean(res[:, ~isf], axis=1)
            co_ = co[np.isfinite(co)]
            row.update(comp_sd=float(np.std(co_, ddof=1)), comp_n_ge=int(np.sum(co_ >= df.off[j])), cx=np.nan)
            cc = colv[np.isfinite(co)]
            if len(co_) >= 5:
                A = np.vstack([np.ones(len(co_)), cc - TGC[obj]]).T
                row['cx'] = float(np.linalg.lstsq(A, co_, rcond=None)[0][0])   # comparison offset extrapolated to the target colour
        rows.append(row)
    return rows


def main(indir, out_csv='decam_phot.csv', workdir='decam_work'):
    os.makedirs(workdir, exist_ok=True)
    out = []
    for obj in ('MCT0413', 'PG1526', 'J0013'):
        fl = os.path.join(workdir, f'aperture_flux_{obj}.csv')
        if os.path.exists(fl):
            d = pd.read_csv(fl)          # a rerun reuses the aperture stage
        else:
            d = aperture_stage(obj, indir)
            d.to_csv(fl, index=False)
        ex = pd.read_csv(f'{indir}/expo_{obj}.csv').set_index('name')
        for band in BANDS[obj]:
            res = {}
            for ap, col in CONFIGS:
                try:
                    res[(ap, col)] = {r['name']: r for r in analyse(d, obj, band, ap, col)}
                except Exception as e:
                    print('ERR', obj, band, ap, col, repr(e))
            if not res:
                continue
            for name in sorted(next(iter(res.values())), key=lambda n: ex.loc[n, 'mjd']):
                r0 = res.get(('1.6', False), next(iter(res.values())))[name]
                stem = name.split('_', 1)[1].rsplit('_', 2)[0]          # c4d_yymmdd_hhmmss
                ver = name.rsplit('_', 1)[1]
                night = stem.split('_')[1]
                row = dict(star=STAR_NAME[obj], exposure=stem, archive_file=f'{stem}_ooi_{band}_{ver}.fits.fz',
                           utc_date=Time(ex.loc[name, 'mjd'], format='mjd').strftime('%Y-%m-%d'),
                           mjd=round(float(ex.loc[name, 'mjd']), 5), band=band, exptime_s=float(ex.loc[name, 'exptime']),
                           n_comp=r0['n_comp'])
                for (ap, col), rr in res.items():
                    row[f"off_{'colour' if col else 'grey'}_{ap}"] = round(rr[name]['off'], 5) if name in rr else np.nan
                row['err_formal'] = round(r0['st'], 5)
                sds = [rr[name]['comp_sd'] for rr in res.values() if name in rr and 'comp_sd' in rr[name]]
                ges = [rr[name]['comp_n_ge'] for rr in res.values() if name in rr and 'comp_n_ge' in rr[name]]
                row['comp_sd'] = round(float(np.max(sds)), 5) if sds else np.nan   # largest of the six configurations
                row['comp_n_ge_target'] = max(ges) if ges else np.nan
                bsds = [rr[name]['bsd'] for rr in res.values() if name in rr]
                offs = [rr[name]['off'] for rr in res.values() if name in rr]
                offs = [o for o in offs if np.isfinite(o)]
                row['n_configs_used'] = len(offs)
                row['offset_median'] = round(float(np.median(offs)), 5) if offs else np.nan
                row['offset_min'] = round(float(np.min(offs)), 5) if offs else np.nan
                row['offset_max'] = round(float(np.max(offs)), 5) if offs else np.nan
                cxs = [rr[name]['cx'] for rr in res.values() if name in rr and 'cx' in rr[name] and np.isfinite(rr[name]['cx'])]
                row['comp_colour_extrap_min'] = round(float(min(cxs)), 5) if cxs else np.nan
                row['comp_colour_extrap_max'] = round(float(max(cxs)), 5) if cxs else np.nan
                # empirical uncertainty: quadrature sum of 0.01 mag (assumed floor), the scatter between baseline nights (median of the six
                # configurations; 0 where there is one baseline night) and (flagged exposures) the scatter of the comparison stars treated as
                # targets (largest of the six configurations)
                bs = np.nanmedian(bsds) if np.isfinite(bsds).any() else 0.0
                cs = row['comp_sd'] if np.isfinite(row['comp_sd']) else 0.0
                row['offset_err_emp'] = round(float(np.sqrt(0.01 ** 2 + bs ** 2 + cs ** 2)), 5)
                gaia_fade = night in FADE[obj] and not (obj == 'PG1526' and night == '230413')
                row['after_last_normal_gaia_visit'] = gaia_fade
                row['in_ztf_fade_window'] = obj == 'PG1526' and night == '230413'   # 2023-04-13, inside the ZTF fade
                row['excluded_from_baseline'] = night in FADE[obj]
                out.append(row)
    pd.DataFrame(out).to_csv(out_csv, index=False)
    print('wrote', out_csv, len(out), 'rows')


if __name__ == '__main__':
    main(sys.argv[1], *sys.argv[2:4])
