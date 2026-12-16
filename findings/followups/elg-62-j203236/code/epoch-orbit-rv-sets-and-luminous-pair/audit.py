#!/usr/bin/env python3
"""ELG-62 (TYC 2697-828-1): Gaia DR4 epoch astrometry, two RV extractions and pre-Gaia positions

Independent audit of the Skydex finding elg-62-j203236 (Gaia DR4 2056931379332889728): the Gaia DR4 epoch
astrometry, Gaia DR4 epoch radial velocities and albireo velocities measured from the same RVS
epoch spectra, fitted jointly with pre-Gaia catalogue positions. Prints every number quoted in the
follow-up. numpy + scipy (matplotlib only for --figure). Run time: a few minutes.

    python3 -I findings/followups/elg-62-j203236/code/epoch-orbit-rv-sets-and-luminous-pair/audit.py [--figure out.png]

Inputs in this folder (rebuild.py remakes them from the Gaia archive):
  catalog.csv       Gaia DR4 / DR3 archive values used, as published
  transits.csv      per-transit along-scan astrometry from DR4 EPOCH_ASTROMETRY (AF CCDs used by AGIS,
                    inverse-variance means; s_agis adds agis_source_excess_noise per CCD)
  rv_epochs.csv     DR4 EPOCH_PARAMETERS_RVS_SINGLE velocities and albireo velocities per transit
  anchors_raw.csv   pre-Gaia catalogue rows (copies hosted by the Gaia archive)
"""
import argparse
import csv
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import orbitfit as of  # noqa: E402

CFG = {
    "name": "ELG-62 (TYC 2697-828-1)",
    "sid": 2056931379332889728,
    "ra": 308.15328592,
    "dec": 36.28559164,
    "P_ref_yr": 12,
    "P_min_yr": 6,
    "P_sens_max_yr": 20,
    "variants": [
        [
            "all anchors",
            None
        ],
        [
            "no UCAC4",
            "UCAC4"
        ],
        [
            "no URAT1",
            "URAT1"
        ],
        [
            "no Tycho-2",
            "Tycho-2"
        ],
        [
            "floors x2",
            "floors x2"
        ]
    ],
    "P_starts_yr": [
        7,
        9,
        12,
        18
    ],
    "M2_grid": [
        1.0,
        1.2,
        1.4,
        1.6,
        1.8,
        2.0,
        2.3,
        2.6,
        3.0,
        3.5,
        4.0
    ],
    "also_spec_mass": False,
    "page_M2": 3.08,
    "rv_legend_loc": "lower left",
    "anchors": [
        "Tycho-2"
    ],
    "page_pair_light": 0.188,
    "albireo_node": [
        6500.0,
        4.0,
        0.0
    ]
}
MAS = 3.6e6


def read(name):
    with open(os.path.join(HERE, name), newline="") as fh:
        rows = list(csv.DictReader(fh))
    return rows


def col(rows, k, typ=float):
    out = []
    for r in rows:
        v = r[k]
        out.append(np.nan if (typ is float and v in ("", "nan", "NaN")) else typ(v))
    return np.array(out)


def yr2t(y):
    return (y - 2017.5) * of.YR


