"""DECam differential photometry of WD J0445-3855 (Gaia DR4 4818044770206932864) from public NOIRLab InstCal images.

Usage (each step reads and writes files in the work folder, default ./decam_work):
  uv run --with requests --with pandas --with numpy --with astropy python decam_photometry.py find      # image list from the archive
  uv run --with requests --with pandas --with numpy --with astropy python decam_photometry.py cutouts   # download +-667 px cutouts
  uv run --with requests --with pandas --with numpy python decam_photometry.py gaia                     # comparison-star catalogue
  uv run --with pandas --with numpy --with astropy python decam_photometry.py expo                      # header table of the cutouts
  uv run --with pandas --with numpy --with astropy --with photutils python decam_photometry.py aperture # aperture fluxes
  uv run --with pandas --with numpy python decam_photometry.py offsets                                  # writes the two CSVs of this folder

Steps find, cutouts and gaia need network access (NOIRLab Astro Data Archive: astroarchive.noirlab.edu; the Gaia DR3
catalogue through the Gaia archive TAP service). Steps expo, aperture and offsets work on local files only. The
cutouts (a few hundred MB for the whole list, they are not part of this folder) are deleted after the aperture step.

What it does
  find      Simple Image Access (vohdu) query at the target position for DECam InstCal images and their data-quality masks.
            Every CCD image that covers the position is listed; masks are matched to images by exposure and HDU number.
  cutouts   For every exposure the InstCal image HDU and its mask HDU are fetched through the archive's HDU retrieval URL and
            cropped to 1334 x 1334 pixels (about 6 arcmin) around the target. The processing version with the lowest priority
            number (v1, a1, ls9, vx, v2, ibis1; d1 = early community pipeline) is used, a neighbouring HDU number is tried when
            the target falls off the chip, and exposures where the target is within 8 px of the edge are skipped.
  gaia      Gaia DR3 sources (G < 21) within 4.2 arcmin of the target: positions, proper motions, colours, RUWE.
  expo      One row per cutout from the FITS headers (MJD, exposure time, airmass, seeing, CCD number, saturation, gain).
  aperture  Forced circular-aperture photometry (radii 1.2, 1.6, 2.2 arcsec, sky annulus 7-11 arcsec, sigma-clipped sky) of the
            target and of every isolated, single-looking comparison star (RUWE < 1.4, not flagged variable by Gaia DR3, no star
            within 4 mag brighter inside 8 arcsec, G within -1.2 to +2.5 mag of the target) at positions predicted from
            Gaia, corrected for proper motion and shifted per exposure by the median centroid shift of the bright stars.
            Flux errors combine photon noise, sky noise and sky-estimate noise. The CCD edge is padded; apertures that touch
            masked or off-chip pixels are counted (nbad columns) and such measurements are not used later.
  offsets   For each band and aperture, an iterative sigma-clipped ensemble solution (every star's mean magnitude and a zero
            point per exposure, optionally plus a linear term in Gaia BP-RP per exposure: "colour" configurations) gives the
            target's magnitude in each exposure relative to the comparison stars of that exposure. The offset of each exposure
            is that magnitude minus the mean over the exposures taken before 2017.5 (the "before" window). The same solution is
            repeated for every comparison star treated as if it were the target (leave-one-out check stars). Writes
            decam_target_offsets.csv and decam_checkstars.csv (see README.md).

Sign convention: offset in magnitudes, POSITIVE = FAINTER than the pre-2017.5 level.
"""
import io
import os
import re
import sys
import glob
import math
import warnings
import concurrent.futures as cf

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
RA, DEC = 71.461488, -38.927269
TID = 4818044770206932864
TARGET_BP_RP = -0.49          # Gaia DR4 BP-RP of the target, used by the colour-term configurations
BASE_END = 2017.5             # exposures before this decimal year form the "before" window
SCALE = 0.263                 # arcsec per pixel
APS = [1.2, 1.6, 2.2]         # aperture radii, arcsec
PAD = 60
UA = {"User-Agent": "generic-client"}
SIA = "https://astroarchive.noirlab.edu/api/sia/vohdu"
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
WORK = os.environ.get("DECAM_WORK", "decam_work")


def w(*p):
    return os.path.join(WORK, *p)


