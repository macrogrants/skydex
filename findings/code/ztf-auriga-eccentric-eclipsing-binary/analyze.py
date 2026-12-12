"""Eccentric eclipsing binary ZTF J052613.37+490530.0 (ZTF DR24 objectid 744211100011896): rebuild every number.

Usage: python analyze.py [OUT_DIR]          (default: the folder this script is in)
Needs: numpy, pandas, requests, matplotlib. Downloads public ZTF DR24 light curves from the IRSA light-curve API.

What it does
1. Downloads the r (744211100011896) and g (744111100008344) light curves, catflags == 0 only. IRSA gives HJD;
   HMJD = HJD - 2400000.5 is used everywhere.
2. Training epochs: HMJD <= 60611.4 (the DR23 span). The pre-registered ephemeris was fitted to ZTF DR23 data
   (prereg_s11_dr24_C.md, frozen 2026-12-12T07:11:16Z). Here it is refitted from the DR24 copy of those epochs, with the
   same rule (primary-eclipse cores, r - median > 0.28 mag, linear fit of time against cycle number).
3. Blind test: the frozen ephemeris and the pre-registered windows and dip rule applied to the DR24-only epochs
   (HMJD > 60611.4), plus 1000 random ephemerides (seed 11) for the chance rate. The run made on 2026-12-12 is
   kept in dr24_result_as_run.txt; this script repeats it from public data.
4. Final ephemeris from all r epochs (same core rule), with the reference epoch moved to the middle of the data.
5. Secondary eclipse: phase of its centre (depth-weighted mean phase of r points deeper than 0.08 mag between
   phases 0.35 and 0.55, error = scatter / sqrt(n)), and e cos(omega) = (pi / 2) (phase_II - 0.5) (Sterne's
   first-order relation for i near 90 deg).
6. Depths (median of points within 0.004 in phase of each minimum), widths (span of phases where r is more than
   3 scatter below the out-of-eclipse median, in 0.002-wide bins), and the VSX fields (max, Min I, Min II, D).
7. Neighbours: every ZTF object within 20 arcsec (IRSA cone), and whether any shows dips at the target's eclipse
   times.
Writes results.json, phase_points.json (for the Skydex plot) and phase_plot.png.
"""
import io, json, os, sys, time, numpy as np, pandas as pd, requests

IRSA = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves"
OID_R, OID_G = 744211100011896, 744111100008344
RA, DEC = 81.555725, 49.091686
CUT = 60611.4                                   # last DR23 epoch < CUT < first DR24-only epoch
P_FROZEN, T0_FROZEN = 5.882991, 58335.45449     # prereg_s11_dr24_C.md


def fetch(params):
    for a in range(5):
        try:
            r = requests.get(IRSA, params={**params, "FORMAT": "CSV", "BAD_CATFLAGS_MASK": "32768"}, timeout=300)
            if r.ok and r.text.startswith("oid,"):
                return pd.read_csv(io.StringIO(r.text))
        except requests.RequestException:
            pass
        time.sleep(20)
    raise RuntimeError(f"IRSA light-curve service failed for {params}")


def lc(oid, band):
    d = fetch({"ID": oid})
    d = d[(d.catflags == 0) & (d.filtercode == band)].copy()
    d["hmjd"] = d.hjd - 2400000.5
    return d.sort_values("hmjd").reset_index(drop=True)


def base(m):
    m0 = float(np.median(m))
    return m0, float(1.4826 * np.median(np.abs(m - m0)))


def core_fit(t, m, m0, P0):
    core = t[(m - m0) > 0.28]
    n = np.round((core - core[0]) / P0)
    A = np.vstack([np.ones_like(n), n]).T
    (c0, P), *_ = np.linalg.lstsq(A, core, rcond=None)
    res = core - (c0 + n * P)
    s = np.std(res, ddof=2)
    cov = s ** 2 * np.linalg.inv(A.T @ A)
    return dict(P=float(P), sigma_P=float(np.sqrt(cov[1, 1])), T0=float(c0), sigma_T0=float(np.sqrt(cov[0, 0])),
                cov=float(cov[0, 1]), n_core=int(len(core)), cycles=int(n.max()), rms_min=float(s * 1440))


