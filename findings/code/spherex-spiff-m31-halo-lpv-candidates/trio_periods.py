"""Period test for the three SPHEREx objects with WISE 2010-2024 and a blind SPHEREx prediction.

1. AllWISE + NEOWISE single-exposure fluxes, visit means; each NEOWISE visit is corrected by the median relative flux of
   same-brightness neighbours (4' field) in that visit. Neighbours are analysed identically as controls.
2. Sinusoid in ln(flux), free mean and amplitude per band, 90-900 d, jitter from field scatter.
3. From WISE alone, predict ln(flux pass 2 / pass 1) at the SPHEREx epochs for the best period and for every alias, and
   compare with the measured change (per-channel fluxes, 2.4-4.6 um, inverse-variance ratio over common wavelengths).
Outputs results/trio_periods.csv, trio_periods.txt, fig_trio_periods.png
"""
from pathlib import Path
import numpy as np, pandas as pd, glob
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[1]; R = ROOT / "results"; LK = ROOT / "lookups"
SP = ROOT.parent / "spherex-m31-variables-handoff" / "library_spectra"
T = {"J0059+41": (14.77971, 41.96469, "J005907"), "J0041+37": (10.42987, 37.34331, "J004143"), "J0055+35": (13.81696, 35.98411, "J005516")}
P = 1 / np.linspace(1 / 900, 1 / 90, 6000); rng = np.random.default_rng(5)
def visits(mjd):
    o = np.argsort(mjd); g = np.zeros(len(mjd), int); g[o] = np.cumsum(np.r_[0, np.diff(np.asarray(mjd)[o]) > 60]); return g
def vis(d, band):
    f = d[f"{band}flux"].to_numpy(float); e = d[f"{band}sigflux"].to_numpy(float); ok = np.isfinite(f) & np.isfinite(e) & (e > 0)
    d = d[ok].assign(f=f[ok], e=e[ok]); rows = []
    for g, x in d.groupby("vis"):
        if len(x) < 4: continue
        med = np.median(x.f); s = 1.4826 * np.median(abs(x.f - med)); x = x[abs(x.f - med) < 4 * max(s, np.median(x.e))]
        rows.append((g, x.mjd.mean(), x.f.mean(), max(x.f.std(ddof=1), np.median(x.e)) / np.sqrt(len(x)), len(x)))
    return pd.DataFrame(rows, columns=["vis", "mjd", "f", "e", "n"])
def fit(lcs, jit, grid=P):
    """chi2(P) for a sinusoid in ln f, bands independent."""
    c = np.zeros(len(grid)); sols = []
    for l in lcs:
        y = np.log(l.f.to_numpy()); w = 1 / np.sqrt((l.e / l.f).to_numpy() ** 2 + jit ** 2); t = l.mjd.to_numpy() - 58000
        A = np.stack([np.ones((len(grid), len(t))), np.cos(2 * np.pi * t / grid[:, None]), np.sin(2 * np.pi * t / grid[:, None])], -1) * w[:, None]
        N = np.einsum("pti,ptj->pij", A, A) + 1e-9 * np.eye(3); b = np.einsum("pti,t->pi", A, y * w); s = np.linalg.solve(N, b[..., None])[..., 0]
        c += ((y * w - np.einsum("pti,pi->pt", A, s)) ** 2).sum(1); sols.append((s, N))
    return c, sols
def nullchi(lcs, jit):
    c = 0
    for l in lcs:
        y = np.log(l.f); w = 1 / ((l.e / l.f) ** 2 + jit ** 2); c += (w * (y - (w * y).sum() / w.sum()) ** 2).sum()
    return c
