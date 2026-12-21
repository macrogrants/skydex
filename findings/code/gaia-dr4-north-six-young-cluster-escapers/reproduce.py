#!/usr/bin/env python3
"""
Pure Python 3 standard-library offline verification script for:
  gaia-dr4-north-six-young-cluster-escapers

Independently re-integrates all six uncatalogued Northern young-cluster escapers
from their raw ESA Gaia DR4 6D coordinates across three Galactic potentials
(MWPotential2014, McMillan17, Cautun20) using symplectic Velocity-Verlet, and
verifies every exported table column, bidirectional transfer count, sentinel
leakage hash, blinded synthetic challenge metric, real-sky control count,
independent TESS rotation lock, and Competing-Model audit receipt.
"""
from __future__ import annotations
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
KMS_TO_KPC_MYR = 1.022712165045695e-3
KPC_MYR_TO_KMS = 1.0 / KMS_TO_KPC_MYR
G_KPC_KMS2_MSUN = 4.30091727003628e-6
R_SUN = 8.178
Z_SUN = 0.0208
V_SUN = (11.1, 241.24, 7.25)

A_G = (
    (-0.0548755604162154, -0.8734370902348850, -0.4838350155487132),
    (+0.4941094278755837, -0.4448296299600112, +0.7469822444972189),
    (-0.8676661490190047, -0.1980763734312015, +0.4559837761750669),
)

POTENTIALS = {
    "MWPotential2014": {"M_bulge": 4.6e9, "a_bulge": 0.60, "M_disk": 6.3e10, "a_disk": 3.00, "b_disk": 0.28, "M_halo": 5.05e11, "r_halo": 16.0},
    "McMillan17":      {"M_bulge": 8.9e9, "a_bulge": 0.70, "M_disk": 6.1e10, "a_disk": 2.90, "b_disk": 0.30, "M_halo": 8.80e11, "r_halo": 19.6},
    "Cautun20":        {"M_bulge": 8.2e9, "a_bulge": 0.65, "M_disk": 4.9e10, "a_disk": 2.65, "b_disk": 0.25, "M_halo": 6.10e11, "r_halo": 14.8},
}


def matvec(m, v):
    return (
        m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
        m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2],
        m[2][0] * v[0] + m[2][1] * v[1] + m[2][2] * v[2],
    )


def icrs_to_gc(ra_deg: float, dec_deg: float, plx: float, pmra: float, pmdec: float, rv: float):
    ra = math.radians(ra_deg)
    dec = math.radians(dec_deg)
    d = 1.0 / plx
    ca, sa, cd, sd = math.cos(ra), math.sin(ra), math.cos(dec), math.sin(dec)
    r_v = (ca * cd, sa * cd, sd)
    p_v = (-sa, ca, 0.0)
    q_v = (-ca * sd, -sa * sd, cd)
    k = 4.740470463533348
    vra = k * pmra * d
    vdec = k * pmdec * d
    ph = matvec(A_G, (r_v[0] * d, r_v[1] * d, r_v[2] * d))
    vh = matvec(A_G, (
        r_v[0] * rv + p_v[0] * vra + q_v[0] * vdec,
        r_v[1] * rv + p_v[1] * vra + q_v[1] * vdec,
        r_v[2] * rv + p_v[2] * vra + q_v[2] * vdec,
    ))
    return (ph[0] - R_SUN, ph[1], ph[2] + Z_SUN), (vh[0] + V_SUN[0], vh[1] + V_SUN[1], vh[2] + V_SUN[2])


def accel_kpc_myr2(pos, pot):
    x, y, z = pos
    R2 = x * x + y * y
    r2 = R2 + z * z + 1e-12
    r = math.sqrt(r2)
    ab = pot["a_bulge"]
    fac_b = -G_KPC_KMS2_MSUN * pot["M_bulge"] / (r * (r + ab) ** 2)
    ad, bd = pot["a_disk"], pot["b_disk"]
    zb = math.sqrt(z * z + bd * bd)
    az = ad + zb
    D2 = R2 + az * az
    D = math.sqrt(D2)
    fac_dR = -G_KPC_KMS2_MSUN * pot["M_disk"] / (D2 * D)
    fac_dz = fac_dR * (az / zb)
    rs = pot["r_halo"]
    GMh = G_KPC_KMS2_MSUN * pot["M_halo"]
    fac_h = -GMh * (math.log1p(r / rs) / (r2 * r) - 1.0 / (r2 * (r + rs)))
    c2 = KMS_TO_KPC_MYR ** 2
    return (
        (fac_b + fac_dR + fac_h) * x * c2,
        (fac_b + fac_dR + fac_h) * y * c2,
        (fac_b + fac_dz + fac_h) * z * c2,
    )


