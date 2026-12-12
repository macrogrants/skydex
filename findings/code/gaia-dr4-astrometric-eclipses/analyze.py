"""Eclipses in TESS at the times predicted by Gaia DR4 astrometric binary orbits.

For each star in candidates.csv (Gaia DR4 source_id, solution_type, TIC; produced by the search stage, see search_stage_*.csv):
 1. Gaia DR4 nss_two_body_orbit (AstroSpectroSB1 / Orbital / OrbitalAlternative): P, T_periastron, e, omega, i and errors.
    Conjunctions are at true anomaly nu = 90 - omega (A) and 270 - omega (B). For purely astrometric solutions omega has a
    180-degree ambiguity, so A and B are treated symmetrically (A is not necessarily the deeper eclipse).
    Prediction errors come from 400 Monte-Carlo draws of (P, T_periastron, e, omega) from Gaia's quoted errors.
 2. TESS light curves for every sector (TESSCut sector service): TESS-SPOC FFI PDCSAP, else QLP SAP, from the MAST HLSP archive.
    QUALITY == 0. Baseline per continuous segment: cubic polynomial with iterative clipping of low points (keeps eclipses out).
 3. Blind eclipse search over the whole light curve, not only near the predictions: box filters of 0.05-1.3 d, significance
    from the empirical scatter of each box series; events need z > 7, data on both sides, and a trapezoid fit
    (mid-time, depth, duration) with depth/error > 5. Shape veto: data covering >= 50% of a window max(T14, 0.15 d) on
    each side, and median flux before and after differing by < 25% of the depth (rejects steps,
    ramps and partial events). The same search on the inverted light curve counts spurious bumps.
 4. Tests against the Gaia orbit, each with a chance probability for an eclipse signal unrelated to the orbit:
      phase      - the first eclipse falls within 3 sigma of the Gaia prediction (counted once, for the
                   conjunction with the tighter prediction):                                          q = 6 sigma_pred / P
      recurrence - eclipses repeat with a TESS period matching Gaia's within 3 sigma; for an unrelated eclipsing binary with
                   a log-uniform period between 0.3 and 1000 d (an assumption):    q = 6 sigma_P / (P ln(1000/0.3)), counted once
      separation - if both conjunctions are seen, their phase separation matches Gaia's e and omega:     q = 6 sigma_sep
    Only conjunctions whose eclipses are >= 0.5% deep with consistent durations ((max-min)/median T14 < 0.5), and not on
    the short eyeball-veto list (EYEBALL_UNUSED), enter these tests; others are listed, not used.
    p_chance is the product. 'confirmed' needs p_chance < 1e-3, no eclipse-like event off the predicted conjunctions,
    bumps < dips, TESS period and A-B separation within 3 sigma of Gaia, the deeper eclipse >= 0.5% with depths of its
    cycles agreeing (max-min < median); otherwise 'candidate'. Eclipse times off the TESS ephemeris by more than
    max(5 sigma, T14/4) are clipped iteratively before the ephemeris is fitted.
 5. Neighbours: Gaia DR4 sources within 42" (2 TESS pixels). If an eclipse is deeper than all neighbour light combined could
    produce, it must be on the target.
 6. Prior reports (see prior_reports): ExoFOP TOI/CTOI, Gaia DR4 eclipsing-binary table and classifier, SIMBAD type and
    reference titles, VizieR variable-star / eclipsing-binary catalogues within 10", Zenodo records in ZENODO_PRIOR.
    A 'confirmed' star with any prior report is listed as previously reported, not new.
Writes results.json, eclipses.csv (every timed eclipse), catalog.csv, plot_points.json and eclipses.png.
Requires numpy scipy astropy astroquery requests pandas matplotlib.
Set ECL_CACHE=<dir> to keep downloads (and a checkpoint of the per-star analysis) between runs.
"""
import glob, io, json, os, tempfile, time, warnings, concurrent.futures as cf
import numpy as np, pandas as pd, requests
from astropy.io import fits
from scipy.optimize import least_squares
warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
REF_BTJD = 936.875                        # Gaia DR4 reference epoch J2017.5 as BTJD; t_periastron is relative to it
DURS = [0.05, 0.08, 0.13, 0.2, 0.32, 0.5, 0.8, 1.3]
ZMIN, NMC = 7.0, 400
SIDE_COV_MIN, SIDE_ASYM_MAX = 0.5, 0.25    # shape veto (see refine)
DEPTH_MIN = 0.005                         # 'confirmed' needs an eclipse >= 0.5% deep: shallower ~1 d TESS dips are often systematics
T14_SPREAD_MAX = 0.5                      # eclipses of one conjunction must have consistent durations: (max-min)/median < 0.5
# Eyeball vetoes (the only manual step): conjunctions whose dips, on inspection of every eclipse aligned on its own mid-time,
# are no larger than wiggles/ramps elsewhere in the same light curve. They are listed in results.json but not used in the tests.
EYEBALL_UNUSED = {(18000700, "B"): "dips no deeper than baseline wiggles; durations inconsistent",
                  (393387739, "A"): "single dip comparable to the star's oscillations",
                  (340422326, "A"): "single dip comparable to QLP scatter",
                  (325817130, "A"): "box-like dips flanked by ramps; not separable from systematics",
                  (241100642, "B"): "0.6% dips at the noise level",
                  (326247759, "B"): "single 2% dip at the noise level"}
PRIOR_P = (0.3, 1000.0)                   # days; log-uniform period prior for an unrelated eclipsing binary (judgment call)

def get(url, tries=4, ok404=False):
    for k in range(tries):
        try:
            r = requests.get(url, timeout=(30, 300))
            if r.status_code == 200: return r
            if r.status_code == 404 and ok404: return None
        except requests.RequestException: pass
        time.sleep(5 * (k + 1))
    if ok404: return None
    raise RuntimeError(f"download failed: {url}")

def tap(adql):
    last = ""
    for k in range(5):
        try:
            r = requests.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=adql), timeout=300)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"): return pd.read_csv(io.StringIO(r.text))
            last = f"HTTP {r.status_code}: {r.text[:200]}"
        except requests.RequestException as ex: last = str(ex)
        time.sleep(10 * (k + 1))
    raise RuntimeError(f"Gaia TAP unavailable: {last}")

