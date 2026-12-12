"""Fit Gaia DR4 epoch astrometry of one source: single-star model, constant acceleration, circular orbit.

Gaia measures a star's position along its scan direction only, once per CCD per transit. The archive column
centroid_pos_al (w, in mas) is that one-dimensional position on the tangent plane at (ra0, dec0). The Gaia DR4
data model gives: dw/d(ra*) = sin(scan_pos_angle), dw/d(dec) = cos(scan_pos_angle), dw/d(parallax) =
parallax_factor_al, dw/d(colour) = colour_factor_al. So every model below is linear:

  single star     w = (da + mua t) sin(th) + (dd + mud t) cos(th) + plx * pf  [+ dnu * cf]
  + acceleration  ... + 0.5 t^2 (a_ra sin(th) + a_dec cos(th))
  + blend model   ... + c3 cos(3 psi) + s3 sin(3 psi) + c5 cos(5 psi) + s5 sin(5 psi): a position bias that depends
                  on the scan direction psi, which is what an unresolved neighbour produces (the harmonics Gaia
                  DR4's own spurious_signal table uses for astrometry)
  + circular orbit of period P (any orientation projects to)
                  ... + (c1 cos(phi) + s1 sin(phi)) sin(th) + (c2 cos(phi) + s2 sin(phi)) cos(th), phi = 2 pi t / P

t is barycentric time in years from the catalogue reference epoch. The colour term (dnu, the pseudocolour) is
included when the catalogue solution estimated it (astrometric_params = 95). Weights follow the data model:
sigma^2 = centroid_pos_error_al^2 + agis_source_excess_noise^2, and only CCD measurements flagged
used_by_agis_al are used, which is what the published solution used.

Measurements from one transit share the satellite's attitude error, so they are not independent. Parameter
uncertainties therefore come from a covariance clustered by transit (the "sandwich" estimator), not from the
formal least-squares covariance.
"""
import csv, math
import numpy as np

YEAR_NS = 365.25 * 86400e9
REF_EPOCH = 2017.5  # Gaia DR4 reference epoch (TCB Julian year); obs_time_tcb counts ns from J2010.0


def _arr(s, kind=float):
    s = s.strip().strip('"').strip("()")
    if kind is bool:
        return np.array([x.strip().lower() == "true" for x in s.split(",")])
    return np.array([float("nan") if x.strip().lower() in ("nan", "null", "") else float(x) for x in s.split(",")])


def load_epochs(path):
    """Return per-CCD arrays for the measurements the published solution used."""
    t, sn, cs, pf, cf, w, sig, tr, fov, psi = [], [], [], [], [], [], [], [], [], []
    n_transits = 0
    for k, r in enumerate(csv.DictReader(open(path))):
        n_transits += 1
        tcb = _arr(r["obs_time_tcb"])
        th = np.radians(_arr(r["scan_pos_angle"]))
        pos, err = _arr(r["centroid_pos_al"]), _arr(r["centroid_pos_error_al"])
        used = _arr(r["used_by_agis_al"], bool)
        col = _arr(r["colour_factor_al"])
        exn = float(r["agis_source_excess_noise"] or 0.0)
        ok = used & np.isfinite(pos) & np.isfinite(err) & np.isfinite(tcb) & (np.abs(pos) < 1e5) & (err > 0)
        n = int(ok.sum())
        if n == 0:
            continue
        t += list((tcb[ok] + float(r["obs_time_bary_corr"])) / YEAR_NS + 2010.0 - REF_EPOCH)
        sn += list(np.sin(th[ok])); cs += list(np.cos(th[ok]))
        pf += [float(r["parallax_factor_al"])] * n
        cf += list(np.nan_to_num(col[ok]))
        w += list(pos[ok]); sig += list(np.hypot(err[ok], exn)); tr += [k] * n
        fov += [1 + ((int(r["transit_id"]) >> 15) & 3)] * n  # 1 = preceding, 2 = following field of view
        psi += list(th[ok])
    f = lambda x: np.asarray(x, float)
    return {"t": f(t), "sin": f(sn), "cos": f(cs), "pf": f(pf), "cf": f(cf), "w": f(w), "sig": f(sig),
            "transit": np.asarray(tr), "fov": np.asarray(fov), "psi": f(psi), "n_transits_rows": n_transits}


