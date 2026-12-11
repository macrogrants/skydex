"""Skydex images: cutouts.webp, a 512 px 2x2 mosaic of visible-light cutouts (3 arcmin each, north up, east left,
ticks on the star, same order as the figure; Pan-STARRS1 gri via sky.py north of -30 deg; south of it SkyMapper DR4
g, r, i from CDS hips2fits, balanced on the field stars, black point 1.5 sigma above the sky) and figure.webp: each star at WISE 3.4 and 22 um (CDS hips2fits; background-subtracted,
divided by the clipped noise, asinh stretch normalised to the star's peak, magma colour map), and measured /
photosphere flux at J, H and W1-W4 with the photosphere + blackbody model from excess.py, in greys.

usage: python3 figure.py [RUN] OUT_DIR    needs RUN/excess.json
"""
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from astropy.io import fits
from astropy.stats import sigma_clipped_stats
from PIL import Image, ImageDraw

import inputs
import sky

RUN, OUT = inputs.run_dir(), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
CACHE = RUN / "inputs" / "hips"
CACHE.mkdir(exist_ok=True)
INK, DIM = (232, 232, 232), (140, 140, 140)
STYLES = ({"grey": "#f0f0f0", "line": "-", "marker": "o", "face": "#f0f0f0"},
          {"grey": "#c4c4c4", "line": (0, (7, 4)), "marker": "s", "face": "black"},
          {"grey": "#9c9c9c", "line": (0, (1.5, 3)), "marker": "^", "face": "#9c9c9c"},
          {"grey": "#7c7c7c", "line": (0, (7, 3, 1.5, 3)), "marker": "D", "face": "black"})


def hips(sid, ra, dec, survey, size, fmt, fov_deg):
    path = CACHE / f"{sid}_{survey.replace('/', '_')}_{size}.{fmt}"
    if not path.exists():
        path.write_bytes(inputs.get("https://alasky.cds.unistra.fr/hips-image-services/hips2fits", {
            "hips": survey, "width": size, "height": size, "fov": fov_deg, "projection": "TAN", "coordsys": "icrs",
            "ra": ra, "dec": dec, "format": fmt}).content)
    return path


