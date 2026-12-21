"""Measure ZTF21aaoeqai and steady field sources in ASKAP image and cube cutouts.

Usage: python measure.py IMAGES CUBES OUT
IMAGES holds image.i.*.cont.taylor.0.restored.conv.fits cutouts (28 arcmin wide) and CUBES holds
image.restored.i.*.contcube.conv.fits cutouts (10 arcmin wide), both from CSIRO CASDA and centred on the target.
A CASDA login is needed to download them. archive_inputs.csv lists every file.
"""
import csv, glob, os, re, sys, warnings
import numpy as np
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from scipy.ndimage import distance_transform_edt, maximum_filter

warnings.filterwarnings("ignore")
TARGET = (168.66905, -24.86671)
COSD = np.cos(np.radians(TARGET[1]))
REF = 82358          # deepest image, used to select field sources
REFS = {"0.9": 82358, "1.4": 82905, "1.7": 35625}


def beam_fit(stamp, px, beam, fx, fy):
    """Amplitude of the restoring beam plus a constant, fitted within one beam major axis."""
    r = stamp.shape[0] // 2
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    dx, dy = -(xx - fx) * px, (yy - fy) * px
    pa = np.radians(beam[2])
    u, v = dx * np.sin(pa) + dy * np.cos(pa), dx * np.cos(pa) - dy * np.sin(pa)
    g = np.exp(-4 * np.log(2) * ((u / beam[0]) ** 2 + (v / beam[1]) ** 2))
    m = np.hypot(dx, dy) <= beam[0]
    a = np.c_[g[m], np.ones(m.sum())]
    c = np.linalg.lstsq(a, stamp[m], rcond=None)[0]
    return c[0], np.sqrt(np.mean((stamp[m] - a @ c) ** 2))


def flux(im, ra, dec):
    x, y = (float(v) for v in im["w"].all_world2pix(ra, dec, 0))
    r, ix, iy = int(np.ceil(1.1 * im["beam"][0] / im["px"])), int(round(x)), int(round(y))
    if min(ix, iy) < r or ix + r >= im["d"].shape[1] or iy + r >= im["d"].shape[0]:
        return np.nan, np.nan
    s = im["d"][iy - r:iy + r + 1, ix - r:ix + r + 1]
    return beam_fit(s, im["px"], im["beam"], x - ix, y - iy) if np.isfinite(s).all() else (np.nan, np.nan)


def load(path):
    h = fits.open(path)[0]
    hd, w = h.header, WCS(h.header).celestial
    d = np.squeeze(h.data).astype(float) * 1e3
    fr = next(hd[f"CRVAL{i}"] for i in range(1, 5) if str(hd.get(f"CTYPE{i}", "")).startswith("FREQ")) / 1e6
    px = abs(hd["CDELT2"]) * 3600
    im = dict(sb=int(re.search(r"SB(\d+)", path).group(1)), name=os.path.basename(path).split(".")[2], d=d, w=w, px=px,
              fr=fr, mjd=Time(hd["DATE-OBS"]).mjd, beam=(hd["BMAJ"] * 3600, hd["BMIN"] * 3600, hd["BPA"]))
    x, y = (float(v) for v in w.all_world2pix(*TARGET, 0))
    yy, xx = np.indices(d.shape)
    rr = np.hypot(xx - x, yy - y) * px
    v = d[(rr > 40) & (rr < 420) & np.isfinite(d)]
    if len(v) < 100:
        im["rms"] = np.nan
        return im
    s = 1.4826 * np.median(abs(v - np.median(v)))
    im["rms"] = v[abs(v - np.median(v)) < 4 * s].std()
    edge = distance_transform_edt(np.isfinite(d) & (d != 0)) * px / 60
    im["edge"] = float(edge[int(round(y)), int(round(x))])
    return im


def field_scale(a, b):
    """Flux scale of a relative to b from field sources, taking a spectral index of -0.75 between bands."""
    k = np.isfinite(a["F"]) & np.isfinite(b["F"])
    x, y = b["F"][k], a["F"][k]
    e = np.hypot(a["rms"], 0.06 * x)

    def slope(x, y, e):
        q = np.ones(len(x), bool)
        for _ in range(4):
            m = (x * y / e**2)[q].sum() / (x * x / e**2)[q].sum()
            q = abs(y - m * x) < 3.5 * e
        return m, int(q.sum())

    m, n = slope(x, y, e)
    rng = np.random.default_rng(0)
    boot = [slope(x[t], y[t], e[t])[0] for t in (rng.integers(0, len(x), len(x)) for _ in range(300))]
    ex = (a["fr"] / b["fr"]) ** -0.75
    return m / ex, np.std(boot) / ex, n


