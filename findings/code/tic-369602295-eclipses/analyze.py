"""Reproduce the TIC 369602295 (TYC 8036-594-1) long-period eclipse finding from public data.

1. TESS S29 (TESS-SPOC + QLP): one 14.7%-deep, ~2.3 d eclipse; symmetric mid-time; template.
2. All other TESS sectors (S2, S3, S69, S96, S103, S104): no eclipse in the covered data.
3. ASAS-SN Sky Patrol V3: target + 4 comparison stars; 2017 and 2023 events fit with the TESS template.
4. Period from three epochs; alias test P = (t2020 - t2017)/n against all TESS + ASAS-SN normal nights.
5. Gaia DR4 nss_two_body_orbit: predicted primary-eclipse time, mass function, implied companion mass.
6. TIC + Gaia DR4 stellar parameters; TESSCut difference image of the S29 eclipse; orbit geometry at both eclipses.
Writes results.json and plot_points.json next to this script.  Requires numpy scipy astropy astroquery requests lightkurve.
"""
import io, json, os, time, warnings
import numpy as np, pandas as pd, requests
from scipy.interpolate import interp1d
from scipy.optimize import minimize_scalar
from astropy.time import Time
import lightkurve as lk
warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
TIC, GAIA = 369602295, 4930775945056193792
AV3 = "https://asassn-v3.ifa.hawaii.edu/v3"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
ASAS_TARGET, ASAS_COMPS = 94893969, (94893984, 94893972, 94893301, 94893967)
BAD = 1 | 4 | 8 | 16          # ASAS-SN quality bits: bad pixel, image not good, subtraction failed, negative pixel

def tess():
    out = {}
    for row in lk.search_lightcurve(f"TIC {TIC}"):
        a, s = row.author[0], int(row.mission[0].split()[-1])
        if a not in ("TESS-SPOC", "QLP"): continue
        lc = row.download().remove_nans()
        q = lc.quality.value
        lc = lc[q == 0].normalize()
        out[(a, s)] = (lc.time.value, lc.flux.value)
    return out

def av3(path, **p):
    for k in range(6):
        r = requests.get(AV3 + path, params=p, timeout=180)
        if r.status_code != 429: r.raise_for_status(); return r
        time.sleep(int(r.headers.get("Retry-After", 15)) + 1)
    r.raise_for_status()

def asas(sid):
    d = pd.read_csv(io.StringIO(av3(f"/stars/{sid}/lc", format="csv").text), comment="#")
    d = d[d.detected == 1].copy(); d["btjd"] = d.bjd - 2457000.0
    d["dm"] = d.mag - d.groupby("band").mag.transform("median"); d["good"] = (d.quality & BAD) == 0
    return d

def tap(adql):
    r = requests.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=adql), timeout=300)
    r.raise_for_status(); return pd.read_csv(io.StringIO(r.text))

