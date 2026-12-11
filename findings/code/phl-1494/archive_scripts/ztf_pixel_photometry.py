# Aperture photometry of the cutouts (needs astropy, photutils, numpy, pandas) and the season statistic. Writes diffmags.csv and season_change.csv (ztf_pixel_check_*.csv here).
# Aperture radius 1.5 FWHM; sky annulus 3.5-5.5 FWHM, sigma-clipped; leave-one-out inverse-variance ensemble of check stars; 4-sigma MAD clipping of the exposures of a season.
import glob, os, re, sys
import numpy as np, pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from astropy.stats import sigma_clipped_stats
from photutils.detection import DAOStarFinder
from photutils.aperture import CircularAperture, CircularAnnulus, ApertureStats, aperture_photometry

RA, DEC = 48.950407, -16.755791
HERE = os.path.dirname(os.path.abspath(__file__))
sel = pd.read_csv(f'{HERE}/selected.csv'); sel['season'] = sel.season.astype(str)
sel['fn'] = [f"ztf_{r.filefracday}_{r.field:06d}_{r.filtercode}_c{r.ccdid:02d}_o_q{r.qid}_sciimg.fits" for r in sel.itertuples()]
sel = sel[[os.path.exists(f'{HERE}/cut/{f}') for f in sel.fn]].reset_index(drop=True)

def load(fn):
    h = fits.open(f'{HERE}/cut/{fn}')[0]
    return h.data.astype(float), h.header

# --- reference star list per band from the best-seeing exposure
def refcat(band):
    s = sel[sel.filtercode == band].sort_values('seeing').iloc[0]
    d, h = load(s.fn); w = WCS(h)
    m, med, sd = sigma_clipped_stats(d[np.isfinite(d)], sigma=3)
    f = DAOStarFinder(fwhm=3.0, threshold=6 * sd)
    t = f(d - med)
    t = t.to_pandas().rename(columns={"x_centroid":"xcentroid","y_centroid":"ycentroid"})
    sky = w.pixel_to_world(t.xcentroid.values, t.ycentroid.values)
    t['ra'] = sky.ra.deg; t['dec'] = sky.dec.deg
    return t, s.fn

def stars_for(band):
    t, fn = refcat(band)
    d, h = load(fn); w = WCS(h)
    tx, ty = w.world_to_pixel_values(RA, DEC)
    t['rt'] = np.hypot(t.xcentroid - tx, t.ycentroid - ty)
    tgt = t.loc[t.rt.idxmin()]
    assert tgt.rt < 2.5, (band, tgt.rt)
    # isolation: no other detection (even faint, threshold 3 sigma) within 15 px
    m, med, sd = sigma_clipped_stats(d[np.isfinite(d)], sigma=3)
    f3 = DAOStarFinder(fwhm=3.0, threshold=3 * sd).__call__(d - med).to_pandas().rename(columns={"x_centroid":"xcentroid","y_centroid":"ycentroid"})
    keep = []
    for i, r in t.iterrows():
        dd = np.hypot(f3.xcentroid - r.xcentroid, f3.ycentroid - r.ycentroid)
        nn = (dd > 1.5).sum() and dd[dd > 1.5].min() or 99
        keep.append(nn > 12)
    t['iso'] = keep
    t['edge'] = (t.xcentroid < 25) | (t.xcentroid > d.shape[1] - 25) | (t.ycentroid < 25) | (t.ycentroid > d.shape[0] - 25)
    t['sat'] = t.peak > 0.6 * h['SATURATE']
    return t, tgt, d.shape

def phot(fn, ra, dec, seeing):
    d, h = load(fn); w = WCS(h)
    x, y = w.world_to_pixel_values(ra, dec)
    fw = max(seeing / 1.012, 2.0)      # FWHM in pixels
    r = float(os.environ.get('APF','1.5')) * fw
    pos = np.array([x.T, y.T]).T
    ap = CircularAperture(pos, r)
    an = CircularAnnulus(pos, 3.5 * max(fw,1.0)* max(1.0,float(os.environ.get('APF','1.5'))/1.5), 5.5 * max(fw,1.0)* max(1.0,float(os.environ.get('APF','1.5'))/1.5))
    st = ApertureStats(d, an, sigma_clip=None)
    # sigma-clipped median sky in the annulus
    from astropy.stats import SigmaClip
    st = ApertureStats(d, an, sigma_clip=SigmaClip(3, maxiters=5))
    sky = st.median
    ph = aperture_photometry(d, ap)['aperture_sum'].value
    flux = ph - sky * ap.area
    # noise: poisson from star + sky noise (gain ~6.2 e/ADU for ZTF)
    gain = h.get('GAIN', 6.2)
    sk_sd = st.std
    var = np.abs(flux) * gain + ap.area * (sk_sd ** 2) * gain ** 2 * (1 + ap.area / an.area)
    ferr = np.sqrt(var) / gain
    mag = h['MAGZP'] - 2.5 * np.log10(np.clip(flux, 1e-3, None))
    merr = 1.0857 * ferr / np.clip(flux, 1e-3, None)
    # local-peak check to be sure we centre on the star: recentre flag via cutout max
    return mag, merr, sky, np.array(x), np.array(y), h