def design(d, model="single", colour=True, period=None, harmonics=False):
    t, s, c = d["t"], d["sin"], d["cos"]
    cols = [s, c, d["pf"], t * s, t * c]
    names = ["d_ra", "d_dec", "parallax", "pmra", "pmdec"]
    if colour:
        cols.append(d["cf"]); names.append("d_nu_eff")
    if harmonics:  # blend model: a bias that depends on scan direction (3rd and 5th harmonics of the scan angle)
        for k in (3, 5):
            cols += [np.cos(k * d["psi"]), np.sin(k * d["psi"])]; names += [f"cos{k}psi", f"sin{k}psi"]
    if model == "accel":
        cols += [0.5 * t * t * s, 0.5 * t * t * c]; names += ["a_ra", "a_dec"]
    if model == "orbit":
        ph = 2 * math.pi * t / period
        cols += [np.cos(ph) * s, np.sin(ph) * s, np.cos(ph) * c, np.sin(ph) * c]
        names += ["c_ra", "s_ra", "c_dec", "s_dec"]
    return np.column_stack(cols), names


def wls(A, y, sig, cluster=None):
    """Weighted least squares. Returns parameters, formal covariance, clustered covariance, chi2, residuals."""
    Aw, yw = A / sig[:, None], y / sig
    N = Aw.T @ Aw
    Ninv = np.linalg.inv(N)
    p = Ninv @ (Aw.T @ yw)
    r = yw - Aw @ p
    chi2 = float(r @ r)
    cov_cl = None
    if cluster is not None:
        ids = np.unique(cluster)
        meat = np.zeros_like(N)
        for g in ids:
            m = cluster == g
            v = Aw[m].T @ r[m]
            meat += np.outer(v, v)
        k = len(ids)
        cov_cl = Ninv @ meat @ Ninv * (k / max(k - 1, 1))
    return p, Ninv, cov_cl, chi2, r


def roman_rows(d, roman, colour=True, model="single", period=None):
    """Two extra observations for a Roman position: RA (scan angle 90 deg) and Dec (scan angle 0)."""
    t = roman["t"]
    rows = []
    for s, c, pf in ((1.0, 0.0, roman["pf_ra"]), (0.0, 1.0, roman["pf_dec"])):
        one = {"t": np.array([t]), "sin": np.array([s]), "cos": np.array([c]), "pf": np.array([pf]), "cf": np.array([0.0]),
               "psi": np.array([0.0])}
        rows.append(design(one, model, colour, period)[0][0])
    return np.array(rows)


def fit_source(d, colour, roman=None, periods=None):
    """All fits for one source. roman = {t, pf_ra, pf_dec, pos_ra, pos_dec, sig} with positions in mas from (ra0, dec0)."""
    out = {"n_ccd": int(len(d["w"])), "n_transits": int(len(np.unique(d["transit"]))),
           "t_span": [float(d["t"].min() + REF_EPOCH), float(d["t"].max() + REF_EPOCH)],
           "median_sigma_mas": float(np.median(d["sig"]))}
    A5, n5 = design(d, "single", colour)
    p5, cov5, cl5, chi5, r5 = wls(A5, d["w"], d["sig"], d["transit"])
    dof5 = len(d["w"]) - A5.shape[1]
    out["single"] = {"params": dict(zip(n5, map(float, p5))), "err_clustered": dict(zip(n5, map(float, np.sqrt(np.diag(cl5))))),
                     "err_formal": dict(zip(n5, map(float, np.sqrt(np.diag(cov5))))),
                     "chi2": chi5, "dof": dof5, "red_chi2": chi5 / dof5,
                     "uwe": math.sqrt(chi5 / dof5)}
    A7, n7 = design(d, "accel", colour)
    p7, cov7, cl7, chi7, r7 = wls(A7, d["w"], d["sig"], d["transit"])
    ia = [n7.index("a_ra"), n7.index("a_dec")]
    a = p7[ia]
    Ca = cl7[np.ix_(ia, ia)]
    out["accel"] = {"a_ra": float(a[0]), "a_dec": float(a[1]), "cov_clustered": Ca.tolist(),
                    "err_formal": [float(math.sqrt(cov7[i, i])) for i in ia],
                    "chi2": chi7, "delta_chi2_raw": chi5 - chi7, "red_chi2": chi7 / (dof5 - 2),
                    "wald_chi2_clustered": float(a @ np.linalg.solve(Ca, a))}
    if periods is not None:
        scan = []
        for P in periods:
            Ao, _ = design(d, "orbit", colour, P)
            _, _, _, chio, _ = wls(Ao, d["w"], d["sig"])
            scan.append(chi5 - chio)
        k = int(np.argmax(scan))
        out["orbit_scan"] = {"best_period_yr": float(periods[k]), "max_delta_chi2_raw": float(scan[k]),
                             "max_delta_chi2_scaled": float(scan[k] / max(1.0, chi5 / dof5)),
                             "delta_chi2_raw": [float(x) for x in scan]}
    if roman is not None:
        out["roman"] = joint_with_roman(d, colour, roman, p5, cl5, p7, cl7, chi5, chi7, periods)
    return out