def hlsp(tic, sec, kind):
    s = f"{tic:016d}"; p = f"{s[0:4]}/{s[4:8]}/{s[8:12]}/{s[12:16]}"
    if kind == "spoc": return f"https://archive.stsci.edu/hlsps/tess-spoc/s{sec:04d}/target/{p}/hlsp_tess-spoc_tess_phot_{s}-s{sec:04d}_tess_v1_lc.fits"
    return f"https://archive.stsci.edu/hlsps/qlp/s{sec:04d}/{p}/hlsp_qlp_tess_ffi_s{sec:04d}-{s}_tess_v01_llc.fits"

def download(tic, ra, dec, cache):
    js = get(f"https://mast.stsci.edu/tesscut/api/v0.1/sector?ra={ra}&dec={dec}&radius=0m").json()
    got = []
    for sec in sorted({int(x["sector"]) for x in js["results"]}):
        for kind in ("spoc", "qlp"):
            fn = os.path.join(cache, f"tic{tic}_s{sec:03d}_{kind}.fits")
            if not (os.path.exists(fn) and os.path.getsize(fn) > 0) and not os.path.exists(fn + ".404"):
                r = get(hlsp(tic, sec, kind), ok404=True)
                if r is None: open(fn + ".404", "w").close(); continue
                open(fn + ".part", "wb").write(r.content); os.rename(fn + ".part", fn)
            if os.path.exists(fn) and os.path.getsize(fn) > 0: got.append((sec, kind, fn)); break
    return got

def load(kind, fn):
    with fits.open(fn) as h:
        d = h[1].data; t = np.array(d["TIME"], float); q = np.array(d["QUALITY"])
        f = np.array(d["PDCSAP_FLUX" if kind == "spoc" else "SAP_FLUX"], float)
    ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
    if ok.sum() < 200: return None
    t, f = t[ok], f[ok]; return t, f / np.median(f)

def baseline_resid(t, f):
    """Per continuous segment (split at gaps > 1 d): cubic baseline with iterative clipping of low points."""
    r = np.empty_like(f); cuts = np.r_[0, np.flatnonzero(np.diff(t) > 1.0) + 1, len(t)]
    for a, b in zip(cuts[:-1], cuts[1:]):
        if b - a < 2: r[a:b] = np.nan; continue    # a lone point after a gap cannot carry a baseline; dropped by the caller
        tt, ff = t[a:b], f[a:b]; x = (tt - tt.mean()) / max(np.ptp(tt), 1e-3); keep = np.ones(len(tt), bool)
        for _ in range(8):
            c = np.polyfit(x[keep], ff[keep], 3 if len(tt) > 50 else 1); base = np.polyval(c, x); res = ff / base - 1
            s = 1.4826 * np.median(np.abs(res[keep] - np.median(res[keep])))
            new = res > -3 * s
            # also drop points next to clipped ones (eclipse wings)
            low = np.flatnonzero(~new)
            for k in low: new[max(0, k - 3):k + 4] = False
            if (new == keep).all(): break
            keep = new
            if keep.sum() < 0.3 * len(tt): break
        r[a:b] = res
    return r

def box_events(t, r, sign=1.0):
    """Greedy box-filter event finder; returns list of (tc, dur, z, depth)."""
    y = sign * r; dt = np.median(np.diff(t)); cand = []
    cs0 = np.concatenate([[0], np.cumsum(y)])
    for D in DURS:
        if D < 2.5 * dt: continue
        grid = np.arange(t[0] + D / 2, t[-1] - D / 2, max(dt, D / 6))
        j0 = np.searchsorted(t, grid - D / 2); j1 = np.searchsorted(t, grid + D / 2); n = j1 - j0
        good = n >= 0.7 * D / dt
        if good.sum() < 30: continue
        m = np.where(good, (cs0[j1] - cs0[j0]) / np.maximum(n, 1), np.nan)
        mm = m[good]; sc = 1.4826 * np.median(np.abs(mm - np.median(mm)))
        z = -(m - np.median(mm)) / sc
        # data on both sides of the box (avoid gap/edge ramps)
        lb = np.searchsorted(t, grid - 1.5 * D); rb = np.searchsorted(t, grid + 1.5 * D)
        side = ((j0 - lb) >= 0.3 * D / dt) & ((rb - j1) >= 0.3 * D / dt)
        ok = good & side & (z > ZMIN)
        cand += [(grid[i], D, z[i], -m[i]) for i in np.flatnonzero(ok)]
    cand.sort(key=lambda x: -x[2]); ev = []
    for c in cand:
        if all(abs(c[0] - e[0]) > 0.5 * (c[1] + e[1]) + 0.1 for e in ev): ev.append(c)
    return ev

def trapezoid(t, t0, depth, T14, f12):
    T12 = np.clip(f12, 0.02, 0.5) * T14; x = np.abs(t - t0); y = np.zeros_like(t)
    full = x <= T14 / 2 - T12; ing = (x > T14 / 2 - T12) & (x < T14 / 2)
    y[full] = -depth; y[ing] = -depth * (T14 / 2 - x[ing]) / T12
    return y

def refine(t, r, tc, D):
    """Trapezoid fit in two passes: the second uses a window set by the first-pass duration (the box width can be shorter
    than the eclipse, which would time long flat-bottomed eclipses on partial data)."""
    a = _refine(t, r, tc, D, max(2.0 * D, 0.3))
    if a is None: return None
    b = _refine(t, r, a["t0"], max(a["T14"], D), max(1.5 * a["T14"] + 0.15, 0.3))
    return b if b is not None else a

