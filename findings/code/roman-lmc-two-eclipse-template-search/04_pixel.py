import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Capped (8) in-primary-eclipse vs out-of-eclipse L2 F146 stamp vetting +
latent predecessor check (same det/pixel +-3px, preceding 2 exposures,
ref star AB<17.5), programs 1018. Stamps streamed, never retained beyond
61x61 px cutouts."""
import sys, io, warnings
sys.path.insert(0, "code/muse_lmcebls"); sys.path.insert(0, "code")
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests, asdf
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import blslib2 as B
from common2 import *
from s3util import B as BUCKET

os.makedirs(os.path.join(W, "stamps"), exist_ok=True)
UA = {"User-Agent": "lmcebls/1.0"}
fin = pd.read_csv(os.path.join(W, "finalists_E.csv"))
try:
    scr = pd.read_csv(os.path.join(W, "scramble_results.csv"))
    f1pass = set(zip(scr[scr.F1].det.astype(str), scr[scr.F1].sid.astype(int)))
except Exception:
    f1pass = set()
fin["F1pass"] = [ (str(d), int(s)) in f1pass for d, s in zip(fin.det, fin.sid) ]
order_pass = fin[fin.Epass & fin.F1pass].sort_values(["dchi2", "sid"], ascending=[False, True])
order_rest = fin[~fin.index.isin(order_pass.index)].sort_values(["dchi2", "sid"], ascending=[False, True])
vet = pd.concat([order_pass, order_rest]).head(8).copy()
vet["diagnostic_only"] = ~vet.index.isin(order_pass.index)
print("vet list:\n", vet[["det", "sid", "dchi2", "P_best", "diagnostic_only"]].to_string(), flush=True)

_cache = {}
def det_data(det):
    if det not in _cache:
        st = load_stars(det, 1); mjd, good = load_meta(det, 1)
        ref = pd.read_parquet(os.path.join(LC, f"{det}_d1_ref.parquet"))
        inf = pd.read_csv(os.path.join(LC, f"{det}_d1_exposures.csv"))
        rmm = load_r(det, 1)
        _cache[det] = dict(st=st, mjd=mjd, good=good, ref=ref, inf=inf, rmm=rmm)
    return _cache[det]

def pix_pos(det, col, xref, yref):
    D = det_data(det); inf = D["inf"].iloc[col]
    X = inf.sx + 2044 + inf.axx * (xref - 2044) + inf.axy * (yref - 2044)
    Y = inf.sy + 2044 + inf.ayx * (xref - 2044) + inf.ayy * (yref - 2044)
    return float(X), float(Y)

def fetch_stamp(exp, det, x0, y0):
    key = f"roman/public/1018/L2/{exp}_{det}_f146_cal.asdf"
    buf = None
    for _ in range(3):
        try:
            rq = requests.get(BUCKET + key, headers=UA, timeout=900)
            rq.raise_for_status(); buf = io.BytesIO(rq.content); del rq; break
        except Exception as e:
            print("fetch fail", key, repr(e)[:160], flush=True)
    if buf is None: return None
    with asdf.open(buf) as af:
        R = af["roman"]; m = R["meta"]
        scale = float(m["photometry"]["conversion_megajanskys"]) * float(m["photometry"]["pixel_area"]) * 1e15
        img = np.asarray(R["data"], dtype=np.float64) * scale
        dq = np.asarray(R["dq"])
    img[(dq & 1) > 0] = np.nan
    H = 30; stamp = np.full((61, 61), np.nan)
    ya, yb = max(y0 - H, 0), min(y0 + H + 1, img.shape[0]); xa, xb = max(x0 - H, 0), min(x0 + H + 1, img.shape[1])
    stamp[ya - (y0 - H):yb - (y0 - H), xa - (x0 - H):xb - (x0 - H)] = img[ya:yb, xa:xb]
    return stamp

def aperture(stamp, cx=30.0, cy=30.0):
    yy, xx = np.mgrid[0:61, 0:61]; r = np.hypot(xx - cx, yy - cy)
    ann = np.nanmedian(stamp[(r >= 9) & (r <= 13)])
    ap = np.nansum((stamp - ann)[r <= 4])
    sub = stamp[25:36, 25:36] - ann; sub = np.where(np.isfinite(sub) & (sub > 0), sub, 0.0)
    if sub.sum() <= 0: return ap, ann, np.nan, np.nan
    yy2, xx2 = np.mgrid[25:36, 25:36]
    return ap, ann, float((sub * xx2).sum() / sub.sum()) - cx, float((sub * yy2).sum() / sub.sum()) - cy

def latent_check(det, col, X0, Y0):
    D = det_data(det); ref = D["ref"]; inf = D["inf"]
    xr = ref.x_psf.values.astype(float); yr = ref.y_psf.values.astype(float)
    refmag = 31.4 - 2.5 * np.log10(np.maximum(ref.psf_flux.values.astype(float), 1e-9))
    notes = []
    risk = False
    for pc in (col - 1, col - 2):
        if pc < 0: continue
        row = inf.iloc[pc]
        X = row.sx + 2044 + row.axx * (xr - 2044) + row.axy * (yr - 2044)
        Y = row.sy + 2044 + row.ayx * (xr - 2044) + row.ayy * (yr - 2044)
        m = (np.abs(X - X0) <= 3) & (np.abs(Y - Y0) <= 3)
        if m.sum() == 0:
            notes.append(f"col{pc}: no ref star within 3px"); continue
        j = np.where(m)[0][int(np.argmin(refmag[m]))]
        dtmin = float((D["mjd"][col] - D["mjd"][pc]) * 1440)
        notes.append(f"col{pc}: nearest-bright ref sid={int(ref.sid.values[j])} mag={refmag[j]:.2f} dt={dtmin:.1f}min")
        if refmag[j] < 17.5: risk = True
    return ("LATENT-RISK " if risk else "no bright predecessor ") + "; ".join(notes)

rows = []
for rec in vet.itertuples():
    det = str(rec.det); sid = int(rec.sid); D = det_data(det)
    t = D["mjd"].astype(float); good = D["good"]
    Y = to_mag(np.asarray(D["rmm"][sid], dtype=np.float64))
    valid = good & np.isfinite(Y); Y = np.where(valid, Y, np.nan)
    sigy = float(sigma_y(np.array([D["st"].sig.values[sid]]))[0])
    wrow = np.where(valid, 1.0 / sigy ** 2, 0.0)
    e = B.exact_single2(t, Y, wrow, float(rec.f_best), float(rec.q), float(rec.startbin) / B.NB)
    incols = np.where(e["in1"] & valid)[0]; outcols = np.where(~e["in1"] & ~e["in2"] & valid)[0]
    cin = int(incols[int(np.argmax(Y[incols]))]) if len(incols) else -1
    cout = int(outcols[int(np.argmin(Y[outcols]))]) if len(outcols) else -1
    refrow = D["ref"].iloc[sid]
    recd = dict(det=det, sid=sid, diagnostic_only=bool(rec.diagnostic_only), col_in=cin, col_out=cout,
                D1_cat=float(rec.D1), dchi2=float(rec.dchi2))
    stamps = {}
    for tag, col in (("in", cin), ("out", cout)):
        if col < 0:
            recd[f"{tag}_fetch"] = "no in/out column"; continue
        exp = str(D["inf"].exp.values[col])
        X0, Y0 = pix_pos(det, col, float(refrow.x_psf), float(refrow.y_psf))
        x0, y0 = int(round(X0)), int(round(Y0))
        st_ = fetch_stamp(exp, det, x0, y0)
        if st_ is None:
            recd[f"{tag}_fetch"] = "FETCH FAIL"; continue
        stamps[tag] = st_
        ap, ann, dx, dy = aperture(st_)
        recd.update({f"{tag}_exp": exp, f"{tag}_col": int(col), f"{tag}_x": X0, f"{tag}_y": Y0,
                     f"{tag}_ap_nJy": float(ap), f"{tag}_cent_dx": dx, f"{tag}_cent_dy": dy, f"{tag}_fetch": "ok"})
        recd[f"{tag}_latent"] = latent_check(det, col, X0, Y0)
        np.savez_compressed(os.path.join(W, "stamps", f"{det}_{sid}_{tag}.npz"), img=st_.astype(np.float32))
    if "in" in stamps and "out" in stamps:
        diff = stamps["out"] - stamps["in"]
        apd, _, ddx, ddy = aperture(diff)
        medf = float(np.nanmedian(np.load(os.path.join(LC, f"{det}_d1_psf.npy"), mmap_mode="r")[sid]))
        recd["pix_diff_ap_nJy"] = float(apd)
        recd["cat_drop_nJy"] = medf * (1 - 10 ** (-0.4 * float(rec.D1)))
        recd["pix_ratio"] = float(apd / recd["cat_drop_nJy"]) if recd["cat_drop_nJy"] > 0 else np.nan
        fig, axs = plt.subplots(1, 3, figsize=(7.5, 2.6))
        for ax, im, ttl in ((axs[0], stamps["in"], f"primary-in {recd.get('in_exp','')}"),
                            (axs[1], stamps["out"], f"out {recd.get('out_exp','')}"),
                            (axs[2], diff, "out - in (expect + at centre)")):
            v = np.nanpercentile(im[np.isfinite(im)], [2, 98]) if np.isfinite(im).any() else (0, 1)
            ax.imshow(im, origin="lower", cmap="viridis", vmin=v[0], vmax=v[1] if v[1] > v[0] else v[0] + 1)
            ax.plot(30, 30, "+", color="red", ms=8); ax.set_title(ttl, fontsize=7); ax.set_xticks([]); ax.set_yticks([])
        fig.suptitle(f"{det} sid {sid} P={float(rec.P_best):.4f}d D1={float(rec.D1):.2f} D2={float(rec.D2):.2f}", fontsize=9)
        fig.tight_layout(); fn = os.path.join(W, "stamps", f"{det}_{sid}_montage.png")
        fig.savefig(fn, dpi=110); plt.close(fig); recd["montage"] = fn
        # neighbour in ref frame within 9 px
        xr = D["ref"].x_psf.values.astype(float); yr = D["ref"].y_psf.values.astype(float)
        dpx = np.hypot(xr - float(refrow.x_psf), yr - float(refrow.y_psf)); dpx = dpx[np.arange(len(dpx)) != sid]
        recd["nn_ref_px"] = float(dpx.min()) if len(dpx) else np.nan
    rows.append(recd); print(recd, flush=True)
pix = pd.DataFrame(rows); pix.to_csv(os.path.join(W, "pixel_measurements.csv"), index=False)
print("DONE04")
