#!/usr/bin/env python
"""T03 follow-up: is the transient (or its host) visible in public images other than Roman?

1. Euclid DR1 deep-field MER mosaics (VIS, Y, J, H; 2024-07..2025-01, i.e. before the event): 20 arcsec cutouts from
   IRSA; aperture photometry at the transient and host positions.
2. Public DECam medium-band exposures (programme 2025B-479281 / 2023B-184194, NOIRLab archive) from 2026-09 to now:
   only the CCD that contains the position is fetched (?hdus=N); forced aperture photometry at the transient
   position, zero point from Legacy Survey DR10 stars in the same CCD; per-night weighted means.
3. Legacy Survey DR10 griz cutout (2013-2020 DECam stack).
Temporary FITS files go to <out>/tmp and are deleted at the end.  usage: followup_t03.py [--out DIR] [--keep]
"""
import argparse, csv, io, json, math, os, re, shutil, sys, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import coverage as cv
from astropy.io import fits
from astropy.wcs import WCS
warnings.simplefilter("ignore")

RA, DEC = 58.66332, -49.38262            # transient
HRA, HDEC = 58.662848, -49.382812        # host (Euclid DR1 MER position)
T_EVENT = "2026-10-11"


def _win(img, x, y, r):
    """Sub-image around (x, y) with half-width r, and the coordinates of (x, y) inside it."""
    x0 = max(0, int(math.floor(x - r - 1))); y0 = max(0, int(math.floor(y - r - 1)))
    sub = img[y0:int(math.ceil(y + r + 2)), x0:int(math.ceil(x + r + 2))]
    return sub, x - x0, y - y0


def ap_sum(img, x, y, r):
    sub, xs, ys = _win(img, x, y, r)
    yy, xx = np.ogrid[:sub.shape[0], :sub.shape[1]]
    m = (xx - xs) ** 2 + (yy - ys) ** 2 <= r * r
    return float(np.nansum(sub[m])), int(m.sum())


def local_bkg(img, x, y, r1, r2):
    sub, xs, ys = _win(img, x, y, r2)
    yy, xx = np.ogrid[:sub.shape[0], :sub.shape[1]]
    d2 = (xx - xs) ** 2 + (yy - ys) ** 2
    v = sub[(d2 >= r1 * r1) & (d2 <= r2 * r2)]
    v = v[np.isfinite(v)]
    if v.size < 10:
        return 0.0
    med = np.median(v); mad = np.median(np.abs(v - med)) * 1.4826
    return float(np.median(v[np.abs(v - med) < 3 * mad])) if mad > 0 else float(med)


def empty_ap_sigma(img, r, x0, y0, box, n=400, avoid=()):
    """Sigma of sums in random apertures of radius r inside a box around (x0, y0); MAD-based, so real sources among
    the random positions do not inflate it much. This is the empirical noise of the same aperture used for the target."""
    rng = np.random.default_rng(1)
    s = []
    for _ in range(n):
        x = x0 + rng.uniform(-box, box); y = y0 + rng.uniform(-box, box)
        if x < r + 1 or y < r + 1 or x > img.shape[1] - r - 2 or y > img.shape[0] - r - 2:
            continue
        if any((x - ax) ** 2 + (y - ay) ** 2 < (3 * r) ** 2 for ax, ay in avoid):
            continue
        v, npx = ap_sum(img, x, y, r)
        if np.isfinite(v):
            s.append(v)
    s = np.array(s)
    if s.size < 20:
        return float("nan"), 0.0
    med = np.median(s)
    return float(np.median(np.abs(s - med)) * 1.4826), float(med)