# ------------------------------------------------------------------------------------------------------ find
def step_find():
    import requests
    import astropy.io.votable as vo
    os.makedirs(WORK, exist_ok=True)
    rows = []
    for pt in ["image", "dqmask"]:
        r = requests.get(SIA, params=dict(POS=f"{RA},{DEC}", SIZE=0.003, format="votable", instrument="decam", proctype="instcal",
                                          prodtype=pt, limit=5000), headers=UA, timeout=900)
        t = vo.parse_single_table(io.BytesIO(r.content)).to_table().to_pandas()
        t["prodtype"] = pt
        print(pt, len(t))
        rows.append(t)
    d = pd.concat(rows).drop_duplicates(["url"])
    p = d.archive_filename.str.split("/").str[-1].str.replace(".fits.fz", "", regex=False).str.split("_")
    d["stem"] = p.str[0] + "_" + p.str[1] + "_" + p.str[2]
    d["code"] = p.str[3]
    d["band"] = p.str[4]
    d["ver"] = p.str[5]
    d["hdu"] = d.url.str.extract(r"hdus=0,(\d+)").astype(int)
    d["md5"] = d.url.str.extract(r"retrieve/([0-9a-f]+)/")
    d["prop"] = d.archive_filename.str.split("/").str[-2]
    out = []
    for (s, b, v), g in d.groupby(["stem", "band", "ver"]):
        for _, i in g[g.code == "ooi"].iterrows():
            def f(c):
                x = g[(g.code == c) & (g.hdu == i.hdu)]
                return x.iloc[0] if len(x) else None
            m = f("ood")
            out.append(dict(rac=i.ra_center, dec_c=i.dec_center, stem=s, band=b, ver=v, prop=i.prop, hdu=i.hdu, dateobs=i.file_dateobs,
                            img_url=i.url, mask_url=None if m is None else m.url))
    pd.DataFrame(out).to_csv(w("manifest.csv"), index=False)
    print("exposures x versions:", len(out))


# ------------------------------------------------------------------------------------------------------ cutouts
KEYS = ["EXPTIME", "AIRMASS", "FILTER", "DATE-OBS", "MJD-OBS", "MAGZERO", "MAGZPT", "PHOTREF", "EXPNUM", "OBJECT", "FWHM", "SKYSUB",
        "PROPID", "DTCALDAT", "SEEINGP", "DTPROPID", "DIMMSEE", "HUMIDITY", "ZD", "MJD-END", "NITE"]


def _get(url, tries=4):
    import requests
    for _ in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=300)
            if r.status_code == 200 and len(r.content) > 10000:
                return r.content
        except Exception:
            pass
    return None


def _shift_hdu(u, dh):
    return re.sub(r"hdus=0,(\d+)", lambda m: "hdus=0,%d" % (int(m.group(1)) + dh), u)


def _try_one(r, fn, dh):
    from astropy.io import fits
    from astropy.wcs import WCS
    ib = _get(_shift_hdu(r.img_url, dh))
    if ib is None:
        return "FAIL img"
    h = fits.open(io.BytesIO(ib))
    hd, p0 = h[1].header, h[0].header
    d = h[1].data.astype("float32")
    x, y = (float(v) for v in WCS(hd).all_world2pix(RA, DEC, 0))
    n = d.shape
    hw = 667
    if not ((8 <= x <= n[1] - 8) and (8 <= y <= n[0] - 8)):
        return "off"
    x0, x1, y0, y1 = int(max(0, x - hw)), int(min(n[1], x + hw)), int(max(0, y - hw)), int(min(n[0], y + hw))
    nh = hd.copy()
    nh["CRPIX1"] = hd["CRPIX1"] - x0
    nh["CRPIX2"] = hd["CRPIX2"] - y0
    for k in KEYS:
        if k in p0:
            nh["P_" + k[:6]] = p0[k]
    nh["TX"], nh["TY"], nh["X0"], nh["Y0"] = x - x0, y - y0, x0, y0
    nh["HDUNUM"] = int(r.hdu) + dh
    nh["VER"] = r.ver
    fits.PrimaryHDU(d[y0:y1, x0:x1], header=nh).writeto(fn + "_img.fits", overwrite=True)
    if isinstance(r.mask_url, str):
        mb = _get(_shift_hdu(r.mask_url, dh))
        if mb is None:
            return "FAIL mask"
        md = fits.open(io.BytesIO(mb))[1].data.astype("int16")
        fits.PrimaryHDU(md[y0:y1, x0:x1]).writeto(fn + "_msk.fits", overwrite=True)
    return "ok"


