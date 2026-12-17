#!/usr/bin/env python3
"""Audit of the albireo analysis of TYC 7182-1579-1's Gaia DR4 RVS epoch spectra (offline; numpy; seconds).

    python3 -I audit.py            print every number quoted in the follow-up
    python3 -I audit.py --figure   also draw audit.png (needs matplotlib)

Reads the tables written by rebuild.py (which needs the Gaia archive and albireo).
D is albireo's faint-companion statistic, 2 [ln p(y | extra light at K2) - ln p(y | giant alone)],
with the extra light's spectrum marginalised (no template). lnL values are those log marginal likelihoods.
"""
import csv
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TARGET = "5422232525706184192"
G = 6.674e-8


def rows(name):
    with open(HERE / name) as f:
        return list(csv.DictReader(f))


def fl(x):
    return float(x) if x not in ("", None) else float("nan")


def section(t):
    print("\n" + "=" * 100 + "\n" + t + "\n" + "=" * 100)


# 0 ------------------------------------------------------------------------------------------------
section("0  Values quoted from the second-star-in-the-spectra follow-up (its results.json) and assumptions of the scan")
other = HERE.parent / "second-star-in-the-spectra" / "results.json"
if other.exists():
    import json
    o = json.loads(other.read_text())
    print(f"its giant K1 {o['giant_speed_adopted'][0]} +/- {o['giant_speed_adopted'][1]}; second-star K2 {o['second_star_resampled']['K2_mean']} +/- {o['second_star_resampled']['K2_sd']} (resampled visits)")
    m = o["masses_95pc"]["everything"]
    print(f"its masses (95%): giant {m['giant'][0]}-{m['giant'][2]}, companion {m['companion'][0]}-{m['companion'][2]} Msun")
    for sid in ("844176650958726144", "486148348965519360", "1272856855736663040", "5345306191114022272"):
        x = o["second_star"][sid]["all visits"]
        print(f"its scan of control {sid}: {x['sigma']} sigma at K2 {x['K2']}")
else:
    print("(second-star-in-the-spectra/results.json not found next to this folder)")
print("scan assumptions: light fractions 0.89 (giant) / 0.11 (extra light); independent pixels, published errors; "
      "albireo's lag-one noise correlation of DR4 RVS epoch spectra (gaia_dr4.NOISE_CORRELATION) = 0.24, not used by the scan")

# 1 ------------------------------------------------------------------------------------------------
section("1  Orbits fitted to the DR4 epoch velocities (circular; albireo's conjunction convention)")
stars = {r["source_id"]: r for r in rows("stars.csv")}
for sid, r in stars.items():
    print(f"{sid:>20s} {r['role']:8s} G {fl(r['phot_g_mean_mag']):6.2f}  vbroad {fl(r['vbroad']):5.1f}  RVS template {r['rv_template_teff']}/{r['rv_template_logg']}  "
          f"transits {r['n_transits']:>3s}  S/N/pixel {fl(r['median_snr_per_pixel']):5.1f}  P {fl(r['P_days']):8.3f} d  K1 {fl(r['K1_kms']):6.2f}  "
          f"gamma {fl(r['gamma_kms']):+7.2f}  rms {fl(r['rv_rms_kms']):.2f} km/s  (NSS K1 {fl(r['nss_K1']):.2f})")

# 2 ------------------------------------------------------------------------------------------------
section("2  albireo faint-companion scan at each star's DR4-velocity K1 (K2 = 2-150 km/s)")
sc = defaultdict(list)
for r in rows("scan_controls.csv"):
    sc[r["source_id"]].append((fl(r["K2"]), fl(r["D"])))
scan_summary = {}
for sid, v in sc.items():
    a = np.array(v)
    j = int(a[:, 1].argmax())
    scan_summary[sid] = (a[j, 0], a[j, 1], a[0, 1])
    print(f"{sid:>20s} {'target ' if sid == TARGET else 'control'}  peak D {a[j, 1]:8.1f} at K2 {a[j, 0]:5.1f}   D at K2 = 2 (still): {a[0, 1]:8.1f}")
neg = [s for s, x in scan_summary.items() if s != TARGET and x[1] < 0]
print(f"controls with D < 0 at every K2 (no extra light): {len(neg)} of {len(scan_summary) - 1}: {neg}")

