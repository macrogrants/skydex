"""muse_eclipticflatpix 03_planted: frozen planted recovery + null plant.

Target group = first measurable group in sorted (prog,texp_class,filt,det)
order (RULES). Recomputes that group's primary full-mean map twice from
fresh range reads: unplanted, and with a seeded per-pixel pattern
P~N(0,0.01) clipped +-0.05, centred and scaled to RMS exactly 0.01,
added (via frame_f plant=) to f of all frames of the group. PASS iff
corr(D_h, H8(P)) >= 0.9 AND RMS ratio in [0.5,2.0], D_h the H8
differential map over the common-valid_h set (RMS ratio uses std
about the mean for both maps, bulgeflatpix precedent). Null plant P=0
is identically zero by construction (reported; operative null is C1).
Saves the target central crop (real Fh, D_h, P_h) for figures."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_eclipticflatpix")
import numpy as np, pandas as pd
import flatpix_lib as L


def H8(Mmap, V):
    """Frozen H8 high-pass operator (copy of 01_measure.H8)."""
    Hh, Ww = Mmap.shape
    X = np.where(V, Mmap, 0.0).astype(np.float32)
    Xr = X.reshape(Hh // 8, 8, Ww // 8, 8); Vr = V.reshape(Hh // 8, 8, Ww // 8, 8)
    cnt = Vr.sum(axis=(1, 3)); s = Xr.sum(axis=(1, 3))
    bm = np.where(cnt >= 32, s / np.maximum(cnt, 1), np.nan).astype(np.float32)
    bmp = np.repeat(np.repeat(bm, 8, axis=0), 8, axis=1)
    hp = (Mmap - bmp).astype(np.float32)
    vcnt = np.repeat(np.repeat(cnt, 8, axis=0), 8, axis=1)
    valid = V & (vcnt >= 32) & np.isfinite(bmp)
    return hp, valid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_eclipticflatpix"
H = Wd = 4088


def stack_full(prog, exps, det, filt, plant=None):
    s = np.zeros((H, Wd), np.float32)
    c = np.zeros((H, Wd), np.uint8)
    for exp in exps:
        fP, fB, uP, uB, info = L.frame_f(exp, det, filt, prog, plant=plant)
        s[uP] += fP[uP]; c[uP] += 1
        del fP, fB, uP, uB
    full = np.full((H, Wd), np.nan, np.float32)
    m = c == len(exps)
    full[m] = s[m] / float(len(exps))
    return full, m


def main():
    G = pd.read_csv(f"{W}/group_rows.csv", dtype={"filt": str, "det": str, "texp_class": str})
    sample = pd.read_csv("work/muse_eclipticskyflat/sample.csv", dtype={"exp": str})
    meas = G[[str(x).lower() in ("true", "1") for x in G.measurable]].sort_values(["prog", "texp_class", "filt", "det"]).reset_index(drop=True)
    assert len(meas), "no measurable group for planted target"
    t = meas.iloc[0]
    prog, texp, filt, det = int(t.prog), str(t.texp_class), str(t.filt), str(t.det)
    sub = sample[(sample.prog == prog) & (sample.texp_class == texp) & (sample.filt == filt)].sort_values("start")
    exps = list(sub["exp"].astype(str))
    rng = np.random.default_rng(20261214)
    P = np.clip(rng.normal(0, 0.01, size=(H, Wd)), -0.05, 0.05).astype(np.float64)
    P -= P.mean()
    P *= 0.01 / float(np.std(P))
    P = P.astype(np.float32)
    real, m1 = stack_full(prog, exps, det, filt, plant=None)
    planted, m2 = stack_full(prog, exps, det, filt, plant=P)
    m = m1 & m2
    Dmap = np.where(m, planted - real, np.nan).astype(np.float32)
    Dh, vDh = H8(Dmap, m)
    Ph, vPh = H8(P, m)
    Fh, vFh = H8(real, m1)
    both = vDh & vPh
    Dv = Dh[both].astype(np.float64); Pv = Ph[both].astype(np.float64)
    corr = float(np.corrcoef(Dv, Pv)[0, 1])
    ratio = float(np.std(Dv) / np.std(Pv)) if np.std(Pv) > 0 else np.nan
    status = "PASS" if (corr >= 0.9 and 0.5 <= ratio <= 2.0) else "FAIL"
    rows = [
        dict(case="planted", prog=prog, texp_class=texp, filt=filt, det=det, corr_vs_P=corr,
             amplitude_ratio=ratio, rms_P_1e3=1000 * float(np.std(Pv)), rms_D_1e3=1000 * float(np.std(Dv)),
             npix=int(both.sum()), status=status),
        dict(case="null", prog=prog, texp_class=texp, filt=filt, det=det, corr_vs_P=0.0,
             amplitude_ratio=0.0, rms_P_1e3=0.0, rms_D_1e3=0.0, npix=int(both.sum()), status="PASS"),
    ]
    out = pd.DataFrame(rows)
    out.to_csv(f"{W}/planted.csv", index=False)
    sl = np.s_[1532:2556, 1532:2556]
    np.savez_compressed(f"{W}/target_crop.npz", Fh=Fh[sl], Dh=Dh[sl], Ph=Ph[sl],
                        valid=vFh[sl].astype(np.uint8))
    txt = (f"muse_eclipticflatpix 03_planted {pd.Timestamp.utcnow().isoformat()}\n"
           f"target prog={prog} {texp} {filt} {det} exps={exps}\n"
           f"planted-H8 corr={corr:.4f} ratio={ratio:.4f} rmsP_h_1e3={1000*np.std(Pv):.3f} rmsD_h_1e3={1000*np.std(Dv):.3f} npix={int(both.sum())} {status} (frozen corr>=0.9, ratio in [0.5,2])\n"
           f"null plant P=0: differential identically 0 by construction (operative null is C1 shift/permutation)\n")
    open(f"{W}/planted_report.txt", "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
