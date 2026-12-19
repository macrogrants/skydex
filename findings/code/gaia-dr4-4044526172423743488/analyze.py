"""Reproduces every number and the figure in the write-up from the data files in this folder."""
import json, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from orbitfit import *
from bootstrap import prep, pgram, PG
SIG = dict(P=0.04178033, a0=0.01705257); PLX = 0.7905810982883287; PREC = 365.25 / 5.8
INK, MUTED, GRID, BLUE, ORANGE, GREY = "#191919", "#666666", "#e7e7e7", "#257de0", "#d9622b", "#9c9c9c"
LIM = {k: (c - 3.5 * s, c + 3.5 * s) for k, c, s in (("P", P0, SIG["P"]), ("a0", A0, SIG["a0"]))}
rd = lambda n: pd.read_csv(HERE / f"{n}.csv")
T = transit_bin(load("nss")); V, B, RES = fitorb(T); R1 = lsq(single(T), T)[1]
GRIDCHI = pgram(prep(T), T[:, 3] / T[:, 4], np.ones(len(T)))
R = rvs(); RT, RV, RS = R.obs_time_rv.values - 2739.375, R.radial_velocity.values, R.radial_velocity_error.values
K1 = 29.7847 * (A0 / PLX) / (P0 / 365.25) * np.sin(np.radians(INC)) / np.sqrt(1 - E0**2)
def shape(t):
    E = kep(t, P0, T0, E0); nu = 2 * np.arctan2(np.sqrt(1 + E0) * np.sin(E / 2), np.sqrt(1 - E0) * np.cos(E / 2)); w = np.radians(OM)
    return K1 * (np.cos(nu + w) + E0 * np.cos(w))
def circ_fit(P): X = np.c_[single(T), orb(T, (P, 0, 0))]; b, r = lsq(X, T); return r @ r, b
def best_circ(lo, hi): f = 1 / np.linspace(1 / hi, 1 / lo, 800); P = f[int(np.argmin([circ_fit(q)[0] for q in f]))]; return P, *circ_fit(P)
def rv_curve_circ(P, b, t):
    """Line-of-sight velocity of the photocentre for a circular Thiele-Innes fit (overall sign is ambiguous)."""
    x = np.linspace(0, P, 2000); M = b[-4:].reshape(2, 2); S = 2 * np.pi / P  # projected xy; z from |r| = a0
    sv = np.linalg.svd(M, full_matrices=True); a = sv[1][0]; si = np.sqrt(1 - (sv[1][1] / a)**2); u = sv[0][:, 1]  # minor-axis combination in (cos, sin)
    ph = S * t; z_rate = -u[0] * np.sin(ph) + u[1] * np.cos(ph); return 29.7847 * (a / b[4]) / (P / 365.25) * si * z_rate
def alias():
    o = {}
    for k, lo, hi in (("near_63", 60, 66), ("near_181", 170, 200)):
        P, c, b = best_circ(lo, hi); a, i, f = elems(b, (P, 0, 0)); m = RV > -150; z = rv_curve_circ(P, b, RT)
        bestv = min((fitorb(T, (P, ph * P, e), span=.06) for e in (.1, .4, .7) for ph in (0, .25, .5, .75)), key=lambda q: q[2] @ q[2]); v, bb, r = bestv; n = len(T)
        o[k] = dict(circ_P=P, circ_chi2=c, circ_BIC=c + 10 * np.log(n), circ_a0=a, circ_inc=i, circ_fM=f, circ_M2=m2(f), circ_K=np.ptp(rv_curve_circ(P, b, np.linspace(0, P, 999))) / 2,
                    circ_rv_chi2_9pts=min(flat((RV - s * z)[m], RS[m])[1] for s in (1, -1)), ecc_P=v[0], ecc_e=v[2], ecc_chi2=r @ r, ecc_BIC=r @ r + 12 * np.log(n), ecc_M2=m2(elems(bb, v)[2]))
    return o