lines, rows, plots = [], [], {}
for name, (ra, dec, key) in T.items():
    F = pd.read_csv(LK / f"field_neowiser_p1bs_psd_{name}_r4am.csv.gz", low_memory=False)
    F = F[(F.qual_frame > 0) & F.allwise_cntr.notna()].copy(); F["vis"] = visits(F.mjd)
    me = pd.read_csv(LK / f"irsa_neowiser_p1bs_psd_{name}.csv"); me = me[me.qual_frame > 0].copy()
    cen = F.groupby("vis").mjd.mean(); me["vis"] = [int(cen.index[np.argmin(abs(cen.values - m))]) for m in me.mjd]
    aw = pd.read_csv(LK / f"irsa_allwise_p3as_mep_{name}.csv")
    aw = aw.rename(columns={"w1flux_ep": "w1flux", "w1sigflux_ep": "w1sigflux", "w2flux_ep": "w2flux", "w2sigflux_ep": "w2sigflux"}); aw["vis"] = visits(aw.mjd) - 10
    for b, z in (("w1", 20.5), ("w2", 19.5)):
        if f"{b}flux" not in aw: aw[f"{b}flux"] = 10 ** (0.4 * (z - aw[f"{b}mpro_ep"])); aw[f"{b}sigflux"] = aw[f"{b}flux"] * aw[f"{b}sigmpro_ep"] * 0.921
    # instrumental flux -> fixed zero point through the profile-fit magnitudes, so AllWISE and NEOWISE share one scale
    for b, z in (("w1", 20.5), ("w2", 19.5)):
        for d, col in ((F, f"{b}mpro"), (me, f"{b}mpro"), (aw, f"{b}mpro_ep")):
            m = d[col].astype(float); zp = np.nanmedian(m + 2.5 * np.log10(d[f"{b}flux"].astype(float).where(d[f"{b}flux"] > 0)))
            d[f"{b}flux"] = d[f"{b}flux"].astype(float) * 10 ** (0.4 * (z - zp)); d[f"{b}sigflux"] = d[f"{b}sigflux"].astype(float) * 10 ** (0.4 * (z - zp))
    m0 = me.w1mpro.astype(float).median(); src = F.groupby("allwise_cntr").agg(m=("w1mpro_allwise", "first"), ra=("ra", "median"), dec=("dec", "median"), n=("mjd", "size"))
    sep = np.hypot((src.ra - ra) * np.cos(np.radians(dec)), src.dec - dec) * 3600
    ids = src[(abs(src.m - m0) < 0.6) & (src.n > 120) & (sep > 10)].index; G = {i: g for i, g in F[F.allwise_cntr.isin(ids)].groupby("allwise_cntr")}
    corr = {}
    for b in ("w1", "w2"):
        rel = pd.concat([(lambda v: v.set_index("vis").f / v.f.median())(vis(g, b)) for g in G.values()], axis=1); corr[b] = rel.median(axis=1)
    def lc(d, b, a=None):
        v = vis(d, b); k = v.vis.map(corr[b]).fillna(1); v["f"] /= k; v["e"] /= k
        return v if a is None else pd.concat([vis(a, b), v]).sort_values("mjd")
    ctl = {i: [lc(g, "w1"), lc(g, "w2")] for i, g in G.items()}
    jit = np.median([1.4826 * np.median(abs(np.log(c[0].f) - np.log(c[0].f).median())) for c in ctl.values() if len(c[0]) > 10]) * 0.6
    L = [lc(me, "w1", aw), lc(me, "w2", aw)]; chi, sols = fit(L, jit); c0 = nullchi(L, jit); k = int(np.argmin(chi)); best = P[k]
    dc = np.array([(lambda c: nullchi(c, jit) - fit(c, jit, P[::4])[0].min())(c) for c in ([x[x.f > 0] for x in c0_] for c0_ in ctl.values()) if min(len(c[0]), len(c[1])) > 10])
    # SPHEREx: channels from the raw SPIFF table, split into passes at gaps > 30 d
    S = pd.read_csv(glob.glob(str(SP / f"*{key}*raw_spiff.csv"))[0]); S = S[(S.ignored == 0) & S.psf_scipy_wv_um.between(2.4, 4.6)]
    f, e = S.psf_scipy_flux_uJy, S.psf_scipy_flux_uJy_err; S = S.assign(f=f, e=e)[(e > 0) & (S.psf_scipy_sep_as < 3 if "psf_scipy_sep_as" in S else True)]
    S["p"] = np.cumsum(np.r_[0, np.diff(np.sort(S.mjd_avg)) > 30])[np.argsort(np.argsort(S.mjd_avg.to_numpy()))]
    ps = [x for _, x in S.groupby("p")]; bins = np.arange(2.4, 4.61, 0.1); a, b_ = ps[0], ps[1]; num, den = [], []
    def binned(x):
        g = np.digitize(x.com_wv_um, bins); w = 1 / x.e ** 2; return (w * x.f).groupby(g).sum() / w.groupby(g).sum(), 1 / np.sqrt(w.groupby(g).sum())
    (fa, ea), (fb, eb) = binned(a), binned(b_); j = fa.index.intersection(fb.index); fa, fb, ea, eb = fa[j], fb[j], ea[j], eb[j]
    r = np.exp(0) ; 
    for _ in range(30): w = 1 / (eb ** 2 + r ** 2 * ea ** 2); r = (w * fa * fb).sum() / (w * fa ** 2).sum()
    er = 1 / np.sqrt((w * fa ** 2).sum()); t1, t2 = a.mjd_avg.mean(), b_.mjd_avg.mean()
    def predict(i):
        s, N = sols[0][0][i], np.linalg.inv(sols[0][1][i]); om = 2 * np.pi / P[i]; g = np.array([0, np.cos(om * (t2 - 58000)) - np.cos(om * (t1 - 58000)), np.sin(om * (t2 - 58000)) - np.sin(om * (t1 - 58000))])
        return g @ s, np.sqrt(g @ N @ g)
    loc = [i for i in range(1, len(P) - 1) if chi[i] < chi[i - 1] and chi[i] < chi[i + 1]]; loc = sorted(loc, key=lambda i: chi[i])[:7]
    lines.append(f"## {name}: W1 visits {len(L[0])}, MJD {L[0].mjd.min():.0f}-{L[0].mjd.max():.0f}; jitter {jit:.3f}; null chi2 {c0:.0f}; controls {len(dc)}: max delta-chi2 {dc.max():.0f}, 95% {np.percentile(dc,95):.0f}; object {c0-chi[k]:.0f}")
    lines.append(f"   SPHEREx passes MJD {t1:.0f}, {t2:.0f} ({len(ps)} passes, {len(j)} bins): measured flux ratio {r:.3f} +- {er:.3f} ({100*(r-1):+.0f}%)")
    for i in loc:
        # scan predictions over the 1-sigma period range as well
        near = np.where((abs(1 / P - 1 / P[i]) < 1 / 5300 / 2) & (chi < chi[i] + max(1, chi[k] / (2 * len(L[0]) - 7))))[0]; pr = [predict(q)[0] for q in near]
        p, s = predict(i); s = np.hypot(s, np.std(pr)); s = np.hypot(s, 0.05); z = (np.log(r) - p) / np.hypot(s, er / r)
        lines.append(f"   P={P[i]:6.1f} d  chi2={chi[i]:6.1f} (+{chi[i]-chi[k]:5.1f})  W1 semi-amp {np.hypot(*sols[0][0][i][1:]):.2f}  predicted {100*(np.exp(p)-1):+5.0f}% (sd {100*s:.0f}%)  pull {z:+.1f}")
        rows.append(dict(name=name, P=P[i], chi2=chi[i], dchi2=chi[i] - chi[k], pred_ln=p, pred_sd=s, meas_ln=np.log(r), meas_sd=er / r, pull=z, ctl_max=dc.max(), obj=c0 - chi[k]))
    plots[name] = (L, chi, best, sols[0][0][k], (t1, t2, r))
