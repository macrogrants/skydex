"""Heartbeat binaries whose TESS light curves independently recover their Gaia DR4 double-lined (SB2) orbits.

For each star in STARS (11 new + 12 previously published heartbeat or eccentric variables used as a validation set):
 1. Gaia DR4: nss_two_body_orbit (SB2 solution: P, e, omega, T_periastron, K1, K2 and errors) and gaia_source (G, parallax).
    Neighbours in gaia_source within 63" (3 TESS pixels): summed flux relative to the target (dilution / blend risk).
 2. TESS: list sectors from the TESSCut sector service; download TESS-SPOC FFI light curves (PDCSAP) or, if none, QLP (SAP)
    straight from the MAST HLSP archive. QUALITY == 0, each sector normalised by its median, 200-s data binned x3.
 3. Fit the Kumar et al. (1995) equilibrium-tide model to TESS alone:
        dF/F = S [1 - 3 sin^2 i sin^2(nu + omega)] / (r/a)^3,   r/a = (1 - e^2) / (1 + e cos nu)
    with P (within 5 sigma of Gaia), T_periastron (anywhere in the orbit), e (0-0.9) and omega free, plus a per-sector offset,
    slope and amplitude scale. 27 starting points in (e, omega, T_periastron). Robust (soft-L1) least squares.
    Errors: the larger of the formal error and a leave-one-sector-out jackknife.
 4b. Gaia DR3 nss_two_body_orbit for the same sources: where DR3 gave a different period (> 1 %), refit TESS at the DR3 period
    and compare the chi^2 improvement with the DR4-period fit.
 4. Compare with Gaia: delta e, delta omega (mod 180 deg: the tidal light curve depends on sin^2(nu + omega)), delta T_periastron,
    each in units of the combined error; a rough chance-coincidence probability for a periodic signal unrelated to the orbit
    p = (2|de|/0.9) (2|dw|/180) (2|dTp|/P) (uniform e, omega, phase); mass ratio K1/K2 and M sin^3 i from the SB2 orbit.
False-positive rate of the selection used in the search (|de| < 0.03, |domega mod 180| < 10 deg, |dTp| < 0.03 P): for a periodic
signal unrelated to the orbit (uniform e in 0-0.9, omega, phase) the chance of passing all three is computed below; times the
N_SEARCHED stars fitted in the search stage (search_stage_fits.csv) it gives the expected number of chance matches.
Writes results.json, catalog.csv, plot_points.json and folds.png next to this script.
Requires numpy scipy astropy requests pandas matplotlib.
Set HB_CACHE=<dir> to keep downloaded light curves between runs (default: a fresh temporary directory).
"""
import io, json, os, tempfile, time, concurrent.futures as cf, warnings
import numpy as np, pandas as pd, requests
from astropy.io import fits
from scipy.optimize import least_squares
warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
N_SEARCHED = 64                           # SB2 stars fitted in the search stage (rows of search_stage_fits.csv)
CUTS = dict(de=0.03, domega_deg=10.0, dTp_frac=0.03)
REF_DR3_BTJD = 389.0                       # Gaia DR3 reference epoch J2016.0 as BTJD
REF_BTJD = 936.875                       # Gaia DR4 reference epoch J2017.5 as BTJD; t_periastron is relative to it
# (TIC, Gaia DR4 source_id, name, previously published heartbeat or variable? -> reference)
STARS = [
    (412390907, 5619457527024075520, "CD-22 4422", None),
    (313129381, 210392791223166208, "HD 38848", None),
    (65062000, 3055682043550500992, "HD 59378", None),
    (444059873, 1594585292441090944, "HD 137407", None),
    (294624997, 6229281413474875136, "TYC 6752-239-1", None),
    (371741633, 2013220500734511104, "TYC 3997-882-1", None),
    (270054166, 138773313912417536, "TYC 2347-583-1", None),
    (26766810, 292304861302115072, "HD 10308", None),
    (165882767, 717258271418870784, "HD 74226", None),
    (287676188, 6137442437022831232, "HD 114948", None),
    (98149548, 1835361300810421248, "HD 339939", None),
    # validation set: already published as heartbeat / eccentric variables
    (424993817, 2968089724602883968, "TYC 5927-537-1", "Kalapotharakou+2026 arXiv:2611.37910"),
    (231937440, 5571833005491699840, "TYC 7620-1150-1", "Kalapotharakou+2026 arXiv:2611.37910"),
    (27687462, 2135694482469482240, "TYC 3569-825-1", "Kalapotharakou+2026 arXiv:2611.37910"),
    (452387845, 5217027234640264704, "TYC 9207-2042-1", "Kalapotharakou+2026 arXiv:2611.37910"),
    (461247919, 6162730517266931456, "TYC 7788-113-1", "Kalapotharakou+2026 arXiv:2611.37910; Callahan+2025 arXiv:2506.14869"),
    (54846979, 5748474633734291584, "BD-10 2610", "Kalapotharakou+2026 arXiv:2611.37910"),
    (266894805, 3088690413407268864, "HD 62811", "Li+2024 arXiv:2408.01019"),
    (260711426, 6384430784850313984, "CPD-71 2740", "Li+2025 arXiv:2508.01156"),
    (317766125, 3135914227361906816, "HD 57452", "Astronomical Cardiology II (arXiv:2608.12474)"),
    (24588623, 4821916597325270272, "HD 37177", "Prsa+2022 TESS-EBs (J/ApJS/258/16)"),
    (304173956, 5246696181528642304, "HD 82126", "Zenodo doi:10.5281/zenodo.24597044 (2026-11-27): heartbeat candidate (HB:)"),   # found after first posting
    (181354846, 5525265836198300800, "CD-40 4552", "Zenodo doi:10.5281/zenodo.24698348 (2026-11-30): two-sector heartbeat candidate (HB32)"),   # found after first posting
]