def step_cutouts():
    M = pd.read_csv(w("manifest.csv"))
    M["pr"] = M.ver.map({"v1": 0, "a1": 1, "ls9": 2, "vx": 3, "v2": 4, "ibis1": 5})
    M["dist"] = [math.hypot((r.rac - RA) * math.cos(math.radians(DEC)), r.dec_c - DEC) for r in M.itertuples()]
    M["hm"] = M.mask_url.isna().astype(int)
    cand = {k: g.sort_values(["pr", "hm", "dist"]) for k, g in M.groupby(["stem", "band"])}
    os.makedirs(w("cut"), exist_ok=True)

    def one(k):
        st, b = k
        for _, r in cand[k].iterrows():
            fn = w("cut", f"A_{st}_{b}_{r.ver}")
            if os.path.exists(fn + "_img.fits"):
                return fn, "cached"
            for dh in (1, 0, -1):
                res = _try_one(r, fn, dh)
                if res == "ok":
                    return fn, "ok"
                if res.startswith("FAIL"):
                    return fn, res
        return f"{st}_{b}", "off chip in every version"
    with cf.ThreadPoolExecutor(4) as ex:
        for fn, st in ex.map(one, list(cand)):
            print(fn, st, flush=True)


# ------------------------------------------------------------------------------------------------------ gaia
def step_gaia():
    import requests
    q = ("SELECT source_id,ra,dec,pmra,pmdec,parallax,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,ruwe,phot_variable_flag,"
         "phot_bp_rp_excess_factor,non_single_star,astrometric_params_solved FROM gaiadr3.gaia_source WHERE "
         f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},0.07)) AND phot_g_mean_mag<21")
    r = requests.post(GAIA_TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=UA, timeout=300)
    d = pd.read_csv(io.StringIO(r.text))
    os.makedirs(WORK, exist_ok=True)
    d.to_csv(w("gaia_dr3.csv"), index=False)
    print(len(d), "sources;", int((d.phot_g_mean_mag < 19).sum()), "brighter than G = 19")


# ------------------------------------------------------------------------------------------------------ expo
def step_expo():
    from astropy.io import fits
    rows = []
    for f in sorted(glob.glob(w("cut", "A_*_img.fits"))):
        h = fits.getheader(f)
        n = os.path.basename(f)[:-9]
        p = n.split("_")
        mjd = h["P_MJD-OB"]
        rows.append(dict(name=n, band=p[4], ver=p[5], mjd=mjd, yr=2000 + (mjd - 51544.5) / 365.25, exptime=h["P_EXPTIM"],
                         airmass=h.get("P_AIRMAS"), fwhm_pix=h.get("FWHM"), propid=h.get("P_PROPID"), ccd=h.get("CCDNUM"),
                         tx=h["TX"], ty=h["TY"], nx=h["NAXIS1"], ny=h["NAXIS2"], x0=h["X0"], y0=h["Y0"],
                         has_msk=int(os.path.exists(f.replace("_img", "_msk")))))
    pd.DataFrame(rows).to_csv(w("expo.csv"), index=False)
    print(len(rows), "cutouts")


# ------------------------------------------------------------------------------------------------------ aperture
def _centroid(img, x, y, h=4, n=3):
    for _ in range(n):
        xi, yi = int(round(x)), int(round(y))
        if not (h < xi < img.shape[1] - h - 1 and h < yi < img.shape[0] - h - 1):
            return np.nan, np.nan
        sub = img[yi - h:yi + h + 1, xi - h:xi + h + 1]
        sub = np.clip(sub - np.median(sub), 0, None)
        if sub.sum() <= 0:
            return np.nan, np.nan
        yy, xx = np.mgrid[-h:h + 1, -h:h + 1]
        x = xi + (sub * xx).sum() / sub.sum()
        y = yi + (sub * yy).sum() / sub.sum()
    return x, y


