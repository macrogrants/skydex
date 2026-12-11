
"""Automatic vetting for single-dip candidates: population screening, light-curve checks,
pixel-level (difference-image) centroid test and Gaia DR3 binarity checks."""
import os, urllib.request, numpy as np, pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u
from scipy.stats import poisson

def hlsp_url(tic, s, kind="lc"):
    t = f"{int(tic):016d}"
    return (f"https://archive.stsci.edu/hlsps/tess-spoc/s{s:04d}/target/{t[0:4]}/{t[4:8]}/{t[8:12]}/{t[12:16]}/"
            f"hlsp_tess-spoc_tess_phot_{t}-s{s:04d}_tess_v1_{kind}.fits")

def fetch(tic, s, kind, folder):
    os.makedirs(folder, exist_ok=True); p = f"{folder}/{int(tic)}_s{s:03d}_{kind}.fits"
    if not os.path.exists(p): open(p, "wb").write(urllib.request.urlopen(hlsp_url(tic, s, kind), timeout=90).read())
    return p

# ---------- 1. population screen (needs the whole sector's results) ----------
def screen(ok):
    ok = ok.copy()
    mod = ok[ok.snr > 5].copy(); mod["tb"] = (mod.tc/0.2).round()
    cnt = mod.groupby(["cam","ccd","tb"]).size()
    base = cnt.groupby(level=[0,1]).median()
    hot = set(cnt[cnt >= np.maximum(5, 4*base.reindex(cnt.index.droplevel(2)).values)].index)
    ok["tb"] = (ok.tc/0.2).round()
    ok["common_time"] = [((c,d,b) in hot) or ((c,d,b-1) in hot) or ((c,d,b+1) in hot) for c,d,b in zip(ok.cam, ok.ccd, ok.tb)]
    cand = ok[(ok.snr >= 7) & (ok.depth < 0.01) & (ok.width >= 0.3)].copy()
    cand["one_off"] = cand.rep_snr < 0.6
    m5 = ok[ok.snr > 5]
    span = ok.groupby(["cam","ccd"]).tc.agg(lambda x: x.max()-x.min())
    exp = (m5.groupby(["cam","ccd"]).size()*0.6/span).rename("expected")
    cand = cand.join(exp, on=["cam","ccd"])
    cand["n_same_time"] = [int(((m5.cam==r.cam)&(m5.ccd==r.ccd)&(np.abs(m5.tc-r.tc)<0.3)&(m5.tic!=r.tic)).sum()) for r in cand.itertuples()]
    cand["same_time_excess"] = cand.n_same_time > poisson.ppf(0.999, cand.expected)
    def nb(r):
        dd = np.hypot((m5.ra-r.ra)*np.cos(np.radians(r.dec)), m5.dec-r.dec)*60
        return int(((dd < 2) & (np.abs(m5.tc-r.tc) < 0.3) & (m5.tic != r.tic)).sum())
    cand["n_blend"] = [nb(r) for r in cand.itertuples()]
    cand["near_dump"] = cand.dist_dump < 0.5
    cand["comet_shape"] = (cand["skew"] > 0) & (cand.dchi2 > 4)
    cand["pass_screen"] = cand.one_off & ~cand.common_time & ~cand.same_time_excess & (cand.n_blend == 0) & ~cand.near_dump
    return cand