def _refine(t, r, tc, D, W):
    m = np.abs(t - tc) < W
    if m.sum() < 15: return None
    tt, rr = t[m], r[m]; d0 = max(-np.min(rr), 1e-4)
    fun = lambda p: trapezoid(tt, p[0], p[1], p[2], p[3]) + p[4] + p[5] * (tt - tc) - rr
    lo = [tc - D, 0, 0.02, 0.02, -0.05, -0.05]; hi = [tc + D, 1.0, 3.0, 0.5, 0.05, 0.05]
    try: g = least_squares(fun, [tc, d0, D, 0.2, 0, 0], bounds=(lo, hi), x_scale="jac")
    except Exception: return None
    res = g.fun; s = np.std(res); dof = max(len(tt) - 6, 1)
    cov = np.linalg.pinv(g.jac.T @ g.jac) * (s ** 2) * len(tt) / dof
    err = np.sqrt(np.clip(np.diag(cov), 0, None)) * 2.0          # x2 for correlated noise
    if not (err[1] > 0 and g.x[1] / err[1] > 5 and 0.02 < g.x[2] < 0.95 * hi[2]): return None      # duration at the bound: not an eclipse
    # shape veto: flux just before and just after the eclipse must agree (steps and ramps at gaps do not), and both sides
    # must have data
    t0, T14 = g.x[0], g.x[2]; W2 = max(T14, 0.15); dt = np.median(np.diff(t))
    L = (t > t0 - T14 / 2 - W2) & (t < t0 - T14 / 2); R = (t > t0 + T14 / 2) & (t < t0 + T14 / 2 + W2)
    cov = min(L.sum(), R.sum()) * dt / W2
    asym = abs(np.median(r[L]) - np.median(r[R])) / g.x[1] if L.sum() > 3 and R.sum() > 3 else np.inf
    return dict(t0=float(t0), t0_err=float(max(err[0], 1e-4)), depth=float(g.x[1]), depth_err=float(err[1]), T14=float(T14),
                side_asym=float(min(asym, 99)), side_cov=float(cov))

def kepler_E(M, e):
    E = M + e * np.sin(M)
    for _ in range(60): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E

def t_conj(nu, P, Tp, e):
    E = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(nu / 2)); M = (E - e * np.sin(E)) % (2 * np.pi)
    return Tp + M / (2 * np.pi) * P

def conj_times(P, Tp, e, w_deg):
    """Phase (from periastron, in units of P) of conjunctions A (nu = 90 - w) and B (nu = 270 - w)."""
    wr = np.radians(w_deg)
    return ((t_conj(np.pi / 2 - wr, P, 0.0, e) / P) % 1, (t_conj(1.5 * np.pi - wr, P, 0.0, e) / P) % 1)

