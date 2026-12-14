"""muse_bulgeflatpix 01b_shiftcontrols: Amendment M1 mechanics fix.

The as-run C1 circular-shift controls in 01_measure took rolled-B
values at common-valid pixels without requiring the rolled source
pixel to be finite; NaNs propagated to NaN covs (stored as nan in
group_rows.shcovs, then mapped to 0.0 RMS), leaving only the 2
permutations operative. This script recomputes ONLY the 3 shift
covs per group, identically stacked (same frames/masks/accumulation
as 01_measure), with the cov taken over pixels finite in both A and
the rolled B (means over that subset). It also verifies that the
recomputed primary covRMS reproduces group_rows.csv (tolerance
1e-9 relative) -- the real-data statistic is unchanged; only the
null controls are repaired. Thresholds unchanged (RULES Amdt M1)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, csv as csvm
sys.path.insert(0, "code/muse_bulgeflatpix")
import numpy as np, pandas as pd
import flatpix_lib as L

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_bulgeflatpix"
SHIFTS = [(13, 29), (-41, 17), (101, -53)]
H = Wd = 4088


def cov_on_mask(av2d, bv2d, mask):
    av = av2d[mask].astype(np.float64)
    bv = bv2d[mask].astype(np.float64)
    if len(av) < 1000:
        return np.nan
    return float(np.mean((av - av.mean()) * (bv - bv.mean())))


def main():
    sample = pd.read_csv("work/muse_bulgeskyflat/sample.csv", dtype={"exp": str}).sort_values(["filt", "start"])
    G = pd.read_csv(f"{W}/group_rows.csv", dtype={"filt": str, "det": str})
    grow = {(r.filt, r.det): r for r in G.itertuples()}
    groups = []
    for filt, sub in sample.groupby("filt", sort=True):
        exps = list(sub.sort_values("start")["exp"].astype(str))
        for d in range(1, 19):
            groups.append((str(filt), f"wfi{d:02d}", exps))
    outp = f"{W}/group_shiftcovs.csv"
    done = set()
    if os.path.exists(outp) and os.path.getsize(outp) > 0:
        old = pd.read_csv(outp, dtype={"filt": str, "det": str})
        done = set(zip(old["filt"], old["det"]))
        print(f"resume: {len(done)} groups done", flush=True)
    fout = open(outp, "a", buffering=1, newline="")
    wtr = None
    t0 = time.time()
    bad_repro = 0
    for gidx, (filt, det, exps) in enumerate(groups):
        if (filt, det) in done:
            continue
        s1 = np.zeros((H, Wd), np.float32); s2 = np.zeros((H, Wd), np.float32)
        c1 = np.zeros((H, Wd), np.uint8); c2 = np.zeros((H, Wd), np.uint8)
        for ei, exp in enumerate(exps):
            fP, fB, uP, uB, info = L.frame_f(exp, det, filt)
            if ei < 2:
                s1[uP] += fP[uP]; c1[uP] += 1
            else:
                s2[uP] += fP[uP]; c2[uP] += 1
            del fP, fB, uP, uB
        A = np.full((H, Wd), np.nan, np.float32); B = np.full((H, Wd), np.nan, np.float32)
        m1 = c1 == 2; m2 = c2 == 2
        A[m1] = s1[m1] / 2.0
        B[m2] = s2[m2] / 2.0
        del s1, s2, c1, c2
        common = np.isfinite(A) & np.isfinite(B)
        cov_real = cov_on_mask(A, B, common)
        covrms_new = float(np.sqrt(cov_real)) if np.isfinite(cov_real) and cov_real > 0 else 0.0
        old_r = grow.get((filt, det))
        old_covrms = float(old_r.covRMS_1e3) / 1000 if old_r is not None and np.isfinite(old_r.covRMS_1e3) else np.nan
        repro_ok = (abs(covrms_new - old_covrms) <= 1e-9 * max(1.0, abs(old_covrms))) if np.isfinite(old_covrms) else False
        if not repro_ok:
            bad_repro += 1
        shift_covs = []
        for (dr, dc) in SHIFTS:
            Br = np.roll(B, (dr, dc), axis=(0, 1))
            mm = common & np.isfinite(Br)
            shift_covs.append(cov_on_mask(A, Br, mm))
            del Br, mm
        del A, B, common
        row = dict(filt=filt, det=det, gidx=gidx, cov_recomputed=cov_real,
                   covRMS_recomputed_1e3=1000 * covrms_new, covRMS_asrun_1e3=1000 * old_covrms if np.isfinite(old_covrms) else np.nan,
                   repro_ok=repro_ok, shiftcovs=";".join(f"{c:.6e}" for c in shift_covs))
        if wtr is None:
            cols = pd.read_csv(outp, nrows=0).columns.tolist() if os.path.exists(outp) and os.path.getsize(outp) > 0 else list(row.keys())
            wtr = csvm.DictWriter(fout, fieldnames=cols, extrasaction="ignore")
            if fout.tell() == 0:
                wtr.writeheader()
        wtr.writerow({c: row.get(c, "") for c in wtr.fieldnames})
        print(f"[{gidx+1}/144] {filt} {det} repro_ok={repro_ok} shifts={shift_covs} elapsed={round(time.time()-t0)}s", flush=True)
    fout.close()
    print(f"DONE {round(time.time()-t0)}s repro_mismatches={bad_repro}", flush=True)


if __name__ == "__main__":
    main()
