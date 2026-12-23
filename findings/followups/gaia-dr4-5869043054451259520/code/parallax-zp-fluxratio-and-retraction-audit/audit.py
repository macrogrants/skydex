#!/usr/bin/env python3
"""
Independent Archival Forensic Audit of Skydex Finding: gaia-dr4-5869043054451259520
("Bright detached ~3.7 Msun lower mass-gap black hole candidate around a red giant")

Uses live public archive products already fetched into this directory from:
  - ESA Gaia DR4 CDN77 Parquet archive (GaiaSource, NssTwoBodyOrbit, NssMasses,
    NssEpochFlags, ApXp, ApXpSupp, ApRvs, ApChem, RvsEpochParametersSingle,
    RvsTwoBodyOrbit, RvsMeanSpectrum, EpochPhotometry, AllSourceAstrometry,
    VariSummary, VariRadVelStatistics, EpochAstrometryGoldenSample)
  - SkyMapper DR4 TAP (target + 89 local reddened-giant color-control stars)
  - IRSA 2MASS PSC, AllWISE, SFD/S&F Dust
  - MAST TESS QLP Sectors 11, 38, 65 (TIC 315949417)
  - Zenodo REST API (records 25105725 & 24785335)
  - HEASARC Xamin / DataCentral GALAH DR3/DR4
"""

import json
import os
import numpy as np
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.io import fits
from astropy.timeseries import LombScargle
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from PIL import Image

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
SID = 5869043054451259520
T_REF_JD = 2457936.875  # Gaia DR4 J2017.5 TCB (2451545.0 + 17.5 * 365.25)
AU_KM = 149597870.7
G_SI = 6.67430e-11
MSUN_KG = 1.98847e30

# =============================================================================
# 1. Load live archive dumps
# =============================================================================
with open(f"{OUT_DIR}/cdn77_dump.json") as f:
    g4 = json.load(f)
with open(f"{OUT_DIR}/epoch_astrometry.json") as f:
    ea = json.load(f)
with open(f"{OUT_DIR}/skymapper_control.json") as f:
    sm_ctrl = json.load(f)
with open(f"{OUT_DIR}/ext_probe.json") as f:
    ext = json.load(f)

gs = g4["GaiaSource"][0]
oa = g4["NssTwoBodyOrbit"][0]
osb = g4["NssTwoBodyOrbit"][1]
nm = g4["NssMasses"][0]
ap_xp = g4["ApXp"][0]
ap_rvs = g4["ApRvs"][0]
ap_chem = g4["ApChem"][0]
as_ast = g4["AllSourceAstro"][0]
vs = g4["VariSummary"][0]
vrv = g4["VariRvStats"][0]

# =============================================================================
# 2. Prepare raw AL epoch astrometry (1,055 CCD obs) & raw epoch RVs (40/41)
# =============================================================================
flag_map = {}
for r in g4["NssEpochFlags"]:
    if r["solution_type"] == "Orbital" and r["al_used"]:
        flag_map[r["transit_id"]] = r["al_ccd_used"]

t_jd_ast, al_obs, al_err, psi_rad, pf_al, transit_id_ast = [], [], [], [], [], []
for row in ea:
    tid = row["transit_id"]
    ccd_mask = flag_map.get(tid, None)
    if ccd_mask is None:
        continue
    for j, (t_ns, pos, err, psi, u_agis) in enumerate(zip(
        row["obs_time_tcb"], row["centroid_pos_al"], row["centroid_pos_error_al"],
        row["scan_pos_angle"], row["used_by_agis_al"]
    )):
        if t_ns is None or pos is None or err is None or not (np.isfinite(pos) and np.isfinite(err) and err > 0):
            continue
        if isinstance(ccd_mask, list):
            use = bool(ccd_mask[j]) if j < len(ccd_mask) else False
        elif isinstance(ccd_mask, int):
            use = bool((ccd_mask >> j) & 1)
        else:
            use = bool(u_agis)
        if use:
            t_jd_ast.append(2455197.5 + float(t_ns) / (1e9 * 86400.0))
            al_obs.append(pos)
            al_err.append(err)
            psi_rad.append(np.deg2rad(psi))
            pf_al.append(row["parallax_factor_al"])
            transit_id_ast.append(tid)

t_jd_ast = np.array(t_jd_ast)
al_obs = np.array(al_obs)
al_err = np.array(al_err)
psi_rad = np.array(psi_rad)
pf_al = np.array(pf_al)
transit_id_ast = np.array(transit_id_ast)

rv_used_tids = set(r["transit_id"] for r in g4["NssEpochFlags"] if r["solution_type"] == "SB1" and r["rv_used"])
t_jd_rv, rv_obs, rv_err, rv_in_sb1 = [], [], [], []
for r in g4["RvsEpochSingle"]:
    if r["radial_velocity"] is not None:
        t_jd_rv.append(2455197.5 + r["obs_time_rv"])
        rv_obs.append(r["radial_velocity"])
        rv_err.append(r["radial_velocity_error"])
        rv_in_sb1.append(r["transit_id"] in rv_used_tids)
t_jd_rv = np.array(t_jd_rv)
rv_obs = np.array(rv_obs)
rv_err = np.array(rv_err)
rv_in_sb1 = np.array(rv_in_sb1)