def euclid(net, out, tmp):
    res = []
    t = cv.tap(net, cv.IRSA_TAP, "SELECT obs_collection, instrument_name, energy_bandpassname, obs_id, access_url FROM ivoa.obscore WHERE CONTAINS(POINT('ICRS',%.6f,%.6f), s_region)=1 "
                                 "AND obs_collection='euclid_dr1_deep_DpdMerBksMosaic'" % (RA, DEC), timeout=300)
    tr = cv.tap(net, cv.IRSA_TAP, "SELECT MIN(t_min) AS t0, MAX(t_max) AS t1, COUNT(*) AS n FROM ivoa.obscore WHERE CONTAINS(POINT('ICRS',%.6f,%.6f), s_region)=1 "
                                  "AND obs_collection IN ('euclid_dr1_DpdVisStackedFrame','euclid_dr1_DpdNirStackedFrame')" % (RA, DEC), timeout=300)
    span = "%s to %s (%s stacked frames)" % (cv.mjd_to_iso(tr[0]["t0"])[:10], cv.mjd_to_iso(tr[0]["t1"])[:10], tr[0]["n"]) if tr else "?"
    seen = set(); cuts = {}
    order = {"VIS": 0, "Y": 1, "J": 2, "H": 3}
    for d in sorted(t, key=lambda d: (order.get(d["energy_bandpassname"], 9), d["access_url"])):
        band = d["energy_bandpassname"]
        if d["instrument_name"] not in ("VIS", "NISP") or band in seen:
            continue
        try:
            dl = net.get(d["access_url"], timeout=120).text
            urls = re.findall(r"https://[^<\s\"]+\.fits", dl)
            furl = [u for u in urls if "BGSUB" in u.upper() or "MOSAIC" in u.upper()]
            furl = (furl or urls)[0]
            # IRSA cutout service named in the datalink document (#cutout): ra, dec, size (deg), path
            r = net.get("https://irsacloud.ipac.caltech.edu/ibe/cutout", params={"ra": RA, "dec": DEC, "size": 20.0 / 3600, "path": furl.split("/ibe/data/")[-1]}, timeout=400)
            p = os.path.join(tmp, "euclid_%s.fits" % band)
            open(p, "wb").write(r.content)
            h = fits.open(p); img = h[0].data.astype(float); hd = h[0].header
        except Exception as e:
            res.append(dict(image="Euclid DR1 deep " + band, error=str(e)[:200])); continue
        seen.add(band)
        w = WCS(hd)
        scale = float(np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))) * 3600.0     # arcsec per pixel (0.1 for MER mosaics)
        zp = hd.get("MAGZERO")
        if zp is None:
            res.append(dict(image="Euclid DR1 deep " + band, error="no MAGZERO in header")); continue
        if not np.any(img != 0):
            continue        # this tile has no data here: try the next tile
        x, y = [float(v) for v in w.all_world2pix(RA, DEC, 0)]; hx, hy = [float(v) for v in w.all_world2pix(HRA, HDEC, 0)]
        r_pt = (0.25 if band == "VIS" else 0.5) / scale; r_h = 1.0 / scale
        out_ = dict(image="Euclid DR1 deep MER mosaic " + band, dates=span, pixscale=round(scale, 3), zp=zp, file=furl.split("/")[-1])
        for nm, (px, py, rr, corr) in {"transient": (x, y, r_pt, 0.75), "host": (hx, hy, r_h, 1.0)}.items():
            b = local_bkg(img, px, py, 3 * r_h, 5 * r_h)
            sig, _ = empty_ap_sigma(img - b, rr, px, py, 80, avoid=[(hx, hy)] if nm == "transient" else [])
            f, npx = ap_sum(img - b, px, py, rr)
            f /= corr; sig /= corr
            f_ujy = f * 10 ** (-0.4 * (zp - 23.9)); s_ujy = sig * 10 ** (-0.4 * (zp - 23.9))
            out_[nm + "_flux_uJy"] = round(f_ujy, 4); out_[nm + "_err_uJy"] = round(s_ujy, 4); out_[nm + "_snr"] = round(f_ujy / s_ujy, 1) if s_ujy > 0 else ""
            out_[nm + "_mag"] = round(23.9 - 2.5 * math.log10(f_ujy), 2) if f_ujy > 3 * s_ujy and f_ujy > 0 else ""
            out_[nm + "_lim5"] = round(23.9 - 2.5 * math.log10(5 * s_ujy), 2) if s_ujy > 0 else ""
            out_[nm + "_aper_arcsec"] = round(rr * scale, 2)
        res.append(out_)
        cuts["Euclid " + band] = (img, (x, y), (hx, hy), scale)
    return res, cuts


