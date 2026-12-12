"""Latent-image (persistence) test, predecessor-exposure form (AGENTS_COMMON.md, section of 2026-12-12 04:30 UTC;
after code/transients2/21_latent_check.py).  For every exposure-detector that covers a candidate position, the detector
pixel of the position is computed; the one and two exposures taken just before it ON THE SAME DETECTOR (any filter, any
pointing of the field's exposure set, at most 120 min earlier) are looked up, and the test lists what sat on that pixel
in them: (a) sources of the predecessor's L4 catalogue within 6 px (and the brightest within 40 px), (b) 2MASS stars
projected through the predecessor's WCS fit within 10 px (these cover stars too saturated to be catalogued well).
Also recorded: in which exposures of each filter the candidate itself is catalogued (signature: absent in exposure 1 of a
visit, present in 2 and 3).
usage: 13_latent.py <field> <csv with cid,ra,dec> [out_tag]
writes work/irvar/cand/<field>_latent_<tag>.csv (one row per candidate-exposure-predecessor) and _summary.csv
verdict per candidate:  clear      no star brighter than AB 18 within 6 px (L4) or 2MASS star within 10 px in any predecessor
                        clear(bright predecessor, latent<2% of flux)  such a star was there, but the expected latent
                                   (1.2e-4 of its flux, x0.19 two exposures back) is below 2% of the candidate's own flux,
                                   or the star on the pixel was the candidate itself (no dither between the exposures)
                        LATENT?    another star in a predecessor whose expected latent is at least 2% of the candidate flux
                        unchecked  number of covering exposures that have no predecessor in the field's exposure set
"""
import sys, os, re, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, arch

field = sys.argv[1]; K = pd.read_csv(sys.argv[2]); tag = sys.argv[3] if len(sys.argv) > 3 else "cand"
z = dict(np.load(os.path.join(W, "master", field + "_wcsfit.npz"), allow_pickle=True))
det = np.array([int(re.search(r"wfi(\d+)", f).group(1)) for f in z["fname"]])
T = arch.load(field, "tmass"); tm = np.fmin(np.where(np.isfinite(T.m_H), T.m_H, 99), np.where(np.isfinite(T.m_K), T.m_K, 99)); tj = T.m_J.values
T = T[(tm < 14.0) | (tj < 15.0)]; tmb = np.fmin(np.fmin(np.where(np.isfinite(T.m_H), T.m_H, 99), np.where(np.isfinite(T.m_K), T.m_K, 99)), np.where(np.isfinite(T.m_J), T.m_J, 99))


def pix(k, ra, dec):
    u = (np.atleast_1d(ra) - z["rc"][k]) * np.cos(np.radians(z["dc"][k])) * 20.0; v = (np.atleast_1d(dec) - z["dc"][k]) * 20.0
    A = np.array([u ** a * v ** b for a in range(4) for b in range(4 - a)]).T
    return A @ z["cx"][k], A @ z["cy"][k]


@functools.lru_cache(maxsize=64)
def cat(fname):
    c = pd.read_parquet(os.path.join(W, "l4", field, fname + ".parquet"), columns=["ra_psf", "dec_psf", "x_psf", "y_psf", "x_centroid", "y_centroid", "psf_flux", "kron_flux", "segment_flux", "aper08_flux", "image_flags"])
    x = np.where(np.isfinite(c.x_psf.values), c.x_psf.values, c.x_centroid.values); y = np.where(np.isfinite(c.y_psf.values), c.y_psf.values, c.y_centroid.values)
    fl = np.nanmax(np.c_[c.psf_flux.values, c.kron_flux.values, c.segment_flux.values, c.aper08_flux.values].astype(float), axis=1)
    return x, y, fl, c.ra_psf.values, c.dec_psf.values


