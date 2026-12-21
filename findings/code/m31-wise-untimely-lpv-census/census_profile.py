"""Census: radial surface-density profile and 2-D map of LPV-like WISE variables around M31.

Needs census_summary (pilot_summary.py census) to have run: uses results/census_candidates_xy.csv
(pilot_validate.py census) for candidate positions and Gaia flags.
Area per radial bin from uniform random points in each analysed tile's footprint
(1.56 x 1.56 deg unWISE tile interiors). Background = candidate density in control tiles.
Outputs: results/census_profile.csv, results/fig_census_profile.png, results/fig_census_density.png
"""
from pathlib import Path
import numpy as np, pandas as pd
from scipy import optimize
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]; RES = ROOT / "results"
F = pd.read_csv(RES / "census_fields.csv")
done = [f for f in F.field if (RES / "census" / f"{f}_candidates.csv").exists()]
F = F[F.field.isin(done)]
A = pd.read_csv(RES / "census_candidates_clean.csv")
A = A[A.field.isin(done) & A.clean.astype(bool)]   # scan-direction artifacts and yearly aliases removed
S = pd.read_csv(RES / "census_summary.csv").set_index("field")
mw = A.mw_star.astype(str).str.lower().eq("true") if "mw_star" in A else np.zeros(len(A), bool)
A = A[~mw]
D2R = np.pi / 180; KPC = 783 * D2R    # kpc per degree at M31

def tangent(ra, dec, ra0=10.6847, de0=41.2690):
    ra, dec, a0, d0 = map(np.radians, (ra, dec, ra0, de0))
    cosc = np.sin(d0) * np.sin(dec) + np.cos(d0) * np.cos(dec) * np.cos(ra - a0)
    return (np.degrees(np.cos(dec) * np.sin(ra - a0) / cosc),
            np.degrees((np.cos(d0) * np.sin(dec) - np.sin(d0) * np.cos(dec) * np.cos(ra - a0)) / cosc))

rng = np.random.default_rng(2)
rx, ry = [], []
for f in F[F.kind == "halo"].itertuples():
    n = 20000; dec = f.dec + (rng.random(n) - 0.5) * 1.56
    ra = f.ra + (rng.random(n) - 0.5) * 1.56 / np.cos(np.radians(dec))
    x, y = tangent(ra, dec); rx.append(x); ry.append(y)
rx, ry = np.concatenate(rx), np.concatenate(ry)
area_tot = S.loc[F[F.kind == "halo"].field, "area_deg2"].sum()
w_pt = area_tot / len(rx)                                      # deg^2 per random point
ctrl = S[S.kind.str.startswith("control")]
n_ctrl = int((A.kind == "control").sum())
bg = n_ctrl / ctrl.area_deg2.sum(); bg_err = np.sqrt(max(n_ctrl, 1)) / ctrl.area_deg2.sum()

h = A[A.kind == "halo"]
R_c = np.hypot(h.xi, h.eta) * KPC; R_r = np.hypot(rx, ry) * KPC
edges = np.array([20, 25, 30, 35, 40, 50, 60, 70, 80, 95, 110])
rows = []
for lo, hi in zip(edges[:-1], edges[1:]):
    n = int(((R_c >= lo) & (R_c < hi)).sum()); a = ((R_r >= lo) & (R_r < hi)).sum() * w_pt
    if a < 0.2: continue
    rows.append(dict(R_lo=lo, R_hi=hi, R_mid=np.sqrt(lo * hi), n=n, area_deg2=a, dens=n / a,
                     dens_bgsub=n / a - bg, err=np.sqrt(max(n, 1)) / a))
P = pd.DataFrame(rows); P.to_csv(RES / "census_profile.csv", index=False)
pd.set_option("display.width", 200); print(P.round(3).to_string(index=False))
print(f"background {bg:.3f} +/- {bg_err:.3f} per deg^2 from {len(ctrl)} control tiles ({n_ctrl} clean candidates)")
# sector profiles: position angle east of north; M31 major axis PA 38 deg
pa_c = np.degrees(np.arctan2(h.xi, h.eta)) % 180; pa_r = np.degrees(np.arctan2(rx, ry)) % 180
for name, sel_c, sel_r in (("minor-axis sectors (|PA-128|<45)", np.abs(pa_c - 128) < 45, np.abs(pa_r - 128) < 45),
                           ("major-axis sectors", np.abs(pa_c - 128) >= 45, np.abs(pa_r - 128) >= 45)):
    print(name)
    for lo, hi in zip(edges[:-1], edges[1:]):
        n = int(((R_c >= lo) & (R_c < hi) & sel_c).sum()); a = ((R_r >= lo) & (R_r < hi) & sel_r).sum() * w_pt
        if a > 0.5: print(f"   {lo:3d}-{hi:3d} kpc  n={n:4d}  area={a:5.1f}  dens={n / a - bg:7.2f}")