def _phot(imgp, mskp, x, y):
    """imgp/mskp are padded by PAD (NaN / flag 1<<20 in the pad); x, y are in unpadded pixel coordinates."""
    from astropy.stats import sigma_clipped_stats
    from photutils.aperture import CircularAperture, CircularAnnulus, aperture_photometry
    x, y = x + PAD, y + PAD
    ny, nx = imgp.shape
    if not (30 < x < nx - 30 and 30 < y < ny - 30):
        return None
    an = CircularAnnulus((x, y), r_in=7 / SCALE, r_out=11 / SCALE)
    m = an.to_mask("center")
    cut, mc = m.cutout(imgp), m.cutout(mskp)
    ok = (m.data > 0) & np.isfinite(cut) & (mc == 0)
    full = int((m.data > 0).sum())
    if ok.sum() < 300:
        return None
    _, sky, sd = sigma_clipped_stats(cut[ok], sigma=3, maxiters=5)
    xi, yi = int(round(x)), int(round(y))
    peak = float(np.nanmax(imgp[yi - 2:yi + 3, xi - 2:xi + 3]) - sky)
    yy, xx = np.mgrid[yi - 9:yi + 10, xi - 9:xi + 10]
    rr = np.hypot(xx - x, yy - y)
    mm, ii = mskp[yi - 9:yi + 10, xi - 9:xi + 10], imgp[yi - 9:yi + 10, xi - 9:xi + 10]
    sel = rr <= 2.2 / SCALE
    bad = int(np.sum(((mm != 0) | ~np.isfinite(ii)) & sel))
    bits = int(np.bitwise_or.reduce(mm[sel & (mm != 0)].astype(np.int64))) if bad else 0
    work = np.where(np.isfinite(imgp), imgp, 0.0)
    out = dict(sky=sky, skysd=sd, peak=peak, nbad=bad, badbits=bits, skyfrac=ok.sum() / full)
    for a in APS:
        out[f"nbad{a}"] = int(np.sum(((mm != 0) | ~np.isfinite(ii)) & (rr <= a / SCALE)))
    for a in APS:
        ap = CircularAperture((x, y), r=a / SCALE)
        f = float(aperture_photometry(work, ap, method="exact")["aperture_sum"][0]) - sky * ap.area
        out[f"f{a}"] = f
        out[f"e{a}"] = np.sqrt(max(f, 0) / 4.0 + ap.area * sd ** 2 + (ap.area * sd) ** 2 / max(ok.sum(), 1))
    return out


def step_aperture():
    from astropy.io import fits
    from astropy.wcs import WCS
    g = pd.read_csv(w("gaia_dr3.csv"))
    ex = pd.read_csv(w("expo.csv"))
    gt = g[g.source_id == TID].iloc[0].phot_g_mean_mag
    iso = []
    for _, r in g.iterrows():
        d = np.hypot((g.ra - r.ra) * np.cos(np.radians(r.dec)), g.dec - r.dec) * 3600
        o = g[(d > 0.01) & (d < 8.0)]
        iso.append(not (o.phot_g_mean_mag < r.phot_g_mean_mag + 4.0).any())
    g["iso"] = iso
    g["is_t"] = g.source_id == TID
    g["comp"] = (g.iso & (g.ruwe < 1.4) & (g.phot_variable_flag != "VARIABLE") & g.bp_rp.notna() & (~g.is_t)
                 & (g.phot_g_mean_mag > gt - 1.2) & (g.phot_g_mean_mag < gt + 2.5))
    use = g[g.comp | g.is_t].copy()
    bright = g[(g.phot_g_mean_mag < 19.0) & g.iso]
    print("comparison candidates:", int(g.comp.sum()), flush=True)
    out = []
    for _, e in ex.iterrows():
        f = w("cut", f'{e["name"]}_img.fits')
        img = fits.getdata(f).astype(float)
        hdr = fits.getheader(f)
        mf = f.replace("_img", "_msk")
        msk = fits.getdata(mf).astype(np.int64) if os.path.exists(mf) else np.zeros(img.shape, np.int64)
        wcs = WCS(hdr)
        dt = e.yr - 2016.0

        def pos(df):
            ra = df.ra + df.pmra.fillna(0) / 3.6e6 * dt / np.cos(np.radians(df.dec))
            de = df.dec + df.pmdec.fillna(0) / 3.6e6 * dt
            return wcs.world_to_pixel_values(ra.values, de.values)
        bx, by = pos(bright)
        dxs, dys = [], []
        for x0, y0 in zip(bx, by):
            if not (20 < x0 < img.shape[1] - 21 and 20 < y0 < img.shape[0] - 21):
                continue
            xi, yi = int(round(x0)), int(round(y0))
            sub = img[yi - 12:yi + 13, xi - 12:xi + 13]
            if sub.shape != (25, 25):
                continue
            jy, jx = np.unravel_index(np.nanargmax(sub), sub.shape)
            cx, cy = _centroid(img, xi - 12 + jx, yi - 12 + jy)
            if np.isfinite(cx):
                dxs.append(cx - x0)
                dys.append(cy - y0)
        if len(dxs) < 3:
            print("skip", e["name"], "few shift stars")
            continue
        dx, dy = np.median(dxs), np.median(dys)
        sx = 1.4826 * np.median(np.abs(np.array(dxs) - dx))
        imgp = np.pad(img, PAD, constant_values=np.nan)
        mskp = np.pad(msk, PAD, constant_values=1 << 20)
        ux, uy = pos(use)
        for (_, s), x0, y0 in zip(use.iterrows(), ux, uy):
            r = _phot(imgp, mskp, x0 + dx, y0 + dy)
            if r is None:
                continue
            r.update(name=e["name"], band=e.band, yr=e.yr, sid=s.source_id, is_t=bool(s.is_t), G=s.phot_g_mean_mag, bp_rp=s.bp_rp,
                     x=x0 + dx, y=y0 + dy, shift_scatter_px=sx, nshift=len(dxs), shx=dx, shy=dy)
            out.append(r)
        print(e["name"], "shift", round(dx, 2), round(dy, 2), "n", len(dxs), flush=True)
    pd.DataFrame(out).to_csv(w("aperture_flux.csv"), index=False)


