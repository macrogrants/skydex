import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code/muse_1007pmroman")
import calio
from PIL import Image, ImageDraw
W = "work/muse_1007pmroman"
os.makedirs(W + "/pixel", exist_ok=True)
pas = pd.read_csv(W + "/passers_gaia.csv")
head = pas[pas.unknown_cand].sort_values("S", ascending=False).head(15)
print("pixel targets (cap15 unknown_cand)", len(head), flush=True)
P = pd.read_parquet(W + "/detections_fit.parquet")
targets = []
for _, r in head.iterrows():
    d = P[(P.cluster == r.cluster) & (P.fit_use)]
    for lab, sel in (("early", d[d.group == "EARLY"]), ("late1007", d[(d.group == "LATE") & (d.prog == 1007)])):
        if len(sel) == 0 and lab == "late1007":
            sel = d[d.group == "LATE"]
        if len(sel) == 0: continue
        b = sel.loc[sel.snr.idxmax()]
        targets.append(dict(cluster=int(r.cluster), epoch=lab, prog=int(b.prog), exp=str(b.exp),
                            det=int(b.det), x=float(b.x), y=float(b.y), snr=float(b.snr)))
tg = pd.DataFrame(targets); print(tg.to_string(), flush=True)
def stretch(img):
    v = img[np.isfinite(img)]
    if len(v) == 0 or np.nanstd(v) == 0: return np.zeros(img.shape, np.uint8)
    lo = np.percentile(v, 30); s = 1.4826 * np.nanmedian(np.abs(v - np.nanmedian(v)))
    z = np.arcsinh((img - lo) / (2 * max(s, 1e-9))) / np.arcsinh(40)
    return (255 * np.clip(np.nan_to_num(z, nan=0), 0, 1)).astype(np.uint8)
def wcentroid(img, x, y, sig=2.0, it=15):
    Y, X = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    for _ in range(it):
        w = np.exp(-0.5 * ((X - x) ** 2 + (Y - y) ** 2) / sig ** 2) * img; ssum = w.sum()
        if not np.isfinite(ssum) or ssum <= 0: return np.nan, np.nan
        nx = x + 2 * ((w * (X - x)).sum() / ssum); ny = y + 2 * ((w * (Y - y)).sum() / ssum)
        if np.hypot(nx - x, ny - y) < 1e-3: return nx, ny
        x, y = nx, ny
    return x, y
HALF = 55
rows = []
cache = {}
for _, r in tg.iterrows():
    key = "roman/public/%d/L2/%s_wfi%02d_f146_cal.asdf" % (r.prog, r.exp, r.det)
    try:
        if key not in cache:
            arr, meta = calio.read_cal(key, names=("data",), nchunk=1)
            cache[key] = np.asarray(arr["data"], dtype=float)
        img = cache[key]
    except Exception as e:
        rows.append(dict(cluster=r.cluster, epoch=r.epoch, verdict="FETCH_FAILED", detail=repr(e)[:160])); print(r.cluster, r.epoch, "FETCH_FAILED", repr(e)[:120], flush=True); continue
    x0 = int(round(r.x)); y0 = int(round(r.y))
    stamp = np.full((2 * HALF + 1, 2 * HALF + 1), np.nan)
    xa, xb = max(x0 - HALF, 0), min(x0 + HALF + 1, img.shape[1])
    ya, yb = max(y0 - HALF, 0), min(y0 + HALF + 1, img.shape[0])
    stamp[ya - (y0 - HALF):ya - (y0 - HALF) + (yb - ya), xa - (x0 - HALF):xa - (x0 - HALF) + (xb - xa)] = img[ya:yb, xa:xb]
    cx0, cy0 = r.x - (x0 - HALF), r.y - (y0 - HALF)
    bg = np.nanmedian(stamp)
    cx, cy = wcentroid(np.maximum(np.nan_to_num(stamp - bg), 0), cx0, cy0)
    off = float(np.hypot(cx - cx0, cy - cy0)) if np.isfinite(cx) else np.nan
    verdict = "PASS" if (np.isfinite(off) and off <= 2.0) else "FAIL"
    im = Image.fromarray(stretch(stamp)).convert("RGB").resize((222, 222), Image.NEAREST)
    dr = ImageDraw.Draw(im); sc = 222.0 / stamp.shape[0]
    ccx, ccy = cx0 * sc, cy0 * sc
    for dx, dy in [(1, 0), (-1, 0)]: dr.line([ccx + dx * 10, ccy + dy * 10, ccx + dx * 50, ccy + dy * 50], fill=(0, 220, 255), width=2)
    for dx, dy in [(0, 1), (0, -1)]: dr.line([ccx + dx * 10, ccy + dy * 10, ccx + dx * 50, ccy + dy * 50], fill=(0, 220, 255), width=2)
    fn = "%s/pixel/c%d_%s.png" % (W, r.cluster, r.epoch)
    im.save(fn, compress_level=6)
    rows.append(dict(cluster=r.cluster, epoch=r.epoch, prog=r.prog, exp=r.exp, det=r.det,
                     off_px=off, verdict=verdict, stamp=fn))
    print(r.cluster, r.epoch, verdict, "off %.2f px" % off, flush=True)
    if len(cache) > 3: cache.pop(next(iter(cache)))
pd.DataFrame(rows).to_csv(W + "/pixel_log.csv", index=False)
print(pd.DataFrame(rows).to_string(index=False), flush=True)
print("PIXEL DONE", flush=True)
