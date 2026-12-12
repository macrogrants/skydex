"""Persistence (latent image) test, R3 of TESTS_2026-12-12.txt, for the thirteen program-1084 changing sources.
A star that saturates a pixel leaves a latent image at that detector pixel in the following exposures; with equal dither steps inside a
visit the latent images of exposures n+1 and n+2 can fall on one sky position at two pixel positions, so agreement between two detector
positions (R1) does not exclude them (found by the sibling analysis, code p1084x_pop.py).
(a) For every exposure on a change date (all filters): the up to three exposures taken just before it (the field's exposure table ordered
    in time, any filter and program, each start within 25 min of the next) are located; the sky position that the source's detector pixel
    had in each of them is computed from that exposure's WCS for the same detector, and Gaia DR3 stars (any magnitude in the field list,
    G < 21) within 2 arcsec of it are listed with their distance in pixels.  A "hit" is a star within 5 px.
(b) The latent-image list of the sibling analysis (work/transients2/p1084_x/pop_latent.csv: catalogue sources of exposure n+1 within
    1.5 px of the detector pixel of a bright source of exposure n) is matched to each position (0.3 arcsec), per exposure.
(c) Footprint of the varying light: ratio of the change in the 0.4 arcsec aperture to the change in the 0.2 arcsec aperture, both
    corrected to total with the star-derived aperture corrections, so a point source gives 1.0; a latent image (raw ratio about 1.5
    in every filter) gives about 1.5 divided by the raw ratio of stars, which is printed per filter.
(d) For the two positions with nothing on the reference dates: brightest-pixel share of the raw 0.2 arcsec aperture sum on the
    detection exposures (stars 0.29 to 0.34, latent images 0.16 to 0.22 in the sibling analysis).
WCS files and saved cutouts only; no image is read.
usage: p1084b_persist.py -> work/transients2/p1084_b/persistence.csv, persistence_summary.csv, persistence.txt"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, glob, numpy as np, pandas as pd, asdf, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p1084b_lib as B, cls_cover as C
G = pd.read_csv("work/transients2/pfac1084/gaia.csv"); E = pd.read_csv("work/transients2/pfac1084/v2/exposures.csv", dtype={"prog": str}).sort_values("mjd").reset_index(drop=True); idx = {e: i for i, e in enumerate(E.exp)}
LAT = pd.read_csv("work/transients2/p1084_x/pop_latent.csv") if os.path.exists("work/transients2/p1084_x/pop_latent.csv") else None
if LAT is not None: LAT = LAT[LAT.kind == "latent"]
Cn = B.cands(); rows = []; summ = []; L = []; P = lambda s: (L.append(s), print(s, flush=True))
def preceding(exp, n=3):
    out = []; i = idx.get(exp)
    if i is None: return None
    while i > 0 and len(out) < n:
        if (E.mjd[i] - E.mjd[i - 1]) * 1440 > 25: break
        out.append(E.iloc[i - 1]); i -= 1
    return out
for cid in B.IDS:
    sense, rr, cr = B.CFG[cid]; fa = B.forced(cid); f = fa[B.in_range(fa.epoch, cr)]; ra0, dec0 = float(Cn.ra[cid]), float(Cn.dec[cid]); nprev = nfail = nhit = nnear = nnotab = 0; hits = []
    for r in f.itertuples():
        pv = preceding(r.exp)
        if pv is None: nnotab += 1; rows.append(dict(id=cid, exposure=r.name, epoch=r.epoch, status="not checked: exposure not in the field table (program %s)" % r.prog)); continue
        if not pv: rows.append(dict(id=cid, exposure=r.name, epoch=r.epoch, det=int(r.det), status="OK: first exposure after a gap of more than 25 min")); continue
        for k, p in enumerate(pv):
            name = "%s_wfi%02d_%s" % (p.exp, int(r.det), p.filt)
            try:
                with asdf.open(C.wcs_path(p.prog, name)) as af: ra, dec = af["roman"]["wcs_l2"](float(r.x), float(r.y)); ra, dec = float(ra), float(dec)
            except Exception as ex: nfail += 1; rows.append(dict(id=cid, exposure=r.name, epoch=r.epoch, prev=name, status="not checked: %s" % str(ex)[:60])); continue
            s = np.hypot((G.ra - ra) * np.cos(np.radians(dec)), G.dec - dec) * 3600; j = s.idxmin(); nprev += 1; d_px = float(s[j]) / 0.11; hit = d_px < 5; nhit += hit; nnear += float(s[j]) < 2
            moved = 3600 * np.hypot((ra - ra0) * np.cos(np.radians(dec0)), dec - dec0)
            rows.append(dict(id=cid, exposure=r.name, epoch=r.epoch, filt=r.filt, det=int(r.det), x=round(r.x, 1), y=round(r.y, 1), prev=name, steps_back=k + 1, minutes_before=round((r.mjd - p.mjd) * 1440, 1), status="OK", pointing_step_arcsec=round(float(moved), 1),
                             nearest_gaia_px=round(d_px, 1), nearest_gaia_G=round(float(G.gmag[j]), 2), star_within_5px=bool(hit), flux_nJy=round(r.F_ap02, 1)))
            if hit: hits.append("%s (%s, %s) <- %s: G %.1f star %.1f px from the pixel, %d exposure(s) back" % (r.name, r.epoch[5:], r.filt, name, G.gmag[j], d_px, k + 1))
    # (b) sibling latent list
    nlat = 0; latexp = []
    if LAT is not None:
        m = LAT[np.hypot((LAT.ra - ra0) * np.cos(np.radians(dec0)), LAT.dec - dec0) * 3600 < 0.3]; nlat = len(m); latexp = sorted(set(m.exp.astype(str) + " " + m.filt.astype(str)))
    # (c) aperture ratio of the varying light
    ar = []
    for filt, g in fa.groupby("filt"):
        a = g[B.in_range(g.epoch, cr)]; b = g[B.in_range(g.epoch, rr)]
        if not len(a) or not len(b): continue
        d2 = a.F_ap02.mean() - b.F_ap02.mean(); d4 = a.F_ap04.mean() - b.F_ap04.mean(); e2 = np.hypot(a.E_ap02.mean() / np.sqrt(len(a)), b.E_ap02.mean() / np.sqrt(len(b))); e4 = np.hypot(a.E_ap04.mean() / np.sqrt(len(a)), b.E_ap04.mean() / np.sqrt(len(b)))
        if d2 > 4 * e2: ar.append((filt, d4 / d2, (d4 / d2) * np.hypot(e4 / max(abs(d4), 1e-9), e2 / d2), float((g.apc02 / g.apc04).median())))
    # (d) brightest-pixel share for new sources
    share = []
    if cid in ("P1084_T71", "P1084_T73"):
        for r in f.itertuples():
            for t in B.TAGS:
                q = B.W + "cls/%s/cut/%s/%s.npz" % (t, cid, r.name)
                if not os.path.exists(q): continue
                z = np.load(q, allow_pickle=True); img = z["data"].astype(float); x = 60 + z["xy"][0] - z["x0y0"][0]; y = 60 + z["xy"][1] - z["x0y0"][1]; yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]; rr_ = np.hypot(xx - x, yy - y)
                bkg = np.nanmedian(img[(rr_ > 6) & (rr_ < 12)]); ap = rr_ < 0.2 / 0.11; v = img[ap] - bkg
                if r.F_ap02 > 4 * r.E_ap02 and v.sum() > 0: share.append((r.filt, float(v.max() / v.sum())))
                break
    summ.append(dict(id=cid, n_change_exposures=len(f), n_preceding_checked=nprev, n_not_checked=nfail + nnotab, n_star_within_5px=nhit, n_star_within_2arcsec=nnear, n_in_sibling_latent_list=nlat, latent_list_exposures="; ".join(latexp),
                     n_filters_broad=int(sum(1 for a, b, c, d in ar if b - 1.25 > 3 * c)), n_filters_ratio=len(ar), aperture_ratio_04_02="; ".join("%s %.2f +- %.2f (stars raw %.2f)" % (a.upper(), b, c, d) for a, b, c, d in ar), brightest_pixel_share="; ".join("%s %.2f" % (a.upper(), b) for a, b in share)))
    P("%s: %d change-date exposures; %d preceding exposures checked, %d not checked; star within 5 px of the source's pixel in a preceding exposure: %d (within 2 arcsec: %d); rows in the sibling latent list: %d" % (cid, len(f), nprev, nfail + nnotab, nhit, nnear, nlat))
    for h in hits: P("     " + h)
    if latexp: P("     latent list: " + "; ".join(latexp))
    P("     varying light, 0.4/0.2 arcsec aperture ratio (point source = 1): " + ("; ".join("%s %.2f +- %.2f" % (a.upper(), b, c) for a, b, c, d in ar) or "not measured") + ("; brightest-pixel share: " + ", ".join("%s %.2f" % (a.upper(), b) for a, b in share) if share else ""))
pd.DataFrame(rows).to_csv(B.OUT + "persistence.csv", index=False); pd.DataFrame(summ).to_csv(B.OUT + "persistence_summary.csv", index=False); open(B.OUT + "persistence.txt", "w").write("\n".join(L) + "\n")
