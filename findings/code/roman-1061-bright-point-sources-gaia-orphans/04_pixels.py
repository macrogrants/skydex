import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Pixel vetting (RULES frozen): L3 coadd stamps in F158+F062 at master
# (x,y) per finalist, per-cell star references; PASS = peak S/N>=5 and
# peak offset <=10px in BOTH filters. Method adapted from
# muse_roman213excess/05c_pixels.py (read-only). Contact montages saved.
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code/highz")
import l3io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "work/muse_1061orphan"
R = pd.read_csv(f"{OUT}/finalists_pixel.csv")
P = pd.read_parquet("work/muse_roman213excess/parent1061_dedup.parquet",
                    columns=["cell", "x", "y", "ext_f158", "f2_f158", "e2_f158"])
VISIT = {"f158": "01001001006001", "f062": "01001001004001"}
cache = {}
def getcell(cell, f):
    k = (cell, f)
    if k not in cache:
        key = f"roman/public/1061/L3/r01061_p_v{VISIT[f]}_{cell}_{f}_coadd.asdf"
        cache[k] = l3io.read_array(key, "data")
    return cache[k]

def measure(a, cx, cy):
    h, w = a.shape[-2], a.shape[-1]
    xi = min(max(cx, 40), w - 41); yi = min(max(cy, 40), h - 41)
    cut = a[yi - 30:yi + 31, xi - 30:xi + 31].astype(float)
    yy, xx = np.mgrid[-30:31, -30:31]; rr = np.hypot(xx, yy)
    cut = cut - np.nanmedian(cut[rr > 22])
    cen = cut[26:35, 26:35]; pk = np.nanargmax(cen); py, px = np.unravel_index(pk, cen.shape)
    off = float(np.hypot(px - 4, py - 4)); ap7 = np.nansum(cut[rr <= 7]); pk3 = np.nansum(cut[29:32, 29:32])
    pf = float(pk3 / ap7) if ap7 and np.isfinite(ap7) else np.nan
    mad = np.nanmedian(np.abs(cut[rr > 22] - np.nanmedian(cut[rr > 22]))) * 1.4826
    snr = float(np.nanmax(cen) / mad) if mad > 0 else np.nan
    return cut, off, pf, snr

starref = {}
for cell in sorted(set(R.cell.astype(str))):
    sub = P[(P.cell.astype(str) == cell)]
    sn158 = sub.f2_f158.to_numpy(float) / sub.e2_f158.to_numpy(float)
    sel = np.where((sub.ext_f158.to_numpy(float) < 0.5) & (sn158 >= 20))[0]
    starref[cell] = {}
    if len(sel):
        order = sel[np.argsort(-sub.f2_f158.to_numpy(float)[sel])[:8]]
        starref[cell] = {"x": sub.x.to_numpy(float)[order], "y": sub.y.to_numpy(float)[order]}

rows = []; stamps = {}
for i, row in R.iterrows():
    cell = str(row["cell"]); cx = int(round(row["x"])); cy = int(round(row["y"]))
    rec = {"rid": int(row["rid"]), "ra": row["ra"], "dec": row["dec"], "cell": cell,
           "mag158": row["mag158"]}
    ok = True; reasons = []
    for f in ["f158", "f062"]:
        try:
            a = getcell(cell, f)
        except Exception as e:
            rec[f + "_status"] = f"NO_CELL {e}"; ok = False; reasons.append(f + "_nocell"); continue
        cut, off, pf, snr = measure(a, cx, cy)
        refs = []
        if starref.get(cell, {}).get("x") is not None and len(starref[cell]["x"]):
            for sx, sy in zip(starref[cell]["x"], starref[cell]["y"]):
                try: refs.append(measure(a, int(round(sx)), int(round(sy)))[2])
                except Exception: pass
        refmed = float(np.nanmedian(refs)) if refs else np.nan
        rec[f + "_peakoff_px"] = off; rec[f + "_peakfrac"] = pf; rec[f + "_snr"] = snr
        rec[f + "_starref_peakfrac"] = refmed; rec[f + "_nstar"] = len(refs); rec[f + "_status"] = "ok"
        rec[f + "_morph"] = "extended" if (np.isfinite(refmed) and pf < refmed - 0.20) else "starlike"
        stamps.setdefault(i, {})[f] = (cut, off, pf, snr, refmed)
        if off > 10: ok = False; reasons.append(f + "_offset")
        if not (snr >= 5): ok = False; reasons.append(f + "_snr")
    rec["pixel_verdict"] = "PIXEL_PASS" if ok else "PIXEL_FAIL"
    rec["fail_reasons"] = ";".join(reasons)
    rows.append(rec); print(int(row["rid"]), rec["pixel_verdict"], rec["fail_reasons"], flush=True)

V = pd.DataFrame(rows); V.to_csv(f"{OUT}/pixel_verdicts.csv", index=False)
import os as _os
_os.makedirs(f"{OUT}/figs", exist_ok=True)
npages = int(np.ceil(len(R) / 20)) if len(R) else 0
for page in range(npages):
    fig, axes = plt.subplots(20, 2, figsize=(8, 36))
    for j in range(20):
        i = page * 20 + j
        if i >= len(R): break
        rid = int(R.iloc[i]["rid"])
        for k, f in enumerate(["f158", "f062"]):
            ax = axes[j, k]
            if i in stamps and f in stamps[i]:
                cut, off, pf, snr, refmed = stamps[i][f]
                v = np.nanpercentile(cut, 99.5)
                ax.imshow(np.clip(cut, -v * 0.1, v), cmap="viridis", origin="lower")
                ax.plot([30], [30], "r+", ms=8)
                ax.set_title(f"rid{rid} {f} off={off:.1f}px pf={pf:.2f} (star {refmed:.2f}) snr={snr:.0f}", fontsize=7)
            ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"1061orphan finalists {page*20}-{page*20+len(R[page*20:(page+1)*20])-1}: F158 (left) F062 (right) L3 coadd stamps, red cross = catalogue")
    fig.tight_layout()
    fig.savefig(f"{OUT}/figs/fig_pixel_contact_{page}.png", dpi=60); plt.close(fig)
print("PASS", int((V.pixel_verdict == "PIXEL_PASS").sum()), "of", len(V))
