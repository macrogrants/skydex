"""TYC 5927-537-1 (TIC 424993817): a heartbeat binary whose TESS light curve independently recovers the Gaia DR4 double-lined orbit.

Steps
 1. Download TESS light curves straight from the MAST HLSP archive: TESS-SPOC FFI (S5, S6, S32; PDCSAP) and QLP (S98; SAP),
    keep QUALITY == 0, normalise each sector by its median. No detrending: the signal fills the whole 2.1-d orbit.
 2. TESS-only period: 6-harmonic Lomb-Scargle on the light curves (0.3-20 d), independent of Gaia.
 3. Fit the Kumar et al. (1995) equilibrium-tide ("heartbeat") model to TESS alone,
        dF/F = S [1 - 3 sin^2 i sin^2(nu + omega)] / (r/a)^3 ,   r/a = (1 - e^2) / (1 + e cos nu),
    with P, T_periastron, e, omega, S, sin^2 i free, plus a per-sector offset, slope and amplitude scale (QLP and SPOC
    dilute differently). Variant B adds a first orbital harmonic (reflection / Doppler beaming). Multi-start in e and omega.
    Leave-one-sector-out refits give a systematic error.
 4. Query Gaia DR4 nss_two_body_orbit (SB2 and astrometric Orbital solutions) and compare: period, e, omega, periastron time.
    Masses M sin^3 i from K1, K2. Predict conjunction times and measure the light curve there (eclipse limit).
 5. Which star? Gaia DR4 neighbours within 60"; TESSCut difference image (S32) of periastron-dip minus shoulder phases,
    fitted with the out-of-dip image shifted to each Gaia star.
 6. Context: how many of the 180 TESS heartbeat binaries in Solanki et al. (2025, J/ApJS/276/17) have P < 3 d and e > 0.2.
 7. Prior identification: the CNN heartbeat catalogue of Kalapotharakou et al. (arXiv:2611.37910, Nov 2026) lists this star.
    Its row is read from the catalogue CSV inside the arXiv source tarball and compared with the Gaia orbit.
Writes results.json and plot_points.json next to this script. Requires numpy scipy astropy astroquery requests pandas.
"""
import io, json, os, tempfile, time
import numpy as np, pandas as pd, requests
from astropy.io import fits
from astropy.timeseries import LombScargle
from scipy.optimize import least_squares
from scipy.ndimage import shift as nshift

HERE = os.path.dirname(os.path.abspath(__file__))
TIC, GAIA = 424993817, 2968089724602883968
RA, DEC = 81.82935, -20.853744
SECTORS = [(5, "spoc"), (6, "spoc"), (32, "spoc"), (98, "qlp")]
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
GAIA_REF_EPOCH_BTJD = 936.875            # Gaia DR4 reference epoch J2017.5 (JD 2457936.875) as BTJD

def get(url, tries=5, **kw):
    for k in range(tries):
        try:
            r = requests.get(url, timeout=(30, 300), **kw)
            if r.status_code == 200: return r
        except requests.RequestException: pass
        time.sleep(10 * (k + 1))
    raise RuntimeError(f"download failed: {url}")

def tap(adql):
    for k in range(5):
        try:
            r = requests.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=adql), timeout=300)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"): return pd.read_csv(io.StringIO(r.text))
        except requests.RequestException: pass
        time.sleep(10 * (k + 1))
    raise RuntimeError("Gaia TAP unavailable")

def hlsp_url(sec, kind):
    s = f"{TIC:016d}"; p = f"{s[0:4]}/{s[4:8]}/{s[8:12]}/{s[12:16]}"
    if kind == "spoc":
        return f"https://archive.stsci.edu/hlsps/tess-spoc/s{sec:04d}/target/{p}/hlsp_tess-spoc_tess_phot_{s}-s{sec:04d}_tess_v1_lc.fits"
    return f"https://archive.stsci.edu/hlsps/qlp/s{sec:04d}/{p}/hlsp_qlp_tess_ffi_s{sec:04d}-{s}_tess_v01_llc.fits"