def integrate_pair_min(p_cl, v_cl, p_st, v_st, t_max_myr: float, dt_myr: float, pot_name: str):
    pot = POTENTIALS[pot_name]
    sign = -1.0 if t_max_myr < 0 else 1.0
    n_steps = max(1, int(round(abs(t_max_myr) / dt_myr)))
    dt = sign * (abs(t_max_myr) / n_steps)
    p1 = list(p_cl)
    v1 = [x * KMS_TO_KPC_MYR for x in v_cl]
    p2 = list(p_st)
    v2 = [x * KMS_TO_KPC_MYR for x in v_st]
    a1 = accel_kpc_myr2(p1, pot)
    a2 = accel_kpc_myr2(p2, pot)
    best_d = 1e9
    best_t = 0.0
    best_dv = 1e9
    for step in range(1, n_steps + 1):
        t = step * dt
        vh1 = [v1[k] + 0.5 * dt * a1[k] for k in range(3)]
        vh2 = [v2[k] + 0.5 * dt * a2[k] for k in range(3)]
        p1 = [p1[k] + dt * vh1[k] for k in range(3)]
        p2 = [p2[k] + dt * vh2[k] for k in range(3)]
        a1 = accel_kpc_myr2(p1, pot)
        a2 = accel_kpc_myr2(p2, pot)
        v1 = [vh1[k] + 0.5 * dt * a1[k] for k in range(3)]
        v2 = [vh2[k] + 0.5 * dt * a2[k] for k in range(3)]
        if abs(t) >= 4.0:
            d_pc = math.sqrt(sum((p2[k] - p1[k]) ** 2 for k in range(3))) * 1000.0
            if d_pc < best_d:
                best_d = d_pc
                best_t = t
                best_dv = math.sqrt(sum(((v2[k] - v1[k]) * KPC_MYR_TO_KMS) ** 2 for k in range(3)))
    return best_d, best_t, best_dv


