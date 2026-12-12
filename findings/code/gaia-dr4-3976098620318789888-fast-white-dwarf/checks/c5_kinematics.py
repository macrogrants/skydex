"""C4 + C5: tangential velocities, population membership, controls, and a false-positive estimate.

Tangential velocity = speed across the line of sight = 4.74 x proper motion / parallax.
There is no radial velocity for any of these stars, so everything here uses
only the two velocity components on the sky.

1. Calibration. The local mix of thin-disc, thick-disc and halo white dwarfs is
   fitted to real data: faint white dwarfs (absolute G > 14.8) within 71 pc from
   the Gentile Fusillo et al. 2021 Gaia EDR3 catalogue, whose parallaxes are
   good to 5 % or better. The three velocity distributions are the standard
   Gaussians of Bensby et al. 2003; only the three fractions are fitted.
2. Membership. For each target and each control star: the probability that it
   belongs to each population, integrating over the true distance allowed by the
   parallax and its error.
3. Search simulation. A simulated sky of white dwarfs with that mix is pushed
   through the cuts of the original search (proper motion > 350 mas/yr, parallax
   > 7.5 mas, parallax/error > 6, absolute G > 14.8, |b| > 15 deg) with Gaia DR4
   parallax errors for G = 20.3-21.0. Counting disc stars that come out with an
   observed tangential velocity above a threshold gives the expected number of
   false positives per whole-sky search.

Usage: python c5_kinematics.py <cache_dir> <c3_gaia_epoch_refit.json> <c3_wd5_joint_refit.json> <out.json>
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import K, TARGETS, csv_rows, fnum, gaia_tap, vizier_tsv, write_json  # noqa: E402

RNG = np.random.default_rng(20261211)
SUN = np.array([11.1, 12.24, 7.25])                      # Schoenrich et al. 2010, km/s (U to the Galactic centre)
POPS = {"thin": {"sig": (35.0, 20.0, 16.0), "vlag": -15.0, "h": 300.0},
        "thick": {"sig": (67.0, 38.0, 35.0), "vlag": -46.0, "h": 900.0},
        "halo": {"sig": (160.0, 90.0, 90.0), "vlag": -220.0, "h": 1e9}}   # Bensby et al. 2003; h = scale height, pc
NAMES = ("thin", "thick", "halo")
# ICRS -> Galactic rotation (IAU / Hipparcos)
AG = np.array([[-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
               [0.4941094278755837, -0.4448296299600112, 0.7469822444972189],
               [-0.8676661490190047, -0.1980763734312015, 0.4559837761750669]])
MG_RANGE = (12.0, 17.5)
CUTS = {"pm": 350.0, "plx": 7.5, "snr": 6.0, "MG": 14.8, "absb": 15.0}


def gal(ra, dec, pmra, pmdec):
    """l, b (rad) and proper motion along l and b (same units as input)."""
    a, d = np.radians(ra), np.radians(dec)
    r = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
    e_a = np.array([-np.sin(a), np.cos(a), 0 * a])
    e_d = np.array([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)])
    g = AG @ r
    l, b = np.arctan2(g[1], g[0]), np.arcsin(np.clip(g[2], -1, 1))
    e_l = np.array([-np.sin(l), np.cos(l), 0 * l])
    e_b = np.array([-np.sin(b) * np.cos(l), -np.sin(b) * np.sin(l), np.cos(b)])
    v = AG @ (e_a * pmra + e_d * pmdec)
    return l, b, np.sum(v * e_l, axis=0), np.sum(v * e_b, axis=0)


def tangent_gauss(l, b, pop):
    """Mean (2,) and covariance (2,2) of heliocentric (v_l, v_b) for a population at direction l, b."""
    e_l = np.array([-math.sin(l), math.cos(l), 0.0])
    e_b = np.array([-math.sin(b) * math.cos(l), -math.sin(b) * math.sin(l), math.cos(b)])
    P = np.vstack([e_l, e_b])
    mean = P @ (np.array([0.0, pop["vlag"], 0.0]) - SUN)
    cov = P @ np.diag(np.square(pop["sig"])) @ P.T
    return mean, cov, P


def logpdf2(v, mean, cov):
    d = v - mean
    inv = np.linalg.inv(cov)
    return -0.5 * np.einsum("...i,ij,...j->...", d, inv, d) - 0.5 * math.log(np.linalg.det(cov)) - math.log(2 * math.pi)


def calibrators(cache_dir):
    _, tabs = vizier_tsv({"-source": "J/MNRAS/508/3877/maincat", "Plx": ">14", "Pwd": ">0.75", "-out.max": "40000",
                          "-out": "GaiaEDR3,RA_ICRS,DE_ICRS,Plx,e_Plx,pmRA,pmDE,Gmag,BPmag,RPmag"}, cache_dir, timeout=300)
    rows = []
    for t in tabs:
        for r in t["rows"]:
            v = [fnum(r[k]) for k in ("RA_ICRS", "DE_ICRS", "Plx", "e_Plx", "pmRA", "pmDE", "Gmag")]
            if None in v or v[2] / v[3] < 20:
                continue
            rows.append(v + [fnum(r.get("RPmag"))])
    a = np.array([[x if x is not None else np.nan for x in r] for r in rows], float)
    MG = a[:, 6] + 5 * np.log10(a[:, 2]) - 10
    return a, MG


def fit_fractions(l, b, vl, vb, start=(0.75, 0.24, 0.01)):
    """EM for the three mixing fractions with fixed velocity ellipsoids (no scale-height term: all within 71 pc)."""
    logp = np.zeros((len(l), 3))
    for i in range(len(l)):
        for k, n in enumerate(NAMES):
            m, c, _ = tangent_gauss(l[i], b[i], POPS[n])
            logp[i, k] = logpdf2(np.array([vl[i], vb[i]]), m, c)
    f = np.array(start)
    for _ in range(500):
        w = np.exp(logp) * f
        w /= w.sum(axis=1, keepdims=True)
        new = w.mean(axis=0)
        if np.max(np.abs(new - f)) < 1e-7:
            break
        f = new
    return f, w


def membership(star, frac, tail=False, lf=None):
    """Posterior population probabilities for one star, marginalised over distance."""
    l, b, mul, mub = gal(star["ra"], star["dec"], star["pmra"], star["pmdec"])
    d = np.arange(15.0, 600.0, 0.25)                         # pc
    plx = 1000.0 / d
    z = (plx - star["plx"]) / star["plx_err"]
    if tail:                                                 # heavier tails: Student t (4 dof), scale 1.3 sigma
        z = z / 1.3
        like = (1 + z ** 2 / 4.0) ** (-2.5)
    else:
        like = np.exp(-0.5 * z ** 2)
    MG = star["G"] - 5 * np.log10(d) + 5
    phi = ((MG > MG_RANGE[0]) & (MG < MG_RANGE[1])).astype(float) if lf is None else np.interp(MG, lf[0], lf[1], 0, 0)
    v = np.column_stack([K * mul * d / 1000.0, K * mub * d / 1000.0])
    out, post_d = {}, {}
    for k, n in enumerate(NAMES):
        m, c, _ = tangent_gauss(float(l), float(b), POPS[n])
        dens = np.exp(logpdf2(v, m, c)) * (K * d / 1000.0) ** 2 * d ** 2 * like * phi \
            * np.exp(-np.abs(d * math.sin(b)) / POPS[n]["h"])
        out[n] = frac[k] * float(dens.sum())
        post_d[n] = dens
    tot = sum(out.values())
    res = {n: out[n] / tot for n in NAMES}
    mix = sum(frac[k] * post_d[n] for k, n in enumerate(NAMES))
    cdf = np.cumsum(mix) / mix.sum()
    dq = np.interp([0.16, 0.5, 0.84], cdf, d)
    vt = K * math.hypot(mul, mub) * dq / 1000.0
    return {"P_thin": round(res["thin"], 4), "P_thick": round(res["thick"], 4), "P_halo": round(res["halo"], 4),
            "distance_pc_16_50_84_with_population_prior": [round(float(x), 1) for x in dq],
            "vtan_kms_16_50_84_with_population_prior": [round(float(x), 1) for x in vt]}


def vtan_mc(star, n=200000):
    """Tangential velocity from parallax and proper motion alone (no population prior)."""
    p = RNG.normal(star["plx"], star["plx_err"], n)
    p = p[p > 0]
    vt = K * star["pm"] / p
    q = np.percentile(vt, [2.5, 16, 50, 84, 97.5])
    return {"vtan_kms_median": round(float(q[2]), 1), "vtan_kms_16_84": [round(float(q[1]), 1), round(float(q[3]), 1)],
            "vtan_kms_2.5_97.5": [round(float(q[0]), 1), round(float(q[4]), 1)],
            "vtan_point_estimate_kms": round(K * star["pm"] / star["plx"], 1),
            "P_vtan_above_200": round(float(np.mean(vt > 200)), 4), "P_vtan_above_150": round(float(np.mean(vt > 150)), 4),
            "parallax_snr": round(star["plx"] / star["plx_err"], 2)}


def rv_view(star):
    """What an (unmeasured) radial velocity would change. Velocities relative to the local standard of rest."""
    l, b, mul, mub = gal(star["ra"], star["dec"], star["pmra"], star["pmdec"])
    l, b = float(l), float(b)
    d = 1.0 / star["plx"]                                    # kpc, point estimate
    e_r = np.array([math.cos(b) * math.cos(l), math.cos(b) * math.sin(l), math.sin(b)])
    e_l = np.array([-math.sin(l), math.cos(l), 0.0])
    e_b = np.array([-math.sin(b) * math.cos(l), -math.sin(b) * math.sin(l), math.cos(b)])
    vt = K * d * (mul * e_l + mub * e_b)
    rows = {}
    for rv in (-300, -200, -100, 0, 100, 200, 300):
        u = vt + rv * e_r + SUN
        rows[str(rv)] = {"U": round(u[0], 1), "V": round(u[1], 1), "W": round(u[2], 1),
                         "total": round(float(np.linalg.norm(u)), 1), "V_rotation": round(232.0 + u[1], 1)}
    rv_grid = np.arange(-600, 601, 1.0)
    tot = np.array([np.linalg.norm(vt + r * e_r + SUN) for r in rv_grid])
    vrot = np.array([232.0 + (vt + r * e_r + SUN)[1] for r in rv_grid])
    retro = rv_grid[vrot < 0]
    pred = {}
    for n in NAMES:                                          # RV expected under each population, given the sky velocity
        mean3 = np.array([0.0, POPS[n]["vlag"], 0.0]) - SUN
        C = np.diag(np.square(POPS[n]["sig"]))
        P = np.vstack([e_l, e_b])
        S_tt, S_rt, S_rr = P @ C @ P.T, e_r @ C @ P.T, e_r @ C @ e_r
        vt2 = P @ vt
        mu = e_r @ mean3 + S_rt @ np.linalg.inv(S_tt) @ (vt2 - P @ mean3)
        sd = math.sqrt(S_rr - S_rt @ np.linalg.inv(S_tt) @ S_rt)
        pred[n] = {"mean_kms": round(float(mu), 0), "sd_kms": round(sd, 0)}
    vt_near = vt * star["plx"] / (star["plx"] + star["plx_err"])          # the same star 1 sigma nearer
    tot_near = np.array([np.linalg.norm(vt_near + r * e_r + SUN) for r in rv_grid])
    return {"at_point_parallax": True, "by_rv_kms": rows, "min_total_velocity_kms": round(float(tot.min()), 1),
            "min_total_velocity_kms_parallax_plus_1sigma": round(float(tot_near.min()), 1),
            "rv_at_min_total": float(rv_grid[tot.argmin()]),
            "rv_range_for_total_below_180": [float(rv_grid[tot < 180].min()), float(rv_grid[tot < 180].max())]
            if (tot < 180).any() else None,
            "retrograde_if_rv": (f"> {retro.min():.0f}" if retro.size and retro.max() >= 600 else
                                 f"< {retro.max():.0f}" if retro.size and retro.min() <= -600 else
                                 "any" if retro.size == rv_grid.size else "never" if not retro.size else
                                 f"{retro.min():.0f} to {retro.max():.0f}"),
            "predicted_heliocentric_rv": pred, "rotation_speed_of_lsr_assumed_kms": 232.0}


def simulate(frac, cal_MG_40, n40, sig_sample, factor=300, k_err=1.0, tail=False):
    """Expected counts per whole-sky search, by population and observed tangential velocity."""
    R = 220.0
    dens = n40 / (4.0 / 3.0 * math.pi * 40.0 ** 3)           # stars per pc^3 in the calibrator M_G range
    res = {}
    for k, n in enumerate(NAMES):
        N = RNG.poisson(dens * frac[k] * 4.0 / 3.0 * math.pi * R ** 3 * factor)
        d = R * RNG.random(N) ** (1 / 3.0)
        sinb = RNG.uniform(-1, 1, N)
        b = np.arcsin(sinb)
        l = RNG.uniform(0, 2 * math.pi, N)
        keep = (np.abs(np.degrees(b)) > CUTS["absb"]) & (RNG.random(N) < np.exp(-np.abs(d * sinb) / POPS[n]["h"]))
        d, b, l = d[keep], b[keep], l[keep]
        MG = RNG.choice(cal_MG_40, len(d))
        G = MG + 5 * np.log10(d) - 5
        keep = (G > 20.3) & (G < 21.0)
        d, b, l, G = d[keep], b[keep], l[keep], G[keep]
        uvw = RNG.normal(0, 1, (len(d), 3)) * np.array(POPS[n]["sig"]) + np.array([0.0, POPS[n]["vlag"], 0.0]) - SUN
        e_l = np.column_stack([-np.sin(l), np.cos(l), 0 * l])
        e_b = np.column_stack([-np.sin(b) * np.cos(l), -np.sin(b) * np.sin(l), np.cos(b)])
        vt = np.hypot(np.sum(uvw * e_l, 1), np.sum(uvw * e_b, 1))
        plx = 1000.0 / d
        pm = vt / K * plx
        sig = RNG.choice(sig_sample, len(d))
        noise = RNG.standard_t(4, len(d)) * 1.3 if tail else RNG.normal(0, 1, len(d))
        obs = plx + noise * sig * k_err
        ok = (pm > CUTS["pm"]) & (obs > CUTS["plx"]) & (obs / sig > CUTS["snr"]) & \
             (G + 5 * np.log10(np.clip(obs, 1e-3, None)) - 10 > CUTS["MG"])
        vobs = K * pm[ok] / obs[ok]
        res[n] = {"pass_cuts": len(vobs) / factor, "v_obs_150_200": float(np.sum((vobs > 150) & (vobs <= 200))) / factor,
                  "v_obs_above_200": float(np.sum(vobs > 200)) / factor,
                  "v_obs_above_220": float(np.sum(vobs > 220)) / factor,
                  "v_obs_above_300": float(np.sum(vobs > 300)) / factor,
                  "true_v_below_150_but_obs_above_200": float(np.sum((vobs > 200) & (vt[ok] < 150))) / factor}
    return res


def main():
    cache_dir, refit_path, wd5_path, out_path = sys.argv[1:5]
    refit = json.load(open(refit_path))["stars"]
    wd5 = json.load(open(wd5_path))
    out = {"solar_motion_kms": SUN.tolist(), "populations": POPS, "cuts_of_original_search": CUTS}

    # ---- 1. calibration on real nearby faint white dwarfs -----------------
    a, MG = calibrators(cache_dir)
    faint = MG > 14.8
    l, b, mul, mub = gal(a[:, 0], a[:, 1], a[:, 4], a[:, 5])
    vl, vb = K * mul / a[:, 2], K * mub / a[:, 2]
    vt = np.hypot(vl, vb)
    frac_all, _ = fit_fractions(l, b, vl, vb)
    frac, w = fit_fractions(l[faint], b[faint], vl[faint], vb[faint])
    boots = []
    idx = np.flatnonzero(faint)
    for _ in range(40):
        s = RNG.choice(idx, len(idx))
        boots.append(fit_fractions(l[s], b[s], vl[s], vb[s], start=frac)[0])
    boots = np.array(boots)
    in40 = faint & (a[:, 2] > 25.0)
    # Does the fitted mix reproduce the fast tail of the real sample? Draw velocities for the same sky positions.
    reps, lf_, bf_ = 200, l[faint], b[faint]
    counts = {"100-150": 0.0, "150-200": 0.0, "above_200": 0.0}
    for k, n in enumerate(NAMES):
        npop = RNG.binomial(len(lf_) * reps, frac[k])
        j = RNG.integers(0, len(lf_), npop)
        uvw = RNG.normal(0, 1, (npop, 3)) * np.array(POPS[n]["sig"]) + np.array([0.0, POPS[n]["vlag"], 0.0]) - SUN
        e_l = np.column_stack([-np.sin(lf_[j]), np.cos(lf_[j]), 0 * j])
        e_b = np.column_stack([-np.sin(bf_[j]) * np.cos(lf_[j]), -np.sin(bf_[j]) * np.sin(lf_[j]), np.cos(bf_[j])])
        v = np.hypot(np.sum(uvw * e_l, 1), np.sum(uvw * e_b, 1))
        counts["100-150"] += np.sum((v > 100) & (v <= 150)) / reps
        counts["150-200"] += np.sum((v > 150) & (v <= 200)) / reps
        counts["above_200"] += np.sum(v > 200) / reps
    tail_check = {"observed": {"100-150": int(np.sum((vt[faint] > 100) & (vt[faint] <= 150))),
                               "150-200": int(np.sum((vt[faint] > 150) & (vt[faint] <= 200))),
                               "above_200": int(np.sum(vt[faint] > 200))},
                  "model_expected": {k: round(float(v), 1) for k, v in counts.items()}}
    out["calibration"] = {
        "sample": "Gentile Fusillo+ 2021 (VizieR J/MNRAS/508/3877), parallax > 14 mas, P_WD > 0.75, parallax S/N > 20",
        "n_all": int(len(a)), "n_faint_MG_above_14.8": int(faint.sum()),
        "fitted_fractions_faint": dict(zip(NAMES, [round(float(x), 4) for x in frac])),
        "fitted_fractions_faint_bootstrap_sd": dict(zip(NAMES, [round(float(x), 4) for x in boots.std(axis=0)])),
        "fitted_fractions_all_magnitudes": dict(zip(NAMES, [round(float(x), 4) for x in frac_all])),
        "observed_fraction_faint_vtan_above": {str(v): round(float(np.mean(vt[faint] > v)), 4) for v in (100, 150, 200)},
        "n_faint_vtan_above_200": int(np.sum(vt[faint] > 200)),
        "velocity_tail_check_counts": tail_check,
        "n_faint_within_40pc": int(in40.sum()),
        "density_faint_per_pc3": float(in40.sum() / (4 / 3 * math.pi * 40 ** 3))}
    print("calibration:", out["calibration"]["fitted_fractions_faint"], "n", int(faint.sum()), "tail check:", tail_check)
    priors = {"fitted (this work)": frac, "Torres+ 2019 (0.74/0.25/0.01)": np.array([0.74, 0.25, 0.01]),
              "low halo (0.80/0.198/0.002)": np.array([0.80, 0.198, 0.002])}

    # ---- 2. membership for targets and controls ----------------------------
    def star_from(sid, rec):
        m = rec[rec["refit_matching_catalogue_model"]]
        c = rec["catalogue"]
        return {"ra": c["ra"], "dec": c["dec"], "G": c["phot_g_mean_mag"], "plx": m["parallax"],
                "plx_err": max(m["parallax_err"], rec["bootstrap"]["parallax_sd"]), "pmra": m["pmra"],
                "pmdec": m["pmdec"], "pm": math.hypot(m["pmra"], m["pmdec"]),
                "plx_err_formal": m["parallax_err"], "plx_err_bootstrap": rec["bootstrap"]["parallax_sd"]}

    out["stars"], out["controls"] = {}, {}
    for sid, rec in refit.items():
        if rec.get("status") == "not checked":
            continue
        st = star_from(sid, rec)
        if sid == wd5["primary"]:                           # WD5: use the fit to all its transits
            j = wd5["joint"]
            st.update(plx=j["fit"]["parallax"], plx_err=max(j["fit"]["parallax_err"], j["bootstrap"]["parallax_sd"]),
                      pmra=j["fit"]["pmra"], pmdec=j["fit"]["pmdec"], pm=math.hypot(j["fit"]["pmra"], j["fit"]["pmdec"]),
                      plx_err_formal=j["fit"]["parallax_err"], plx_err_bootstrap=j["bootstrap"]["parallax_sd"])
        r = {"label": rec["label"], "role": rec["role"], "adopted": {k: round(v, 4) for k, v in st.items()}}
        r.update(vtan_mc(st))
        r["membership"] = {name: membership(st, f) for name, f in priors.items()}
        r["membership"]["fitted, heavy-tailed parallax error"] = membership(st, frac, tail=True)
        if rec["role"] == "target":
            lg, bg, _, _ = gal(st["ra"], st["dec"], st["pmra"], st["pmdec"])
            r["l_deg"], r["b_deg"] = round(math.degrees(lg) % 360, 4), round(math.degrees(bg), 4)
            r["radial_velocity_view"] = rv_view(st)
            out["stars"][sid] = r
        else:
            out["controls"][sid] = r
    for sid, r in out["stars"].items():
        m = r["membership"]["fitted (this work)"]
        print(r["label"], "vtan", r["vtan_kms_median"], r["vtan_kms_16_84"], "P>200", r["P_vtan_above_200"],
              "| P thin/thick/halo", m["P_thin"], m["P_thick"], m["P_halo"])
    ctrl = out["controls"].values()
    pos = [c for c in ctrl if c["role"] == "halo_positive"]
    neg = [c for c in ctrl if c["role"] == "disc_negative"]

    def flagged(c):
        return c["vtan_kms_median"] > 200.0

    def halo_like(c):
        return c["membership"]["fitted (this work)"]["P_halo"] > 0.5
    out["control_summary"] = {
        "rule_velocity": "flag if median tangential velocity > 200 km/s", "rule_membership": "flag if P(halo) > 0.5",
        "halo_positives": {"n": len(pos), "flagged_velocity": sum(map(flagged, pos)),
                           "flagged_membership": sum(map(halo_like, pos))},
        "disc_negatives": {"n": len(neg), "flagged_velocity": sum(map(flagged, neg)),
                           "flagged_membership": sum(map(halo_like, neg)),
                           "max_P_halo": max((c["membership"]["fitted (this work)"]["P_halo"] for c in neg), default=None),
                           "max_vtan_median": max((c["vtan_kms_median"] for c in neg), default=None)}}
    print("controls:", out["control_summary"])

    # ---- 3. search simulation ----------------------------------------------
    try:
        rows = csv_rows(gaia_tap(
            "SELECT phot_g_mean_mag, parallax_error FROM gaiadr4.gaia_source WHERE random_index BETWEEN 0 AND 400000 "
            "AND phot_g_mean_mag BETWEEN 20.3 AND 21.0 AND parallax_error IS NOT NULL AND (b > 15 OR b < -15)",
            cache_dir, timeout=170))
        sig_sample = np.array([fnum(r["parallax_error"]) for r in rows if fnum(r["parallax_error"])])
        sig_src = f"{len(sig_sample)} random Gaia DR4 sources with G = 20.3-21.0 and |b| > 15 deg"
        if len(sig_sample) < 200:
            raise RuntimeError("too few rows")
    except Exception as e:
        sig_sample = np.array([s["adopted"]["plx_err_formal"] for s in list(out["stars"].values()) + neg])
        sig_src = f"fallback: formal errors of the {len(sig_sample)} targets and faint disc controls ({e})"
    out["simulation"] = {"parallax_error_source": sig_src,
                         "parallax_error_mas_pct_16_50_84": [round(float(x), 3) for x in np.percentile(sig_sample, [16, 50, 84])],
                         "magnitude_range": [20.3, 21.0], "assumes": "Gaia complete to G = 21.0 (an upper bound on counts)",
                         "runs": {}}
    cal40 = MG[(MG > 13.5) & (a[:, 2] > 25.0)]
    n40 = len(cal40)
    for name, kw in (("gaussian errors", {}), ("errors x1.4", {"k_err": 1.4}), ("heavy tails (t4, x1.3)", {"tail": True})):
        out["simulation"]["runs"][name] = {
            pname: simulate(f, cal40, n40, sig_sample, **kw) for pname, f in priors.items()}
    base = out["simulation"]["runs"]["gaussian errors"]["fitted (this work)"]
    print("simulation (fitted prior, gaussian):", json.dumps(base))
    write_json(out_path, out)


if __name__ == "__main__":
    main()
