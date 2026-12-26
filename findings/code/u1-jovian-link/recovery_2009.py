"""Recheck the CFHT centers, estimate r magnitudes and render the 2009 sequence.

Run with Python, numpy, scipy, requests, fitsio, sep and Pillow. Optional argument
is a directory containing 1110583p.fits through 1110586p.fits. By default cache
the downloads locally. Writes four WebPs to a new or existing replay_2009 folder.

calibration_2009.csv freezes each Gaia DR3 solution locally about the orbit
prediction (ICRS degrees). x,y are zero-based pixels. dx_e through dy_n are
pixels per arcsecond east/north from the quadratic star fit. sigma and trail
components are in pixels. The local linear approximation spans only 12.1".
The measured RA/Dec columns in test_y.csv are used only to verify the result.
"""

import csv
import hashlib
import sys
from pathlib import Path

import fitsio
import numpy as np
import requests
import sep
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent
FOV = 12.1


def load(row, folder):
    path = folder / (row["source"] + ".fits")
    if not path.exists():
        response = requests.get(row["url"], timeout=120)
        response.raise_for_status()
        if not response.content.startswith(b"SIMPLE  ="):
            raise ValueError("Expected a FITS file from CADC")
        path.write_bytes(response.content)
    # CADC can repack a cutout. sha256 records the original file. Check the
    # actual detector values as little-endian float32, row major, before masking.
    header = fitsio.read_header(str(path), ext=1)
    assert str(header["EXPNUM"]) + "p" == row["source"] and header["EXTVER"] == 32
    mid = header["MJD-OBS"] + header["EXPTIME"] / 172800
    assert abs(mid - float(row["mjd"])) * 86400 < 1
    image = fitsio.read(str(path), ext=1).astype("f4")
    if hashlib.sha256(image.astype("<f4", copy=False).tobytes()).hexdigest() != row["pixel_sha256"]:
        raise ValueError(f"Check detector pixels for {path}")
    bad = ~np.isfinite(image) | (image >= 55000)
    bad[:, :32] = bad[:, 2080:] = bad[4612:] = True
    image[bad] = np.nanmedian(image)
    sep.Background(image, bw=64, bh=64).subfrom(image)
    return image, header


def fit_trail(image, pixel, sigma, trail):
    x, y = np.rint(pixel).astype(int)
    yy, xx = np.mgrid[y-9:y+10, x-9:x+10]
    stamp = image[yy, xx]
    t = np.linspace(-0.5, 0.5, 11)[:, None, None]

    def residual(q):
        dx, dy, flux, sky = q
        u = xx - pixel[0] - dx - t * trail[0]
        v = yy - pixel[1] - dy - t * trail[1]
        psf = np.exp(-0.5 * (u*u + v*v) / sigma**2).mean(axis=0)
        return (sky + flux * psf / psf.sum() - stamp).ravel()

    bounds = ([-5, -5, 0, -np.inf], [5, 5, np.inf, np.inf])
    fit = least_squares(residual, [0, 0, stamp.max()*25., 0], bounds=bounds)
    if not fit.success:
        raise RuntimeError(fit.message)
    return fit.x[:2], fit.x[2]


def r_magnitude(flux, header):
    # CFHT Elixir calibration for the original MegaCam r filter.
    if header["FILTER"] != "r.MP9601" or header["PHOT_X"] != 0:
        raise ValueError("Expected the 2009 CFHT r filter with zero color term")
    if not np.isfinite(flux) or flux <= 0:
        raise ValueError("Expected a positive fitted flux")
    instrumental = -2.5 * np.log10(flux / header["EXPTIME"])
    return instrumental + header["PHOT_C"] + header["PHOT_K"] * (header["AIRMASS"] - 1)


def replay(folder):
    with (ROOT / "test_y.csv").open() as f:
        rows = list(csv.DictReader(f))
    with (ROOT / "calibration_2009.csv").open() as f:
        cal = list(csv.DictReader(f))
    predictions = np.array([[c["pred_ra"], c["pred_dec"]] for c in cal], float)
    origin = predictions.mean(axis=0)
    scale = 3600 * np.array([np.cos(np.deg2rad(origin[1])), 1])
    axis = (0.5 - (np.arange(512) + 0.5) / 512) * FOV
    grid = np.array(np.meshgrid(axis, axis)).reshape(2, -1)
    out = Path("replay_2009")
    out.mkdir(exist_ok=True)
    for row, c, forecast in zip(rows, cal, predictions, strict=True):
        assert row["source"] == c["source"]
        image, header = load(row, folder)
        pixel = np.array([c["x"], c["y"]], float)
        mat = np.array([[c["dx_e"], c["dx_n"]], [c["dy_e"], c["dy_n"]]], float)
        trail = np.array([c["trail_x"], c["trail_y"]], float)
        offset, flux = fit_trail(image, pixel, float(c["sigma"]), trail)
        error = np.linalg.solve(mat, offset)
        measured = np.array([row["ra"], row["dec"]], float)
        np.testing.assert_allclose(error, (measured - forecast) * scale, atol=0.001)
        pos = (forecast - origin) * scale
        xy = pixel[:, None] + mat @ (grid - pos[:, None])
        stamp = map_coordinates(image, xy[::-1], order=1).reshape(512, 512)
        x, y = np.rint(pixel).astype(int)
        sky = image[y-65:y+66, x-65:x+66]
        noise = 1.4826 * np.median(abs(sky - np.median(sky)))
        gray = np.clip((stamp / noise + 1.65) * (255 / 5.95), 0, 255).astype("uint8")
        Image.fromarray(gray).save(out / (row["source"] + ".webp"), lossless=True)
        print(row["source"], "error (arcsec)", round(np.linalg.norm(error), 4),
              "crosshair", np.round(0.5 - pos / FOV, 6),
              f"approximate r {r_magnitude(flux, header):.2f}")


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / ".cache"
    folder.mkdir(exist_ok=True)
    replay(folder)