far = h[R_c >= 95]
print("tiles contributing at R>=95 kpc:", far.field.value_counts().head(6).to_dict())
fit = P[(P.dens_bgsub > 0)]
(lnA, alpha), cov = optimize.curve_fit(lambda lr, la, al: la - al * lr, np.log(fit.R_mid), np.log(fit.dens_bgsub),
                                       sigma=fit.err / fit.dens_bgsub, absolute_sigma=True)
print(f"power-law fit Sigma ~ R^-{alpha:.2f} +/- {np.sqrt(cov[1, 1]):.2f} over {fit.R_lo.min()}-{fit.R_hi.max()} kpc")

fig, ax = plt.subplots(figsize=(6.2, 4.2))
ax.errorbar(P.R_mid, P.dens_bgsub, yerr=P.err, fmt="o", color="#dc2626", capsize=3, label="halo tiles, background-subtracted")
rr = np.linspace(P.R_lo.min(), P.R_hi.max(), 50)
ax.plot(rr, np.exp(lnA) * rr ** -alpha, "k--", lw=1, label=rf"$\Sigma\propto R^{{-{alpha:.1f}}}$")
ax.axhline(bg, color="#2563eb", ls=":", label=f"control background {bg:.2f}/deg$^2$")
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("projected radius from M31 (kpc)")
ax.set_ylabel(r"LPV-like variables per deg$^2$"); ax.legend(fontsize=8); ax.grid(alpha=0.3, which="both")
fig.tight_layout(); fig.savefig(RES / "fig_census_profile.png", dpi=130)

fig, ax = plt.subplots(figsize=(7.5, 7.5))
H, xe, ye = np.histogram2d(h.xi, h.eta, bins=np.arange(-9, 9.01, 0.5))
Ar, _, _ = np.histogram2d(rx, ry, bins=[xe, ye]); Ar = Ar * w_pt
dens = np.where(Ar > 0.1, H / np.where(Ar > 0, Ar, 1), np.nan)
im = ax.pcolormesh(xe, ye, dens.T, cmap="magma_r", vmin=0, vmax=np.nanpercentile(dens, 98))
plt.colorbar(im, ax=ax, label=r"candidates per deg$^2$", shrink=0.8)
SAT = {"M32": (10.6743, 40.8653), "NGC 205": (10.0919, 41.6853), "And I": (11.4155, 38.0402),
       "And III": (8.8925, 36.4975), "And IX": (13.2263, 43.2006), "And XVII": (9.5825, 44.3222),
       "And X": (16.64, 44.8044), "And XXV": (7.5375, 46.8519), "And XXVII": (9.3625, 45.3875),
       "M33": (23.4621, 30.6599), "And II": (19.1242, 33.4192), "And XV": (18.5792, 38.1186)}
for n, (ra, dec) in SAT.items():
    x, y = tangent(np.array([ra]), np.array([dec]))
    if abs(x[0]) < 9 and abs(y[0]) < 9:
        ax.scatter(x, y, marker="*", s=60, c="#2563eb"); ax.annotate(n, (x[0], y[0]), xytext=(4, -10),
                                                                     textcoords="offset points", fontsize=7, color="#2563eb")
ax.set_xlim(9, -9); ax.set_ylim(-9, 9); ax.set_aspect("equal")
ax.set_xlabel(r"$\xi$ (deg, east left)"); ax.set_ylabel(r"$\eta$ (deg)")
ax.set_title("LPV-like WISE variables around M31 (unTimely 2010-2020), 0.5 deg bins", fontsize=9)
fig.tight_layout(); fig.savefig(RES / "fig_census_density.png", dpi=130)