def flat(y, s): g = (y / s**2).sum() / (1 / s**2).sum(); return g, (((y - g) / s)**2).sum()
def numbers():
    o = {}; a, i, f = elems(B, V)
    o["refit"] = dict(n_transits=len(T), n_ccd=len(load("nss")), chi2_single=R1 @ R1, chi2_orbit=RES @ RES, P=V[0], e=V[2], a0=a, inc=i, plx=B[4], fM=f)
    o["blind_best_circular_period"] = PG[GRIDCHI.argmin()]; o["gaia_precession_period"] = PREC
    o["limits_3p5sigma"] = LIM; o["two_periods"] = alias()
    for n, P in (("bootstrap_target_transits", P0), ("bootstrap_target_visits", P0), ("bootstrap_control_good", 164.13), ("bootstrap_control_bad", 107.20)):
        d = rd(n); q = lambda c: list(np.percentile(d[c], [16, 50, 84])); o[n] = dict(draws=len(d), P=q("period_d"), a0=q("a0_mas"), frac_within_1pct=np.mean(abs(d.period_d / P - 1) < .01), frac_e_gt_0p9=np.mean(d.ecc > .9))
    N = rd("null_signflip").iloc[:, 0]; imp = 1 - GRIDCHI.min() / (R1 @ R1); o["null"] = dict(target=imp, null_max=N.max(), n_as_good=int((N >= imp).sum()), n=len(N))
    for k in (4, 6, 8): X = np.c_[single(T), harm(T, range(2, k + 1))]; r = lsq(X, T)[1]; o[f"scan_angle_only_to_harmonic_{k}"] = dict(chi2=r @ r, n_par=X.shape[1])
    F = rd("field_stars"); o["field"] = dict(n=len(F), median_rms=F.rms_mas.median(), max_a0=F.a0_62p9d_mas.max(), target_rms=np.std(R1 * T[:, 4]))
    o["K1_pred"] = K1; o["rv_constant_all"] = flat(RV, RS); m = RV > -150; o["rv_constant_without_outlier"] = flat(RV[m], RS[m]); o["rv_std_without_outlier"] = RV[m].std(ddof=1)
    for e in (0, 15, 30):
        S = np.hypot(RS, e)[m]; o[f"rv_9pts_extra_err_{e}"] = dict(constant=flat(RV[m], S)[1], orbit_best_sign=min(flat((RV - s * shape(RT))[m], S)[1] for s in (1, -1)))
    H = rd("similar_hot_stars_rvs"); far = np.maximum(H.rv_max - H.rv_median, H.rv_median - H.rv_min); o["similar_stars"] = dict(n=len(H), frac_std_at_least_ours=np.mean(H.rv_std_dev >= 51.887566), frac_point_150_off=np.mean(far > 150))
    fm = (A0 / PLX)**3 / (P0 / 365.25)**2; o["m2_for_m1"] = {m: float(m2(fm, m)) for m in (.3, .5, 1, 1.93)}
    pk = 0
    for al in (3.5, 4, 4.5):
        for n in (1, 2): q = np.linspace(.1, 1.92, 400); L = n * (q / 1.93)**al; M = 1.93 + n * q; pk = max(pk, ((M * (P0 / 365.25)**2)**(1 / 3) * abs(n * q / M - L / (1 + L))).max())
    o["photocentre_au"] = dict(observed=A0 / PLX, max_from_normal_hidden_stars=pk); return o
def style(ax, t):
    ax.set_title(t, loc="left", fontsize=8.5, color=INK, weight="bold"); ax.tick_params(labelsize=7, colors=MUTED, length=2); ax.grid(color=GRID, lw=.5); ax.set_axisbelow(True)
    for k, s in ax.spines.items(): s.set_visible(k in ("left", "bottom")); s.set_color(GREY)
    ax.xaxis.label.set(size=7.5, color=MUTED); ax.yaxis.label.set(size=7.5, color=MUTED)