def load(tmp):
    out = []
    for sec, kind in SECTORS:
        fn = os.path.join(tmp, f"s{sec}_{kind}.fits")
        open(fn, "wb").write(get(hlsp_url(sec, kind)).content)
        with fits.open(fn) as h:
            d = h[1].data; t = np.array(d["TIME"], float); q = np.array(d["QUALITY"])
            f = np.array(d["PDCSAP_FLUX" if kind == "spoc" else "SAP_FLUX"], float)
        ok = np.isfinite(t) & np.isfinite(f) & (q == 0); t, f = t[ok], f[ok]
        out.append(dict(sector=sec, kind=kind, t=t, f=f / np.median(f), cadence_min=float(np.median(np.diff(t)) * 1440)))
    return out

def kepler_E(M, e):
    E = M + e * np.sin(M)
    for _ in range(50): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E

def true_anom(t, P, Tp, e):
    M = 2 * np.pi * (((t - Tp) / P) % 1); E = kepler_E(M, e)
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))

def heartbeat(t, P, Tp, e, w_deg, S, sini2):
    nu = true_anom(t, P, Tp, e); R = (1 - e * e) / (1 + e * np.cos(nu))
    return S * (1 - 3 * sini2 * np.sin(nu + np.radians(w_deg)) ** 2) / R ** 3

def time_of_nu(nu, P, Tp, e):
    E = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(nu / 2)); M = (E - e * np.sin(E)) % (2 * np.pi)
    return Tp + M / (2 * np.pi) * P

class Fit:
    def __init__(self, secs, harm):
        self.secs, self.harm, self.ns = secs, harm, len(secs)
        self.T = np.concatenate([s["t"] for s in secs]); self.F = np.concatenate([s["f"] for s in secs])
        self.I = np.concatenate([[k] * len(s["t"]) for k, s in enumerate(secs)])
        self.tm = np.array([np.median(s["t"]) for s in secs])
        # per-point noise: robust point-to-point scatter of each sector
        self.sig = np.concatenate([[1.4826 * np.median(np.abs(np.diff(s["f"]))) / np.sqrt(2)] * len(s["t"]) for s in secs])
    def model(self, p, T=None, I=None):
        T = self.T if T is None else T; I = self.I if I is None else I; ns = self.ns
        P, Tp, e, w, S, si2 = p[:6]; off = p[6:6 + ns]; slope = p[6 + ns:6 + 2 * ns]; scl = np.r_[1.0, p[6 + 2 * ns:6 + 3 * ns - 1]]
        m = heartbeat(T, P, Tp, e, w, S, si2)
        if self.harm:
            a1, b1 = p[6 + 3 * ns - 1:6 + 3 * ns + 1]; ph = 2 * np.pi * (T - Tp) / P; m = m + a1 * np.cos(ph) + b1 * np.sin(ph)
        return scl[I] * m + off[I] + slope[I] * (T - self.tm[I])
    def resid(self, p): return (self.F - 1 - self.model(p)) / self.sig
    def run(self, P0, Tp0):
        ns = self.ns; best = None
        lo = [P0 - 0.002, Tp0 - 0.6, 0.0, -360, 0, 0] + [-0.05] * ns + [-0.01] * ns + [0.3] * (ns - 1) + ([-0.01, -0.01] if self.harm else [])
        hi = [P0 + 0.002, Tp0 + 0.6, 0.8, 360, 0.05, 1] + [0.05] * ns + [0.01] * ns + [2.0] * (ns - 1) + ([0.01, 0.01] if self.harm else [])
        for e0 in (0.1, 0.3, 0.5):
            for w0 in (0, 60, 120, 180, 240, 300):
                p0 = [P0, Tp0, e0, w0, 0.002, 0.5] + [0] * ns + [0] * ns + [1] * (ns - 1) + ([0, 0] if self.harm else [])
                g = least_squares(self.resid, p0, bounds=(lo, hi), loss="soft_l1", f_scale=3, x_scale="jac")
                if best is None or g.cost < best.cost: best = g
        J = best.jac; chi2 = float(np.sum(self.resid(best.x) ** 2)); dof = len(self.F) - len(best.x)
        cov = np.linalg.pinv(J.T @ J) * chi2 / dof; err = np.sqrt(np.diag(cov))
        self.p, self.err, self.chi2, self.dof = best.x, err, chi2, dof
        return best.x, err

def wrap90(x): return (x + 90) % 180 - 90       # the tidal light curve depends on sin^2(nu + omega): omega is only defined modulo 180 deg