def analyse(row, cache):
    tic, sid = int(row["tic"]), int(row["source_id"])
    P, sP = float(row["period"]), float(row["period_error"])
    Tp, sTp = REF_BTJD + float(row["t_periastron"]), float(row["t_periastron_error"])
    e, se = float(row["eccentricity"]), float(row["eccentricity_error"])
    w, sw = float(row["arg_periastron"]), float(row["arg_periastron_error"])
    sP, sTp, se, sw = [x if np.isfinite(x) else d for x, d in ((sP, 1e-3 * P), (sTp, 0.05 * P), (se, 0.05), (sw, 10.0))]
    out = dict(tic=tic, gaia_dr4=str(sid), solution_type=row["solution_type"], G=round(float(row["phot_g_mean_mag"]), 2),
               ra=round(float(row["ra"]), 6), dec=round(float(row["dec"]), 6),
               gaia=dict(P_d=round(P, 5), P_err=round(sP, 5), e=round(e, 3), e_err=round(se, 3), omega_deg=round(w, 1), omega_err=round(sw, 1),
                         incl_deg=round(float(row["inclination"]), 2) if np.isfinite(row["inclination"]) else None,
                         Tp_btjd=round(Tp, 3), Tp_err_d=round(sTp, 3)))
    files = sorted(glob.glob(os.path.join(cache, f"tic{tic}_s*_*.fits")))
    secs = []
    for fn in files:
        kind = "spoc" if fn.endswith("_spoc.fits") else "qlp"; lc = load(kind, fn); fn = os.path.basename(fn)
        if lc: secs.append((int(fn.split("_s")[1][:3]), kind) + lc)
    out["sectors"] = [f"{s}{k[0]}" for s, k, *_ in secs]
    if not secs: out["status"] = "no light curves"; return out
    dips, bumps, n_shape_rej = [], 0, 0
    lcs = {}
    for s, kind, t, f in secs:
        r = baseline_resid(t, f); ok = np.isfinite(r); t, r = t[ok], r[ok]; lcs[s] = (t, r)
        for tc, D, z, dep in box_events(t, r):
            fit = refine(t, r, tc, D)
            if fit and fit["side_cov"] >= SIDE_COV_MIN and fit["side_asym"] < SIDE_ASYM_MAX: dips.append(dict(sector=s, z=round(float(z), 1), **fit))
            elif fit: n_shape_rej += 1
        bumps += len(box_events(t, r, sign=-1.0))
    out["n_bump_events"] = bumps; out["n_shape_rejected"] = n_shape_rej
    # Monte-Carlo Gaia predictions (seeded per star, so results do not depend on worker scheduling)
    rng = np.random.default_rng(tic)
    Pm = rng.normal(P, sP, NMC); Tm = rng.normal(Tp, sTp, NMC); em = np.clip(rng.normal(e, se, NMC), 0, 0.95); wm = rng.normal(w, sw, NMC)
    phA, phB = conj_times(P, Tp, e, w); mA, mB = conj_times(Pm, Tm, em, wm)
    sep_pred = (phB - phA) % 1; sep_mc = (mB - mA) % 1; sep_sig = float(np.std(((sep_mc - sep_pred + 0.5) % 1) - 0.5))
    events = []
    for d in dips:
        best = None
        for lab, ph, mph in (("A", phA, mA), ("B", phB, mB)):
            n = np.round((d["t0"] - Tp - ph * P) / P); tpred = Tp + (n + ph) * P
            tmc = Tm + (n + mph) * Pm; sig = float(np.sqrt(np.std(tmc - tpred) ** 2 + d["t0_err"] ** 2))
            oc = d["t0"] - tpred
            if best is None or abs(oc) / sig < abs(best["oc_d"]) / best["sig_pred_d"]:
                best = dict(conj=lab, cycle=int(n), oc_d=float(oc), sig_pred_d=sig)
        d.update(best); d["on_orbit"] = abs(d["oc_d"]) < 3 * d["sig_pred_d"]; events.append(d)
    on = [d for d in events if d["on_orbit"]]; off = [d for d in events if not d["on_orbit"]]
    q_terms, tests = [], {}
    for lab in ("A", "B"):
        ev = sorted([d for d in on if d["conj"] == lab], key=lambda d: d["t0"])
        if not ev: continue
        cyc = {}
        for d in ev:                                     # one event per cycle (keep the deepest)
            if d["cycle"] not in cyc or d["depth"] > cyc[d["cycle"]]["depth"]: cyc[d["cycle"]] = d
        ev = sorted(cyc.values(), key=lambda d: d["cycle"])
        t = dict(phase_q=min(1.0, 6 * ev[0]["sig_pred_d"] / P), n_cycles=len(ev), depth=round(float(np.median([d["depth"] for d in ev])), 4),
                                                                       T14_d=round(float(np.median([d["T14"] for d in ev])), 3))
        if len(ev) >= 2:
            # linear ephemeris with iterative clipping: an event off the ephemeris by > max(5 sigma, T14/4) is not this eclipse
            T14m = float(np.median([d["T14"] for d in ev]))
            for _ in range(5):
                n = np.array([d["cycle"] for d in ev], float); tt = np.array([d["t0"] for d in ev]); s = np.array([d["t0_err"] for d in ev])
                A = np.vstack([np.ones_like(n), n]).T / s[:, None]; c, *_ = np.linalg.lstsq(A, tt / s, rcond=None)
                res = tt - (c[0] + c[1] * n)
                if len(ev) < 3: break
                tol = np.maximum(5 * s, T14m / 4); bad = np.argmax(np.abs(res) / tol)
                if abs(res[bad]) < tol[bad]: break
                ev[bad]["on_orbit"] = False; ev[bad]["clipped"] = True; ev = [d for i, d in enumerate(ev) if i != bad]
            cov = np.linalg.pinv(A.T @ A); chi2 = float(np.sum((res / s) ** 2))
            t.update(n_cycles=len(ev), depth=round(float(np.median([d["depth"] for d in ev])), 4), T14_d=round(float(np.median([d["T14"] for d in ev])), 3))
        if len(ev) >= 2:
            T = np.array([d["T14"] for d in ev]); t["T14_spread"] = round(float((T.max() - T.min()) / np.median(T)), 2)
            t.update(P_tess=round(float(c[1]), 6), P_tess_err=round(float(np.sqrt(cov[1, 1]) * max(1, np.sqrt(chi2 / max(len(ev) - 2, 1)))), 7),
                     ephem_rms_min=round(float(np.std(res) * 1440), 1) if len(ev) > 2 else None)
            t["dP_sigma"] = round(abs(t["P_tess"] - P) / np.hypot(t["P_tess_err"], sP), 2)
            # chance that an unrelated eclipsing binary has a period this close to Gaia's: log-uniform period prior over
            # PRIOR_P (EB periods span ~0.3-1000 d), matching within 3 combined sigma
            sc = np.hypot(sP, t["P_tess_err"])
            t["recurrence_q"] = min(1.0, 6 * sc / (P * np.log(PRIOR_P[1] / PRIOR_P[0]))); t["span_cycles"] = int(ev[-1]["cycle"] - ev[0]["cycle"])
        dep = np.array([d["depth"] for d in ev]); t["depth_spread"] = round(float((dep.max() - dep.min()) / np.median(dep)), 2)
        t["first_t0"] = ev[0]["t0"]
        tests[lab] = t
    on = [d for d in events if d["on_orbit"]]; clipped = [d for d in events if d.get("clipped")]
    off = [d for d in events if not d["on_orbit"] and not d.get("clipped")]
    # only conjunctions with eclipses >= DEPTH_MIN enter the tests; shallower ones are reported only
    for k in ("A", "B"):
        if k in tests:
            tests[k]["used"] = bool(tests[k]["depth"] >= DEPTH_MIN and tests[k].get("T14_spread", 0) < T14_SPREAD_MAX and (tic, k) not in EYEBALL_UNUSED)
            if (tic, k) in EYEBALL_UNUSED: tests[k]["eyeball_veto"] = EYEBALL_UNUSED[(tic, k)]
    U = [k for k in ("A", "B") if k in tests and tests[k]["used"]]
    # phase test once: the conjunction with the tighter prediction; the other conjunction is then tested by the separation
    ph = sorted([(tests[k]["phase_q"], k) for k in U])
    if ph: q_terms.append(ph[0][0])
    rq = [tests[k]["recurrence_q"] for k in U if "recurrence_q" in tests[k]]
    if rq: q_terms.append(min(rq))                     # once: a signal at the Gaia period would repeat at both conjunctions
    if len(U) == 2:
        tA, tB = tests["A"]["first_t0"], tests["B"]["first_t0"]
        sep_obs = ((tB - tA) / P) % 1; dsep = ((sep_obs - sep_pred + 0.5) % 1) - 0.5
        tests["separation"] = dict(obs=round(float(sep_obs), 4), pred=round(float(sep_pred), 4), pred_err=round(sep_sig, 4), dsigma=round(abs(dsep) / max(sep_sig, 1e-4), 2))
        q_terms.append(min(1.0, 6 * max(sep_sig, 1e-4)))
    p = float(np.prod(q_terms)) if q_terms else 1.0
    strong_off = [d for d in off if d["depth"] > 0.3 * max([x["depth"] for x in on] or [0])]
    dmax = max([v["depth"] for k, v in tests.items() if k in ("A", "B")] or [0])
    status = ("confirmed" if (on and p < 1e-3 and not strong_off and bumps < max(1, len(events)) and dmax >= DEPTH_MIN and
                              all(v["depth_spread"] < 1.0 for k, v in tests.items() if k in ("A", "B") and v["depth"] == dmax) and
                              all(tests[k].get("dP_sigma", 0) < 3 for k in U) and
                              tests.get("separation", {}).get("dsigma", 0) < 3)
              else "candidate" if on else "no eclipse at predicted times")
    if U:                                                 # plot data: every eclipse of the deeper used conjunction vs Gaia time
        lab = max(U, key=lambda k: tests[k]["depth"]); ev = [d for d in on if d["conj"] == lab]
        W = max(2.5 * tests[lab]["T14_d"], 0.3); xs, ys = [], []
        for d in ev:
            t, r = lcs[d["sector"]]; m = np.abs(t - d["t0"]) < W; tp = d["t0"] - d["oc_d"]
            x = t[m] - tp; b = np.round(x / 0.012)                  # ~17-min bins
            for bb in np.unique(b):
                k = b == bb; xs.append(round(float(x[k].mean()), 3)); ys.append(round(float(r[m][k].mean()), 4))
        out["_plot"] = dict(conj=lab, sig_pred_d=round(float(np.median([d["sig_pred_d"] for d in ev])), 4),
                            oc_d=[round(d["oc_d"], 4) for d in ev], T14_d=tests[lab]["T14_d"], x=xs, y=ys)
    out.update(status=status, n_events=len(events), n_on_orbit=len(on), n_off_orbit=len(off), n_clipped=len(clipped), n_strong_off=len(strong_off),
               tests=tests, p_chance=float(f"{p:.2g}"),
               events=[{k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()} for d in events if d["on_orbit"] or d.get("clipped")])    # off-orbit events are only counted (n_off_orbit)
    return out

