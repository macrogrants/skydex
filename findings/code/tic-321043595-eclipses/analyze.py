"""TYC 7560-765-1 (TIC 321043595): eclipses of a Gaia DR3/DR4 spectroscopic binary.

Steps
 1. Download TESS light curves (TESS-SPOC for S3, S4, S30, S31; QLP for S97, S104), keep QUALITY == 0,
    and divide by a 1.5-day running median.
 2. Fit one trapezoid to all primary eclipses, then time each eclipse on its own and fit a linear ephemeris.
 3. Odd/even depths; search all phases for a secondary eclipse (robust medians) and fit it.
 4. Query the Gaia DR4 nss_two_body_orbit and predict when the primary and secondary eclipses should fall;
    compute the mass function.
 5. Difference images (TESSCut, 15x15 px): stack every eclipse in a sector, then fit out-minus-in with the
    out-of-eclipse image shifted to each Gaia DR3 star within 60". The out-of-eclipse reference is taken
    0.11-0.4 d from each eclipse, because a reference 1-3 d away picks up pointing drift.
Writes results.json and plot_points.json next to this script.
Requires numpy scipy astropy astroquery requests lightkurve.
"""
import io, json, os, sys, tempfile
import numpy as np, pandas as pd, requests
import lightkurve as lk
from scipy.ndimage import median_filter, shift as nshift
from scipy.optimize import minimize_scalar, least_squares
from astropy.coordinates import SkyCoord
from astropy.wcs import WCS
import astropy.units as u

HERE = os.path.dirname(os.path.abspath(__file__))
TIC, GAIA = 321043595, 5045293585782132864
RA, DEC = 43.6756293655821, -38.8275947358629
USE = {"TESS-SPOC": (3, 4, 30, 31), "QLP": (97, 104)}
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
GAIA_REF_EPOCH_BTJD = 936.875            # Gaia DR4 reference epoch J2017.5 (JD 2457936.875) as BTJD

def tap(adql):
    for k in range(4):
        try:
            r = requests.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=adql), timeout=300)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"): return pd.read_csv(io.StringIO(r.text))
        except requests.RequestException: pass
    raise RuntimeError("Gaia TAP unavailable")

def trap(x, tc, d, T14, T12):
    a = np.abs(x - tc); y = np.ones_like(x); m = a < T14 / 2
    y[m] = 1 - d * np.clip((T14 / 2 - a[m]) / max(T12, 1e-3), 0, 1); return y

def load(tmp):
    r = lk.search_lightcurve(f"TIC {TIC}"); T, F, S = [], [], []
    for i in range(len(r)):
        a = r[i].author[0]; sec = int(r[i].mission[0].split()[-1])
        if sec not in USE.get(a, ()): continue
        lc = r[i].download(download_dir=tmp).remove_nans(); lc = lc[np.asarray(lc.quality.value) == 0].normalize()
        t = np.asarray(lc.time.value, float); fl = lc.flux.value
        f = np.asarray(fl.filled(np.nan) if hasattr(fl, "filled") else fl, float)
        dt = np.median(np.diff(t)); f = f / median_filter(f, size=max(5, int(1.5 / dt) | 1), mode="nearest")
        T.append(t); F.append(f); S += [f"{a} S{sec}"] * len(t)
    t, f, S = np.concatenate(T), np.concatenate(F), np.array(S); ok = np.isfinite(f)
    return t[ok], f[ok], S[ok]