def diff_image(sec, P, Tp, R=60):
    from astroquery.mast import Tesscut
    from astropy.coordinates import SkyCoord
    from astropy.wcs import WCS
    import astropy.units as u
    c = SkyCoord(RA, DEC, unit="deg")
    h = Tesscut.get_cutouts(coordinates=c, size=15, sector=sec)[0]; d = h[1].data; w = WCS(h[2].header)
    t, fl, q = d["TIME"], d["FLUX"], d["QUALITY"]
    g = np.isfinite(t) & (q == 0) & np.all(np.isfinite(fl.reshape(len(t), -1)), 1)
    ph = ((t - Tp) / P + 0.5) % 1 - 0.5                              # cycles from periastron
    dip = g & (np.abs(ph) < 0.03); hump = g & (np.abs(ph) > 0.10) & (np.abs(ph) < 0.20)
    out_img = np.median(fl[hump], 0); diff = out_img - np.median(fl[dip], 0)
    noise = 1.4826 * np.median(np.abs(fl[hump] - out_img), 0) * np.sqrt(1 / dip.sum() + 1 / hump.sum()) * 1.2533
    tx, ty = map(float, w.world_to_pixel(c)); prf = np.clip(out_img - np.median(out_img), 0, None)
    sl = (slice(int(round(ty)) - 3, int(round(ty)) + 4), slice(int(round(tx)) - 3, int(round(tx)) + 4))
    def fit(dx, dy):
        m = nshift(prf, (dy, dx), order=3, mode="constant")[sl].ravel(); y, s = diff[sl].ravel(), noise[sl].ravel()
        A = np.vstack([m, np.ones_like(m)]).T / s[:, None]; coef, *_ = np.linalg.lstsq(A, y / s, rcond=None)
        return float(np.sum((y / s - A @ coef) ** 2)), float(coef[0])
    grid = min((fit(dx, dy)[0], dx, dy) for dx in np.arange(-1.5, 1.51, 0.1) for dy in np.arange(-1.5, 1.51, 0.1))
    bra, bde = w.pixel_to_world_values(tx + grid[1], ty + grid[2])
    stars = tap(f"SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({RA},{DEC},{R / 3600}))")
    gt = float(stars[stars.source_id == GAIA].phot_g_mean_mag.iloc[0])
    rows = []
    for s_ in stars.itertuples():
        sc = SkyCoord(s_.ra, s_.dec, unit="deg"); sx, sy = map(float, w.world_to_pixel(sc))
        chi, amp = fit(sx - tx, sy - ty)
        rows.append(dict(source_id=int(s_.source_id), G=round(float(s_.phot_g_mean_mag), 2), sep_arcsec=round(float(sc.separation(c).arcsec), 1),
                         dchi2=round(chi - grid[0], 1), implied_amplitude=round(amp * 10 ** (-0.4 * (gt - float(s_.phot_g_mean_mag))), 4)))
    rows.sort(key=lambda r: r["dchi2"])
    return dict(sector=sec, n_dip=int(dip.sum()), n_hump=int(hump.sum()), dof=7 * 7 - 2,
                best_offset_arcsec=round(float(SkyCoord(bra, bde, unit="deg").separation(c).arcsec), 1), chi2_best=round(grid[0], 1), stars=rows)