# ---------- 2. light-curve checks ----------
def lc_checks(p, tc, width):
    with fits.open(p, memmap=False) as h:
        d = h[1].data
        t = np.array(d["TIME"], float); q = np.array(d["QUALITY"]); f = np.array(d["PDCSAP_FLUX"], float)
        c1 = np.array(d["MOM_CENTR1"], float); c2 = np.array(d["MOM_CENTR2"], float); bkg = np.array(d["SAP_BKG"], float)
    dumps = t[(q & 32) > 0]; m = np.isfinite(t) & np.isfinite(f) & (q == 0)
    tt = t[m]; g = np.where(np.diff(tt) > 0.5)[0]
    edges = np.concatenate([[tt[0]], tt[g], tt[g+1], [tt[-1]]]); half = width/2
    inw = m & (np.abs(t-tc) < half); outw = m & (np.abs(t-tc) > half+0.5) & (np.abs(t-tc) < half+3)
    def shift(c):
        cc = c[m]; s = 1.4826*np.nanmedian(np.abs(cc-np.nanmedian(cc)))
        if not (inw.sum() > 3 and outw.sum() > 10 and s > 0): return np.nan
        return float((np.nanmedian(c[inw]) - np.nanmedian(c[outw])) / (s/np.sqrt(inw.sum())))
    return dict(dist_edge=float(np.min(np.abs(edges-tc)) - half), dump_in=bool(np.any(np.abs(dumps-tc) < half+0.25)),
                cen1_sig=shift(c1), cen2_sig=shift(c2), bkg_sig=shift(bkg))

# ---------- 3. pixel-level difference-image test ----------
def _centroid(img, cx, cy, box=2):
    y0, y1, x0, x1 = max(cy-box,0), cy+box+1, max(cx-box,0), cx+box+1
    sub = np.clip(img[y0:y1, x0:x1], 0, None); yy, xx = np.mgrid[y0:y1, x0:x1]
    s = sub.sum(); return ((xx*sub).sum()/s, (yy*sub).sum()/s) if s > 0 else (np.nan, np.nan)

def pixel_check(tp_path, tc, half_in, ra, dec, nb=None, nboot=200):
    """Shift of the difference-image centroid from the normal-image centroid (arcsec), its bootstrap sigma,
    and the shift projected toward the closest neighbour able to mimic the dip."""
    with fits.open(tp_path) as h:
        d = h[1].data; w = WCS(h[2].header); t = d["TIME"]; F = d["FLUX"]; q = d["QUALITY"]
    good = (q==0) & np.isfinite(t) & np.all(np.isfinite(F.reshape(len(t),-1)), axis=1)
    inn = good & (np.abs(t-tc) < half_in); out = good & (np.abs(t-tc) > half_in+0.25) & (np.abs(t-tc) < half_in+1.0)
    if inn.sum() < 4 or out.sum() < 15: return dict(pix_shift=np.nan, pix_sig=np.nan, pix_nsig=np.nan, pix_toward_nb=np.nan, nb_tic=None, nb_sep=np.nan)
    oot = np.median(F[out], axis=0); diff = oot - np.median(F[inn], axis=0)
    cy, cx = np.unravel_index(np.nanargmax(oot), oot.shape)
    co = np.array(_centroid(oot, cx, cy)); cd = np.array(_centroid(diff, cx, cy))
    rng = np.random.default_rng(0); ii, oo = np.where(inn)[0], np.where(out)[0]; bs = []
    for _ in range(nboot):
        di = np.median(F[rng.choice(oo, len(oo))], axis=0) - np.median(F[rng.choice(ii, len(ii))], axis=0)
        bs.append(_centroid(di, cx, cy))
    bs = np.array(bs).reshape(-1, 2)
    sig = float(np.nanstd(np.linalg.norm(bs - np.nanmean(bs, axis=0), axis=1))*21) if len(bs) > 2 else np.nan
    v = (cd - co); shift = float(np.linalg.norm(v)*21)
    out_d = dict(pix_shift=shift, pix_sig=sig, pix_nsig=shift/sig if sig > 0 else np.nan, pix_toward_nb=np.nan, nb_tic=None, nb_sep=np.nan)
    if nb is not None and len(nb):
        tx, ty = w.world_to_pixel(SkyCoord(ra*u.deg, dec*u.deg))
        n0 = nb.iloc[0]; nx, ny = w.world_to_pixel(SkyCoord(n0.ra*u.deg, n0.dec*u.deg))
        to = np.array([nx-tx, ny-ty]); L = np.linalg.norm(to)
        if L > 0: out_d.update(pix_toward_nb=float(v@to/L*21), nb_tic=int(n0.ID), nb_sep=float(L*21))
    return out_d

