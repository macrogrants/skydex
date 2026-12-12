"""Panels for visual grading: colour composite, residual composite, detection map with segments."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np
from PIL import Image, ImageDraw
import lenslib as L


def _stretch(a, lo, hi):
    return np.clip((np.arcsinh((a - lo) / hi * 10) / np.arcsinh(10)), 0, 1)


def rgb_of(imgs, sig, soft=30.0):
    """imgs: list of 1-3 arrays ordered blue..red, each divided by its noise sig; returns uint8 RGB (red filter -> R)."""
    z = [np.nan_to_num(im / s) for im, s in zip(imgs, sig)]
    if len(z) == 1:
        r = g = b = z[0]
    elif len(z) == 2:
        b, r = z[0], z[1]; g = 0.5 * (b + r)
    else:
        b, g, r = z[0], z[len(z) // 2], z[-1]
    out = np.dstack([_stretch(c, -1.5, soft) for c in (r, g, b)])
    return (out * 255).astype(np.uint8)


def panels(cut, filts, zoom=2, mode="real", a=None):
    """returns PIL image of 3 panels side by side: colour, residual colour, detection map with segment outlines."""
    filts = list(filts)
    if a is None:
        a = L.analyze(cut, filts, mode=mode, keep_maps=True)
    if a is None:
        return None, None
    use = a["use"]; M = a["M"]
    use = sorted(use, key=lambda i: int(filts[i][1:]))
    if len(use) > 3:
        use = [use[0], use[len(use) // 2], use[-1]]
    so = [M[(i, 0)]["so"] for i in use]
    im1 = rgb_of([cut[i, 0] for i in use], so, soft=60.0)
    im2 = rgb_of([M[(i, 0)]["res"] for i in use], so, soft=12.0)
    D = a["Ds"]
    g = (np.clip((D + 2) / 10, 0, 1) * 255).astype(np.uint8)
    im3 = np.dstack([g, g, g])
    lab = a["lab"]
    for s in a["segs"]:
        pass
    edge = (lab > 0) & ~(np.roll(lab, 1, 0) == lab) | (lab > 0) & ~(np.roll(lab, 1, 1) == lab)
    im3[edge] = (255, 200, 0)
    S = L.S
    tiles = []
    for im in (im1, im2, im3):
        p = Image.fromarray(im[::-1]).resize((S * zoom, S * zoom), Image.LANCZOS if zoom < 3 else Image.BICUBIC)   # flip so that +y is up
        tiles.append(p)
    W = S * zoom
    out = Image.new("RGB", (3 * W + 4, W), (40, 40, 40))
    for k, p in enumerate(tiles):
        out.paste(p, (k * (W + 2), 0))
    return out, a


def sheet(items, ncol=3, zoom=1.25, label=True):
    """items: list of (label, PIL panel triple). returns a contact sheet."""
    if not items:
        return None
    w, h = items[0][1].size
    w2, h2 = int(w * zoom / 2), int(h * zoom / 2)
    nrow = (len(items) + ncol - 1) // ncol
    lab_h = 14 if label else 0
    sh = Image.new("RGB", (ncol * (w2 + 6), nrow * (h2 + lab_h + 4)), (0, 0, 0))
    dr = ImageDraw.Draw(sh)
    for k, (lb, im) in enumerate(items):
        x = (k % ncol) * (w2 + 6); y = (k // ncol) * (h2 + lab_h + 4)
        sh.paste(im.resize((w2, h2), Image.LANCZOS), (x, y + lab_h))
        if label:
            dr.text((x + 2, y), str(lb), fill=(255, 255, 0))
    return sh


def pair_panel(cut, filts, a=None):
    """two panels at native pixels: colour composite and residual composite (first-pass viewing)."""
    filts = list(filts)
    if a is None:
        a = L.analyze(cut, filts, keep_maps=True)
    if a is None:
        return None, None
    use = sorted(a["use"], key=lambda i: int(filts[i][1:])); M = a["M"]
    if len(use) > 3:
        use = [use[0], use[len(use) // 2], use[-1]]
    so = [M[(i, 0)]["so"] for i in use]
    # stretch adapts to the galaxy: deep stacks would otherwise saturate (peak S/N of thousands)
    pk = np.nanmax([np.nanpercentile(cut[i, 0][L.HS - 3:L.HS + 4, L.HS - 3:L.HS + 4] / s_, 50) for i, s_ in zip(use, so)])
    im1 = rgb_of([cut[i, 0] for i in use], so, soft=max(60.0, 0.6 * pk))
    im2 = rgb_of([M[(i, 0)]["res"] for i in use], so, soft=max(12.0, 0.04 * pk))
    S = L.S
    out = Image.new("RGB", (2 * S + 2, S), (40, 40, 40))
    out.paste(Image.fromarray(im1[::-1]), (0, 0)); out.paste(Image.fromarray(im2[::-1]), (S + 2, 0))
    return out, a


def sheet24(items, ncol=4):
    w, h = items[0][1].size
    nrow = (len(items) + ncol - 1) // ncol
    sh = Image.new("RGB", (ncol * (w + 4), nrow * (h + 14)), (0, 0, 0))
    dr = ImageDraw.Draw(sh)
    for k, (lb, im) in enumerate(items):
        x = (k % ncol) * (w + 4); y = (k // ncol) * (h + 14)
        sh.paste(im, (x, y + 12)); dr.text((x + 2, y), str(lb), fill=(255, 255, 0))
    return sh
