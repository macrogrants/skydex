"""Injection-recovery completeness of the census selection, tile by tile, and a corrected profile.

For each tile, the 300 reference light curves saved by tile_pilot.py (random base-sample sources that
did not pass the cuts: real noise, real missing epochs, real crowding at W1 15-16.5) get a Mira-like
sinusoid injected (flux x 10^(-0.4 (A/2) sin(2 pi t/P + phi)), P uniform 250-700 d, W2 amplitude
0.9 x W1). The same cuts as the census are applied (W1/W2 p90/p10 ratios, W1/W2 correlation), plus the
clean cuts (scan-direction R^2 < 0.5, Lomb-Scargle period not at a yearly alias).
Total completeness = f_base (share of W1 15-16.5 sources that pass the epoch-count and 6" isolation
cuts) x f_select(A).
Outputs: results/census_completeness.csv (per tile), census_completeness.txt, fig_census_completeness.png
"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from astropy.timeseries import LombScargle
from scipy import optimize
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]; RES = ROOT / "results"; P = RES / "census"
TILES = ROOT / "cache" / "untimely_tiles"
sys.path.insert(0, str(ROOT / "scripts"))
F = pd.read_csv(RES / "census_fields.csv")
S = pd.read_csv(RES / "census_summary.csv").set_index("field")
AMPS = [0.5, 0.7, 1.0, 1.5]          # W1 peak-to-peak, mag
rng = np.random.default_rng(7)
freq = np.linspace(1 / 2000, 1 / 100, 4000)
lines = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); lines.append(s)

def scan_map(tile):
    m = {}
    for f in sorted(glob.glob(str(TILES / tile / "w1_e*.csv.gz"))):
        e = pd.read_csv(f, usecols=["FORWARD", "MJDMEAN"], nrows=2000)
        if len(e): m[round(float(e.MJDMEAN.median()), 3)] = int(e.FORWARD.mode().iloc[0])
    return m

def scan_r2(y, g):
    ok = np.isfinite(y) & np.isfinite(g)
    if ok.sum() < 8 or len(np.unique(g[ok])) < 2: return np.nan
    y, g = y[ok], g[ok]; tot = ((y - y.mean()) ** 2).sum()
    return sum(((y[g == k].mean() - y.mean()) ** 2) * (g == k).sum() for k in np.unique(g)) / tot if tot > 0 else np.nan

def ratio(Fm):
    lo, hi = np.nanpercentile(Fm, 10, 1), np.nanpercentile(Fm, 90, 1)
    return np.where(lo > 0, hi / lo, np.nan)

rows = []
for f in F.itertuples():
    lp, sp = P / f"{f.field}_lcs.csv.gz", P / f"{f.field}_sources.csv.gz"
    if not (lp.exists() and sp.exists()) or f.field not in S.index or S.loc[f.field, "n_base"] < 1000: continue
    Src = pd.read_csv(sp, usecols=["w1", "n1", "n2", "nn"])
    mag = Src.w1.between(15.0, 16.5)
    f_base = float(((Src.n1 >= 12) & (Src.n2 >= 10) & (Src.nn > 6))[mag].mean())
    L = pd.read_csv(lp); L = L[L.kind == "ref"]
    if L.src.nunique() < 50: continue
    piv = {b: L[L.band == b].pivot_table(index="src", columns="mjd", values="flux", dropna=False) for b in ("w1", "w2")}
    srcs = piv["w1"].index.intersection(piv["w2"].index)
    F1, F2 = piv["w1"].loc[srcs].values, piv["w2"].loc[srcs].values
    t1, t2 = piv["w1"].columns.values.astype(float), piv["w2"].columns.values.astype(float)
    fmap = scan_map(f.tile); g1 = np.array([fmap.get(round(t, 3), np.nan) for t in t1], float)
    row = dict(field=f.field, kind=f.kind, sep_M31_deg=S.loc[f.field, "proj_kpc"] / 13.67, proj_kpc=S.loc[f.field, "proj_kpc"],
               f_base=f_base, n_ref=len(srcs), source_density=S.loc[f.field, "n_sources"] / S.loc[f.field, "area_deg2"])
    for A in AMPS:
        n = len(srcs); Pd = rng.uniform(250, 700, n); ph = rng.uniform(0, 2 * np.pi, n)
        m1 = 10 ** (-0.4 * (A / 2) * np.sin(2 * np.pi * t1[None, :] / Pd[:, None] + ph[:, None]))
        m2 = 10 ** (-0.4 * (0.9 * A / 2) * np.sin(2 * np.pi * t2[None, :] / Pd[:, None] + ph[:, None]))
        I1, I2 = F1 * m1, F2 * m2
        k = min(I1.shape[1], I2.shape[1]); a, b = I1[:, :k], I2[:, :k]
        ok = np.isfinite(a) & np.isfinite(b); a = np.where(ok, a, np.nan); b = np.where(ok, b, np.nan)
        da, db = a - np.nanmean(a, 1)[:, None], b - np.nanmean(b, 1)[:, None]
        corr = np.nansum(da * db, 1) / np.sqrt(np.nansum(da ** 2, 1) * np.nansum(db ** 2, 1))
        sel = (ratio(I1) >= 1.6) & (ratio(I2) >= 1.4) & (corr >= 0.6)
        clean = sel.copy()
        for i in np.flatnonzero(sel):
            okt = np.isfinite(I1[i])
            p = 1 / freq[np.argmax(LombScargle(t1[okt], I1[i][okt]).power(freq))]
            alias = abs(p - 182.6) < 10 or abs(p - 365.25) < 25
            clean[i] = (not alias) and not (scan_r2(I1[i], g1) >= 0.5)
        row[f"sel_{A}"] = float(sel.mean()); row[f"clean_{A}"] = float(clean.mean())
        row[f"comp_{A}"] = f_base * float(clean.mean())
    rows.append(row); print(f.field, {k: round(v, 3) if isinstance(v, float) else v for k, v in row.items()}, flush=True)
C = pd.DataFrame(rows); C.to_csv(RES / "census_completeness.csv", index=False)

pd.set_option("display.width", 220)
h = C[C.kind == "halo"].sort_values("proj_kpc")
say("Per-tile completeness (halo), binned by projected radius:")
for lo, hi in [(15, 25), (25, 35), (35, 50), (50, 70), (70, 115)]:
    d = h[(h.proj_kpc >= lo) & (h.proj_kpc < hi)]
    if len(d):
        say(f"  {lo:3d}-{hi:3d} kpc ({len(d):2d} tiles): f_base {d.f_base.median():.2f}  "
            + "  ".join(f"A={A}: sel {d[f'sel_{A}'].median():.2f} clean {d[f'clean_{A}'].median():.2f} total {d[f'comp_{A}'].median():.2f}" for A in AMPS))
c = C[C.kind != "halo"]
say(f"Control tiles ({len(c)}): f_base {c.f_base.median():.2f}, total completeness at A=1.0 {c['comp_1.0'].median():.2f}")

# Completeness-corrected profile (A = 1.0 mag), same binning/areas as census_profile.py
Acl = pd.read_csv(RES / "census_candidates_clean.csv"); Acl = Acl[Acl.clean.astype(bool)]
if "mw_star" in Acl: Acl = Acl[~Acl.mw_star.astype(str).str.lower().eq("true")]
cm = C.set_index("field")["comp_1.0"]
Acl = Acl[Acl.field.isin(cm.index)]; Acl["w"] = 1 / Acl.field.map(cm).clip(lower=0.05)
from census_profile import tangent  # noqa: E402  (module also re-runs the uncorrected profile; harmless)
KPC = 783 * np.pi / 180
rx, ry, rw = [], [], []
r2 = np.random.default_rng(2)
for f in F[(F.kind == "halo") & F.field.isin(cm.index)].itertuples():
    n = 20000; dec = f.dec + (r2.random(n) - 0.5) * 1.56
    ra = f.ra + (r2.random(n) - 0.5) * 1.56 / np.cos(np.radians(dec))
    x, y = tangent(ra, dec); rx.append(x); ry.append(y)
rx, ry = np.concatenate(rx), np.concatenate(ry)
w_pt = S.loc[F[(F.kind == "halo") & F.field.isin(cm.index)].field, "area_deg2"].sum() / len(rx)
ctl = Acl[Acl.kind == "control"]; ctrl_area = S[S.kind.str.startswith("control")].area_deg2.sum()
bg = ctl.w.sum() / ctrl_area
h = Acl[Acl.kind == "halo"]; Rc = np.hypot(h.xi, h.eta) * KPC; Rr = np.hypot(rx, ry) * KPC
pa_c = np.degrees(np.arctan2(h.xi, h.eta)) % 180; pa_r = np.degrees(np.arctan2(rx, ry)) % 180
edges = np.array([20, 25, 30, 35, 40, 50, 60, 70, 80, 95, 110])
def prof(sel_c, sel_r, wt):
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        mc = (Rc >= lo) & (Rc < hi) & sel_c; a = ((Rr >= lo) & (Rr < hi) & sel_r).sum() * w_pt
        if a < 0.5: continue
        n = mc.sum(); s = (h.w[mc] if wt else pd.Series(np.ones(n))).sum()
        out.append(dict(R_lo=lo, R_hi=hi, R_mid=np.sqrt(lo * hi), n=int(n), area=a,
                        dens=s / a - (bg if wt else 0), err=np.sqrt(max(n, 1)) * (s / max(n, 1)) / a))
    return pd.DataFrame(out)
def slope(Pp, rmin=20, rmax=80):
    d = Pp[(Pp.dens > 0) & (Pp.R_lo >= rmin) & (Pp.R_hi <= rmax)]
    (la, al), cov = optimize.curve_fit(lambda lr, a_, b_: a_ - b_ * lr, np.log(d.R_mid), np.log(d.dens),
                                       sigma=d.err / d.dens, absolute_sigma=True)
    return al, np.sqrt(cov[1, 1])
allc, allr = np.ones(len(h), bool), np.ones(len(rx), bool)
minc, minr = np.abs(pa_c - 128) < 45, np.abs(pa_r - 128) < 45
res = {}
for name, sc, sr in (("all", allc, allr), ("minor", minc, minr), ("major", ~minc, ~minr)):
    for wt in (False, True):
        Pp = prof(sc, sr, wt)
        for rng_ in ((20, 110), (20, 80), (35, 80)):
            try: res[(name, wt, rng_)] = slope(Pp, *rng_)
            except Exception: res[(name, wt, rng_)] = (np.nan, np.nan)
        if name == "minor" and wt: Pminor = Pp
        if name == "all" and wt: Pall = Pp
say(f"Completeness-weighted background (A=1.0): {bg:.3f}/deg^2")
for k, (al, e) in res.items():
    say(f"  slope {k[0]:5s} {'corrected' if k[1] else 'raw      '} {k[2][0]}-{k[2][1]} kpc: R^-{al:.2f} +/- {e:.2f}")
Pall.to_csv(RES / "census_profile_corrected.csv", index=False)

fig, ax = plt.subplots(1, 2, figsize=(10, 4))
for A, col in zip(AMPS, ["#94a3b8", "#60a5fa", "#2563eb", "#1e3a8a"]):
    ax[0].scatter(h_ := C[C.kind == "halo"].proj_kpc, C[C.kind == "halo"][f"comp_{A}"], s=12, color=col, label=f"A(W1) = {A} mag")
ax[0].set_xlabel("tile projected radius (kpc)"); ax[0].set_ylabel("completeness (isolation x selection x clean)")
ax[0].legend(fontsize=8); ax[0].grid(alpha=0.3)
ax[1].errorbar(Pall.R_mid, Pall.dens, yerr=Pall.err, fmt="o", color="#dc2626", label="all azimuths")
ax[1].errorbar(Pminor.R_mid * 1.03, Pminor.dens, yerr=Pminor.err, fmt="s", color="#0f766e", label="minor-axis sectors")
ax[1].set_xscale("log"); ax[1].set_yscale("log"); ax[1].set_xlabel("projected radius (kpc)")
ax[1].set_ylabel(r"completeness-corrected per deg$^2$ (A = 1 mag)"); ax[1].legend(fontsize=8); ax[1].grid(alpha=0.3, which="both")
fig.tight_layout(); fig.savefig(RES / "fig_census_completeness.png", dpi=130)
(RES / "census_completeness.txt").write_text("\n".join(lines) + "\n")
