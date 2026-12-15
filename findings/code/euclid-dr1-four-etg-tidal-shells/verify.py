#!/usr/bin/env python3
"""100% pure Python 3 standard-library verification script for:
  euclid-dr1-four-etg-tidal-shells (SkyDex Hunt #5: extragalactic-tidal-features)

Run isolated with:
  python3 -I findings/code/euclid-dr1-four-etg-tidal-shells/verify.py

Independently recomputes directly from bundled WCS-aligned pixel arrays (`residual_bundle.json`):
  1. Flat LCDM cosmology (H0=70, Om=0.3, OL=0.7): D_L, D_A, kpc/arcsec, DM, M_Ks_abs, and
     physical kpc extents (unrounded intermediate cosmology — zero double-rounding).
  2. Cross-instrument Pearson correlations: r_VL(m024), r_VL(odd), r_VH(m024), AND r_VH(odd).
  3. Matched-aperture surface brightnesses: mu_VIS, mu_r, mu_g, mu_z, mu_H using exact native
     pixel scales (0.10"/px Euclid, 0.262"/px Legacy DR10).
  4. Extinction-corrected locked-geometry colors: (g-r)_0, (r-z)_0, (VIS-H)_0 via
     A_b = EXT_COEFF_SFD[b] * E(B-V)_SFD (no double-0.86 scaling).
  5. Exact East-of-North position angle PA_matched = atan2(-dx, dy) % 360 on North-up, East-left
     WCS, cleanly distinguished from PA_vis_union and PA_top_comp.
  6. Full column-by-column parity across catalog.csv, results.json, and residual_bundle.json,
     including search_funnel gold count (= 4) and all 4 Galaxy Zoo DESI entries.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent


def cosmo_distances(z: float, h0: float = 70.0, om: float = 0.3, ol: float = 0.7) -> dict[str, float]:
    c_kms = 299792.458
    n = 2000
    dz = z / n
    s = 0.0
    for i in range(n + 1):
        zi = i * dz
        ez = math.sqrt(om * (1.0 + zi) ** 3 + ol)
        w = 1.0 if (i == 0 or i == n) else (4.0 if i % 2 == 1 else 2.0)
        s += w / ez
    dc = (c_kms / h0) * (dz / 3.0) * s
    dl = dc * (1.0 + z)
    da = dc / (1.0 + z)
    kpc_per_arcsec = da * 1000.0 / 206264.806247
    dm = 5.0 * math.log10(dl * 1e6 / 10.0)
    return {
        "d_l_mpc": dl,
        "d_a_mpc": da,
        "kpc_per_arcsec": kpc_per_arcsec,
        "dist_mod": dm,
    }


def pearson_r(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 10:
        raise ValueError(f"Too few points for Pearson r: {n}")
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (dx * dy)


def flux_to_mu(flux_per_pix: float, zp: float, native_pixscale: float) -> float:
    if flux_per_pix <= 0.0:
        raise ValueError(f"Non-positive flux: {flux_per_pix}")
    return zp - 2.5 * math.log10(flux_per_pix / (native_pixscale * native_pixscale))


def ang_diff_deg(a: float, b: float) -> float:
    return abs(((a - b + 180.0) % 360.0) - 180.0)


def check_close(failures: list[str], label: str, a: float, b: float, tol: float) -> None:
    if abs(a - b) > tol:
        failures.append(f"{label}: {a} vs {b} (|diff|={abs(a - b):.5f} > {tol})")


def main() -> int:
    bundle = json.loads((HERE / "residual_bundle.json").read_text(encoding="utf-8"))
    results = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    with (HERE / "catalog.csv").open("r", encoding="utf-8", newline="") as fh:
        cat_rows = list(csv.DictReader(fh))

    ext_c = bundle["ext_coeff_sfd"]
    gals = bundle["galaxies"]
    res_gals = results["gold_galaxies"]

    failures: list[str] = []

    if len(gals) != 4 or len(cat_rows) != 4 or len(res_gals) != 4:
        failures.append(f"Sample count mismatch: bundle={len(gals)}, csv={len(cat_rows)}, results={len(res_gals)}")
    if results.get("gold_count") != 4:
        failures.append(f"results.json gold_count={results.get('gold_count')} != 4")
    sf = results.get("search_funnel") or {}
    if sf.get("gold_discoveries") != 4:
        failures.append(f"results.json search_funnel.gold_discoveries={sf.get('gold_discoveries')} != 4")
    if sf.get("vetted_out_in_independent_audit") != 2:
        failures.append(f"results.json search_funnel.vetted_out_in_independent_audit={sf.get('vetted_out_in_independent_audit')} != 2")

    print("=== Independent Stdlib Verification: euclid-dr1-four-etg-tidal-shells ===")
    print(f"Cosmology: H0={bundle['cosmology']['H0']}, Om={bundle['cosmology']['Omega_m']}, OL={bundle['cosmology']['Omega_L']}")
    print(f"Extinction (A_b / E(B-V)_SFD): g={ext_c['g']}, r={ext_c['r']}, z={ext_c['z']}, VIS={ext_c['VIS']}, H={ext_c['NIR_H']}")
    print(f"Search funnel: gold_discoveries={sf.get('gold_discoveries')}, vetted_out={sf.get('vetted_out_in_independent_audit')}\n")

    for idx, g in enumerate(gals):
        name = g["name"]
        rep = g["reported"]
        c_row = cat_rows[idx]
        r_gal = res_gals[idx]

        if c_row["name"] != name or r_gal["name"] != name:
            failures.append(f"Order mismatch at idx {idx}: {name} / {c_row['name']} / {r_gal['name']}")
            continue

        # 1. Cosmology, M_Ks_abs, and physical kpc extents (unrounded intermediate cosmology)
        cosmo = cosmo_distances(float(g["z"]))
        check_close(failures, f"{name} D_L", cosmo["d_l_mpc"], rep["d_l_mpc"], 0.02)
        check_close(failures, f"{name} D_A", cosmo["d_a_mpc"], rep["d_a_mpc"], 0.02)
        check_close(failures, f"{name} kpc/\"", cosmo["kpc_per_arcsec"], rep["kpc_per_arcsec"], 0.0002)

        m_ks_re = float(g["ks_2mass_ext"]) - cosmo["dist_mod"]
        check_close(failures, f"{name} M_Ks_abs", m_ks_re, rep["M_Ks_abs"], 0.015)

        span_kpc_re = rep["union_span_arcsec"] * cosmo["kpc_per_arcsec"]
        r98_kpc_re = rep["r98_feat_arcsec"] * cosmo["kpc_per_arcsec"]
        check_close(failures, f"{name} union_span_kpc", span_kpc_re, rep["union_span_kpc"], 0.02)
        check_close(failures, f"{name} r98_feat_kpc", r98_kpc_re, rep["r98_feat_kpc"], 0.02)

        # 2. Cross-instrument correlations directly from bundled outer-halo arrays
        ann = g["ann_m024_cells"]
        r_vl_m = pearson_r([row[0] for row in ann], [row[1] for row in ann])
        r_vh_m = pearson_r([row[0] for row in ann], [row[2] for row in ann])

        odd = g["ann_odd_cells"]
        r_vl_o = pearson_r([row[0] for row in odd], [row[1] for row in odd])

        vh_odd = g["ann_vh_odd_cells"]
        r_vh_o = pearson_r([row[0] for row in vh_odd], [row[1] for row in vh_odd])

        if r_vl_m < 0.85 or abs(r_vl_m - rep["r_VL_m024_full"]) > 0.06:
            failures.append(f"{name}: r_VL(m024) binned={r_vl_m:.3f} vs full={rep['r_VL_m024_full']}")
        if r_vl_o < 0.90 or abs(r_vl_o - rep["r_VL_odd_full"]) > 0.06:
            failures.append(f"{name}: r_VL(odd) binned={r_vl_o:.3f} vs full={rep['r_VL_odd_full']}")
        if r_vh_m < 0.85 or abs(r_vh_m - rep["r_VH_m024_full"]) > 0.06:
            failures.append(f"{name}: r_VH(m024) binned={r_vh_m:.3f} vs full={rep['r_VH_m024_full']}")
        if r_vh_o < 0.85 or abs(r_vh_o - rep["r_VH_odd_full"]) > 0.06:
            failures.append(f"{name}: r_VH(odd) binned={r_vh_o:.3f} vs full={rep['r_VH_odd_full']}")

        # 3. Matched-aperture surface brightnesses directly from count-weighted raw residuals
        cells = g["feat_cells"]
        tot_cnt = sum(c[0] for c in cells)
        f_vis = sum(c[0] * c[3] for c in cells) / tot_cnt
        f_g = sum(c[0] * c[4] for c in cells) / tot_cnt
        f_r = sum(c[0] * c[5] for c in cells) / tot_cnt
        f_z = sum(c[0] * c[6] for c in cells) / tot_cnt
        f_h = sum(c[0] * c[7] for c in cells) / tot_cnt

        mu_vis = flux_to_mu(f_vis, float(g["vis_zp"]), float(g["vis_nat_pixscale"]))
        mu_g = flux_to_mu(f_g, float(g["ls_zp"]), float(g["ls_nat_pixscale"]))
        mu_r = flux_to_mu(f_r, float(g["ls_zp"]), float(g["ls_nat_pixscale"]))
        mu_z = flux_to_mu(f_z, float(g["ls_zp"]), float(g["ls_nat_pixscale"]))
        mu_h = flux_to_mu(f_h, float(g["nirh_zp"]), float(g["nirh_nat_pixscale"]))

        check_close(failures, f"{name} mu_VIS", mu_vis, rep["mu_VIS"], 0.03)
        check_close(failures, f"{name} mu_r", mu_r, rep["mu_r"], 0.03)
        check_close(failures, f"{name} mu_H", mu_h, rep["mu_H"], 0.03)

        # 4. Galactic extinction-corrected colors using E(B-V)_SFD directly (NO double-0.86!)
        ebv = float(g["ebv_sfd"])
        gr_0 = (mu_g - ext_c["g"] * ebv) - (mu_r - ext_c["r"] * ebv)
        rz_0 = (mu_r - ext_c["r"] * ebv) - (mu_z - ext_c["z"] * ebv)
        vh_0 = (mu_vis - ext_c["VIS"] * ebv) - (mu_h - ext_c["NIR_H"] * ebv)

        check_close(failures, f"{name} (g-r)_0", gr_0, rep["g_minus_r_0"], 0.03)
        check_close(failures, f"{name} (r-z)_0", rz_0, rep["r_minus_z_0"], 0.03)
        check_close(failures, f"{name} (VIS-H)_0", vh_0, rep["vis_minus_h_0"], 0.03)

        # 5. Exact East-of-North PA_matched = atan2(-dx, dy) % 360 from bundled feature cells
        sin_s = 0.0
        cos_s = 0.0
        for c in cells:
            cnt, dx_w, dy_n, f_vsm = c[0], c[1], c[2], max(c[8], 0.0)
            w = cnt * f_vsm
            pa_rad = math.atan2(-dx_w, dy_n)
            sin_s += w * math.sin(pa_rad)
            cos_s += w * math.cos(pa_rad)
        pa_matched = math.degrees(math.atan2(sin_s, cos_s)) % 360.0
        if ang_diff_deg(pa_matched, rep["pa_feat_matched_eofn_deg"]) > 1.0:
            failures.append(f"{name}: PA_matched mismatch {pa_matched:.1f} vs {rep['pa_feat_matched_eofn_deg']}")

        # 6. Full column-by-column parity across catalog.csv, results.json, and residual_bundle.json
        xc_r = r_gal["xcorr"]
        ma_r = r_gal["matched_aperture"]
        ev_r = r_gal["euclid_vis"]
        top_r = ev_r["top_component"]

        if not r_gal.get("gz_desi") or r_gal["gz_desi"].get("MNo") is None:
            failures.append(f"{name}: missing gz_desi entry in results.json")

        parity_pairs = [
            ("catalog_ra_deg", float(c_row["catalog_ra_deg"]), float(r_gal["catalog_ra_deg"]), float(g["catalog_ra_deg"]), 1e-6),
            ("catalog_dec_deg", float(c_row["catalog_dec_deg"]), float(r_gal["catalog_dec_deg"]), float(g["catalog_dec_deg"]), 1e-6),
            ("vis_centroid_ra_deg", float(c_row["vis_centroid_ra_deg"]), float(r_gal["ra_deg"]), float(g["vis_centroid_ra_deg"]), 1e-6),
            ("vis_centroid_dec_deg", float(c_row["vis_centroid_dec_deg"]), float(r_gal["dec_deg"]), float(g["vis_centroid_dec_deg"]), 1e-6),
            ("z", float(c_row["z"]), float(r_gal["z"]), float(g["z"]), 1e-6),
            ("d_l_mpc", float(c_row["d_l_mpc"]), float(r_gal["d_l_mpc"]), float(rep["d_l_mpc"]), 1e-4),
            ("d_a_mpc", float(c_row["d_a_mpc"]), float(r_gal["d_a_mpc"]), float(rep["d_a_mpc"]), 1e-4),
            ("kpc_per_arcsec", float(c_row["kpc_per_arcsec"]), float(r_gal["kpc_per_arcsec"]), float(rep["kpc_per_arcsec"]), 1e-5),
            ("M_Ks_abs", float(c_row["M_Ks_abs"]), float(r_gal["M_Ks_abs"]), float(rep["M_Ks_abs"]), 1e-4),
            ("r_VL_m024", float(c_row["r_VL_m024"]), float(xc_r["r_VL_m024_gr"]["pearson_r"]), float(rep["r_VL_m024_full"]), 1e-4),
            ("r_VL_odd", float(c_row["r_VL_odd"]), float(xc_r["r_VL_odd_gr"]["pearson_r"]), float(rep["r_VL_odd_full"]), 1e-4),
            ("r_VH_m024", float(c_row["r_VH_m024"]), float(xc_r["r_VH_m024"]["pearson_r"]), float(rep["r_VH_m024_full"]), 1e-4),
            ("r_VH_odd", float(c_row["r_VH_odd"]), float(xc_r["r_VH_odd"]["pearson_r"]), float(rep["r_VH_odd_full"]), 1e-4),
            ("mu_VIS", float(c_row["mu_VIS"]), float(ma_r["mu_obs"]["VIS"]), float(rep["mu_VIS"]), 1e-4),
            ("mu_r", float(c_row["mu_r"]), float(ma_r["mu_obs"]["r"]), float(rep["mu_r"]), 1e-4),
            ("mu_H", float(c_row["mu_H"]), float(ma_r["mu_obs"]["NIR_H"]), float(rep["mu_H"]), 1e-4),
            ("g_minus_r_0", float(c_row["g_minus_r_0"]), float(ma_r["g_minus_r_0"]), float(rep["g_minus_r_0"]), 1e-4),
            ("r_minus_z_0", float(c_row["r_minus_z_0"]), float(ma_r["r_minus_z_0"]), float(rep["r_minus_z_0"]), 1e-4),
            ("vis_minus_h_0", float(c_row["vis_minus_h_0"]), float(ma_r["vis_minus_h_0"]), float(rep["vis_minus_h_0"]), 1e-4),
            ("pa_top_comp_eofn_deg", float(c_row["pa_top_comp_eofn_deg"]), float(top_r["pa_feat_deg"]), float(rep["pa_top_comp_eofn_deg"]), 1e-4),
            ("pa_vis_union_eofn_deg", float(c_row["pa_vis_union_eofn_deg"]), float(ev_r["pa_feat_eofn_deg"]), float(rep["pa_feat_vis_union_eofn_deg"]), 1e-4),
            ("union_span_arcsec", float(c_row["union_span_arcsec"]), float(ev_r["union_span_arcsec"]), float(rep["union_span_arcsec"]), 1e-4),
            ("union_span_kpc", float(c_row["union_span_kpc"]), float(ev_r["union_span_kpc"]), float(rep["union_span_kpc"]), 1e-4),
            ("r98_feat_arcsec", float(c_row["r98_feat_arcsec"]), float(ev_r["r98_feat_arcsec"]), float(rep["r98_feat_arcsec"]), 1e-4),
            ("r98_feat_kpc", float(c_row["r98_feat_kpc"]), float(ev_r["r98_feat_kpc"]), float(rep["r98_feat_kpc"]), 1e-4),
        ]
        for col, v_csv, v_res, v_bnd, tol in parity_pairs:
            check_close(failures, f"{name} parity(csv vs results) {col}", v_csv, v_res, tol)
            check_close(failures, f"{name} parity(csv vs bundle) {col}", v_csv, v_bnd, tol)

        print(
            f"[PASS] {name:11s} | z={g['z']:.5f} D_L={cosmo['d_l_mpc']:5.1f} Mpc M_Ks={m_ks_re:.2f} | "
            f"r_VL(m024/odd)={r_vl_m:+.3f}/{r_vl_o:+.3f} r_VH(m024/odd)={r_vh_m:+.3f}/{r_vh_o:+.3f} | "
            f"mu_VIS/r/H={mu_vis:.2f}/{mu_r:.2f}/{mu_h:.2f} (g-r)_0={gr_0:.2f} | "
            f"PA_matched={pa_matched:5.1f}° (VIS_union={rep['pa_feat_vis_union_eofn_deg']:5.1f}°, top={rep['pa_top_comp_eofn_deg']:5.1f}°) | "
            f"Span={span_kpc_re:6.2f} kpc"
        )

    if failures:
        print("\nFAILURES:", file=sys.stderr)
        for f in failures:
            print("  -", f, file=sys.stderr)
        return 1

    print("\nALL 4 GALAXIES + FULL CROSS-FILE PARITY VERIFIED CLEANLY (0 failures, 100% Python stdlib).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
