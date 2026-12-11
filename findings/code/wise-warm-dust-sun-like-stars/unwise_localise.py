"""Second 12 um position test on unWISE coadds, for the four stars and the known blend TYC 1962-296-1.

unWISE (Lang 2014, AllWISE version) recoadds the same WISE frames without the Atlas matched-filter blur, so its W3
PSF is about 6.5 arcsec FWHM. Gaussian centroids are bounded to 1.5 px (4.1 arcsec) of the catalogue position and to
a factor 2.5 of the nominal 1.0 px width. W3-W1 offsets of clean photospheric AllWISE references within 0.45 deg
(IRSA allwise_p3as_psd; |W1-W3| < 0.15 and W3 SNR > 29, else > 20, > 15 or > 10, whichever first gives 4) calibrate
the star's offset; chi2 adds the star's own centroid noise sqrt(2) (6.5/2.355 arcsec) / SNR_W3 per axis.

usage: python3 unwise_localise.py [RUN]    needs RUN/excess.json; writes RUN/unwise_localise.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import astropy.units as u
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import ascii, fits
from astropy.table import Table
from astropy.wcs import WCS
from scipy.optimize import curve_fit

import inputs

OUT = inputs.run_dir()
URLS = ("https://portal.nersc.gov/project/cosmo/data/unwise/allwise/unwise-coadds/fulldepth/{t3}/{tile}/unwise-{tile}-w{b}-{kind}-m.fits{gz}",
        "https://unwise.me/data/allwise/unwise-coadds/fulldepth/{t3}/{tile}/unwise-{tile}-w{b}-{kind}-m.fits{gz}")
SIG_PSF = 6.5 / 2.355


def fetch(tile, b, kind):
    d = OUT / "inputs" / "unwise" / tile
    d.mkdir(parents=True, exist_ok=True)
    gz = ".gz" if kind == "invvar" else ""
    path = d / f"unwise-{tile}-w{b}-{kind}-m.fits{gz}"
    for url in URLS:
        if path.exists():
            break
        try:
            path.write_bytes(inputs.get(url.format(t3=tile[:3], tile=tile, b=b, kind=kind, gz=gz), tries=3).content)
        except RuntimeError as exc:
            print(exc, flush=True)
    return path


def gauss(xy, amp, x0, y0, sig, bkg):
    x, y = xy
    return amp * np.exp(-((x - x0) ** 2 + (y - y0) ** 2) / (2 * sig ** 2)) + bkg


def centroid(img, err, w, pos, half=5, sig0=1.0):
    px, py = w.world_to_pixel(pos)
    ix, iy = round(float(px)), round(float(py))
    if not (half <= ix < img.shape[1] - half and half <= iy < img.shape[0] - half):
        return None
    sl = (slice(iy - half, iy + half + 1), slice(ix - half, ix + half + 1))
    yy, xx = np.mgrid[sl]
    d, e = img[sl], err[sl]
    if not (np.isfinite(d).all() and np.isfinite(e).all() and (e > 0).all()):
        return None
    amp0, b0 = max(d.max() - np.median(d), 1e-3), np.median(d)
    lo = [0, px - 1.5, py - 1.5, sig0 / 2.5, b0 - 10 * amp0]
    hi = [20 * amp0, px + 1.5, py + 1.5, sig0 * 2.5, b0 + 10 * amp0]
    try:
        p, _ = curve_fit(gauss, (xx.ravel(), yy.ravel()), d.ravel(), p0=[amp0, px, py, sig0, b0], sigma=e.ravel(),
                         bounds=(lo, hi), maxfev=4000)
    except (RuntimeError, ValueError):
        return None
    c = w.pixel_to_world(p[1], p[2]).icrs
    return SkyCoord(c.ra, c.dec, frame="icrs"), abs(p[3])


def localise(sid, e):
    w = e["allwise"]
    ra, dec = w["ra"], w["dec"]
    tiles = ascii.read(inputs.get(f"{inputs.IBE}/search/wise/allwise/p3am_cdd", {"POS": f"{ra},{dec}"}).text.splitlines(),
                       format="ipac")
    sep = SkyCoord(tiles["crval1"], tiles["crval2"], unit="deg").separation(SkyCoord(ra, dec, unit="deg")).deg
    tile = str(tiles["coadd_id"][int(np.argmin(sep))])[:8]
    imgs = {}
    for b in (1, 3):
        f_img, f_iv = fetch(tile, b, "img"), fetch(tile, b, "invvar")
        img, iv = fits.getdata(f_img).astype(float), fits.getdata(f_iv).astype(float)
        imgs[b] = (img, np.where(iv > 0, 1 / np.sqrt(np.where(iv > 0, iv, 1)), np.nan), WCS(fits.getheader(f_img)))
    t = inputs.allwise(OUT, f"unwise_refs_{sid}", ra, dec, 0.45, "designation, ra, dec, w1mpro, w3mpro, w3snr",
                       "w3snr > 10 AND cc_flags = '0000' AND ext_flg = 0 AND nb = 1")
    target = SkyCoord(ra, dec, unit="deg")
    t = t[SkyCoord(t["ra"], t["dec"], unit="deg").separation(target).arcsec >= 2]
    stars = [(ra, dec, w["w3snr"], w["w1mpro"] - w["w3mpro"])]
    stars += [(r["ra"], r["dec"], r["w3snr"], r["w1mpro"] - r["w3mpro"]) for r in t]
    meas = []
    for sra, sdec, snr3, w1_w3 in stars:
        pos = SkyCoord(sra, sdec, unit="deg")
        c1, c3 = centroid(*imgs[1], pos), centroid(*imgs[3], pos)
        if c1 is None or c3 is None:
            continue
        d3 = c1[0].spherical_offsets_to(c3[0])
        meas.append((pos.separation(target).arcsec, snr3, w1_w3, d3[0].to_value(u.arcsec), d3[1].to_value(u.arcsec),
                     c3[1]))
    m = Table(rows=meas, names=["sep", "w3snr", "w1_w3", "d3ra", "d3dec", "w3_sigma_px"])
    res = {"label": e["label"], "role": e["role"], "allwise": w["designation"], "tile": tile, "n_refs_measured": len(m) - 1}
    tg, ref = m[m["sep"] < 2], m[m["sep"] >= 2]
    if len(tg) != 1:
        res["status"] = "target centroid not measured"
        return res
    tg = tg[0]
    for snr_min in (29, 20, 15, 10):
        bright = ref[(ref["w3snr"] > snr_min) & (np.abs(ref["w1_w3"]) < 0.15)]
        if len(bright) >= 4:
            break
    mra, mde = np.mean(bright["d3ra"]), np.mean(bright["d3dec"])
    sra, sde = np.std(bright["d3ra"], ddof=1), np.std(bright["d3dec"], ddof=1)
    dra, dde = tg["d3ra"] - mra, tg["d3dec"] - mde
    st = np.sqrt(2) * SIG_PSF / w["w3snr"]
    res.update({"status": "measured", "ref_rule": f"W3 SNR > {snr_min}, |W1-W3| < 0.15", "n_bright_refs": len(bright),
                "ref_sd_arcsec": [round(float(sra), 4), round(float(sde), 4)],
                "target_minus_ref_arcsec": [round(float(dra), 4), round(float(dde), 4)],
                "offset_arcsec": round(float(np.hypot(dra, dde)), 4),
                "chi2_with_star_noise": round(float(dra ** 2 / (sra ** 2 + st ** 2) + dde ** 2 / (sde ** 2 + st ** 2)), 3),
                "w3_width_over_refs": round(float(tg["w3_sigma_px"] / np.median(bright["w3_sigma_px"])), 3)})
    return res


excess = json.loads((OUT / "excess.json").read_text())
result = {}
for sid in list(inputs.STARS) + list(inputs.CONTROL):
    result[sid] = localise(sid, excess[sid])
    r = result[sid]
    print(sid, r["label"], r["status"], r.get("offset_arcsec"), "chi2", r.get("chi2_with_star_noise"), "refs",
          r.get("n_bright_refs"), flush=True)
(OUT / "unwise_localise.json").write_text(json.dumps(result, indent=1))