def blind(P, T0, t, m, e, m0, s):
    ph = ((t - T0) / P) % 1
    phs = (ph + 0.5) % 1 - 0.5
    z = (m - m0) / np.sqrt(s ** 2 + e ** 2)
    dip = (z > 5) & (m - m0 > 0.08)
    win = (np.abs(phs) < 0.035) | ((ph >= 0.435) & (ph <= 0.467))
    out_dips = int((dip & ~win).sum())
    core = np.abs(phs) < 0.008
    a = bool(core.any() and np.median((m - m0)[core]) > 0.2)
    b = bool((dip & win).any())
    if out_dips > 1:
        res = "FAIL"
    elif not win.any():
        res = "INCONCLUSIVE"
    else:
        res = "PASS" if (a or b) else "FAIL"
    return dict(result=res, dips_outside=out_dips, epochs_in_windows=int(win.sum()), epochs_in_core=int(core.sum()),
                rule_2a=a, rule_2b=b)


def widths(ph, dm, s, centre, half=0.06):
    """Phase span of 0.002-wide bins (within +-half of centre) whose median dm exceeds 3 s."""
    x = (ph - centre + 0.5) % 1 - 0.5
    sel = np.abs(x) < half
    edges = np.arange(-half, half + 1e-9, 0.002)
    deep = []
    for lo in edges[:-1]:
        k = sel & (x >= lo) & (x < lo + 0.002)
        if k.sum() and np.median(dm[k]) > 3 * s:
            deep.append(lo + 0.001)
    return (float(min(deep)), float(max(deep))) if deep else (None, None)