def panel_period(ax):
    ax.axvspan(PREC - 1, PREC + 1, color=ORANGE, alpha=.25, lw=0); ax.plot(PG, GRIDCHI, color=BLUE, lw=.8); ax.set_xscale("log"); ax.set_ylim(0, None)
    ax.set_xticks([10, 30, 63, 180, 1000], ["10", "30", "63", "180", "1000"]); ax.minorticks_off(); ax.set_xlabel("Trial period (days, log scale)"); ax.set_ylabel("χ² of circular orbit (lower = better)")
    ax.axvspan(178, 184, color=ORANGE, alpha=.25, lw=0); ax.set_ylim(0, 1300); ax.set_yticks([0, 400, 800])
    ax.text(61, 1270, "63 d: heavy \ndark companion ", fontsize=7, color=INK, va="top", ha="right"); ax.text(192, 1270, "181 d: ordinary\n~0.8 Msun star", fontsize=7, color=INK, va="top")
    style(ax, "A. Two periods fit: 63 and 181 days")
def panel_boot(ax):
    d = rd("bootstrap_target_transits"); ok = d.period_d.between(*LIM["P"]) & d.a0_mas.between(*LIM["a0"])
    ax.axhspan(*LIM["a0"], color=GREY, alpha=.18, lw=0); lo, hi = np.percentile(d.a0_mas, [16, 84])
    ax.scatter(d.period_d, d.a0_mas.clip(upper=1.0), s=9, color=BLUE, alpha=.45, lw=0); ax.set_xscale("log"); ax.set_xticks([30, 63, 180], ["30", "63", "180"]); ax.minorticks_off(); ax.set_ylim(0.1, 1.04)
    ax.set_xlim(20, 260); ax.plot([34, 34], [lo, hi], color=ORANGE, lw=3, solid_capstyle="butt"); ax.text(21, hi + .02, "middle 68%", fontsize=7, color=INK); ax.text(80, .31, "allowed (±3.5σ)", fontsize=7, color=INK, va="center")
    ax.set_xlabel("Period (days, log scale)"); ax.set_ylabel("Orbit size a₀ (mas; top row = ≥1)"); style(ax, "B. 500 bootstrap draws: orbit size is loose")
def panel_rv(ax):
    p = ((RT - T0) / P0) % 1; x = np.linspace(0, 1, 300); m = RV > -150
    for s, l in ((1, "-"), (-1, "--")): ax.plot(x, flat((RV - s * shape(RT))[m], RS[m])[0] + s * shape(T0 + x * P0), l, color=GREY, lw=1.2)
    ax.errorbar(p, RV, RS, fmt="o", ms=4.5, color=BLUE, lw=1); ax.axhline(flat(RV[m], RS[m])[0], color=ORANGE, lw=1.2)
    ax.annotate("outlier", (p[~m][0], RV[~m][0]), (p[~m][0] + .05, RV[~m][0]), fontsize=7, color=INK, va="center")
    for c, l, t in ((GREY, "-", "predicted (either orientation)"), (ORANGE, "-", "constant velocity")): ax.plot([], [], l, color=c, lw=1.2, label=t)
    ax.set_ylim(-225, 75); ax.legend(fontsize=6.5, frameon=False, loc="upper center", ncol=2, labelcolor=INK, columnspacing=1, handlelength=1.4); ax.set_xlabel("Phase at 62.924 d"); ax.set_ylabel("Gaia velocity (km/s)"); style(ax, "C. Velocities don't follow the 63-day orbit")
if __name__ == "__main__":
    o = json.loads(json.dumps(numbers(), default=float), parse_float=lambda x: round(float(x), 4)); (HERE / "results.json").write_text(json.dumps(o, indent=1), encoding="utf-8"); print(json.dumps(o))
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.9)); [f(a) for f, a in zip((panel_period, panel_boot, panel_rv), ax)]; fig.tight_layout(w_pad=2)
    out = HERE.parents[1] / "assets" / HERE.name; out = out if out.exists() else HERE; fig.savefig(out / "figure.png", dpi=130)
    from PIL import Image
    Image.open(out / "figure.png").convert("RGB").save(out / "figure.webp", "WEBP", quality=88, method=6); (out / "figure.png").unlink(); print((out / "figure.webp").stat().st_size)
