#!/usr/bin/env python3
"""Rebuild the tables that audit.py reads, from the Gaia DR4 archive, with albireo.

    ALBIREO_REPO=/path/to/albireo python3 rebuild.py [steps]

steps (default: stars scans extras injections):
    stars       fetch EPOCH_SPECTRUM_RVS and EPOCH_PARAMETERS_RVS_SINGLE (DataLink) of TYC 7182-1579-1 and of
                the six bright-giant controls of the second-star-in-the-spectra follow-up; fit a circular
                orbit to each star's DR4 epoch velocities -> stars.csv
    scans       albireo's template-free faint-companion scan (Disentangler.scan, docs/math.md section 6) of
                every star at its DR4-velocity K1 -> scan_controls.csv; of the target on a grid of K1
                -> scan_k1_grid.csv; of halves of the target's data -> subsets.csv
    extras      the recovered extra-light spectra -> extra_light_spectra.csv; matched against BOSZ
                templates -> template_match.csv; Ca II triplet line ratios -> cat_ratios.csv
    injections  fake companions (BOSZ 5750 K, log g 3.5, [M/H] -0.5, v sin i 20 km/s, 8% of the light)
                added to control spectra and recovered by the same scan -> injections.csv,
                inject_profile.csv
    calibrate   albireo's injection-recovery calibration of the target's scan (Disentangler.detection_limit;
                about 12 minutes) -> calibration.csv

Needs albireo (T. Jayasinghe's spectral disentangling code; commit 02dd285 was used) with its scripts/
folder, numpy, scipy and jax, and these BOSZ 2024 R=50000 nodes in its gaia_dr4_rv_quality template cache
(Teff, log g, [M/H]): (4000,1.0,0.0) (4500,1.5,-0.5) (4500,4.5,0.0) (4750,4.5,0.0) (5250,4.5,0.0)
(5500,4.5,0.0) (5750,3.5,-0.5) (5750,4.0,0.0) (6000,4.0,0.0) (6500,4.0,0.0) (7000,4.0,0.0) (8000,4.0,0.0)
(9000,4.0,0.0) (10000,4.0,0.0).

Conventions: albireo's scan holds the giant's circular orbit fixed (period, conjunction, K1) and moves the
extra light as -K2 times the giant's normalised velocity curve; neither component has a systemic
velocity in the model, so each recovered spectrum carries its own as a line shift. The scan's light
fractions are fixed at 0.89 / 0.11 (only light x line depth is observable). Noise model: diagonal,
published flux errors (error_scale 1), as the scan requires.
"""
import csv
import math
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("ALBIREO_REPO", "albireo"))
sys.path[:0] = [str(REPO / "src"), str(REPO / "scripts")]
import albireo as ab  # noqa: E402
import albireo.gaia_dr4 as g4  # noqa: E402
import gaia_dr4_rv_quality as rvq  # noqa: E402
from albireo.operators import _rotational_kernel_numpy  # noqa: E402
from scipy.optimize import least_squares  # noqa: E402

rvq.WORK = REPO / ".cache" / "gaia_dr4_rv_quality"
C = 299792.458
SIG_LSF = g4.default_lsf_sigma_kms()
TARGET = 5422232525706184192
CONTROLS = {423427738955239936: 105.099, 844176650958726144: 46.881, 486148348965519360: 51.772,
            1272856855736663040: 30.800, 450207237998808064: 37.113, 5345306191114022272: 24.802}
CA = (8500.36, 8544.44, 8664.52)          # Ca II triplet, vacuum Angstrom
EXTRA_NODE = (5750, 3.5, -0.5)
GIANT_NODE = (4500, 1.5, -0.5)
K2_GRID = np.arange(2.0, 122.0, 2.0)
K1_GRID = (62.5, 63.5, 64.25, 64.5, 64.75, 65.0, 65.25, 65.5, 65.75, 66.0, 66.5, 67.5)
NODES = [(4500, 4.5, 0.0), (4750, 4.5, 0.0), (5250, 4.5, 0.0), (5500, 4.5, 0.0), (5750, 4.0, 0.0), (5750, 3.5, -0.5),
         (6000, 4.0, 0.0), (6500, 4.0, 0.0), (7000, 4.0, 0.0), (8000, 4.0, 0.0), (9000, 4.0, 0.0), (10000, 4.0, 0.0),
         (4500, 1.5, -0.5), (4000, 1.0, 0.0)]


