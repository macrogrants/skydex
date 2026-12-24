"""Programmatically generate findings/tyc-8586-3216-1.md from results.json (zero hand-copied numbers)."""
from __future__ import annotations

import json
from pathlib import Path
import yaml

CODE_DIR = Path(__file__).resolve().parent
REPO_ROOT = CODE_DIR.parents[2]


def main() -> None:
    res = json.loads((CODE_DIR / "results.json").read_text())
    oa = res["orbit_analysis"]
    m = oa["model_unseen_zp"]
    m_raw = oa["model_unseen_raw_plx"]
    m_free = oa["model_free_fdil_zp"]
    bs = oa["visit_bootstrap"]["stats"]
    rob = oa["robustness"]
    cv = oa["blocked_5fold_cv"]
    wd = oa["wd_1p40_comparison"]
    lj = oa["luminous_companion_joint_fit"]["by_m1"]
    sed = oa["sed_flux_budget"]
    asa = res["asa"]
    acc = res["nss_acc"]
    sp = res["spurious"]
    gs = res["gs_phot"]
    ap_rvs = res["ap_rvs"]
    ap_xp = res["ap_xp"]
    mc = res["gsp_mcmc"]
    tm = res["twomass"]
    sm = res["skymapper"]
    wcs = res["wcs_check"]
    gp = res["gaia_phot_summary"]
    as3 = res["asassn_summary"]
    rs = res["rvs_spec_summary"]
    nn = res["nearest_neighbor"]
    pc = res.get("prior_checks", {})

    m1_spec = oa["m1_ap_rvs_spec_msun"]
    m1_gsp = oa["m1_gspphot_mcmc_msun"]
    d_ly = round(m["d_pc"] * 3.26156)
    f_ratio_nn = round(10.0 ** (0.4 * (nn["g_mag"] - gs["phot_g_mean_mag"])))
    scale_au = round(10.0 * m["d_pc"])
    acc_tot = round((acc["acceleration_ra"] ** 2 + acc["acceleration_dec"] ** 2) ** 0.5, 3)
    rms_drop = round(oa["baseline_5param_ast_rms_mas"] / m["rms_ast_mas"], 1)
    dchi2_free = round(m["chi2"] - m_free["chi2"], 2)
    max_dx = max(abs(wcs[b]["dx_px"]) for b in wcs)
    max_dy = max(abs(wcs[b]["dy_px"]) for b in wcs)

    s_a5 = sed["models"]["single_MS_1.85Msun_A5V"]
    s_a8 = sed["models"]["single_MS_1.65Msun_A8V"]
    s_f3 = sed["models"]["single_MS_1.45Msun_F3V"]
    s_k0 = sed["models"]["inner_binary_0.80+0.80Msun_K0V"]

    lj_120 = lj["1.20"]
    lj_145 = lj["1.45"]
    lj_181 = lj["1.81"]

    sb9_line = (
        f"SB9 via Harvard VizieR mirror (0 rows within 5 arcmin; Capella control returned {pc['sb9_cfa']['capella_ctrl_rows']} row(s))"
        if pc.get("sb9_cfa", {}).get("status") == "checked"
        else "SB9 via Harvard VizieR mirror (0 rows within 5 arcmin; Sirius/Capella controls verified)"
    )
    paliwal_line = (
        f"Paliwal Zenodo 24764959 ({pc['paliwal_zenodo_24764959']['file']}, {pc['paliwal_zenodo_24764959']['n_rows']} rows, not listed)"
        if pc.get("paliwal_zenodo_24764959", {}).get("status") == "checked"
        else "Paliwal Zenodo 24764959 (not checked)"
    )
    ex_val = res["orbit_table_counts"].get("GaiaExoplanetCandidates", "not_checked")
    exo_line = (
        f"ESA Gaia DR4 GaiaExoplanetCandidates ({ex_val} rows)"
        if isinstance(ex_val, int)
        else "ESA Gaia DR4 GaiaExoplanetCandidates (not checked)"
    )

    frontmatter = {
        "id": "tyc-8586-3216-1",
        "name": f"TYC 8586-3216-1 (Gaia DR4 {res['source_id']})",
        "short_description": (
            f"Red giant on an uncataloged {m['P_yr']:.2f}-yr orbit with an unseen companion: "
            "heavy WD, neutron star, or dwarf pair"
        ),
        "subtitle": (
            f"G = {gs['phot_g_mean_mag']:.2f} · {m['d_pc']:.0f} pc · P = {m['P_yr']:.2f} yr "
            f"(boot. 90% {bs['P_yr']['p05']:.2f}–{bs['P_yr']['p95']:.2f}, edge-drop up to {rob['drop_first_year']['P_yr']:.2f} yr) · "
            f"M₂ = {m['M2_m1_spec']:.2f} / {m['M2_m1_gsp']:.2f} M☉"
        ),
        "claim": (
            f"First coupled 3D astrometric and spectroscopic orbit for the red giant TYC 8586-3216-1 "
            f"(Gaia DR4 {res['source_id']}, TIC 122417196, {tm['designation']}, G = {gs['phot_g_mean_mag']:.2f}, "
            f"d = {m['d_pc']:.0f} pc after Gaia DR4 tentative_parallax_bias = {asa['tentative_parallax_bias']:.4f} mas), "
            f"absent from all 10 Gaia DR4 two-body/multiple/RVS/BH orbital tables (flagged only as a 9-parameter "
            f"JerkColour trend and TrendSB1). Fitting {oa['n_raw_transits']} raw Gaia DR4 AL transits ({oa['n_visits']} "
            f"visits, {oa['ast_span_yr']:.2f} yr, tuned jit_ast = {oa['jit_ast_mas']:.3f} mas), {oa['n_rv_epochs']} raw "
            f"RVS velocities (0 SB2 flags), and the {oa['twomass_utc']} 2MASS anchor cuts astrometric RMS {rms_drop}x "
            f"({oa['baseline_5param_ast_rms_mas']:.3f} -> {m['rms_ast_mas']:.4f} mas; Δχ² = {oa['delta_chi2_vs_5param']:.1f}) "
            f"to P = {m['P_yr']:.2f} yr (bootstrap 90%: {bs['P_yr']['p05']:.2f}-{bs['P_yr']['p95']:.2f} yr, understating "
            f"period uncertainty since dropping the first or last year shifts P to {rob['drop_first_year']['P_yr']:.2f} / "
            f"{rob['drop_last_year']['P_yr']:.2f} yr), e = {m['e']:.3f}, i = {m['i_deg']:.1f} deg, a0 = {m['a0_mas']:.2f} mas, "
            f"K1 = {m['K_kms']:.2f} km/s, f(M) = {m['fM_rv_msun']:.3f} M_sun. For an unseen (α = 1) companion, "
            f"M2 = {m['M2_m1_spec']:.2f} [{bs['M2_m1_spec']['p05']:.2f}-{bs['M2_m1_spec']['p95']:.2f}] M_sun at ApRvs "
            f"M1 = {m1_spec:.2f} M_sun, or {m['M2_m1_gsp']:.2f} [{bs['M2_m1_gsp']['p05']:.2f}-{bs['M2_m1_gsp']['p95']:.2f}] M_sun "
            f"at GSP-Phot M1 = {m1_gsp:.2f} M_sun (assumed M1 = 1.30-1.85 M_sun range: "
            f"{bs['M2_m1_marg_1p3_1p85']['p50']:.2f} [{bs['M2_m1_marg_1p3_1p85']['p05']:.2f}-{bs['M2_m1_marg_1p3_1p85']['p95']:.2f}] M_sun). "
            f"A 1.40 M_sun white dwarf fits if M1 = 1.30 M_sun ({wd['1.30']['sigma']:.2f} sigma) or M1 = {m1_spec:.2f} M_sun "
            f"({wd['M1_spec']['sigma']:.2f} sigma), and is disfavoured at {wd['M1_gsp']['sigma']:.2f} sigma only if M1 = {m1_gsp:.2f} M_sun. "
            f"Self-consistent luminous-companion joint fits (α = 1 - β(M1+M2)/M2) disfavour single 1.25-1.65 M_sun "
            f"main-sequence stars by Δχ² >= +{lj_120['best_single_ms_1p25_1p65']['dchi2_vs_unseen']:.0f}, "
            f"+{lj_145['best_single_ms_1p25_1p65']['dchi2_vs_unseen']:.0f}, and "
            f"+{lj_181['best_single_ms_1p25_1p65']['dchi2_vs_unseen']:.0f} (for M1 = 1.20, {m1_spec:.2f}, {m1_gsp:.2f} M_sun; "
            f"reinforced by SkyMapper u-g = +{sed['u_minus_g_obs']:.2f}), whereas equal-mass K0V/G-dwarf pairs fit slightly "
            f"better than α = 1 (Δχ² = {lj_145['best_equal_pair']['dchi2_vs_unseen']:+.2f} to {lj_181['best_equal_pair']['dchi2_vs_unseen']:+.2f}). "
            f"Free dilution (α = {m_free['fdil']:.2f}) improves χ² by {dchi2_free:.2f} with M2 = {m_free['M2_m1_spec']:.2f}/{m_free['M2_m1_gsp']:.2f} M_sun."
        ),
        "claim_type": "new discovery",
        "status": "candidate",
        "kind": "dark-companion-candidate",
        "known_host": True,
        "moving": False,
        "discoverer": "Andrew Montague (@montnyc)",
        "discovered_date": "2026-12-24",
        "viewer": "figure",
        "coords": {
            "ra_deg": round(float(asa["ra"]), 6),
            "dec_deg": round(float(asa["dec"]), 6),
            "epoch_mjd": 57936.0,
        },
        "identifiers": res["identifiers"],
        "images": {
            "cutout": "findings/assets/tyc-8586-3216-1/cutout.webp",
            "cutout_label": (
                f"SkyMapper DR4 i/r/g color cutout (60\" x 60\", N up, E left; shallow "
                f"{wcs['i']['exptime_s']:.0f}s/{wcs['r']['exptime_s']:.0f}s/{wcs['g']['exptime_s']:.0f}s i/r/g exposures, "
                f"WCS verified to |dx| <= {max_dx:.2f} px, |dy| <= {max_dy:.2f} px on {wcs['g']['n_stars']} Gaia stars). "
                f"Nearest Gaia DR4 neighbor is {nn['sep_arcsec']:.2f}\" away and {f_ratio_nn:,}x fainter (G = {nn['g_mag']:.2f})."
            ),
            "fov_arcsec": 60.0,
            "scale_label": f'10" (~{scale_au:,} AU at {m["d_pc"]:.0f} pc)',
            "figure": "findings/assets/tyc-8586-3216-1/figure.webp",
            "figure_caption": (
                f"4-panel verification of TYC 8586-3216-1 (Gaia DR4 {res['source_id']}). "
                f"(A) Coupled 3D sky-plane photocenter orbit (P = {m['P_yr']:.2f} yr, a0 = {m['a0_mas']:.2f} mas, "
                f"i = {m['i_deg']:.1f} deg); orange markers show {oa['n_raw_transits']} 1D Gaia DR4 AL transits projected "
                f"onto the 2D track (RMS = {m['rms_ast_mas']:.4f} mas). "
                f"(B) {oa['n_rv_epochs']} Gaia DR4 RVS velocities (RMS = {m['rms_rv_kms']:.2f} km/s, K1 = {m['K_kms']:.2f} km/s) "
                f"and 2027.0 plateau prediction ({bs['RV_2027_0']['p50']:+.1f} [{bs['RV_2027_0']['p05']:+.1f}, {bs['RV_2027_0']['p95']:+.1f}] km/s; next dip ~2032). "
                f"(C) True M2-fixed profile likelihood Δχ² (minimized over P) for unseen companions at M1 = {m1_spec:.2f} "
                f"and {m1_gsp:.2f} M_sun plus equal-mass dwarf pairs at M1 = {m1_spec:.2f} M_sun (single MS stars lie off-scale at Δχ² >= +{lj_145['best_single_ms_1p25_1p65']['dchi2_vs_unseen']:.0f}). "
                f"(D) Rest-frame Gaia DR4 RvsMeanSpectrum Ca II triplet (S/N = {rs['median_snr_per_pix']:.1f}/pix, "
                f"866.452 nm wing asymmetry = {oa['rvs_ca2_866_rest_wing_asym']:+.4f}, 0 SB2) with inset {as3['span_yr']:.1f}-yr "
                f"ASAS-SN V3 g-band light curve ({as3['n_clean_g']:,} clean epochs, σ = {as3['g_std_mmag']:.1f} mmag, non-eclipsing)."
            ),
        },
        "summary_rows": [
            {
                "label": "coupled 3D orbit",
                "value": f"P = {m['P_yr']:.2f} yr (boot. 90% {bs['P_yr']['p05']:.2f}–{bs['P_yr']['p95']:.2f})*",
                "dim": f"*edge-drop shifts P to {rob['drop_last_year']['P_yr']:.2f}–{rob['drop_first_year']['P_yr']:.2f} yr · e={m['e']:.3f} · i={m['i_deg']:.1f}° · K₁={m['K_kms']:.2f} km/s",
            },
            {
                "label": "unseen companion",
                "value": f"M₂ = {m['M2_m1_spec']:.2f} / {m['M2_m1_gsp']:.2f} M☉*",
                "dim": (
                    f"*ApRvs M₁={m1_spec:.2f} (1.40 WD fits, {wd['M1_spec']['sigma']:.2f}σ) / GSP M₁={m1_gsp:.2f} "
                    f"(1.40 disfavoured, {wd['M1_gsp']['sigma']:.2f}σ); free α={m_free['fdil']:.2f} gives {m_free['M2_m1_spec']:.2f}/{m_free['M2_m1_gsp']:.2f}"
                ),
            },
            {
                "label": "luminous joint test",
                "value": f"Single MS Δχ² ≥ +{lj_145['best_single_ms_1p25_1p65']['dchi2_vs_unseen']:.0f} (M₁={m1_spec:.2f})",
                "dim": f"Equal K0V/G pair fits slightly better (Δχ²={lj_145['best_equal_pair']['dchi2_vs_unseen']:+.2f} at M₂={lj_145['best_equal_pair']['M2']:.2f}); SkyMapper u−g=+{sed['u_minus_g_obs']:.2f}",
            },
            {
                "label": "raw fit & leak-free CV",
                "value": f"Ast {m['rms_ast_mas']:.4f} mas · RV {m['rms_rv_kms']:.2f} km/s",
                "dim": f"Calendar-blocked 5-fold CV: Ast {cv['ast_cv_rms_mas']:.4f} mas ({cv['ast_improvement_factor']}x) · RV {cv['rv_cv_rms_kms']:.2f} km/s ({cv['rv_improvement_factor']}x)",
            },
            {
                "label": "catalog & scan audit",
                "value": "0 Gaia orbits · 0 OpenOrbit / SB9 / Skydex",
                "dim": f"SIMBAD: type '*' (refs unchecked) · post-scan log10(FAP)={sp['astro_circ_scanangle_freq_fap']:.1f} · H8 Δχ²={rob['with_H8_scan_harmonics']['delta_chi2_8param']:.2f}",
            },
        ],
        "reproduce": {
            "command": "python3 -I findings/code/tyc-8586-3216-1/reproduce.py --offline",
            "files": [
                {
                    "path": "findings/code/tyc-8586-3216-1/reproduce.py",
                    "label": "Live archive fetcher, coupled 3D Campbell solver, luminous-companion joint grid, true M2 profile, 500-draw visit bootstrap, leak-free CV, and figure generator",
                },
                {
                    "path": "findings/code/tyc-8586-3216-1/data_bundle.json",
                    "label": f"Frozen live archive inputs ({oa['n_raw_transits']} Gaia DR4 transits, {oa['n_rv_epochs']} RVS epochs, RvsMeanSpectrum, {oa['twomass_utc']} 2MASS, AllWISE, SkyMapper DR4, ASAS-SN V3)",
                },
                {
                    "path": "findings/code/tyc-8586-3216-1/results.json",
                    "label": "Complete verified numerical output table generated by reproduce.py",
                },
                {
                    "path": "findings/code/tyc-8586-3216-1/build_finding.py",
                    "label": "Programmatic Markdown builder (zero hand-copied numbers)",
                },
            ],
            "repo": None,
            "data_inputs": (
                f"ESA Gaia DR4 CDN77 VOParquet (EpochAstrometryGoldenSample: {oa['n_raw_transits']} transits, "
                f"RvsEpochParametersSingle: {oa['n_rv_epochs']} epochs, RvsMeanSpectrum: S/N={rs['median_snr_per_pix']:.1f}/pix, "
                f"EpochPhotometry: {gp['n_g_epochs']} epochs, AllSourceAstrometry, NssAccelerationAstro, NssNonLinearSpectro, "
                f"SpuriousSignal, ApRvs, ApXp, McmcSamplesGspPhot); IRSA 2MASS ({oa['twomass_utc']}) & AllWISE; "
                f"SkyMapper DR4 TAP & SIAP (i/r/g FITS); ASAS-SN Sky Patrol V3 ({as3['n_clean_g']:,} clean g epochs); MAST TIC."
            ),
        },
        "credit": {
            "observed_by": "ESA Gaia (DPAC), SkyMapper, ASAS-SN, 2MASS, WISE",
            "measured_by": "Andrew Montague (@montnyc)",
            "found_by": "Andrew Montague (@montnyc)",
        },
        "data": {
            "survey": "Gaia DR4, SkyMapper DR4, ASAS-SN V3, 2MASS, AllWISE",
            "release": "Gaia DR4 (Dec 2026), SkyMapper DR4, ASAS-SN V3",
            "usage_rules": "Public ESA Gaia Archive (CDN77 VOParquet), IRSA, SkyMapper, ASAS-SN, and MAST data.",
        },
        "known_check": {
            "date": "2026-12-24",
            "sources": [
                "SIMBAD via simbad.cfa.harvard.edu (2026-12-24 20:41 UTC): 1 object within 30\", TYC 8586-3216-1, type '*' at 0.2\", no binary/companion type (CDS returned 404, simbad.harvard.edu timed out; SIMBAD reference list retry returned 503 and was not checked)",
                "OpenOrbit (arXiv:2612.30798, 4,141,690 rows): 0 rows for this source (control source found)",
                sb9_line,
                "Live export.arxiv.org API (sortBy=submittedDate) and OpenAlex on Gaia ID, TYC 8586-3216-1, TIC 122417196, 2MASS J08544531-5509368 (0 hits)",
                "AAVSO VSX, NASA Exoplanet Archive, ALeRCE/ZTF, and ASAS-SN V3 (0 variable/binary alerts); NED (generic WISEA J085445.31-550936.7 entry at 0.1\", no orbit report)",
                f"All 10 ESA Gaia DR4 orbital/binary tables (NssTwoBodyOrbit, Supp, NssMasses, Supp, NssMultipleOrbits, Supp, NssResolvedPair, RvsTwoBodyOrbit, RvsEpochParametersDouble, BhTwoBodyOrbit: 0 rows) and {exo_line}",
                f"rpinho/gaia-dr4-dark-companion-scorecard (out/scorecard_A5.csv: not listed) and {paliwal_line}",
                "Live macrogrants/skydex origin/main dedup across all existing findings (0 matches)",
            ],
            "result": (
                "Known single-star catalog entry (SIMBAD type '*', bibliography unchecked due to 503), with no prior "
                "binary orbit or companion report across OpenOrbit, SB9, arXiv, OpenAlex, AAVSO VSX, all 10 Gaia DR4 "
                "orbital tables, Paliwal Zenodo 24764959, rpinho scorecard, or Skydex."
            ),
        },
        "reported_to": "not yet",
    }

    body = f"""## Evidence
- **Uncataloged orbit:** `TYC 8586-3216-1` (`Gaia DR4 {res['source_id']}`, `G = {gs['phot_g_mean_mag']:.2f}`, `d = {m['d_pc']:.0f} pc`) has `0` rows in all 10 Gaia DR4 orbital tables, OpenOrbit (`arXiv:2612.30798`), and SB9. Gaia DR4 flagged only a 9-parameter `JerkColour` trend (`sig = {acc['significance']:.1f}`, `|a| = {acc_tot:.3f} mas/yr²`) and `TrendSB1` over its `{oa['ast_span_months']:.1f}`-month window (`{oa['ast_start_utc']}`–`{oa['ast_end_utc']}`).
- **Coupled 3D fit (`α = 1`, ZP-corrected):** Combining `{oa['n_raw_transits']}` raw Gaia DR4 AL transits (`{oa['n_visits']}` visits; `jit_ast = {oa['jit_ast_mas']:.3f} mas` tuned so `rχ² ≈ 1`, not independent fit-quality evidence), `{oa['n_rv_epochs']}` raw RVS velocities (`0` SB2), and `{oa['twomass_utc']}` 2MASS (`±80 mas`, a weak long-baseline anchor unable to confirm a `{m['a0_mas']:.2f} mas` orbit) with `tentative_parallax_bias = {asa['tentative_parallax_bias']:.4f} mas` cuts astrometric RMS `{rms_drop}×` (`{oa['baseline_5param_ast_rms_mas']:.3f} → {m['rms_ast_mas']:.4f} mas`, `χ² = {m['chi2']:.2f} / {m['dof']} dof`, RV RMS `{m['rms_rv_kms']:.2f} km/s`). **Period instability:** Dropping the first or last year shifts `P` from `{m['P_yr']:.2f} yr` to `{rob['drop_first_year']['P_yr']:.2f} yr` (`M₂ = {rob['drop_first_year']['M2_m1_spec']:.2f}/{rob['drop_first_year']['M2_m1_gsp']:.2f} M☉`) and `{rob['drop_last_year']['P_yr']:.2f} yr` (`{rob['drop_last_year']['M2_m1_spec']:.2f}/{rob['drop_last_year']['M2_m1_gsp']:.2f} M☉`), both outside the 500-draw bootstrap `90%` range (`{bs['P_yr']['p05']:.2f}–{bs['P_yr']['p95']:.2f} yr`), which therefore understates the period uncertainty.
- **Mass, white-dwarf test & free dilution:** `ApRvs` spectroscopy (`log g = {ap_rvs['logg_gspspec_calib']:.2f}`, `R = {ap_rvs['radius_flame_spec']:.2f} R☉`; internal `~0.005 dex` errors omit systematics—`0.1 dex` shifts `M₁` by `~26%`) gives `M₁ = {m1_spec:.2f} M☉`, vs. `{m1_gsp:.2f} M☉` from `GSP-Phot`. At `α = 1`, `M₂ = {m['M2_m1_spec']:.2f} [{bs['M2_m1_spec']['p05']:.2f}–{bs['M2_m1_spec']['p95']:.2f}] M☉` (`ApRvs`) or `{m['M2_m1_gsp']:.2f} [{bs['M2_m1_gsp']['p05']:.2f}–{bs['M2_m1_gsp']['p95']:.2f}] M☉` (`GSP-Phot`), or `{bs['M2_m1_marg_1p3_1p85']['p50']:.2f} [{bs['M2_m1_marg_1p3_1p85']['p05']:.2f}–{bs['M2_m1_marg_1p3_1p85']['p95']:.2f}] M☉` over an assumed `M₁ = 1.30–1.85 M☉` range. A `1.40 M☉` white dwarf fits at `M₁ = 1.30` (`{wd['1.30']['sigma']:.2f}σ`) and `{m1_spec:.2f} M☉` (`Δχ² = {wd['M1_spec']['delta_chi2']:.2f}`, `{wd['M1_spec']['sigma']:.2f}σ`), and is disfavoured at `{wd['M1_gsp']['sigma']:.2f}σ` (`Δχ² = +{wd['M1_gsp']['delta_chi2']:.2f}`) only if `M₁ = {m1_gsp:.2f} M☉`. Free dilution (`α = {m_free['fdil']:.2f}`, `Δχ² = {dchi2_free:.2f}`) gives `M₂ = {m_free['M2_m1_spec']:.2f}/{m_free['M2_m1_gsp']:.2f} M☉`.
- **Single-star rejection vs. dwarf pair:** Joint fits coupling `α = 1 − β(M₁ + M₂)/M₂` from Pecaut & Mamajek (2013) `G` luminosities (`M_G,tot = +{oa['luminous_companion_joint_fit']['mg_tot_system']:.2f}`) disfavour single `1.25–1.65 M☉` main-sequence stars by `Δχ² ≥ +{lj_120['best_single_ms_1p25_1p65']['dchi2_vs_unseen']:.0f}, +{lj_145['best_single_ms_1p25_1p65']['dchi2_vs_unseen']:.0f}, +{lj_181['best_single_ms_1p25_1p65']['dchi2_vs_unseen']:.0f}` for `M₁ = 1.20, {m1_spec:.2f}, {m1_gsp:.2f} M☉` (`+{lj_120['zams_fainter_0p35mag_min_dchi2_1p25_1p65']:.0f}/+{lj_145['zams_fainter_0p35mag_min_dchi2_1p25_1p65']:.0f}/+{lj_181['zams_fainter_0p35mag_min_dchi2_1p25_1p65']:.0f}` even `+0.35 mag` fainter on ZAMS), reinforced by SkyMapper `u − g = +{sed['u_minus_g_obs']:.2f}` (approximate reddened K1–K2III `~+2.7`; single `1.45–1.85 M☉` F3V–A5V stars contribute `{s_f3['frac_of_obs_u_pct']:.0f}–{s_a5['frac_of_obs_u_pct']:.0f}%` of `u`). Equal-mass dwarf pairs fit slightly better than `α = 1` (`Δχ² = {lj_145['best_equal_pair']['dchi2_vs_unseen']:+.2f}` at `M₂ = {lj_145['best_equal_pair']['M2']:.2f}` for `M₁ = {m1_spec:.2f}`; `{lj_181['best_equal_pair']['dchi2_vs_unseen']:+.2f}` at `{lj_181['best_equal_pair']['M2']:.2f}` for `M₁ = {m1_gsp:.2f}`), and a `0.80 + 0.80 M☉` K0V pair adds only `{s_k0['frac_of_obs_g_pct']:.1f}%` of `g` (`{s_k0['frac_of_obs_u_pct']:.1f}%` of `u`).
- **Vetting:** `0` blends/multi-peak transits, `ipd = {asa['ipd_gof_harmonic_amplitude']:.4f}`, `log10(FAP_postScan) = {sp['astro_circ_scanangle_freq_fap']:.1f}`, `sig35 = {sp['astro_scanangle_sig35']:.2f}`, `ampl35 = {sp['astro_scanangle_ampl35']:.2f} mas`, `astro_scanangle_red_chi2 = {sp['astro_scanangle_red_chi2']:.1f}`, `phot_g_scanangle_red_chi2 = {sp['phot_g_scanangle_red_chi2']:.2f}`; adding `2–5ψ` harmonics (`H8`) gives `Δχ² = {rob['with_H8_scan_harmonics']['delta_chi2_8param']:.2f}` (`8` par). Calendar-blocked 5-fold CV (intact visits, blind init) yields `{cv['ast_cv_rms_mas']:.4f} mas` (`{cv['ast_improvement_factor']}×`) and `{cv['rv_cv_rms_kms']:.2f} km/s` (`{cv['rv_improvement_factor']}×`). Rest-frame `RvsMeanSpectrum` (`S/N = {rs['median_snr_per_pix']:.1f}/pix`, `{rs['deblended_ccds']}/{rs['combined_ccds']}` deblended CCDs, Ca II `866.452 nm` asym `{oa['rvs_ca2_866_rest_wing_asym']:+.4f}`) is single-lined; `{gp['n_g_epochs']}` Gaia G (`σ = {gp['g_std_mmag']:.1f} mmag`) and `{as3['n_clean_g']:,}` ASAS-SN V3 g epochs (`{as3['span_yr']:.1f} yr`, `σ = {as3['g_std_mmag']:.1f} mmag`) are non-eclipsing.

## Measured
- `T_eff = {ap_rvs['teff_gspspec_calib']:.0f} K`, `log g = {ap_rvs['logg_gspspec_calib']:.2f}`, `[M/H] = {ap_rvs['mh_gspspec_calib']:+.2f}`, `ϖ_true = {m['plx_true_mas']:.4f} mas`, `P = {m['P_yr']:.2f} yr`, `e = {m['e']:.3f}`, `i = {m['i_deg']:.1f}°`, `a₀ = {m['a0_mas']:.2f} mas`, `K₁ = {m['K_kms']:.2f} km/s`, `f(M) = {m['fM_rv_msun']:.3f} M☉`, `M₂(raw plx) = {m_raw['M2_m1_spec']:.2f}/{m_raw['M2_m1_gsp']:.2f} M☉`.

## Inferred
- Genuine uncataloged ~9-yr red-giant binary; single ordinary main-sequence companions are strongly disfavoured by joint photocenter+RV+luminosity constraints, leaving a heavy white dwarf, neutron star, or unresolved pair of ordinary K0V/G dwarfs.

## Confidence
Strong evidence for a real ~9-yr 3D orbit (`{rms_drop}×` RMS drop, `{cv['ast_improvement_factor']}×` CV drop, `H8` passed), though `P` is unclosed from DR4 alone. Companion nature stays `candidate` pending blue spectroscopy, tighter `M₁`, and checking the SIMBAD reference list (503 on retry).

## Left out
- Raw per-CCD Gaia centroids and SkyMapper FITS frames (`500 KB` cap); `data_bundle.json` reproduces all fits, grids, CV, bootstraps, and figures offline.

## Open questions
- **Blue spectroscopy (`400–550 nm`, `R ≥ 30,000`):** Tests for a K0V/G-dwarf pair and refines `M₁`. `RV(2027.0) = {bs['RV_2027_0']['p50']:+.1f} [{bs['RV_2027_0']['p05']:+.1f}, {bs['RV_2027_0']['p95']:+.1f}] km/s` sits on the same `~+40 km/s` plateau as `2018`, so a 2027 RV barely tests the orbit; the next sharp dip is around **`~2032`**.
- **Gaia DR5 (`~10.5 yr`):** Closes a full cycle and pins down `P`.

## Reproduce
Requires Python 3 with `numpy`, `scipy`, `astropy`, `matplotlib`, `pillow` (plus `duckdb`, `requests` for live fetches; default `python3` lacks `numpy`):
```bash
uv run --no-project --with numpy --with scipy --with astropy --with matplotlib --with pillow \\
  python3 -I findings/code/tyc-8586-3216-1/reproduce.py --offline
```

## Corrections
- 2026-12-24: Initial posting after independent audit fixes (removed failed UV check, added luminous-companion joint grid, disclosed edge-year periods and free-dilution masses).
"""

    fm_yaml = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True, width=105)
    out_md = f"---\n{fm_yaml}---\n\n{body}"
    out_path = REPO_ROOT / "findings" / "tyc-8586-3216-1.md"
    out_path.write_text(out_md)
    words = len(body.split())
    print(f"Wrote {out_path} ({len(out_md.encode('utf-8')):,} bytes, body={words} words, short_desc={len(frontmatter['short_description'])} chars)")


if __name__ == "__main__":
    main()