# 3 ------------------------------------------------------------------------------------------------
section("3  Target: scan over a grid of the giant's K1 (moving extra light vs still extra light vs giant alone)")
kg = defaultdict(list)
L0 = {}
for r in rows("scan_k1_grid.csv"):
    kg[fl(r["K1"])].append((fl(r["K2"]), fl(r["lnL"])))
    L0[fl(r["K1"])] = fl(r["lnL_no_extra_light"])
K1s = np.array(sorted(kg))
K2s = np.array([x[0] for x in kg[K1s[0]]])
LL = np.array([[x[1] for x in kg[k]] for k in K1s])
L0a = np.array([L0[k] for k in K1s])
for k, l, l0 in zip(K1s, LL, L0a):
    print(f"K1 {k:6.2f}: lnL(giant alone) {l0:11.1f}   moving: max lnL {l.max():11.1f} at K2 {K2s[l.argmax()]:5.1f}   still (K2 = 2): {l[0]:11.1f}   "
          f"D peak {2 * (l.max() - l0):6.1f}  D(K2=2) {2 * (l[0] - l0):6.1f}")
i0, im, is_ = L0a.argmax(), LL.max(1).argmax(), LL[:, 0].argmax()
Lm, Ls, Lg = LL.max(), LL[:, 0].max(), L0a.max()
print(f"best K1: giant alone {K1s[i0]:.2f} | giant + moving extra light {K1s[im]:.2f} (K2 {K2s[LL[im].argmax()]:.0f}) | giant + still extra light {K1s[is_]:.2f}")
print(f"profile D (each model at its own best K1): moving {2 * (Lm - Lg):.1f}, still {2 * (Ls - Lg):.1f}; moving - still: D {2 * (Lm - Ls):.1f}, ln L {Lm - Ls:.1f}")
prof = LL.max(0)                                  # K1 profiled at each K2
ok = prof >= prof.max() - 2
print(f"K2 with K1 profiled: best {K2s[prof.argmax()]:.0f} km/s; ln L within 2 of the best: {K2s[ok].min():.0f}-{K2s[ok].max():.0f} km/s")
dr4 = fl(stars[TARGET]["K1_kms"])
print(f"K2 peak against fixed K1: " + ", ".join(f"{k:.2f}->{K2s[l.argmax()]:.0f}" for k, l in zip(K1s, LL)) + f"  (DR4-velocity K1 = {dr4:.2f})")

# 4 ------------------------------------------------------------------------------------------------
section("4  Calibration: albireo injection-recovery on resimulated target data (K1 fixed at the DR4 value)")
cal = rows("calibration.csv")
null = np.array([fl(r["D_peak"]) for r in cal if r["kind"] == "null"])
inj = defaultdict(list)
for r in cal:
    if r["kind"] == "injected":
        inj[fl(r["light_injected"])].append(fl(r["D_peak"]))
print(f"{len(null)} companion-free trials: peak D max {null.max():.1f}, median {np.median(null):.1f}")
for l, d in sorted(inj.items()):
    print(f"  injected light {l:.2f} at K2 = 22 (giant's own line pattern): median peak D {np.median(d):7.1f} ({len(d)} trials)")
i64 = int(np.argmin(np.abs(K1s - dr4)))
Dobs = 2 * (LL[i64].max() - L0a[i64])
print(f"observed peak D at K1 = {K1s[i64]:.2f} (same K2 grid as the calibration): {Dobs:.1f}, i.e. {Dobs - null.max():.0f} above the highest null trial")
ls = sorted(inj)
med = [np.median(inj[l]) for l in ls]
print(f"light at which the median injected D equals the observed D (linear interpolation): {np.interp(Dobs, med, ls):.3f}")

# 5 ------------------------------------------------------------------------------------------------
section("5  Moving or still? Same K1-profiled test on a control giant at S/N 17 with injected sources")
ip = defaultdict(lambda: defaultdict(list))
ip0 = defaultdict(dict)
for r in rows("inject_profile.csv"):
    ip[r["case"]][fl(r["K1"])].append((fl(r["K2"]), fl(r["lnL"])))
    ip0[r["case"]][fl(r["K1"])] = fl(r["lnL_no_extra_light"])
