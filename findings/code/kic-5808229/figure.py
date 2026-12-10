"""Skydex images for KIC 5808229: cutout.webp (Pan-STARRS1 gri, 60″, north up, unmarked) and plate.webp (square figure).

plate.webp, top row, in the Kepler Q7 detector frame (6 x 6 pixels of 3.98″): the median Kepler Q7 image and the
per-pixel pulse amplitude from heartbeat_pixel_check.py. Ticks mark the Gaia DR3 position of KIC 5808229. Bottom:
KBonus PSF light curve of Quarters 3 and 4 with the K95+ model from heartbeat_fit.py, six consecutive heartbeats.

Usage: python3 figure.py RUN_DIR OUT_DIR, after heartbeat_fit.py RUN_DIR and heartbeat_pixel_check.py RUN_DIR.
Needs: numpy, scipy, astropy, matplotlib, pillow. Downloads Pan-STARRS1 cutouts into RUN_DIR/ps1.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from PIL import Image, ImageDraw

import inputs
import sky

RA, DEC = inputs.TARGET
SID = inputs.SID
ORANGE = "#e8683a"
W = 1080
K = 58
SPAN = 92.0
YLIM = (-7.0, 13.0)
MAGMA = plt.get_cmap("magma")


def stamp(run):
    with fits.open(inputs.fetch("tpf_q7", run)) as h:
        d = h[1].data
        med = np.nanmedian(np.asarray(d["FLUX"])[d["QUALITY"] == 0], axis=0)
        return med, WCS(h[2].header)


def big(a):
    return np.kron(np.flipud(a), np.ones((K, K)))


def compass(im, wcs, length=34, pad=14):
    d = ImageDraw.Draw(im)
    f = sky.font(17)
    px, py = (float(v) for v in wcs.all_world2pix(RA, DEC, 0))
    arms = []
    for label, (ra, dec) in (("N", (RA, DEC + 1e-3)), ("E", (RA + 1e-3 / np.cos(np.radians(DEC)), DEC))):
        qx, qy = (float(v) for v in wcs.all_world2pix(ra, dec, 0))
        v = np.array([qx - px, -(qy - py)])
        arms.append((label, v / np.hypot(*v)))
    reach = np.array([[0, 0]] + [v * (length + 16) for _, v in arms])
    x0 = pad + 6 - reach[:, 0].min()
    y0 = im.height - pad - 6 - reach[:, 1].max()
    for label, v in arms:
        end = (x0 + v[0] * length, y0 + v[1] * length)
        d.line([(x0, y0), end], fill=sky.DIM, width=2)
        d.text((end[0] + v[0] * 12 - 5, end[1] + v[1] * 12 - 10), label, font=f, fill=sky.DIM)


def month(bkjd):
    return Time(bkjd + 2454833.0, format="jd").datetime.strftime("%b %Y")


def chart(t, y, m, width, height):
    fig = plt.figure(figsize=(width / 100, height / 100), dpi=100, facecolor="black")
    ax = fig.add_axes([0, 0, 1, 1], facecolor="black")
    ax.set_axis_off()
    ax.plot(t, y, "o", ms=1.5, mew=0, color=(0.62, 0.62, 0.62))
    o = np.argsort(t)
    gap = np.diff(t[o]) > 0.5
    tm, mm = t[o].astype(float), m[o].astype(float)
    mm[1:][gap] = np.nan
    ax.plot(tm, mm, color=ORANGE, lw=2.0)
    ax.set_xlim(t.min() - 0.5, t.min() - 0.5 + SPAN)
    ax.set_ylim(*YLIM)
    fig.canvas.draw()
    a = np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()
    plt.close(fig)
    return Image.fromarray(a)


def main():
    run, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    sky.ps1_cutout(RA, DEC, out / "cutout.webp", run / "ps1", mark=False)

    med, wcs = stamp(run)
    ny, nx = med.shape
    pulse = np.load(run / f"{SID}-pixel-amplitude-q7.npz")
    amp, (tx, ty) = pulse["amplitude"], pulse["target_xy"]
    floor = np.nanmin(med)
    panels = [
        sky.to_image(MAGMA(sky.norm(big(np.nan_to_num(med - floor)), 0, np.nanmax(med - floor), 300))[..., :3]),
        sky.to_image(MAGMA(np.clip(big(np.nan_to_num(amp)) / np.nanmax(amp), 0, 1))[..., :3]),
    ]
    labels = ["Kepler Q7 pixels", "pulse amplitude"]

    canvas = Image.new("RGB", (W, W), (0, 0, 0))
    d = ImageDraw.Draw(canvas)
    f, g = sky.font(22), sky.font(19)
    side = nx * K
    between = 72
    margin = (W - 2 * side - between) // 2
    top = 62
    for i, (im, label) in enumerate(zip(panels, labels)):
        x0 = margin + i * (side + between)
        sky.reticle(im, (tx + 0.5) * K, (ny - 0.5 - ty) * K, 0.42 * K, 0.5 * K, width=4)
        if i == 0:
            compass(im, wcs)
        canvas.paste(im, (x0, top))
        d.text((x0 + (side - d.textlength(label, font=f)) / 2, top - 36), label, font=f, fill=sky.INK)
    note = "Kepler Q7 detector frame · 3.98″ pixels · 24″ across"
    d.text(((W - d.textlength(note, font=g)) / 2, top + side + 14), note, font=g, fill=sky.DIM)

    lc = np.load(run / f"{SID}-heartbeat-psf.npz")
    left, cw, ch, gap = 50, 980, 216, 60
    y_chart = top + side + 102
    for k, q in enumerate((3, 4)):
        s = lc["quarter"] == q
        t = lc["time"][s]
        y0 = y_chart + k * (ch + gap)
        canvas.paste(chart(t, lc["detrended"][s] * 1000, lc["prediction"][s] * 1000, cw, ch), (left, y0))
        d.text((left + 6, y0 - 32), f"Q{q} · {month(t.min())} to {month(t.max())}", font=f, fill=sky.INK)
    px = ch / (YLIM[1] - YLIM[0])
    x, yb = left + cw - 8, y_chart + ch - 30
    d.line([(x, yb), (x, yb - 5 * px)], fill=(235, 235, 235), width=3)
    d.text((x - 12 - d.textlength("5 ppt", font=g), yb - 2.5 * px - 11), "5 ppt", font=g, fill=sky.DIM)
    foot = "KBonus PSF flux, 30-min cadences · K95+ model, P = 29.50247 d"
    d.text(((W - d.textlength(foot, font=g)) / 2, y_chart + 2 * ch + gap + 22), foot, font=g, fill=sky.DIM)
    sky.save(canvas, out / "plate.webp")


if __name__ == "__main__":
    main()
