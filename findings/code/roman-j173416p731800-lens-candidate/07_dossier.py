"""Enlarged second-pass view and measurements of one target.
usage: 07_dossier.py <prog> <cell> <idx> <out_png> [zoom]
Top row: colour composite, residual composite, detection map with numbered segments.
Rows below: every filter's image and residual (full stack), then residuals of the two half-stacks A and B.
Prints the segment table."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, warnings
import numpy as np, pandas as pd
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lenslib as L, viewlib as V
warnings.filterwarnings("ignore")


def grey(a, s, lo=-2, hi=12):
    z = np.nan_to_num(a / s)
    g = (np.clip((z - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)
    return np.dstack([g, g, g])


def dossier(cut, filts, out, zoom=3, crop=60, title=""):
    a = L.analyze(cut, filts, keep_maps=True)
    if a is None:
        return None
    S = L.S; c = L.HS
    sl = (slice(c - crop, c + crop + 1), slice(c - crop, c + crop + 1))
    use = sorted(a["use"], key=lambda i: int(filts[i][1:])); M = a["M"]
    u3 = use if len(use) <= 3 else [use[0], use[len(use) // 2], use[-1]]
    so = [M[(i, 0)]["so"] for i in u3]
    tiles = []
    pk = np.nanmax([np.nanpercentile(cut[i, 0][c - 3:c + 4, c - 3:c + 4] / s_, 50) for i, s_ in zip(u3, so)])
    tiles.append(("colour " + "/".join(filts[i] for i in u3), V.rgb_of([cut[i, 0] for i in u3], so, soft=max(60.0, 0.6 * pk))))
    tiles.append(("residual colour", V.rgb_of([M[(i, 0)]["res"] for i in u3], so, soft=max(12.0, 0.04 * pk))))
    tiles.append(("residual colour (hard stretch)", V.rgb_of([M[(i, 0)]["res"] for i in u3], so, soft=12.0)))
    D = a["Ds"]; g = (np.clip((D + 2) / 10, 0, 1) * 255).astype(np.uint8); im3 = np.dstack([g, g, g])
    lab = a["lab"]
    edge = (lab > 0) & ((np.roll(lab, 1, 0) != lab) | (np.roll(lab, 1, 1) != lab))
    im3[edge] = (255, 200, 0)
    tiles.append(("detection map", im3))
    row2 = []
    for i in use:
        row2.append((filts[i] + " image", grey(cut[i, 0], M[(i, 0)]["so"], -2, 40)))
        row2.append((filts[i] + " residual", grey(M[(i, 0)]["res"], M[(i, 0)]["so"], -3, max(8, 0.02 * pk))))
    row3 = []
    for i in use:
        for h, nm in ((1, "A"), (2, "B")):
            if (i, h) in M:
                row3.append(("%s half %s resid" % (filts[i], nm), grey(M[(i, h)]["res"], M[(i, h)]["so"], -3, max(8, 0.02 * pk / 1.4))))
    W = (2 * crop + 1) * zoom
    rows = [tiles, row2, row3]
    ncol = max(len(r) for r in rows)
    nrows = sum((len(r) + ncol - 1) // ncol for r in rows if r)
    sh = Image.new("RGB", (ncol * (W + 4), nrows * (W + 16) + 14), (0, 0, 0))
    dr = ImageDraw.Draw(sh)
    dr.text((2, 0), title, fill=(255, 255, 255))
    y = 14
    for r in rows:
        for k, (nm, im) in enumerate(r):
            x = (k % ncol) * (W + 4); yy = y + (k // ncol) * (W + 16)
            p = Image.fromarray(im[sl][::-1]).resize((W, W), Image.NEAREST if zoom >= 4 else Image.BICUBIC)
            sh.paste(p, (x, yy + 12)); dr.text((x + 2, yy), nm, fill=(255, 255, 0))
            if nm == "detection map":
                for j, s in enumerate(a["segs"]):
                    px = x + (s["x"] + a["xc"] - (c - crop)) * zoom; py = yy + 12 + W - (s["y"] + a["yc"] - (c - crop)) * zoom
                    if 0 < px - x < W and 0 < py - yy - 12 < W:
                        dr.text((px + 4, py - 4), str(j), fill=(0, 255, 255))
        if r:
            y += ((len(r) + ncol - 1) // ncol) * (W + 16)
    sh.save(out)
    return a


def segtable(a, filts):
    s = pd.DataFrame(a["segs"])
    if not len(s):
        return "no segments"
    s["r_as"] = s.r * L.PIX
    cols = ["r_as", "th", "npix", "ep", "dth", "curv", "sn_det"] + [c for c in s.columns if c.startswith("sn_f")] + [c for c in s.columns if c.startswith("snA_") or c.startswith("snB_")] + \
           ["col", "ecol", "dcol", "signif", "blue", "arc", "pair", "counter"]
    return s[[c for c in cols if c in s.columns]].round(2).to_string()


if __name__ == "__main__":
    prog, cell, idx, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    zoom = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    z = np.load("work/lens/cut/%s/%s.npz" % (prog, cell), allow_pickle=True)
    filts = [str(f) for f in z["filts"]]
    tab = pd.DataFrame(z["tab"])
    a = dossier(z["cut"][idx], filts, out, zoom, title="%s %s #%d  RA %.5f Dec %.5f  m15 %.2f" % (prog, cell, idx, tab.ra[idx], tab.dec[idx], tab.mag15[idx]))
    if a:
        print("grade", a["grade"], "gcol", round(a["gcol"], 2), "q", round(a["q"], 2), "ring_b", round(a["ring_b"], 1))
        print(segtable(a, filts))