def neighbours(sid, G, ra, dec):
    t = tap(f"""SELECT source_id, phot_g_mean_mag FROM gaiadr4.gaia_source
        WHERE 1=CONTAINS(POINT(ra, dec), CIRCLE({ra}, {dec}, 42/3600.)) AND phot_g_mean_mag < {G + 7}""")
    t = t[t.source_id != sid]
    return round(float(np.sum(10 ** (-0.4 * (t.phot_g_mean_mag - G)))) if len(t) else 0.0, 4)

SIMBAD_TAP = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
SIMBAD_TITLE_RE = r"(?i)eclips|transit(?!ing exoplanet survey)|objects of interest|exoplanet candidates"   # not the mission name
SIMBAD_TARGET_LISTS = {"2023AJ....165..267H", "2012A&A...537A.147H"}   # simulations / target selection only (titles say 'transit')

def simbad(adql):
    r = requests.post(SIMBAD_TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=adql), timeout=300)
    if r.status_code != 200: raise RuntimeError(f"SIMBAD TAP: HTTP {r.status_code} {r.text[:200]}")
    return pd.read_csv(io.StringIO(r.text))

VIZIER_CATS = {"VSX": "B/vsx/vsx", "GCVS": "B/gcvs/gcvs_cat", "ASAS-SN variables": "II/366/catv2021", "Gaia DR3 EB": "I/358/veb",
               "Gaia DR3 classifier": "I/358/vclassre", "ZTF periodic (Chen+2020)": "J/ApJS/249/18", "ATLAS variables": "J/AJ/156/241",
               "WISE variables (Chen+2018)": "J/ApJS/237/28", "ASAS-SN EBs (Rowan+2022)": "J/MNRAS/517/2190",
               "TESS EBs (Prsa+2022)": "J/ApJS/258/16", "TESS EBs (Kostov+2022)": "J/ApJS/259/66", "TESS EBs J/ApJ/912/123": "J/ApJ/912/123",
               "TESS EBs J/ApJS/279/50": "J/ApJS/279/50", "TESS EBs J/AJ/167/192": "J/AJ/167/192", "TESS EBs J/ApJS/276/17": "J/ApJS/276/17",
               "OBA EBs (IJspeert+2021)": "J/A+A/652/A120", "TESS OBAF EBs (IJspeert+2024)": "J/A+A/691/A242",
               "TESS periodic variables (Fetherolf+2023)": "J/ApJS/268/4"}
VIZIER_SKIP_TABLES = {"J/ApJS/279/50/table2", "J/A+A/652/A120/oba-cat", "J/A+A/691/A242/tessobaf"}   # input target lists, not results

def retry(fn, tries=6, wait=120):
    """Call fn(); on a remote error wait and retry (the VizieR CfA mirror has short outages). Re-raises after the last try."""
    for k in range(tries):
        try: return fn()
        except Exception as e:
            if k == tries - 1: raise
            print(f"remote error ({str(e)[:80]}); retry {k + 1}/{tries - 1} in {wait} s", flush=True); time.sleep(wait)

def vizier_prior(ra, dec, add, keys):
    """Any row within 10" in the catalogues above (conservative: a neighbour's entry also counts). ATLAS 'dubious' = not variable."""
    import astropy.units as u
    from astropy.coordinates import SkyCoord
    from astroquery.vizier import Vizier
    C = SkyCoord(np.array(ra) * u.deg, np.array(dec) * u.deg)
    V = Vizier(vizier_server="vizier.cfa.harvard.edu", row_limit=-1, columns=["_RAJ2000", "_DEJ2000", "*"])
    for name, cat in VIZIER_CATS.items():
        res = lambda tl: [t for t in tl if t.meta.get("name") not in VIZIER_SKIP_TABLES]     # result tables only
        one = res(retry(lambda: Vizier(vizier_server="vizier.cfa.harvard.edu", row_limit=1, columns=["_RAJ2000", "_DEJ2000"]).get_catalogs(cat)))[0]
        sc = SkyCoord(one["_RAJ2000"][0] * u.deg, one["_DEJ2000"][0] * u.deg)
        assert sum(len(t) for t in res(retry(lambda: V.query_region(sc, radius=5 * u.arcsec, catalog=cat)))) > 0, f"VizieR sanity failed for {cat}"
        for i in range(0, len(C), 50):
            for t in retry(lambda: V.query_region(C[i:i + 50], radius=10 * u.arcsec, catalog=cat)):
                if t.meta.get("name") in VIZIER_SKIP_TABLES: continue
                if "Class" in t.colnames and cat == "J/AJ/156/241": t = t[np.array([str(c).strip() != "dubious" for c in t["Class"]])]
                if not len(t): continue
                j, sep, _ = SkyCoord(np.array(t["_RAJ2000"]) * u.deg, np.array(t["_DEJ2000"]) * u.deg).match_to_catalog_sky(C[i:i + 50])
                for jj in set(j[sep < 10 * u.arcsec]): add(keys[i + jj], f"VizieR: {name} ({t.meta.get('name')})")