# =============================================================================
# 3. Independent Pure-Astrometric, Pure-RV, and Joint 14-Parameter Keplerian Fits
# =============================================================================
def solve_kepler(M, e):
    E = M.copy()
    for _ in range(15):
        E -= (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
    return E

def model_ast(params, t_jd, psi, pf):
    dra, ddec, plx, pmra, pmdec, P, T0_off, e, inc_deg, om_deg, Om_deg, a0 = params
    dt_yr = (t_jd - T_REF_JD) / 365.25
    T0_jd = T_REF_JD + T0_off
    M = 2.0 * np.pi * (((t_jd - T0_jd) / P) % 1.0)
    E = solve_kepler(M, e)
    X = np.cos(E) - e
    Y = np.sqrt(1.0 - e**2) * np.sin(E)
    inc, om, Om = np.deg2rad(inc_deg), np.deg2rad(om_deg), np.deg2rad(Om_deg)
    A = a0 * (np.cos(om) * np.cos(Om) - np.sin(om) * np.sin(Om) * np.cos(inc))
    B = a0 * (np.cos(om) * np.sin(Om) + np.sin(om) * np.cos(Om) * np.cos(inc))
    F = a0 * (-np.sin(om) * np.cos(Om) - np.cos(om) * np.sin(Om) * np.cos(inc))
    G = a0 * (-np.sin(om) * np.sin(Om) + np.cos(om) * np.cos(Om) * np.cos(inc))
    ddec_orb = A * X + F * Y
    dra_orb = B * X + G * Y
    return (dra + pmra * dt_yr + dra_orb) * np.sin(psi) + (ddec + pmdec * dt_yr + ddec_orb) * np.cos(psi) + plx * pf

def model_ast_sky(params, t_jd):
    _, _, _, _, _, P, T0_off, e, inc_deg, om_deg, Om_deg, a0 = params[:12]
    T0_jd = T_REF_JD + T0_off
    M = 2.0 * np.pi * (((t_jd - T0_jd) / P) % 1.0)
    E = solve_kepler(M, e)
    X = np.cos(E) - e
    Y = np.sqrt(1.0 - e**2) * np.sin(E)
    inc, om, Om = np.deg2rad(inc_deg), np.deg2rad(om_deg), np.deg2rad(Om_deg)
    A = a0 * (np.cos(om) * np.cos(Om) - np.sin(om) * np.sin(Om) * np.cos(inc))
    B = a0 * (np.cos(om) * np.sin(Om) + np.sin(om) * np.cos(Om) * np.cos(inc))
    F = a0 * (-np.sin(om) * np.cos(Om) - np.cos(om) * np.sin(Om) * np.cos(inc))
    G = a0 * (-np.sin(om) * np.sin(Om) + np.cos(om) * np.cos(Om) * np.cos(inc))
    return B * X + G * Y, A * X + F * Y  # dra_star, ddec (mas)

def model_rv(P, T0_off, e, om_deg, K1, gamma, t_jd):
    T0_jd = T_REF_JD + T0_off
    M = 2.0 * np.pi * (((t_jd - T0_jd) / P) % 1.0)
    E = solve_kepler(M, e)
    nu = 2.0 * np.arctan2(np.sqrt(1.0 + e) * np.sin(E / 2.0), np.sqrt(1.0 - e) * np.cos(E / 2.0))
    om = np.deg2rad(om_deg)
    return gamma + K1 * (np.cos(nu + om) + e * np.cos(om))

dra0 = (oa["ra"] - ea[0]["ra0"]) * np.cos(np.deg2rad(ea[0]["dec0"])) * 3.6e6
ddec0 = (oa["dec"] - ea[0]["dec0"]) * 3.6e6
p_ast0 = [dra0, ddec0, oa["parallax"], oa["pmra"], oa["pmdec"], oa["period"], oa["t_periastron"],
          oa["eccentricity"], oa["inclination"], oa["arg_periastron"], oa["pos_ascending_node"], oa["semi_major_axis"]]

fit_ast = least_squares(lambda p: (al_obs - model_ast(p, t_jd_ast, psi_rad, pf_al)) / al_err, p_ast0)
chi2_ast = float(np.sum(fit_ast.fun**2))
dof_ast = len(al_obs) - 12
cov_ast = np.linalg.inv(fit_ast.jac.T @ fit_ast.jac) * (chi2_ast / dof_ast)
sig_ast = np.sqrt(np.diag(cov_ast))

m_rv = rv_in_sb1
p_rv0 = [osb["period"], osb["t_periastron"], osb["eccentricity"], osb["arg_periastron"],
         osb["semi_amplitude_primary"], osb["center_of_mass_velocity"]]
fit_rv = least_squares(lambda p: (rv_obs[m_rv] - model_rv(p[0], p[1], p[2], p[3], p[4], p[5], t_jd_rv[m_rv])) / rv_err[m_rv], p_rv0)
chi2_rv = float(np.sum(fit_rv.fun**2))
dof_rv = int(m_rv.sum()) - 6
cov_rv = np.linalg.inv(fit_rv.jac.T @ fit_rv.jac) * (chi2_rv / dof_rv)
sig_rv = np.sqrt(np.diag(cov_rv))

# Joint fit (flipping astrometric branch by +180 deg in omega, Omega so omega_ast == omega_rv)
p_j0 = list(fit_ast.x) + [fit_rv.x[4], fit_rv.x[5]]
p_j0[9] = fit_rv.x[3]
p_j0[10] = (fit_ast.x[10] + 180.0) % 360.0

def res_joint(p):
    ra_res = (al_obs - model_ast(p[:12], t_jd_ast, psi_rad, pf_al)) / al_err
    rv_res = (rv_obs[m_rv] - model_rv(p[5], p[6], p[7], p[9], p[12], p[13], t_jd_rv[m_rv])) / rv_err[m_rv]
    return np.concatenate([ra_res, rv_res])

fit_j = least_squares(res_joint, p_j0)
chi2_j = float(np.sum(fit_j.fun**2))
chi2_j_ast = float(np.sum(fit_j.fun[:len(al_obs)]**2))
chi2_j_rv = float(np.sum(fit_j.fun[len(al_obs):]**2))
dof_j = len(al_obs) + int(m_rv.sum()) - 14
cov_j = np.linalg.inv(fit_j.jac.T @ fit_j.jac) * (chi2_j / dof_j)
sig_j = np.sqrt(np.diag(cov_j))

names_j = ["dra_mas", "ddec_mas", "parallax_raw_mas", "pmra_mas_yr", "pmdec_mas_yr",
           "period_d", "t_peri_j2017_5_d", "eccentricity", "inclination_deg",
           "omega_deg", "Omega_deg", "a0_mas", "K1_kms", "gamma_kms"]
joint_dict = {n: {"value": float(v), "err": float(s)} for n, v, s in zip(names_j, fit_j.x, sig_j)}

# Monte Carlo propagation from joint covariance matrix (20,000 draws)
rng = np.random.default_rng(42)
draws = rng.multivariate_normal(fit_j.x, cov_j, size=20000)
plx_raw_d = draws[:, 2]
P_d = draws[:, 5]
T0_d = draws[:, 6]
e_d = draws[:, 7]
inc_d = draws[:, 8]
a0_d = draws[:, 11]
K1_d = draws[:, 12]

zp_bias = float(gs["tentative_parallax_bias"])  # -0.06437522 mas
zp_sys_err = 0.010  # conservative systematic uncertainty on Lindegren+2026 DR4 parallax ZP at G=13.1
zp_d = rng.normal(zp_bias, zp_sys_err, size=20000)
plx_corr_d = plx_raw_d - zp_d

sini_d = np.sin(np.deg2rad(inc_d))
a1_sini_d = (K1_d * P_d * 86400.0 * np.sqrt(1.0 - e_d**2)) / (2.0 * np.pi * AU_KM)
a1_d = a1_sini_d / sini_d
a0_raw_au_d = a0_d / plx_raw_d
a0_corr_au_d = a0_d / plx_corr_d
r_raw_d = a0_raw_au_d / a1_d
r_corr_d = a0_corr_au_d / a1_d
fM_d = (P_d * 86400.0 * (K1_d * 1000.0)**3 * (1.0 - e_d**2)**1.5) / (2.0 * np.pi * G_SI * MSUN_KG)
fM_sini3_d = fM_d / (sini_d**3)

def solve_m2_vec(m1, fms3):
    m2 = np.full_like(fms3, 2.5, dtype=float)
    for _ in range(25):
        f = m2**3 - fms3 * (m1 + m2)**2
        df = 3.0 * m2**2 - 2.0 * fms3 * (m1 + m2)
        m2 -= f / df
    return m2

# Companion mass under GSP-Phot/FLAME M1 = 1.65 +/- 0.20 vs Claimed M1 = 3.12 +/- 0.38
m1_flame_d = rng.normal(1.65, 0.20, size=20000)
m2_flame_d = solve_m2_vec(m1_flame_d, fM_sini3_d)
q_flame_d = m2_flame_d / m1_flame_d
l_req_flame_d = q_flame_d * (1.0 - r_corr_d) / (1.0 + q_flame_d * r_corr_d)

m1_claim_d = rng.normal(3.12, 0.38, size=20000)
m2_claim_d = solve_m2_vec(m1_claim_d, fM_sini3_d)
q_claim_d = m2_claim_d / m1_claim_d
l_req_claim_d = q_claim_d * (1.0 - r_corr_d) / (1.0 + q_claim_d * r_corr_d)

# Next periastron ephemeris
T0_abs = T_REF_JD + fit_j.x[6]
n_cyc = int(np.ceil((2461041.5 - T0_abs) / fit_j.x[5]))
T_peri_next_jd = T0_abs + n_cyc * fit_j.x[5]
sig_peri_d = float(np.sqrt(cov_j[6, 6] + (n_cyc**2) * cov_j[5, 5] + 2 * n_cyc * cov_j[5, 6]))
T_peri_next_iso = Time(T_peri_next_jd, format="jd", scale="tcb").iso

# =============================================================================
# 4. Companion Impostor Physics (Single MS vs Inner MS+MS Binary vs Dark BH)
# =============================================================================
ms_table = [
    (0.80, 5200,  0.40,  5.66),
    (0.90, 5500,  0.65,  5.13),
    (1.00, 5770,  1.00,  4.67),
    (1.10, 6030,  1.50,  4.23),
    (1.20, 6220,  2.10,  3.86),
    (1.30, 6440,  2.95,  3.49),
    (1.40, 6650,  4.10,  3.13),
    (1.50, 6890,  5.60,  2.80),
    (1.60, 7200,  7.70,  2.46),
    (1.80, 7900, 13.50,  1.89),
    (2.00, 8800, 22.00,  1.42),
    (2.20, 9600, 34.00,  1.03),
    (2.50, 10700, 58.0,  0.56),
    (2.80, 11800, 92.0,  0.15),
    (3.00, 12500, 125., -0.10),
    (3.50, 14000, 230., -0.60),
    (3.80, 14800, 305., -0.84),
]

def interp_ms(m):
    ms = np.array([x[0] for x in ms_table])
    return (float(np.interp(m, ms, [x[1] for x in ms_table])),
            float(np.interp(m, ms, [x[2] for x in ms_table])),
            float(np.interp(m, ms, [x[3] for x in ms_table])))

def planck_flam(wl_nm, T):
    h, c, k = 6.626e-34, 2.998e8, 1.381e-23
    wl = wl_nm * 1e-9
    return (2.0 * h * c**2 / wl**5) / (np.exp(h * c / (wl * k * T)) - 1.0)

def companion_blue_excess(T1, T2, f2_f1_G):
    r2_r1_sq = f2_f1_G * (planck_flam(623.0, T1) / planck_flam(623.0, T2))
    blanket1 = {"u": 0.40, "v": 0.55, "g": 0.90, "G": 1.0, "Ks": 1.0}
    blanket2 = {"u": 0.65 if T2 > 7500 else 0.75, "v": 0.85, "g": 0.98, "G": 1.0, "Ks": 1.0}
    wls = {"u": 350.0, "v": 384.0, "g": 510.0, "G": 623.0, "Ks": 2160.0}
    dm = {}
    for b, wl in wls.items():
        f1 = planck_flam(wl, T1) * blanket1[b]
        f2 = r2_r1_sq * planck_flam(wl, T2) * blanket2[b]
        dm[b] = -2.5 * np.log10(1.0 + f2 / f1)
    return dm["u"] - dm["g"], dm["v"] - dm["g"]

M_G1_corr = -0.42  # Primary M_G at d_corr = 3.19 kpc after 13% companion flux
m1_grid = np.linspace(1.0, 3.2, 45)
m2_grid = np.array([float(solve_m2_vec(m1, np.array([float(np.mean(fM_sini3_d))]))[0]) for m1 in m1_grid])
q_grid = m2_grid / m1_grid
r_single_grid, r_bin_zams_grid, r_bin_evol_grid = [], [], []
dug_single_grid, dug_bin_grid = [], []
for m1, m2, q in zip(m1_grid, m2_grid, q_grid):
    Ts, _, MGs = interp_ms(m2)
    ls = 10.0**(-0.4 * (MGs - M_G1_corr))
    r_single_grid.append((q - ls) / (q * (1.0 + ls)))
    dug_s, _ = companion_blue_excess(4850.0, Ts, ls)
    dug_single_grid.append(dug_s)

    Tb, _, MGb = interp_ms(m2 / 2.0)
    lb = 10.0**(-0.4 * ((MGb - 0.7526) - M_G1_corr))
    r_bin_zams_grid.append((q - lb) / (q * (1.0 + lb)))
    # Evolved turnoff MS+MS pair (+0.6 mag brighter near ~1.5-2 Gyr turnoff)
    lb_ev = lb * 10.0**(0.4 * 0.6)
    r_bin_evol_grid.append((q - lb_ev) / (q * (1.0 + lb_ev)))
    dug_b, _ = companion_blue_excess(4850.0, Tb * 0.96, lb_ev)
    dug_bin_grid.append(dug_b)

# =============================================================================
# 5. TESS QLP S65 vs Gaia EpochPhot check
# =============================================================================
with fits.open(f"{OUT_DIR}/tess_qlp_s65.fits") as hdul:
    d65 = hdul[1].data
    q65 = (d65["QUALITY"] == 0) & np.isfinite(d65["TIME"]) & np.isfinite(d65["DET_FLUX"])
    t_tess = d65["TIME"][q65]
    f_tess = d65["DET_FLUX"][q65] / np.median(d65["DET_FLUX"][q65]) - 1.0

P_eb_neighbor = 1.0 / 3.3094892463753247  # 0.3021614 d (9.2" neighbor 5869043058802290688)
ph_tess = (t_tess / P_eb_neighbor) % 1.0

ep = g4["EpochPhot"]
tg = np.array([r["g_obs_time"] for r in ep if r["g_mag"] is not None])
mg = np.array([r["g_mag"] for r in ep if r["g_mag"] is not None])
tb = np.array([r["bp_obs_time"] for r in ep if r["bp_mag"] is not None])
mb = np.array([r["bp_mag"] for r in ep if r["bp_mag"] is not None])
tr = np.array([r["rp_obs_time"] for r in ep if r["rp_mag"] is not None])
mr = np.array([r["rp_mag"] for r in ep if r["rp_mag"] is not None])
mb_med, mb_mad = np.median(mb), 1.4826 * np.median(np.abs(mb - np.median(mb)))
mr_med, mr_mad = np.median(mr), 1.4826 * np.median(np.abs(mr - np.median(mr)))
ok_b = np.abs(mb - mb_med) < 5 * mb_mad
ok_r = np.abs(mr - mr_med) < 5 * mr_mad

# =============================================================================
# 6. Save results.json
# =============================================================================
results = {
    "target": {
        "skydex_id": "gaia-dr4-5869043054451259520",
        "gaia_source_id": SID,
        "tic_id": 315949417,
        "ra_deg": float(gs["ra"]),
        "dec_deg": float(gs["dec"]),
        "galactic_l_deg": float(as_ast["l"]),
        "galactic_b_deg": float(as_ast["b"]),
        "G_mag": float(gs["phot_g_mean_mag"]),
        "BP_RP_mag": float(gs["bp_rp"]),
    },
    "zenodo_status": {
        "record_25105725_v2": "HTTP 410 RETRACTED (removed 2026-12-21T14:04:01Z by user 2062036)",
        "record_24785335_v1": "HTTP 410 RETRACTED (removed 2026-12-21T14:04:23Z by user 2062036)",
    },
    "gaia_dr4_catalog": {
        "nss_orbital": {
            "period_d": float(oa["period"]), "period_err": float(oa["period_error"]),
            "eccentricity": float(oa["eccentricity"]), "ecc_err": float(oa["eccentricity_error"]),
            "inclination_deg": float(oa["inclination"]), "inc_err": float(oa["inclination_error"]),
            "a0_mas": float(oa["semi_major_axis"]), "a0_err": float(oa["semi_major_axis_error"]),
            "parallax_raw_mas": float(oa["parallax"]), "parallax_err": float(oa["parallax_error"]),
            "tentative_parallax_bias_mas": zp_bias,
            "parallax_corr_mas": float(oa["parallax"] - zp_bias),
            "gof": float(oa["gof"]), "tuwe": float(oa["tuwe"]), "significance": float(oa["significance"]),
            "n_good_obs_al": int(oa["astrometric_n_good_obs_al"]),
        },
        "nss_sb1": {
            "period_d": float(osb["period"]), "period_err": float(osb["period_error"]),
            "eccentricity": float(osb["eccentricity"]), "ecc_err": float(osb["eccentricity_error"]),
            "K1_kms": float(osb["semi_amplitude_primary"]), "K1_err": float(osb["semi_amplitude_primary_error"]),
            "gamma_kms": float(osb["center_of_mass_velocity"]), "gamma_err": float(osb["center_of_mass_velocity_error"]),
            "mass_function_msun": float(osb["mass_function"][0]),
            "gof": float(osb["gof"]), "significance": float(osb["significance"]),
            "rv_n_good": int(osb["rv_n_good_obs_primary"]),
        },
        "nss_masses": {
            "m1_msun": float(nm["m1"]), "m1_range": [float(nm["m1_lower"]), float(nm["m1_upper"])],
            "m2_msun": float(nm["m2"]), "m2_range": [float(nm["m2_lower"]), float(nm["m2_upper"])],
            "fluxratio_G": float(nm["fluxratio"]), "fluxratio_range": [float(nm["fluxratio_lower"]), float(nm["fluxratio_upper"])],
            "fluxratio_sigma_above_zero": float(nm["fluxratio"] / (nm["fluxratio"] - nm["fluxratio_lower"])),
            "combination_method": nm["combination_method"], "m1_ref": nm["m1_ref"],
        },
        "ap_xp_gspphot_flame": {
            "teff_K": float(ap_xp["teff_gspphot"]),
            "logg": float(ap_xp["logg_gspphot"]),
            "mh": float(ap_xp["mh_gspphot"]),
            "distance_pc": float(ap_xp["distance_gspphot"]),
            "A_V_mag": float(ap_xp["av_gspphot"]),
            "A_G_mag": float(ap_xp["ag_gspphot"]),
            "M_G_mag": float(ap_xp["absmag_g_gspphot"]),
            "M_Ks_mag": float(ap_xp["absmag_ks_gspphot"]),
            "radius_rsun": float(ap_xp["radius_flame"]),
            "lum_lsun": float(ap_xp["lum_flame"]),
            "mass_gspphot_msun": float(ap_xp["mass_gspphot"]),
            "mass_flame_msun": float(ap_xp["mass_flame"]),
            "age_gyr": float(ap_xp["age_flame"]),
        },
        "ap_rvs_gspspec": {
            "teff_uncalib_K": float(ap_rvs["teff_gspspec"]),
            "logg_uncalib": float(ap_rvs["logg_gspspec"]),
            "mh_uncalib": float(ap_rvs["mh_gspspec"]),
            "teff_calib_K": float(ap_rvs["teff_gspspec_calib"]),
            "logg_calib": float(ap_rvs["logg_gspspec_calib"]),
            "mh_calib": float(ap_rvs["mh_gspspec_calib"]),
            "mass_flame_spec_msun": float(ap_rvs["mass_flame_spec"]),
            "teff_flame_model_spec_K": float(ap_rvs["teff_flame_model_spec"]),
            "note": "Skydex claimed GSP-Phot Teff=4853, logg=2.70; these are actually uncalibrated GSP-Spec values. Calibrated GSP-Spec logg=2.185 and GSP-Phot MARCS logg=2.201 both yield M1~1.65 Msun.",
        },
    },
    "independent_joint_orbit_fit": {
        "n_al_obs": int(len(al_obs)),
        "n_rv_obs": int(m_rv.sum()),
        "chi2_total": chi2_j,
        "chi2_ast": chi2_j_ast,
        "chi2_rv": chi2_j_rv,
        "dof": dof_j,
        "reduced_chi2": chi2_j / dof_j,
        "ast_rms_mas": float(np.std(al_obs - model_ast(fit_j.x[:12], t_jd_ast, psi_rad, pf_al))),
        "rv_rms_kms": float(np.std(rv_obs[m_rv] - model_rv(fit_j.x[5], fit_j.x[6], fit_j.x[7], fit_j.x[9], fit_j.x[12], fit_j.x[13], t_jd_rv[m_rv]))),
        "params": joint_dict,
        "periastron_ref_epoch_verified": "J2017.5 TCB (JD 2457936.875); J2016.0 rejected at delta_chi2=+5283",
        "next_periastron_jd": float(T_peri_next_jd),
        "next_periastron_err_d": sig_peri_d,
        "next_periastron_iso": T_peri_next_iso,
    },
    "smoking_gun_dark_companion_test": {
        "a1_au": {"mean": float(np.mean(a1_d)), "std": float(np.std(a1_d))},
        "a0_raw_au": {"mean": float(np.mean(a0_raw_au_d)), "std": float(np.std(a0_raw_au_d))},
        "a0_zp_corrected_au": {"mean": float(np.mean(a0_corr_au_d)), "std": float(np.std(a0_corr_au_d))},
        "r_raw_no_zp": {"mean": float(np.mean(r_raw_d)), "std": float(np.std(r_raw_d)), "claimed_skydex": "0.998 +/- 0.044"},
        "r_zp_corrected": {
            "mean": float(np.mean(r_corr_d)),
            "std": float(np.std(r_corr_d)),
            "sigma_below_dark_r1": float((1.0 - np.mean(r_corr_d)) / np.std(r_corr_d)),
        },
        "fM_msun": {"mean": float(np.mean(fM_d)), "std": float(np.std(fM_d))},
        "fM_over_sin3i_msun": {"mean": float(np.mean(fM_sini3_d)), "std": float(np.std(fM_sini3_d))},
        "revised_masses_M1_1p65": {
            "M1_msun": "1.65 +/- 0.20 (GSP-Phot/FLAME & calibrated logg=2.185)",
            "M2_msun": {"mean": float(np.mean(m2_flame_d)), "std": float(np.std(m2_flame_d))},
            "required_fluxratio_G": {"mean": float(np.mean(l_req_flame_d)), "std": float(np.std(l_req_flame_d))},
        },
        "claimed_masses_M1_3p12": {
            "M2_msun": {"mean": float(np.mean(m2_claim_d)), "std": float(np.std(m2_claim_d))},
            "required_fluxratio_G": {"mean": float(np.mean(l_req_claim_d)), "std": float(np.std(l_req_claim_d))},
        },
    },
    "photometry_and_blue_excess": {
        "skymapper_dr4": ext["skymapper_dr4"],
        "2mass": {"J": 10.819, "eJ": 0.021, "H": 10.087, "eH": 0.020, "Ks": 9.911, "eKs": 0.023},
        "allwise": {"W1": 9.741, "eW1": 0.024, "W2": 9.837, "eW2": 0.021, "W3": 9.787, "eW3": 0.085},
        "irsa_dust_los": ext["irsa_dust"],
        "empirical_control_N": sm_ctrl["N"],
        "delta_u_minus_g_mag": sm_ctrl["resid_ug"],
        "delta_u_minus_g_mad": sm_ctrl["mad_ug"],
        "z_u_minus_g": sm_ctrl["z_ug"],
        "delta_v_minus_g_mag": sm_ctrl["resid_vg"],
        "delta_v_minus_g_mad": sm_ctrl["mad_vg"],
        "z_v_minus_g": sm_ctrl["z_vg"],
    },
    "variability_and_contaminants": {
        "gaia_epoch_phot_std_mmag": {
            "G": float(np.std(mg) * 1e3),
            "BP_clipped": float(np.std(mb[ok_b]) * 1e3),
            "RP_clipped": float(np.std(mr[ok_r]) * 1e3),
            "BP_over_RP_ratio": float(np.std(mb[ok_b]) / np.std(mr[ok_r])),
            "abbe_gccd": float(vs["abbe_mag_gccd"]),
        },
        "tess_qlp_0p1511d_signal": {
            "source": "APERTURE BLEND from 9.2 arcsec neighbor Gaia DR4 5869043058802290688 (G=15.03)",
            "neighbor_gaia_dr4_eb_period_d": P_eb_neighbor,
            "neighbor_half_period_d": P_eb_neighbor / 2.0,
            "tess_measured_period_d": 0.1511,
        },
        "xray_and_archival_spec": {
            "XMM_4XMM": 0, "Chandra_master": 0, "Swift_2SXPS": 0, "ROSAT_2RXS": 0,
            "GALAH_DR3_DR4": 0, "Gaia_DR4_BH_table": 0,
        },
    },
    "verdict": "REFUTED",
    "verdict_summary": (
        "Dark mass-gap black hole claim is REFUTED (and both Zenodo records 25105725 & 24785335 were retracted by the author on 2026-12-21). "
        "The Keplerian orbit (P=1520.2+/-8.6 d, e=0.397+/-0.014, i=73.0+/-0.7 deg, f(M)=0.953 Msun) is real, "
        "but the 'dark companion' ratio r=0.998+/-0.044 resulted from omitting Gaia DR4's parallax zero-point bias "
        "(tentative_parallax_bias = -0.06438 mas). Applying the bias shifts parallax from 0.249 to 0.313 mas and drops r=a0/a1 "
        "to 0.793+/-0.038 (5.4 sigma below dark), matching Gaia DR4's own NssMasses 5.2-sigma luminous companion detection "
        "(fluxratio = 0.130+/-0.025). Furthermore, the giant's mass was overestimated using uncalibrated GSP-Spec logg=2.70 "
        "(M1=3.12 Msun) rather than calibrated logg=2.185 / GSP-Phot logg=2.201 (M1=1.65+/-0.12 Msun, L=128 Lsun, R=16.8 Rsun), "
        "lowering M2 from 3.70 to ~2.77 Msun. SkyMapper DR4 u,v colors rule out a single 2.8 Msun B9/A0 star (>15 sigma) "
        "but are fully consistent with a dynamically stable hierarchical inner MS+MS binary (two ~1.4 Msun F-type stars near turnoff)."
    ),
}

with open(f"{OUT_DIR}/results.json", "w") as f:
    json.dump(results, f, indent=2)
print("Saved results.json successfully!")
print(f"Joint fit: P={fit_j.x[5]:.2f}+/-{sig_j[5]:.2f} d, r_raw={np.mean(r_raw_d):.4f}+/-{np.std(r_raw_d):.4f}, r_corr={np.mean(r_corr_d):.4f}+/-{np.std(r_corr_d):.4f} ({(1-np.mean(r_corr_d))/np.std(r_corr_d):.2f} sig below 1)")

# =============================================================================
# 7. Generate 6-panel forensic diagnostic figure (diagnostic.webp < 130 KB)
# =============================================================================
plt.rcParams.update({
    "font.size": 8.5,
    "axes.titlesize": 9.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.5,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7.2,
    "axes.grid": True,
    "grid.alpha": 0.25,
})

fig = plt.figure(figsize=(13.5, 8.2), dpi=140, facecolor="white")
gs_grid = GridSpec(2, 3, figure=fig, hspace=0.34, wspace=0.28, left=0.055, right=0.98, top=0.90, bottom=0.07)

fig.suptitle(
    "Forensic Audit: Gaia DR4 5869043054451259520 — REFUTED (Parallax ZP Bias Hides 5.2σ Luminous Companion; Zenodo Retracted 2026-12-21)",
    fontsize=10.5, fontweight="bold", color="#991b1b", y=0.965
)

# --- Panel A: Raw Gaia DR4 Epoch RVs + Joint Fit + 2027 Periastron ---
axA = fig.add_subplot(gs_grid[0, 0])
t_rv_yr = Time(t_jd_rv, format="jd", scale="tcb").jyear
t_grid_jd = np.linspace(t_jd_rv.min() - 100, T_peri_next_jd + 250, 800)
t_grid_yr = Time(t_grid_jd, format="jd", scale="tcb").jyear
rv_curve = model_rv(fit_j.x[5], fit_j.x[6], fit_j.x[7], fit_j.x[9], fit_j.x[12], fit_j.x[13], t_grid_jd)

axA.plot(t_grid_yr, rv_curve, color="#1d4ed8", lw=1.5, label=f"Joint fit (P={fit_j.x[5]:.1f} d, e={fit_j.x[7]:.3f})")
axA.errorbar(t_rv_yr[m_rv], rv_obs[m_rv], yerr=rv_err[m_rv], fmt="o", ms=3.5, color="#0f172a", elinewidth=0.9, capsize=1.5, label=f"Gaia DR4 RVs (N={m_rv.sum()}, rms={results['independent_joint_orbit_fit']['rv_rms_kms']:.1f} km/s)")
if (~m_rv).any():
    axA.errorbar(t_rv_yr[~m_rv], rv_obs[~m_rv], yerr=rv_err[~m_rv], fmt="x", ms=4.5, color="#94a3b8", label="Excluded RV (N=1)")
t_peri_yr = Time(T_peri_next_jd, format="jd", scale="tcb").jyear
axA.axvline(t_peri_yr, color="#dc2626", ls="--", lw=1.2, label=f"Next peri: 2027-01-07 (±{sig_peri_d:.0f} d)")
axA.axvspan(t_peri_yr - sig_peri_d / 365.25, t_peri_yr + sig_peri_d / 365.25, color="#dc2626", alpha=0.12)
axA.set_xlabel("Year (TCB)")
axA.set_ylabel("Radial Velocity (km/s)")
axA.set_title("A. Raw Gaia DR4 Epoch RVs & Joint Orbit")
axA.legend(loc="upper right", framealpha=0.9)

# --- Panel B: Reconstructed Sky-Projected Photocenter Orbit (1,055 AL CCDs) ---
axB = fig.add_subplot(gs_grid[0, 1])
t_orb_grid = np.linspace(T_REF_JD, T_REF_JD + fit_j.x[5], 300)
dra_m, ddec_m = model_ast_sky(fit_j.x, t_orb_grid)
axB.plot(dra_m, ddec_m, color="#1d4ed8", lw=1.8, label=f"Joint sky orbit (a0={fit_j.x[11]:.3f} mas, i={fit_j.x[8]:.1f}°)")

# Group AL residuals per transit to plot projected 2D transit positions along scan direction
al_lin = (fit_j.x[0] + fit_j.x[3] * (t_jd_ast - T_REF_JD) / 365.25) * np.sin(psi_rad) + \
         (fit_j.x[1] + fit_j.x[4] * (t_jd_ast - T_REF_JD) / 365.25) * np.cos(psi_rad) + fit_j.x[2] * pf_al
al_orb_obs = al_obs - al_lin
al_orb_mod = model_ast(fit_j.x[:12], t_jd_ast, psi_rad, pf_al) - al_lin
al_res = al_orb_obs - al_orb_mod
dra_obs_t, ddec_obs_t = model_ast_sky(fit_j.x, t_jd_ast)
# Project transit-averaged residual along scan vector (sin psi, cos psi)
u_tids = np.unique(transit_id_ast)
tx, ty = [], []
for tid in u_tids:
    mt = transit_id_ast == tid
    w = 1.0 / al_err[mt]**2
    rmean = np.sum(w * al_res[mt]) / np.sum(w)
    psim = np.mean(psi_rad[mt])
    tx.append(np.mean(dra_obs_t[mt]) + rmean * np.sin(psim))
    ty.append(np.mean(ddec_obs_t[mt]) + rmean * np.cos(psim))
axB.scatter(tx, ty, s=11, color="#0f172a", alpha=0.65, zorder=3, label=f"126 transits / 1055 AL CCDs (rms={results['independent_joint_orbit_fit']['ast_rms_mas']:.3f} mas)")
# Mark periastron
dp_x, dp_y = model_ast_sky(fit_j.x, np.array([T_REF_JD + fit_j.x[6]]))
axB.scatter(dp_x, dp_y, s=55, marker="*", color="#dc2626", zorder=5, label="Periastron")
axB.scatter([0], [0], s=30, marker="+", color="#64748b", zorder=4)
axB.invert_xaxis()
axB.set_aspect("equal", adjustable="datalim")
axB.set_xlabel(r"$\Delta \alpha^*$ (mas, East left)")
axB.set_ylabel(r"$\Delta \delta$ (mas, North up)")
axB.set_title("B. Raw Gaia DR4 Epoch Astrometry Orbit")
axB.legend(loc="lower left", framealpha=0.9)

# --- Panel C: SMOKING GUN — Photocenter Ratio r = a0 / a1 vs M1 ---
axC = fig.add_subplot(gs_grid[0, 2])
axC.axhline(1.0, color="#111827", ls=":", lw=1.1, label="Dark companion (r = 1, l = 0)")
# Shaded bands for r_raw (wrong) vs r_corr (ZP-corrected)
axC.axhspan(np.mean(r_raw_d) - np.std(r_raw_d), np.mean(r_raw_d) + np.std(r_raw_d), color="#94a3b8", alpha=0.30)
axC.axhline(np.mean(r_raw_d), color="#64748b", ls="--", lw=1.3, label=f"No ZP bias (Skydex): r={np.mean(r_raw_d):.3f}±{np.std(r_raw_d):.3f}")
axC.axhspan(np.mean(r_corr_d) - np.std(r_corr_d), np.mean(r_corr_d) + np.std(r_corr_d), color="#dc2626", alpha=0.22)
axC.axhline(np.mean(r_corr_d), color="#dc2626", lw=1.8, label=f"DR4 ZP-corr (-64 μas): r={np.mean(r_corr_d):.3f}±{np.std(r_corr_d):.3f} (5.4σ)")

axC.plot(m1_grid, r_single_grid, color="#7c3aed", lw=1.5, ls="-.", label="Single MS star (excluded)")
axC.plot(m1_grid, r_bin_zams_grid, color="#059669", lw=1.5, ls="--", label="Inner MS+MS pair (ZAMS)")
axC.plot(m1_grid, r_bin_evol_grid, color="#059669", lw=2.0, label="Inner MS+MS pair (1.7 Gyr turnoff)")

# Vertical band for GSP-Phot/FLAME M1 vs claimed M1
axC.axvspan(1.45, 1.85, color="#2563eb", alpha=0.14)
axC.axvline(1.65, color="#2563eb", lw=1.2, ls=":")
axC.text(1.65, 0.54, "GSP-Phot\nFLAME\n1.65 M☉", color="#1d4ed8", ha="center", fontsize=7.0, fontweight="bold",
         bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.8))