mvs = {"target (real data)": (Lm - Ls, K2s[prof.argmax()], 2 * (Lm - Lg))}
for case, d in ip.items():
    k1 = np.array(sorted(d))
    a = np.array([[x[1] for x in d[k]] for k in k1])
    k2 = np.array([x[0] for x in d[k1[0]]])
    g0 = max(ip0[case].values())
    mvs[case] = (a.max() - a[:, 0].max(), k2[a.max(0).argmax()], 2 * (a.max() - g0))
    print(f"{case:55s}: moving - still ln L {a.max() - a[:, 0].max():5.1f}; best K2 {k2[a.max(0).argmax()]:4.0f}; profile D {2 * (a.max() - g0):7.1f}; "
          f"best K1 {k1[a.max(1).argmax()]:.2f} (giant-alone best K1 {max(ip0[case], key=ip0[case].get):.2f})")
print(f"target: moving - still ln L {Lm - Ls:.1f}, best K2 {K2s[prof.argmax()]:.0f}")

# 6 ------------------------------------------------------------------------------------------------
section("6  Target, halves of the data (K1 fixed at 65.25 km/s)")
sub = rows("subsets.csv")
for r in sub:
    v = "" if r["v_extra_light"] == "" else f"  extra light at {fl(r['v_extra_light']):+5.1f} +/- {fl(r['v_extra_light_err']):.1f}, giant at {fl(r['v_giant']):+5.1f} km/s"
    print(f"{r['subset']:20s} n {r['n_transits']:>3s}  K2 peak {fl(r['K2_peak']):5.1f}  D {fl(r['D_peak']):7.1f}  D(K2=2) {fl(r['D_at_K2_2']):7.1f}  "
          f"(moving - still D {fl(r['D_peak']) - fl(r['D_at_K2_2']):5.1f}){v}")
halves = [r for r in sub if r["subset"] in ("FoV1", "FoV2", "first half", "second half", "even", "odd")]
off = np.array([fl(r["v_extra_light"]) - fl(r["v_giant"]) for r in halves])
pairs = off.reshape(3, 2)
print(f"extra light minus giant, six halves: {off.round(1).tolist()}; pair means {pairs.mean(1).round(2).tolist()}; "
      f"error of the full-data offset from the pair differences: {np.sqrt(np.mean((np.diff(pairs, axis=1)[:, 0] / 2) ** 2)):.1f} km/s")

# 7 ------------------------------------------------------------------------------------------------
section("7  The recovered extra-light spectrum against BOSZ templates (LSF-convolved, 847-869 nm)")
tm = rows("template_match.csv")
for r in tm:
    print(f"{r['spectrum']:46s} {int(fl(r['teff'])):6d} {fl(r['logg']):4.1f} {fl(r['mh']):+5.1f}  chi2 {fl(r['chi2']):7.1f} (no lines {fl(r['chi2_no_lines']):7.1f})  "
          f"v {fl(r['v_kms']):+6.1f} +/- {fl(r['v_err_kms']):.1f}  light {fl(r['light']):.3f}  vsini {int(fl(r['vsini']))}")
mov = [r for r in tm if r["spectrum"] == "moving, K1 65.25"]
cool = [fl(r["chi2"]) for r in mov if fl(r["teff"]) <= 6500]
for t in (7000, 8000, 9000, 10000):
    c = [fl(r["chi2"]) for r in mov if int(fl(r["teff"])) == t][0]
    print(f"  {t} K: chi2 worse than the best cool template (<= 6500 K) by {c - min(cool):.0f}")
print(f"  cool templates (<= 6500 K) span chi2 {min(cool):.0f}-{max(cool):.0f}; implied light {min(fl(r['light']) for r in mov if fl(r['teff']) <= 6500):.3f}-"
      f"{max(fl(r['light']) for r in mov if fl(r['teff']) <= 6500):.3f}")
for name in ("moving, K1 65.25", "still, K1 65.5", "DR4-velocity K1 64.25"):
    vx = [fl(r["v_kms"]) for r in tm if r["spectrum"] == name and int(fl(r["teff"])) == 5750 and fl(r["logg"]) == 3.5][0]
    ex = [fl(r["v_err_kms"]) for r in tm if r["spectrum"] == name and int(fl(r["teff"])) == 5750 and fl(r["logg"]) == 3.5][0]
    vg = [fl(r["v_kms"]) for r in tm if r["spectrum"] == name + " (giant)"][0]
    print(f"{name:24s}: extra light's lines at {vx:+.1f} +/- {ex:.1f} km/s, giant's at {vg:+.1f}: offset {vx - vg:+.1f} km/s")
