---
id: roman-commissioning-milky-way-star-counts
name: "Roman commissioning deep fields: Milky Way star counts in COSMOS, EDFS, PFAC and Kepler fields"
short_description: "F158/F146 star counts in COSMOS, EDFS, PFAC and Kepler fields with catalogue-level completeness"
claim: "Milky Way star number counts are measured from point-like (star-sample) sources in Roman commissioning fields 1049 COSMOS (b=+42.2 deg, F158, 0.794 deg2), 1062 EDFS (b=-48.5 deg, F158, 0.730 deg2), 1084 PFAC (b=+31.3 deg, F158, 2.069 deg2) and 1087 Kepler (b=+13.6 deg, F146 single exposures, coverage-weighted 264.7 deg2 summed footprint over a 145.5 deg2 union). The star sample (r50<0.15 arcsec and fwhm<0.22 arcsec in F158; fwhm<0.3785 in 1087) is the complement morphology of the faint-galaxy-counts sample, frozen before counting, with catalogue-level injections only (no pixel re-detection) giving star completeness Css and galaxy-to-star leakage Lgs per field and magnitude; a two-class linear system removes leakage. Reliable ranges (Css>=0.30, Lgs<=0.20, at least 20 raw stars, positive solution): COSMOS 17.5-24.5, EDFS 17.5-26.5, PFAC 18.0-26.5, Kepler 21.0-24.5 mag (1087 bright bins solve negative and are excluded; see limits). Corrected densities at 23.25 mag are 2.366e+04 (1049), 5.545e+04 (1062), 1.736e+04 (1084) and 4.336e+04 (1087 F146) per deg2 per mag. Descriptive log-density slopes over the reliable ranges are 0.264, 0.148, 0.221 and 0.297 per mag (1049/1062/1084/1087) with very large chi2 (curvature; not a halo-law fit). Field ratios vs 1062 vary strongly with magnitude (see ratios table), so no single ratio and no joint halo density law is claimed. IMPORTANT LIMIT: pixel spot-checks at the faintest reliable bins show a large artefact component in the pooled star sample (visual artefact 26/48 stamps, star-like 10/48, ambiguous 8/48, no-data 4/48; bright m20.5-21 positive control passes only 0-1/12 with the same recipe, which does centre persistent sources in control stamps), consistent with single-visit catalogue artefacts absent from coadd stacks. Densities are therefore catalogue-level star-candidate counts including artefacts at the per-bin measured rates (tables), with no post-hoc artefact rescaling. Per-bin pixel results: 1049 23.5-24.0: PASS 2/8, FAIL-ARTEFACT 6, AMBIGUOUS 0, RENDER_FAIL 0; 1049 24.0-24.5: PASS 2/8, FAIL-ARTEFACT 6, AMBIGUOUS 0, RENDER_FAIL 0; 1062 25.5-26.0: PASS 0/8, FAIL-ARTEFACT 6, AMBIGUOUS 2, RENDER_FAIL 0; 1062 26.0-26.5: PASS 1/8, FAIL-ARTEFACT 6, AMBIGUOUS 1, RENDER_FAIL 0; 1084 25.5-26.0: PASS 2/8, FAIL-ARTEFACT 5, AMBIGUOUS 1, RENDER_FAIL 0; 1084 26.0-26.5: PASS 3/8, FAIL-ARTEFACT 5, AMBIGUOUS 0, RENDER_FAIL 0; visual 1049 23.5: artefact 6/8, star-like 1, ambiguous/other 1; visual 1049 24.0: artefact 4/8, star-like 2, ambiguous/other 2; visual 1062 25.5: artefact 5/8, star-like 0, ambiguous/other 3; visual 1062 26.0: artefact 4/8, star-like 1, ambiguous/other 3; visual 1084 25.5: artefact 4/8, star-like 2, ambiguous/other 2; visual 1084 26.0: artefact 3/8, star-like 4, ambiguous/other 1 1087 faintest reliable bin (24.0-24.5): 6/8 PASS, 2 FAIL-ARTEFACT, exposure r0108701001001001001_0001, detector 1. No individual object is claimed."
claim_type: null-result
status: candidate
kind: star-counts-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-milky-way-star-counts/star_counts.webp
    label: "Top: completeness- and leakage-corrected star densities per deg2 per mag (solid reliable; open unreliable). Bottom: catalogue-level star recovery Css and galaxy-to-star leakage Lgs vs true magnitude."
  - src: findings/assets/roman-commissioning-milky-way-star-counts/ratios_vs1062.webp
    label: "Corrected star-density ratios vs EDFS 1062 at common reliable magnitude bins (note the strong magnitude dependence; no single field ratio exists)"
  - src: findings/assets/roman-commissioning-milky-way-star-counts/pixel_montage.webp
    label: "Faintest-reliable-bin pixel spot-checks in F158 fields (deepest F158 visit per cell; red cross = catalogue position)"
  - src: findings/assets/roman-commissioning-milky-way-star-counts/pixel1087_montage.webp
    label: "Kepler 1087 faintest-reliable-bin pixel spot-checks (single L2 exposure-detector; red cross = catalogue position)"
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
- Roman WFI program 1087
summary_rows:
- label: Fields, bands, areas
  value: "1049 F158 0.794, 1062 F158 0.730, 1084 F158 2.069 deg2; 1087 F146 coverage-weighted 264.7 deg2 summed (145.5 union)"
  dim: F158 coverage-proxy areas (highz/faintcounts documented); 1087 per-exposure footprints
