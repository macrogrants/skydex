"""muse_kepflatpix 04_planted: per-pixel planted recovery (RULES.md).
Deterministic white per-pixel pattern P (RMS 5e-3, seed 20261215)
added to f of every frame of one detector in a dedicated re-read
pass, with unplanted accumulators in the same pass. PASS iff
corr(differential high-pass map, high-pass P) >= 0.9 and RMS ratio
in [0.5, 2.0]."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_kepflatpix")
import numpy as np, pandas as pd
import pixlib

W = "work/muse_kepflatpix"


def rms(v):
    v = np.asarray(v, dtype=np.float64); v = v[np.isfinite(v)]
    return float(np.sqrt(np.mean(v * v))) if v.size else np.nan


def main():
    man = pd.read_csv(f"{W}/sample.csv", dtype={"exp": str})
    summ = pd.read_csv(f"{W}/summary_partial.csv")
    summ = summ[summ["status"] == "DONE"]
    meas = summ[(summ["valid_frac"] >= 0.80) & (summ["n_ok_A"] >= 12) & (summ["n_ok_B"] >= 12)]
    det = "wfi07" if "wfi07" in set(meas["det"]) else (sorted(meas["det"])[0] if len(meas) else "wfi07")
    shape = None; P = None
    acc = {}
    for _, r in man.iterrows():
        exp = str(r["exp"]); epoch = str(r["epoch"])
        res = pixlib.measure_frame_full(exp, det)
        if shape is None:
            shape = res["shape"]
            rng = np.random.default_rng(20261215)
            P = (rng.standard_normal(shape) * 5e-3).astype(np.float32)
            for k in ("sA", "sB", "sAp", "sBp"):
                acc[k] = np.zeros(shape, dtype=np.float32)
            for k in ("cA", "cB"):
                acc[k] = np.zeros(shape, dtype=np.uint16)
        if res["frac0"] < 0.10 or res["nblocks"] < 100 or not np.isfinite(res["conv"]):
            continue
        u = res["usable"]; f = res["f"]
        fz = np.where(u, f, np.float32(0.0)).astype(np.float32)
        fzp = np.where(u, f + P, np.float32(0.0)).astype(np.float32)
        if epoch == "A":
            acc["sA"] += fz; acc["sAp"] += fzp; acc["cA"] += u.astype(np.uint16)
        else:
            acc["sB"] += fz; acc["sBp"] += fzp; acc["cB"] += u.astype(np.uint16)
        del res, fz, fzp
    vall = (acc["cA"] >= 12) & (acc["cB"] >= 12)
    def combined(sa, sb):
        out = np.full(shape, np.nan, dtype=np.float32)
        c = acc["cA"].astype(np.float32) + acc["cB"].astype(np.float32)
        out[vall] = ((sa[vall] + sb[vall]) / c[vall]).astype(np.float32)
        return out
    Hall, vHall = pixlib.highpass(combined(acc["sA"], acc["sB"]), vall)
    Hallp, _ = pixlib.highpass(combined(acc["sAp"], acc["sBp"]), vall)
    lo, hi, medH, sigH = pixlib.clip_bounds(Hall, vHall, nsig=5.0)
    D = pixlib.apply_clip(Hallp, lo, hi) - pixlib.apply_clip(Hall, lo, hi)
    HP, vHP = pixlib.highpass(P, vall)
    HPc = pixlib.apply_clip(HP, lo, hi)
    m = vHall & vHP & np.isfinite(D) & np.isfinite(HPc)
    corr = pixlib.pearson(D[m], HPc[m])
    ratio = rms(D[m]) / rms(HPc[m]) if rms(HPc[m]) > 0 else np.nan
    status = "PASS" if (np.isfinite(corr) and corr >= 0.9 and 0.5 <= ratio <= 2.0) else "FAIL"
    rows = [dict(case="planted", det=det, corr_vs_P=corr, amplitude_ratio=ratio, status=status,
                 rms_diff_1e3=rms(D[m]) * 1e3, rms_Php_1e3=rms(HPc[m]) * 1e3, n_pix=int(m.sum())),
            dict(case="null", det=det, corr_vs_P=np.nan, amplitude_ratio=0.0,
                 status="reported (P=0 identically zero by construction)",
                 rms_diff_1e3=0.0, rms_Php_1e3=0.0, n_pix=int(m.sum()))]
    pd.DataFrame(rows).to_csv(f"{W}/planted.csv", index=False)
    lines = [f"planted detector {det} P rms 5e-3 white per-pixel seed 20261215",
             f"corr {corr:.4f} ratio {ratio:.4f} status {status} n_pix {int(m.sum())}"]
    open(f"{W}/planted_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
