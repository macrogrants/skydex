"""Second-pass sheets for the blind viewing: enlarged tiles of the objects graded C or better in the first pass.
usage: 07b_pass2.py <prog> [per_image=3]
Reads grades_pass1.csv and key.csv (the key is used only to find the pixels; nothing from it is printed or drawn except
the anonymous view id). Per object, two rows of four tiles (+-3.3 arcsec, 2x): colour, residual colour, residual hard
stretch, detection map; then residuals of the bluest and the detection filter and of their half-stacks.
Writes work/lens/view/<prog>/pass2_XX.png."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, warnings, importlib
import numpy as np, pandas as pd
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lenslib as L, viewlib as V
dos = importlib.import_module("07_dossier")
warnings.filterwarnings("ignore")
prog = sys.argv[1]; per = int(sys.argv[2]) if len(sys.argv) > 2 else 3
D = "work/lens/view/%s/" % prog
g = pd.read_csv(D + "grades_pass1.csv")
key = pd.read_csv(D + "key.csv").set_index("vid")
vids = list(g[g.grade.isin(["A", "B", "C"])].vid)
crop, zoom = 60, 2
W = (2 * crop + 1) * zoom
c = L.HS; sl = (slice(c - crop, c + crop + 1), slice(c - crop, c + crop + 1))
cache = {}


def getcut(k):
    if isinstance(k.get("injfile"), str) and k.kind == "inj":
        f = k.injfile; j = int(k.injrow)
    else:
        f = "work/lens/cut/%s/%s.npz" % (prog, k.cell); j = int(k.idx)
    if f not in cache:
        if len(cache) > 4:
            cache.pop(next(iter(cache)))
        z = np.load(f, allow_pickle=True); cache[f] = (z["cut"], [str(x) for x in z["filts"]])
    return cache[f][0][j], cache[f][1]


def strip(vid):
    cut, filts = getcut(key.loc[vid])
    a = L.analyze(cut, filts, keep_maps=True)
    if a is None:
        return None
    use = sorted(a["use"], key=lambda i: int(filts[i][1:])); M = a["M"]
    u3 = use if len(use) <= 3 else [use[0], use[len(use) // 2], use[-1]]
    so = [M[(i, 0)]["so"] for i in u3]
    pk = np.nanmax([np.nanpercentile(cut[i, 0][c - 3:c + 4, c - 3:c + 4] / s_, 50) for i, s_ in zip(u3, so)])
    t = [("colour", V.rgb_of([cut[i, 0] for i in u3], so, soft=max(60.0, 0.6 * pk))),
         ("residual", V.rgb_of([M[(i, 0)]["res"] for i in u3], so, soft=max(12.0, 0.04 * pk))),
         ("residual hard", V.rgb_of([M[(i, 0)]["res"] for i in u3], so, soft=8.0))]
    Dm = a["Ds"]; gg = (np.clip((Dm + 2) / 10, 0, 1) * 255).astype(np.uint8); im3 = np.dstack([gg, gg, gg])
    lab = a["lab"]; edge = (lab > 0) & ((np.roll(lab, 1, 0) != lab) | (np.roll(lab, 1, 1) != lab)); im3[edge] = (255, 200, 0)
    t.append(("detection", im3))
    hi = max(8, 0.02 * pk)
    two = [use[0], use[-1]] if len(use) > 1 else [use[0]]
    for i in two:
        t.append((filts[i] + " resid", dos.grey(M[(i, 0)]["res"], M[(i, 0)]["so"], -3, hi)))
    for i in two:
        if (i, 1) in M and (i, 2) in M:
            t.append((filts[i] + " A|B", None, dos.grey(M[(i, 1)]["res"], M[(i, 1)]["so"], -3, hi), dos.grey(M[(i, 2)]["res"], M[(i, 2)]["so"], -3, hi)))
    im = Image.new("RGB", (4 * (W + 4), 2 * (W + 14)), (0, 0, 0)); dr = ImageDraw.Draw(im)
    for k, tt in enumerate(t[:8]):
        x = (k % 4) * (W + 4); y = (k // 4) * (W + 14)
        if tt[1] is None:      # two half-stacks side by side at 1x
            for h, arr in enumerate(tt[2:]):
                p = Image.fromarray(arr[sl][::-1]); im.paste(p, (x + h * (W // 2 + 1), y + 12 + W // 4))
        else:
            im.paste(Image.fromarray(tt[1][sl][::-1]).resize((W, W), Image.BICUBIC), (x, y + 12))
        dr.text((x + 2, y), ("%s  " % vid if k == 0 else "") + tt[0], fill=(255, 255, 0))
    segs = pd.DataFrame(a["segs"])
    return im


out = []
for n, v in enumerate(vids):
    s = strip(v)
    if s is not None:
        out.append(s)
for n in range(0, len(out), per):
    grp = out[n:n + per]
    sh = Image.new("RGB", (grp[0].size[0], sum(x.size[1] for x in grp)), (0, 0, 0)); y = 0
    for x in grp:
        sh.paste(x, (0, y)); y += x.size[1]
    sh.save(D + "pass2_%02d.png" % (n // per + 1))
print("pass 2:", len(out), "objects on", (len(out) + per - 1) // per, "images")