def main(figure=None):
    cat = {(r["table"], r["column"]): r["value"] for r in read("catalog.csv")}
    c = lambda t, k: float(cat[(t, k)])
    A4, J4 = "gaiadr4.all_source_astrometry", "gaiadr4.nss_acceleration_astro"
    ra0, dec0 = c("epoch_astrometry", "ra0"), c("epoch_astrometry", "dec0")
    cosd = math.cos(math.radians(dec0))
    tr = read("transits.csv")
    ep = of.Epochs(col(tr, "t"), col(tr, "psi"), col(tr, "pf"), col(tr, "w"), col(tr, "s"), col(tr, "cf"))
    ep_agis = of.Epochs(col(tr, "t"), col(tr, "psi"), col(tr, "pf"), col(tr, "w"), col(tr, "s_agis"), col(tr, "cf"))
    print(f"== {CFG['name']}: {ep.n} transits (AGIS matched {int(c(A4, 'astrometric_matched_transits'))}), "
          f"span {np.ptp(ep.t) / of.YR:.2f} yr, median transit error {np.median(ep.s):.3f} mas")

    # ---- 1. reproduce Gaia's own solutions
    b, cov, _, _ = of.poly_fit(ep_agis, 1, 0.0)
    e = np.sqrt(np.diag(cov))
    ref = [(c(A4, "ra") - ra0) * cosd * MAS, (c(A4, "dec") - dec0) * MAS, c(A4, "parallax"), c(A4, "pmra"), c(A4, "pmdec")]
    refe = [c(A4, k) for k in ("ra_error", "dec_error", "parallax_error", "pmra_error", "pmdec_error")]
    dev = [abs(b[k] - ref[k]) / refe[k] for k in range(5)]
    print(f"single-star refit vs DR4 AGIS (position, parallax, pm): largest difference {max(dev):.2f} sigma; "
          f"parallax {b[2]:.4f} vs {ref[2]:.4f}, pm ({b[3]:.3f}, {b[4]:.3f}) vs ({ref[3]:.3f}, {ref[4]:.3f}) mas/yr")
    jits = {o: of.ml_jitter_poly(ep, o) for o in (1, 2, 3)}
    bj, cj, _, _ = of.poly_fit(ep, 3, 0.0)
    ej = np.sqrt(np.diag(cj))
    print("DR4 JerkColour (significance %.1f, ruwe %.3f, jitter %.3f mas) reproduced:" % (c(J4, "significance"), c(J4, "ruwe"), c(J4, "astrometric_jitter")))
    for k, nm, key in ((6, "acceleration ra*", "acceleration_ra"), (7, "acceleration dec", "acceleration_dec"),
                       (8, "jerk ra*", "derivative_acceleration_ra"), (9, "jerk dec", "derivative_acceleration_dec")):
        print(f"   {nm:16s} mine {bj[k]:+.3f} +- {ej[k]:.3f}   DR4 {c(J4, key):+.3f} +- {c(J4, key + '_error'):.3f}")
    print(f"ML per-transit jitter: single star {jits[1]:.3f} mas, + acceleration {jits[2]:.3f}, + jerk {jits[3]:.3f}")
    ast_jit = round(jits[3], 2)
    # DR3 window (data before 2017.40, reference epoch J2016.0)
    sub = ep.take(ep.t <= yr2t(2017.40)).shifted(1.5 * of.YR)
    j1, j2 = of.ml_jitter_poly(sub, 1), of.ml_jitter_poly(sub, 2)
    b2, c2_, _, _ = of.poly_fit(sub, 2, j2)
    e2 = np.sqrt(np.diag(c2_))
    D3 = "gaiadr3.gaia_source"
    line = (f"DR3 window ({sub.n} transits): single-star jitter {j1:.3f} mas (DR3 ruwe {c(D3, 'ruwe'):.2f}, AEN {c(D3, 'astrometric_excess_noise'):.3f} mas); "
            f"acceleration ({b2[6]:+.3f} +- {e2[6]:.3f}, {b2[7]:+.3f} +- {e2[7]:.3f}) mas/yr^2")
    if ("gaiadr3.nss_acceleration_astro", "accel_ra") in cat:
        A3 = "gaiadr3.nss_acceleration_astro"
        line += f"; DR3 {cat[(A3, 'nss_solution_type')]} ({c(A3, 'accel_ra'):+.3f} +- {c(A3, 'accel_ra_error'):.3f}, {c(A3, 'accel_dec'):+.3f} +- {c(A3, 'accel_dec_error'):.3f})"
    print(line)
    _, _, ch0, _ = of.poly_fit(ep, 3, ast_jit)
    bh, _, ch1, _ = of.poly_fit(ep, 3, ast_jit, harmonics=(2, 3, 4, 5))
    from scipy.stats import chi2 as chi2dist
    amps = np.hypot(bh[10::2], bh[11::2])
    print(f"2-5 psi scan-angle harmonics added to the jerk model: delta chi2 {ch0 - ch1:.1f} for 8 dof (p = {chi2dist.sf(ch0 - ch1, 8):.3f}); "
          f"amplitudes {', '.join(f'{a:.2f}' for a in amps)} mas")

    # ---- 2. radial velocities
    rv = read("rv_epochs.csv")
    t_rv = col(rv, "t")
    sets = {"DR4": (col(rv, "rv_dr4"), col(rv, "rv_dr4_err")), "albireo": (col(rv, "rv_albireo"), col(rv, "rv_albireo_err"))}
    deb = col(rv, "deblended_ccds")
    dv = sets["albireo"][0] - sets["DR4"][0]
    print(f"\n== RVs: {t_rv.size} transits ({int(np.sum(col(rv, 'outlier_status') > 0))} flagged by DR4 as outliers, {int(np.sum(deb > 0))} with deblended CCDs); "
          f"albireo - DR4: median {np.median(dv):+.2f}, rms {np.std(dv):.2f} km/s")
    for lab, (v, s) in sets.items():
        tt = t_rv / of.YR
        out = []
        for deg in (1, 2):
            cf_, cv = np.polyfit(tt, v, deg, w=1 / s, cov="unscaled")
            r = v - np.polyval(cf_, tt)
            chi = float(np.sum((r / s) ** 2))
            scale = math.sqrt(max(chi / (v.size - deg - 1), 1.0))
            out.append((cf_, np.sqrt(np.diag(cv)) * scale, chi, v.size - deg - 1))
        (l1, e1, chi1, d1), (q2, eq2, chi2_, d2) = out
        print(f"   {lab:8s}: median error {np.median(s):.2f} km/s; slope {l1[0]:+.2f} +- {e1[0]:.2f} km/s/yr (chi2 {chi1:.1f}/{d1}); "
              f"quadratic term {q2[0]:+.2f} +- {eq2[0]:.2f} km/s/yr^2 (chi2 {chi2_:.1f}/{d2})")

    # ---- 3. pre-Gaia catalogue constraints
    hist, labels = [], []
    for r in read("anchors_raw.csv"):
        ra, de, ep0 = float(r["ra_deg"]), float(r["dec_deg"]), float(r["ref_epoch_yr"])
        pmra, pmde = float(r["pmra"] or 0), float(r["pmdec"] or 0)
        for ax, me, err in (("a", float(r["mean_epoch_ra_yr"]), float(r["err_ra_mas"])), ("d", float(r["mean_epoch_dec_yr"]), float(r["err_dec_mas"]))):
            # move the catalogue position to its own mean epoch with the catalogue's own pm (exact at that epoch)
            if ax == "a":
                val = (ra - pmra * (ep0 - me) / MAS / cosd - ra0) * cosd * MAS
            else:
                val = (de - pmde * (ep0 - me) / MAS - dec0) * MAS
            err = math.hypot(err, float(r["floor_mas"]))
            hist.append((yr2t(me), ax, val, err))
            labels.append(f"{r['catalog']} {ax}")
            pred = (b[0] + b[3] * yr2t(me) / of.YR) if ax == "a" else (b[1] + b[4] * yr2t(me) / of.YR)
            print(f"   {r['catalog']:8s} {ax} at {me:8.2f}: offset {val:7.1f} +- {err:5.1f} mas; Gaia DR4 single-star propagation {pred:7.1f} ({(val - pred) / err:+.1f} sigma)")
        if r["use_pm"] == "1":
            hist += [(0.0, "pa", pmra, float(r["pm_err_ra"])), (0.0, "pd", pmde, float(r["pm_err_dec"]))]
            labels += [f"{r['catalog']} pm", f"{r['catalog']} pm"]
            print(f"   {r['catalog']:8s} long-baseline pm ({pmra}, {pmde}) +- ({r['pm_err_ra']}, {r['pm_err_dec']}) mas/yr")

    # ---- 4. joint fits
    plx = c(J4, "parallax") - c(A4, "tentative_parallax_bias")
    M1 = c("gaiadr4.ap_xp", "mass_flame")
    print(f"\nparallax for the orbit scale: JerkColour {c(J4, 'parallax'):.4f} - bias ({c(A4, 'tentative_parallax_bias'):+.4f}) = {plx:.4f} mas; "
          f"M1 = FLAME {M1:.2f} Msun; astrometric jitter {ast_jit:.2f} mas")
    Pref = CFG["P_ref_yr"] * of.YR
    rvjit = {}
    for lab, (v, s) in sets.items():
        J0 = of.Joint(ep, ast_jit, t_rv, v, s, 1.0, plx)
        _, _, x0 = of.profile_P(J0, [Pref])[0]
        rvjit[lab] = round(of.ml_rv_jitter(lambda j: of.Joint(ep, ast_jit, t_rv, v, s, j, plx), x0, Pref), 2)
    print("ML RV jitter at a dark fit (P = %.0f yr): %s km/s" % (CFG["P_ref_yr"], ", ".join(f"{k} {v:.2f}" for k, v in rvjit.items())))

    def describe(J, P, x, s_fix=1.0, M1x=M1):
        P_, e_, tp, a, i, w, W, s = J.unpack(x, P_fix=P, s_fix=s_fix)
        ra_, rr_, gam, beta = J.residuals(P_, e_, tp, a, i, w, W, s, parts=True)
        a1 = s * a / J.plx
        return dict(P=P / of.YR, e=e_, a0=a, inc=math.degrees(i), s=s, gamma=gam, chi_ast=float(ra_ @ ra_), chi_rv=float(rr_ @ rr_),
                    K=s * 2 * math.pi * a / J.plx * math.sin(i) / (P * math.sqrt(1 - e_ ** 2)) * of.AU_PER_DAY_KMS,
                    M2=float(of.solve_m2(a1 ** 3 / (P / of.YR) ** 2, M1x)), pm=(beta[3], beta[4]))

    Pg = np.exp(np.linspace(math.log(CFG["P_min_yr"] * of.YR), math.log(60 * of.YR), 18))
    R = {}
    for lab, (v, s) in sets.items():
        for hl, h in (("Gaia only", ()), ("+ pre-Gaia", hist)):
            J = of.Joint(ep, ast_jit, t_rv, v, s, rvjit[lab], plx, hist=h)
            prof = of.profile_P(J, Pg)
            rows = [describe(J, P, x) | dict(chi=ch) for P, ch, x in prof]
            cmin = min(r["chi"] for r in rows)
            for r in rows:
                r["d"] = r["chi"] - cmin
            R[(lab, hl)] = (J, rows)
            ok = [r for r in rows if r["d"] <= 4]
            best = min(rows, key=lambda r: r["d"])
            print(f"\n{lab} RVs, {hl}: best P {best['P']:.1f} yr (e {best['e']:.2f}, i {best['inc']:.1f}, a0 {best['a0']:.2f} mas, K {best['K']:.1f} km/s, "
                  f"M2 {best['M2']:.2f}); delta chi2 <= 4 for P = {min(r['P'] for r in ok):.1f}-{max(r['P'] for r in ok):.1f} yr, "
                  f"M2 = {min(r['M2'] for r in ok):.2f}-{max(r['M2'] for r in ok):.2f} Msun")
            print("   P_yr  dchi2  chi2_ast chi2_rv   e    a0    K     M2   pm_sys")
            for r in rows:
                print(f"   {r['P']:5.1f} {r['d']:6.2f} {r['chi_ast']:8.1f} {r['chi_rv']:6.1f} {r['e']:5.2f} {r['a0']:5.2f} {r['K']:5.1f} {r['M2']:6.2f}  ({r['pm'][0]:+.2f}, {r['pm'][1]:+.2f})")

    # ---- 5. anchor sensitivity
    print("\n== sensitivity of the dark solution to the pre-Gaia anchors (delta chi2 <= 4 ranges)")
    Pg2 = np.exp(np.linspace(math.log(CFG["P_min_yr"] * of.YR), math.log(CFG["P_sens_max_yr"] * of.YR), 12))
    for vname, drop in CFG["variants"]:
        for lab, (v, s) in sets.items():
            if drop == "floors x2":
                h = [(t_, k_, v_, math.hypot(e_, 20.0) if k_ in ("a", "d") else e_) for (t_, k_, v_, e_) in hist]
            else:
                h = [hh for hh, ll in zip(hist, labels) if not ll.startswith(drop)] if drop else hist
            J = of.Joint(ep, ast_jit, t_rv, v, s, rvjit[lab], plx, hist=h)
            rows = [describe(J, P, x) | dict(chi=ch) for P, ch, x in of.profile_P(J, Pg2, n_keep=4)]
            cmin = min(r["chi"] for r in rows)
            ok = [r for r in rows if r["chi"] - cmin <= 4]
            best = min(rows, key=lambda r: r["chi"])
            print(f"   {vname:13s} {lab:8s}: best P {best['P']:.1f} yr, M2 {best['M2']:.2f}; P {min(r['P'] for r in ok):.1f}-{max(r['P'] for r in ok):.1f} yr, "
                  f"M2 {min(r['M2'] for r in ok):.2f}-{max(r['M2'] for r in ok):.2f}")

    # ---- 6. fixed-mass (dark) curves and the luminous-companion test
    MC, SG = {}, {}
    Pst = [p * of.YR for p in CFG["P_starts_yr"]]
    M1s = [M1] + ([c("gaiadr4.ap_rvs", "mass_flame_spec")] if CFG["also_spec_mass"] else [])
    for lab, (v, s) in sets.items():
        J, rows = R[(lab, "+ pre-Gaia")]
        cmin = min(r["chi"] for r in rows)
        for M1x in M1s:
            curve = [(m2, of.fit_fixed_mass(J, m2, M1x, Pst)) for m2 in CFG["M2_grid"]]
            MC[(lab, M1x)] = [(m2, ch - cmin, P / of.YR) for m2, (ch, P) in curve]
            print(f"\n{lab} RVs + pre-Gaia, dark companion with fixed mass (M1 = {M1x:.2f}): M2, delta chi2, best P")
            print("   " + "; ".join(f"{m2:.1f}: {d:+.1f} ({P:.1f} yr)" for m2, d, P in MC[(lab, M1x)]))
        sg = of.profile_P(J, Pg2, s_fix=None, s_bounds=(1.0, 20.0))
        SG[lab] = [describe(J, P, x, s_fix=None) | dict(d=ch - cmin) for P, ch, x in sg]
        bst = min(SG[lab], key=lambda r: r["d"])
        B = bst["M2"] / (bst["M2"] + M1)
        print(f"{lab} RVs + pre-Gaia, K/K_dark >= 1 allowed: best K/K_dark {bst['s']:.2f} at P {bst['P']:.1f} yr, delta chi2 {bst['d']:+.1f} vs best dark; "
              f"dynamical M2 {bst['M2']:.2f} Msun; implied companion share of the G light {B * (1 - 1 / bst['s']):.3f}")
        print("   " + "; ".join(f"{r['P']:.1f} yr: K/Kd {r['s']:.2f}, {r['d']:+.1f}, M2 {r['M2']:.1f}" for r in SG[lab]))
        bd = min(R[(lab, "+ pre-Gaia")][1], key=lambda r: r["d"])
        Bd = bd["M2"] / (bd["M2"] + M1)
        fr = CFG["page_pair_light"]
        print(f"   the page's inner-pair light share {fr:.3f} at the best dark M2 {bd['M2']:.2f} (B = {Bd:.2f}) would give K/K_dark = {1 / (1 - fr / Bd):.2f}")
    if figure:
        make_figure(figure, R, MC, SG, sets, t_rv, M1)