# Earlier variability listings of new stars WITHOUT a heartbeat interpretation (found 2026-12-13 in a check of TESS-variability and
# pulsator catalogues: Fetherolf+2023 J/ApJS/268/4, Skarka+2022 J/A+A/666/A142, J/MNRAS/510/5743, J/ApJS/263/34, J/A+A/686/A164 and the
# compiled gamma Dor / delta Sct catalogues of Zhou, Zenodo doi:10.5281/zenodo.23609657). The TESS variability of these stars was known;
# its identification as a heartbeat matching the Gaia orbit is what is new. Fetherolf's periods are about half the orbital period.
PRIOR_VARIABILITY = {
    26766810: "double-sinusoidal TESS variable, P1 = 2.219 d (Fetherolf+2023, J/ApJS/268/4); gamma Dor in Zhou's compiled catalogue (source tag Balona); TESS radio-star sample (Wang+2024, J/A+A/686/A164)",
    313129381: "gamma Dor (Zhou 2024, RNAAS 8, 81) and delta Sct (Gootkin+2024, ApJ 972, 137) in Zhou's compiled catalogues",
    65062000: "double-sinusoidal TESS variable, P1 = 3.937 d (Fetherolf+2023, J/ApJS/268/4)",
    165882767: "double-sinusoidal TESS variable, P1 = 1.119 d (Fetherolf+2023, J/ApJS/268/4)",
}

def get(url, tries=4, ok404=False, **kw):
    for k in range(tries):
        try:
            r = requests.get(url, timeout=(30, 300), **kw)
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
            last = f"HTTP {r.status_code}: {r.text[:300]}"
        except requests.RequestException as ex: last = str(ex)
        time.sleep(10 * (k + 1))
    raise RuntimeError(f"Gaia TAP unavailable: {last}")

def hlsp(tic, sec, kind):
    s = f"{tic:016d}"; p = f"{s[0:4]}/{s[4:8]}/{s[8:12]}/{s[12:16]}"
    if kind == "spoc": return f"https://archive.stsci.edu/hlsps/tess-spoc/s{sec:04d}/target/{p}/hlsp_tess-spoc_tess_phot_{s}-s{sec:04d}_tess_v1_lc.fits"
    return f"https://archive.stsci.edu/hlsps/qlp/s{sec:04d}/{p}/hlsp_qlp_tess_ffi_s{sec:04d}-{s}_tess_v01_llc.fits"