def mimicking_neighbours(ra, dec, tmag, depth, radius_arcsec=63):
    from astroquery.mast import Catalogs
    c = SkyCoord(ra*u.deg, dec*u.deg)
    nb = Catalogs.query_region(c, radius=radius_arcsec*u.arcsec, catalog="Tic").to_pandas()
    nb["sep"] = SkyCoord(nb.ra.values*u.deg, nb.dec.values*u.deg).separation(c).arcsec
    nb = nb[nb.sep > 1]
    nb["needed"] = depth/10**(-0.4*(nb.Tmag - tmag))
    return nb[nb.needed <= 1].sort_values("sep")

# ---------- 4. Gaia DR3 ----------
def gaia_check(ra, dec, gaia_id):
    from astroquery.mast import Catalogs
    g = Catalogs.query_region(SkyCoord(ra*u.deg, dec*u.deg), radius=10*u.arcsec, catalog="Gaia", version=3).to_pandas()
    g = g[g.source_id.astype(str) == str(gaia_id)]
    if not len(g): return dict(ruwe=np.nan, rv_pvalue=np.nan, rv_spread=np.nan, nss=np.nan)
    r = g.iloc[0]
    return dict(ruwe=float(r.ruwe), rv_pvalue=float(r.rv_chisq_pvalue) if pd.notna(r.rv_chisq_pvalue) else np.nan,
                rv_spread=float(r.rv_amplitude_robust) if pd.notna(r.rv_amplitude_robust) else np.nan, nss=int(r.non_single_star))

def verdict(r):
    why = []
    if not (r.dist_edge > 0.5): why.append("next to data gap")
    if r.dump_in: why.append("thruster firing inside dip")
    if abs(r.cen1_sig) >= 5 or abs(r.cen2_sig) >= 5: why.append("star position shifts in dip")
    if abs(r.bkg_sig) >= 5: why.append("sky background changes in dip")
    if r.contratio > 0.1: why.append("over 10% light from neighbours")
    if r.lumclass != "DWARF": why.append("giant or unclassified star")
    if bool(getattr(r, "pix_flag", False)): why.append(f"dimming offset {r.pix_shift:.0f}\" (planted-dip median {r.inj_shift_median:.0f}\")")
    if (pd.notna(getattr(r, "onset_frac", np.nan)) and r.onset_frac >= 2.0) or (pd.notna(getattr(r, "sap_step", np.nan)) and abs(r.sap_step) >= 1.2):
        why.append("sudden onset or raw-flux step (detector dropout)")
    if pd.notna(r.ruwe) and r.ruwe >= 1.4: why.append(f"Gaia RUWE {r.ruwe:.2f}")
    if pd.notna(r.rv_pvalue) and r.rv_pvalue < 0.01: why.append("Gaia radial velocity varies")
    if pd.notna(r.nss) and r.nss > 0: why.append("Gaia non-single star")
    return "; ".join(why) if why else "passes all checks"


def pixel_check_calibrated(tp_path, tc, half_in, ra, dec, nb=None, n_null=16):
    """Same test at the real dip time and at n_null fake times in the same sector; the real shift is judged
    against the fake ones, which carry the same pointing drift and noise but no event."""
    real = pixel_check(tp_path, tc, half_in, ra, dec, nb)
    with fits.open(tp_path) as h:
        t = h[1].data["TIME"]; q = h[1].data["QUALITY"]
    tt = t[(q == 0) & np.isfinite(t)]
    cands = np.linspace(tt.min()+1.5, tt.max()-1.5, 60)
    cands = [c for c in cands if abs(c-tc) > 2]
    rng = np.random.default_rng(1); picks = rng.choice(cands, min(n_null, len(cands)), replace=False)
    null = []; toward = []
    for c in picks:
        r = pixel_check(tp_path, c, half_in, ra, dec, nb, nboot=0) if False else pixel_check(tp_path, c, half_in, ra, dec, nb, nboot=30)
        if np.isfinite(r["pix_shift"]): null.append(r["pix_shift"]); toward.append(r["pix_toward_nb"])
    null = np.array(null)
    real["pix_null_median"] = float(np.median(null)) if len(null) else np.nan
    real["pix_null_frac_ge"] = float(np.mean(null >= real["pix_shift"])) if len(null) else np.nan   # fraction of fake epochs with as large a shift
    real["pix_flag"] = bool(len(null) >= 8 and real["pix_null_frac_ge"] <= 1/len(null) and real["pix_shift"] > 2*np.median(null))
    return real