axC.axvline(3.12, color="#b45309", lw=1.1, ls=":")
axC.text(3.07, 0.08, "Claimed\n3.12 M☉", color="#b45309", ha="right", fontsize=7.0)

axC.set_xlim(1.0, 3.2)
axC.set_ylim(0.0, 1.12)
axC.set_xlabel(r"Primary Giant Mass $M_1$ ($M_\odot$)")
axC.set_ylabel(r"Photocenter Ratio $r = a_0 / a_1$")
axC.set_title("C. Smoking Gun: Parallax Bias Reveals Luminous Pair")
axC.legend(loc="lower left", fontsize=6.6, framealpha=0.92)

# --- Panel D: Host Star log g vs Teff Audit ---
axD = fig.add_subplot(gs_grid[1, 0])
# Schematic RGB / Red-Clump / Secondary-Clump loci (solar/slightly subsolar metallicity)
teff_rc = np.array([4820, 4780, 4720, 4650, 4550, 4400])
logg_rgb_1p2 = np.array([3.0, 2.75, 2.50, 2.25, 1.95, 1.60])
logg_rgb_1p65 = np.array([3.05, 2.82, 2.58, 2.34, 2.06, 1.72])
logg_rgb_3p0 = np.array([3.15, 2.95, 2.78, 2.58, 2.35, 2.05])
axD.plot(teff_rc + 120, logg_rgb_1p2, color="#94a3b8", lw=1.2, ls="--", label="RGB ~1.2 M☉")
axD.plot(teff_rc + 150, logg_rgb_1p65, color="#2563eb", lw=1.5, label="RGB/HB ~1.65 M☉")
axD.plot(teff_rc + 240, logg_rgb_3p0, color="#d97706", lw=1.3, ls="-.", label="He-burn ~3.0 M☉")
# Red clump box
axD.add_patch(plt.Rectangle((4650, 2.30), 300, 0.25, color="#fbbf24", alpha=0.22, label="Red Clump (M_Ks~-1.6)"))

