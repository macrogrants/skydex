"""muse_bulgeflatpix 01_measure: per-(filter,detector) per-pixel stacks.

Frozen RULES.md estimator: sample/grids/planes reused read-only from
muse_bulgeskyflat; new L2/L4 range reads in memory only. Per group the
4 exposures (chronological) are accumulated into early/late half sums
(primary and bright variants); half-mean valid iff usable in both
half exposures. Computes split-half covariance, shift/shuffle nulls,
bright-dilation and rotation controls per group, saves stride-4 full
maps (analysis intermediates) and appends one resumable CSV row per
group. The (F146,wfi07) full-resolution full-primary map is also saved
for figures/planting reference."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, traceback, csv as csvm
sys.path.insert(0, "code/muse_bulgeflatpix")
import numpy as np, pandas as pd
import flatpix_lib as L

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_bulgeflatpix"
MAPS4 = f"{W}/maps_stride4"
os.makedirs(MAPS4, exist_ok=True)
SHIFTS = [(13, 29), (-41, 17), (101, -53)]
H = Wd = 4088


def new_acc():
    return (np.zeros((H, Wd), np.float32), np.zeros((H, Wd), np.float32),
            np.zeros((H, Wd), np.float32), np.zeros((H, Wd), np.float32),
            np.zeros((H, Wd), np.uint8), np.zeros((H, Wd), np.uint8),
            np.zeros((H, Wd), np.uint8), np.zeros((H, Wd), np.uint8))


def cov_stats(a2d, b2d, mask):
    av = a2d[mask].astype(np.float64)
    bv = b2d[mask].astype(np.float64)
    if len(av) < 1000:
        return dict(n=len(av), cov=np.nan, r=np.nan, rmsa=np.nan, rmsb=np.nan)
    am, bm = av.mean(), bv.mean()
    da, db = av - am, bv - bm
    cov = float(np.mean(da * db))
    sa, sb = float(np.std(av)), float(np.std(bv))
    return dict(n=len(av), cov=cov, r=cov / (sa * sb) if sa > 0 and sb > 0 else np.nan,
                rmsa=sa, rmsb=sb, am=am, bm=bm)


def pearson_stride2(x, y):
    xs = x[::2, ::2].ravel()
    ys = y[::2, ::2].ravel()
    m = np.isfinite(xs) & np.isfinite(ys)
    if int(m.sum()) < 1000:
        return np.nan, int(m.sum())
    xv, yv = xs[m].astype(np.float64), ys[m].astype(np.float64)
    return float(np.corrcoef(xv, yv)[0, 1]), int(m.sum())


def process_group(filt, det, exps, gidx):
    (sP1, sP2, sB1, sB2, cP1, cP2, cB1, cB2) = new_acc()
    frame_rows = []
    nbad = 0
    for ei, exp in enumerate(exps):
        try:
            fP, fB, uP, uB, info = L.frame_f(exp, det, filt)
        except Exception as e:
            nbad += 1
            frame_rows.append(dict(filt=filt, det=det, exp=exp, half=ei // 2, status="ERROR",
                                   badq=f"{type(e).__name__}: {str(e)[:160]}"))
            traceback.print_exc()
            continue
        if ei < 2:
            sP1[uP] += fP[uP]; cP1[uP] += 1
            sB1[uB] += fB[uB]; cB1[uB] += 1
        else:
            sP2[uP] += fP[uP]; cP2[uP] += 1
            sB2[uB] += fB[uB]; cB2[uB] += 1
        frame_rows.append(dict(filt=filt, det=det, exp=exp, half=ei // 2, status="OK", badq="",
                               frac_usable0=info["frac_usable0"], fracP=info["fracP"], fracB=info["fracB"],
                               ncat=info["ncat"]))
        del fP, fB, uP, uB
    def half(s1, c1, s2, c2):
        A = np.full((H, Wd), np.nan, np.float32); B = np.full((H, Wd), np.nan, np.float32)
        m1 = c1 == 2; m2 = c2 == 2
        A[m1] = s1[m1] / 2.0
        B[m2] = s2[m2] / 2.0
        return A, B
    A, B = half(sP1, cP1, sP2, cP2)
    AB, BB = half(sB1, cB1, sB2, cB2)
    del sP1, sP2, sB1, sB2, cP1, cP2, cB1, cB2
    common = np.isfinite(A) & np.isfinite(B)
    st = cov_stats(A, B, common)
    cov = st["cov"]
    covrms = float(np.sqrt(cov)) if np.isfinite(cov) and cov > 0 else 0.0
    # controls: 3 shifts + 2 permutations of B over C
    sh_covs = []
    if st["n"] >= 1000:
        av = A[common].astype(np.float64)
        for (dr, dc) in SHIFTS:
            bv = np.roll(B, (dr, dc), axis=(0, 1))[common].astype(np.float64)
            sh_covs.append(float(np.mean((av - av.mean()) * (bv - bv.mean()))))
        bv0 = B[common].astype(np.float64)
        for ri in range(2):
            rng = np.random.default_rng(20261214 + 1000 * gidx + ri)
            bv = rng.permutation(bv0)
            sh_covs.append(float(np.mean((av - av.mean()) * (bv - bv.mean()))))
        del av, bv0
    sh_rms = [float(np.sqrt(c)) if c > 0 else 0.0 for c in sh_covs]
    shmax = max(sh_rms) if sh_rms else np.nan
    stb = cov_stats(AB, BB, np.isfinite(AB) & np.isfinite(BB))
    covb = stb["cov"]
    covrms_b = float(np.sqrt(covb)) if np.isfinite(covb) and covb > 0 else 0.0
    fullP = np.full((H, Wd), np.nan, np.float32)
    mfull = np.isfinite(A) & np.isfinite(B)
    fullP[mfull] = (A[mfull] + B[mfull]) / 2.0
    fullB = np.full((H, Wd), np.nan, np.float32)
    mfullb = np.isfinite(AB) & np.isfinite(BB)
    fullB[mfullb] = (AB[mfullb] + BB[mfullb]) / 2.0
    r_bright, n_bright = pearson_stride2(fullP, fullB)
    r_rot, n_rot = pearson_stride2(fullP, fullP[::-1, ::-1].copy())
    rms_full = float(np.nanstd(fullP[mfull])) if int(mfull.sum()) > 1000 else np.nan
    rms_diff = float(np.nanstd((A - B)[common])) if st["n"] > 1000 else np.nan
    s4 = fullP[::4, ::4].copy()
    s4b = fullB[::4, ::4].copy()
    np.savez_compressed(f"{MAPS4}/{filt}_{det}.npz", fullP4=s4, fullB4=s4b)
    if filt == "F146" and det == "wfi07":
        np.savez_compressed(f"{W}/target_full_F146_wfi07.npz", fullP=fullP, fullB=fullB)
    # row/col profiles on stride-4 map (clipped means, descriptive)
    prof = np.clip(s4, -0.5, 0.5)
    with np.errstate(invalid="ignore"):
        rowprof = np.nanmean(prof, axis=1)
        colprof = np.nanmean(prof, axis=0)
    rms_row = float(np.nanstd(rowprof)) if np.isfinite(rowprof).sum() > 10 else np.nan
    rms_col = float(np.nanstd(colprof)) if np.isfinite(colprof).sum() > 10 else np.nan
    measurable = (nbad == 0 and st["n"] >= 500000 and stb["n"] >= 500000)
    row = dict(filt=filt, det=det, gidx=gidx, nexp_ok=4 - nbad, nbadq=nbad,
               commonP=st["n"], commonB=stb["n"], measurable=measurable,
               cov=cov, covRMS_1e3=1000 * covrms, r_split=st["r"],
               rmsA_1e3=1000 * st["rmsa"], rmsB_1e3=1000 * st.get("rmsb", np.nan),
               rmsFull_1e3=1000 * rms_full, rmsDiff_1e3=1000 * rms_diff,
               shmaxRMS_1e3=1000 * shmax if np.isfinite(shmax) else np.nan,
               shcovs=";".join(f"{c:.4e}" for c in sh_covs),
               covB=covb, covRMSB_1e3=1000 * covrms_b, r_split_bright=stb["r"],
               r_brightcorr=r_bright, n_brightcorr=n_bright, r_rot=r_rot, n_rot=n_rot,
               rms_rowprof_1e3=1000 * rms_row, rms_colprof_1e3=1000 * rms_col)
    return row, frame_rows


def main():
    sample = pd.read_csv("work/muse_bulgeskyflat/sample.csv", dtype={"exp": str})
    sample = sample.sort_values(["filt", "start"])
    groups = []
    for filt, sub in sample.groupby("filt", sort=True):
        exps = list(sub.sort_values("start")["exp"].astype(str))
        assert len(exps) == 4, (filt, len(exps))
        for d in range(1, 19):
            groups.append((str(filt), f"wfi{d:02d}", exps))
    outp = f"{W}/group_rows.csv"
    fpath = f"{W}/frame_rows.csv"
    done = set()
    if os.path.exists(outp) and os.path.getsize(outp) > 0:
        old = pd.read_csv(outp, dtype={"filt": str, "det": str})
        done = set(zip(old["filt"], old["det"]))
        print(f"resume: {len(done)} groups done", flush=True)
    fout = open(outp, "a", buffering=1, newline="")
    ffout = open(fpath, "a", buffering=1, newline="")
    gw = fw = None
    t0 = time.time()
    for gidx, (filt, det, exps) in enumerate(groups):
        if (filt, det) in done:
            continue
        try:
            row, frows = process_group(filt, det, exps, gidx)
            st = "OK"
        except Exception as e:
            traceback.print_exc()
            row = dict(filt=filt, det=det, gidx=gidx, nexp_ok=0, nbadq=4, commonP=0, commonB=0,
                       measurable=False, badq=f"{type(e).__name__}: {str(e)[:160]}")
            frows = []
            st = "ERROR"
        if gw is None:
            cols = pd.read_csv(outp, nrows=0).columns.tolist() if os.path.exists(outp) and os.path.getsize(outp) > 0 else list(row.keys())
            gw = csvm.DictWriter(fout, fieldnames=cols, extrasaction="ignore")
            if fout.tell() == 0:
                gw.writeheader()
            fcols = pd.read_csv(fpath, nrows=0).columns.tolist() if os.path.exists(fpath) and os.path.getsize(fpath) > 0 else \
                (list(frows[0].keys()) if frows else ["filt", "det", "exp", "half", "status", "badq", "frac_usable0", "fracP", "fracB", "ncat"])
            fw = csvm.DictWriter(ffout, fieldnames=fcols, extrasaction="ignore")
            if ffout.tell() == 0:
                fw.writeheader()
        gw.writerow({c: row.get(c, "") for c in gw.fieldnames})
        for fr in frows:
            fw.writerow({c: fr.get(c, "") for c in fw.fieldnames})
        print(f"[{gidx+1}/144] {filt} {det} {st} commonP={row.get('commonP')} "
              f"covRMS1e3={row.get('covRMS_1e3')} elapsed={round(time.time()-t0)}s", flush=True)
    fout.close(); ffout.close()
    print("DONE", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
