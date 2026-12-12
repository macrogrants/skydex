"""C3 for WD5: fit all of Gaia's transits of this star, not only the 17 the catalogue row used.

Gaia DR4 split this fast-moving faint star into three entries (see
gaia_rows.json): the published one, Gaia DR4 5042336140021918464, built from 17
transits in 2015-2016, and two unpublished position-only entries in
all_source_astrometry (...918208 with 6 transits, ...918336 with 4). The
published parallax therefore rests on 1.3 years of data, where parallax and
proper motion are hard to separate.

This script puts the transits of all three entries on one reference point and
fits them together. It also checks the siblings really are the same star: the
solution from the published entry alone must predict where the sibling
transits fall.

Usage: python c3_wd5_joint_refit.py <cache_dir> <out.json> [table.csv]
"""
import csv
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c3_gaia_epoch_refit import by_transit, design, fetch_epochs, fit_block, observations, pct, wls  # noqa: E402
from common import K, fnum, write_json  # noqa: E402

PRIMARY = 5042336140021918464
SIBLINGS = [5042336140021918208, 5042336140021918336]
RNG = np.random.default_rng(20261211)
N_BOOT, N_NULL = 2000, 1000


def load(sid, cache_dir, ref=None, excess=None):
    rows = fetch_epochs(sid, cache_dir)
    ra0, dec0 = fnum(rows[0]["ra0"]), fnum(rows[0]["dec0"])
    obs = observations(rows)
    for x in obs:
        x["entry"] = sid
        if ref is not None:
            # shift from this entry's reference point to the primary's (mas, tangent plane)
            da = (ra0 - ref[0]) * math.cos(math.radians(ref[1])) * 3.6e6
            dd = (dec0 - ref[1]) * 3.6e6
            th = math.radians(x["theta"])
            x["w"] += da * math.sin(th) + dd * math.cos(th)
            # position-only sibling fits carry an inflated source excess noise; use the primary's
            x["sig"] = math.hypot(x["err"], excess)
            x["used"] = True
    return obs, (ra0, dec0), fnum(rows[0]["agis_source_excess_noise"]) or 0.0, len(rows)


def clip(obs, six, k=4.0):
    """Drop CCD observations more than k sigma from a first joint fit (siblings have no Gaia 'used' flag)."""
    A = design(obs, six)
    y = np.array([x["w"] for x in obs])
    sig = np.array([x["sig"] for x in obs])
    keep = np.ones(len(obs), bool)
    for _ in range(5):
        p, cov, chi2, res = wls(A[keep], y[keep], sig[keep])
        new = np.abs((y - A @ p) / sig) < k
        if (new == keep).all():
            break
        keep = new
    return [x for x, m in zip(obs, keep) if m], int((~keep).sum())


def summarise(obs, six):
    main = fit_block(obs, six)
    groups = by_transit(obs)
    boots = []
    for _ in range(N_BOOT):
        pick = RNG.integers(0, len(groups), len(groups))
        try:
            b = fit_block([x for i in pick for x in groups[i]], six)
            boots.append((b["parallax"], b["pmra"], b["pmdec"]))
        except np.linalg.LinAlgError:
            pass
    boots = np.array(boots)
    ok = boots[:, 0] > 0
    vt = K * np.hypot(boots[ok, 1], boots[ok, 2]) / boots[ok, 0]
    jk = {}
    for yr in sorted({int(math.floor(x["tau"] + 2017.5)) for x in obs}):
        o = [x for x in obs if int(math.floor(x["tau"] + 2017.5)) != yr]
        j = fit_block(o, six)
        jk[str(yr)] = {"parallax": round(j["parallax"], 3), "parallax_err": round(j["parallax_err"], 3),
                       "pmra": round(j["pmra"], 3), "pmdec": round(j["pmdec"], 3), "n_dropped": len(obs) - len(o)}
    fw = [g[0]["f_w"] for g in groups]
    nulls = []
    for _ in range(N_NULL):
        perm = RNG.permutation(len(groups))
        nulls.append(fit_block([dict(x, f_w=fw[perm[i]]) for i, g in enumerate(groups) for x in g], six)["parallax"])
    nulls = np.array(nulls)
    vals = [v["parallax"] for v in jk.values()]
    return {
        "fit": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in main.items()},
        "n_transits": len(groups),
        "time_span_yr": [round(min(x["tau"] for x in obs) + 2017.5, 3), round(max(x["tau"] for x in obs) + 2017.5, 3)],
        "bootstrap": {"n": int(len(boots)), "parallax_pct_2.5_16_50_84_97.5": pct(boots[:, 0]),
                      "parallax_sd": round(float(np.std(boots[:, 0])), 3),
                      "pmra_sd": round(float(np.std(boots[:, 1])), 3), "pmdec_sd": round(float(np.std(boots[:, 2])), 3),
                      "vtan_kms_pct_2.5_16_50_84_97.5": pct(vt),
                      "frac_vtan_above_200": round(float(np.mean(vt > 200.0)), 4),
                      "frac_vtan_above_150": round(float(np.mean(vt > 150.0)), 4)},
        "drop_one_year": jk, "drop_one_year_parallax_range": [min(vals), max(vals)],
        "drop_one_year_max_shift_in_sigma": round(max(abs(v - main["parallax"]) for v in vals) / main["parallax_err"], 2),
        "shuffled_parallax_factor_null": {
            "n": N_NULL, "null_parallax_sd": round(float(np.std(nulls)), 3),
            "n_null_reaching_fit": int(np.sum(np.abs(nulls) >= abs(main["parallax"]))),
            "p_value_upper": round((int(np.sum(np.abs(nulls) >= abs(main["parallax"]))) + 1) / (N_NULL + 1), 5)}}