rows = []
for r in K.itertuples():
    ks = np.flatnonzero((np.abs(z["dc"] - r.dec) < 0.12) & (np.abs((z["rc"] - r.ra) * np.cos(np.radians(r.dec))) < 0.12))
    for k in ks:
        x, y = pix(k, r.ra, r.dec); x, y = float(x[0]), float(y[0])
        if not (0 < x < 4087 and 0 < y < 4087): continue
        cx, cy, cf, cra, cdec = cat(z["fname"][k])
        dd = sph_sep_arcsec(cra, cdec, r.ra, r.dec); j = np.nanargmin(dd) if len(dd) else -1
        own = float(cf[j]) if j >= 0 and dd[j] < 0.15 else np.nan
        same = np.flatnonzero((det == det[k]) & (z["mjd"] < z["mjd"][k] - 1e-6)); same = same[np.argsort(-z["mjd"][same])]
        tprev = np.unique(z["mjd"][same])[::-1][:2]; got = 0
        for back, tp in enumerate(tprev, 1):
            dt = (z["mjd"][k] - tp) * 1440.0
            if dt > 120: continue
            p = same[z["mjd"][same] == tp][0]; got += 1
            px, py, pf, pra, pdec = cat(z["fname"][p]); d = np.hypot(px - x, py - y)
            n6 = d < 6; n40 = d < 40
            # is the bright source on that pixel the candidate itself (no dither between the two exposures)?
            jb = np.flatnonzero(n6)[np.nanargmax(pf[n6])] if n6.any() and np.isfinite(pf[n6]).any() else -1
            selfsrc = bool(jb >= 0 and sph_sep_arcsec(pra[jb], pdec[jb], r.ra, r.dec) < 0.5)
            fpred = float(np.nanmax(pf[n6])) if jb >= 0 else 0.0
            tx, ty = pix(p, T.ra.values, T.dec.values); td = np.hypot(tx - x, ty - y); t10 = td < 10
            if t10.any():
                jt = np.flatnonzero(t10)[np.argmin(tmb[t10])]
                if sph_sep_arcsec(T.ra.values[jt], T.dec.values[jt], r.ra, r.dec) < 1.0: selfsrc = True
                else: selfsrc = False if jb < 0 else selfsrc
                fpred = max(fpred, 10 ** (-0.4 * (tmb[jt] + 1.4 - 31.4)))           # 2MASS magnitude as AB flux (H + 1.4)
            lat = 1.2e-4 * (0.19 if back == 2 else 1.0) * fpred                   # expected latent flux (AGENTS_COMMON.md)
            rows.append(dict(cid=r.cid, exp=z["fname"][k], filt=z["filt"][k], det=int(det[k]), x=round(x, 1), y=round(y, 1), mjd=z["mjd"][k], own_nJy=own,
                             prev=z["fname"][p], prev_filt=z["filt"][p], back=back, min_before=round(dt, 1),
                             n6=int(n6.sum()), ab6=round(float(ab(np.nanmax(pf[n6]))), 2) if n6.any() and np.nanmax(pf[n6]) > 0 else np.nan,
                             ab40=round(float(ab(np.nanmax(pf[n40]))), 2) if n40.any() and np.nanmax(pf[n40]) > 0 else np.nan,
                             tm10=int(t10.sum()), tm10_mag=round(float(tmb[t10].min()), 2) if t10.any() else np.nan,
                             self_on_pixel=selfsrc, latent_nJy=round(lat, 2), latent_frac=round(lat / own, 5) if np.isfinite(own) and own > 0 else np.nan))
        if got == 0:
            rows.append(dict(cid=r.cid, exp=z["fname"][k], filt=z["filt"][k], det=int(det[k]), x=round(x, 1), y=round(y, 1), mjd=z["mjd"][k], own_nJy=own, prev="", back=0))
O = pd.DataFrame(rows); CD = os.path.join(W, "cand")
O.to_csv(os.path.join(CD, "%s_latent_%s.csv" % (field, tag)), index=False)
S = []
for cid, g in O.groupby("cid", sort=False):
    e = g.drop_duplicates("exp"); ndet = int(np.isfinite(e.own_nJy).sum()); nun = int((g.back == 0).sum())
    gg = g[g.back > 0]; hit = gg[((gg.ab6 < 18.0) | (gg.tm10 > 0))]; hitdet = hit[np.isfinite(hit.own_nJy)]
    other = hitdet[~hitdet.self_on_pixel.astype(bool)]; maxfrac = float(np.nanmax(gg.latent_frac)) if len(gg) and np.isfinite(gg.latent_frac).any() else 0.0
    mfo = float(np.nanmax(other.latent_frac)) if len(other) and np.isfinite(other.latent_frac).any() else 0.0
    # signature: per filter, detected-exposure pattern in time order
    pat = " ".join("%s:%s" % (f, "".join("1" if np.isfinite(v) else "0" for v in ee.sort_values("mjd").own_nJy)) for f, ee in e.groupby("filt"))
    S.append(dict(cid=cid, n_exp=len(e), n_det=ndet, n_pairs=len(gg), n_unchecked_exp=nun, n_bright_pred=len(hit), n_bright_pred_where_detected=len(hitdet),
                  min_ab6=gg.ab6.min() if len(gg) else np.nan, min_tm10=gg.tm10_mag.min() if len(gg) else np.nan, min_ab40=gg.ab40.min() if len(gg) else np.nan, pattern=pat,
                  n_bright_pred_other_star=len(other), max_latent_frac=round(maxfrac, 5), max_latent_frac_other_star=round(mfo, 5),
                  verdict="LATENT?" if (len(other) and mfo >= 0.02) else (("clear" if not len(hitdet) else "clear(bright predecessor, latent<2% of flux)") if len(gg) and nun == 0 else ("clear(%d unchecked)" % nun if len(gg) else "unchecked"))))
S = pd.DataFrame(S); S.to_csv(os.path.join(CD, "%s_latent_%s_summary.csv" % (field, tag)), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_colwidth", 90)
print(S.to_string(index=False)); print(S.verdict.str.replace(r"\(.*", "", regex=True).value_counts().to_string())