# Zenodo data records that list eclipsing binaries or eclipse candidates (Gaia DR3 source_ids are identical to DR4 for these stars).
# Found by an API sweep of Gaia/TESS binary and variable-star records published since 2025-06 (scripts/zenodo_sweep.py in the search
# stage: all versions, 8 queries, 2617 records, every csv/txt/json/tex table and zip member read; 2026-12-13), after a follow-up pointed
# out the first one. Only result tables count (input target lists, prediction lists and rejected rows do not).
# (record, file, member inside a zip or None, Gaia source_id column, TIC column, row filter, rows kept = sanity check)
# 'TEXT' = 'TIC <n> , name, <gaia id>, ..., class' text catalogues; the filter is then a regex on the class field.
_SB1, _EDGE, _EXO = "gaia_tess_eclipsing_sb1_survey_v2.0.0", "gaia-dr3-edge-on-orbits-tess-eclipses-v1.5.0", "Exo-Spectra-exo-spectra-02322aa/catalogs"
ZENODO_PRIOR = [
    (24677051, "lp_keeps.csv", None, "source_id", None, None, 736),             # long-period Gaia DR3 orbits, eclipses in ASAS-SN/ZTF
    (24597044, "keeps.csv", None, "source_id", "TIC", None, 98),                 # 98 Gaia DR3 SBs tied to TESS by orbital phase
    (24547891, "tess_gaia_dr3_predictions_v1.zip", "tess_gaia_dr3_predictions_v1/eclipsing_systems.csv", "Gaia_DR3", "TIC", None, 127),
    (24881307, "paper5_bh_audits_ebs_zenodo_24881307.zip", "tables/table_dark_ebs_full.csv", "gaia_dr4_source_id", "tic_id", None, 69),
    (24094643, "prizmic_tess_ebs_zenodo_v1.zip", "tables/table1_new_ebs.csv", None, "tic", None, 24),
    (24874720, "new_eclipsing_binaries_53.csv", None, "gaia_dr4_source_id", "tic", None, 53),     # Gaia DR4 edge-on orbits x TESS, v1-v5
    (24876885, "new_eclipsing_binaries_confirmed.csv", None, "gaia_dr4_source_id", "tic", None, 156),
    (24876885, "eclipsing_binary_candidates_flagged.csv", None, "gaia_dr4_source_id", "tic", None, 26),
    (24890386, "stage7e_vetting64.csv", None, "gaia_dr4_source_id", "tic", ("class", ("confirmed", "flagged")), 60),
    (24923266, "stage8_vetting.csv", None, "gaia_dr4_source_id", "tic", ("class", ("confirmed", "flagged")), 292),
    (23986126, f"{_SB1}.zip", f"{_SB1}/paper/products/table2_systems.csv", "source", "tic", None, 90),   # Gaia DR3 SB1 x TESS
    (23986126, f"{_SB1}.zip", f"{_SB1}/online/P2_online_unconfirmed_candidates.csv", "source", "tic", None, 115),
    (24025988, f"{_EDGE}.zip", f"{_EDGE}/rule_results/classification.csv", "source_id", None, ("classification", ("established", "candidate")), 8),
    (23351697, "eclipses-by-appointment-2026-10-14-paper-2.zip", "paper/tables/objects.csv", None, "TIC", None, 140),
    (24842129, "objects.csv", None, "gaia_dr3_source_id", "tic", None, 33),
    (19057921, "NewVar_AF50w_R4.csv", None, "TEXT", "TEXT", ("text", r"(^|[_+*])(EA|EB|EW|KEB)"), 5953),   # TESS A-F variables, EB classes
    (23609657, "EB_Pul_Catalogz_Full.csv", None, "TEXT", "TEXT", None, 3955),     # EBs with pulsating components
    (23609657, "GDOR_Catalogz_V13.csv", None, "TEXT", "TEXT", None, 67292),        # compiled gamma Dor stars (literature)
    (23609657, "DSCT_Catalogz_V13.csv", None, "TEXT", "TEXT", None, 153321),       # compiled delta Sct stars (literature)
    (20481440, "NEW_ONLY_eb_candidates_v8.csv", None, None, "ticid", None, 983),
    (24445815, "Exo-Spectra/exo-spectra-exo-spectra-v2.0.zip", f"{_EXO}/new-eclipsing-binaries-2026/eclipsing_binaries.csv", "gaia_dr3", "tic", None, 9),
    (24445815, "Exo-Spectra/exo-spectra-exo-spectra-v2.0.zip", f"{_EXO}/eb-deep-band-2026/eb_catalog.csv", None, "tic", ("status", ("retained",)), 20),
    (24440416, "occulta_candidates.csv", None, None, "id", ("class", ("eclipsing-binary candidate",)), 249),
]

def zenodo_table(raw, sid, tic, keep):
    """-> (Gaia source_ids, TICs, number of rows kept) of one table."""
    import re
    if sid == "TEXT":
        rows = [l for l in raw.decode("utf8", "replace").splitlines() if re.match(r"\s*TIC\s*\d+", l)]
        if keep: rows = [l for l in rows if re.search(keep[1], l.rsplit(",", 1)[-1].strip())]
        g = {int(m) for l in rows for m in re.findall(r"(?<![\d.])\d{15,19}(?![\d.])", l)}
        return g, {int(re.match(r"\s*TIC\s*(\d+)", l).group(1)) for l in rows}, len(rows)
    t = pd.read_csv(io.BytesIO(raw))
    if keep: t = t[t[keep[0]].isin(keep[1])]
    num = lambda c: set(pd.to_numeric(t[c], errors="coerce").dropna().astype("int64")) if c else set()
    return num(sid), num(tic), len(t)

def zenodo_prior(sids, tics, add):
    import zipfile
    cache = os.environ.get("ECL_CACHE")
    meta = {}
    for rid, fn, member, col, tcol, keep, nrows in ZENODO_PRIOR:
        if rid not in meta: meta[rid] = get(f"https://zenodo.org/api/records/{rid}").json()
        m = meta[rid]
        path = os.path.join(cache, f"zenodo_{rid}_{fn.replace('/', '_')}") if cache else None
        if path and os.path.exists(path): raw = open(path, "rb").read()
        else:
            raw = get([x for x in m["files"] if x["key"] == fn][0]["links"]["self"]).content
            if path: open(path, "wb").write(raw)
        if member: raw = zipfile.ZipFile(io.BytesIO(raw)).read(member)
        g, T, n = zenodo_table(raw, col, tcol, keep)
        assert n == nrows and (g or T), f"Zenodo {rid} {member or fn}: {n} rows kept, expected {nrows}"
        who = m["metadata"]["creators"][0]["name"].split(",")[0]
        lab = f"Zenodo: {who}, doi:10.5281/zenodo.{rid} ({m['metadata']['publication_date']})"
        for sid in sorted(set(sids) & g): add(sid, lab)
        for tic in sorted(set(tics) & T): add(("tic", tic), lab)