def legacy(net, out, tmp):
    cuts = {}; res = []
    try:
        r = net.get("https://www.legacysurvey.org/viewer/fits-cutout", params={"ra": RA, "dec": DEC, "layer": "ls-dr10", "pixscale": 0.262, "size": 77, "bands": "griz"}, timeout=300)
        p = os.path.join(tmp, "ls_dr10.fits"); open(p, "wb").write(r.content)
        h = fits.open(p); cube = h[0].data.astype(float); hd = h[0].header
        w = WCS(hd).celestial
        x, y = [float(v) for v in w.all_world2pix(RA, DEC, 0)]; hx, hy = [float(v) for v in w.all_world2pix(HRA, HDEC, 0)]
        for i, b in enumerate("griz"):
            img = cube[i]
            cuts["LS DR10 " + b] = (img, (x, y), (hx, hy), 0.262)
            sig, _ = empty_ap_sigma(img, 3.0, x, y, 30, avoid=[(hx, hy)])
            f, _ = ap_sum(img - local_bkg(img, hx, hy, 10, 18), hx, hy, 3.0)
            res.append(dict(image="Legacy Survey DR10 coadd " + b, dates="2013-10 to 2020-11 (catalogue mjd_min/max)", host_flux_uJy=round(f * 3.631, 3), host_err_uJy=round(sig * 3.631, 3),
                            host_snr=round(f / sig, 1) if sig > 0 else "", host_mag=round(22.5 - 2.5 * math.log10(f), 2) if f > 3 * sig and f > 0 else "",
                            host_lim5=round(22.5 - 2.5 * math.log10(5 * sig), 2) if sig > 0 else "", host_aper_arcsec=0.79, pixscale=0.262))
    except Exception as e:
        res.append(dict(image="Legacy Survey DR10 cutout", error=str(e)[:200]))
    return res, cuts


HDU_OFF = [None]