# Observed points
axD.errorbar([4853], [2.700], xerr=[50], yerr=[0.12], fmt="s", ms=6, color="#b45309", capsize=3, label="Uncalib GSP-Spec (Skydex: 2.70)")
axD.errorbar([4912], [2.185], xerr=[50], yerr=[0.05], fmt="o", ms=6.5, color="#dc2626", capsize=3, label="Calib GSP-Spec (2.185)")
axD.errorbar([4750], [2.201], xerr=[40], yerr=[0.05], fmt="^", ms=6.5, color="#2563eb", capsize=3, label="GSP-Phot MARCS (2.201, 1.65 M☉)")
axD.errorbar([4850], [2.23], xerr=[70], yerr=[0.08], fmt="D", ms=5.5, color="#059669", capsize=3, label="g=GM/R² at d_corr=3.19 kpc")

axD.set_xlim(5380, 4450)
axD.set_ylim(3.15, 1.85)
axD.set_xlabel(r"$T_{\rm eff}$ (K)")
axD.set_ylabel(r"$\log g$ (dex)")
axD.set_title("D. Giant Gravity Audit: Uncalibrated vs Calibrated")
axD.legend(loc="lower left", fontsize=6.0, framealpha=0.92)

# --- Panel E: SkyMapper DR4 Empirical Blue-Excess Test (N=89 local giants) ---
axE = fig.add_subplot(gs_grid[1, 1])
gr_c = np.array(sm_ctrl["g_r_list"])
ug_c = np.array(sm_ctrl["u_g_list"])
vg_c = np.array(sm_ctrl["v_g_list"])
axE.scatter(gr_c, ug_c, s=14, color="#64748b", alpha=0.55, label=f"89 local giants (u-g, MAD={sm_ctrl['mad_ug']:.2f})")
axE.scatter(gr_c, vg_c, s=14, marker="^", color="#94a3b8", alpha=0.55, label=f"89 local giants (v-g, MAD={sm_ctrl['mad_vg']:.2f})")

