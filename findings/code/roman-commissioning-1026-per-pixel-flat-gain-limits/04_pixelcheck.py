"""muse_1026flatpix 04_pixelcheck: descriptive pixel verification
(RULES.md, threshold frozen before results). Fresh L2 range reads
per measurable-singleframe detector; independent estimator: own
plane from 256-px block clipped means (16x16 blocks, kept iff
>=1000 usable px and >=50% of block), f2 from that plane with the
same primary bbox mask and a three-pass 4-sigma clip, high-pass at
64 px (H64 operator: block means over aligned 64-px blocks, block
valid iff >=2048 valid px). PASS-descriptive iff
corr(H64 stride-4, frozen H8 stride-4) >= 0.5 over common-valid
pixels. Verifies only that the snapshot scatter map is not an
H8/frozen-plane artefact; no gain/reproducibility claim follows."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time
sys.path.insert(0, "code/muse_1026flatpix")
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd
import flatlib as FL
import l3io

OUT = "work/muse_1026flatpix"
FILT = "F146"
EXP = "r0102601001001001001_0001"
EDGES256 = list(range(0, 4088, 256)) + [4088]
EDGES64 = list(range(0, 4088, 64)) + [4088]


def clipped_mean_block(vals):
    v = vals
    for _ in range(3):
        if len(v) == 0:
            break
        med = float(np.median(v)); mad = float(np.median(np.abs(v - med)))
        sig = 1.4826 * mad
        if sig <= 0 or not np.isfinite(sig):
            break
        keep = np.abs(v - med) <= 4 * sig
        if keep.all():
            break
        v = v[keep]
    return float(np.mean(v)) if len(v) else np.nan


def H64(M, V):
    hp = np.full(M.shape, np.nan, dtype=np.float32)
    valid = np.zeros(M.shape, dtype=bool)
    for iy in range(len(EDGES64) - 1):
        ys, ye = EDGES64[iy], EDGES64[iy + 1]
        for ix in range(len(EDGES64) - 1):
            xs, xe = EDGES64[ix], EDGES64[ix + 1]
            v = V[ys:ye, xs:xe]
            if int(v.sum()) >= 2048:
                bm = float(np.mean(M[ys:ye, xs:xe][v]))
                hp[ys:ye, xs:xe] = M[ys:ye, xs:xe] - bm
                valid[ys:ye, xs:xe] = v
    return hp, valid


def independent_map(det):
    fl = FILT.lower()
    key = f"roman/public/1026/L2/{EXP}_{det}_{fl}_cal.asdf"
    hdr = l3io.header(key)
    data = l3io.read_array(key, "data", hdr=hdr).astype(np.float32)
    dq = l3io.read_array(key, "dq", hdr=hdr)
    try:
        dq2 = l3io.read_array(key, "dq2", hdr=hdr)
    except Exception:
        dq2 = np.zeros_like(dq)
    cat = FL.fetch_cat(f"roman/public/1026/L4/{EXP}_{det}_{fl}_cat.parquet")
    cmask, _cb = FL.catalogue_masks(data.shape, cat)
    del cat
    base = np.isfinite(data) & (dq == 0) & (dq2 == 0)
    del dq, dq2
    usable = base & (~cmask)
    del cmask
    G = (data * np.float32(FL.SB)).astype(np.float64)
    nb = len(EDGES256) - 1
    Gh = np.full((nb, nb), np.nan)
    for iy in range(nb):
        for ix in range(nb):
            ys, ye = EDGES256[iy], EDGES256[iy + 1]
            xs, xe = EDGES256[ix], EDGES256[ix + 1]
            u = usable[ys:ye, xs:xe]
            cnt = int(u.sum()); area = (ye - ys) * (xe - xs)
            if cnt >= 1000 and cnt >= 0.5 * area:
                Gh[iy, ix] = clipped_mean_block(G[ys:ye, xs:xe][u])
    ys, xs = np.where(np.isfinite(Gh))
    if len(ys) < 50:
        return np.full((4088, 4088), np.nan, dtype=np.float32), np.zeros((4088, 4088), dtype=bool)
    cu = (xs * 256.0 + 128.0 - 2043.5) / 2043.5
    cv = (ys * 256.0 + 128.0 - 2043.5) / 2043.5
    A = np.column_stack([np.ones(len(ys)), cu, cv])
    coef, *_ = np.linalg.lstsq(A, Gh[ys, xs], rcond=None)
    u = (np.arange(4088, dtype=np.float64) - 2043.5) / 2043.5
    plane = coef[0] + coef[1] * u[None, :] + coef[2] * u[:, None]
    f2 = (G / plane - 1.0).astype(np.float32)
    del G, plane, data, base
    usable2 = FL.f_clip(f2, usable, passes=3, nsig=4.0)
    del usable
    return H64(f2, usable2)


def main():
    D = pd.read_csv(f"{OUT}/analyzed_detectors.csv", dtype={"exp": str})
    rows = []
    t0 = time.time()
    for r in D.itertuples():
        det = str(r.det)
        msf = bool(r.status == "OK") and str(r.measurable_singleframe) in ("True", "true", "1")
        if not msf:
            rows.append(dict(filt=FILT, det=det, exp=EXP, n_common=0, corr_pixel=np.nan,
                             status="NOT-EVALUATED (not measurable-singleframe)"))
            continue
        hp2, hv2 = independent_map(det)
        z = np.load(f"{OUT}/stride4/{FILT}_{det}.npz")
        Hfr = z["H_s4"].astype(np.float64); hvfr = z["hv_s4"]
        H2s = np.where(hv2, hp2, np.nan).astype(np.float64)[::4, ::4]
        hv2s = hv2[::4, ::4]
        corr = FL.pearson(Hfr, H2s, hvfr & hv2s)
        ncom = int((hvfr & hv2s).sum())
        ok = bool(np.isfinite(corr) and corr >= 0.5)
        rows.append(dict(filt=FILT, det=det, exp=EXP, n_common=ncom, corr_pixel=float(corr),
                         status=("PASS" if ok else "FAIL")))
        print(det, "corr", corr, "n", ncom, f"{round(time.time()-t0)}s", flush=True)
        del hp2, hv2, H2s
    out = pd.DataFrame(rows)
    out.to_csv(f"{OUT}/pixelcheck.csv", index=False)
    txt = out.to_string(index=False) + "\nPASS here is descriptive only (independent 256-px-plane + H64 estimator on one snapshot); no gain or reproducibility verdict follows (RULES.md).\n"
    open(f"{OUT}/pixelcheck_report.txt", "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