def main():
    cache_dir, out_path = sys.argv[1], sys.argv[2]
    table_path = sys.argv[3] if len(sys.argv) > 3 else None
    prim_all, ref, excess, n_prim = load(PRIMARY, cache_dir)
    prim = [x for x in prim_all if x["used"]]
    for x in prim:
        x["entry"] = PRIMARY
    out = {"primary": str(PRIMARY), "siblings": [str(s) for s in SIBLINGS], "reference_point_deg": ref,
           "primary_excess_noise_mas": excess, "entries": {str(PRIMARY): {"transits": n_prim, "ccd_obs": len(prim)}}}
    six = False  # 5 parameters: the colour term changed nothing for this star in c3_gaia_epoch_refit.json
    out["model"] = "5-parameter (position, parallax, proper motion)"
    p_only = fit_block(prim, six)
    out["primary_only_fit"] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in p_only.items()}

    sib = []
    for s in SIBLINGS:
        o, ref_s, exc_s, n = load(s, cache_dir, ref=ref, excess=excess)
        sib += o
        out["entries"][str(s)] = {"transits": n, "ccd_obs": len(o), "own_reference_point_deg": ref_s,
                                  "own_excess_noise_mas": exc_s,
                                  "epoch_range": [round(min(x["tau"] for x in o) + 2017.5, 3),
                                                  round(max(x["tau"] for x in o) + 2017.5, 3)]}
    shared = {x["transit_id"] for x in prim} & {x["transit_id"] for x in sib}
    out["transits_shared_between_entries"] = len(shared)

    # Same-star test: predict the sibling transits from the published entry's own solution.
    A = design(sib, six)
    pvec = np.array([p_only["dra_mas"], p_only["ddec_mas"], p_only["parallax"], p_only["pmra"], p_only["pmdec"]])
    res = np.array([x["w"] for x in sib]) - A @ pvec
    sig = np.array([x["sig"] for x in sib])
    out["sibling_transits_vs_primary_only_prediction"] = {
        "n_ccd_obs": len(sib), "median_abs_residual_mas": round(float(np.median(np.abs(res))), 2),
        "rms_residual_mas": round(float(np.sqrt(np.mean(res ** 2))), 2),
        "median_abs_residual_in_sigma": round(float(np.median(np.abs(res / sig))), 2),
        "note": ("the star moves 356 mas/yr, so by 2018-2019 a wrong identification would miss by hundreds of "
                 "mas; residuals include the growing uncertainty of a 1.3-year proper motion")}

    joint, n_clipped = clip(prim + sib, six)
    out["joint_n_ccd_obs"] = len(joint)
    out["joint_n_clipped_at_4_sigma"] = n_clipped
    out["joint"] = summarise(joint, six)
    out["primary_only"] = summarise(prim, six)
    j, b = out["joint"]["fit"], out["joint"]["bootstrap"]
    print("primary only :", out["primary_only"]["fit"]["parallax"], "+-", out["primary_only"]["fit"]["parallax_err"],
          "boot sd", out["primary_only"]["bootstrap"]["parallax_sd"])
    print("joint        :", j["parallax"], "+-", j["parallax_err"], "boot sd", b["parallax_sd"],
          "pm", j["pmra"], j["pmdec"], "chi2/dof", j["chi2"], j["dof"])
    print("sibling prediction:", out["sibling_transits_vs_primary_only_prediction"])
    print("joint jackknife:", out["joint"]["drop_one_year"])
    print("vtan pct:", b["vtan_kms_pct_2.5_16_50_84_97.5"], "P>200", b["frac_vtan_above_200"])
    write_json(out_path, out)
    if table_path:
        with open(table_path, "w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["entry_source_id", "transit_id", "ccd_af", "epoch_jyr_tcb", "scan_pos_angle_deg",
                         "w_from_primary_reference_mas", "sigma_used_mas", "parallax_factor_al"])
            for x in sorted(joint, key=lambda x: x["tau"]):
                wr.writerow([x["entry"], x["transit_id"], x["ccd"], f"{x['tau'] + 2017.5:.6f}", f"{x['theta']:.5f}",
                             f"{x['w']:.4f}", f"{x['sig']:.4f}", f"{x['f_w']:.6f}"])


if __name__ == "__main__":
    main()