c2 = [r for r in tm if r["spectrum"].startswith("control")]
print(f"control SB2 {c2[0]['spectrum']}: extra light at {fl(c2[0]['v_kms']):+.1f}, giant at {fl(c2[1]['v_kms']):+.1f}: offset {fl(c2[0]['v_kms']) - fl(c2[1]['v_kms']):+.1f}; "
      f"DR4-velocity gamma {fl(stars[c2[0]['spectrum'].split()[1]]['gamma_kms']):+.2f}")

# 8 ------------------------------------------------------------------------------------------------
section("8  Fake companions (8% of the light, BOSZ 5750 K, v sin i 20) added to controls 450207237998808064 and 844176650958726144")
injr = rows("injections.csv")
for r in injr:
    o = "" if r["offset_recovered"] == "" else f"  offset {fl(r['offset_recovered']):+5.1f} (true {fl(r['offset_true']):+.0f})  Ca II ratios {fl(r['r8500_8544']):.2f}, {fl(r['r8664_8544']):.2f}"
    print(f"{r['source_id']:>20s} {r['case']:62s} S/N {fl(r['snr']):4.1f}  K2 peak {fl(r['K2_peak']):5.1f}  D {fl(r['D_peak']):7.1f}  D(K2=2) {fl(r['D_at_K2_2']):7.1f}{o}")
tgt_mask = [r for r in sub if r["subset"].startswith("Ca II")][0]
print(f"target with Ca II masked: D peak {fl(tgt_mask['D_peak']):.1f}")

# 9 ------------------------------------------------------------------------------------------------
section("9  Ca II triplet line ratios (8500/8544, 8664/8544), same Gaussian fit for every spectrum")
cr = rows("cat_ratios.csv")
for r in cr:
    e1 = "" if r["err_r8500"] == "" else f" +/- {fl(r['err_r8500']):.2f}"
    e3 = "" if r["err_r8664"] == "" else f" +/- {fl(r['err_r8664']):.2f}"
    print(f"{r['case']:52s} {fl(r['r8500_8544']):.2f}{e1:9s}  {fl(r['r8664_8544']):.2f}{e3}")
for r in injr:
    if r["r8500_8544"] != "":
        print(f"{'injected 5750 K star: ' + r['case']:52s} {fl(r['r8500_8544']):.2f}           {fl(r['r8664_8544']):.2f}")
gf = {8500: -1.318, 8544: -0.362, 8664: -0.622}            # NIST log gf
print(f"optically thin Ca II gas (gf): {10 ** (gf[8500] - gf[8544]):.2f}, {10 ** (gf[8664] - gf[8544]):.2f}; saturated: 1, 1")
t = [r for r in cr if r["case"].startswith("target extra light, moving")][0]
st = [r for r in cr if r["case"].startswith("BOSZ")]
ir = [r for r in injr if r["r8664_8544"] != ""]
comp = [fl(r["r8664_8544"]) for r in st] + [fl(r["r8664_8544"]) for r in ir] + [fl(r["r8664_8544"]) for r in cr if r["case"].startswith("control")]
print(f"8664/8544: target {fl(t['r8664_8544']):.2f} +/- {fl(t['err_r8664']):.2f} vs {min(comp):.2f}-{max(comp):.2f} for templates, injected stars and the control SB2's companion "
      f"({(min(comp) - fl(t['r8664_8544'])) / fl(t['err_r8664']):.1f} sigma below the lowest)")

# 10 -----------------------------------------------------------------------------------------------
section("10  Masses from the spectra alone (K1, K2 at the K1-profiled optimum), circular orbit")
P = fl(stars[TARGET]["P_days"])
K1b = K1s[im]
for K2 in (K2s[ok].min(), K2s[prof.argmax()], K2s[ok].max()):
    f = 1.0361e-7 * P
    m2 = f * K1b * (K1b + K2) ** 2
    m1 = f * K2 * (K1b + K2) ** 2
    s3 = math.sin(math.radians(66.6)) ** 3
    print(f"K1 {K1b:.2f}, K2 {K2:4.0f}: q = M1/M2 = {K2 / K1b:.3f};  M1 sin^3 i {m1:.2f}, M2 sin^3 i {m2:.2f} Msun;  at the parent's i = 66.6 deg: M1 {m1 / s3:.2f}, M2 {m2 / s3:.2f}")
print(f"f(M) from K1 = {K1b:.2f}: {1.0361e-7 * P * K1b ** 3:.3f} Msun (from the DR4-velocity K1 {dr4:.2f}: {1.0361e-7 * P * dr4 ** 3:.3f})")
print(f"shift of the companion's lines between opposite quadratures, 2 K2: {2 * K2s[ok].min():.0f}-{2 * K2s[ok].max():.0f} km/s")

