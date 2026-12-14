"""muse_bulgegain 02_pixels: pixel-level pass (frozen in RULES.md).

Zero finalists at census -> the frozen subset runs regardless: the 8
per-filter median-A_seg groups (frozen rule: median A_seg rank, ties ->
first in det order) PLUS the census planted group (F062 wfi01), 9 groups
x 4 exposures = 36 frames. For each frame (public-bucket range reads,
in-memory only, nothing retained):
  - identical mask + clipping + block plane as muse_bulgeskyflat
    (code copied read-only; bbox+2 all sources, dq/dq2==0, two 5-sigma
    clips; plane from the 32x32 block grid);
  - EXACT channel-aligned levels (3-pass 4-sigma clipped MEAN of the
    per-pixel fractional residual over each channel's true columns
    [128c-4, 128c+124) clipped to the cal grid), independent of the
    census block-median estimator;
  - SHIFTED fake boundaries at cal x = 128c+60 (frozen C3): fake
    segments [128c+60, 128c+188) clipped, identical estimator;
  - rotated row control (exact row strips);
  - PLANTED group only: data*(1+P_c), P_c = 1e-3*(-1)^c per true channel,
    rerun of the FULL pipeline on planted data for real and shifted
    geometry (fake-boundary efficiency).
Outputs: work/muse_bulgegain/pixel_steps.csv, pixel_report.txt,
pixel_store.npz, pixels.log. Frames/catalogues deleted after use.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
import requests
import pyarrow.parquet as pq
import l3io

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_bulgegain"
SB = 1e15 / 206264.806 ** 2
BUCKET = "https://stpubdata.s3.amazonaws.com/"
_s = requests.Session()
_s.headers["User-Agent"] = "python-requests"
PROG = 1054
NC = 32
PLANT_GROUP = ("F062", "wfi01")
PLANT_P = np.array([1e-3 * (-1.0) ** c for c in range(NC)])
SUBSET = [("F062", "wfi02"), ("F087", "wfi12"), ("F106", "wfi13"), ("F129", "wfi02"),
          ("F146", "wfi01"), ("F158", "wfi03"), ("F184", "wfi08"), ("F213", "wfi03"),
          PLANT_GROUP]

# ---- identical masking/clip/block code, copied read-only from muse_bulgeskyflat 02_measure.py ----
def catalogue_mask(shape, cat):
    H, Wd = shape
    mask = np.zeros(shape, dtype=bool)
    if cat is None or cat.num_rows == 0:
        return mask

    def col(n):
        return cat.column(n).to_numpy() if n in cat.column_names else np.full(cat.num_rows, np.nan)
    xmin = col("bbox_xmin").astype(float)
    xmax = col("bbox_xmax").astype(float)
    ymin = col("bbox_ymin").astype(float)
    ymax = col("bbox_ymax").astype(float)
    pad = 2  # Amendment C1: bbox-only primary mask, pad 2
    for i in range(cat.num_rows):
        if not (np.isfinite(xmin[i]) and np.isfinite(xmax[i]) and np.isfinite(ymin[i]) and np.isfinite(ymax[i])):
            continue
        x0 = max(0, int(xmin[i]) - pad); x1 = min(Wd, int(xmax[i]) + pad + 1)
        y0 = max(0, int(ymin[i]) - pad); y1 = min(H, int(ymax[i]) + pad + 1)
        if x1 > x0 and y1 > y0:
            mask[y0:y1, x0:x1] = True
    return mask


def clipped(data, usable0):
    usable = usable0.copy()
    for _ in range(2):
        if int(usable.sum()) == 0:
            break
        vals = data[usable]
        med = float(np.median(vals))
        mad = float(np.median(np.abs(vals - med)))
        sig = 1.4826 * mad
        if sig <= 0 or not np.isfinite(sig):
            break
        new = usable & (data >= med - 5 * sig) & (data <= med + 5 * sig)
        if int(new.sum()) == int(usable.sum()):
            usable = new
            break
        usable = new
    return usable


EDGES = list(range(0, 4088, 128)) + [4088]


def block_grid(data, usable):
    G = np.full((32, 32), np.nan)
    C = np.zeros((32, 32), dtype=int)
    for iy in range(32):
        for ix in range(32):
            ys, ye = EDGES[iy], EDGES[iy + 1]
            xs, xe = EDGES[ix], EDGES[ix + 1]
            u = usable[ys:ye, xs:xe]
            cnt = int(u.sum())
            C[iy, ix] = cnt
            if cnt >= 1000:
                G[iy, ix] = float(np.median(data[ys:ye, xs:xe][u]))
    return G, C


def plane_from_grid(G):
    ys, xs = np.where(np.isfinite(G))
    vals = G[ys, xs]
    if len(vals) < 50:
        return (np.nan, np.nan, np.nan, 0)
    u = (xs * 128.0 + 64.0 - 2043.5) / 2043.5
    v = (ys * 128.0 + 64.0 - 2043.5) / 2043.5
    A = np.column_stack([np.ones_like(u), u, v])
    coef, *_ = np.linalg.lstsq(A, vals, rcond=None)
    return float(coef[0]), float(coef[1]), float(coef[2]), len(vals)

# ---- segment geometries (frozen) ----
def seg_cols(mode):
    """list of 32 (x0, x1) column ranges on the 4088 cal grid."""
    out = []
    for c in range(NC):
        if mode == "real":
            x0, x1 = 128 * c - 4, 128 * c + 124
        elif mode == "shift":
            x0, x1 = 128 * c + 60, 128 * c + 188
        else:
            raise ValueError(mode)
        x0, x1 = max(0, x0), min(4088, x1)
        if x1 > x0:
            out.append((x0, x1))
    return out


def seg_rows():
    out = []
    for c in range(NC):
        y0, y1 = max(0, 128 * c - 4), min(4088, 128 * c + 124)
        if y1 > y0:
            out.append((y0, y1))
    return out


def clip_mean_3pass(v):
    """3-pass 4-sigma clipped mean; returns (mean, se, n)."""
    v = v[np.isfinite(v)]
    if len(v) < 1000:
        return np.nan, np.nan, len(v)
    for _ in range(3):
        m = float(np.median(v))
        s = 1.4826 * float(np.median(np.abs(v - m)))
        if s <= 0 or not np.isfinite(s):
            break
        v2 = v[(v >= m - 4 * s) & (v <= m + 4 * s)]
        if len(v2) == len(v) or len(v2) < 1000:
            v = v2 if len(v2) >= 1000 else v
            break
        v = v2
    return float(v.mean()), float(v.std() / np.sqrt(len(v))), len(v)


def levels_axis(fpix, usable, ranges, axis=1):
    """channel levels over column ranges (axis=1) or row ranges (axis=0)."""
    lev = np.full(NC, np.nan)
    sev = np.full(NC, np.nan)
    nn = np.zeros(NC, dtype=int)
    for c, (a, b) in enumerate(ranges):
        if axis == 1:
            sub = fpix[:, a:b][usable[:, a:b]]
        else:
            sub = fpix[a:b, :][usable[a:b, :]]
        m, se, n = clip_mean_3pass(sub)
        lev[c], sev[c], nn[c] = m, se, n
    return lev, sev, nn


def process(data_f32, dq, dq2, cat):
    """full frozen pixel pipeline for one frame; returns dict of levels."""
    data = data_f32.astype(np.float64) * SB
    base = np.isfinite(data) & (dq == 0) & (dq2 == 0)
    cmask = catalogue_mask(data.shape, cat)
    usable0 = base & (~cmask)
    usable = clipped(data, usable0)
    G, C = block_grid(data, usable)
    a, bx, by, nb = plane_from_grid(G)
    if not np.isfinite(a) or a == 0:
        return None
    xs = np.arange(4088, dtype=np.float64)
    u_pix = (xs - 2043.5) / 2043.5
    v_pix = (xs - 2043.5) / 2043.5
    plane_row = a + bx * u_pix          # varies along x
    plane_col = a + by * v_pix          # varies along y
    fpix = (data - plane_row[None, :] - plane_col[:, None] + a) / a
    out = {}
    lev, sev, nn = levels_axis(fpix, usable, seg_cols("real"), axis=1)
    out["lev"], out["sev"], out["nn"] = lev, sev, nn
    lev, sev, nn = levels_axis(fpix, usable, seg_cols("shift"), axis=1)
    out["lev_sh"], out["sev_sh"], out["nn_sh"] = lev, sev, nn
    lev, sev, nn = levels_axis(fpix, usable, seg_rows(), axis=0)
    out["lev_row"], out["sev_row"], out["nn_row"] = lev, sev, nn
    out["frac_usable"] = float(usable.sum()) / usable.size
    out["nblocks"] = nb
    return out


def get_frame(exp, det, filt):
    fl = filt.lower()
    key = f"roman/public/{PROG}/L2/{exp}_{det}_{fl}_cal.asdf"
    hdr = l3io.header(key)
    data = l3io.read_array(key, "data", hdr=hdr).astype(np.float32)
    dq = l3io.read_array(key, "dq", hdr=hdr)
    try:
        dq2 = l3io.read_array(key, "dq2", hdr=hdr)
    except Exception:
        dq2 = np.zeros_like(dq)
    ckey = f"roman/public/{PROG}/L4/{exp}_{det}_{fl}_cat.parquet"
    _sz = int(_s.head(BUCKET + ckey, timeout=60).headers["Content-Length"])
    _content = l3io._par(ckey, 0, _sz - 1)
    cat = pq.read_table(io.BytesIO(_content))
    return data, dq, dq2, cat


def main():
    fr = pd.read_csv("work/muse_bulgeskyflat/frames_new.csv", dtype={"exp": str})
    rec = []
    t00 = time.time()
    for gi, (filt, det) in enumerate(SUBSET):
        sub = fr[(fr.filt == filt) & (fr.det == det)].sort_values("start")
        for r in sub.itertuples():
            t0 = time.time()
            data, dq, dq2, cat = get_frame(r.exp, det, filt)
            t1 = time.time()
            res = process(data, dq, dq2, cat)
            rec.append(dict(filt=filt, det=det, exp=r.exp, date=r.date, start=r.start,
                            kind="real", **{k: res[k] for k in
                                            ("lev", "sev", "nn", "lev_sh", "sev_sh", "nn_sh",
                                             "lev_row", "sev_row", "nn_row", "frac_usable", "nblocks")}))
            if (filt, det) == PLANT_GROUP:
                # multiplicative plant on true-channel columns, FULL rerun
                xs = np.arange(4088)
                chan = (xs + 4) // 128
                factor = (1.0 + PLANT_P[chan]).astype(np.float32)
                data_pl = data * factor[None, :]
                res_pl = process(data_pl, dq, dq2, cat)
                rec.append(dict(filt=filt, det=det, exp=r.exp, date=r.date, start=r.start,
                                kind="planted", **{k: res_pl[k] for k in
                                                   ("lev", "sev", "nn", "lev_sh", "sev_sh", "nn_sh",
                                                    "lev_row", "sev_row", "nn_row", "frac_usable", "nblocks")}))
            del data, dq, dq2, cat, res
            if (filt, det) == PLANT_GROUP:
                del data_pl, res_pl
            print("  %s %s %s done in %.0f s (read %.0f s) elapsed %.0f s" %
                  (filt, det, r.exp, time.time() - t0, t1 - t0, time.time() - t00), flush=True)
    R = pd.DataFrame(rec)
    R.to_pickle(f"{W}/pixel_frames.pkl")

    # ---------- group aggregation ----------
    def agg(filt, det, kind, col):
        sub = R[(R.filt == filt) & (R.det == det) & (R.kind == kind)]
        L = np.stack(list(sub[col]))
        st = L[:, 1:] - L[:, :-1]
        n = len(st)
        mean = st.mean(axis=0)
        se = st.std(axis=0, ddof=1) / np.sqrt(n) if n > 1 else np.full(31, np.nan)
        return mean, se

    rows = []
    store = {}
    for (filt, det) in SUBSET:
        m_real, se_real = agg(filt, det, "real", "lev")
        m_shift, se_shift = agg(filt, det, "real", "lev_sh")
        m_row, se_row = agg(filt, det, "real", "lev_row")
        A = float(np.sqrt(np.mean(m_real ** 2)))
        Ash = float(np.sqrt(np.mean(m_shift ** 2)))
        Arow = float(np.sqrt(np.mean(m_row ** 2)))
        store[f"st__{filt}__{det}"] = m_real
        store[f"stsh__{filt}__{det}"] = m_shift
        store[f"strow__{filt}__{det}"] = m_row
        for c in range(31):
            rows.append(dict(filt=filt, det=det, boundary_c=c, cal_x_boundary=128 * (c + 1) - 4,
                             s=float(m_real[c]), se=float(se_real[c]),
                             s_shift=float(m_shift[c]), se_shift=float(se_shift[c]),
                             sig=bool(np.isfinite(se_real[c]) and se_real[c] > 0 and abs(m_real[c]) > 4 * se_real[c])))
        print("%s %s: A_seg_pix %.4e A_shift %.4e A_row_pix %.4e ratio_real/shift %.3f" %
              (filt, det, A, Ash, Arow, A / Ash if Ash else np.nan), flush=True)
        if (filt, det) == PLANT_GROUP:
            m_pl, se_pl = agg(filt, det, "planted", "lev")
            m_plsh, _ = agg(filt, det, "planted", "lev_sh")
            diff = m_pl - m_real
            plant_steps = PLANT_P[1:] - PLANT_P[:-1]
            ok = np.isfinite(diff) & np.isfinite(plant_steps)
            corr = float(np.corrcoef(diff[ok], plant_steps[ok])[0, 1])
            ratio = float(np.sqrt(np.mean(diff ** 2)) / np.sqrt(np.mean(plant_steps ** 2)))
            diff_sh = m_plsh - m_shift
            eff_sh = float(np.sqrt(np.mean(diff_sh ** 2)) / np.sqrt(np.mean(plant_steps ** 2)))
            print("  PLANT pixel: corr %.4f ratio %.4f (PASS corr>=0.9, ratio [0.5,2.0]); "
                  "shifted-boundary efficiency %.4f (expect ~0 for alternating plant)" % (corr, ratio, eff_sh), flush=True)
            store["plant_diff"] = diff
            store["plant_diff_sh"] = diff_sh
            store["plant_steps"] = plant_steps
            globals()["PLANT_RESULT"] = dict(corr=corr, ratio=ratio, eff_sh=eff_sh)
    pd.DataFrame(rows).to_csv(f"{W}/pixel_steps.csv", index=False)
    np.savez_compressed(f"{W}/pixel_store.npz", **store)

    pr = globals().get("PLANT_RESULT", {})
    rep = ["muse_bulgegain 02_pixels report (frozen subset; RULES 2026-12-14T14:19Z)",
           "frames processed: %d (%d groups x 4 exposures; planted group processed twice)" % (len(R), len(SUBSET)),
           "planted pixel recovery: corr %.4f, ratio %.4f, shifted-boundary efficiency %.4f" %
           (pr.get("corr", np.nan), pr.get("ratio", np.nan), pr.get("eff_sh", np.nan))]
    with open(f"{W}/pixel_report.txt", "w") as f:
        f.write("\n".join(rep) + "\n")
    print("\n".join(rep), flush=True)
    print("PIXELS_DONE", flush=True)


if __name__ == "__main__":
    main()
