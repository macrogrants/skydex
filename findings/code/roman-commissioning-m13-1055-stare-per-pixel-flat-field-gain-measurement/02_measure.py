"""muse_m13flatpix 02_measure: per-detector per-pixel stacks and statistics.

Frozen RULES.md estimator: 12 F146 exposures reused read-only from
muse_m13skyflat (sample12.csv); new L2/L4 range reads in memory only.
Per detector: epoch-A (Oct) and epoch-B (Nov-04+05 pooled) sums/counts
(primary and bright), plus Nov-04/Nov-05 primary sub-accumulators for
the descriptive within-November diagnostic. Half means high-passed
(H128), split-half covariance vs 3 shifts + 2 permutations, bright and
core-exclusion variants, raw descriptive covariance, stride-4 maps for
cross-detector analysis. Resumable per detector in group_rows.csv."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, traceback, csv as csvm
sys.path.insert(0, "code/muse_m13flatpix")
import numpy as np, pandas as pd
import flatpix_lib as L

W = "work/muse_m13flatpix"
MAPS4 = f"{W}/maps_stride4"
os.makedirs(MAPS4, exist_ok=True)
SHIFTS = [(13, 29), (-41, 17), (101, -53)]
Hh = Wd = 4088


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
                rmsa=sa, rmsb=sb)


def pearson_stride2(x, y):
    xs = x[::2, ::2].ravel()
    ys = y[::2, ::2].ravel()
    m = np.isfinite(xs) & np.isfinite(ys)
    if int(m.sum()) < 1000:
        return np.nan, int(m.sum())
    xv, yv = xs[m].astype(np.float64), ys[m].astype(np.float64)
    return float(np.corrcoef(xv, yv)[0, 1]), int(m.sum())


def mean_map(s, c, mincnt):
    M = np.full((Hh, Wd), np.nan, np.float32)
    v = c >= mincnt
    M[v] = s[v] / c[v].astype(np.float32)
    return M, v


def process_det(det, exps, gidx):
    # exps: list of (exp, date, epoch) in start order (Oct x4, Nov04 x4, Nov05 x4)
    acc = {k: np.zeros((Hh, Wd), np.float32) for k in ("A_P", "D04_P", "D05_P", "A_B", "B_B")}
    cnt = {k: np.zeros((Hh, Wd), np.uint8) for k in ("A_P", "D04_P", "D05_P", "A_B", "B_B")}
    frame_rows = []
    nbadA = nbadB = 0
    seq = {"2026-10-02": "A_P", "2026-11-04": "D04_P", "2026-11-05": "D05_P"}
    for exp, date, epoch in exps:
        try:
            fP, fB, uP, uB, info = L.frame_f(exp, det)
        except Exception as e:
            if epoch == "A":
                nbadA += 1
            else:
                nbadB += 1
            frame_rows.append(dict(det=det, exp=exp, date=date, epoch=epoch, status="ERROR",
                                   badq=f"{type(e).__name__}: {str(e)[:160]}"))
            traceback.print_exc()
            continue
        kP = seq[date]
        acc[kP][uP] += fP[uP]; cnt[kP][uP] += 1
        kB = "A_B" if epoch == "A" else "B_B"
        acc[kB][uB] += fB[uB]; cnt[kB][uB] += 1
        frame_rows.append(dict(det=det, exp=exp, date=date, epoch=epoch, status="OK", badq="",
                               frac_usable0=info["frac_usable0"], fracP=info["fracP"],
                               fracB=info["fracB"], ncat=info["ncat"]))
        del fP, fB, uP, uB
    # half means
    A_P, vA_P = mean_map(acc["A_P"], cnt["A_P"], 3)
    Bcnt = (cnt["D04_P"].astype(np.int16) + cnt["D05_P"].astype(np.int16))
    Bsum = acc["D04_P"] + acc["D05_P"]
    B_P = np.full((Hh, Wd), np.nan, np.float32)
    vB_P = Bcnt >= 6
    B_P[vB_P] = Bsum[vB_P] / Bcnt[vB_P].astype(np.float32)
    D04_P, v04 = mean_map(acc["D04_P"], cnt["D04_P"], 3)
    D05_P, v05 = mean_map(acc["D05_P"], cnt["D05_P"], 3)
    A_B, vA_B = mean_map(acc["A_B"], cnt["A_B"], 3)
    B_B = np.full((Hh, Wd), np.nan, np.float32)
    vB_B = cnt["B_B"] >= 6
    B_B[vB_B] = acc["B_B"][vB_B] / cnt["B_B"][vB_B].astype(np.float32)
    full_P = np.full((Hh, Wd), np.nan, np.float32)
    bothP = vA_P & vB_P
    tot_c = cnt["A_P"].astype(np.int16) + Bcnt
    full_P[bothP] = (acc["A_P"][bothP] + Bsum[bothP]) / tot_c[bothP].astype(np.float32)
    full_B = np.full((Hh, Wd), np.nan, np.float32)
    bothB = vA_B & vB_B
    tot_cb = cnt["A_B"].astype(np.int16) + cnt["B_B"].astype(np.int16)
    full_B[bothB] = (acc["A_B"][bothB] + acc["B_B"][bothB]) / tot_cb[bothB].astype(np.float32)
    del acc, cnt, Bsum, Bcnt, tot_c, tot_cb
    # raw (all-scale) descriptive covariance, before high-pass deletion below
    strw = cov_stats(A_P, B_P, vA_P & vB_P)
    covrms_raw = float(np.sqrt(strw["cov"])) if np.isfinite(strw["cov"]) and strw["cov"] > 0 else 0.0
    r_raw = strw["r"]
    # high-pass maps
    HA, vhA = L.highpass128(A_P, vA_P)
    HB, vhB = L.highpass128(B_P, vB_P)
    Hfull, vhF = L.highpass128(full_P, bothP)
    HAb, vhAb = L.highpass128(A_B, vA_B)
    HBb, vhBb = L.highpass128(B_B, vB_B)
    HfullB, vhFb = L.highpass128(full_B, bothB)
    H04, vh04 = L.highpass128(D04_P, v04)
    H05, vh05 = L.highpass128(D05_P, v05)
    del A_P, B_P, D04_P, D05_P, A_B, B_B, full_B
    common = vhA & vhB
    st = cov_stats(HA, HB, common)
    cov = st["cov"]
    covrms = float(np.sqrt(cov)) if np.isfinite(cov) and cov > 0 else 0.0
    sigma_cov = float(np.sqrt(st["rmsa"] ** 2 * st["rmsb"] ** 2 / st["n"])) if st["n"] >= 1000 else np.nan
    sh_covs = []
    if st["n"] >= 1000:
        av = HA[common].astype(np.float64)
        am = av.mean()
        for (dr, dc) in SHIFTS:
            bv = np.roll(HB, (dr, dc), axis=(0, 1))[common].astype(np.float64)
            sh_covs.append(float(np.mean((av - am) * (bv - bv.mean()))))
        bv0 = HB[common].astype(np.float64)
        for ri in range(2):
            rng = np.random.default_rng(20261214 + 1000 * gidx + ri)
            bv = rng.permutation(bv0)
            sh_covs.append(float(np.mean((av - am) * (bv - bv.mean()))))
        del av, bv0
    sh_rms = [float(np.sqrt(c)) if c > 0 else 0.0 for c in sh_covs]
    shmax = max(sh_rms) if sh_rms else np.nan
    # bright
    commonB = vhAb & vhBb
    stb = cov_stats(HAb, HBb, commonB)
    covb = stb["cov"]
    covrms_b = float(np.sqrt(covb)) if np.isfinite(covb) and covb > 0 else 0.0
    r_bright, n_bright = pearson_stride2(Hfull, HfullB)
    # core exclusion (primary HP common minus core-union pixels)
    corepix, ncoreblk = L.core_pixel_mask([e for e, _, _ in exps], det)
    stc = cov_stats(HA, HB, common & (~corepix))
    covc = stc["cov"]
    covrms_c = float(np.sqrt(covc)) if np.isfinite(covc) and covc > 0 else 0.0
    # within-November diagnostic
    stn = cov_stats(H04, H05, vh04 & vh05)
    covn = stn["cov"]
    covrms_n = float(np.sqrt(covn)) if np.isfinite(covn) and covn > 0 else 0.0
    r_rot, n_rot = pearson_stride2(Hfull, Hfull[::-1, ::-1].copy())
    rms_full = float(np.nanstd(Hfull[vhF])) if int(vhF.sum()) > 1000 else np.nan
    rms_diff = float(np.nanstd((HA - HB)[common])) if st["n"] > 1000 else np.nan
    s4 = Hfull[::4, ::4].copy()
    s4b = HfullB[::4, ::4].copy()
    np.savez_compressed(f"{MAPS4}/{det}.npz", fullPH4=s4, fullBH4=s4b)
    if det == "wfi07":
        np.savez_compressed(f"{W}/target_full_wfi07.npz", HA=HA, HB=HB, Hfull=Hfull)
    prof = np.clip(s4, -0.5, 0.5)
    with np.errstate(invalid="ignore"):
        rowprof = np.nanmean(prof, axis=1)
        colprof = np.nanmean(prof, axis=0)
    rms_row = float(np.nanstd(rowprof)) if np.isfinite(rowprof).sum() > 10 else np.nan
    rms_col = float(np.nanstd(colprof)) if np.isfinite(colprof).sum() > 10 else np.nan
    okA = 4 - nbadA
    okB = 8 - nbadB
    measurable = (okA >= 3 and okB >= 6 and st["n"] >= 1000000 and stb["n"] >= 1000000)
    fracs = [r for r in frame_rows if r["status"] == "OK"]
    row = dict(det=det, gidx=gidx, nexpA_ok=okA, nexpB_ok=okB, nbadA=nbadA, nbadB=nbadB,
               commonHP=st["n"], commonBHP=stb["n"], commonCore=stc["n"], ncore_blocks_union=ncoreblk,
               measurable=measurable,
               cov_hp=cov, covRMS_hp_1e3=1000 * covrms, r_epoch=st["r"],
               rmsHA_1e3=1000 * st["rmsa"], rmsHB_1e3=1000 * st["rmsb"],
               rmsFullHP_1e3=1000 * rms_full, rmsDiffHP_1e3=1000 * rms_diff,
               sigma_cov=sigma_cov,
               shmaxRMS_1e3=1000 * shmax if np.isfinite(shmax) else np.nan,
               shcovs=";".join(f"{c:.4e}" for c in sh_covs),
               cov_hp_b=covb, covRMS_hp_b_1e3=1000 * covrms_b, r_epoch_b=stb["r"],
               r_brightcorr=r_bright, n_brightcorr=n_bright,
               cov_hp_core=covc, covRMS_hp_core_1e3=1000 * covrms_c, r_core=stc["r"],
               covRMS_raw_1e3=1000 * covrms_raw if np.isfinite(covrms_raw) else np.nan, r_raw=r_raw,
               cov_nov=covn, covRMS_nov_1e3=1000 * covrms_n, r_nov=stn["r"], n_nov=stn["n"],
               r_rot=r_rot, n_rot=n_rot,
               rms_rowprof_1e3=1000 * rms_row, rms_colprof_1e3=1000 * rms_col,
               fracP_mean=float(np.mean([r["fracP"] for r in fracs])) if fracs else np.nan,
               fracB_mean=float(np.mean([r["fracB"] for r in fracs])) if fracs else np.nan)
    return row, frame_rows


def main():
    sample = pd.read_csv(f"{W}/sample12.csv", dtype={"exp": str})
    exps = [(str(r.exp), str(r.date), str(r.epoch)) for r in sample.itertuples()]
    assert len(exps) == 12
    groups = [(f"wfi{d:02d}", exps) for d in range(1, 19)]
    outp = f"{W}/group_rows.csv"
    fpath = f"{W}/frame_rows.csv"
    done = set()
    if os.path.exists(outp) and os.path.getsize(outp) > 0:
        old = pd.read_csv(outp, dtype={"det": str})
        done = set(old["det"].astype(str))
        print(f"resume: {len(done)} detectors done", flush=True)
    fout = open(outp, "a", buffering=1, newline="")
    ffout = open(fpath, "a", buffering=1, newline="")
    gw = fw = None
    t0 = time.time()
    for gidx, (det, exps_g) in enumerate(groups):
        if det in done:
            continue
        try:
            row, frows = process_det(det, exps_g, gidx)
            st = "OK"
        except Exception as e:
            traceback.print_exc()
            row = dict(det=det, gidx=gidx, nexpA_ok=0, nexpB_ok=0, nbadA=4, nbadB=8,
                       commonHP=0, commonBHP=0, measurable=False,
                       badq=f"{type(e).__name__}: {str(e)[:160]}")
            frows = []
            st = "ERROR"
        if gw is None:
            cols = pd.read_csv(outp, nrows=0).columns.tolist() if os.path.exists(outp) and os.path.getsize(outp) > 0 else list(row.keys())
            gw = csvm.DictWriter(fout, fieldnames=cols, extrasaction="ignore")
            if fout.tell() == 0:
                gw.writeheader()
            fcols = pd.read_csv(fpath, nrows=0).columns.tolist() if os.path.exists(fpath) and os.path.getsize(fpath) > 0 else \
                (list(frows[0].keys()) if frows else ["det", "exp", "date", "epoch", "status", "badq", "frac_usable0", "fracP", "fracB", "ncat"])
            fw = csvm.DictWriter(ffout, fieldnames=fcols, extrasaction="ignore")
            if ffout.tell() == 0:
                fw.writeheader()
        gw.writerow({c: row.get(c, "") for c in gw.fieldnames})
        for fr in frows:
            fw.writerow({c: fr.get(c, "") for c in fw.fieldnames})
        print(f"[{gidx+1}/18] {det} {st} commonHP={row.get('commonHP')} "
              f"covRMS1e3={row.get('covRMS_hp_1e3')} r={row.get('r_epoch')} elapsed={round(time.time()-t0)}s", flush=True)
    fout.close(); ffout.close()
    print("DONE", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