def decam(net, out, tmp, d1="2026-09-01", d2="2026-12-31"):
    """Forced photometry on public DECam exposures (single CCD per exposure)."""
    today = cv.time.strftime("%Y-%m-%d", cv.time.gmtime())
    cosd = math.cos(math.radians(DEC)); w = 1.3
    js = {"outfields": ["archive_filename", "instrument", "proc_type", "prod_type", "ifilter", "exposure", "dateobs_min", "caldat", "proposal", "release_date", "url", "md5sum", "ra_center", "dec_center"],
          "search": [["ra_center", RA - w / cosd, RA + w / cosd], ["dec_center", DEC - w, DEC + w], ["caldat", d1, d2], ["prod_type", "image"], ["obs_type", "object"], ["proc_type", "instcal"], ["instrument", "decam"]]}
    files = net.post("https://astroarchive.noirlab.edu/api/adv_search/find/?rectype=file&limit=50000", json_body=js, timeout=400).json()[1:]
    files = [f for f in files if cv.sep_arcsec(RA, DEC, f["ra_center"], f["dec_center"]) < 1.1 * 3600]
    pub = [f for f in files if f["release_date"] <= today]
    print("DECam instcal exposures %s..%s with pointing within 1.1 deg: %d (%d public, %d proprietary)" % (d1, d2, len(files), len(pub), len(files) - len(pub)))
    prop = {}
    for f in files:
        if f["release_date"] > today:
            k = (f["caldat"], f["ifilter"].split()[0], f["proposal"], f["release_date"])
            prop[k] = prop.get(k, 0) + 1
    with open(os.path.join(out, "t03_decam_proprietary_exposures.csv"), "w", newline="") as fh:
        wr = csv.writer(fh); wr.writerow(["caldat", "filter", "proposal", "release_date", "n_exposures_pointing_within_1.1deg"])
        for k in sorted(prop):
            wr.writerow(list(k) + [prop[k]])
    # reference stars from Legacy Survey DR10 (3 arcmin box)
    d = 3.0 / 60
    r = net.get("https://www.legacysurvey.org/viewer/ls-dr10/cat.fits", params={"ralo": RA - d / cosd, "rahi": RA + d / cosd, "declo": DEC - d, "dechi": DEC + d}, timeout=300)
    cat = fits.open(io.BytesIO(r.content))[1].data
    nm = [n.lower() for n in cat.names]
    g = lambda n: np.array(cat[cat.names[nm.index(n)]])
    typ = np.array([str(t).strip() for t in g("type")]); fg, fr = g("flux_g"), g("flux_r")
    ok = (typ == "PSF") & (fg > 0) & (fr > 0)
    mg = 22.5 - 2.5 * np.log10(np.where(ok, fg, 1)); mr = 22.5 - 2.5 * np.log10(np.where(ok, fr, 1))
    ok &= (mr > 16.5) & (mr < 21.0)
    sra, sdec, smg, smr = g("ra")[ok], g("dec")[ok], mg[ok], mr[ok]
    print("reference stars (LS DR10 PSF, 16.5<r<21) within 3 arcmin:", int(ok.sum()))
    lam = {"M411": 4110, "M438": 4380, "M464": 4640, "M490": 4900, "M517": 5170, "g": 4800, "r": 6400, "i": 7800, "z": 9200}
    meas = []; stacks = {}
    for f in sorted(pub, key=lambda f: f["dateobs_min"]):
        filt = f["ifilter"].split()[0]
        if filt not in lam or filt in ("i", "z"):
            continue
        frac = (lam[filt] - 4800.0) / (6400.0 - 4800.0)
        mref = smg + frac * (smr - smg)       # linear interpolation in wavelength between g and r (approximate)
        base = dict(dateobs=f["dateobs_min"][:19], caldat=f["caldat"], filter=filt, exptime=f["exposure"], proposal=f["proposal"], file=os.path.basename(f["archive_filename"]))
        try:
            sia = net.get("https://astroarchive.noirlab.edu/api/sia/vohdu", params={"POS": "%.6f,%.6f" % (RA, DEC), "SIZE": 0.0006, "VERB": 2, "limit": 500, "format": "json", "instrument": "decam",
                                                                                 "proctype": "instcal", "caldat": f["caldat"]}, timeout=200).json()
            hd_ = [x for x in sia[1:] if x.get("md5sum") == f["md5sum"]]
            if not hd_:
                meas.append(dict(base, note="position not on any CCD of this exposure (gap or outside)")); continue
            idx0 = hd_[0]["hdu_idx"]
            # the SIA hdu_idx and the retrieve ?hdus= numbering can differ by one: try the offsets until the position is on the returned CCD
            got = None
            for off_ in ([HDU_OFF[0]] if HDU_OFF[0] is not None else [0, 1, -1]):
                idx = idx0 + off_
                p = os.path.join(tmp, "decam_%s_%s.fits.fz" % (f["md5sum"][:10], idx))
                rr = net.get(f["url"], params={"hdus": idx}, timeout=600)
                open(p, "wb").write(rr.content)
                hdul = fits.open(p)
                hh = [h for h in hdul if h.data is not None and getattr(h.data, "ndim", 0) == 2]
                if hh:
                    img = hh[0].data.astype(float); hdr = hh[0].header
                    wcs = WCS(hdr)
                    x, y = [float(v) for v in wcs.all_world2pix(RA, DEC, 0)]
                    if 0 <= x < img.shape[1] and 0 <= y < img.shape[0]:
                        got = idx; HDU_OFF[0] = off_; break
                hdul.close(); os.remove(p)
            if got is None:
                meas.append(dict(base, note="CCD containing the position not retrieved (SIA hdu_idx %s)" % idx0)); continue
            if not (30 < x < img.shape[1] - 30 and 30 < y < img.shape[0] - 30):
                meas.append(dict(base, note="position within 30 px of CCD edge (x=%.0f y=%.0f)" % (x, y))); os.remove(p); continue
            rap = 3.5      # pixels = 0.92 arcsec radius; the zero point is measured with the same aperture, so the aperture
            #                correction for a point source is included
            zps = []
            sx, sy = wcs.all_world2pix(sra, sdec, 0)
            for i in range(len(sra)):
                if not (40 < sx[i] < img.shape[1] - 40 and 40 < sy[i] < img.shape[0] - 40):
                    continue
                b = local_bkg(img, sx[i], sy[i], 12, 20)
                c, npx = ap_sum(img - b, sx[i], sy[i], rap)
                if c > 0:
                    zps.append(mref[i] + 2.5 * math.log10(c))
            if len(zps) < 3:
                meas.append(dict(base, note="fewer than 3 reference stars on the CCD")); os.remove(p); continue
            zp = float(np.median(zps)); zsc = float(np.median(np.abs(np.array(zps) - zp)) * 1.4826)
            b = local_bkg(img, x, y, 12, 20)
            c, npx = ap_sum(img - b, x, y, rap)
            sig, _ = empty_ap_sigma(img - b, rap, x, y, 70)
            k = 10 ** (-0.4 * (zp - 23.9))
            meas.append(dict(base, hdu=idx, x=round(x, 1), y=round(y, 1), zp=round(zp, 3), zp_scatter=round(zsc, 3), nstars=len(zps), flux_uJy=round(c * k, 4), err_uJy=round(sig * k, 4),
                             lim5_single=round(23.9 - 2.5 * math.log10(5 * sig * k), 2), fwhm_arcsec=round(float(hdr.get("FWHM", 0) or 0) * 0.263, 2)))
            xi, yi = int(round(x)), int(round(y)); hw = 30
            cut = (img[yi - hw:yi + hw + 1, xi - hw:xi + hw + 1] - b) * k
            key = (f["caldat"], filt)
            st = stacks.setdefault(key, [0.0, 0.0])
            wgt = 1.0 / (sig * k) ** 2
            st[0] = st[0] + cut * wgt; st[1] += wgt
            hdul.close(); os.remove(p)
        except Exception as e:
            meas.append(dict(base, note="failed: %s" % str(e)[:150]))
    keys = ["dateobs", "caldat", "filter", "exptime", "proposal", "file", "hdu", "x", "y", "zp", "zp_scatter", "nstars", "flux_uJy", "err_uJy", "lim5_single", "fwhm_arcsec", "note"]
    with open(os.path.join(out, "t03_decam_forced_photometry.csv"), "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore"); wr.writeheader(); wr.writerows(meas)
    # nightly weighted means
    night = {}
    for m in meas:
        if "flux_uJy" in m and m["err_uJy"] > 0:
            night.setdefault((m["caldat"], m["filter"]), []).append(m)
    nrows = []
    for (cal, filt), v in sorted(night.items()):
        wts = np.array([1 / m["err_uJy"] ** 2 for m in v]); fl = np.array([m["flux_uJy"] for m in v])
        fm = float((fl * wts).sum() / wts.sum()); em = float(wts.sum() ** -0.5)
        nrows.append(dict(image="DECam %s nightly mean" % filt, dates="%s (first exposure %s UT)" % (cal, v[0]["dateobs"]), n_exp=len(v), exptime_total=sum(m["exptime"] for m in v),
                          transient_flux_uJy=round(fm, 4), transient_err_uJy=round(em, 4), transient_snr=round(fm / em, 1),
                          transient_mag=round(23.9 - 2.5 * math.log10(fm), 2) if fm > 3 * em else "", transient_lim5=round(23.9 - 2.5 * math.log10(5 * em), 2),
                          transient_aper_arcsec=0.92, after_event=cal >= T_EVENT))
    cuts = dict(("DECam %s %s (n=%d)" % (k[1], k[0], len(night.get(k, []))), (s[0] / s[1], (30, 30), None, 0.263)) for k, s in stacks.items() if s[1] > 0)
    np.savez_compressed(os.path.join(out, "t03_decam_nightly_stacks.npz"), **dict((k.replace(" ", "_"), v[0].astype("float32")) for k, v in cuts.items()))
    return nrows, cuts, len(files), len(pub)