def diff_image(sec, T0, P, hw=0.045, R=60):
    from astroquery.mast import Tesscut
    from astroquery.vizier import Vizier
    c = SkyCoord(RA, DEC, unit="deg")
    h = Tesscut.get_cutouts(coordinates=c, size=15, sector=sec)[0]; d = h[1].data; w = WCS(h[2].header)
    t, fl, q = d["TIME"], d["FLUX"], d["QUALITY"]
    g = np.isfinite(t) & (q == 0) & np.all(np.isfinite(fl.reshape(len(t), -1)), 1)
    dtc = t - T0 - np.round((t - T0) / P) * P
    inw = g & (np.abs(dtc) < hw); oo = g & (np.abs(dtc) > 2.5 * hw) & (np.abs(dtc) < 0.4)
    out_img = np.median(fl[oo], 0); diff = out_img - np.median(fl[inw], 0)
    noise = 1.4826 * np.median(np.abs(fl[oo] - out_img), 0) * np.sqrt(1 / inw.sum() + 1 / oo.sum()) * 1.2533
    tx, ty = map(float, w.world_to_pixel(c)); prf = np.clip(out_img - np.median(out_img), 0, None)
    sl = (slice(int(round(ty)) - 3, int(round(ty)) + 4), slice(int(round(tx)) - 3, int(round(tx)) + 4))
    def fit(dx, dy):
        m = nshift(prf, (dy, dx), order=3, mode="constant")[sl].ravel(); y, s = diff[sl].ravel(), noise[sl].ravel()
        A = np.vstack([m, np.ones_like(m)]).T / s[:, None]; coef, *_ = np.linalg.lstsq(A, y / s, rcond=None)
        return float(np.sum((y / s - A @ coef) ** 2)), float(coef[0])
    grid = min((fit(dx, dy)[0], dx, dy) for dx in np.arange(-1.5, 1.51, 0.1) for dy in np.arange(-1.5, 1.51, 0.1))
    bra, bde = w.pixel_to_world_values(tx + grid[1], ty + grid[2])
    stars = Vizier(columns=["Source", "RA_ICRS", "DE_ICRS", "Gmag"], row_limit=-1, vizier_server="vizier.cfa.harvard.edu").query_region(c, radius=R * u.arcsec, catalog="I/355/gaiadr3")[0]
    rows = []
    for s_ in stars:
        sc = SkyCoord(s_["RA_ICRS"], s_["DE_ICRS"], unit="deg"); sx, sy = map(float, w.world_to_pixel(sc))
        chi, amp = fit(sx - tx, sy - ty)
        rows.append(dict(source_id=int(s_["Source"]), G=float(s_["Gmag"]), sep_arcsec=round(float(sc.separation(c).arcsec), 1), dchi2=round(chi - grid[0], 1),
                         implied_depth=round(amp * 10 ** (-0.4 * (11.89 - float(s_["Gmag"]))), 4)))
    rows.sort(key=lambda r: r["dchi2"])
    return dict(sector=sec, n_in=int(inw.sum()), n_out=int(oo.sum()), best_offset_arcsec=round(float(SkyCoord(bra, bde, unit="deg").separation(c).arcsec), 1),
                chi2_best=round(grid[0], 1), stars=rows)

