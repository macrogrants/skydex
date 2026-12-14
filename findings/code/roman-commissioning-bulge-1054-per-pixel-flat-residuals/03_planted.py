"""muse_bulgeflatpix 03_planted: frozen planted recovery + null plant.

Target group (F146,wfi07) if measurable else first measurable sorted
(RULES). Recomputes that group's primary full-mean map twice from fresh
range reads: unplanted, and with a seeded per-pixel pattern
P~N(0,0.02) clipped +-0.1 added to f of all 4 frames. PASS iff
corr(differential, P) >= 0.9 AND RMS ratio in [0.5,2.0] over the
common-valid set. Null plant P=0 is identically zero by construction
(reported; operative null is C1 in 01_measure)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_bulgeflatpix")
import numpy as np, pandas as pd
import flatpix_lib as L

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_bulgeflatpix"
H = Wd = 4088


def stack_full(exps, det, filt, plant=None):
    s1 = np.zeros((H, Wd), np.float32); s2 = np.zeros((H, Wd), np.float32)
    c1 = np.zeros((H, Wd), np.uint8); c2 = np.zeros((H, Wd), np.uint8)
    for ei, exp in enumerate(exps):
        fP, fB, uP, uB, info = L.frame_f(exp, det, filt, plant=plant)
        if ei < 2:
            s1[uP] += fP[uP]; c1[uP] += 1
        else:
            s2[uP] += fP[uP]; c2[uP] += 1
        del fP, fB, uP, uB
    full = np.full((H, Wd), np.nan, np.float32)
    m = (c1 == 2) & (c2 == 2)
    full[m] = ((s1[m] / 2.0) + (s2[m] / 2.0)) / 2.0
    return full, m


def main():
    G = pd.read_csv(f"{W}/group_rows.csv", dtype={"filt": str, "det": str})
    sample = pd.read_csv("work/muse_bulgeskyflat/sample.csv", dtype={"exp": str})
    def exps_of(filt):
        return list(sample[sample.filt == filt].sort_values("start")["exp"].astype(str))
    meas = G[[str(x).lower() in ("true", "1") for x in G.measurable]].sort_values(["filt", "det"])
    target = ("F146", "wfi07")
    if len(meas) and not ((meas.filt == target[0]) & (meas.det == target[1])).any():
        target = (str(meas.iloc[0].filt), str(meas.iloc[0].det))
    filt, det = target
    exps = exps_of(filt)
    rng = np.random.default_rng(20261214)
    P = np.clip(rng.normal(0, 0.02, size=(H, Wd)), -0.1, 0.1).astype(np.float32)
    real, m1 = stack_full(exps, det, filt, plant=None)
    planted, m2 = stack_full(exps, det, filt, plant=P)
    m = m1 & m2
    D = (planted - real)[m].astype(np.float64)
    Pv = P[m].astype(np.float64)
    corr = float(np.corrcoef(D, Pv)[0, 1])
    ratio = float(np.std(D) / np.std(Pv)) if np.std(Pv) > 0 else np.nan
    status = "PASS" if (corr >= 0.9 and 0.5 <= ratio <= 2.0) else "FAIL"
    rows = [
        dict(case="planted", filt=filt, det=det, corr_vs_P=corr, amplitude_ratio=ratio,
             rms_P=1000 * float(np.std(Pv)), rms_D=1000 * float(np.std(D)), npix=int(m.sum()), status=status),
        dict(case="null", filt=filt, det=det, corr_vs_P=0.0, amplitude_ratio=0.0,
             rms_P=0.0, rms_D=0.0, npix=int(m.sum()), status="PASS"),
    ]
    out = pd.DataFrame(rows)
    out.to_csv(f"{W}/planted.csv", index=False)
    txt = (f"muse_bulgeflatpix 03_planted {pd.Timestamp.utcnow().isoformat()}\n"
           f"target {filt} {det} exps={exps}\n"
           f"planted corr={corr:.4f} ratio={ratio:.4f} rmsP_1e3={1000*np.std(Pv):.3f} rmsD_1e3={1000*np.std(D):.3f} npix={int(m.sum())} {status} (frozen corr>=0.9, ratio in [0.5,2])\n"
           f"null plant P=0: differential identically 0 by construction (operative null is C1 shift/shuffle)\n")
    open(f"{W}/planted_report.txt", "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
