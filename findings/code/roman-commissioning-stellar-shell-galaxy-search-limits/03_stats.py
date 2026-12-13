"""Radial-profile bump statistic on F158 stamps (real / rot180 / inverted) + synthetic-shell
recovery on bulk-control stamps. Characterisation and measurer check only, not re-ranking.
usage: 03_stats.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd

HALF = 180; PX = 0.055
yy, xx = np.mgrid[0:2 * HALF + 1, 0:2 * HALF + 1]
rr = np.hypot(xx - HALF, yy - HALF) * PX
theta = np.degrees(np.arctan2(xx - HALF, yy - HALF)) % 360.0
BINS = np.arange(0.0, 9.01, 0.15); CENT = 0.5 * (BINS[:-1] + BINS[1:])

def profile(stamp):
    bg = np.nanmedian(stamp[(rr >= 8.0) & (rr <= 9.9)])
    I = stamp - bg
    prof = np.array([np.nanmean(I[(rr >= BINS[i]) & (rr < BINS[i + 1])]) if np.isfinite(I[(rr >= BINS[i]) & (rr < BINS[i + 1])]).sum() >= 5 else np.nan for i in range(len(BINS) - 1)])
    return prof, bg

def smooth3(p):
    q = p.copy()
    for i in range(1, len(p) - 1):
        seg = p[i - 1:i + 2]; seg = seg[np.isfinite(seg)]
        if len(seg): q[i] = seg.mean()
    return q

def bump(stamp):
    prof, bg = profile(stamp); sp = smooth3(prof)
    best = dict(bump_r=np.nan, bump_ratio=np.nan, bump_height=np.nan, nbumps=0)
    cand = []
    for k in range(len(CENT)):
        if CENT[k] < 1.2 or CENT[k] > 8.0 or not np.isfinite(sp[k]): continue
        inner = sp[(CENT >= 0.8) & (CENT <= CENT[k])]
        if len(inner) < 3 or not np.isfinite(inner).any(): continue
        dip = np.nanmin(inner)
        if dip > 0 and sp[k] > 1.3 * dip and sp[k] >= np.nanmax(sp[max(0, k - 2):k + 3]):
            cand.append((CENT[k], sp[k] / dip, sp[k] - dip))
    if cand:
        cand = sorted(cand, key=lambda t: -t[2])
        # count distinct bumps separated by >0.6 arcsec
        kept = []
        for c in cand:
            if all(abs(c[0] - k2[0]) > 0.6 for k2 in kept): kept.append(c)
        kept = sorted(kept)
        best.update(bump_r=round(float(kept[0][0]), 2), bump_ratio=round(float(kept[0][1]), 3),
                    bump_height=float(kept[0][2]), nbumps=len(kept),
                    bump_radii=";".join("%.2f" % c[0] for c in kept))
        # azimuthal coverage at strongest bump
        br = kept[0][0]
        I = stamp - bg
        half_val = sp[np.argmin(np.abs(CENT - br / 2.0))]
        ann = (rr >= br - 0.225) & (rr < br + 0.225)
        cov = 0; nsec = 0
        for s in range(24):
            m = ann & (theta >= s * 15) & (theta < (s + 1) * 15)
            if m.sum() >= 5 and np.isfinite(I[m]).sum() >= 5:
                nsec += 1
                if np.nanmean(I[m]) > half_val: cov += 1
        best["bump_cov"] = (cov / nsec) if nsec else np.nan
        best["bump_cov_n"] = cov; best["bump_cov_nsec"] = nsec
    else:
        best["bump_radii"] = ""; best["bump_cov"] = np.nan; best["bump_cov_n"] = 0; best["bump_cov_nsec"] = 0
    return best

def main():
    T = pd.read_csv("work/muse_shellgal/targets.csv")
    kind = dict(zip(T.code, T.kind)); prog = dict(zip(T.code, T.code.str.split("-").str[1]))
    rows = []
    codes = sorted([f[:-4] for f in os.listdir("work/muse_shellgal/stamps") if f.endswith(".npz")])
    for code in codes:
        z = np.load("work/muse_shellgal/stamps/%s.npz" % code)
        st = z["s_f158"]
        b = bump(st); br = bump(st[::-1, ::-1])
        bg = np.nanmedian(st[(rr >= 8.0) & (rr <= 9.9)])
        bi = bump(-(st - bg))
        rows.append(dict(code=code, prog=prog.get(code, ""), kind=kind.get(code, ""),
                         bump_r=b["bump_r"], bump_ratio=b["bump_ratio"], nbumps=b["nbumps"], bump_radii=b["bump_radii"],
                         bump_cov=b["bump_cov"], bump_rot180_r=br["bump_r"], bump_rot180_n=br["nbumps"],
                         bump_inv_n=bi["nbumps"], bump_inv_r=bi["bump_r"]))
        print(code, b["nbumps"], b["bump_radii"], "inv", bi["nbumps"], flush=True)
    R = pd.DataFrame(rows); R.to_csv("work/muse_shellgal/bump_stats.csv", index=False)
    print(R.groupby("kind")[["nbumps"]].sum().to_string())
    print("real bumps", int((R.nbumps > 0).sum()), "inv bumps", int((R.bump_inv_n > 0).sum()), "of", len(R))
    # --- synthetic shell recovery on control stamps ---
    rng = np.random.default_rng(20261213)
    ctl_codes = [c for c in codes if kind.get(c) == "control"]
    inj_rows = []; recovered = 0
    for code in ctl_codes:
        z = np.load("work/muse_shellgal/stamps/%s.npz" % code); st = z["s_f158"].astype(float).copy()
        bg = np.nanmedian(st[(rr >= 8.0) & (rr <= 9.9)])
        host = np.nansum(np.clip(st - bg, 0, None)[rr <= 5.0])
        if not np.isfinite(host) or host <= 0: continue
        m = np.isfinite(st)
        inj = np.zeros_like(st)
        for rad, frac, pa0 in [(2.5, 0.03, 40.0), (4.0, 0.015, 220.0)]:
            arc = np.exp(-0.5 * ((rr - rad) / 0.12) ** 2)
            inarc = ((theta - pa0) % 360.0) <= 120.0
            w = arc * inarc
            inj += w * (frac * host / max(w.sum(), 1e-30))
        st2 = np.where(m, st + inj, st)
        b = bump(st2)
        radii = [float(x) for x in str(b["bump_radii"]).split(";") if x and x != "nan"]
        rec = any(abs(x - 2.5) <= 0.6 or abs(x - 4.0) <= 0.6 for x in radii)
        recovered += int(rec)
        inj_rows.append(dict(code=code, injected_radii="2.5;4.0", recovered=rec, bump_radii=b["bump_radii"], nbumps=b["nbumps"]))
    I = pd.DataFrame(inj_rows); I.to_csv("work/muse_shellgal/injection_stats.csv", index=False)
    print("injection recovery %d/%d" % (recovered, len(I)))
    print(I.to_string(index=False))

if __name__ == "__main__":
    main()