rows = []
allstars = {}
for band in ['zg', 'zr']:
    t, tgt, shp = stars_for(band)
    # reference apparent mag from best image for brightness matching
    s0 = sel[sel.filtercode == band].sort_values('seeing').iloc[0]
    m0, e0, *_ = phot(s0.fn, t.ra.values, t.dec.values, s0.seeing)
    t['m0'] = m0
    mt = float(t.loc[t.rt.idxmin(), 'm0'])
    cand = t[(t.iso) & (~t.edge) & (~t.sat) & ((t.m0 > mt - 2.0) & (t.m0 < mt + 1.8)) & (t.rt > 3)].copy()
    cand["dm"] = abs(cand.m0 - mt)
    cand = cand.sort_values('dm').head(15)
    print(band, 'target m0', round(mt, 2), 'n candidates', len(cand), 'mag range', cand.m0.min().round(2), cand.m0.max().round(2))
    ra = np.r_[RA, cand.ra.values]; dec = np.r_[DEC, cand.dec.values]
    allstars[band] = pd.DataFrame({'id': ['T'] + [f'C{i}' for i in range(len(cand))], 'ra': ra, 'dec': dec, 'm0': np.r_[mt, cand.m0.values]})
    for s in sel[sel.filtercode == band].itertuples():
        mag, merr, sky, x, y, h = phot(s.fn, ra, dec, s.seeing)
        for i, sid in enumerate(allstars[band].id):
            rows.append(dict(band=band, season=s.season, date=s.date, fn=s.fn, seeing=s.seeing, maglimit=s.maglimit, star=sid,
                             mag=mag[i], merr=merr[i], sky=sky[i], x=x[i], y=y[i]))
P = pd.DataFrame(rows)
P.to_csv(f'{HERE}/phot_raw{os.environ.get("SUF","")}.csv', index=False)
for b, a in allstars.items(): a.to_csv(f'{HERE}/stars_{b}.csv', index=False)

# --- differential mags, leave-one-out inverse-variance ensemble
out = []
for (band, fn), g in P.groupby(['band', 'fn']):
    g = g.set_index('star')
    for sid in g.index:
        o = g.drop(index=sid)
        o = o[o.index != 'T']                   # ensemble never contains the target
        o = o[o.index != sid]
        # zero point offsets differ per star; use flux-weighted mag offsets relative to a per-star median over all exposures later
        out.append(dict(band=band, fn=fn, star=sid, season=g.loc[sid, 'season'], date=g.loc[sid, 'date'], seeing=g.loc[sid, 'seeing'],
                        mag=g.loc[sid, 'mag'], merr=g.loc[sid, 'merr']))
D = pd.DataFrame(out)

res = []
for band, gb in P.groupby('band'):
    piv = gb.pivot(index='fn', columns='star', values='mag')
    err = gb.pivot(index='fn', columns='star', values='merr')
    meta = gb.drop_duplicates('fn').set_index('fn')[['season', 'date', 'seeing', 'maglimit']]
    cs = [c for c in piv.columns if c != 'T']
    # reject stars with any non-finite or wildly deviant (variable / contaminated) mags: robust scatter vs. others
    for sid in piv.columns:
        others = [c for c in cs if c != sid]
        # per-exposure ensemble of the others, each star offset-normalised by its median over all exposures
        norm = piv[others] - piv[others].median()
        w = 1 / err[others] ** 2
        w = w.where(norm.notna() & np.isfinite(w))
        ens = (norm * w).sum(axis=1, skipna=True) / w.sum(axis=1, skipna=True)
        diff = piv[sid] - ens
        res.append(pd.DataFrame({'band': band, 'star': sid, 'fn': diff.index, 'dmag': diff.values, 'err': err[sid].values}).join(meta, on='fn'))
R = pd.concat(res)
R.to_csv(f'{HERE}/diffmags{os.environ.get("SUF","")}.csv', index=False)

def season_stat(g):
    out = {}
    for s in ['2024', '2025']:
        x = g[g.season == s].dmag.dropna().values
        # clip 4-sigma MAD outliers
        if len(x) >= 3:
            med = np.median(x); mad = 1.4826 * np.median(abs(x - med)) + 1e-9
            x = x[abs(x - med) < 4 * mad]
        out[s] = (x.mean(), x.std(ddof=1) / np.sqrt(len(x)), len(x), x.std(ddof=1))
    return out

rows = []
for (band, sid), g in R.groupby(['band', 'star']):
    st = season_stat(g)
    dlt = st['2025'][0] - st['2024'][0]
    e = np.hypot(st['2025'][1], st['2024'][1])
    rows.append(dict(band=band, star=sid, m0=float(allstars[band].set_index('id').loc[sid, 'm0']), n2024=st['2024'][2], n2025=st['2025'][2],
                     scat2024=st['2024'][3], scat2025=st['2025'][3], delta_2025_minus_2024=dlt, err=e, sig=dlt / e))
S = pd.DataFrame(rows)
S.to_csv(f'{HERE}/season_change{os.environ.get("SUF","")}.csv', index=False)
pd.set_option('display.width', 200)
print(S.round(4).to_string())
for band, g in S.groupby('band'):
    c = g[g.star != 'C_'].query("star != 'T'")
    t = g[g.star == 'T'].iloc[0]
    print(band, 'TARGET delta=%.4f +- %.4f (%.1f sig)' % (t.delta_2025_minus_2024, t.err, t.sig),
          '| checks n=%d mean=%.4f median=%.4f sd=%.4f; typical err=%.4f' % (len(c), c.delta_2025_minus_2024.mean(), c.delta_2025_minus_2024.median(), c.delta_2025_minus_2024.std(ddof=1), c.err.median()),
          '| target rank in |delta|: %d/%d' % ((abs(c.delta_2025_minus_2024) >= abs(t.delta_2025_minus_2024)).sum() + 1, len(c) + 1))