def prior_reports(tics, sids, ra, dec):
    """Earlier reports of variability/eclipses/transits: ExoFOP TOI/CTOI, Gaia DR4 vari_eclipsing_binary and classifier ECL,
    SIMBAD object types and reference titles, VizieR variable-star and eclipsing-binary catalogues, Zenodo data records. Each source is
    sanity-checked on a known object first."""
    out = {}
    add = lambda k, v: out.setdefault(k, []).append(v)
    vizier_prior(ra, dec, add, sids)
    zenodo_prior(sids, tics, add)
    toi = get("https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=pipe").text
    ctoi = get("https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=ctoi&output=pipe").text
    toi_t = {int(l.split("|")[0]) for l in toi.splitlines()[1:] if l.split("|")[0].strip().isdigit()}
    ctoi_t = {int(l.split("|")[0]) for l in ctoi.splitlines()[1:] if l.split("|")[0].strip().isdigit()}
    assert 150428135 in toi_t and len(ctoi_t) > 1000, "ExoFOP lists incomplete"                    # TOI-700
    for t in tics:
        if t in toi_t: add(("tic", t), "ExoFOP: TOI")
        elif t in ctoi_t: add(("tic", t), "ExoFOP: CTOI")
    ids = ",".join(map(str, sids))
    k = tap("SELECT TOP 1 source_id FROM gaiadr4.vari_eclipsing_binary").source_id.iloc[0]
    assert len(tap(f"SELECT source_id FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN ({k}, 1)")) == 1
    for sid in tap(f"SELECT source_id FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN ({ids})").source_id:
        add(int(sid), "Gaia DR4: vari_eclipsing_binary")
    c = tap(f"SELECT source_id, classifier_name, classifier_best_class_name FROM gaiadr4.vari_classifier_result WHERE source_id IN ({ids})")
    for x in c[c.classifier_best_class_name.isin(["ECL", "ELL"])].itertuples():
        add(int(x.source_id), f"Gaia DR4: classifier {x.classifier_best_class_name} ({x.classifier_name})")
    VAR_OTYPES = ("EB*", "Al*", "bL*", "WU*", "El*", "V*", "Pu*", "Ro*", "Pl", "Pl?")
    def otypes(oids):
        return simbad(f"SELECT oidref, otype FROM otypes WHERE oidref IN ({','.join(map(str, oids))})")
    aiphe = simbad("SELECT b.oid FROM ident i JOIN basic b ON b.oid=i.oidref WHERE i.id = 'V* AI Phe'").oid.iloc[0]
    assert "EB*" in set(otypes([aiphe]).otype), "SIMBAD sanity (AI Phe is EB*)"
    idt = []
    for i in range(0, len(sids), 100):
        q = ",".join(f"'Gaia DR3 {x}'" for x in sids[i:i + 100])
        idt.append(simbad(f"SELECT i.id, b.oid, b.main_id FROM ident i JOIN basic b ON b.oid=i.oidref WHERE i.id IN ({q})"))
    idt = pd.concat(idt); idt["sid"] = idt.id.str.replace("Gaia DR3 ", "").astype("int64")
    names = {int(x.sid): " ".join(str(x.main_id).split()) for x in idt.itertuples()}
    if len(idt):
        ot = otypes(idt.oid); ot = ot[ot.otype.str.strip().isin(VAR_OTYPES)].merge(idt, left_on="oidref", right_on="oid")
        for x in ot.itertuples(): add(x.sid, f"SIMBAD: otype {x.otype.strip()} ({x.main_id})")
    if len(idt):
        refs = simbad(f"SELECT h.oidref, r.bibcode, r.title FROM has_ref h JOIN ref r ON r.oidbib=h.oidbibref WHERE h.oidref IN ({','.join(map(str, idt.oid))})")
        refs = refs[refs.title.str.contains(SIMBAD_TITLE_RE, na=False) & ~refs.bibcode.isin(SIMBAD_TARGET_LISTS)]
        for x in refs.merge(idt, left_on="oidref", right_on="oid").itertuples():
            add(x.sid, f"SIMBAD ref: {x.bibcode} ({x.main_id})")
    return out, names