# ------------------------------------------------------------------------------------------------------ offsets
def _mad(x):
    x = x[np.isfinite(x)]
    return 1.4826 * np.median(np.abs(x - np.median(x))) if len(x) > 2 else np.nan


def _solve(M, W, col=None, nit=25):
    """Robust ensemble solution. M: stars x exposures magnitudes, W: weights. Returns exposure zero points Z, colour terms K, mean colour."""
    ns, ne = M.shape
    Mi = np.nanmedian(M, 1)
    Z = np.zeros(ne)
    K = np.zeros(ne)
    cb = np.nanmean(col) if col is not None else 0
    for _ in range(nit):
        R = M - Mi[:, None]
        for j in range(ne):
            ok = np.isfinite(R[:, j])
            if ok.sum() < 3:
                Z[j] = np.nan
                continue
            y, wt = R[ok, j], W[ok, j]
            m = np.ones(len(y), bool)
            for _ in range(4):
                if col is None:
                    z = np.sum(wt[m] * y[m]) / np.sum(wt[m])
                    r = y - z
                    Z[j] = z
                else:
                    x = col[ok] - cb
                    A = np.c_[np.ones(m.sum()), x[m]] * np.sqrt(wt[m])[:, None]
                    s = np.linalg.lstsq(A, y[m] * np.sqrt(wt[m]), rcond=None)[0]
                    r = y - (s[0] + s[1] * x)
                    Z[j], K[j] = s
                sd = max(_mad(r[m]), 0.004)
                m = np.abs(r) < 3 * sd
        ct = K[None, :] * (col[:, None] - cb) if col is not None else 0
        Mi = np.nanmedian(M - Z[None, :] - ct, 1)
    return Z, K, cb


def _run(a, band, ap, colour, tsid, tcol, comps):
    d = a[a.band == band].copy()
    f = d[f"f{ap}"]
    d["m"] = -2.5 * np.log10(f.where(f > 0))
    d["sm"] = 1.0857 * d[f"e{ap}"] / f
    t = d[(d.sid == tsid) & (d[f"nbad{ap}"] == 0) & d.m.notna()].sort_values("yr")
    names = list(t.name)
    c = d[d.sid.isin(comps) & (d.sid != tsid) & d.name.isin(names) & (d.sm < 0.02) & (d.peak < 25000) & (d.skyfrac >= 0.9)
          & (d[f"nbad{ap}"] == 0)]
    S = sorted(c.sid.unique())
    si = {s: i for i, s in enumerate(S)}
    ni = {n: j for j, n in enumerate(names)}
    M = np.full((len(S), len(names)), np.nan)
    W = np.zeros_like(M)
    for r in c.itertuples():
        M[si[r.sid], ni[r.name]] = r.m
        W[si[r.sid], ni[r.name]] = 1 / (r.sm ** 2 + 0.004 ** 2)
    col = c.drop_duplicates("sid").set_index("sid").reindex(S).bp_rp.values
    Z, K, cb = _solve(M, W, col if colour else None)
    mt = t.m.values - Z - (K * (tcol - cb) if colour else 0)
    out = t[["name", "yr", "ccd", "edge", "airmass", "fwhm", "sm"]].copy()
    out["mt"] = mt
    out["nc"] = np.isfinite(M).sum(0)
    base = out.yr < BASE_END
    out["off"] = out.mt - out.mt[base].mean()
    out["base"] = base
    return out