# 11 -----------------------------------------------------------------------------------------------
section("11  Points of the page's plot: 2 ln L relative to the best giant-alone fit, against K1")
for k, l in zip(K1s, LL):
    if k >= 63.5:
        print(f"K1 {k:6.2f}: moving {2 * (l.max() - Lg):7.1f}   still {2 * (l[0] - Lg):7.1f}")

# figure -------------------------------------------------------------------------------------------
if "--figure" in sys.argv:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8, "legend.fontsize": 6.5, "xtick.labelsize": 7, "ytick.labelsize": 7,
                         "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "savefig.dpi": 200})
    fig, ax = plt.subplots(2, 3, figsize=(7.2, 4.6), constrained_layout=True)
    A = ax.ravel()

    def letter(a, s):
        a.text(-0.16, 1.04, s, transform=a.transAxes, fontweight="bold", fontsize=9, va="bottom")

    # a: D(K2) at a few K1
    cm = plt.get_cmap("viridis")
    show = [63.5, 64.25, 65.25, 66.0, 67.5]
    for j, k in enumerate(show):
        i = list(K1s).index(k)
        A[0].plot(K2s, 2 * (LL[i] - Lg), color=cm(j / (len(show) - 1)), lw=1.1, label=f"{k:g}")
    A[0].axhline(0, color="0.6", lw=0.6)
    A[0].set_xlabel("K2 of the extra light (km/s)")
    A[0].set_ylabel("2 ln L relative to giant alone")
    A[0].set_xlim(0, 80)
    A[0].set_ylim(-120, 430)
    A[0].legend(ncol=3, loc="upper right", title="giant's K1 (km/s)", title_fontsize=6.5, columnspacing=0.8, handlelength=1.4)
    letter(A[0], "a")
    # b: profile over K1
    A[1].plot(K1s, 2 * (L0a - Lg), "o-", color="0.4", ms=3, lw=1, label="giant alone")
    A[1].plot(K1s, 2 * (LL.max(1) - Lg), "o-", color="#c0392b", ms=3, lw=1, label="+ extra light, moving (best K2)")
    A[1].plot(K1s, 2 * (LL[:, 0] - Lg), "s--", color="#2471a3", ms=3, lw=1, label="+ extra light, still (K2 = 2)")
    A[1].set_xlabel("giant's K1 (km/s)")
    A[1].set_ylabel("2 ln L relative to giant alone (best)")
    A[1].set_ylim(-150, 430)
    A[1].legend(loc="upper left")
    letter(A[1], "b")
    # c: moving - still calibration
    labs = list(mvs)
    vals = [mvs[k][0] for k in labs]
    short = {"target (real data)": "TYC 7182-1579-1", "8% star moving at K2 16, S/N 17": "control + star\nmoving, K2 16",
             "8% star standing still 6 km/s blue of gamma, S/N 17": "control + star\nstanding still", "no injection, S/N 17": "control,\nnothing added"}
    cols = ["#c0392b", "#7f8c8d", "#7f8c8d", "#7f8c8d"]
    A[2].barh(range(len(labs)), vals, color=cols, height=0.6)
    A[2].set_yticks(range(len(labs)))
    A[2].set_yticklabels([short.get(k, k) for k in labs])
    A[2].invert_yaxis()
    A[2].axvline(0, color="0.3", lw=0.6)
    A[2].set_xlabel("ln L(moving) − ln L(still)")
    A[2].text(0.98, 0.04, "giant's K1 fitted in each case", transform=A[2].transAxes, ha="right", fontsize=6, color="0.3")
    letter(A[2], "c")
    # d: extra-light spectrum
    sp = [r for r in rows("extra_light_spectra.csv") if r["solution"] == "moving, K1 65.25"]
    lam = np.array([fl(r["wavelength_vacuum_A"]) for r in sp])
    y = np.array([fl(r["extra_light_deviation"]) for r in sp]) * 0.11
    e = np.array([fl(r["extra_light_std"]) for r in sp]) * 0.11
    dv = np.log(lam[1] / lam[0]) * 299792.458
    h = int(np.ceil(4 * 11.598 / dv))
    k = np.exp(-0.5 * (np.arange(-h, h + 1) * dv / 11.598) ** 2)
    k /= k.sum()
    ys = np.convolve(y, k, mode="same")
    es = np.sqrt(np.convolve(e ** 2, k ** 2, mode="same"))
    m = (lam > 8470) & (lam < 8690)
    A[3].fill_between(lam[m] / 10, 100 * (ys - es)[m], 100 * (ys + es)[m], color="#f5b7b1", lw=0)
    A[3].plot(lam[m] / 10, 100 * ys[m], color="#c0392b", lw=0.9, label="extra light (albireo, K2 = 16)")
    for c in (8500.36, 8544.44, 8664.52):
        A[3].axvline(c / 10, color="0.75", lw=0.5, ls=":")
    for c in (8467.25, 8598.39):
        A[3].plot([c / 10 * 1.000274], [1.6], marker="v", color="#2471a3", ms=3.5)
    A[3].set_xlabel("vacuum wavelength (nm)")
    A[3].set_ylabel("depth x light (% of total flux)")
    A[3].set_ylim(-6.5, 2.5)
    letter(A[3], "d")
    # e: Ca II ratio plane
    def pt(a, r1, r3, **kw):
        a.plot(r1, r3, **kw)
    for r in st:
        pt(A[4], fl(r["r8500_8544"]), fl(r["r8664_8544"]), marker="o", color="0.45", ms=4, ls="")
    for r in ir:
        pt(A[4], fl(r["r8500_8544"]), fl(r["r8664_8544"]), marker="^", color="#7f8c8d", mfc="none", ms=5, ls="")
    cs = [r for r in cr if r["case"].startswith("control")][0]
    pt(A[4], fl(cs["r8500_8544"]), fl(cs["r8664_8544"]), marker="D", color="#117a65", ms=4, ls="")
    tt = [r for r in cr if r["case"].startswith("target")]
    for r in tt:
        A[4].errorbar(fl(r["r8500_8544"]), fl(r["r8664_8544"]), xerr=fl(r["err_r8500"]), yerr=fl(r["err_r8664"]), fmt="o", color="#c0392b", ms=4, lw=0.8)
    A[4].plot([10 ** (gf[8500] - gf[8544])], [10 ** (gf[8664] - gf[8544])], marker="*", color="#2471a3", ms=8, ls="")
    A[4].plot([1], [1], marker="*", color="#2471a3", mfc="none", ms=8, ls="")
    A[4].annotate("thin gas", (0.11, 0.55), (0.15, 0.6), fontsize=6, color="#2471a3")
    A[4].annotate("saturated", (1, 1), (0.8, 1.03), fontsize=6, color="#2471a3")
    A[4].text(0.40, 0.655, "TYC 7182-1579-1\n(3 solutions)", fontsize=6, color="#c0392b")
    A[4].annotate("BOSZ templates", (0.53, 0.885), (0.10, 0.76), fontsize=6, color="0.35", arrowprops=dict(arrowstyle="-", color="0.6", lw=0.6))
    A[4].text(0.80, 0.84, "injected\nstars", fontsize=6, color="#7f8c8d")
    A[4].annotate("control SB2's\ncompanion", (0.505, 0.905), (0.13, 0.95), fontsize=6, color="#117a65", arrowprops=dict(arrowstyle="-", color="#117a65", lw=0.6))
    A[4].set_xlabel("Ca II 8500 / 8544")
    A[4].set_ylabel("Ca II 8664 / 8544")
    A[4].set_xlim(0.05, 1.08)
    A[4].set_ylim(0.5, 1.08)
    letter(A[4], "e")
    # f: controls
    for sid, v in sc.items():
        a = np.array(v)
        if sid == TARGET:
            A[5].plot(a[:, 0], a[:, 1], color="#c0392b", lw=1.3, label="TYC 7182-1579-1")
        else:
            A[5].plot(a[:, 0], a[:, 1], color="0.55", lw=0.8)
    A[5].set_yscale("symlog", linthresh=100)
    A[5].axhline(0, color="0.3", lw=0.6)
    A[5].set_xlabel("K2 of the extra light (km/s)")
    A[5].set_ylabel("D at the DR4-velocity K1")
    A[5].plot([], [], color="0.55", lw=0.8, label="six control giants")
    A[5].legend(loc="lower right", bbox_to_anchor=(1.0, 0.99), ncol=2, columnspacing=0.8, handlelength=1.4, borderaxespad=0.1)
    letter(A[5], "f")
    fig.savefig(HERE / "audit.png")
    print("\nwrote audit.png")
