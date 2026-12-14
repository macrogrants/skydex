#!/usr/bin/env python3
"""Planted profile recovery (C6, frozen in RULES.md): noiseless Gaussian stamps
with sigma(mag)=1.30*exp(-0.025*(mag-19)) pix, constant background, through the
identical background/profile/normalisation/width code as the real stacks.
Plus a constant-sigma null plant. Mechanics check only. Run on kurn."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np
import pandas as pd
import stacklib as S

WORK = "work/muse_bfpixelstacksdeep"
CENTRES = [17.5, 18.5, 19.5, 20.75]
FLUX = [40000.0, 16000.0, 6300.0, 2500.0]  # arbitrary totals, same per star in a bin

def plant(slope, seed=1):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[-20:21, -20:21]
    rows = []
    profs = {i: [] for i in range(4)}
    for bi, mag in enumerate(CENTRES):
        sigma = 1.30 * np.exp(slope * (mag - 19.0)) if slope != 0 else 1.30
        stamp = FLUX[bi] * np.exp(-(xx ** 2 + yy ** 2) / (2 * sigma ** 2)) / (2 * np.pi * sigma ** 2) + 37.0
        valid = np.ones_like(stamp, dtype=bool)
        ann = (S.G["r"] >= 17) & (S.G["r"] <= 20)
        bkg = float(np.median(stamp[ann & valid]))
        p = S.profile_stamp(stamp - bkg, valid)
        F = p["mean"] * S.G["npix"]
        tot14 = float(np.sum(F[:7]))
        profs[bi] = p["mean"] / tot14
    Ws = []; Gs = []
    for bi in range(4):
        W, g = S.width_from_stack(profs[bi]); Ws.append(W); Gs.append(g)
    x = np.array(CENTRES); y = np.log(Ws)
    b = float(np.polyfit(x, y, 1)[0])
    return dict(slope_planted=slope if slope != 0 else 0.0, slope_recovered=b,
                W_bright=float(Ws[0]), W_faint=float(Ws[3]),
                dlnW_bf=float(y[0] - y[3]), dG5_bf=float(Gs[0][3] - Gs[3][3]),
                W_bins=";".join(f"{v:.4f}" for v in Ws))

def main():
    os.makedirs(WORK, exist_ok=True)
    rows = [plant(-0.025), plant(0.0)]
    df = pd.DataFrame(rows)
    df.to_csv(f"{WORK}/planted.csv", index=False)
    p = rows[0]; n = rows[1]
    ok_slope = abs(p["slope_recovered"] - (-0.025)) <= 0.0075
    ok_null = abs(n["slope_recovered"]) < 0.0075
    ok_g = p["dG5_bf"] < 0
    print(df.to_string())
    print(f"PLANTED slope_ok={ok_slope} null_ok={ok_null} growth_sign_ok={ok_g} PASS={ok_slope and ok_null and ok_g}")

if __name__ == "__main__":
    main()
