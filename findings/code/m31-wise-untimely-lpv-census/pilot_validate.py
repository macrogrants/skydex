"""Validation of the WISE-only pilot candidates.

1. Phase independence: real LPVs have unrelated phases, so their normalised W1 light curves should be
   mutually uncorrelated, like the same-magnitude non-variable reference sample. A zero-point or
   coverage artifact would make candidates in one tile vary together.
   Also the per-epoch median of normalised candidate fluxes (a common-mode offset would show here).
2. Periods: LPVs should prefer 150-1000 d; noise prefers no particular period.
3. Sky map in M31 tangent-plane coordinates with the disk outline and satellites.
Outputs: results/pilot_validation.txt, results/fig_pilot_map.png, results/fig_pilot_periods.png
"""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse

import sys
SET = sys.argv[1] if len(sys.argv) > 1 else "pilot"
ROOT = Path(__file__).resolve().parents[1]; P = ROOT / "results" / SET
F = pd.read_csv(ROOT / "results" / f"{SET}_fields.csv")
RA0, DE0 = 10.6847, 41.2690
out = []
def say(s): print(s); out.append(s)

def tangent(ra, dec):
    ra, dec, a0, d0 = map(np.radians, (ra, dec, RA0, DE0))
    cosc = np.sin(d0) * np.sin(dec) + np.cos(d0) * np.cos(dec) * np.cos(ra - a0)
    xi = np.cos(dec) * np.sin(ra - a0) / cosc
    eta = (np.cos(d0) * np.sin(dec) - np.sin(d0) * np.cos(dec) * np.cos(ra - a0)) / cosc
    return np.degrees(xi), np.degrees(eta)

def norm_matrix(L, kind):
    d = L[(L.kind == kind) & (L.band == "w1")]
    M = d.pivot_table(index="src", columns="mjd", values="flux")
    M = M.div(M.median(axis=1), axis=0) - 1
    return M

say("== 1. Phase independence (W1, normalised flux - 1) ==")
say(f"{'field':14s} {'n_cand':>6s} {'mean r cand':>11s} {'mean r ref':>10s} {'max |epoch median| cand':>24s}")
allC = []
for f in F.field:
    lp = P / f"{f}_lcs.csv.gz"
    if not lp.exists(): continue
    L = pd.read_csv(lp)
    Mc, Mr = norm_matrix(L, "cand"), norm_matrix(L, "ref")
    def mean_r(M):
        if len(M) < 3: return np.nan
        R = M.T.corr(min_periods=10).values; iu = np.triu_indices_from(R, 1)
        return np.nanmean(R[iu])
    em = Mc.median(axis=0) if len(Mc) else pd.Series(dtype=float)
    say(f"{f:14s} {len(Mc):6d} {mean_r(Mc):11.3f} {mean_r(Mr):10.3f} {np.nanmax(np.abs(em)) if len(em) else np.nan:24.3f}")
    C = pd.read_csv(P / f"{f}_candidates.csv"); C["field"] = f; allC.append(C)
A = pd.concat([c for c in allC if len(c)], ignore_index=True)
for c in ("ra", "dec", "period_d", "w1", "w2"): A[c] = A[c].astype(float)
A["xi"], A["eta"] = tangent(A.ra.values, A.dec.values)
A["kind"] = A.field.map(F.set_index("field").kind).str.replace(r"control_.*", "control", regex=True)

say("\n== 2. Periods (Lomb-Scargle 100-2000 d, W1) ==")
for k in ("halo", "control"):
    d = A[A.kind == k]
    if len(d):
        q = np.percentile(d.period_d, [10, 25, 50, 75, 90])
        say(f"{k}: n={len(d)}  period percentiles 10/25/50/75/90 = " + " / ".join(f"{x:.0f}" for x in q)
            + f"  | fraction 150-1000 d: {np.mean(d.period_d.between(150, 1000)):.2f}")