def step_offsets():
    a = pd.read_csv(w("aperture_flux.csv"))
    ex = pd.read_csv(w("expo.csv")).set_index("name")
    a["ccd"] = a.name.map(ex.ccd)
    a["xc"] = a.x + a.name.map(ex.x0)
    a["yc"] = a.y + a.name.map(ex.y0)
    a["edge"] = np.minimum.reduce([a.xc, 2046 - a.xc, a.yc, 4094 - a.yc])
    a["airmass"] = a.name.map(ex.airmass)
    a["fwhm"] = a.name.map(ex.fwhm_pix) * SCALE
    colmap = a.drop_duplicates("sid").set_index("sid")
    rows, chk = [], []
    for band in ["g", "r", "i", "z", "Y"]:
        d = a[(a.band == band) & (a.sid != TID)]
        ok = d[(d.G > 15.5) & (d.G < 19.5) & (d["nbad1.6"] == 0) & (d.skyfrac >= 0.9) & (d.peak < 25000) & (d["f1.6"] > 0)]
        nexp = a[(a.band == band) & (a.sid == TID)].name.nunique()
        cnt = ok.sid.value_counts()
        comps = list(cnt[cnt >= max(3, 0.5 * nexp)].index)
        for ap in ["1.2", "1.6", "2.2"]:
            for colour in [False, True]:
                o = _run(a, band, ap, colour, TID, TARGET_BP_RP, comps)
                o["band"], o["ap"], o["colour"] = band, ap, colour
                rows.append(o)
        for s in comps:                                     # leave-one-out check stars, 1.6 arcsec aperture
            for colour in [False, True]:
                o = _run(a, band, "1.6", colour, s, colmap.loc[s, "bp_rp"], [x for x in comps if x != s])
                o["band"], o["sid"], o["colour"] = band, s, colour
                o["G"], o["bp_rp"] = colmap.loc[s, "G"], colmap.loc[s, "bp_rp"]
                chk.append(o)
        print(band, "comparison stars", len(comps), "exposures", nexp, flush=True)
    T, C = pd.concat(rows), pd.concat(chk)
    for X in (T, C):
        X["image"] = X.name.str.replace(r"^A_", "", regex=True)
        X["window"] = np.where(X.base, "before", "after")
    ex2 = ex.copy()
    ex2["image"] = ex2.index.str.replace(r"^A_", "", regex=True)
    ex2 = ex2.set_index("image")
    # ---- target table: one row per exposure, six configurations side by side
    base = T[(T.ap == "1.6") & (~T.colour)].drop_duplicates("image").set_index("image")
    wide = pd.DataFrame(index=base.index)
    wide["band"] = base.band
    wide["processing_version"] = ex2.ver.reindex(wide.index)
    wide["mjd"] = ex2.mjd.reindex(wide.index).round(5)
    wide["decimal_year"] = ex2.yr.reindex(wide.index).round(4)
    wide["ccd"] = base.ccd.astype(int)
    wide["airmass"] = base.airmass
    wide["seeing_arcsec"] = base.fwhm.round(3)
    wide["n_comparison"] = base.nc.astype(int)
    wide["target_edge_px"] = base.edge.round(0).astype(int)
    wide["window"] = base.window
    for (ap, colour), o in T.groupby(["ap", "colour"]):
        wide[f"off_{'colour' if colour else 'grey'}_{ap}"] = o.set_index("image").off.round(5)
    wide = wide.reset_index().sort_values("mjd")
    wide.to_csv("decam_target_offsets.csv", index=False)
    cc = C[["image", "band", "sid", "G", "bp_rp", "ccd", "edge", "nc", "colour", "window", "off"]].copy()
    cc.columns = ["image", "band", "source_id", "G", "bp_rp", "ccd", "edge_px", "n_comparison", "colour_term", "window", "offset"]
    cc["edge_px"] = cc.edge_px.round(0).astype(int)
    cc["colour_term"] = cc.colour_term.astype(int)
    cc["offset"] = cc.offset.round(5)
    cc.sort_values(["band", "source_id", "colour_term", "image"]).to_csv("decam_checkstars.csv", index=False)
    print("wrote decam_target_offsets.csv", len(wide), "rows; decam_checkstars.csv", len(cc), "rows")


STEPS = dict(find=step_find, cutouts=step_cutouts, gaia=step_gaia, expo=step_expo, aperture=step_aperture, offsets=step_offsets)

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in STEPS:
        sys.exit(__doc__)
    STEPS[sys.argv[1]]()