def write(name, header, rows):
    with open(HERE / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow([repr(round(float(x), 6)) if isinstance(x, (float, np.floating)) else x for x in r])
    print("wrote", name, len(rows), "rows", flush=True)


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def load(sid):
    src = g4.fetch_gaia_dr4(sid, double=False)
    tr = src.kept_transits()
    rv = rvq.load_epoch_rvs(sid)
    idx = {int(t): k for k, t in enumerate(src.spectra.transit_id)}
    bjd = np.array([src.spectra.bjd[idx[int(t)]] for t in tr])
    v = np.array([num(rv.get(int(t), {}).get("radial_velocity")) for t in tr])
    e = np.array([num(rv.get(int(t), {}).get("radial_velocity_error")) for t in tr])
    return src, tr, bjd, v, e


def sb1(bjd, v, e, P0, floor=1.0):
    """Circular orbit v = gamma - K sin(2 pi (t - tc) / P): albireo's conjunction convention."""
    k = np.isfinite(v) & np.isfinite(e)
    t, vv, ee = bjd[k], v[k], np.hypot(e[k], floor)
    best = None
    for ph in np.arange(8) / 8:
        f = lambda p: (vv - p[0] + p[1] * np.sin(2 * np.pi * (t - p[2]) / p[3])) / ee  # noqa: E731
        r = least_squares(f, [np.median(vv), np.ptp(vv) / 2, t[0] + ph * P0, P0], x_scale=[1, 1, 0.1, P0 * 1e-4], loss="soft_l1")
        if best is None or r.cost < best.cost:
            best = r
    g, K, tc, P = best.x
    if K < 0:
        K, tc = -K, tc + P / 2
    tc = t.mean() + ((tc - t.mean() + P / 2) % P) - P / 2
    return dict(gamma=g, K=K, tc=tc, P=P, rms=float(np.std(vv - g + K * np.sin(2 * np.pi * (t - tc) / P))), n=int(k.sum()))


def phase_s(o, t):
    return -np.sin(2 * np.pi * (t - o["tc"]) / o["P"])          # giant velocity = gamma + K1 * s


def scan(ds, o, k1, k2_grid=K2_GRID):
    comp = [ab.Star("giant", light=0.89), ab.Star("extra", light=0.11)]
    orbit = ab.Orbit(period=ab.Fixed(o["P"]), k=(ab.Fixed(k1), ab.Scanned(np.asarray(k2_grid, float))),
                     t_conj=ab.Fixed(o["tc"]), ecc=ab.Fixed(0.0))
    dis = ab.Disentangler(ds, components=comp, orbit=orbit, lsf={g4.INSTRUMENT: ab.LSF(SIG_LSF)})
    r = dis.scan()
    return r, (dis.grid.x0, dis.grid.dx, dis.grid.n)


def snr_of(ds):
    return float(np.nanmedian([np.nanmedian(ep.flux[ep.ivar > 0] * np.sqrt(ep.ivar[ep.ivar > 0])) for ep in ds.epochs]))


# --- templates and matching -------------------------------------------------------------------------
TG = rvq.template_grid()
XT = TG.x0 + TG.dx * np.arange(TG.n)


def gauss_conv(y, sig, dv):
    h = int(np.ceil(4 * sig / dv))
    u = np.arange(-h, h + 1) * dv
    k = np.exp(-0.5 * (u / sig) ** 2)
    k /= k.sum()
    return np.convolve(y, k, mode="same"), k


def bosz(node, vsini):
    """BOSZ deviation spectrum, rotated and broadened to the RVS LSF, on the template grid (vacuum)."""
    d = rvq.node_deviation(node)
    if vsini > 0.5:
        d = np.convolve(d, _rotational_kernel_numpy(vsini / rvq.TEMPLATE_DV_KMS, epsilon=0.6), mode="same")
    return gauss_conv(d, math.sqrt(SIG_LSF ** 2 - rvq.BOSZ_SIGMA_KMS ** 2), rvq.TEMPLATE_DV_KMS)[0]


def observable(spec, std, grid, light):
    """light x recovered (pre-LSF) deviation, convolved with the LSF, and its variance (pixels independent)."""
    x0, dx, n = grid
    ys, kern = gauss_conv(light * spec, SIG_LSF, dx * C)
    return ys, np.convolve((light * std) ** 2, kern ** 2, mode="same")


def match(spec, std, grid, light, node, vsinis=(0, 10, 20, 35, 50), vgrid=np.arange(-40, 60.01, 0.5), band=(8470, 8690)):
    x0, dx, n = grid
    xm = x0 + dx * np.arange(n)
    ys, var = observable(spec, std, grid, light)
    w = np.where((np.exp(xm) > band[0]) & (np.exp(xm) < band[1]), 1 / var, 0)
    A0 = np.column_stack([np.ones(n), xm - xm.mean()])
    q0 = np.linalg.solve(A0.T @ (A0 * w[:, None]), A0.T @ (w * ys))
    chi0 = float(((ys - A0 @ q0) ** 2 * w).sum())

    def curve(vs):
        d = bosz(node, vs)
        out = []
        for vv in vgrid:
            A = np.column_stack([np.interp(xm - np.log(1 + vv / C), XT, d), A0])
            N = A.T @ (A * w[:, None])
            q = np.linalg.solve(N, A.T @ (w * ys))
            out.append((float(((ys - A @ q) ** 2 * w).sum()), float(q[0]), float(np.sqrt(np.linalg.inv(N)[0, 0]))))
        return np.array(out)

    best = None
    for vs in vsinis:
        cv = curve(vs)
        j = int(cv[:, 0].argmin())
        if best is None or cv[j, 0] < best[0]:
            best = (cv[j, 0], float(vgrid[j]), cv[j, 1], cv[j, 2], vs, cv[:, 0])
    red = best[0] / max(1, int((w > 0).sum()) - 4)
    ok = best[5] - best[0] <= red                       # delta chi2 = 1 after scaling by the reduced chi2
    v_err = float((vgrid[ok].max() - vgrid[ok].min()) / 2) if ok.sum() > 1 else float("nan")
    return dict(chi2=best[0], v=best[1], light=best[2], light_err=best[3], vsini=best[4], chi2_flat=chi0, v_err=v_err)


def cat_ratios(spec, std, grid, light, vshift):
    """Ca II triplet strengths: three Gaussians (common width and shift) within 10 A of each line."""
    x0, dx, n = grid
    lam = np.exp(x0 + dx * np.arange(n))
    ys, var = observable(spec, std, grid, light)
    win = np.any([np.abs(lam - c) < 10 for c in CA], 0)
    best = None
    for sg in np.arange(0.6, 3.01, 0.1):
        A = np.column_stack([np.exp(-0.5 * ((lam - c * (1 + vshift / C)) / sg) ** 2) for c in CA] + [np.ones(n)])
        w = np.where(win, 1 / var, 0)
        N = A.T @ (A * w[:, None])
        q = np.linalg.solve(N, A.T @ (w * ys))
        c2 = float(((ys - A @ q) ** 2 * w).sum())
        if best is None or c2 < best[0]:
            best = (c2, sg, q[:3], np.sqrt(np.diag(np.linalg.inv(N))[:3]), int((w > 0).sum()))
    red = max(1.0, best[0] / (best[4] - 5))
    ew = -best[2] * best[1] * math.sqrt(2 * math.pi)
    eew = best[3] * best[1] * math.sqrt(2 * math.pi) * math.sqrt(red)
    r1, r3 = ew[0] / ew[1], ew[2] / ew[1]
    return dict(ew=1e3 * ew, eew=1e3 * eew, r1=r1, r3=r3, er1=abs(r1) * math.hypot(eew[0] / ew[0], eew[1] / ew[1]),
                er3=abs(r3) * math.hypot(eew[2] / ew[2], eew[1] / ew[1]))


def template_ratios(node, grid):
    x0, dx, n = grid
    xm = x0 + dx * np.arange(n)
    y = np.interp(xm, XT, bosz(node, 20.0))
    return cat_ratios(y, np.full(n, 1e-3), grid, 1.0, 0.0)


def injected(base, o, s, K2, light=0.08, dg=0.0, snr_from=None, snr_to=None, seed=7):
    """Add light x (1 + template) at gamma + dg - K2 s to (1 - light) x the observed spectra; optionally add noise."""
    d = bosz(EXTRA_NODE, 20.0)
    rng = np.random.default_rng(seed)
    eps = []
    for ep, ss in zip(base.epochs, s):
        good = ep.ivar > 0
        sig = np.where(good, 1 / np.sqrt(np.where(good, ep.ivar, 1)), 0)
        extra = sig * math.sqrt(max((snr_from / snr_to) ** 2 - 1, 0)) if snr_to else 0 * sig
        f = ep.flux + rng.normal(0, 1, ep.flux.size) * extra
        if light > 0:
            T = np.interp(np.log(ep.wave) - np.log(1 + (o["gamma"] + dg - K2 * ss) / C), XT, d)
            f = (1 - light) * f + light * (1 + T)
        eps.append(ab.EpochData(wave=ep.wave, flux=np.where(good, f, 0.0), ivar=np.where(good, 1 / np.maximum(sig ** 2 + extra ** 2, 1e-30), 0.0),
                                bjd=ep.bjd, v_bary=0.0, instrument=ep.instrument, medium="vacuum", lsf_sigma_kms=ep.lsf_sigma_kms))
    return ab.Dataset(eps, frame="barycentric")


# --- steps ----------------------------------------------------------------------------------------------
def step_stars():
    ids = [TARGET, *CONTROLS]
    g4.prefetch(ids, double=False)
    rows = []
    for sid in ids:
        src, tr, bjd, v, e = load(sid)
        o = sb1(bjd, v, e, CONTROLS.get(sid, 41.986))
        info = src.info
        nss = [r for r in (x.row for x in src.orbits) if r.get("semi_amplitude_primary")]
        nss = max(nss, key=lambda r: r.get("significance") or 0) if nss else {}
        rows.append([sid, "target" if sid == TARGET else "control", info.get("phot_g_mean_mag"), info.get("grvs_mag"), info.get("vbroad"),
                     info.get("rv_template_teff"), info.get("rv_template_logg"), info.get("rv_template_fe_h"), len(tr),
                     snr_of(src.dataset(error_scale=1.0)), o["P"], o["K"], o["gamma"], o["tc"], o["rms"],
                     nss.get("period"), nss.get("semi_amplitude_primary"), nss.get("center_of_mass_velocity")])
    write("stars.csv", ["source_id", "role", "phot_g_mean_mag", "grvs_mag", "vbroad", "rv_template_teff", "rv_template_logg", "rv_template_fe_h",
                        "n_transits", "median_snr_per_pixel", "P_days", "K1_kms", "gamma_kms", "t_conj_bjd", "rv_rms_kms",
                        "nss_period", "nss_K1", "nss_gamma"], rows)


def orbits():
    out = {}
    with open(HERE / "stars.csv") as f:
        for r in csv.DictReader(f):
            out[int(r["source_id"])] = dict(P=float(r["P_days"]), K=float(r["K1_kms"]), gamma=float(r["gamma_kms"]), tc=float(r["t_conj_bjd"]))
    return out


def step_scans():
    O = orbits()
    rows = []
    for sid, o in O.items():
        t0 = time.time()
        src = g4.fetch_gaia_dr4(sid, double=False)
        r, _ = scan(src.dataset(error_scale=1.0), o, o["K"], np.arange(2.0, 152.0, 2.0))
        rows += [[sid, o["K"], k2, d] for k2, d in zip(np.arange(2.0, 152.0, 2.0), r.detection)]
        print(sid, "K2 peak", r.k2_peak, "D", round(float(r.detection_peak), 1), f"({time.time() - t0:.0f} s)", flush=True)
    write("scan_controls.csv", ["source_id", "K1", "K2", "D"], rows)
    src, tr, bjd, v, e = load(TARGET)
    o = O[TARGET]
    ds = src.dataset(error_scale=1.0)
    rows = []
    for k1 in K1_GRID:
        r, _ = scan(ds, o, k1)
        rows += [[k1, k2, ll, float(r.log_likelihood_null)] for k2, ll in zip(K2_GRID, r.log_likelihood)]
        print("K1", k1, "K2 peak", r.k2_peak, flush=True)
    write("scan_k1_grid.csv", ["K1", "K2", "lnL", "lnL_no_extra_light"], rows)
    # halves of the data, at the best K1 of the moving solution (65.25 km/s)
    sp = src.spectra
    idx = {int(t): k for k, t in enumerate(sp.transit_id)}
    fov = np.array([sp.fov[idx[int(t)]] for t in tr])
    deb = np.array([sp.deblended_ccds[idx[int(t)]] for t in tr])
    order = np.argsort(bjd)
    subsets = {"all": None, "FoV1": tr[fov == 1], "FoV2": tr[fov == 2], "first half": tr[order[:35]], "second half": tr[order[35:]],
               "even": tr[order[0::2]], "odd": tr[order[1::2]], "no deblended": tr[deb == 0]}
    rows = []
    for name, sel in subsets.items():
        r, grid = scan(src.dataset(error_scale=1.0, transits=sel), o, 65.25)
        mc = match(np.asarray(r.companion), np.asarray(r.companion_std), grid, 0.11, EXTRA_NODE, vsinis=(20, 35))
        mg = match(np.asarray(r.primary), np.full(grid[2], 1e-3), grid, 0.89, GIANT_NODE, vsinis=(15,))
        rows.append([name, len(tr) if sel is None else len(sel), float(r.k2_peak), float(r.detection_peak), float(r.detection[0]),
                     mc["v"], mc["v_err"], mg["v"], mc["light"]])
        print(rows[-1], flush=True)
    r, grid = scan(src.dataset(error_scale=1.0, mask=[(c - 4, c + 4) for c in CA]), o, 65.25)
    rows.append(["Ca II masked +/-4 A", len(tr), float(r.k2_peak), float(r.detection_peak), float(r.detection[0]), "", "", "", ""])
    write("subsets.csv", ["subset", "n_transits", "K2_peak", "D_peak", "D_at_K2_2", "v_extra_light", "v_extra_light_err", "v_giant", "light_from_5750K_template"], rows)


def step_extras():
    O = orbits()
    src = g4.fetch_gaia_dr4(TARGET, double=False)
    o = O[TARGET]
    ds = src.dataset(error_scale=1.0)
    sols = {"moving, K1 65.25": (65.25, K2_GRID), "still, K1 65.5": (65.5, [2.0]), "DR4-velocity K1 64.25": (o["K"], K2_GRID)}
    spec_rows, tm_rows, cr_rows = [], [], []
    for name, (k1, k2g) in sols.items():
        r, grid = scan(ds, o, k1, k2g)
        comp, std, prim = np.asarray(r.companion), np.asarray(r.companion_std), np.asarray(r.primary)
        lam = np.exp(grid[0] + grid[1] * np.arange(grid[2]))
        spec_rows += [[name, float(r.k2_peak), l, a, b, c] for l, a, b, c in zip(lam, comp, std, prim)]
        nodes = NODES if name.startswith("moving") else [EXTRA_NODE, (9000, 4.0, 0.0)]
        for node in nodes:
            m = match(comp, std, grid, 0.11, node)
            tm_rows.append([name, *node, m["chi2"], m["chi2_flat"], m["v"], m["v_err"], m["light"], m["vsini"]])
        mg = match(prim, np.full(grid[2], 1e-3), grid, 0.89, GIANT_NODE, vsinis=(10, 15, 20))
        tm_rows.append([name + " (giant)", *GIANT_NODE, mg["chi2"], mg["chi2_flat"], mg["v"], mg["v_err"], mg["light"], mg["vsini"]])
        vx = [x for x in tm_rows if x[0] == name and tuple(x[1:4]) == EXTRA_NODE][0][6]
        cr = cat_ratios(comp, std, grid, 0.11, vx)
        cr_rows.append([f"target extra light, {name}", cr["r1"], cr["er1"], cr["r3"], cr["er3"], *cr["ew"], *cr["eew"]])
        print(name, "done", flush=True)
        if name.startswith("moving"):
            for node in (EXTRA_NODE, (5500, 4.5, 0.0), (6500, 4.0, 0.0), GIANT_NODE):
                t = template_ratios(node, grid)
                cr_rows.append([f"BOSZ template {node[0]}/{node[1]}/{node[2]}", t["r1"], "", t["r3"], "", *t["ew"], "", "", ""])
    # the control whose extra light moves in antiphase (a likely real double-lined binary)
    sid = 1272856855736663040
    oc = O[sid]
    src = g4.fetch_gaia_dr4(sid, double=False)
    r, grid = scan(src.dataset(error_scale=1.0), oc, oc["K"], np.arange(2.0, 152.0, 2.0))
    vg = np.arange(oc["gamma"] - 50, oc["gamma"] + 50.01, 0.5)
    mc = match(np.asarray(r.companion), np.asarray(r.companion_std), grid, 0.11, EXTRA_NODE, vsinis=(10, 20, 35), vgrid=vg)
    mg = match(np.asarray(r.primary), np.full(grid[2], 1e-3), grid, 0.89, GIANT_NODE, vsinis=(15,), vgrid=vg)
    tm_rows.append([f"control {sid} extra light, K2 {r.k2_peak:.0f}", *EXTRA_NODE, mc["chi2"], mc["chi2_flat"], mc["v"], mc["v_err"], mc["light"], mc["vsini"]])
    tm_rows.append([f"control {sid} (giant)", *GIANT_NODE, mg["chi2"], mg["chi2_flat"], mg["v"], mg["v_err"], mg["light"], mg["vsini"]])
    cr = cat_ratios(np.asarray(r.companion), np.asarray(r.companion_std), grid, 0.11, mc["v"])
    cr_rows.append([f"control {sid} extra light", cr["r1"], cr["er1"], cr["r3"], cr["er3"], *cr["ew"], *cr["eew"]])
    write("extra_light_spectra.csv", ["solution", "K2", "wavelength_vacuum_A", "extra_light_deviation", "extra_light_std", "giant_deviation"], spec_rows)
    write("template_match.csv", ["spectrum", "teff", "logg", "mh", "chi2", "chi2_no_lines", "v_kms", "v_err_kms", "light", "vsini"], tm_rows)
    write("cat_ratios.csv", ["case", "r8500_8544", "err_r8500", "r8664_8544", "err_r8664", "ew8500_mA", "ew8544_mA", "ew8664_mA",
                             "err8500_mA", "err8544_mA", "err8664_mA"], cr_rows)


def step_injections():
    O = orbits()
    rows, prof = [], []
    sid = 450207237998808064
    o = O[sid]
    src, tr, bjd, v, e = load(sid)
    s = phase_s(o, bjd)
    base = src.dataset(error_scale=1.0)
    snr = snr_of(base)
    cases = [("K2 41, no offset", 41.0, 0.0, None, ()), ("K2 16, no offset", 16.0, 0.0, None, ()), ("K2 41, offset -6", 41.0, -6.0, None, ()),
             ("K2 41, S/N 17", 41.0, 0.0, 17.0, ()), ("K2 41, S/N 17, Ca II masked", 41.0, 0.0, 17.0, [(c - 4, c + 4) for c in CA]),
             ("none, S/N 17", None, 0.0, 17.0, ()), ("none, S/N 17, Ca II masked", None, 0.0, 17.0, [(c - 4, c + 4) for c in CA])]
    def measured(r, grid, gamma):
        vg = np.arange(gamma - 50, gamma + 50.01, 0.5)
        mc = match(np.asarray(r.companion), np.asarray(r.companion_std), grid, 0.11, EXTRA_NODE, vsinis=(20, 35), vgrid=vg)
        mg = match(np.asarray(r.primary), np.full(grid[2], 1e-3), grid, 0.89, GIANT_NODE, vsinis=(15,), vgrid=vg)
        cr = cat_ratios(np.asarray(r.companion), np.asarray(r.companion_std), grid, 0.11, mc["v"])
        return [mc["v"] - mg["v"], cr["r1"], cr["r3"]]

    for name, K2, dg, snr_to, mask in cases:
        b = src.dataset(error_scale=1.0, mask=mask)
        ds = injected(b, o, s, K2 or 0.0, light=0.08 if K2 else 0.0, dg=dg, snr_from=snr, snr_to=snr_to, seed=3)
        r, grid = scan(ds, o, o["K"])
        extra = measured(r, grid, o["gamma"]) if K2 and not mask else ["", "", ""]
        rows.append([sid, name, K2 or 0.0, dg, 0.08 if K2 else 0.0, snr_to or snr, "Ca II" if mask else "", float(r.k2_peak),
                     float(r.detection_peak), float(r.detection[0]), *extra])
        print(rows[-1], flush=True)
    # moving versus still, with K1 profiled, at S/N 17 in a K1 = 51.5 km/s control: a companion at K2 = 16,
    # a source that stands still 6 km/s blue of gamma, and nothing
    sid = 844176650958726144
    o = O[sid]
    src, tr, bjd, v, e = load(sid)
    s = phase_s(o, bjd)
    base = src.dataset(error_scale=1.0)
    snr = snr_of(base)
    for name, K2, dg, light in (("8% star moving at K2 16, S/N 17", 16.0, 0.0, 0.08), ("8% star standing still 6 km/s blue of gamma, S/N 17", 0.0, -6.0, 0.08),
                                ("no injection, S/N 17", 0.0, 0.0, 0.0)):
        ds = injected(base, o, s, K2, light=light, dg=dg, snr_from=snr, snr_to=17.0, seed=7)
        best = None
        for dk in np.arange(-2.0, 2.01, 0.5):
            r, grid = scan(ds, o, o["K"] + dk)
            prof += [[sid, name, o["K"] + dk, k2, ll, float(r.log_likelihood_null)] for k2, ll in zip(K2_GRID, r.log_likelihood)]
            if light > 0 and (best is None or r.log_likelihood.max() > best[0]):
                best = (float(r.log_likelihood.max()), r, grid, o["K"] + dk)
        if best is not None:
            r, grid = best[1], best[2]
            rows.append([sid, name + f", best K1 {best[3]:.2f}", K2, dg, light, 17.0, "", float(r.k2_peak), float(r.detection_peak), float(r.detection[0]),
                         *measured(r, grid, o["gamma"])])
            print(rows[-1], flush=True)
    write("injections.csv", ["source_id", "case", "K2_true", "offset_true", "light_true", "snr", "mask", "K2_peak", "D_peak", "D_at_K2_2",
                             "offset_recovered", "r8500_8544", "r8664_8544"], rows)
    write("inject_profile.csv", ["source_id", "case", "K1", "K2", "lnL", "lnL_no_extra_light"], prof)


def step_calibrate():
    O = orbits()
    src = g4.fetch_gaia_dr4(TARGET, double=False)
    o = O[TARGET]
    comp = [ab.Star("giant", light=0.89), ab.Star("extra", light=0.11)]
    orbit = ab.Orbit(period=ab.Fixed(o["P"]), k=(ab.Fixed(o["K"]), ab.Scanned(K2_GRID)), t_conj=ab.Fixed(o["tc"]), ecc=ab.Fixed(0.0))
    dis = ab.Disentangler(src.dataset(error_scale=1.0), components=comp, orbit=orbit, lsf={g4.INSTRUMENT: ab.LSF(SIG_LSF)})
    lim = dis.detection_limit(k2_true=22.0, ell2_grid=np.array([0.02, 0.04, 0.07, 0.11]), n_null=30, n_trials=6, false_alarm=0.05, seed=1)
    print(lim.summary())
    rows = [["null", 0.0, float(d)] for d in lim.null_peaks]
    rows += [["injected", float(l), float(d)] for l, ds in zip(lim.ell2_grid, lim.signal_peaks) for d in ds]
    write("calibration.csv", ["kind", "light_injected", "D_peak"], rows)


if __name__ == "__main__":
    steps = sys.argv[1:] or ["stars", "scans", "extras", "injections"]
    for st in steps:
        t0 = time.time()
        globals()["step_" + st]()
        print(f"step {st}: {time.time() - t0:.0f} s", flush=True)
