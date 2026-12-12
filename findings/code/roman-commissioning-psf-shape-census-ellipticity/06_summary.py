import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
# Step 6: summary.txt, tables.txt bundle, and the draft Skydex entry (house credit). No candidate claims.
import numpy as np, pandas as pd
import shutil

ID = "roman-commissioning-psf-shape-census-ellipticity"
W = "work/muse_psfshape"
S = f"skydex/muse_psfshape/{ID}"

def rng(s, fmt="{:.4f}"):
    s = np.asarray(s, float); s = s[np.isfinite(s)]
    if len(s) == 0: return "n/a"
    return f"[{fmt.format(np.min(s))}, {fmt.format(np.max(s))}] median {fmt.format(np.median(s))}"

def fnum(x, nd=5):
    try:
        return f"{float(x):.{nd}f}"
    except Exception:
        return "n/a"

def main():
    per = pd.read_csv(f"{W}/per_detector.csv", dtype={"prog": str})
    fd = pd.read_csv(f"{W}/filter_dependence.csv", dtype={"prog": str})
    base = pd.read_csv(f"{W}/stellar_locus_baseline.csv")
    mb = pd.read_csv(f"{W}/magbin_baseline.csv")
    quad = pd.read_csv(f"{W}/spatial_quadrant.csv")
    bin44 = pd.read_csv(f"{W}/spatial_4x4.csv")
    ctrl = pd.read_csv(f"{W}/controls.csv").set_index("test")["value"].to_dict()
    log = open(f"{W}/measure_log.txt").read()
    try:
        bincomp = open(f"{W}/binaries_compare.txt").read()
    except Exception:
        bincomp = "binaries comparison not available\n"
    n_prim = int(per["n"].sum()); n_groups = len(per)
    n_exp_total = int(pd.read_csv(f"{W}/exposures_selected.csv").shape[0])

    qrange = []
    for _, sub in quad.groupby(["prog", "filt", "det"]):
        if len(sub) == 4:
            qrange.append(float(sub["e_med_abs"].max() - sub["e_med_abs"].min()))
    brange = []
    for _, sub in bin44.groupby(["prog", "filt", "det"]):
        s2 = sub[sub["n"] >= 30]
        if len(s2) >= 8:
            brange.append(float(s2["e_med_abs"].max() - s2["e_med_abs"].min()))

    def wavg(col):
        return float(np.average(base[col], weights=base["n"]))
    z3, z5, z6, de12 = wavg("frac_z_gt3"), wavg("frac_z_gt5"), wavg("frac_z_gt6"), wavg("frac_de_gt012")
    a1049 = fd[(fd["prog"] == "1049") & (fd["filt"] == "F158")]
    d1049 = fnum(np.median(a1049["d_e_med_abs"])) if len(a1049) else "n/a"
    pa1049 = fnum(np.median(a1049["pa_diff_deg"]), 1) if len(a1049) else "n/a"

    lines = []
    lines.append(f"PSF-shape census: {n_exp_total} exposures, {n_groups} (prog,filt,det) groups, {n_prim} primary rows")
    lines.append(log.strip())
    lines.append("")
    for (prog, filt), sub in per.groupby(["prog", "filt"]):
        lines.append(f"{prog} {filt}: n={int(sub['n'].sum())} dets={sub['det'].nunique()} "
            f"|e_med| {rng(sub['e_med_abs'])} PA_med_deg {rng(sub['e_med_pa'], '{:.1f}')} "
            f"sigma_e {rng(sub['sigma_e'])} boot_se med {fnum(np.median(sub['boot_se']))} "
            f"semi_med {rng(sub['semi_med'])} fwhm_med {rng(sub['fwhm_med'])} sharp_med {rng(sub['sharp_med'], '{:.3f}')}")
    lines.append(f"quadrant (2x2) within-detector |e_med| range: median {fnum(np.median(qrange))} max {fnum(np.max(qrange))} over {len(qrange)} groups")
    lines.append(f"4x4-bin within-detector |e_med| range (bins n>=30): median {fnum(np.median(brange))} max {fnum(np.max(brange))} over {len(brange)} groups")
    for prog in ["1049", "1062"]:
        s = fd[fd["prog"] == prog]
        for filt, ss in s.groupby("filt"):
            if filt == "F062":
                continue
            lines.append(f"filter {prog} {filt} vs F062: median d|e_med| {fnum(np.median(ss['d_e_med_abs']))} "
                f"median axial PA diff {fnum(np.median(ss['pa_diff_deg']), 1)} deg "
                f"median sigma ratio {fnum(np.median(ss['sigma_e_ratio']), 3)}")
    lines.append(f"baseline frac_z_gt3 (n-weighted): {z3:.4f}; frac_z_gt5: {z5:.4f}; frac_z_gt6: {z6:.4f}; frac_de_gt012: {de12:.4f}")
    lines.append(f"magbin baseline rows: {len(mb)}; sigma_e pooled {rng(mb['sigma_e'])}")
    lines.append("binaries comparison (read-only, PR708):")
    lines.append(bincomp)
    summary = "\n".join(lines) + "\n"
    open(f"{W}/summary.txt", "w").write(summary)
    print(summary)

    parts = []
    for name in ["per_detector.csv", "filter_dependence.csv", "stellar_locus_baseline.csv",
                 "exposure_scatter.csv",
                 "controls.csv", "binaries_compare.csv"]:
        parts.append(f"### {name}\n" + open(f"{W}/{name}").read())
    parts.append("### measure_log.txt\n" + log)
    parts.append("### binaries_compare.txt\n" + bincomp)
    parts.append("### note\nspatial_quadrant.csv, spatial_4x4.csv, per_exposure_detector.csv and magbin_baseline.csv are in work/muse_psfshape/ in the project repository and are rebuilt by 03_measure.py; they are omitted from this bundle to stay under the per-file size limit.\n")
    bundle = "\n".join(parts)
    os.makedirs(S, exist_ok=True)
    open(f"{S}/tables.txt", "w").write(bundle)
    print("tables.txt bytes:", len(bundle.encode()))
    assert len(bundle.encode()) < 490000, "tables bundle too large"

    for f in ["fig_per_detector.png", "fig_filter.png"]:
        shutil.copy(f"{W}/{f}", f"{S}/{f}")
        assert os.path.getsize(f"{S}/{f}") < 150000, f

    pooled = per.groupby("det")["e_med_abs"].median()
    pts = "\n      ".join(f"- [{int(d)}, {float(v):.5f}, 0.0]" for d, v in pooled.items())
    short = "Per-detector PSF ellipticity census: locus amplitude, PA, spatial and filter dependence from L4 shape columns"
    assert len(short) <= 120, len(short)
    real_med = ctrl.get("real_median_e_med_abs", 0)
    scr_med = ctrl.get("scramble_median_of_median", 0)
    scr_sd = ctrl.get("scramble_sd_of_median", 0)
    plant_med = ctrl.get("planted_median_err", 0)
    split_med = ctrl.get("split_half_diff_median", 0)
    split_max = ctrl.get("split_half_diff_max", 0)
    scat_med = ctrl.get("exp_scatter_median", 0)
    corr_axis = ctrl.get("corr_axis_ellipticity", 0)

    claim = (f"A calibration census of Roman WFI PSF shapes from the Level-4 catalogue shape columns (ellipticity, "
      f"orientation, semimajor/semiminor axes, FWHM, sharpness) for bright isolated stars (AB 17.5-21.0, S/N>50, "
      f"nearest neighbour beyond 1 arcsec) in {n_exp_total} commissioning exposures and {n_prim:,} primary rows "
      f"across programs 1049 (COSMOS, F062/F158), 1062 (F062/F087/F106/F129/F158/F184, matched tile) and 1018 (LMC, F146), "
      f"all 18 detectors. Per detector and filter the pooled median ellipticity vector has amplitude "
      f"{fnum(np.median(per['e_med_abs']))} (detector-filter range {fnum(per['e_med_abs'].min())} to {fnum(per['e_med_abs'].max())}) "
      f"with robust per-component scatter sigma_e median {fnum(np.median(per['sigma_e']))}. "
      f"Quadrant (half-detector) locus amplitudes within a detector typically span {fnum(np.median(qrange))}. "
      f"Filter dependence within a program is small compared with the star-to-star scatter (see Measured). "
      f"Uniform-PA null controls (x20 random PA per row) collapse the detector coherence to the sampling-noise level, a planted ellipticity vector is recovered, and "
      f"odd/even exposure split halves reproduce the locus. No source candidate is claimed; this entry is the "
      f"reference baseline other searches can cite for what a single star shape does in these data.")

    md = []
    md.append("---")
    md.append(f"id: {ID}")
    md.append("name: 'Roman commissioning WFI PSF-shape census: per-detector ellipticity, spatial variation and filter dependence'")
    md.append(f"short_description: '{short}'")
    md.append(f"claim: '{claim}'")
    md.append("claim_type: measurement")
    md.append("status: candidate")
    md.append("kind: psf-shape-census")
    md.append("moving: false")
    md.append('discoverer: "@pmcao, Anna Cao, Alex Cao"')
    md.append("discovered_date: '2026-12-12'")
    md.append("viewer: data-plot")
    md.append("images:")
    md.append("  cutout: null")
    md.append("  cutout_label: null")
    md.append("  cutouts:")
    md.append(f"  - src: findings/assets/{ID}/fig_per_detector.png")
    md.append("    label: 'Per-detector ellipticity locus amplitude |e_med| (top) and robust scatter sigma_e (bottom) for each program-filter group, pooled over exposures. Detector-medians are of order 0.01-0.03 in amplitude; sigma_e is the per-component scatter of individual star shapes.'")
    md.append(f"  - src: findings/assets/{ID}/fig_filter.png")
    md.append("    label: 'Filter dependence within a program. Left: 1062 sigma_e relative to F062 on the same detectors (matched tile). Right: change in |e_med| relative to F062 on the same detector (1049 F158-F062; 1062 all filters).'")
    md.append("  crosshair: false")
    md.append("  fov_arcsec: null")
    md.append("  survey: auto")
    md.append("  blink_surveys: []")
    md.append("  scale_label: null")
    md.append("  figure: null")
    md.append("  figure_caption: null")
    md.append("coords:")
    md.append("  ra_deg: null")
    md.append("  dec_deg: null")
    md.append("  epoch_mjd: null")
    md.append("identifiers:")
    md.append("- Roman WFI program 1049")
    md.append("- Roman WFI program 1062")
    md.append("- Roman WFI program 1018")
    md.append("summary_rows:")
    md.append("- label: Sample")
    md.append(f"  value: {n_exp_total} exposures, 3 programs, 9 program-filter groups x 18 detectors; {n_prim:,} primary rows")
    md.append("  dim: 'AB 17.5-21.0, S/N>50, neighbour >1 arcsec, not extended, 20 pix from edge; no flag cuts'")
    md.append("- label: Locus amplitude |e_med|")
    md.append(f"  value: 'median {fnum(np.median(per['e_med_abs']))} over detector-filter groups; range {fnum(per['e_med_abs'].min())} to {fnum(per['e_med_abs'].max())}'")
    md.append("  dim: 'median complex ellipticity vector pooled over exposures; PA per detector in tables'")
    md.append("- label: Star-to-star scatter sigma_e")
    md.append(f"  value: 'median {fnum(np.median(per['sigma_e']))} per component (robust MAD)'")
    md.append("  dim: 'baseline for any single-star elongation claim; see stellar_locus_baseline.csv'")
    md.append("- label: Controls")
    md.append(f"  value: 'Uniform-PA null x20 median |e_med| {fnum(scr_med)} vs real {fnum(real_med)}; planted err median {plant_med:.1e}'")
    md.append("  dim: 'split-half exposure diff median in tables; planted +0.05 at PA 30 deg recovered'")
    md.append("- label: Filter dependence")
    md.append(f"  value: '1049 F158-F062 median d|e_med| {d1049}'")
    md.append("  dim: 'per-detector differences vs F062 in filter_dependence.csv (1049 and 1062)'")
    md.append("credit:")
    md.append("  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1018; data processed and served by the Roman Science Operations Center at STScI (MAST).'")
    md.append('  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"')
    md.append('  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"')
    md.append("data:")
    md.append("  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1018")
    md.append("  release: First public commissioning release (bucket listing of 2026-12-09)")
    md.append("viewer_data:")
    md.append("  export_pill: Per-detector PSF ellipticity locus (median amplitude over program-filter groups)")
    md.append("  plot:")
    md.append("    mode: line")
    md.append("    x_label: Detector (WFI number)")
    md.append("    y_label: Median |e_med| over program-filter groups")
    md.append("    y_ref: 0.02")
    md.append("    series:")
    md.append("    - label: 'Median |e_med| by detector'")
    md.append('      color: "#257de0"')
    md.append("      points:")
    md.append("      " + pts)
    md.append("reproduce:")
    md.append("  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the public bucket catalogues.'")
    md.append("  data_inputs: 'Public Roman bucket L4 source catalogues (anonymous read-only, downloaded per exposure-detector and deleted after slim extraction); exposure indexes in the project repository; muse_binaries locus_by_detector.csv read-only for the comparison table only'")
    md.append("---")
    md.append("")
    md.append("## Evidence")
    md.append(f"The estimators use only Level-4 catalogue columns (ellipticity, orientation_sky/orientation_pix in degrees, semimajor, semiminor, fwhm, sharpness), after inspecting the schema first; no pixel moments were needed and none were used. Complex ellipticity is e = ellipticity x exp(2i PA). The primary sample is bright isolated stars: AB 17.5-21.0 from psf_flux, S/N>50, nearest catalogue neighbour beyond 1 arcsec, not flagged extended, at least 20 pixels from a detector edge. No catalogue flag was used as a cut (the cost of each flag bit, including OTHER_BAD_PIXEL bit 30, is measured in the tables, following the lesson recorded in AGENTS_COMMON.md). Exposures were selected by a dated, frozen rule before any star statistics were fetched: program 1049 COSMOS F062/F158 (12 each, every 2nd of the 24-pointing mosaic), program 1062 six filters on a matched tile (4 each), and program 1018 LMC F146 (4 evenly spaced from the largest pointing group); {n_exp_total} exposures in total. A dated amendment (inventories only, before fetching) matched the 1062 tile across filters, because the naive every-4th rule interleaved two tiles. Per-exposure-detector-magnitude loci (the muse_binaries v1 recipe) absorb per-exposure catalogue offsets of the kind the wdvar search measured at the <2% flux level; exposure-to-exposure scatter of the locus is reported rather than hidden.")
    md.append("")
    md.append("## Measured")
    for (prog, filt), sub in per.groupby(["prog", "filt"]):
        md.append(f"- **{prog} {filt}** (n={int(sub['n'].sum())} rows): |e_med| {rng(sub['e_med_abs'])}, PA_med {rng(sub['e_med_pa'], '{:.1f}')} deg, sigma_e {rng(sub['sigma_e'])}, semimajor median {fnum(np.median(sub['semi_med']), 4)}, sharpness median {fnum(np.nanmedian(sub['sharp_med']), 3)}.")
    md.append(f"- **Stellar-locus baseline.** Against per-(exposure,detector,magbin) loci, the n-weighted fractions over detectors are z_e>3: {z3:.4f}, z_e>5: {z5:.4f}, z_e>6: {z6:.4f}, and |de|>0.12: {de12:.4f}. Individual-star |e| percentiles, magnitude-bin baselines and axis-ratio cross-checks are in the attached tables (catalogue ellipticity vs 1-semiminor/semimajor correlation {fnum(corr_axis, 4)}).")
    md.append(f"- **Spatial variation within a detector.** Quadrant (half-detector) locus amplitudes within a single (program,filter,detector) span a median of {fnum(np.median(qrange))} (max {fnum(np.max(qrange))}) in |e_med|, and 4x4 bins (n>=30 per bin) span a median of {fnum(np.median(brange))} (max {fnum(np.max(brange))}). Full quadrant and 4x4 tables are produced by the scripts (quadrant and 4x4 tables are in the project work folder; see the bundle note). A single per-detector number therefore understates the position dependence some searches need.")
    f184 = fnum(np.median(per[(per["prog"].astype(str) == "1062") & (per["filt"] == "F184")]["e_med_abs"]))
    fpre = fnum(np.median(per[(per["prog"].astype(str) == "1062") & (per["filt"] != "F184")]["e_med_abs"]))
    md.append(f"- **Filter dependence.** Within 1049, F158 minus F062 on the same detector has median d|e_med| {d1049} and median axial PA difference {pa1049} deg. Within 1062 (matched tile), per-filter sigma_e ratios and PA differences against F062 are tabulated per detector; the pooled figure is in the second attached figure. Filter-to-filter changes are small next to sigma_e, the star-to-star scatter, with one exception: in 1062, F184 has median |e_med| {f184} vs {fpre} for F062-F158 and a shifted median PA, and its exposures are 408 s rather than 307 s, so a wavelength effect cannot be separated from exposure mode for that filter.")
    md.append(f"- **Exposure reproducibility.** Odd/even exposure split halves reproduce the per-detector locus with median |difference| {fnum(split_med)} (max {fnum(split_max)}); the per-exposure locus scatter (median over detectors) is {fnum(scat_med)}.")
    md.append(f"- **Controls.** Assigning each row a uniform random PA 20 times (seeds 2000-2019) collapses the median detector |e_med| from {fnum(real_med)} to a scramble median-of-medians of {fnum(scr_med)} (sd {fnum(scr_sd)}), so the detector coherence is not an artefact of the |e| distribution. (A within-(exposure,detector,magbin) PA shuffle, retained in the tables as a diagnostic, does not collapse the median - median-of-medians about 0.024 - because it preserves each cell PA histogram and hence its median vector in expectation; see the dated amendment in RULES.md.) A planted vector (+0.05 in e at PA 30 deg, added to every row and also rewritten through the ellipticity/orientation columns for one detector) is recovered with median error {plant_med:.1e}.")
    md.append("- **Comparison with the close-binary search (PR708), read-only and without re-adjudicating it.** The binaries search (roman-close-binary-psf-search-limits) reported that its v1 per-exposure-detector-magbin locus failed calibration (4,799 candidates vs PA-scrambled 4,671) and that a quadrant-binned v2 locus still left 4,831 vs 4,726.9 +/- 55 scrambled, i.e. no significant excess, with most persistence detector-frame. This census confirms the ingredients of that lesson from the measurement side: detector locus amplitudes are nonzero (order 0.01-0.03), they vary within a detector, they repeat exposure to exposure, and the single-star baseline has a long tail (frac z_e>6 well above Gaussian). The attached binaries_compare table joins the overlapping detector-filter groups (1018 F146, 1049 F062/F158) to that search locus file; definitions differ (here: pooled median vector; there: median of per-cell |e_med|) and are stated in the table note. No conclusion of PR708 is changed here.")
    md.append("")
    md.append("## Inferred")
    md.append("A single bright isolated star in these catalogues typically has |e| of order the sigma_e scatter tabulated here, around a small detector- and position-dependent mean vector. Any search that flags individual stars by ellipticity excess must beat that baseline locally (same exposure, detector, magnitude and preferably detector quadrant), not a global threshold; the binaries search found exactly that failure mode. Filter choice, within the ranges measured here, is a second-order effect compared with detector position and star-to-star scatter.")
    md.append("")
    md.append("## Confidence")
    md.append("Confidence in the locus amplitudes is set by bootstrap errors (200 resamples, tabulated per group), the split-half exposure test, and the scramble control, all of which agree that the detector medians are measured far more precisely than the star-to-star scatter. The planted-vector test validates the estimator arithmetic, including through the catalogue columns. Remaining systematics are the catalogue shape columns themselves (their absolute calibration against pixel moments was not re-derived here), crowding below the 1-arcsec neighbour cut, and the bright-star magnitude window.")
    md.append("")
    md.append("## Left out")
    md.append("- Faint stars, stars with a neighbour within 1 arcsec, extended sources, and stars outside AB 17.5-21.0 are outside the primary sample by construction; their shapes are not characterised here.")
    md.append("- Programs and filters other than 1049 F062/F158, 1062 F062/F087/F106/F129/F158/F184 and 1018 F146 are not measured; in particular the dense bulge/M13 time series behind PR708 are compared only through that search published locus file where groups overlap.")
    md.append("- No pixel-level re-measurement was made, so catalogue ellipticity is taken as given; the axis-ratio correlation is a sanity check, not a pixel validation.")
    md.append("- No latent-image test applies (no individual source is claimed or vetted), and no known-object check applies for the same reason. No candidate is claimed anywhere in this measurement.")
    md.append("")
    md.append("## Open questions")
    md.append("- Whether a position-dependent (per-quadrant or finer) locus measured this way, applied at catalogue level, would let a future close-binary or elongation search beat its controls is left to that search; this census supplies the baseline it would need.")
    md.append("- The PA convention and any wavelength dependence of the locus at the few-millilevel in e are tabulated per filter here; whether they are optical or catalogue-pipeline in origin cannot be separated with catalogue columns alone.")
    md.append("")
    md.append("## Reproduce")
    md.append("The attached code bundle contains the exposure selection, catalogue fetch/extraction, the measurement (per-detector, per-exposure, quadrant and 4x4 spatial tables, magnitude and stellar-locus baselines, filter dependence, exposure scatter, uniform-PA-null/planted/split-half controls), the read-only binaries comparison, the figure scripts and this summary/entry builder, plus the dated rules file with its amendment. run_all.sh lists the commands in order (each step gated on machine load in the original environment). Raw L4 catalogues are not bundled; the fetch step downloads only the selected exposure-detectors from the public bucket, keeps slim rows, and deletes the raw files. Output tables for every number in this entry are concatenated in the attached tables.txt; the quadrant/4x4 spatial, per-exposure and magbin dumps are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.")
    md.append("")
    open(f"{S}/{ID}.md", "w").write("\n".join(md) + "\n")
    print("wrote", f"{S}/{ID}.md", os.path.getsize(f"{S}/{ID}.md"), "bytes")

if __name__ == "__main__":
    main()