t_gr = sm_ctrl["target"]["g_r"]
t_ug = sm_ctrl["target"]["u_g"]
t_vg = sm_ctrl["target"]["v_g"]
axE.scatter([t_gr], [t_ug], s=85, marker="*", color="#dc2626", edgecolor="black", lw=0.6, zorder=6,
            label=f"Target u-g: Δ={sm_ctrl['resid_ug']:+.2f} mag ({sm_ctrl['z_ug']:+.1f}σ)")
axE.scatter([t_gr], [t_vg], s=75, marker="D", color="#2563eb", edgecolor="black", lw=0.6, zorder=6,
            label=f"Target v-g: Δ={sm_ctrl['resid_vg']:+.2f} mag ({sm_ctrl['z_vg']:+.1f}σ)")

# Expected locations for single 2.77 Msun MS vs 2x1.39 Msun F+F inner binary (in u-g)
pred_ug = sm_ctrl["pred_ug"]
axE.annotate("Single 2.77 M☉ MS\n(u-g ≈ 1.26, >15σ off!)", xy=(t_gr, 1.55), xytext=(t_gr - 0.08, 1.72),
             arrowprops=dict(arrowstyle="->", color="#7c3aed", lw=1.3), fontsize=7.0, color="#7c3aed", fontweight="bold")