def figure(new, plots, n=30):
    """eclipses.png: the n new systems with the smallest p_chance; every eclipse of the deeper conjunction, x = time from the
    Gaia-predicted conjunction (days), shaded = Gaia +-1 sigma prediction."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    sel = sorted([r for r in new if r["tic"] in plots], key=lambda r: r["p_chance"])[:n]
    nc = 6; nr = int(np.ceil(len(sel) / nc)); fig, axs = plt.subplots(nr, nc, figsize=(2.6 * nc, 2.0 * nr), squeeze=False)
    for ax, r in zip(axs.flat, sel):
        p = plots[r["tic"]]; sig = p["sig_pred_d"]; T = max(p["T14_d"], 0.1)
        lo, hi = min(p["oc_d"]) - 1.5 * T, max(p["oc_d"]) + 1.5 * T
        if sig < 3 * T: lo, hi = min(lo, -1.3 * sig), max(hi, 1.3 * sig)
        ax.axvspan(-sig, sig, color="#cfe0f3", zorder=0); ax.axvline(0, color="#3b75af", lw=0.6)
        ax.plot(p["x"], p["y"], ".", ms=1.2, color="k"); ax.set_xlim(lo, hi)
        ax.set_title(f"TIC {r['tic']}  P={r['gaia']['P_d']:.2f} d  n={r['tests'][p['conj']]['n_cycles']}", fontsize=7)
        ax.tick_params(labelsize=6)
    for ax in axs.flat[len(sel):]: ax.axis("off")
    fig.supxlabel("days from Gaia DR4 predicted conjunction (shaded: Gaia 1 sigma)", fontsize=8); fig.supylabel("relative flux - 1", fontsize=8)
    plt.tight_layout(); plt.savefig(os.path.join(HERE, "eclipses.png"), dpi=110); plt.close()
    return [r["tic"] for r in sel]

def main():
    cache = os.environ.get("ECL_CACHE") or tempfile.mkdtemp(prefix="eclcache_"); os.makedirs(cache, exist_ok=True)
    cand = pd.read_csv(os.path.join(HERE, "candidates.csv"), dtype={"source_id": "int64", "tic": "int64"})
    orb = []
    for i in range(0, len(cand), 300):
        ids = ",".join(map(str, cand.source_id.iloc[i:i + 300]))
        orb.append(tap(f"""SELECT o.source_id, o.solution_type, o.period, o.period_error, o.t_periastron, o.t_periastron_error, o.eccentricity,
            o.eccentricity_error, o.arg_periastron, o.arg_periastron_error, o.inclination, s.ra, s.dec, s.phot_g_mean_mag
            FROM gaiadr4.nss_two_body_orbit o JOIN gaiadr4.gaia_source s ON s.source_id=o.source_id
            WHERE o.solution_type IN ('AstroSpectroSB1','Orbital','OrbitalAlternative') AND o.source_id IN ({ids})"""))
    orb = pd.concat(orb).merge(cand, on=["source_id", "solution_type"])     # a source can have several solution types
    assert len(orb) == len(cand), f"{len(cand)} candidates but {len(orb)} astrometric orbits"
    with cf.ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda r: download(int(r.tic), float(r.ra), float(r.dec), cache), orb.itertuples()))
    # Checkpoint of the per-star analysis in the cache, keyed by the analysis code (this file up to the prior-report section) and
    # the inputs, so that a remote outage in the prior-report step does not cost the whole run.
    import hashlib, pickle
    src = open(__file__).read(); src = src[:src.index("SIMBAD_TAP = ")]
    key = hashlib.sha256((src + open(os.path.join(HERE, "candidates.csv")).read()).encode()).hexdigest()[:16]
    ckpt = os.path.join(cache, f"analysis_{key}.pkl")
    if os.path.exists(ckpt): res, nb = pickle.load(open(ckpt, "rb"))
    else:
        with cf.ProcessPoolExecutor(6) as ex:
            res = list(ex.map(analyse, [r._asdict() for r in orb.itertuples(index=False)], [cache] * len(orb)))
        with cf.ThreadPoolExecutor(4) as ex:
            nb = list(ex.map(lambda r: neighbours(int(r["gaia_dr4"]), r["G"], r["ra"], r["dec"]), res))
        pickle.dump((res, nb), open(ckpt, "wb"))
    for r, x in zip(res, nb):
        r["neighbour_flux_ratio_42as"] = x
        dmax = max([v["depth"] for k, v in r.get("tests", {}).items() if k in ("A", "B")] or [0])
        r["deepest_on_orbit_depth"] = dmax
        r["too_deep_for_neighbours"] = bool(dmax > x / (1 + x)) if dmax else None
    prior, names = prior_reports([r["tic"] for r in res], [int(r["gaia_dr4"]) for r in res], [r["ra"] for r in res], [r["dec"] for r in res])
    for r in res:
        r["simbad_name"] = names.get(int(r["gaia_dr4"]))
        r["prior_reports"] = list(dict.fromkeys(prior.get(int(r["gaia_dr4"]), []) + prior.get(("tic", r["tic"]), [])))   # one entry per source
        r["new"] = r["status"] == "confirmed" and not r["prior_reports"]
    st = pd.Series([r["status"] for r in res]).value_counts().to_dict()
    conf = [r for r in res if r["new"]]
    prev = [r for r in res if r["status"] in ("confirmed", "candidate") and r["prior_reports"]]
    candi = [r for r in res if r["status"] == "candidate" and not r["prior_reports"]]
    summ = dict(n_input=len(res), status_counts=st, expected_chance_confirmed=round(float(sum(r["p_chance"] for r in conf)), 4),
                n_two_conjunctions_confirmed=sum("separation" in r["tests"] for r in conf),
                n_recurrence_confirmed=sum(any(r["tests"].get(k, {}).get("n_cycles", 0) >= 2 for k in "AB") for r in conf),
                n_too_deep_for_neighbours_confirmed=sum(bool(r["too_deep_for_neighbours"]) for r in conf),
                n_previously_reported=len(prev), n_previously_reported_confirmed=sum(r["status"] == "confirmed" for r in prev),
                prior_report_reasons=pd.Series([x.split(":")[0] for r in prev for x in r["prior_reports"]]).value_counts().to_dict())
    plots = {r["tic"]: r.pop("_plot") for r in res if "_plot" in r}
    ev = pd.DataFrame([dict(tic=r["tic"]) | e for r in res for e in r.pop("events", [])])   # every timed eclipse -> eclipses.csv
    ev.to_csv(os.path.join(HERE, "eclipses.csv"), index=False)
    json.dump(dict(method=__doc__.strip().splitlines()[0], summary=summ, stars=res), open(os.path.join(HERE, "results.json"), "w"), separators=(",", ":"))
    shown = figure([r for r in conf], plots)
    rows = []
    for r in conf + candi + prev:
        g, ts = r["gaia"], r["tests"]
        rows.append(dict(status=r["status"] + (" (previously reported)" if r["prior_reports"] else ""), name=r["simbad_name"] or "", tic=r["tic"], gaia_dr4=r["gaia_dr4"], solution_type=r["solution_type"], ra=r["ra"], dec=r["dec"], G=r["G"],
                         P_gaia=g["P_d"], P_gaia_err=g["P_err"], e=g["e"], omega=g["omega_deg"], incl=g["incl_deg"],
                         depth_A=ts.get("A", {}).get("depth"), T14_A=ts.get("A", {}).get("T14_d"), cycles_A=ts.get("A", {}).get("n_cycles"),
                         depth_B=ts.get("B", {}).get("depth"), T14_B=ts.get("B", {}).get("T14_d"), cycles_B=ts.get("B", {}).get("n_cycles"),
                         P_tess=ts.get("A", {}).get("P_tess") or ts.get("B", {}).get("P_tess"),
                         sep_obs=ts.get("separation", {}).get("obs"), sep_pred=ts.get("separation", {}).get("pred"), sep_pred_err=ts.get("separation", {}).get("pred_err"),
                         p_chance=r["p_chance"], n_off_orbit=r["n_off_orbit"], neighbour_flux_ratio_42as=r["neighbour_flux_ratio_42as"],
                         too_deep_for_neighbours=r["too_deep_for_neighbours"], prior_reports="; ".join(r["prior_reports"]), sectors=" ".join(r["sectors"])))
    pd.DataFrame(rows).sort_values(["status", "p_chance"]).to_csv(os.path.join(HERE, "catalog.csv"), index=False)
    sep = [[r["tests"]["separation"]["pred"], r["tests"]["separation"]["obs"], r["tests"]["separation"]["pred_err"]] for r in conf if "separation" in r["tests"]]
    rec = [[r["gaia"]["P_d"], max(v.get("P_tess", 0) or 0 for k, v in r["tests"].items() if k in "AB")] for r in conf
           if any(r["tests"].get(k, {}).get("P_tess") for k in "AB")]
    json.dump(dict(separation=sep, recurrence=rec, eclipses={t: plots[t] for t in shown}),
              open(os.path.join(HERE, "plot_points.json"), "w"))
    print(json.dumps(summ, indent=1))

if __name__ == "__main__":
    main()
