"""The decisive test (check C8): where the star should be in a later image if the acceleration is real.

Fits one constant acceleration to the Gaia DR4 epoch astrometry and the Roman position together, then predicts the
star's offset from the Gaia DR4 single-star (straight-line) ephemeris at later dates. Three outcomes are told apart:
  acceleration real          the offset keeps growing as listed;
  fixed neighbour or colour  the offset stays near its 2026.77 value;
  one-off image error        the offset is near zero.

Usage: python c8_predictions.py <epoch csv of the target> <gaia_target.csv> <roman_summary.json> <gaia_epoch_test.json> <out.json>
"""
import csv, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gaia_epoch_lib as L


def main():
    ep, gcsv, rsum, test, outp = sys.argv[1:6]
    cat = next(csv.DictReader(open(gcsv)))
    rom = json.load(open(rsum))["frames"][0]
    k = json.load(open(test))["calibration"]["k_used"]
    m = rom["methods"][rom["best_method"]]
    d = L.load_epochs(ep)
    colour = int(cat["astrometric_params"]) == 95
    t_R = rom["epoch_tcb_jyear"] - L.REF_EPOCH
    off = np.array(m["target_offset_ra_dec_mas"]); sig_R = float(np.mean(m["similar_flux"]["robust_scatter_ra_dec_mas"]))
    plx, pmra, pmdec = float(cat["parallax"]), float(cat["pmra"]), float(cat["pmdec"])
    pf = (rom["target"]["pf_ra"], rom["target"]["pf_dec"])
    roman = {"t": t_R, "pf_ra": pf[0], "pf_dec": pf[1]}
    A = np.vstack([L.design(d, "accel", colour)[0], L.roman_rows(d, roman, colour, "accel")])
    y = np.concatenate([d["w"], [pmra * t_R + plx * pf[0] + off[0], pmdec * t_R + plx * pf[1] + off[1]]])
    sig = np.concatenate([d["sig"], [sig_R, sig_R]])
    cluster = np.concatenate([d["transit"], [10 ** 6, 10 ** 6 + 1]])
    p, cov, cl, chi2, _ = L.wls(A, y, sig, cluster)
    n7 = L.design(d, "accel", colour)[1]
    i = [n7.index("a_ra"), n7.index("a_dec")]
    a, Ca = p[i], cl[np.ix_(i, i)] * k * k
    out = {"joint_acceleration_mas_yr2": {"a_ra": float(a[0]), "a_dec": float(a[1]), "err_ra": float(math.sqrt(Ca[0, 0])), "err_dec": float(math.sqrt(Ca[1, 1])),
                                          "total": float(np.hypot(*a)), "pa_deg": float(math.degrees(math.atan2(a[0], a[1])) % 360),
                                          "significance_wald_2dof": float(a @ np.linalg.solve(Ca, a))},
           "inputs": {"roman_offset_ra_dec_mas": off.tolist(), "roman_sigma_mas": sig_R, "error_inflation_k": k},
           "predicted_offset_from_gaia_dr4_straight_line": []}
    for epoch in (2026.77229, 2027.77, 2028.77, 2029.77, 2031.77):
        Lm = L.exact_lever(d, colour, epoch - L.REF_EPOCH)
        o = Lm @ a
        Co = Lm @ Ca @ Lm.T
        out["predicted_offset_from_gaia_dr4_straight_line"].append({
            "epoch_jyear": epoch, "offset_ra_mas": float(o[0]), "offset_dec_mas": float(o[1]), "err_ra_mas": float(math.sqrt(Co[0, 0])),
            "err_dec_mas": float(math.sqrt(Co[1, 1])), "total_mas": float(np.hypot(*o)),
            "growth_since_2026p77_mas": float(np.hypot(*(o - L.exact_lever(d, colour, t_R) @ a)))})
    # physical scale, for the Inferred section
    dist_pc = 1000.0 / plx
    a_au = float(np.hypot(*a)) * 1e-3 * dist_pc  # AU / yr^2
    out["physical"] = {"distance_pc": dist_pc, "acceleration_au_yr2": a_au, "acceleration_m_s_yr": a_au * 4740.47,
                       "minimum_companion_mass_msun_at_projected_separation_au": {str(r): a_au * r * r / (4 * math.pi ** 2) for r in (5, 8, 10, 15, 20, 30)},
                       "note": "M2 >= a r^2 / G for a companion at true separation r pulling in the plane of the sky; a pull partly along the line of sight needs more mass"}
    # circular orbit seen face-on around a white dwarf of assumed mass M1: the pull on the white dwarf is
    # 4 pi^2 M2 / r^2 with r = ((M1 + M2) P^2)^(1/3) au; solve for M2 at each period P
    def m2(P, M1):
        x = 0.1
        for _ in range(200):
            x = a_au / (4 * math.pi ** 2) * ((M1 + x) * P * P) ** (2.0 / 3.0)
        return x
    out["physical"]["minimum_companion_mass_msun_circular_face_on"] = {
        f"M1={M1}": {str(P): round(m2(P, M1), 3) for P in (8, 9, 10, 11, 15, 20, 30, 50)} for M1 in (0.6, 0.8)}
    json.dump(out, open(outp, "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