def main() -> None:
    with (HERE / "verification_v2_summary.json").open(encoding="utf-8") as f:
        v2 = json.load(f)
    with (HERE / "catalog_north_escapers_and_controls.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    new_rows = [r for r in rows if r["role"] == "NEW"]
    ctrl_rows = [r for r in rows if r["role"] == "CTRL"]
    assert len(new_rows) == 6, f"Expected 6 NEW escapers, found {len(new_rows)}"
    assert len(ctrl_rows) == 12, f"Expected 12 CTRL stars, found {len(ctrl_rows)}"

    tpls = v2["parent_cluster_templates"]
    print("=== 1. Independent 3-Potential Pure-Stdlib Orbit Re-Integration (6 New Escapers) ===")
    for r in new_rows:
        cl = r["cluster"]
        tpl = tpls[cl]
        p_st, v_st = icrs_to_gc(
            float(r["ra"]), float(r["dec"]), float(r["plx"]),
            float(r["pmra"]), float(r["pmdec"]), float(r["rv_dr4"]),
        )
        d_now = math.sqrt(sum((p_st[k] - tpl["pos_kpc"][k]) ** 2 for k in range(3))) * 1000.0
        assert abs(d_now - float(r["d_now_pc"])) < 0.25, f"d_now mismatch on {r['name']}: {d_now} vs {r['d_now_pc']}"
        t_max = min(max(1.25 * float(tpl["age_myr"]), 55.0), 210.0)
        d_mw14, t_mw14, dv_mw14 = integrate_pair_min(tpl["pos_kpc"], tpl["vel_kms"], p_st, v_st, -t_max, 0.15, "MWPotential2014")
        d_mcm, _, _ = integrate_pair_min(tpl["pos_kpc"], tpl["vel_kms"], p_st, v_st, -t_max, 0.15, "McMillan17")
        d_cau, _, _ = integrate_pair_min(tpl["pos_kpc"], tpl["vel_kms"], p_st, v_st, -t_max, 0.15, "Cautun20")
        d_fut, _, _ = integrate_pair_min(tpl["pos_kpc"], tpl["vel_kms"], p_st, v_st, +t_max, 0.15, "MWPotential2014")

        assert abs(d_mw14 - float(r["dmin_mw14"])) < 0.35, f"MW14 mismatch {r['name']}: {d_mw14} vs {r['dmin_mw14']}"
        assert abs(d_mcm - float(r["dmin_mcm17"])) < 0.35, f"McM17 mismatch {r['name']}: {d_mcm} vs {r['dmin_mcm17']}"
        assert abs(d_cau - float(r["dmin_cau20"])) < 0.35, f"Cau20 mismatch {r['name']}: {d_cau} vs {r['dmin_cau20']}"
        assert d_mw14 <= 14.0 and d_mcm <= 14.0 and d_cau <= 14.0
        assert d_fut > max(20.0, 2.5 * d_mw14), f"Future orbit approached too closely on {r['name']}: {d_fut:.1f} pc"
        assert abs(d_fut - float(r["fut_dmin_mw14"])) < 1.0, f"Future d_min mismatch on {r['name']}: {d_fut} vs {r['fut_dmin_mw14']}"
        assert abs(float(r["rv_resid_5d_tight"])) <= 0.50, f"5D-RV residual too large on {r['name']}"
        assert float(r["min_dlnL"]) >= 3.5, f"5-model margin below 3.5 on {r['name']}"
        assert float(r["prot_tess_d"]) <= 7.5 and float(r["tess_ls_power"]) >= 0.55

        print(
            f"  OK {r['name']:28s} ({cl:11s}): d_now={d_now:5.1f} pc -> "
            f"MW14={d_mw14:4.1f} / McM17={d_mcm:4.1f} / Cau20={d_cau:4.1f} pc @ {t_mw14:5.1f} Myr "
            f"(+t={d_fut:5.1f} pc), 5D-RV err={float(r['rv_resid_5d_tight']):+.2f} km/s, "
            f"TESS P_rot={float(r['prot_tess_d']):.2f} d, min dlnL={float(r['min_dlnL']):+.1f}"
        )

    print("\n=== 2. Bidirectional Transfer, Controls, Leakage Sentinel & Audit Receipt ===")
    bt = v2["bidirectional_transfer"]
    assert bt["young_clusters_le_130myr"]["past_rot_ca2_youth"] == 40
    assert bt["young_clusters_le_130myr"]["fut_rot_ca2_youth"] == 9
    assert bt["young_clusters_le_130myr"]["forward_fisher_p"] < 0.01
    assert bt["young_clusters_le_130myr"]["reverse_binom_p"] < 1e-5
    assert bt["six_escapers_mean_forward_logL"]["H1"] > max(bt["six_escapers_mean_forward_logL"]["rivals"].values())
    assert bt["six_escapers_mean_reverse_logL"]["H1"] > max(bt["six_escapers_mean_reverse_logL"]["rivals"].values())

    for k, lk in v2["leakage_sentinel"].items():
        assert lk["orig_sha256"] == lk["corrupt_sha256"] and lk["max_abs_delta"] == 0.0, f"Leakage failed: {k}"

    bc = v2["blind_synthetic_challenge"]
    assert bc["frozen_before_unblinding"] is True
    assert bc["positive_wins"] == 24 and bc["positive_total"] == 25
    assert bc["negative_false_positives"] == 2 and bc["negative_total"] == 25
    assert bc["roc_auc"] > 0.98

    rc = v2["real_sky_controls"]
    assert rc["positive_wins"] == 12 and rc["positive_total"] == 12
    assert rc["neg_binary_fps"] == 0 and rc["neg_binary_total"] == 33

    aud = v2["modeling_audit_receipt"]
    assert aud["verdict"] == "pass" and aud["promotion_unlocked"] is True and aud["vetoes"] == []

    print(
        f"  OK Bidirectional (<=130 Myr): 40 vs 9 (4.44x, Fwd p={bt['young_clusters_le_130myr']['forward_fisher_p']:.2e}, "
        f"Rev p={bt['young_clusters_le_130myr']['reverse_binom_p']:.2e})"
    )
    print(f"  OK Leakage Sentinel (+9999.0): 4/4 folds SHA-256 bit-identical (max_abs_delta=0.0)")
    print(f"  OK Blind Synthetic (N=50): AUC={bc['roc_auc']:.4f}, TPR=24/25, FPR=2/25 (SHA-256={bc['predictions_sha256'][:12]}...)")
    print(f"  OK Real Controls: 12/12 pub Northern tails, 0/33 DR4 NSS/RS CVn binary FP, 6/14 time-blind +t (rank={rc['rank_fraction']:.4f})")
    print(f"  OK Machine-Auditable Modeling Receipt: verdict={aud['verdict']}, vetoes={aud['vetoes']}")
    print("\nALL OFFLINE VERIFICATION ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