def figure(cuts, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    names = [n for n in cuts if n.startswith("Euclid")] + [n for n in cuts if n.startswith("LS")]
    dn = sorted(n for n in cuts if n.startswith("DECam"))
    dn.sort(key=lambda n: (n.split()[2], n.split()[1]))
    post = [n for n in dn if n.split()[2] >= T_EVENT]; pre = [n for n in dn if n.split()[2] < T_EVENT and n.split()[1].startswith("M")]
    names += pre[-3:] + post
    ncol = 4; nrow = int(math.ceil(len(names) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(2.6 * ncol, 2.85 * nrow + 0.5), dpi=110)
    axes = np.atleast_2d(axes)
    for ax in axes.ravel():
        ax.axis("off")
    for i, n in enumerate(names):
        img, (x, y), h, scale = cuts[n]
        ax = axes.ravel()[i]
        hw = 5.0 / scale if n.startswith("Euclid") else 8.0 / scale
        sub = img[int(max(0, y - hw)):int(y + hw + 1), int(max(0, x - hw)):int(x + hw + 1)]
        v = sub[np.isfinite(sub)]
        med = np.median(v); sd = np.median(np.abs(v - med)) * 1.4826
        ax.imshow(img, origin="lower", cmap="gray_r", vmin=med - 2 * sd, vmax=med + 8 * sd, interpolation="nearest")
        ax.set_xlim(x - hw, x + hw); ax.set_ylim(y - hw, y + hw)
        ax.add_patch(plt.Circle((x, y), 0.6 / scale, fill=False, color="#f47230", lw=1.3))
        if h is not None:
            ax.plot([h[0]], [h[1]], marker="+", color="#257de0", ms=11, mew=1.3)
        ax.set_title(n + (" (after)" if n.startswith("DECam") and n.split()[2] >= T_EVENT else " (before)" if n.startswith("DECam") else ""), fontsize=8, color="#191919")
        ax.set_xticks([]); ax.set_yticks([]); ax.axis("on")
        for sp in ax.spines.values():
            sp.set_color("#666666"); sp.set_linewidth(0.5)
    fig.suptitle("T03 (RA 58.66332, Dec -49.38262): orange circle = transient position (r = 0.6 arcsec); blue + = host. Euclid and Legacy Survey images pre-date the event;\n"
                 "DECam medium-band panels are nightly stacks of public exposures (detector orientation; 16 arcsec wide; Euclid panels 10 arcsec, Legacy Survey 16 arcsec, north up)", fontsize=8.5, color="#191919", y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    p = os.path.join(out, "t03_cutouts.png"); fig.savefig(p); print("wrote", p)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=os.path.join(cv.ROOT, "work", "archives", "t03")); ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    tmp = os.path.join(a.out, "tmp"); os.makedirs(tmp, exist_ok=True)
    net = cv.Net(os.path.join(a.out, "queries_t03.log")); net.context("T03:followup")
    rows = []; cuts = {}
    for fn in (euclid, legacy):
        try:
            r_, c_ = fn(net, a.out, tmp); rows += r_; cuts.update(c_)
        except Exception as e:
            rows.append(dict(image=fn.__name__, error=str(e)[:300])); print(fn.__name__, "failed:", e)
    try:
        r_, c_, nf, npub = decam(net, a.out, tmp); rows += r_; cuts.update(c_)
    except Exception as e:
        rows.append(dict(image="decam", error=str(e)[:300])); print("decam failed:", e)
    keys = []
    for r_ in rows:
        for k in r_:
            if k not in keys:
                keys.append(k)
    with open(os.path.join(a.out, "t03_image_photometry.csv"), "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=keys); wr.writeheader(); wr.writerows(rows)
    for r_ in rows:
        print({k: v for k, v in r_.items() if v != "" and k not in ("file", "pixscale", "zp")})
    try:
        figure(cuts, a.out)
    except Exception as e:
        print("figure failed:", e)
    if not a.keep:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