def joint_with_roman(d, colour, roman, p5, cl5, p7, cl7, chi5, chi7, periods):
    yR = np.array([roman["pos_ra"], roman["pos_dec"]]); sR = np.array([roman["sig"], roman["sig"]])
    res = {}
    R5 = roman_rows(d, roman, colour, "single")
    pred = R5 @ p5
    Cp = R5 @ cl5 @ R5.T
    off = yR - pred
    C = Cp + np.diag(sR ** 2)
    res["offset_from_my_single_fit_mas"] = off.tolist()
    res["gaia_extrapolation_err_mas"] = np.sqrt(np.diag(Cp)).tolist()
    res["offset_chi2_2dof"] = float(off @ np.linalg.solve(C, off))
    R7 = roman_rows(d, roman, colour, "accel")
    pred7 = R7 @ p7
    C7 = R7 @ cl7 @ R7.T + np.diag(sR ** 2)
    off7 = yR - pred7
    res["gaia_only_accel_prediction_minus_single_mas"] = (pred7 - pred).tolist()
    res["gaia_only_accel_prediction_err_mas"] = np.sqrt(np.diag(R7 @ cl7 @ R7.T)).tolist()
    res["roman_vs_gaia_accel_extrapolation_chi2_2dof"] = float(off7 @ np.linalg.solve(C7, off7))
    # Joint fits: Gaia CCD rows plus the two Roman rows (each Roman row is its own cluster).
    scale = math.sqrt(max(1.0, chi5 / (len(d["w"]) - len(p5))))  # inflate Gaia errors to reduced chi2 = 1
    sig = np.concatenate([d["sig"] * scale, sR]); y = np.concatenate([d["w"], yR])
    for model, Rm in (("single", R5), ("accel", R7)):
        A = np.vstack([design(d, model, colour)[0], Rm])
        p, _, _, chi, r = wls(A, y, sig)
        res[f"joint_{model}"] = {"chi2": chi, "chi2_roman_rows": float(r[-2:] @ r[-2:]),
                                 "chi2_gaia_rows": float(r[:-2] @ r[:-2])}
        if model == "accel":
            res["joint_accel"]["a_ra"], res["joint_accel"]["a_dec"] = float(p[-2]), float(p[-1])
    res["gaia_chi2_scaled"] = {"single": chi5 / scale ** 2, "accel": chi7 / scale ** 2}
    # What a constant acceleration costs Gaia if it must also pass through the Roman point (2 dof).
    res["accel_tension_chi2_2dof"] = res["joint_accel"]["chi2"] - chi7 / scale ** 2
    if periods is not None:
        ten = []
        for P in periods:
            Ao = design(d, "orbit", colour, P)[0]
            _, _, _, chio, _ = wls(Ao, d["w"], d["sig"] * scale)
            A = np.vstack([Ao, roman_rows(d, roman, colour, "orbit", P)])
            p, _, _, chij, _ = wls(A, y, sig)
            amp = math.hypot(math.hypot(p[-4], p[-3]), math.hypot(p[-2], p[-1]))
            ten.append({"period_yr": float(P), "tension_chi2_2dof": chij - chio, "orbit_size_mas": amp,
                        "gaia_delta_chi2_vs_single": chi5 / scale ** 2 - float(chij - (chij - chio))})
        res["orbit_tension"] = ten
    return res


def exact_lever(d, colour, t_roman, pf=(0.0, 0.0)):
    """2x2 matrix L with (Roman offset from the single-star extrapolation) = L @ (a_ra, a_dec), for this
    source's actual epochs, scan angles and weights."""
    A5, _ = design(d, "single", colour)
    L = np.zeros((2, 2))
    roman = {"t": t_roman, "pf_ra": pf[0], "pf_dec": pf[1]}
    R5 = roman_rows(d, roman, colour, "single")
    for j, (ar, ad) in enumerate(((1.0, 0.0), (0.0, 1.0))):
        w = 0.5 * d["t"] ** 2 * (ar * d["sin"] + ad * d["cos"])
        p, *_ = wls(A5, w, d["sig"])
        true = 0.5 * t_roman ** 2 * np.array([ar, ad])
        L[:, j] = true - R5 @ p
    return L