def pixel_check_injected(tp_path, tc, half_in, ra, dec, depth, nb=None, n_inj=16):
    """Plant a dip of the measured depth on the whole target image (all pixels scaled) at fake times, measure the
    same shift; if the target were the source the real shift should look like these. Returns the real result plus
    the injected shifts' median and the fraction of injections with a shift (toward the neighbour) as large."""
    real = pixel_check(tp_path, tc, half_in, ra, dec, nb)
    with fits.open(tp_path) as h:
        hd = fits.HDUList([fits.PrimaryHDU(header=h[0].header), h[1].copy(), h[2].copy()])
    t = hd[1].data["TIME"]; q = hd[1].data["QUALITY"]; F0 = np.array(hd[1].data["FLUX"])
    tt = t[(q == 0) & np.isfinite(t)]
    cands = [c for c in np.linspace(tt.min()+1.5, tt.max()-1.5, 80) if abs(c-tc) > 2]
    picks = np.random.default_rng(2).choice(cands, min(n_inj, len(cands)), replace=False)
    sh, tw = [], []
    tmp = tp_path.replace(".fits", "_inj.fits")
    for c in picks:
        F = F0.copy(); m = np.abs(t-c) < half_in*1.6
        F[m] = F[m]*(1-depth)
        hd[1].data["FLUX"] = F; hd.writeto(tmp, overwrite=True)
        r = pixel_check(tmp, c, half_in, ra, dec, nb, nboot=0)
        if np.isfinite(r["pix_shift"]): sh.append(r["pix_shift"]); tw.append(r["pix_toward_nb"])
    os.remove(tmp)
    sh, tw = np.array(sh), np.array(tw)
    real["inj_shift_median"] = float(np.median(sh)) if len(sh) else np.nan
    real["inj_frac_ge"] = float(np.mean(sh >= real["pix_shift"])) if len(sh) else np.nan
    real["inj_toward_max"] = float(np.nanmax(tw)) if len(tw) and np.isfinite(tw).any() else np.nan
    real["pix_flag"] = bool(len(sh) >= 8 and real["inj_frac_ge"] == 0 and real["pix_shift"] > 2*real["inj_shift_median"])
    return real


def onset_check(p, tc, width, depth):
    """Fraction of the dip depth reached within 1 hour of its onset (abrupt drops = detector sensitivity dropouts),
    and the step in raw (SAP) flux between the day before and the day after the dip."""
    with fits.open(p, memmap=False) as h:
        d = h[1].data; t = np.array(d["TIME"], float); q = np.array(d["QUALITY"])
        f = np.array(d["PDCSAP_FLUX"], float); s = np.array(d["SAP_FLUX"], float)
    m = np.isfinite(t) & np.isfinite(f) & (q == 0); t, f, s = t[m], f[m]/np.nanmedian(f[m]), s[m]/np.nanmedian(s[m])
    w = (t > tc - width) & (t < tc + width)
    if w.sum() < 6: return dict(onset_frac=np.nan, sap_step=np.nan)
    dt = np.median(np.diff(t)); k = max(1, int(round((1/24)/dt)))     # cadences per hour
    tw, fw = t[w], f[w]
    kk = max(1, k//2); sm = np.convolve(fw, np.ones(kk)/kk, mode="valid")
    drops = sm[:-k] - sm[k:]
    onset = float(np.nanmax(drops)/depth) if len(drops) else np.nan
    pre = s[(t > tc - width/2 - 1.0) & (t < tc - width/2)]; post = s[(t > tc + width/2) & (t < tc + width/2 + 1.0)]
    step = float((np.nanmedian(pre) - np.nanmedian(post))/depth) if len(pre) > 5 and len(post) > 5 else np.nan
    return dict(onset_frac=onset, sap_step=step)