txt = "\n".join(lines); (R / "trio_periods.txt").write_text(txt + "\n"); print(txt); pd.DataFrame(rows).to_csv(R / "trio_periods.csv", index=False)
fig, ax = plt.subplots(3, 2, figsize=(13, 8), width_ratios=[2.3, 1])
for i, (n, (L, chi, b, s, (t1, t2, r))) in enumerate(plots.items()):
    x = np.linspace(55100, 61200, 2000); y = np.exp(s[0] + s[1] * np.cos(2 * np.pi * (x - 58000) / b) + s[2] * np.sin(2 * np.pi * (x - 58000) / b))
    ax[i, 0].plot(x, y, c="#94a3b8", lw=1); ax[i, 0].errorbar(L[0].mjd, L[0].f, L[0].e, fmt="o", ms=4, c="#1d4ed8"); ym = [np.interp(q, x, y) for q in (t1, t2)]
    k = np.sqrt(ym[0] * ym[1] / r); ax[i, 0].plot([t1, t2], [k, k * r], "s", c="#ea580c"); ax[i, 0].set_ylabel(f"{n}\nW1 flux"); ax[i, 1].plot(P, chi, lw=.6, c="k"); ax[i, 1].axvline(b, c="#ea580c", lw=.7); ax[i, 1].set_ylabel("chi2")
ax[0, 0].set_title("WISE visits (blue) and WISE-only sinusoid; orange: SPHEREx change, not fitted", fontsize=9); ax[2, 0].set_xlabel("MJD"); ax[2, 1].set_xlabel("period (d)"); fig.tight_layout(); fig.savefig(R / "fig_trio_periods.png", dpi=100)