def main():
    tmp = tempfile.mkdtemp(prefix="tic321043595_")
    t, f, S = load(tmp)
    sig = 1.4826 * np.median(np.abs(f - 1))
    P0, t00 = 11.09545, 1401.244                         # starting guess from three single-event detections
    W = np.abs(t - (t00 + np.round((t - t00) / P0) * P0)) < 0.6
    tw, fw = t[W], f[W]
    def resid(p):
        tc0, P, d, T14, T12 = p; ph = tw - (tc0 + np.round((tw - tc0) / P) * P)
        return (fw - trap(ph, 0, d, T14, T12)) / sig
    g = least_squares(resid, [t00, P0, 0.006, 0.25, 0.1], bounds=([t00 - 0.1, 11.09, 0, 0.05, 0.005], [t00 + 0.1, 11.10, 0.05, 0.6, 0.3]))
    tc0, P, d, T14, T12 = g.x

    events = []
    for n in sorted(set(np.round((t - tc0) / P).astype(int))):
        tc_g = tc0 + n * P; m = np.abs(t - tc_g) < 0.6
        if (np.abs(t[m] - tc_g) < T14 / 2).sum() < 5 or (np.abs(t[m] - tc_g) > T14 / 2).sum() < 10: continue
        ch = lambda x: (((f[m] - trap(t[m], x, d, T14, T12)) / sig) ** 2).sum()
        r = minimize_scalar(ch, bounds=(tc_g - 0.1, tc_g + 0.1), method="bounded")
        grid = np.linspace(tc_g - 0.1, tc_g + 0.1, 801); cg = np.array([ch(x) for x in grid]); within = grid[cg < r.fun + 1]
        inn = m & (np.abs(t - r.x) < T14 / 4); out = m & (np.abs(t - r.x) > T14 / 2 + 0.05)
        events.append(dict(epoch=int(n), source=str(S[m][0]), tc_btjd=round(float(r.x), 5), tc_err_d=round(float(max((within.max() - within.min()) / 2, 5e-4)), 5),
                           depth=round(float(np.median(f[out]) - np.mean(f[inn])), 5), dchi2_vs_flat=round(float((((f[m] - 1) / sig) ** 2).sum() - r.fun), 1)))
    good = [e for e in events if e["dchi2_vs_flat"] > 25]
    n_ = np.array([e["epoch"] for e in good], float); tc_ = np.array([e["tc_btjd"] for e in good]); e_ = np.array([e["tc_err_d"] for e in good])
    A = np.vstack([np.ones_like(n_), n_]).T; Wt = np.diag(1 / e_ ** 2); C = np.linalg.inv(A.T @ Wt @ A); b = C @ A.T @ Wt @ tc_
    oc = tc_ - A @ b; T0, PER = float(b[0]), float(b[1])
    odd = [e["depth"] for e in good if e["epoch"] % 2]; even = [e["depth"] for e in good if not e["epoch"] % 2]

    ph = ((t - T0) / PER) % 1; scan = []
    for p0 in np.arange(0.03, 0.97, 0.002):
        w = np.abs(((ph - p0 + 0.5) % 1) - 0.5) * PER < T14 / 2
        if w.sum() > 30:
            dd = 1 - np.median(f[w]); scan.append((dd / (1.2533 * sig / np.sqrt(w.sum())), dd, p0))
    scan.sort(reverse=True); pc = scan[0][2]; ts_g = T0 + pc * PER
    Ws = np.abs(t - (ts_g + np.round((t - ts_g) / PER) * PER)) < 0.6
    def rsec(p):
        ts, d2, T14s = p; x = t[Ws] - (ts + np.round((t[Ws] - ts) / PER) * PER)
        return (f[Ws] - trap(x, 0, d2, T14s, T14s / 2)) / sig
    gs = least_squares(rsec, [ts_g, 0.003, T14], bounds=([ts_g - 0.2, 0, 0.03], [ts_g + 0.2, 0.03, 0.5]), loss="soft_l1")
    es = np.sqrt(np.diag(np.linalg.inv(gs.jac.T @ gs.jac)))
    sec_phase = float(((gs.x[0] - T0) / PER) % 1)
    sec_dchi = float((((f[Ws] - 1) / sig) ** 2).sum() - (rsec(gs.x) ** 2).sum())
    second_best_snr = max(s for s in scan if abs(((s[2] - pc + 0.5) % 1) - 0.5) > 0.02)[0]

    o = tap(f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id={GAIA}").iloc[0]
    Pg, eg, wg = float(o.period), float(o.eccentricity), float(o.arg_periastron)
    Tp = GAIA_REF_EPOCH_BTJD + float(o.t_periastron)
    def t_at(nu):
        E = 2 * np.arctan(np.sqrt((1 - eg) / (1 + eg)) * np.tan(nu / 2)); M = (E - eg * np.sin(E)) % (2 * np.pi); return Tp + M / (2 * np.pi) * Pg
    pred = {}
    for name, nu in (("primary", np.radians(90 - wg)), ("secondary", np.radians(270 - wg))):
        tp = t_at(nu % (2 * np.pi)); k = np.round((T0 - tp) / Pg); pr = tp + k * Pg
        pred[name] = dict(predicted_btjd=round(float(pr), 3), predicted_phase=round(float(((pr - T0) / PER) % 1), 4))
    pred["primary"]["O_minus_C_d"] = round(float(((T0 - pred["primary"]["predicted_btjd"]) / PER + 0.5) % 1 - 0.5) * PER, 3)
    pred["secondary"]["observed_minus_predicted_phase"] = round(sec_phase - pred["secondary"]["predicted_phase"], 4)
    K = float(o.semi_amplitude_primary); fM = 1.0361e-7 * (1 - eg ** 2) ** 1.5 * K ** 3 * Pg
    from astroquery.mast import Catalogs
    for _k in range(5):                                     # MAST catalogue queries fail transiently
        try: tic = Catalogs.query_object(f"TIC {TIC}", radius=0.001, catalog="TIC")[0]; break
        except Exception:
            if _k == 4: raise
            import time as _t; _t.sleep(20 * (_k + 1))
    star = {k: float(tic[k]) for k in ("Tmag", "Teff", "rad", "mass", "logg", "contratio")}
    M1 = star["mass"]; M2 = float(brentq_m2(fM, M1))
    # geometry: a from Kepler; companion radius from a main-sequence relation R ~ M^0.9 (good to ~10% for 0.2-0.6 Msun)
    R1, R2 = star["rad"], M2 ** 0.9
    a_rsun = 215.032 * ((M1 + M2) * (Pg / 365.25) ** 2) ** (1 / 3)
    def overlap(dd, r1, r2):     # area of two overlapping disks, centres dd apart
        if dd >= r1 + r2: return 0.0
        if dd <= abs(r1 - r2): return np.pi * min(r1, r2) ** 2
        a1 = r1 ** 2 * np.arccos((dd ** 2 + r1 ** 2 - r2 ** 2) / (2 * dd * r1)); a2 = r2 ** 2 * np.arccos((dd ** 2 + r2 ** 2 - r1 ** 2) / (2 * dd * r2))
        return a1 + a2 - 0.5 * np.sqrt((-dd + r1 + r2) * (dd + r1 - r2) * (dd - r1 + r2) * (dd + r1 + r2))
    from scipy.optimize import brentq as _bq
    depth_c = float(d * min(1.0, (T14 / 2) / T12))      # observed central depth of the primary
    # uniform dark disk over a uniform star (no limb darkening): projected separation that blocks depth_c
    sky_sep = _bq(lambda dd: overlap(dd, R1, R2) / (np.pi * R1 ** 2) - depth_c, abs(R1 - R2) + 1e-6, R1 + R2 - 1e-6)
    r_prim = (1 - eg ** 2) / (1 + eg * np.cos(np.radians(90 - wg))) * a_rsun
    i_graze = float(np.degrees(np.arccos(sky_sep / r_prim)))
    nu_p, nu_s = np.radians(90 - wg), np.radians(270 - wg)
    sep = lambda nu: (1 - eg ** 2) / (1 + eg * np.cos(nu))
    src = tap(f"SELECT phot_g_mean_mag, bp_rp, parallax, parallax_error, phot_variable_flag FROM gaiadr4.gaia_source WHERE source_id={GAIA}").iloc[0]

    di = []
    for sec in (3, 4, 30, 31):
        for k in range(4):                                  # TESSCut returns transient 502s
            try: di.append(diff_image(sec, T0, PER)); break
            except Exception as ex:
                if k == 3: di.append(dict(sector=sec, error=str(ex)[:120]))
                else: import time as _t; _t.sleep(30 * (k + 1))

    res = dict(
        target=dict(tic=TIC, gaia=GAIA, ra=RA, dec=DEC, G=round(float(src.phot_g_mean_mag), 3), bp_rp=round(float(src.bp_rp), 3),
                    parallax_mas=round(float(src.parallax), 4), parallax_err=round(float(src.parallax_error), 4),
                    gaia_dr4_phot_variable_flag=str(src.phot_variable_flag), noise_per_point=round(float(sig), 5)),
        sectors=sorted(set(S.tolist())),
        primary=dict(T0_btjd=round(T0, 5), T0_err=round(float(np.sqrt(C[0, 0])), 5), period_d=round(PER, 7), period_err=round(float(np.sqrt(C[1, 1])), 7),
                     depth_center_model=round(float(d * min(1.0, (T14 / 2) / T12)), 5), T14_h=round(float(T14 * 24), 2), T12_h=round(float(T12 * 24), 2),
                     n_eclipses=len(good), O_minus_C_min=[round(x, 1) for x in (oc * 1440).tolist()], chi2_linear=round(float(((oc / e_) ** 2).sum()), 1), dof=len(oc) - 2,
                     depth_odd=round(float(np.mean(odd)), 5), depth_odd_err=round(float(np.std(odd) / np.sqrt(len(odd))), 5), n_odd=len(odd),
                     depth_even=round(float(np.mean(even)), 5), depth_even_err=round(float(np.std(even) / np.sqrt(len(even))), 5), n_even=len(even)),
        events=events,
        secondary=dict(phase=round(sec_phase, 5), phase_err=round(float(es[0] / PER), 5), depth=round(float(gs.x[1]), 5), depth_err=round(float(es[1]), 5),
                       T14_h=round(float(gs.x[2] * 24), 2), dchi2_vs_flat=round(sec_dchi, 1), scan_snr=round(float(scan[0][0]), 1),
                       next_best_scan_snr_elsewhere=round(float(second_best_snr), 1), ecosw_from_phase=round(float(np.pi / 2 * (sec_phase - 0.5)), 3)),
        gaia_dr4_orbit=dict(solution_type=str(o.solution_type), significance=round(float(o.significance), 2), period_d=round(Pg, 5), period_err=round(float(o.period_error), 5),
                            ecc=round(eg, 4), ecc_err=round(float(o.eccentricity_error), 4), omega_deg=round(wg, 2), omega_err=round(float(o.arg_periastron_error), 2),
                            incl_deg=round(float(o.inclination), 2), incl_err=round(float(o.inclination_error), 2), K1_kms=round(K, 2), K1_err=round(float(o.semi_amplitude_primary_error), 2),
                            gamma_kms=round(float(o.center_of_mass_velocity), 2), t_periastron_btjd=round(Tp, 3), t_periastron_err=round(float(o.t_periastron_error), 3),
                            ecosw=round(eg * np.cos(np.radians(wg)), 3), mass_function_msun=round(fM, 4), M2_msun_edge_on=round(M2, 3),
                            separation_over_a_at_primary=round(float(sep(nu_p)), 3), separation_over_a_at_secondary=round(float(sep(nu_s)), 3), predictions=pred),
        star=star,
        geometry=dict(M1_msun=M1, R1_rsun=R1, M2_msun=round(M2, 3), R2_rsun_main_sequence=round(R2, 3), a_rsun=round(a_rsun, 2),
                      central_eclipse_depth_if_dark_MS=round(float((R2 / R1) ** 2), 4), grazing_sky_separation_rsun=round(float(sky_sep), 3),
                      inclination_for_observed_depth_deg=round(i_graze, 2), note="uniform disks, dark companion, no limb darkening: a rough estimate"),
        difference_images=di)
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1)

    def binned(x, y, lo, hi, step):
        out = []
        for a in np.arange(lo, hi, step):
            m = (x >= a) & (x < a + step)
            if m.sum() >= 5: out.append([round(a + step / 2, 3), round(float((np.median(y[m]) - 1) * 100), 4), round(float(1.2533 * 1.4826 * np.median(np.abs(y[m] - np.median(y[m]))) / np.sqrt(m.sum()) * 100), 4)])
        return out
    hp = ((((t - T0) / PER) + 0.5) % 1 - 0.5) * PER * 24
    hs = ((((t - gs.x[0]) / PER) + 0.5) % 1 - 0.5) * PER * 24
    xx = np.arange(-10, 10.01, 0.1)
    pts = dict(primary=binned(hp, f, -10, 10, 0.25), secondary=binned(hs, f, -10, 10, 0.25),
               primary_model=[[round(float(x), 2), round(float((trap(np.array([x / 24]), 0, d, T14, T12)[0] - 1) * 100), 4)] for x in xx])
    json.dump(pts, open(os.path.join(HERE, "plot_points.json"), "w"))
    print(json.dumps({k: v for k, v in res.items() if k not in ("events", "difference_images")}, indent=1))
    for x in di: print(x if "error" in x else {k: x[k] for k in ("sector", "n_in", "best_offset_arcsec")} | {"target_dchi2": x["stars"][0]["dchi2"] if x["stars"][0]["source_id"] == GAIA else [s["dchi2"] for s in x["stars"] if s["source_id"] == GAIA][0],
                                                                                                                 "best_other_dchi2": min(s["dchi2"] for s in x["stars"] if s["source_id"] != GAIA)})

def brentq_m2(fM, M1):
    from scipy.optimize import brentq
    return brentq(lambda m2: m2 ** 3 / (M1 + m2) ** 2 - fM, 1e-3, 5)

if __name__ == "__main__":
    main()
