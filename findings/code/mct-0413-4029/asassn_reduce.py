"""ASAS-SN Sky Patrol V3 differential photometry: asassn_nightly.csv and asassn_mct0413_comparison_steps.csv.

Usage:  uv run --with numpy --with pandas python asassn_reduce.py RAW_DIR [OUT_DIR]
Dependencies: numpy, pandas. Needs RAW_DIR (not in this folder, 86 MB): the Sky Patrol V3 light curve of each target and
of its comparison stars as lc_<star_id>.csv, plus <star>_sel.json (target star_id, comps, target_fields) and
MCT0413_comp_candidates.csv (star_id, mag, G, bp_rp of every candidate comparison).
What is downloaded: the public Sky Patrol V3 service (https://asassn-v3.ifa.hawaii.edu, no account) was queried with
GET /v3/r/<release>/stars/<star_id>/lc?aperture=default&band=all&cols=lean&coverage=available&error_model=legacy&
exclude_quality=0&fields=all&format=csv&rows=all   for the target and for up to 50 comparison stars per target (catalogue
mag within 0.8 of the target, 3-40 arcmin away, no other mag<18 star within 45 arcsec, >= 500 g epochs, same field),
one request every few seconds with a generic client name. Release 85548276addd484b (serve id db0f41e10a70de2f).
Cite: Shappee et al. (in prep.), Kochanek et al. 2017 (PASP 129, 104502), Shappee et al. 2014 (ApJ 788, 48).

Method. Keep quality == 0, detected == 1, flux_err > 0, in the target's field. Flux of every star is divided by its own
median in that band and camera. For each image (camera, image number) the target (or comparison star under test) is
divided by the median of the OTHER comparison stars (leave-one-out ensemble, at least 5 of them present). Images are
averaged by night (night = floor(bjd - 0.3)). rel_flux is that nightly mean: 1.0 = the camera's own median level, a
fade of x mag appears as rel_flux lower by a factor 10^(-0.4 x).
Step (MCT 0413, g, camera bl only): median nightly rel_flux in 2018.91-2019.30 against 2018.50-2018.86 (at least 8
nights each), for the target and for every comparison star with its own leave-one-out ensemble. Error 1.0857*1.2533*
hypot of the two robust (1.4826 MAD) standard errors of the median.
"""
import json
import sys
import numpy as np
import pandas as pd

OBJ = {'MCT0413': 'MCT 0413-4029', 'J0013': 'WD J0013-7518'}


def jd2yr(jd):
    return 2000.0 + (jd - 2451545.0) / 365.25


def load(raw, star_id, field):
    d = pd.read_csv(f'{raw}/lc_{star_id}.csv', comment='#')
    d = d[(d.field == field) & (d.quality == 0) & (d.detected == 1) & (d.flux_err > 0)].copy()
    d['yr'] = jd2yr(d.bjd)
    d['night'] = np.floor(d.bjd - 0.3).astype(int)
    return d[['bjd', 'yr', 'night', 'flux', 'flux_err', 'camera', 'image_num', 'band', 'limit']]


def nightly(d, col='rel'):
    g = d.groupby('night')
    return pd.DataFrame({'yr': g.yr.mean(), 'f': g[col].mean(), 'n': g[col].size()})


def rel_series(raw, obj, field, band, camera=None):
    """Return {star_id: DataFrame indexed by (camera, image_num) with r = flux / own median}, target id."""
    sel = json.load(open(f'{raw}/{obj}_sel.json'))
    tid = sel['target']['star_id']
    rel = {}
    for s in [tid] + sel['comps']:
        d = load(raw, s, field)
        if len(d) <= 200:
            continue
        x = d[d.band == band].copy()
        if camera is not None:
            x = x[x.camera == camera].copy()
        if len(x) < 100:
            continue
        x['r'] = x.flux / (x.groupby('camera').flux.transform('median') if camera is None else x.flux.median())
        rel[s] = x.set_index(['camera', 'image_num'] if camera is None else 'image_num')
    return rel, tid


def corrected(rel, s, comps_all):
    comps = [c for c in comps_all if c != s]
    allc = pd.concat({c: rel[c].r for c in comps}, axis=1)
    zp = allc.median(axis=1)
    nz = allc.notna().sum(axis=1)
    x = rel[s].copy()
    x['rel'] = x.r / zp.reindex(x.index).values
    return x[nz.reindex(x.index).values >= 5]


def main(raw, out='.'):
    rows = []
    for obj in ('MCT0413', 'J0013'):
        sel = json.load(open(f'{raw}/{obj}_sel.json'))
        fields = ['F0418-42_2302'] if obj == 'MCT0413' else ['F0027-74_2726', 'F2359-74_2783']
        for field in fields:
            for band in ('V', 'g'):
                rel, tid = rel_series(raw, obj, field, band)
                comps = [s for s in rel if s != tid]
                if tid not in rel or len(comps) < 5:
                    continue
                x = corrected(rel, tid, comps).reset_index()
                for cam, xc in x.groupby('camera'):
                    n = nightly(xc)
                    for night, r in n.iterrows():
                        rows.append(dict(star=OBJ[obj], field=field, band=band, camera=cam, night_jd=int(night),
                                         decimal_year=round(float(r.yr), 5), rel_flux=round(float(r.f), 6), n_images=int(r.n),
                                         n_comp_stars=len(comps)))
    pd.DataFrame(rows).to_csv(f'{out}/asassn_nightly.csv', index=False)
    # ---- MCT 0413 step, g band, camera bl
    sel = json.load(open(f'{raw}/MCT0413_sel.json'))
    field = sel['target_fields'][0]
    cand = pd.read_csv(f'{raw}/MCT0413_comp_candidates.csv').drop_duplicates('star_id').set_index('star_id')
    rel, tid = rel_series(raw, 'MCT0413', field, 'g', camera='bl')
    comps = [s for s in rel if s != tid]
    out_rows = []
    for s in comps:
        x = corrected(rel, s, comps)
        n = nightly(x.reset_index())
        a = n[(n.yr >= 2018.50) & (n.yr < 2018.86)].f
        b = n[(n.yr >= 2018.91) & (n.yr < 2019.30)].f
        if len(a) < 8 or len(b) < 8:
            continue
        st = -2.5 * np.log10(np.median(b) / np.median(a))
        e = 1.0857 * 1.2533 * np.hypot(1.4826 * np.median(np.abs(a - a.median())) / np.sqrt(len(a)) / a.median(),
                                       1.4826 * np.median(np.abs(b - b.median())) / np.sqrt(len(b)) / b.median())
        out_rows.append(dict(star_id=s, asassn_mag=float(cand.mag.get(s, np.nan)),
                             gaia_g=float(cand.G.get(s, np.nan)), gaia_bp_rp=float(cand.bp_rp.get(s, np.nan)),   # catalogue values, unrounded
                             step_mag=round(float(st), 5), step_err=round(float(e), 5), n_nights_before=len(a), n_nights_after=len(b)))
    pd.DataFrame(out_rows).to_csv(f'{out}/asassn_mct0413_comparison_steps.csv', index=False)
    print('wrote', len(rows), 'nightly rows and', len(out_rows), 'comparison steps')


if __name__ == '__main__':
    main(sys.argv[1], *(sys.argv[2:3] or ['.']))