def load_tess(tic, ra, dec, cache):
    js = get(f"https://mast.stsci.edu/tesscut/api/v0.1/sector?ra={ra}&dec={dec}&radius=0m").json()
    secs, out = sorted({int(x["sector"]) for x in js["results"]}), []
    for sec in secs:
        for kind in ("spoc", "qlp"):
            fn = os.path.join(cache, f"tic{tic}_s{sec}_{kind}.fits")
            if not os.path.exists(fn) and not os.path.exists(fn + ".404"):
                r = get(hlsp(tic, sec, kind), ok404=True)
                if r is None: open(fn + ".404", "w").close(); continue
                open(fn, "wb").write(r.content)
            if not os.path.exists(fn): continue
            with fits.open(fn) as h:
                d = h[1].data; t = np.array(d["TIME"], float); q = np.array(d["QUALITY"])
                f = np.array(d["PDCSAP_FLUX" if kind == "spoc" else "SAP_FLUX"], float)
            ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
            if ok.sum() < 200: continue
            t, f = t[ok], f[ok]
            if len(t) > 6000:
                k = len(t) // 3 * 3; t, f = t[:k].reshape(-1, 3).mean(1), f[:k].reshape(-1, 3).mean(1)
            out.append(dict(sector=sec, kind=kind, t=t, f=f / np.median(f))); break
    return secs, out

def kepler_E(M, e):
    E = M + e * np.sin(M)
    for _ in range(40): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E