def make_figure(path, R, MC, SG, sets, t_rv, M1):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import NullFormatter
    rc = {"font.size": 8, "axes.labelsize": 8, "legend.fontsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7,
          "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "xtick.direction": "out", "ytick.direction": "out"}
    col_ = {"DR4": "#c0392b", "albireo": "#2c7fb8"}
    with plt.rc_context(rc):
        fig, axs = plt.subplots(2, 2, figsize=(7.2, 5.6), gridspec_kw=dict(wspace=0.32, hspace=0.45))
        ax = axs[0, 0]
        for lab in sets:
            for hl, ls in (("Gaia only", ":"), ("+ pre-Gaia", "-")):
                rows = R[(lab, hl)][1]
                ax.plot([r["P"] for r in rows], [r["d"] for r in rows], ls=ls, color=col_[lab], lw=1.2)
        ax.axhline(4, color="0.6", lw=0.6, ls="--")
        ax.set_xscale("log"); ax.set_xlim(CFG["P_min_yr"], 60); ax.set_ylim(-0.5, 20)
        ax.set_xticks([5, 10, 20, 50]); ax.set_xticklabels(["5", "10", "20", "50"]); ax.xaxis.set_minor_formatter(NullFormatter())
        ax.set_xlabel("Orbital period (yr)"); ax.set_ylabel("Δχ², dark companion")
        ax = axs[0, 1]
        for lab in sets:
            m = MC[(lab, M1)]
            d0 = min(0.0, min(d for _, d, _ in m))
            ax.plot([x for x, _, _ in m], [d - d0 for _, d, _ in m], "o-", ms=2.5, lw=1, color=col_[lab])
        ax.axhline(4, color="0.6", lw=0.6, ls="--"); ax.axvline(1.4, color="0.3", lw=0.7, ls=":"); ax.axvline(CFG["page_M2"], color="0.3", lw=0.7, ls="--")
        ax.text(1.45, 19.5, "1.4", fontsize=7, va="top"); ax.text(CFG["page_M2"] + 0.06, 19.5, f"page: {CFG['page_M2']}", fontsize=7, va="top")
        ax.set_xlim(0.9, max(CFG["M2_grid"]) + 0.1); ax.set_ylim(-0.5, 20)
        ax.set_xlabel("Dark companion mass (M$_\\odot$)"); ax.set_ylabel("Δχ², period free")
        ax = axs[1, 0]
        for lab in sets:
            rows = R[(lab, "+ pre-Gaia")][1]
            ax.plot([r["P"] for r in rows], [r["d"] for r in rows], "-", color=col_[lab], lw=1.2)
            ax.plot([r["P"] for r in SG[lab]], [r["d"] for r in SG[lab]], "--", color=col_[lab], lw=1.2)
        ax.axhline(0, color="0.6", lw=0.6)
        ax.set_xscale("log"); ax.set_xlim(CFG["P_min_yr"], CFG["P_sens_max_yr"]); ax.set_ylim(-6, 20)
        ax.set_xticks([6, 10, 20, 30]); ax.set_xticklabels(["6", "10", "20", "30"]); ax.xaxis.set_minor_formatter(NullFormatter())
        ax.set_xlabel("Orbital period (yr)"); ax.set_ylabel("Δχ² vs best dark fit")
        ax = axs[1, 1]
        tt = 2017.5 + t_rv / of.YR
        tm = np.linspace(-3 * of.YR, 11 * of.YR, 600)
        for k, (lab, (v, s)) in enumerate(sets.items()):
            ax.errorbar(tt + (k - 0.5) * 0.03, v, s, fmt="o", ms=2.2, lw=0.6, color=col_[lab])
            J, rows = R[(lab, "+ pre-Gaia")]
            best = min(rows, key=lambda r: r["d"])
            prof = of.profile_P(J, [best["P"] * of.YR])[0]
            P_, e_, tp, a, i, w, W, s_ = J.unpack(prof[2], P_fix=prof[0], s_fix=1.0)
            Jm = of.Joint(J.ep, 0.0, tm, np.zeros_like(tm), np.ones_like(tm), 0.0, J.plx)
            _, _, vz = Jm.orbit_vectors(P_, e_, tp, a, i, w, W)
            _, _, gam, _ = J.residuals(P_, e_, tp, a, i, w, W, 1.0, parts=True)
            ax.plot(2017.5 + tm / of.YR, vz + gam, color=col_[lab], lw=1, label=f"{lab}: P {best['P']:.1f} yr, M2 {best['M2']:.1f} M$_\\odot$")
        ax.set_xlim(2014.3, 2028.5); ax.set_xlabel("Year"); ax.set_ylabel("Radial velocity (km/s)")
        ax.legend(loc=CFG["rv_legend_loc"], fontsize=6.5)
        for a_, l_ in zip(axs.ravel(), "abcd"):
            a_.text(-0.17, 1.04, l_, transform=a_.transAxes, fontweight="bold", fontsize=9)
        axs[0, 0].set_title(CFG["name"], loc="left", fontsize=8)
        handles = [Line2D([], [], color=col_["DR4"], lw=1.4, label="Gaia DR4 epoch RVs"), Line2D([], [], color=col_["albireo"], lw=1.4, label="albireo RVs, same spectra"),
                   Line2D([], [], color="0.3", ls=":", lw=1.2, label="dark, Gaia data only"), Line2D([], [], color="0.3", ls="-", lw=1.2, label="dark, + pre-Gaia positions"),
                   Line2D([], [], color="0.3", ls="--", lw=1.2, label="K/K$_{dark}$ ≥ 1 allowed, + pre-Gaia")]
        fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.06), ncol=3, fontsize=7)
        fig.savefig(path, dpi=200, bbox_inches="tight")
    return fig


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--figure", help="write the diagnostic figure (PNG)")
    main(ap.parse_args().figure)
