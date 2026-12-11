"""12 um position test on the AllWISE Atlas: is the W3 light centred on the star?

For each star: AllWISE Atlas W1, W3 and W4 cutouts (0.8 deg) from the tile whose centre is nearest the star, clean
AllWISE references (cc_flags 0000, ext_flg 0, nb 1, W3 SNR > 10) within 0.39 deg from IRSA allwise_p3as_psd, and
Gaussian centroids bounded to 3 px (4.1 arcsec) of the catalogue position and to a factor 2.5 of the nominal width.
The star's W3-W1 centroid offset is compared with the mean offset of bright photospheric references (|W1-W3| < 0.15
and W3 SNR > 29, else > 20, > 15 or > 10, whichever first gives 4); chi2 uses the references' scatter per axis.

usage: python3 localise.py [RUN]    needs RUN/excess.json; writes RUN/localise.json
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
SIZE_DEG = 0.8
REF_RADIUS_DEG = SIZE_DEG / 2 - 0.01


def url_of(cid, band, kind):
    ext = "fits" if kind == "int" else "fits.gz"
    return f"{inputs.IBE}/data/wise/allwise/p3am_cdd/{cid[:2]}/{cid[:4]}/{cid}/{cid}-w{band}-{kind}-3.{ext}"


def cutouts(sid, ra, dec):
    d = OUT / "inputs" / "atlas" / sid
    d.mkdir(parents=True, exist_ok=True)
    tiles = ascii.read(inputs.get(f"{inputs.IBE}/search/wise/allwise/p3am_cdd", {"POS": f"{ra},{dec}"}).text.splitlines(),
                       format="ipac")
    sep = SkyCoord(tiles["crval1"], tiles["crval2"], unit="deg").separation(SkyCoord(ra, dec, unit="deg")).deg
    cid = str(tiles["coadd_id"][int(np.argmin(sep))])
    files = {}
    for band in (1, 3, 4):
        for kind in ("int", "unc"):
            dest = d / f"{cid}-w{band}-{kind}-3.fits"
            if not dest.exists():
                dest.write_bytes(inputs.get(url_of(cid, band, kind), {"center": f"{ra},{dec}", "size": f"{SIZE_DEG}",
                                                                       "gzip": "false"}).content)
            files[band, kind] = dest
    return cid, files


def gauss(xy, amp, x0, y0, sig, bkg):
    x, y = xy
    return amp * np.exp(-((x - x0) ** 2 + (y - y0) ** 2) / (2 * sig ** 2)) + bkg


def centroid(img, unc, w, pos, half, sig0):
    px, py = w.world_to_pixel(pos)
    ix, iy = round(float(px)), round(float(py))
    if not (half <= ix < img.shape[1] - half and half <= iy < img.shape[0] - half):
        return None
    sl = (slice(iy - half, iy + half + 1), slice(ix - half, ix + half + 1))
    yy, xx = np.mgrid[sl]
    d, e = img[sl], unc[sl]
    if not (np.isfinite(d).all() and np.isfinite(e).all() and (e > 0).all()):
        return None
    amp0, b0 = max(d.max() - np.median(d), 1e-3), np.median(d)
    lo = [0, px - 3, py - 3, sig0 / 2.5, b0 - 10 * amp0]
    hi = [20 * amp0, px + 3, py + 3, sig0 * 2.5, b0 + 10 * amp0]
    try:
        popt, _ = curve_fit(gauss, (xx.ravel(), yy.ravel()), d.ravel(), p0=[amp0, px, py, sig0, b0],
                            sigma=e.ravel(), bounds=(lo, hi), maxfev=4000)
    except (RuntimeError, ValueError):
        return None
    return w.pixel_to_world(popt[1], popt[2]).icrs, abs(popt[3])


def localise(sid, e):
    w = e["allwise"]
    ra, dec = w["ra"], w["dec"]
    cid, files = cutouts(sid, ra, dec)
    imgs = {b: (fits.getdata(files[b, "int"]).astype(float), fits.getdata(files[b, "unc"]).astype(float),
                WCS(fits.getheader(files[b, "int"]))) for b in (1, 3, 4)}
    t = inputs.allwise(OUT, f"atlas_refs_{sid}", ra, dec, REF_RADIUS_DEG,
                       "designation, ra, dec, w1mpro, w3mpro, w3snr, w4snr, cc_flags, ext_flg, nb",
                       "w3snr > 10 AND cc_flags = '0000' AND ext_flg = 0 AND nb = 1")
    target = SkyCoord(ra * u.deg, dec * u.deg)
    t = t[SkyCoord(t["ra"], t["dec"], unit="deg").separation(target).arcsec >= 2]
    stars = [(ra, dec, w["w3snr"], w["w4snr"], w["w1mpro"] - w["w3mpro"])]
    stars += [(r["ra"], r["dec"], r["w3snr"], r["w4snr"], r["w1mpro"] - r["w3mpro"]) for r in t]
    meas = []
    for sra, sdec, snr3, snr4, w1_w3 in stars:
        pos = SkyCoord(sra * u.deg, sdec * u.deg)
        c1, c3 = centroid(*imgs[1], pos, 8, 2.5), centroid(*imgs[3], pos, 8, 2.5)
        if c1 is None or c3 is None:
            continue
        d3 = c1[0].spherical_offsets_to(c3[0])
        meas.append((pos.separation(target).arcsec, snr3, snr4, w1_w3, d3[0].to_value(u.arcsec),
                     d3[1].to_value(u.arcsec), c3[1]))
    m = Table(rows=meas, names=["sep", "w3snr", "w4snr", "w1_w3", "d3ra", "d3dec", "w3_sigma_px"])
    res = {"label": e["label"], "allwise": w["designation"], "coadd_id": cid, "cutout_size_deg": SIZE_DEG,
           "n_refs_measured": len(m) - 1, "cutout_urls": [url_of(cid, b, k) for b in (1, 3, 4) for k in ("int", "unc")]}
    tg = m[m["sep"] < 2]
    if len(tg) != 1:
        res["status"] = f"target centroid not measured ({len(tg)} rows within 2 arcsec)"
        return res
    tg, ref = tg[0], m[m["sep"] >= 2]
    for snr_min in (29, 20, 15, 10):
        bright = ref[(ref["w3snr"] > snr_min) & (np.abs(ref["w1_w3"]) < 0.15)]
        if len(bright) >= 4:
            break
    mra, mde = np.mean(bright["d3ra"]), np.mean(bright["d3dec"])
    sra, sde = np.std(bright["d3ra"], ddof=1), np.std(bright["d3dec"], ddof=1)
    dra, dde = tg["d3ra"] - mra, tg["d3dec"] - mde
    frac = 1 - 1 / e["excess"][2]
    res.update({"status": "measured", "ref_rule": f"W3 SNR > {snr_min}, |W1-W3| < 0.15", "n_bright_refs": len(bright),
                "ref_sd_arcsec": [round(float(sra), 4), round(float(sde), 4)],
                "target_minus_ref_arcsec": [round(float(dra), 4), round(float(dde), 4)],
                "offset_arcsec": round(float(np.hypot(dra, dde)), 4),
                "chi2_2dof": round(float((dra / sra) ** 2 + (dde / sde) ** 2), 3), "w3_excess_share": round(frac, 4),
                "w3_width_over_refs": round(float(tg["w3_sigma_px"] / np.median(bright["w3_sigma_px"])), 3)})
    return res


excess = json.loads((OUT / "excess.json").read_text())
result = {}
for sid in inputs.STARS:
    result[sid] = localise(sid, excess[sid])
    r = result[sid]
    print(sid, r["label"], r["status"], r.get("offset_arcsec"), "chi2", r.get("chi2_2dof"), "refs", r.get("n_bright_refs"),
          flush=True)
(OUT / "localise.json").write_text(json.dumps(result, indent=1))