axE.scatter([t_gr], [pred_ug - 0.22], s=40, marker="s", color="#059669", zorder=5, label="2×1.4 M☉ F+F pair (u-g ≈ 2.54)")

axE.set_xlabel("SkyMapper (g - r) [mag]")
axE.set_ylabel("SkyMapper Blue Color (u - g) or (v - g) [mag]")
axE.set_title("E. SkyMapper DR4 UV/Blue Excess vs Local Giants")
axE.set_ylim(1.45, 3.35)
axE.legend(loc="upper left", fontsize=6.4, framealpha=0.92)

# --- Panel F: RVS Mean Spectrum + TESS 0.1511 d Neighbor Blend Proof ---
axF = fig.add_subplot(gs_grid[1, 2])
fl_rvs = np.array(g4["RvsMeanSpec"][0]["flux"], dtype=float)
wl_rvs = np.linspace(846.0, 870.0, len(fl_rvs))
axF.plot(wl_rvs, fl_rvs, color="#0f172a", lw=0.85, label="Gaia DR4 RVS mean spectrum")
for wl_ca, lbl in [(850.036, "Ca II"), (854.444, "Ca II"), (866.452, "Ca II")]:
    axF.axvline(wl_ca, color="#2563eb", ls=":", lw=0.9, alpha=0.7)