def write(path, head, rows):
    with open(path, "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([head] + rows)


def main(images, cubes, out):
    ims = [load(f) for f in sorted(glob.glob(os.path.join(images, "**", "image.i.*.taylor.0.*.fits"), recursive=True))]
    for im in ims:
        im["S"], im["res"] = flux(im, *TARGET)
    ims = [im for im in ims if np.isfinite(im["S"])]
    by = {im["sb"]: im for im in ims}
    ref = by[REF]
    d = np.nan_to_num(ref["d"])
    yy, xx = np.where((d == maximum_filter(d, size=int(round(40 / ref["px"])))) & (d > 18 * ref["rms"]))
    src = []
    for ra, de in np.array(ref["w"].all_pix2world(xx, yy, 0)).T:
        sep = np.hypot((ra - TARGET[0]) * COSD, de - TARGET[1]) * 60
        s, r = flux(ref, ra, de)
        if sep > 0.5 and np.isfinite(s) and s > 0.6 and r < 0.08 * s + 2 * ref["rms"]:
            src.append((sep, ra, de))
    src.sort()
    for im in ims:
        im["F"] = np.array([flux(im, a, b)[0] for _, a, b in src])
    pk = [(np.hypot((a - TARGET[0]) * COSD, b - TARGET[1]) * 60, a, b) for a, b in np.array(ref["w"].all_pix2world(xx, yy, 0)).T]
    nb = min(p for p in pk if p[0] > 3 and flux(ref, p[1], p[2])[0] > 5)
    rows = []
    for im in sorted(ims, key=lambda i: i["mjd"]):
        band = "0.9" if im["fr"] < 1000 else "1.4" if im["fr"] < 1500 else "1.7"
        r0 = by[REFS[band]]
        m, e, n = (1.0, 0.0, len(src)) if im is r0 else field_scale(im, r0)
        s = im["S"] / m
        rows.append([Time(im["mjd"], format="mjd").iso[:10], f"{im['mjd']:.4f}", f"SB{im['sb']}", im["name"], f"{im['fr']:.1f}",
                     f"{im['S']:.3f}", f"{im['rms']:.3f}", f"{m:.3f}", f"{e:.3f}", n, f"{s:.3f}", f"{np.hypot(im['rms'] / m, s * e):.3f}",
                     f"{flux(im, nb[1], nb[2])[0]:.3f}", f"{im['edge']:.1f}" if im["edge"] < 13 else ">13"])
    write(os.path.join(out, "radio_flux.csv"), ["date", "mjd", "sbid", "field", "freq_MHz", "flux_mJy", "rms_mJy", "field_scale",
          "field_scale_err", "n_field", "flux_scaled_mJy", "flux_scaled_err_mJy", "neighbor_mJy", "arcmin_to_image_edge"], rows)

    a, b = by[82309], by[82358]
    two = [["target", "0.0", f"{TARGET[0]:.5f}", f"{TARGET[1]:.5f}", "0.00", "0.00", f"{a['S']:.3f}", f"{a['rms']:.3f}", f"{b['S']:.3f}", f"{b['rms']:.3f}"]]
    pts = {(round(p[1], 5), round(p[2], 5)): p for p in src + [nb]}
    for sep, ra, de in sorted(pts.values()):
        fa, fb = flux(a, ra, de)[0], flux(b, ra, de)[0]
        if np.isfinite(fa + fb):
            two.append(["neighbor" if (sep, ra, de) == nb else "field", f"{sep:.1f}", f"{ra:.5f}", f"{de:.5f}", f"{(ra - TARGET[0]) * COSD * 60:.2f}",
                        f"{(de - TARGET[1]) * 60:.2f}", f"{fa:.3f}", f"{a['rms']:.3f}", f"{fb:.3f}", f"{b['rms']:.3f}"])
    write(os.path.join(out, "two_day_sources.csv"), ["source", "sep_arcmin", "ra_deg", "dec_deg", "dx_arcmin", "dy_arcmin", "flux_16feb_mJy",
          "rms_16feb_mJy", "flux_18feb_mJy", "rms_18feb_mJy"], two)

    band = []
    for sb in (82309, 82358):
        h = fits.open(glob.glob(os.path.join(cubes, f"*SB{sb}.contcube.conv.fits"))[0])[0]
        hd, w = h.header, WCS(h.header).celestial
        ax = next(i for i in range(1, 5) if str(hd.get(f"CTYPE{i}", "")).startswith("FREQ"))
        fr = (hd[f"CRVAL{ax}"] + (np.arange(hd[f"NAXIS{ax}"]) + 1 - hd[f"CRPIX{ax}"]) * hd[f"CDELT{ax}"]) / 1e6
        c = np.squeeze(h.data).astype("f4") * 1e3
        px, beam = abs(hd["CDELT2"]) * 3600, (hd["BMAJ"] * 3600, hd["BMIN"] * 3600, hd["BPA"])
        noise = np.array([1.4826 * np.nanmedian(abs(p - np.nanmedian(p))) for p in c])
        good = np.where(np.isfinite(noise) & (noise > 0) & (noise < 2.5 * np.nanmedian(noise)))[0]
        r = int(np.ceil(1.1 * beam[0] / px))
        for nm, ra, de in (("target", *TARGET), ("neighbor", nb[1], nb[2])):
            x, y = (float(v) for v in w.all_world2pix(ra, de, 0))
            ix, iy = int(round(x)), int(round(y))
            f = np.array([beam_fit(p, px, beam, x - ix, y - iy)[0] if np.isfinite(p).all() else np.nan for p in c[:, iy - r:iy + r + 1, ix - r:ix + r + 1]])
            for e in np.array_split(good, 9):
                g = e[np.isfinite(f[e])]
                q = noise[g] ** -2
                band.append([f"SB{sb}", nm, f"{fr[g].mean():.1f}", f"{(q * f[g]).sum() / q.sum():.3f}", f"{q.sum() ** -0.5:.3f}"])
    write(os.path.join(out, "band_flux.csv"), ["sbid", "source", "freq_MHz", "flux_mJy", "err_mJy"], band)
    print(len(rows), "epochs,", len(two) - 1, "field sources,", len(band), "band points")


if __name__ == "__main__":
    main(*sys.argv[1:4])