- label: Reliable magnitude ranges
  value: "1049 17.5-24.5, 1062 17.5-26.5, 1084 18.0-26.5, 1087 21.0-24.5"
  dim: Css>=0.30, galaxy leakage Lgs<=0.20, >=20 raw stars, positive solved count
- label: Corrected density at 23.25 mag (per deg2 per mag)
  value: "2.366e+04 / 5.545e+04 / 1.736e+04 / 4.336e+04"
  dim: COSMOS / EDFS / PFAC (F158) / Kepler (F146, coverage-weighted); errors in tables
- label: Descriptive slopes (log10 density per mag)
  value: "0.264 / 0.148 / 0.221 / 0.297"
  dim: 1049/1062/1084/1087 over reliable bins; chi2 huge (curvature), not a halo fit; Euclidean reference 0.6
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062, 1084 and 1087; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084, 1087
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Star counts to the reliable limit per field; completeness is catalogue-level only
  plot:
    mode: line
    x_label: True/injected magnitude (catalogue-level injections)
    y_label: Fraction of injected stars recovered in star sample
    y_ref: 0.5
    series:
    - label: "COSMOS 1049 F158"
      color: "#257de0"
      points:
      - [17.75, 0.780, 0.0]
      - [18.25, 0.768, 0.0]
      - [18.75, 0.781, 0.0]
      - [19.25, 0.770, 0.0]
      - [19.75, 0.783, 0.0]
      - [20.25, 0.764, 0.0]
      - [20.75, 0.767, 0.0]
      - [21.25, 0.713, 0.0]
      - [21.75, 0.711, 0.0]
      - [22.25, 0.685, 0.0]
      - [22.75, 0.640, 0.0]
      - [23.25, 0.595, 0.0]
      - [23.75, 0.516, 0.0]
      - [24.25, 0.395, 0.0]
      - [24.75, 0.234, 0.0]
      - [25.25, 0.089, 0.0]
      - [25.75, 0.033, 0.0]
      - [26.25, 0.006, 0.0]
      - [26.75, 0.001, 0.0]
    - label: "EDFS 1062 F158"
      color: "#f47230"
      points:
      - [17.75, 0.881, 0.0]
      - [18.25, 0.879, 0.0]
      - [18.75, 0.874, 0.0]
      - [19.25, 0.868, 0.0]
      - [19.75, 0.869, 0.0]
      - [20.25, 0.877, 0.0]
      - [20.75, 0.886, 0.0]
      - [21.25, 0.868, 0.0]
      - [21.75, 0.869, 0.0]
      - [22.25, 0.866, 0.0]
      - [22.75, 0.878, 0.0]
      - [23.25, 0.858, 0.0]
      - [23.75, 0.806, 0.0]
      - [24.25, 0.769, 0.0]
      - [24.75, 0.718, 0.0]
      - [25.25, 0.656, 0.0]
      - [25.75, 0.540, 0.0]
      - [26.25, 0.414, 0.0]
      - [26.75, 0.243, 0.0]
    - label: "PFAC 1084 F158"
      color: "#2aa56b"
      points:
      - [17.75, 0.661, 0.0]
      - [18.25, 0.690, 0.0]
      - [18.75, 0.694, 0.0]
      - [19.25, 0.667, 0.0]
      - [19.75, 0.711, 0.0]
      - [20.25, 0.693, 0.0]
      - [20.75, 0.696, 0.0]
      - [21.25, 0.694, 0.0]
      - [21.75, 0.697, 0.0]
      - [22.25, 0.661, 0.0]
      - [22.75, 0.676, 0.0]
      - [23.25, 0.649, 0.0]
      - [23.75, 0.644, 0.0]
      - [24.25, 0.621, 0.0]
      - [24.75, 0.575, 0.0]
      - [25.25, 0.529, 0.0]
      - [25.75, 0.493, 0.0]
      - [26.25, 0.405, 0.0]
      - [26.75, 0.285, 0.0]
    - label: "Kepler 1087 F146"
      color: "#8e44ad"
      points:
      - [17.75, 0.818, 0.0]
      - [18.25, 0.806, 0.0]
      - [18.75, 0.817, 0.0]
      - [19.25, 0.808, 0.0]
      - [19.75, 0.842, 0.0]
      - [20.25, 0.823, 0.0]
      - [20.75, 0.820, 0.0]
      - [21.25, 0.814, 0.0]
      - [21.75, 0.812, 0.0]
      - [22.25, 0.811, 0.0]
      - [22.75, 0.798, 0.0]
      - [23.25, 0.767, 0.0]
      - [23.75, 0.735, 0.0]
      - [24.25, 0.683, 0.0]
      - [24.75, 0.619, 0.0]
      - [25.25, 0.260, 0.0]
      - [25.75, 0.022, 0.0]
reproduce:
  command: "See attached code bundle and run_all.sh; they rebuild every table from the public catalogues (F158 pools reused read-only from the faint-galaxy-counts work; 1087 per-exposure L4 catalogues)."
  data_inputs: "Public Roman bucket L3 sky-cell L4 catalogues and program 1087 per-exposure L4 catalogues (anonymous read-only); cached read-only in the project tree"
---