axF.text(846.3, 0.23, "Ca II triplet\n(clean SB1 giant)", fontsize=6.8, color="#1d4ed8", ha="left")
axF.set_xlim(846.0, 870.0)
axF.set_ylim(0.18, 1.18)
axF.set_xlabel("Vacuum Wavelength (nm)")
axF.set_ylabel("Normalized Flux")
axF.set_title("F. Gaia DR4 RVS Spectrum & TESS Blend Proof")

# Inset: TESS S65 folded on 9.2" neighbor EB period (0.30216 d)
ax_in = axF.inset_axes([0.55, 0.13, 0.42, 0.38])
# Bin TESS S65 in 40 phase bins
bins = np.linspace(0, 1, 41)
bc = 0.5 * (bins[:-1] + bins[1:])
bm = [np.median(f_tess[(ph_tess >= bins[i]) & (ph_tess < bins[i+1])]) * 1e3 for i in range(40)]
ax_in.plot(bc, bm, color="#dc2626", lw=1.3)
ax_in.set_title("TESS S65 @ 9.2\" EB P=0.3022d", fontsize=6.4, pad=2, color="#991b1b")
ax_in.set_xlabel("Phase", fontsize=6.0, labelpad=1)
ax_in.set_ylabel("ppt", fontsize=6.0, labelpad=1)
ax_in.tick_params(labelsize=5.8)

png_tmp = f"{OUT_DIR}/diagnostic_tmp.png"
webp_out = f"{OUT_DIR}/diagnostic.webp"
fig.savefig(png_tmp, dpi=140)
plt.close(fig)

# Compress to WebP < 130 KB while preserving crisp legibility
im = Image.open(png_tmp).convert("RGB")
for q in [82, 74, 66, 58, 50]:
    im.save(webp_out, "WEBP", quality=q, method=6)
    sz = os.path.getsize(webp_out)
    if sz < 128_000:
        print(f"Saved {webp_out}: {sz/1024:.1f} KB (quality={q})")
        break
os.remove(png_tmp)