def infrared(sid, ra, dec, band):
    data = np.asarray(fits.getdata(hips(sid, ra, dec, f"CDS/P/allWISE/W{band}", 240, "fits", 0.05)), float)
    _, median, sigma = sigma_clipped_stats(data, sigma=2.5)
    z = (data - median) / sigma - 1
    n = data.shape[0]
    core = z[n // 2 - 6:n // 2 + 7, n // 2 - 6:n // 2 + 7]
    y = np.clip(np.arcsinh(z / 4) / np.arcsinh(core.max() / 4), 0, 1)[::-1]
    return Image.fromarray((matplotlib.colormaps["magma"](y)[..., :3] * 255).astype(np.uint8))


def skymapper(sid, ra, dec, k=400):
    planes = {}
    for b in "gri":
        d = np.nan_to_num(np.asarray(fits.getdata(hips(sid, ra, dec, f"CDS/P/Skymapper/DR4/{b}", 512, "fits", 0.05)), float))
        planes[b] = (d - np.median(d))[::-1]
    sig = 1.4826 * np.median(abs(planes["r"]))
    bright = planes["r"] > 50 * sig
    for b in "gi":
        planes[b] *= np.median(planes["r"][bright] / np.clip(planes[b][bright], 1e-6, None))
    return sky.to_image(sky.colour([planes[b] - 1.5 * sig for b in "irg"], k * sig))


def ticks(img):
    d = ImageDraw.Draw(img)
    n = img.width
    c, a, b = n / 2, n * 11 / 180, n * 22 / 180
    w = max(2, n // 170)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.line([(c + dx * a, c + dy * a), (c + dx * b, c + dy * b)], fill=(200, 200, 200), width=w)
    return img


def webp(img, path, limit=150 * 1024):
    for q in (90, 86, 82, 78, 74, 70, 65, 60, 55, 50):
        buf = io.BytesIO()
        img.save(buf, "WEBP", quality=q, method=6)
        if buf.tell() <= limit:
            path.write_bytes(buf.getvalue())
            print(path.name, q, buf.tell())
            return
    raise SystemExit(f"{path} does not fit {limit} bytes")


def chart(width, height):
    mono = next((f for f in ("Menlo", "DejaVu Sans Mono")
                 if any(f in x.name for x in matplotlib.font_manager.fontManager.ttflist)), "monospace")
    plt.rcParams.update({"font.family": mono, "font.size": 15, "axes.edgecolor": "#5a5a5a", "axes.labelcolor": "#e8e8e8",
                         "xtick.color": "#9c9c9c", "ytick.color": "#9c9c9c", "axes.linewidth": 1})
    fig = plt.figure(figsize=(width / 100, height / 100), dpi=100, facecolor="black")
    ax = fig.add_axes([0.1, 0.16, 0.7, 0.8], facecolor="black")
    ax.axhline(1, color="#3a3a3a", lw=1, ls=(0, (1, 3)), zorder=1)
    ax.set(xscale="log", yscale="log", xlim=(1.0, 30), ylim=(0.5, 700))
    ends = []
    for (sid, label, _, _), st, nudge in zip(stars, STYLES, (0.94, 0.98, 1.02, 1.06)):
        s = excess[sid]["sed"]
        ax.plot(s["model_um"], s["model_ratio"], color=st["grey"], lw=2, ls=st["line"], zorder=2)
        ax.errorbar([p["um"] * nudge for p in s["points"]], [p["ratio"] for p in s["points"]],
                    yerr=[p["err"] for p in s["points"]], fmt=st["marker"], ms=8, mfc=st["face"], mec=st["grey"],
                    mew=1.8, ecolor=st["grey"], elinewidth=1.5, capsize=0, zorder=3)
        ends.append([label, s["model_um"][-1], s["model_ratio"][-1]])
    ax.set_xticks([1.235, 1.662, 3.35, 4.6, 11.56, 22.09], ["J", "H", "3.4", "4.6", "12", "22"])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_yticks([1, 10, 100], ["1", "10", "100"])
    ax.set_xlabel("wavelength (µm)")
    ax.set_ylabel("measured / photosphere")
    ax.grid(axis="y", color="#262626", lw=1, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.canvas.draw()
    pix = sorted(([lab, *ax.transData.transform((x, y))] for lab, x, y in ends), key=lambda e: e[2])
    for k in range(1, len(pix)):
        pix[k][2] = max(pix[k][2], pix[k - 1][2] + 24)
    for lab, x, y in pix:
        fig.text((x + 10) / width, y / height, lab, va="center", color="#e8e8e8", fontsize=15)
    fig.canvas.draw()
    img = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[..., :3].copy())
    plt.close(fig)
    return img


excess = json.loads((RUN / "excess.json").read_text())
stars = [(sid, excess[sid]["label"], excess[sid]["gaia_dr3"]["ra"], excess[sid]["gaia_dr3"]["dec"]) for sid in inputs.STARS]

W, P, IN, PAIR, TOP = 1080, 220, 12, 56, 16
left = (W - 4 * P - 2 * IN - PAIR) // 2
canvas = Image.new("RGB", (W, W), (0, 0, 0))
d = ImageDraw.Draw(canvas)
for k, (sid, label, ra, dec) in enumerate(stars):
    row, col = divmod(k, 2)
    x0, y0 = left + col * (2 * P + IN + PAIR), TOP + row * (P + 70)
    f = sky.font(22)
    d.text((x0 + (2 * P + IN - d.textlength(label, font=f)) / 2, y0), label, font=f, fill=INK)
    for c, (band, lab) in enumerate(((1, "3.4 µm"), (4, "22 µm"))):
        x, y = x0 + c * (P + IN), y0 + 32
        canvas.paste(ticks(infrared(sid, ra, dec, band).resize((P, P), Image.BICUBIC)), (x, y))
        d.rectangle([x - 1, y - 1, x + P, y + P], outline=(70, 70, 70), width=1)
        f = sky.font(17)
        d.text((x + (P - d.textlength(lab, font=f)) / 2, y + P + 6), lab, font=f, fill=DIM)
canvas.paste(chart(1040, 430), (20, TOP + 2 * (P + 70) + 4))
sub = "WISE 2010 · 3′ fields · N up, E left"
f = sky.font(17)
d.text(((W - d.textlength(sub, font=f)) / 2, W - 30), sub, font=f, fill=DIM)
webp(canvas, OUT / "figure.webp")

TILES = RUN / "cutouts"
TILES.mkdir(exist_ok=True)
N, GAP = 512, 4
T = (N - GAP) // 2
mosaic = Image.new("RGB", (N, N), (0, 0, 0))
d = ImageDraw.Draw(mosaic)
f = sky.font(15)
for k, (sid, label, ra, dec) in enumerate(stars):
    path = TILES / f"{label[:5].lower()}.webp"
    if dec > -30:
        tile = sky.ps1_cutout(ra, dec, path, RUN / "inputs" / "ps1", fov=180.0, mark=False)
    else:
        tile = sky.save(skymapper(sid, ra, dec), path)
    row, col = divmod(k, 2)
    x, y = col * (T + GAP), row * (T + GAP)
    mosaic.paste(ticks(tile.convert("RGB").resize((T, T), Image.LANCZOS)), (x, y))
    d.rectangle([x, y, x + T - 1, y + T - 1], outline=(70, 70, 70), width=1)
    d.text((x + (T - d.textlength(label, font=f)) / 2, y + T - 24), label, font=f, fill=INK, stroke_width=2, stroke_fill=(0, 0, 0))
webp(mosaic, OUT / "cutouts.webp")