def diff_image(sec, tc, g_tgt, hw=0.5, R=60):
    """TESSCut out-minus-in image fitted with the out-of-eclipse image (≈ PRF) shifted onto each Gaia DR3 star within R″."""
    from astroquery.mast import Tesscut
    from astroquery.vizier import Vizier
    from astropy.coordinates import SkyCoord
    from astropy.wcs import WCS
    from scipy.ndimage import shift as nshift
    import astropy.units as u
    g0 = tap(f"SELECT ra, dec FROM gaiadr3.gaia_source WHERE source_id={GAIA}").iloc[0]
    c = SkyCoord(float(g0.ra), float(g0.dec), unit="deg")
    h = Tesscut.get_cutouts(coordinates=c, size=15, sector=sec)[0]; d = h[1].data; w = WCS(h[2].header)
    t, fl, q = d["TIME"], d["FLUX"], d["QUALITY"]
    ok = np.isfinite(t) & (q == 0) & np.all(np.isfinite(fl.reshape(len(t), -1)), 1)
    inw = ok & (np.abs(t - tc) < hw); oo = ok & (np.abs(t - tc) > 1.5) & (np.abs(t - tc) < 3.5)
    out_img = np.median(fl[oo], 0); diff = out_img - np.median(fl[inw], 0)
    noise = 1.4826 * np.median(np.abs(fl[oo] - out_img), 0) * np.sqrt(1 / inw.sum() + 1 / oo.sum()) * 1.2533
    tx, ty = map(float, w.world_to_pixel(c)); prf = np.clip(out_img - np.median(out_img), 0, None)
    sl = (slice(int(round(ty)) - 3, int(round(ty)) + 4), slice(int(round(tx)) - 3, int(round(tx)) + 4))
    def fit(dx, dy):
        m = nshift(prf, (dy, dx), order=3, mode="constant")[sl].ravel(); y, s = diff[sl].ravel(), noise[sl].ravel()
        A = np.vstack([m, np.ones_like(m)]).T / s[:, None]; coef, *_ = np.linalg.lstsq(A, y / s, rcond=None)
        return float(np.sum((y / s - A @ coef) ** 2)), float(coef[0])
    best = min((fit(dx, dy)[0], dx, dy) for dx in np.arange(-1.5, 1.51, 0.1) for dy in np.arange(-1.5, 1.51, 0.1))
    bra, bde = w.pixel_to_world_values(tx + best[1], ty + best[2])
    stars = Vizier(columns=["Source", "RA_ICRS", "DE_ICRS", "Gmag"], row_limit=-1, vizier_server="vizier.cfa.harvard.edu").query_region(c, radius=R * u.arcsec, catalog="I/355/gaiadr3")[0]
    rows = []
    for s_ in stars:
        sc = SkyCoord(s_["RA_ICRS"], s_["DE_ICRS"], unit="deg"); sx, sy = map(float, w.world_to_pixel(sc)); chi, amp = fit(sx - tx, sy - ty)
        rows.append(dict(source_id=int(s_["Source"]), G=float(s_["Gmag"]), sep_arcsec=round(float(sc.separation(c).arcsec), 1), dchi2=round(chi - best[0], 1),
                         implied_depth=round(amp * 10 ** (-0.4 * (g_tgt - float(s_["Gmag"]))), 4)))
    rows.sort(key=lambda r: r["dchi2"])
    return dict(sector=sec, n_in=int(inw.sum()), n_out=int(oo.sum()), chi2_best=round(best[0], 1), dof=47,
                best_offset_arcsec=round(float(SkyCoord(bra, bde, unit="deg").separation(c).arcsec), 1), stars=rows)