def main(out):
    os.makedirs(out, exist_ok=True)
    r, g = lc(OID_R, "zr"), lc(OID_G, "zg")
    tr, mr, er = r.hmjd.values, r.mag.values, r.magerr.values
    train = tr <= CUT
    m0, s = base(mr[train])
    res = {"objectid_r": OID_R, "objectid_g": OID_G, "n_r": int(len(r)), "n_g": int(len(g)),
           "n_r_train": int(train.sum()), "n_r_dr24_only": int((~train).sum()),
           "hmjd_span": [float(tr.min()), float(tr.max())], "r_median_train": m0, "r_scatter_train": s}

    # 2. ephemeris from training epochs (rule as pre-registered)
    res["ephemeris_train"] = core_fit(tr[train], mr[train], m0, P_FROZEN)

    # 3. blind test with the frozen ephemeris
    t2, m2, e2 = tr[~train], mr[~train], er[~train]
    bt = blind(P_FROZEN, T0_FROZEN, t2, m2, e2, m0, s)
    rng = np.random.default_rng(11)
    npass = 0
    for _ in range(1000):
        Pr = rng.uniform(0.9 * P_FROZEN, 1.1 * P_FROZEN)
        npass += blind(Pr, T0_FROZEN + rng.uniform(0, Pr), t2, m2, e2, m0, s)["result"] == "PASS"
    bt["chance_pass_fraction"] = npass / 1000
    ph2 = ((t2 - T0_FROZEN) / P_FROZEN) % 1
    deep = np.argsort(-(m2 - m0))[:3]
    bt["deepest_dr24_epochs"] = [dict(hmjd=float(t2[i]), phase=float(ph2[i]), dm=float(m2[i] - m0)) for i in deep]
    res["blind_test"] = bt

    # 4. final ephemeris, epoch moved to the middle of the data
    mall, sall = base(mr)
    f = core_fit(tr, mr, mall, P_FROZEN)
    k = np.round((np.median(tr) - f["T0"]) / f["P"])
    T0m = f["T0"] + k * f["P"]
    sT0m = np.sqrt(f["sigma_T0"] ** 2 + (k * f["sigma_P"]) ** 2 + 2 * k * f["cov"])
    f.update(T0_mid=float(T0m), sigma_T0_mid=float(sT0m), T0_mid_hjd=float(T0m + 2400000.5))
    res["ephemeris_final"] = f
    P, T0 = f["P"], T0m

    # 5-6. secondary eclipse, depths, widths
    ph = ((tr - T0) / P) % 1
    dm = mr - mall
    sec = (dm > 0.08) & (ph > 0.35) & (ph < 0.55)
    w = dm[sec]
    phII = float(np.sum(ph[sec] * w) / np.sum(w))
    sphII = float(np.std(ph[sec], ddof=1) / np.sqrt(sec.sum()))
    res["secondary"] = dict(phase=phII, sigma_phase=sphII, n_points=int(sec.sum()),
                            e_cos_omega=float(np.pi / 2 * (phII - 0.5)), sigma_e_cos_omega=float(np.pi / 2 * sphII))
    out_ecl = (np.abs((ph + 0.5) % 1 - 0.5) > 0.06) & (np.abs(ph - phII) > 0.06)
    mmax = float(np.median(mr[out_ecl]))
    sout = base(mr[out_ecl])[1]
    dI = float(np.median(dm[np.abs((ph + 0.5) % 1 - 0.5) < 0.004]))
    dII = float(np.median(dm[np.abs(ph - phII) < 0.004]))
    w1, w2 = widths(ph, mr - mmax, sout, 0.0), widths(ph, mr - mmax, sout, phII)
    gph = ((g.hmjd.values - T0) / P) % 1
    gm = g.mag.values
    gout = (np.abs((gph + 0.5) % 1 - 0.5) > 0.06) & (np.abs(gph - phII) > 0.06)
    gmax = float(np.median(gm[gout]))
    gI = gm[np.abs((gph + 0.5) % 1 - 0.5) < 0.006] - gmax
    gII = gm[np.abs(gph - phII) < 0.006] - gmax
    res["eclipses"] = dict(
        r_max=mmax, r_out_scatter=sout, r_depth_I=dI, r_depth_II=dII, r_min_I=mmax + dI, r_min_II=mmax + dII,
        primary_bins_3sigma=w1, secondary_bins_3sigma=w2,
        g_max=gmax, g_depth_I=float(np.median(gI)) if len(gI) else None, n_g_I=int(len(gI)),
        g_depth_II=float(np.median(gII)) if len(gII) else None, n_g_II=int(len(gII)))
    if w1[0] is not None:
        res["eclipses"]["D_percent_primary"] = round(100 * (w1[1] - w1[0] + 0.002), 1)

    # 7. neighbours within 20 arcsec
    nb = fetch({"POS": f"CIRCLE {RA} {DEC} {20 / 3600:.6f}"})
    nb = nb[nb.catflags == 0]
    nb["hmjd"] = nb.hjd - 2400000.5
    t_ecl = tr[dm > 0.15]
    rows = []
    for oid, d in nb.groupby("oid"):
        if oid in (OID_R, OID_G):
            continue
        sep = 3600 * np.hypot((d.ra.median() - RA) * np.cos(np.radians(DEC)), d.dec.median() - DEC)
        mm, ss = base(d.mag.values)
        z = (d.mag.values - mm) / np.sqrt(ss ** 2 + d.magerr.values ** 2)
        near = np.array([np.min(np.abs(t_ecl - x)) < 0.02 for x in d.hmjd.values])
        rows.append(dict(oid=int(oid), band=d.filtercode.iloc[0], sep_arcsec=round(float(sep), 2), n=int(len(d)),
                         median_mag=round(mm, 2), epochs_at_target_eclipses=int(near.sum()),
                         of_which_z_gt_3=int((near & (z > 3)).sum())))
    res["neighbours_20arcsec"] = rows

    # plot points and figure
    def pts(phase, d):
        x = np.where(phase > 0.9, phase - 1, phase)
        o = np.argsort(x)
        return [[round(float(a), 4), round(float(b), 4)] for a, b in zip(x[o], d[o])]
    json.dump({"P": P, "T0_hmjd": T0, "r": pts(ph, mr - mmax), "g": pts(gph, gm - gmax)},
              open(os.path.join(out, "phase_points.json"), "w"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    x = np.where(ph > 0.9, ph - 1, ph)
    xg = np.where(gph > 0.9, gph - 1, gph)
    ax.plot(xg, gm, ".", ms=3, color="#16a34a", label=f"ZTF g ({len(g)} epochs)")
    ax.plot(x, mr, ".", ms=3, color="#dc2626", label=f"ZTF r ({len(r)} epochs)")
    ax.invert_yaxis()
    ax.set_xlim(-0.1, 0.9)
    ax.set_xlabel(f"Phase (P = {P:.6f} d, epoch HJD {T0 + 2400000.5:.5f})")
    ax.set_ylabel("magnitude")
    ax.set_title("ZTF J052613.37+490530.0: eclipsing binary, secondary minimum at phase "
                 f"{phII:.3f}", fontsize=10)
    ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "phase_plot.png"))
    json.dump(res, open(os.path.join(out, "results.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
