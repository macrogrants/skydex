"""Cut-outs from the S/N maps at Neptune's own rate (<ccd>_sn_bound0.npz written by B4_stack.py): the known moons, and the survivors outside
the glare zone that match no known moon (whole night, first half, second half).
usage: python -I code/satellite/B7_stamps.py <caldat> -> work/satellite/B7_<caldat>_moons.webp, B7_<caldat>_survivors_<k>.webp, B7_<caldat>.txt"""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")          # one thread per process, set before numpy is imported
import sys, os, json, numpy as np, pandas as pd
from PIL import Image, ImageDraw
night = sys.argv[1]; W = "work/satellite"; D = "%s/B4/%s" % (W, night); K = pd.read_csv("%s/B5_%s_known_moons.csv" % (W, night)); S = pd.read_csv("%s/B5_%s_survivors.csv" % (W, night)); out = open("%s/B7_%s.txt" % (W, night), "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s); out.write(s + "\n")
maps = {}
def getmap(ccd):
    if ccd not in maps:
        f = "%s/%s_sn_bound0.npz" % (D, ccd); maps[ccd] = np.load(f) if os.path.exists(f) else None
    return maps[ccd]
def xy(ccd, ra, dec):
    m = json.load(open("%s/%s_meta.json" % (D, ccd))); E = (ra - m["centre"][0]) * np.cos(np.radians(m["centre"][1])) * 3600.0; N = (dec - m["centre"][1]) * 3600.0
    return m["nx"] / 2.0 + (E * m["e1"][0] + N * m["n1"][0]) / 2.0, m["ny"] / 2.0 + (E * m["e1"][1] + N * m["n1"][1]) / 2.0
def tile(a, x, y, h, size, lo=-3.0, hi=10.0):
    x, y = int(round(x)), int(round(y)); c = np.zeros((2 * h + 1, 2 * h + 1), np.float32); ny, nx = a.shape
    ys = slice(max(y - h, 0), min(y + h + 1, ny)); xs = slice(max(x - h, 0), min(x + h + 1, nx)); c[ys.start - (y - h):ys.stop - (y - h), xs.start - (x - h):xs.stop - (x - h)] = a[ys, xs].astype(np.float32)
    g = (np.clip((c - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8); return Image.fromarray(g).resize((size, size), Image.NEAREST)
# known moons: one tile each (whole night), 3 x 3 grid
mo = K[K.reduced & (K.moon.str.contains("Nereid") == False)].reset_index(drop=True); canvas = Image.new("L", (512, 512)); d = ImageDraw.Draw(canvas); k = 0
for r in mo.itertuples():
    mp = getmap(r.ccd_expected)
    if mp is None: say("no S/N map for", r.ccd_expected, "(", r.moon, ")"); continue
    x, y = xy(r.ccd_expected, r.ra if r.found and np.isfinite(r.ra) else r.pred_ra, r.dec if r.found and np.isfinite(r.dec) else r.pred_dec); t = tile(mp["sn"], x, y, 32, 168); px, py = 2 + (k % 3) * 170, 2 + (k // 3) * 170; canvas.paste(t, (px, py))
    d.text((px + 3, py + 2), "%s  %s" % (r.moon.split(" (")[0].replace("S20", "S/20").replace("_", " "), ("S/N %.0f" % r.sn) if r.found and np.isfinite(r.sn) else "not detected"), fill=255); k += 1
    say("%-18s CCD %-3s x %.0f y %.0f %s" % (r.moon, r.ccd_expected, x, y, ("S/N %.1f VR %.2f, %.2f arcsec from the JPL position" % (r.sn, r.mag, r.sep_arcsec)) if r.found else "no peak within 3 arcsec; S/N map value at the predicted place %.1f" % float(mp["sn"][int(round(y)), int(round(x))])))
d.text((2 + (k % 3) * 170 + 6, 2 + (k // 3) * 170 + 6), "DECam VR %s\n167 x 120 s stacked at\nNeptune's rate. S/N maps,\n34 arcsec on a side,\ndetector orientation\n(east up, north left)" % night, fill=255)
canvas.save("%s/B7_%s_moons.webp" % (W, night), "WEBP", quality=82); say("wrote B7_%s_moons.webp" % night, os.path.getsize("%s/B7_%s_moons.webp" % (W, night)), "bytes")
# unmatched survivors outside the glare zone: rows of whole / first half / second half
U = S[(~S.glare) & (S.known.fillna("") == "")].sort_values("sn", ascending=False).reset_index(drop=True)
for page in range(0, len(U), 3):
    canvas = Image.new("L", (512, 512)); d = ImageDraw.Draw(canvas)
    for j, r in enumerate(U.iloc[page:page + 3].itertuples()):
        mp = getmap(r.ccd)
        if mp is None: say("no S/N map for", r.ccd); continue
        for i, key in enumerate(("sn", "s1", "s2")): canvas.paste(tile(mp[key], r.x, r.y, 32, 168), (2 + i * 170, 2 + j * 170))
        d.text((5, 4 + j * 170), "%s x%d y%d S/N %.1f (%.1f / %.1f)" % (r.ccd, r.x, r.y, r.sn, r.sn1, r.sn2), fill=255)
    canvas.save("%s/B7_%s_survivors_%d.webp" % (W, night, page // 3), "WEBP", quality=82)
say("%d unmatched survivors outside the glare zone drawn (columns: whole night, first half, second half; S/N maps at Neptune's rate, 34 arcsec)" % len(U))