fig, ax = plt.subplots(figsize=(6, 3.6))
ax.hist(A[A.kind == "halo"].period_d, bins=np.arange(100, 2050, 50), color="#dc2626", alpha=0.8, label="halo-tile candidates")
for p in (182.6, 365.25): ax.axvline(p, color="0.5", ls=":", lw=1)
ax.set_xlabel("strongest W1 period (d)"); ax.set_ylabel("candidates"); ax.legend(); fig.tight_layout()
fig.savefig(ROOT / "results" / f"fig_{SET}_periods.png", dpi=130)

say("\n== 3. Spatial ==")
SAT = {"M32": (10.6743, 40.8653), "NGC 205": (10.0919, 41.6853), "And I": (11.4155, 38.0402),
       "And III": (8.8925, 36.4975), "And IX": (13.2263, 43.2006), "And XVII": (9.5825, 44.3222),
       "And V": (17.5717, 47.6283), "And X": (16.6400, 44.8044), "And XXV": (7.5375, 46.8519),
       "And XXVII": (9.3625, 45.3875), "NGC 185": (9.7415, 48.3374)}
for n, (ra, dec) in SAT.items():
    x, e = tangent(np.array([ra]), np.array([dec]))
    d = np.hypot(A.xi - x[0], A.eta - e[0])
    say(f"candidates within 0.25 deg of {n}: {(d < 0.25).sum()}")
fig, ax = plt.subplots(figsize=(7.5, 7.5))
for f in F[F.kind == "halo"].itertuples():
    if not (P / f"{f.field}_sources.csv.gz").exists(): continue
    S = pd.read_csv(P / f"{f.field}_sources.csv.gz", usecols=["ra", "dec"]).sample(3000, random_state=1)
    x, e = tangent(S.ra.values, S.dec.values); ax.scatter(x, e, s=0.3, c="0.85")
h = A[A.kind == "halo"]
ax.scatter(h.xi, h.eta, s=14, c="#dc2626", label=f"LPV-like candidates (n={len(h)})", zorder=3)
known = {"J0059": (14.77971, 41.96469), "J0041": (10.42988, 37.34330), "J0055": (13.81697, 35.98411)}
for n, (ra, dec) in known.items():
    x, e = tangent(np.array([ra]), np.array([dec])); ax.scatter(x, e, s=120, facecolors="none", edgecolors="k", zorder=4)
    ax.annotate(n, (x[0], e[0]), xytext=(6, 6), textcoords="offset points", fontsize=8)
for n, (ra, dec) in SAT.items():
    x, e = tangent(np.array([ra]), np.array([dec])); ax.scatter(x, e, marker="*", s=60, c="#2563eb", zorder=4)
    ax.annotate(n, (x[0], e[0]), xytext=(4, -10), textcoords="offset points", fontsize=7, color="#2563eb")
# M31 disk: PA 38 deg, R ~ 1.6 deg (22 kpc) optical, i = 77 deg; drawn in (xi east, eta north)
for R, ls in ((1.6, "-"), (3.0, "--")):
    ax.add_patch(Ellipse((0, 0), 2 * R * np.cos(np.radians(77)), 2 * R, angle=-38, fill=False, ls=ls, color="k", lw=0.8))
ax.set_xlim(9, -9); ax.set_ylim(-9, 9); ax.set_aspect("equal")
ax.set_xlabel(r"$\xi$ (deg, east to the left)"); ax.set_ylabel(r"$\eta$ (deg)")
ax.set_title("WISE-only pilot: LPV-like variables around M31 (grey = tile coverage)", fontsize=9)
ax.legend(fontsize=8, loc="lower left"); ax.grid(alpha=0.3); fig.tight_layout()
fig.savefig(ROOT / "results" / f"fig_{SET}_map.png", dpi=130)
A.to_csv(ROOT / "results" / f"{SET}_candidates_xy.csv", index=False)
(ROOT / "results" / f"{SET}_validation.txt").write_text("\n".join(out), encoding="utf-8")