def main():
    res, plot = {}, {}
    # 1. TESS event + template
    T = tess(); t, f = T[("TESS-SPOC", 29)]
    f = f / np.median(f[(np.abs(t - 2091) > 2.5) & (np.abs(t - 2091) < 6)]); w = np.abs(t - 2091) < 3
    def asym(tc):
        fi = interp1d(t[w] - tc, f[w], bounds_error=False); xs = np.linspace(0.1, 1.8, 40)
        return np.nanmean((fi(xs) - fi(-xs)) ** 2)
    tc_tess = float(minimize_scalar(asym, bounds=(2090.5, 2091.5), method="bounded").x)
    x = t[w] - tc_tess; o = np.argsort(x); tmpl = interp1d(x[o], f[w][o], bounds_error=False, fill_value=1.0)
    depth = float(1 - np.median(f[np.abs(t - tc_tess) < 0.05]))
    edge = [float(d) for d in np.arange(0.5, 1.6, 0.25)]
    res["tess"] = dict(tc_btjd=tc_tess, depth_spoc=depth, depth_qlp=float(1 - np.min(T[("QLP", 29)][1][np.abs(T[("QLP", 29)][0] - tc_tess) < 0.1])),
                       depth_at_dt={str(d): float(1 - tmpl(d)) for d in edge}, sectors={f"{a} S{s}": [float(v[0].min()), float(v[0].max())] for (a, s), v in T.items()})
    plot["tess_s29_spoc"] = [[round(float(a) * 24, 2), round(float(b - 1) * 100, 3)] for a, b in zip(x[::3], f[w][::3])]
    # 2. other sectors: deepest 1-d running depth outside the event
    other = {}
    for (a, s), (tt, ff) in T.items():
        if s == 29: continue
        m = np.array([np.median(ff[np.abs(tt - c) < 0.25]) for c in tt[::10]])
        other[f"{a} S{s}"] = float(1 - np.nanmin(m))
    res["tess_other_sectors_min_running_depth"] = other
    # 3. ASAS-SN events
    tgt = asas(ASAS_TARGET); comps = {c: asas(c) for c in ASAS_COMPS}
    dm_of = lambda dt: -2.5 * np.log10(np.clip(tmpl(dt), 1e-3, None))
    ev = {}
    for guess in (1040.6, 3141.2):
        s = tgt[(np.abs(tgt.btjd - guess) < 4) & tgt.good]; err = np.hypot(s.mag_err, 0.01)   # quality-flagged points excluded
        grid = np.arange(guess - 1.5, guess + 1.5, 0.005)
        chi = np.array([np.sum(((s.dm - dm_of(s.btjd - g)) / err) ** 2) for g in grid]); i = int(np.argmin(chi))
        nights = []
        for nt, g in s.groupby(np.floor(s.btjd + 0.5)):
            for band in ("g", "V"):
                gb = g[g.band == band]
                if not len(gb): continue
                cm = [comps[c][(np.abs(comps[c].btjd - gb.btjd.mean()) < 0.05) & (comps[c].band == band)].dm.median() for c in comps]
                nights.append(dict(btjd=round(float(gb.btjd.mean()), 3), band=band, n=int(len(gb)), n_good=int(gb.good.sum()),
                                   target_dm=round(float(gb.dm.median()), 3), comps_median_dm=round(float(np.nanmedian(cm)), 3)))
        ev[str(guess)] = dict(tc_btjd=float(grid[i]), tc_1sigma=[float(grid[chi < chi[i] + 1].min()), float(grid[chi < chi[i] + 1].max())],
                              chi2=float(chi[i]), chi2_no_event=float(np.sum((s.dm / err) ** 2)), n=int(len(s)), nights=nights)
        for band in ("g", "V"):
            sb = s[s.band == band]
            plot[f"asassn_{int(guess)}_{band}"] = [[round(float(a - grid[i]) * 24, 2), round(float((10 ** (-0.4 * b) - 1) * 100), 3)] for a, b in zip(sb.btjd, sb.dm)]
    res["asassn_events"] = ev
    t17, t23 = ev["1040.6"]["tc_btjd"], ev["3141.2"]["tc_btjd"]
    P = (t23 - t17) / 2
    res["ephemeris"] = dict(P_d=P, intervals_d=[tc_tess - t17, t23 - tc_tess], T0_btjd=tc_tess,
                            next_btjd=[t23 + P, t23 + 2 * P], next_utc=[Time(x + 2457000, format="jd").iso[:16] for x in (t23 + P, t23 + 2 * P)],
                            epochs_utc=[Time(x + 2457000, format="jd").iso[:16] for x in (t17, tc_tess, t23)])
    # 4. alias test
    cad = np.unique(np.round(np.concatenate([v[0] for v in T.values()]), 3))
    g = tgt[tgt.good]; g = g.assign(night=np.floor(g.bjd - 0.5))
    nn = g.groupby(["night", "band"]).agg(dm=("dm", "median"), k=("dm", "size"), t=("btjd", "mean")).reset_index()
    normal = nn[(nn.k >= 2) & (nn.dm.abs() < 0.03)].t.values
    allowed = []
    for n in range(1, 41):
        Pn = (tc_tess - t17) / n; cs = tc_tess + np.arange(-60 * n, 60 * n + 1) * Pn
        cs = cs[(cs > -300) & (cs < 4400) & (np.abs(cs - tc_tess) > 0.5) & (np.abs(cs - t17) > 0.5) & (np.abs(cs - t23) > 0.5)]
        if not any((np.abs(cad - c) < 0.8).sum() > 20 for c in cs) and not any((np.abs(normal - c) < 0.6).any() for c in cs): allowed.append(n)
    res["alias_test"] = dict(allowed_n=allowed, n_tested=40, asassn_normal_nights=int(len(normal)), tess_cadences=int(len(cad)))
    # 5. Gaia DR4 orbit
    o = tap(f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id={GAIA}").iloc[0]
    ref = float(tap(f"SELECT ref_epoch FROM gaiadr4.gaia_source WHERE source_id={GAIA}").ref_epoch.iloc[0])
    Pg, e, om, K = float(o.period), float(o.eccentricity), np.radians(float(o.arg_periastron)), float(o.semi_amplitude_primary)
    Tp = Time(ref, format="jyear", scale="tcb").jd - 2457000 + float(o.t_periastron)
    nu = (np.pi / 2 - om) % (2 * np.pi); E = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(nu / 2)); M = (E - e * np.sin(E)) % (2 * np.pi)
    tp = Tp + M / (2 * np.pi) * Pg; pred = tp + np.round((tc_tess - tp) / Pg) * Pg
    fm = 1.0361e-7 * (1 - e ** 2) ** 1.5 * K ** 3 * Pg
    M1 = 1.17; M2 = float(minimize_scalar(lambda m: (m ** 3 / (M1 + m) ** 2 - fm) ** 2, bounds=(0.01, 5), method="bounded").x)
    res["gaia_dr4_orbit"] = dict(solution_type=str(o.solution_type), period_d=Pg, period_err=float(o.period_error), ecc=e, ecc_err=float(o.eccentricity_error),
                                 incl_deg=float(o.inclination), incl_err=float(o.inclination_error), omega_deg=float(o.arg_periastron), K1_kms=K,
                                 K1_err=float(o.semi_amplitude_primary_error), t_periastron_btjd=Tp, t_periastron_err=float(o.t_periastron_error), ref_epoch=ref,
                                 predicted_primary_eclipse_btjd=float(pred), O_minus_C_d=float(tc_tess - pred), true_anomaly_at_eclipse_deg=float(np.degrees(nu)),
                                 sep_at_eclipse_over_a=float((1 - e ** 2) / (1 + e * np.cos(nu))), mass_function_msun=float(fm), M2_min_msun_for_M1_1p17=M2,
                                 max_depth_if_MS_companion=float((0.48 / 2.15) ** 2))
    # 6. the star, pixel-level source check, and orbit geometry at the eclipses
    from astroquery.mast import Catalogs
    for _k in range(5):                                     # MAST catalogue queries fail transiently
        try: tic = Catalogs.query_object(f"TIC {TIC}", radius=0.001, catalog="TIC")[0]; break
        except Exception:
            if _k == 4: raise
            import time as _t; _t.sleep(20 * (_k + 1))
    star = {k: float(tic[k]) for k in ("Tmag", "Vmag", "Teff", "rad", "mass", "logg", "contratio")}
    gs = tap(f"SELECT phot_g_mean_mag, bp_rp, parallax, parallax_error, phot_variable_flag FROM gaiadr4.gaia_source WHERE source_id={GAIA}").iloc[0]
    star.update(G=float(gs.phot_g_mean_mag), bp_rp=float(gs.bp_rp), parallax_mas=float(gs.parallax), parallax_err=float(gs.parallax_error),
                dist_pc=1000 / float(gs.parallax), phot_variable_flag=str(gs.phot_variable_flag))
    res["star"] = star
    res["gaia_dr4_orbit"]["gamma_kms"] = float(o.center_of_mass_velocity)
    for k in range(4):                                      # TESSCut returns transient 502s
        try: res["difference_image_S29"] = diff_image(29, tc_tess, star["G"]); break
        except Exception:
            if k == 3: raise
            time.sleep(30 * (k + 1))
    R1, R2 = star["rad"], 0.48                                    # R2: main-sequence radius for ~0.5 Msun
    a_au = ((M1 + M2) * (Pg / 365.25) ** 2) ** (1 / 3); a_rsun = a_au * 215.032
    def geom(nu_):
        r = (1 - e ** 2) / (1 + e * np.cos(nu_)); vperp = 2 * np.pi * a_au * 1.496e8 / (Pg * 86400) * (1 + e * np.cos(nu_)) / np.sqrt(1 - e ** 2)
        return r, vperp
    r_p, v_p = geom(nu); nu_s = (3 * np.pi / 2 - om) % (2 * np.pi); r_s, v_s = geom(nu_s)
    Es = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(nu_s / 2)); Ms = (Es - e * np.sin(Es)) % (2 * np.pi)
    res["geometry"] = dict(a_au=a_au, a_rsun=a_rsun, R1_rsun=R1, R2_rsun_assumed=R2,
                           primary=dict(sep_over_a=r_p, v_transverse_kms=v_p, max_central_duration_d=2 * (R1 + R2) * 6.957e5 / v_p / 86400,
                                        min_incl_for_eclipse_deg=float(np.degrees(np.arccos((R1 + R2) / (r_p * a_rsun))))),
                           secondary=dict(true_anomaly_deg=float(np.degrees(nu_s)), sep_over_a=r_s, v_transverse_kms=v_s,
                                          days_after_primary=float(((Ms - M) % (2 * np.pi)) / (2 * np.pi) * P),
                                          max_central_duration_d=2 * (R1 + R2) * 6.957e5 / v_s / 86400),
                           max_depth_if_MS_companion=float((R2 / R1) ** 2))
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1, default=float)
    json.dump(plot, open(os.path.join(HERE, "plot_points.json"), "w"))
    print(json.dumps({k: res[k] for k in ("tess", "ephemeris", "alias_test", "gaia_dr4_orbit")}, indent=1, default=float))

if __name__ == "__main__":
    main()