def main():
    tmp = tempfile.mkdtemp(prefix="tic424993817_")
    secs = load(tmp)

    # 2. TESS-only period (no Gaia input)
    T = np.concatenate([s["t"] for s in secs]); F = np.concatenate([s["f"] for s in secs])
    freq = np.linspace(1 / 20, 1 / 0.3, 400000)
    pw = LombScargle(T, F, nterms=6).power(freq)
    P_ls = float(1 / freq[np.argmax(pw)])
    top = sorted(((float(pw[i]), float(1 / freq[i])) for i in np.argsort(pw)[::-1][:2000]), reverse=True)
    harmonic = lambda P: any(abs(P / P_ls - a / b) < 0.01 * a / b for a in range(1, 7) for b in range(1, 7))   # rational aliases a/b of P_ls
    alt = [x for x in top if not harmonic(x[1])][:1]

    # 4a. Gaia DR4 orbits
    nss = tap(f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id={GAIA}")
    sb2 = nss[nss.solution_type == "SB2"].iloc[0]; orb = nss[nss.solution_type != "SB2"]
    Pg, eg, wg = float(sb2.period), float(sb2.eccentricity), float(sb2.arg_periastron)
    Tpg = GAIA_REF_EPOCH_BTJD + float(sb2.t_periastron)

    # 3. heartbeat fits (TESS only; Gaia values are not used as priors, only as the starting period guess
    #    is replaced by the TESS Lomb-Scargle period)
    fits_ = {}
    for name, harm in (("pure", False), ("with_harmonic", True)):
        f_ = Fit(secs, harm); p, e_ = f_.run(P_ls, Tpg)
        fits_[name] = (f_, p, e_)
    fA, pA, eA = fits_["pure"]; fB, pB, eB = fits_["with_harmonic"]
    loo = []
    for k in range(len(secs)):
        sub = [s for j, s in enumerate(secs) if j != k]
        f_ = Fit(sub, False); p, _ = f_.run(P_ls, Tpg)
        loo.append(dict(left_out=f"S{secs[k]['sector']}", e=round(float(p[2]), 4), omega_deg=round(float(p[3]) % 180, 2), P=round(float(p[0]), 7)))

    def summ(p, e_, f_):
        n = np.round((p[1] - Tpg) / Pg)                                   # Tp is fitted near the Gaia epoch
        return dict(P_d=round(float(p[0]), 7), P_err=round(float(e_[0]), 7), T_periastron_btjd=round(float(p[1]), 5), T_periastron_err=round(float(e_[1]), 5),
                    e=round(float(p[2]), 4), e_err=round(float(e_[2]), 4), omega_deg=round(float(p[3]) % 180, 2), omega_err=round(float(e_[3]), 2),
                    S=round(float(p[4]), 6), sin2i=round(float(p[5]), 3), sin2i_err=round(float(e_[5]), 3), incl_deg=round(float(np.degrees(np.arcsin(np.sqrt(p[5])))), 1),
                    chi2=round(f_.chi2, 1), dof=f_.dof, reduced_chi2=round(f_.chi2 / f_.dof, 2),
                    sector_amplitude_scales={f"S{s['sector']}": round(float(x), 3) for s, x in zip(f_.secs, np.r_[1.0, p[6 + 2 * f_.ns:6 + 3 * f_.ns - 1]])},
                    Tp_minus_gaia_Tp_min=round(float((p[1] - (Tpg + n * Pg)) * 1440), 1))
    rA, rB = summ(pA, eA, fA), summ(pB, eB, fB)
    if fB.harm: rB["harmonic_cos_sin"] = [round(float(x), 6) for x in pB[6 + 3 * fB.ns - 1:]]
    e_sys = float(np.std([x["e"] for x in loo] + [rA["e"], rB["e"]]))
    w_all = np.array([x["omega_deg"] for x in loo] + [rA["omega_deg"], rB["omega_deg"]])
    w_sys = float(np.std(wrap90(w_all - rA["omega_deg"])))

    # 4b. masses, conjunctions, eclipse limits
    K1, K2 = float(sb2.semi_amplitude_primary), float(sb2.semi_amplitude_secondary)
    msum = 1.0361e-7 * (1 - eg ** 2) ** 1.5 * (K1 + K2) ** 3 * Pg
    M1s, M2s = msum * K2 / (K1 + K2), msum * K1 / (K1 + K2)
    asini = 1.9758e-2 * np.sqrt(1 - eg ** 2) * (K1 + K2) * Pg            # R_sun
    ap = tap(f"SELECT teff_gspphot, logg_gspphot, radius_flame, mass_flame, radius_gspphot FROM gaiadr3.astrophysical_parameters WHERE source_id={GAIA}").iloc[0]
    src = tap(f"SELECT phot_g_mean_mag, bp_rp, parallax, parallax_error, phot_variable_flag FROM gaiadr4.gaia_source WHERE source_id={GAIA}").iloc[0]
    d3 = tap(f"SELECT ruwe, non_single_star FROM gaiadr3.gaia_source WHERE source_id={GAIA}").iloc[0]
    # residual flux at the two conjunctions (TESS heartbeat-model residuals, pure fit), 2-h window
    res_ = fA.F - 1 - fA.model(pA)
    conj = {}
    for name, nu in (("primary_behind", np.radians(90 - wg)), ("secondary_behind", np.radians(270 - wg))):
        tc = time_of_nu(nu % (2 * np.pi), Pg, Tpg, eg)
        dtc = ((fA.T - tc) / Pg + 0.5) % 1 - 0.5
        m = np.abs(dtc * Pg) < 1 / 24
        conj[name] = dict(gaia_orbit_phase_from_periastron=round(float(((tc - Tpg) / Pg) % 1), 4), n_points=int(m.sum()),
                          mean_residual_pct=round(float(np.mean(res_[m]) * 100), 4), err_pct=round(float(np.std(res_[m]) / np.sqrt(m.sum()) * 100), 4))
    # calibration: the same 2-h window mean at 100 evenly spaced phases (model imperfection sets the floor)
    wm = []
    for ph0 in np.arange(0, 1, 0.01):
        dtc = ((fA.T - (Tpg + ph0 * Pg)) / Pg + 0.5) % 1 - 0.5; m = np.abs(dtc * Pg) < 1 / 24
        wm.append(float(np.mean(res_[m])))
    conj["all_phases_2h_window_mean_residual_std_pct"] = round(float(np.std(wm) * 100), 4)
    conj["all_phases_2h_window_most_negative_pct"] = round(float(np.min(wm) * 100), 4)
    # inclination at which the stars would graze each other, for R1 = R2 = R (sky separation at conjunction r = a(1-e^2)/(1+e cos nu))
    graze = {}
    for Rs in (1.5, float(ap.radius_flame) / np.sqrt(2) if np.isfinite(ap.radius_flame) else 1.6):
        out = {}
        for M in (1.3, 1.6):
            sini3 = msum / (2 * M); i_ = np.degrees(np.arcsin(min(1.0, sini3 ** (1 / 3))))
            a = asini / np.sin(np.radians(i_))
            r_min = min(a * (1 - eg ** 2) / (1 + eg * np.cos(np.radians(90 - wg))), a * (1 - eg ** 2) / (1 + eg * np.cos(np.radians(270 - wg))))
            out[f"M_each_{M}"] = dict(i_from_masses_deg=round(float(i_), 1), a_rsun=round(float(a), 2), i_min_for_eclipse_deg=round(float(np.degrees(np.arccos(min(1, 2 * Rs / r_min)))), 1))
        graze[f"R_each_{Rs:.2f}"] = out

    # 4c. outer astrometric orbit: photocentre a0 (AU) -> mass of a dark third body, for inner-binary masses 2x1.3 and 2x1.6 Msun
    from scipy.optimize import brentq
    third = []
    plx = float(src.parallax)
    for r_ in orb.itertuples():
        a0_au = float(r_.semi_major_axis) / plx
        for M12 in (2.6, 3.2):
            f3 = lambda m3: ((M12 + m3) * (float(r_.period) / 365.25) ** 2) ** (1 / 3) * m3 / (M12 + m3) - a0_au
            third.append(dict(P_outer_d=round(float(r_.period), 1), a0_au=round(a0_au, 3), M_inner_binary=M12, m3_if_dark_msun=round(float(brentq(f3, 1e-3, 50)), 2),
                              a_outer_au=round(float(((M12 + brentq(f3, 1e-3, 50)) * (float(r_.period) / 365.25) ** 2) ** (1 / 3)), 2)))

    # 5. neighbours and difference image
    nb = tap(f"SELECT source_id, phot_g_mean_mag, DISTANCE(POINT(ra,dec),POINT({RA},{DEC}))*3600 AS sep FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({RA},{DEC},{60 / 3600}))")
    oth = nb[nb.source_id != GAIA].sort_values("phot_g_mean_mag").iloc[0]
    amp_pp = float(np.ptp(heartbeat(np.linspace(0, Pg, 4000), Pg, 0, rA["e"], rA["omega_deg"], rA["S"], rA["sin2i"])))
    di = []
    for sec in (32, 5, 6):
        for k in range(4):
            try: di.append(diff_image(sec, rA["P_d"], rA["T_periastron_btjd"])); break
            except Exception as ex:
                if k == 3: di.append(dict(sector=sec, error=str(ex)[:120]))
                else: time.sleep(30 * (k + 1))

    # 6. context from Solanki et al. (2025) TESS heartbeat catalogue
    ctx = {}
    try:
        from astroquery.vizier import Vizier
        hb = Vizier(row_limit=-1, vizier_server="vizier.cfa.harvard.edu", timeout=300).get_catalogs("J/ApJS/276/17")[0].to_pandas()
        ctx = dict(n_catalogue=int(len(hb)), n_P_lt_3d=int((hb.Per < 3).sum()), n_P_lt_3d_e_gt_0p2=int(((hb.Per < 3) & (hb.e > 0.2)).sum()),
                   n_P_lt_2p5d_e_gt_0p2=int(((hb.Per < 2.5) & (hb.e > 0.2)).sum()), target_in_catalogue=bool((hb.TIC == TIC).any()),
                   max_e_for_P_lt_3d=round(float(hb[hb.Per < 3].e.max()), 3))
    except Exception as ex:
        ctx = dict(error=str(ex)[:120])

    # 7. CNN heartbeat catalogue (arXiv:2611.37910): photometric-only parameters for this star
    cnn = {}
    try:
        import tarfile
        tb = get("https://arxiv.org/e-print/2611.37910", headers={"User-Agent": "skydex-analysis-script"}).content
        tf = tarfile.open(fileobj=io.BytesIO(tb), mode="r:*")
        name = [n for n in tf.getnames() if n.endswith("heartbeat_full_catalog.csv")][0]
        cat = pd.read_csv(tf.extractfile(name))
        row = cat[cat.tic_id == TIC]
        cnn = dict(n_catalogue=int(len(cat)), listed=bool(len(row)))
        if len(row):
            x = row.iloc[0]
            cnn.update(sector=int(x.sector), P_d=round(float(x.P_days), 5), e=round(float(x.e), 4), e_minus=round(float(x["e_minus_68.27"]), 4), e_plus=round(float(x["e_plus_68.27"]), 4),
                       omega_deg=round(float(x.omega_deg), 2), incl_deg=round(float(x.i_deg), 1), M1_msun=round(float(x.M1_Msun), 3), M2_msun=round(float(x.M2_Msun), 3),
                       q_photometric=round(float(x.M2_Msun / x.M1_Msun), 3), q_gaia_rv=round(K1 / K2, 3))
    except Exception as ex:
        cnn = dict(error=str(ex)[:120])

    res = dict(
        target=dict(tic=TIC, gaia=GAIA, ra=RA, dec=DEC, G=round(float(src.phot_g_mean_mag), 3), bp_rp=round(float(src.bp_rp), 3),
                    parallax_mas=round(float(src.parallax), 4), parallax_err=round(float(src.parallax_error), 4), gaia_dr4_phot_variable_flag=str(src.phot_variable_flag),
                    gaia_dr3_ruwe=round(float(d3.ruwe), 2), gaia_dr3_non_single_star=int(d3.non_single_star),
                    dr3_teff_gspphot=round(float(ap.teff_gspphot)), dr3_logg_gspphot=round(float(ap.logg_gspphot), 2),
                    dr3_radius_flame=round(float(ap.radius_flame), 2), dr3_mass_flame=round(float(ap.mass_flame), 2)),
        sectors=[dict(sector=s["sector"], pipeline=s["kind"], n=int(len(s["t"])), cadence_min=round(s["cadence_min"], 1)) for s in secs],
        tess_only_period=dict(lomb_scargle_6_harmonics_P_d=round(P_ls, 6), next_best_unrelated_peak=[round(alt[0][1], 5), round(alt[0][0] / top[0][0], 3)] if alt else None),
        heartbeat_fit_pure=rA, heartbeat_fit_with_harmonic=rB, leave_one_sector_out=loo,
        heartbeat_systematic_spread=dict(e_std=round(e_sys, 4), omega_std_deg=round(w_sys, 2)),
        model_peak_to_peak_pct=round(amp_pp * 100, 3),
        gaia_dr4_sb2=dict(period_d=round(Pg, 6), period_err=round(float(sb2.period_error), 6), e=round(eg, 4), e_err=round(float(sb2.eccentricity_error), 4),
                          omega_deg=round(wg, 2), omega_err=round(float(sb2.arg_periastron_error), 2), T_periastron_btjd=round(Tpg, 4), T_periastron_err_d=round(float(sb2.t_periastron_error), 4),
                          K1_kms=round(K1, 2), K1_err=round(float(sb2.semi_amplitude_primary_error), 2), K2_kms=round(K2, 2), K2_err=round(float(sb2.semi_amplitude_secondary_error), 2),
                          gamma_kms=round(float(sb2.center_of_mass_velocity), 2), significance=round(float(sb2.significance), 2), n_rv_epochs=int(sb2.rv_n_good_obs_primary),
                          M1_sin3i=round(M1s, 3), M2_sin3i=round(M2s, 3), a_sini_rsun=round(float(asini), 2)),
        gaia_dr4_other_orbits=[dict(solution_type=str(r.solution_type), period_d=round(float(r.period), 2), period_err=round(float(r.period_error), 2), e=round(float(r.eccentricity), 3),
                                    e_err=round(float(r.eccentricity_error), 3), incl_deg=round(float(r.inclination), 1) if np.isfinite(r.inclination) else None,
                                    a0_mas=round(float(r.semi_major_axis), 3) if np.isfinite(r.semi_major_axis) else None, significance=round(float(r.significance), 2)) for r in orb.itertuples()],
        comparison=dict(dP_sigma=round(abs(rA["P_d"] - Pg) / float(sb2.period_error), 2),
                        de=round(rA["e"] - eg, 4), de_sigma=round(abs(rA["e"] - eg) / np.hypot(float(sb2.eccentricity_error), max(rA["e_err"], e_sys)), 2),
                        domega_deg_mod180=round(wrap90(rA["omega_deg"] - wg), 2), domega_sigma=round(abs(wrap90(rA["omega_deg"] - wg)) / np.hypot(float(sb2.arg_periastron_error), max(rA["omega_err"], w_sys)), 2),
                        dTp_min=rA["Tp_minus_gaia_Tp_min"], gaia_Tp_err_min=round(float(sb2.t_periastron_error) * 1440, 1)),
        third_body_if_dark=third, conjunctions=conj, eclipse_geometry=graze,
        neighbours=dict(n_within_60=int(len(nb) - 1), brightest_other_G=round(float(oth.phot_g_mean_mag), 2), brightest_other_sep=round(float(oth.sep), 1),
                        amplitude_needed_on_it_pct=round(amp_pp * 100 * 10 ** (0.4 * (float(oth.phot_g_mean_mag) - float(src.phot_g_mean_mag))), 1)),
        difference_images=di, solanki2025_context=ctx, cnn_catalogue_2611_37910=cnn)
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1)

    # plot points: phase-folded (hours from periastron), 20-min bins, SPOC and QLP separately; model curve
    pts = {}
    for lab, sel in (("spoc", [s for s in secs if s["kind"] == "spoc"]), ("qlp", [s for s in secs if s["kind"] == "qlp"])):
        t_ = np.concatenate([s["t"] for s in sel]); f_ = np.concatenate([s["f"] for s in sel])
        h = (((t_ - rA["T_periastron_btjd"]) / rA["P_d"] + 0.5) % 1 - 0.5) * rA["P_d"] * 24
        b = []
        for lo in np.arange(-25.5, 25.5, 1 / 3):
            m = (h >= lo) & (h < lo + 1 / 3)
            if m.sum() >= 5:
                b.append([round(lo + 1 / 6, 3), round(float((np.median(f_[m]) - 1) * 100), 4), round(float(1.2533 * 1.4826 * np.median(np.abs(f_[m] - np.median(f_[m]))) / np.sqrt(m.sum()) * 100), 4)])
        pts[lab] = b
    xx = np.linspace(-25.5, 25.5, 307)
    mm = heartbeat(rA["T_periastron_btjd"] + xx / 24, rA["P_d"], rA["T_periastron_btjd"], rA["e"], rA["omega_deg"], rA["S"], rA["sin2i"])
    pts["model"] = [[round(float(x), 3), round(float(y * 100), 4)] for x, y in zip(xx, mm - np.median(mm))]
    json.dump(pts, open(os.path.join(HERE, "plot_points.json"), "w"))
    print(json.dumps({k: v for k, v in res.items() if k != "difference_images"}, indent=1))
    for x in di:
        if "error" in x: print(x); continue
        tg = [s for s in x["stars"] if s["source_id"] == GAIA][0]
        print({k: x[k] for k in ("sector", "n_dip", "n_hump", "best_offset_arcsec", "chi2_best", "dof")}, "target", tg, "best other", [s for s in x["stars"] if s["source_id"] != GAIA][0])

if __name__ == "__main__":
    main()