def hb(t, P, Tp, e, w, S, si2):
    M = 2 * np.pi * (((t - Tp) / P) % 1); E = kepler_E(M, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    R = (1 - e * e) / (1 + e * np.cos(nu))
    return S * (1 - 3 * si2 * np.sin(nu + np.radians(w)) ** 2) / R ** 3

def fit(secs, Pg, dP, Tpg, starts=None):
    ns = len(secs); T = np.concatenate([s["t"] for s in secs]); F = np.concatenate([s["f"] for s in secs])
    I = np.concatenate([[k] * len(s["t"]) for k, s in enumerate(secs)]); tm = np.array([np.median(s["t"]) for s in secs])
    sig = np.concatenate([[1.4826 * np.median(np.abs(np.diff(s["f"]))) / np.sqrt(2)] * len(s["t"]) for s in secs])
    def model(p):
        P, Tp, e, w, S, si2 = p[:6]; off = p[6:6 + ns]; sl = p[6 + ns:6 + 2 * ns]; sc = np.r_[1.0, p[6 + 2 * ns:]]
        return sc[I] * hb(T, P, Tp, e, w, S, si2) + off[I] + sl[I] * (T - tm[I])
    res = lambda p: (F - 1 - model(p)) / sig
    lo = [Pg - dP, Tpg - 0.5 * Pg, 0, -360, -0.2, 0] + [-0.2] * ns + [-0.02] * ns + [0.2] * (ns - 1)
    hi = [Pg + dP, Tpg + 0.5 * Pg, 0.9, 360, 0.2, 1] + [0.2] * ns + [0.02] * ns + [3] * (ns - 1)
    if starts is None:
        starts = [[Pg, tp0, e0, w0, 0.002, 0.5] for e0 in (0.15, 0.35, 0.6) for w0 in (0, 60, 120)
                  for tp0 in (Tpg - 0.1 * Pg, Tpg, Tpg + 0.1 * Pg)]
    best = None
    for s0 in starts:
        p0 = list(np.clip(s0, np.array(lo[:6]) + 1e-9, np.array(hi[:6]) - 1e-9)) + [0] * ns + [0] * ns + [1] * (ns - 1)
        try: g = least_squares(res, p0, bounds=(lo, hi), loss="soft_l1", f_scale=3, x_scale="jac", max_nfev=400)
        except Exception: continue
        if best is None or g.cost < best.cost: best = g
    p = best.x; chi2 = float(np.sum(res(p) ** 2)); dof = len(F) - len(p)
    err = np.sqrt(np.clip(np.diag(np.linalg.pinv(best.jac.T @ best.jac) * chi2 / dof), 0, None))
    chi0 = 0.0
    for k in range(ns):
        m = I == k; A = np.vstack([np.ones(m.sum()), T[m] - tm[k]]).T / sig[m][:, None]
        c, *_ = np.linalg.lstsq(A, (F[m] - 1) / sig[m], rcond=None); chi0 += float(np.sum(((F[m] - 1) / sig[m] - A @ c) ** 2))
    return dict(p=p, err=err, chi2=chi2, dof=dof, dchi2=chi0 - chi2, T=T, F=F, I=I, tm=tm, model=model)

def wrap90(x): return (x + 90) % 180 - 90

def analyse(star, orb, cache, dr3):
    fn = os.path.join(cache, f"result_{star[0]}.json")
    if os.path.exists(fn) and "gaia_dr3_orbit" in json.load(open(fn)):
        out = json.load(open(fn)); out.update(name=star[2], previously_published=star[3])
    else:
        out = _analyse(star, orb, cache, dr3)
        json.dump(out, open(fn, "w"))
    out["prior_variability"] = PRIOR_VARIABILITY.get(star[0]); return out

def _analyse(star, orb, cache, dr3=None):
    tic, sid, name, ref = star
    o = orb[orb.source_id == sid].iloc[0]
    Pg, Tpg = float(o.period), REF_BTJD + float(o.t_periastron)
    dP = max(5 * float(o.period_error), 2e-4 * Pg)
    all_secs, secs = load_tess(tic, float(o.ra), float(o.dec), cache)
    out = dict(tic=tic, gaia_dr4=str(sid), name=name, previously_published=ref, G=round(float(o.phot_g_mean_mag), 2),
               ra=round(float(o.ra), 6), dec=round(float(o.dec), 6), sectors_available=all_secs,
               sectors_used=[f"{s['sector']}{s['kind'][0]}" for s in secs])
    if len(secs) < 2: out["status"] = "fewer than 2 sectors"; return out
    f = fit(secs, Pg, dP, Tpg); p, err = f["p"], f["err"]
    # leave-one-sector-out jackknife, each refit started from the full-data solution
    jk = []
    for k in range(len(secs)):
        sub = [s for j, s in enumerate(secs) if j != k]
        if len(sub) < 1: continue
        g = fit(sub, Pg, dP, Tpg, starts=[list(p[:6])])["p"]
        jk.append((g[2], wrap90(g[3] - p[3]), (g[1] - p[1] + 0.5 * p[0]) % p[0] - 0.5 * p[0]))
    jk = np.array(jk); n = len(jk)
    jsd = np.sqrt((n - 1) / n * np.sum((jk - jk.mean(0)) ** 2, axis=0))
    e_err, w_err, tp_err = max(err[2], jsd[0]), max(err[3], jsd[1]), max(err[1], jsd[2])
    d3 = dr3[dr3.source_id == sid]
    if len(d3):
        x = d3.iloc[0]; d3o = dict(solution_type=x.nss_solution_type, P_d=round(float(x.period), 6),
                                   e=None if not np.isfinite(x.eccentricity) else round(float(x.eccentricity), 4))
        if abs(float(x.period) / Pg - 1) > 0.01:
            P3 = float(x.period); Tp3 = REF_DR3_BTJD + (float(x.t_periastron) if np.isfinite(x.t_periastron) else 0.0)
            pe3 = float(x.period_error) if np.isfinite(x.period_error) else 0.0
            f3 = fit(secs, P3, max(5 * pe3, 2e-4 * P3), Tp3)
            d3o.update(tess_dchi2_at_dr3_period=round(f3["dchi2"], 1), tess_dchi2_at_dr4_period=round(f["dchi2"], 1))
    else: d3o = None
    k = np.round((p[1] - Tpg) / Pg); dTp = p[1] - (Tpg + k * Pg)
    de = p[2] - float(o.eccentricity); dw = wrap90(p[3] - float(o.arg_periastron))
    se = np.hypot(e_err, float(o.eccentricity_error)); sw = np.hypot(w_err, float(o.arg_periastron_error))
    st = np.hypot(tp_err, float(o.t_periastron_error))
    K1, K2 = float(o.semi_amplitude_primary), float(o.semi_amplitude_secondary)
    e = float(o.eccentricity); fac = 1.0361e-7 * (1 - e * e) ** 1.5 * Pg * (K1 + K2) ** 2
    pc = min(1, 2 * abs(de) / 0.9) * min(1, 2 * abs(dw) / 180) * min(1, 2 * abs(dTp) / Pg)
    mod = hb(np.linspace(0, p[0], 4000), p[0], 0, p[2], p[3], p[4], p[5])
    out.update(status="ok", n_sectors=len(secs), gaia_dr3_orbit=d3o,
        tess=dict(P_d=round(p[0], 6), e=round(p[2], 4), e_err=round(e_err, 4), omega_mod180=round(p[3] % 180, 2), omega_err=round(w_err, 2),
                  Tp_btjd=round(p[1], 5), Tp_err_min=round(tp_err * 1440, 1), amp_ppt=round(float(np.ptp(mod)) * 1000, 2),
                  sin2i_model=round(p[5], 3), dchi2=round(f["dchi2"], 1), redchi2=round(f["chi2"] / f["dof"], 2)),
        gaia=dict(P_d=round(Pg, 6), P_err=float(o.period_error), e=round(e, 4), e_err=round(float(o.eccentricity_error), 4),
                  omega_mod180=round(float(o.arg_periastron) % 180, 2), omega_err=round(float(o.arg_periastron_error), 2),
                  Tp_btjd=round(Tpg, 5), Tp_err_min=round(float(o.t_periastron_error) * 1440, 1),
                  K1_kms=round(K1, 2), K2_kms=round(K2, 2), q_K1_over_K2=round(K1 / K2, 3),
                  M1_sin3i=round(fac * K2, 3), M2_sin3i=round(fac * K1, 3), parallax_mas=round(float(o.parallax), 3)),
        match=dict(de=round(de, 4), de_sigma=round(abs(de) / se, 2), domega_deg=round(dw, 2), domega_sigma=round(abs(dw) / sw, 2),
                   dTp_min=round(dTp * 1440, 1), dTp_frac_P=round(dTp / Pg, 4), dTp_sigma=round(abs(dTp) / st, 2),
                   p_chance=float(f"{pc:.2g}")))
    # folded binned profile (reference-sector flux scale) for the plot
    T, F, I, tm = f["T"], f["F"], f["I"], f["tm"]; ns = len(secs)
    sc = np.r_[1.0, p[6 + 2 * ns:]]; off = p[6:6 + ns]; sl = p[6 + ns:6 + 2 * ns]
    y = (F - 1 - off[I] - sl[I] * (T - tm[I])) / sc[I]
    ph = ((T - p[1]) / p[0] + 0.5) % 1 - 0.5; b = np.linspace(-0.5, 0.5, 51); ix = np.digitize(ph, b)
    out["fold"] = [[round((b[j - 1] + b[j]) / 2, 3), round(float(np.median(y[ix == j])) * 1000, 3)] for j in range(1, 51) if (ix == j).sum() > 5]
    out["fold_model"] = [[round(x, 3), round(float(hb(p[1] + x * p[0], *[p[0], p[1], p[2], p[3], p[4], p[5]])) * 1000, 3)] for x in np.linspace(-0.5, 0.5, 101)]
    return out

def neighbours(sid, G, ra, dec):
    t = tap(f"""SELECT source_id, phot_g_mean_mag, DISTANCE(POINT(ra, dec), POINT({ra}, {dec}))*3600 AS sep FROM gaiadr4.gaia_source
        WHERE 1=CONTAINS(POINT(ra, dec), CIRCLE({ra}, {dec}, 63/3600.)) AND phot_g_mean_mag < {G + 6}""")
    t = t[t.source_id != sid]
    fr = float(np.sum(10 ** (-0.4 * (t.phot_g_mean_mag - G)))) if len(t) else 0.0
    br = t.sort_values("phot_g_mean_mag").head(1)
    return dict(n_within_63as=int(len(t)), flux_ratio_sum=round(fr, 4),
                brightest=None if not len(br) else dict(dG=round(float(br.phot_g_mean_mag.iloc[0] - G), 2), sep_arcsec=round(float(br.sep.iloc[0]), 1)))

def main():
    cache = os.environ.get("HB_CACHE") or tempfile.mkdtemp(prefix="hbcache_"); os.makedirs(cache, exist_ok=True)
    ids = ",".join(str(s[1]) for s in STARS)
    orb = tap(f"""SELECT o.source_id, o.solution_type, o.period, o.period_error, o.t_periastron, o.t_periastron_error, o.eccentricity,
        o.eccentricity_error, o.arg_periastron, o.arg_periastron_error, o.semi_amplitude_primary, o.semi_amplitude_secondary,
        s.ra, s.dec, s.phot_g_mean_mag, s.parallax FROM gaiadr4.nss_two_body_orbit o JOIN gaiadr4.gaia_source s ON s.source_id=o.source_id
        WHERE o.solution_type='SB2' AND o.source_id IN ({ids})""")
    assert len(orb) == len(STARS), f"expected {len(STARS)} SB2 orbits, got {len(orb)}"
    dr3 = tap(f"""SELECT source_id, nss_solution_type, period, period_error, t_periastron, eccentricity FROM gaiadr3.nss_two_body_orbit
        WHERE source_id IN ({ids})""")
    # light curves sequentially (polite to MAST), then fits in parallel
    for s in STARS:
        o = orb[orb.source_id == s[1]].iloc[0]; load_tess(s[0], float(o.ra), float(o.dec), cache)
    with cf.ProcessPoolExecutor(6) as ex:
        res = list(ex.map(analyse, STARS, [orb] * len(STARS), [cache] * len(STARS), [dr3] * len(STARS)))
    for r in res:
        if r.get("status") == "ok": r["neighbours_63as"] = neighbours(int(r["gaia_dr4"]), r["G"], r["ra"], r["dec"])
    new = [r for r in res if r["previously_published"] is None and r.get("status") == "ok"]
    val = [r for r in res if r["previously_published"] is not None and r.get("status") == "ok"]
    def summ(rs):
        return dict(n=len(rs), median_abs_de=round(float(np.median([abs(r["match"]["de"]) for r in rs])), 4),
                    median_abs_domega=round(float(np.median([abs(r["match"]["domega_deg"]) for r in rs])), 2),
                    median_abs_dTp_frac=round(float(np.median([abs(r["match"]["dTp_frac_P"]) for r in rs])), 4),
                    max_sigma=round(float(max(max(r["match"]["de_sigma"], r["match"]["domega_sigma"], r["match"]["dTp_sigma"]) for r in rs)), 2),
                    max_p_chance=max(r["match"]["p_chance"] for r in rs),
                    max_abs_de=round(float(max(abs(r["match"]["de"]) for r in rs)), 4),
                    max_abs_domega=round(float(max(abs(r["match"]["domega_deg"]) for r in rs)), 2),
                    max_abs_dTp_frac=round(float(max(abs(r["match"]["dTp_frac_P"]) for r in rs)), 4),
                    max_abs_dTp_min=round(float(max(abs(r["match"]["dTp_min"]) for r in rs)), 1))
    p_pass = (2 * CUTS["de"] / 0.9) * (2 * CUTS["domega_deg"] / 180) * (2 * CUTS["dTp_frac"])
    fp = dict(cuts=CUTS, p_pass_per_unrelated_signal=float(f"{p_pass:.2g}"), n_searched=N_SEARCHED,
              expected_chance_matches=round(p_pass * N_SEARCHED, 3),
              all_stars_pass_cuts=all(abs(r["match"]["de"]) < CUTS["de"] and abs(r["match"]["domega_deg"]) < CUTS["domega_deg"]
                                      and abs(r["match"]["dTp_frac_P"]) < CUTS["dTp_frac"] for r in new + val))
    out = dict(method=__doc__.strip().splitlines()[0], new=summ(new), validation=summ(val), false_positive=fp, stars=res)
    json.dump(out, open(os.path.join(HERE, "results.json"), "w"), indent=1)
    plot = dict(scatter_new=[[r["gaia"]["e"], r["tess"]["e"], r["tess"]["e_err"]] for r in new],
                scatter_validation=[[r["gaia"]["e"], r["tess"]["e"], r["tess"]["e_err"]] for r in val])
    json.dump(plot, open(os.path.join(HERE, "plot_points.json"), "w"))
    rows = []
    for r in new + val:
        t, g, m, nb = r["tess"], r["gaia"], r["match"], r["neighbours_63as"]
        rows.append(dict(name=r["name"], tic=r["tic"], gaia_dr4=r["gaia_dr4"], ra=r["ra"], dec=r["dec"], G=r["G"], status="new" if r in new else "previously published",
                         reference=r["previously_published"] or "", prior_variability=r.get("prior_variability") or "", sectors=" ".join(r["sectors_used"]), P_d=g["P_d"],
                         e_tess=t["e"], e_tess_err=t["e_err"], e_gaia=g["e"], e_gaia_err=g["e_err"],
                         omega_tess_mod180=t["omega_mod180"], omega_tess_err=t["omega_err"], omega_gaia_mod180=g["omega_mod180"], omega_gaia_err=g["omega_err"],
                         Tp_tess_btjd=t["Tp_btjd"], Tp_gaia_btjd=g["Tp_btjd"], dTp_min=m["dTp_min"], amp_ppt=t["amp_ppt"],
                         K1_kms=g["K1_kms"], K2_kms=g["K2_kms"], q_K1_K2=g["q_K1_over_K2"], M1_sin3i=g["M1_sin3i"], M2_sin3i=g["M2_sin3i"],
                         p_chance=m["p_chance"], neighbour_flux_ratio_63as=nb["flux_ratio_sum"],
                         gaia_dr3_orbit="" if not r["gaia_dr3_orbit"] else f'{r["gaia_dr3_orbit"]["solution_type"]} P={r["gaia_dr3_orbit"]["P_d"]}'))
    pd.DataFrame(rows).to_csv(os.path.join(HERE, "catalog.csv"), index=False)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    nr = int(np.ceil(len(new) / 5)); fig, axs = plt.subplots(nr, 5, figsize=(15, 2.8 * nr), sharex=True)
    for ax in axs.ravel()[len(new):]: ax.axis("off")
    for ax, r in zip(axs.ravel(), new):
        f, mo = np.array(r["fold"]), np.array(r["fold_model"]); z = np.median(mo[:, 1])
        ax.plot(f[:, 0], f[:, 1] - z, ".", color="#1d4ed8", ms=4); ax.plot(mo[:, 0], mo[:, 1] - z, "-", color="#64748b", lw=1)
        ax.set_title(f'{r["name"]}  P={r["gaia"]["P_d"]:.2f} d\nTESS e={r["tess"]["e"]:.3f}  Gaia e={r["gaia"]["e"]:.3f}', fontsize=8)
        ax.tick_params(labelsize=7)
    for ax in axs.ravel()[max(0, len(new) - 5):len(new)]: ax.set_xlabel("orbital phase from periastron", fontsize=8)
    for ax in axs[:, 0]: ax.set_ylabel("flux change (ppt)", fontsize=8)
    plt.tight_layout(); plt.savefig(os.path.join(HERE, "folds.png"), dpi=70)
    for r in res:
        if r.get("status") != "ok": print(r["tic"], r["name"], r.get("status")); continue
        m = r["match"]
        print(f'{r["tic"]:>10} {r["name"]:<16} {r["n_sectors"]:>2} eT={r["tess"]["e"]:.3f}±{r["tess"]["e_err"]:.3f} eG={r["gaia"]["e"]:.3f} '
              f'de={m["de_sigma"]:.1f}s dw={m["domega_deg"]:+.1f}({m["domega_sigma"]:.1f}s) dTp={m["dTp_min"]:+.0f}min({m["dTp_sigma"]:.1f}s) '
              f'pch={m["p_chance"]:.1g} amp={r["tess"]["amp_ppt"]:.1f} q={r["gaia"]["q_K1_over_K2"]} '
              f'nb={r["neighbours_63as"]["flux_ratio_sum"]} {"NEW" if r["previously_published"] is None else "known"}')
    print("new:", out["new"]); print("validation:", out["validation"]); print("false positives:", fp)

if __name__ == "__main__":
    main()
