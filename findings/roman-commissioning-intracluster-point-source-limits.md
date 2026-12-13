---
id: roman-commissioning-intracluster-point-source-limits
name: "Roman commissioning fields: intracluster point-source density limits in known clusters"
short_description: "Point-like source density between cluster members in 19 known clusters vs rotated/offset controls: limits"
claim: "Point-like (r50158<0.15 arcsec and fwhm158<0.22 arcsec, 20.0<=m158<=24.5, S/N>=5) source surface density in the intracluster zone (cluster disc minus red-sequence member-galaxy exclusion discs) of 14 headline-eligible measured known clusters (13 in program 1049 + 1 in 1062, passing the RULES A2 bright-star scale diagnostic; Abell 3128 and the three 1084 clusters are secondary scale-flagged, per-cluster values in tables; [KLI2012] 631 NOT_MEASURED, coverage 0.79), against azimuthal rotations of the member-disc mask and identical-cut offset fields. Pooled excess is -2.231 +- 1.044 per arcmin^2 (-2.1 sigma, all controls; rotations -3.3 sigma; offsets -1.2 sigma), so under the frozen pass rule this is reported as 95% upper limits (pooled UL95 1.712 per arcmin^2), not a detection. This is distinct from the diffuse intracluster-light surface-brightness limits (PR784/PR801, sources masked) and from galaxy luminosity functions (PR874, sample2 counts with no morphology): here only morphologically point-like sources between member galaxies are counted. No new cluster or individual object is claimed."
claim_type: measurement
status: candidate
kind: intracluster-point-source-density-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-intracluster-point-source-limits/forest.webp
    label: "Per-cluster intracluster point-like density excess (20.0<=m158<=24.5) with 1-sigma errors; red line and band are the pooled value"
  - src: findings/assets/roman-commissioning-intracluster-point-source-limits/secondary.webp
    label: "Pooled density excess by secondary magnitude bin (same estimator; secondary bins carry no pass test)"
  - src: findings/assets/roman-commissioning-intracluster-point-source-limits/pixel_montage.webp
    label: "F158 L3 coadd cutouts (11 arcsec) of the brightest real-zone point-like sources; red cross is the catalogue position"
  crosshair: false
  fov_arcsec: 360
  survey: auto
  blink_surveys: []
  scale_label: 360 arcsec across
  figure: null
  figure_caption: null
coords:
  ra_deg: 52.46083
  dec_deg: -52.58000
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1061
- Roman WFI program 1062
- Roman WFI program 1084
- Abell 3128 (ACO 3128)
summary_rows:
- label: Clusters measured
  value: "14 headline-eligible of 19 frozen clusters measured (13x1049 + 1x1062); secondary scale-flagged: Abell 3128 (1061), 3x1084; NOT_MEASURED: 1049_[KLI2012]_631"
  dim: "centres read-only from the audited clusterLF table (Abell at corrected ACO centre 52.46083,-52.58000)"
- label: Pooled point-like density excess (primary 20.0-24.5)
  value: "-2.231 +- 1.044 per arcmin^2 (-2.1 sigma all-control; UL95 1.712)"
  dim: "rotations-only and offsets-only significances in the pooled table; pass rule frozen in RULES.md"
- label: Abell 3128
  value: "excess density NOT_MEASURED per arcmin^2 in R=600 arcsec zone"
  dim: "1061 morphology built F158-only from read-only catraw tiles on a different fwhm scale (bright-star median 0.54 vs calibrated 0.15-0.18 arcsec): Abell is secondary scale-flagged and excluded from headline pooling per RULES A2; 1084 clusters likewise secondary"
- label: Bright contributors
  value: "20 brightest real-zone point-like sources tabulated; 0 within 2 arcsec of a red-sequence sample2 source (shred proxy)"
  dim: "SIMBAD 2 arcsec cone results and nearest-sample2 separations in tables"
- label: Pixel sample
  value: "12 sources visually classified: star-like 7, ambiguous 2, shred-or-artefact 2, galaxy-like 1"
  dim: "F158 L3 coadd cutouts; counts are not rescaled by pixel classes"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1061, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Cluster centres: audited table in work/muse_clusterLF/results/clusters_final.csv (wave-1 SIMBAD-matched peaks; Abell 3128 at the SIMBAD ACO centre)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: "Roman Space Telescope WFI commissioning data, programs 1049, 1061, 1062, 1084"
  release: "First public commissioning release (bucket listing of 2026-12-09)"
viewer_data:
  export_pill: "Pooled intracluster point-source excess reported as limits (see claim)"
  plot:
    mode: line
    x_label: cluster index (measured, frozen order)
    y_label: density excess per arcmin^2
    y_ref: 0.0
    series:
    - label: "per-cluster excess density"
      color: "#b03030"
      points:
      - [0, -4.3580, 3.7571]
      - [1, -4.8411, 4.7806]
      - [2, -7.4130, 4.3658]
      - [3, 4.3578, 4.6169]
      - [4, 4.9532, 3.8094]
      - [5, 1.3489, 1.3837]
      - [6, 0.8194, 0.9992]
      - [7, -7.3035, 9.8719]
      - [8, -5.8360, 4.3144]
      - [9, 5.5163, 5.1923]
      - [10, 0.4441, 0.6229]
      - [11, -3.7456, 4.7596]
      - [12, -5.4560, 4.0794]
      - [13, -1.3514, 1.3120]
reproduce:
  command: "See attached code bundle and run_all.sh; they rebuild every table from the parent catalogues listed in the body and RULES.md."
  data_inputs: "muse_faintcounts sources_dedup catalogues (1049/1062/1084), muse_clusters catraw F158 tiles (1061, built in-work), muse_clusters sample2 member lists, audited cluster centres from muse_clusterLF."
---

## What was measured

Frozen rules (attached RULES.md) were written on 2026-12-13 before any intracluster-zone count was computed. The observable is the surface density of morphologically point-like F158 sources located between cluster member galaxies. Members are sample2 red-sequence galaxies (|C1-C1c|<=0.20) in the zone disc; the intracluster zone is that disc (R=180 arcsec, 600 arcsec for Abell 3128 at z=0.060141) minus member exclusion discs (10/6/4/2.5 arcsec by member magnitude) and minus discs around every other frozen cluster. The point-like sample reuses the frozen muse_starcounts cuts (r50158<0.15 arcsec and fwhm158<0.22 arcsec, S/N>=5, psf_flags==0) in the primary interval 20.0<=m158<=24.5, which lies inside the starcounts reliable ranges for 1049/1062/1084. Program 1061 (Abell 3128) has no faintcounts morphology catalogue, so an F158-only pooled morphology catalogue was built inside this work from the read-only muse_clusters catraw tiles with the same 0.5-arcsec pooling; its reliability range is unmeasured and Abell results carry that caveat. Controls are the seven 45-degree rotations of the member-disc mask about the cluster centre and identical-cut offset fields (300 arcsec, 1200 arcsec for Abell, diagonals in frozen order until two valid). Areas come from a 5-arcsec grid with the clusterLF 30-arcsec nearest-source coverage proxy; zones with coverage <0.80 are NOT_MEASURED. Errors combine Poisson counts with the larger of control-density scatter and Poisson control variance.

## Novelty boundary

PR784/PR801 (muse_icl) mask catalogue sources and measure diffuse surface brightness; the lone 490 excess there was assessed as a tile-pedestal systematic in PR801. PR874 (muse_clusterLF) counts sample2 galaxies (red-sequence and all-source, no morphology) as luminosity functions. Neither counts point-like sources between members. A Skydex index check (commit b97fc423ef90, 769 findings) finds no intracluster point-source entry; matches at the frozen centres are recorded in the tables. At cluster redshifts individual red-giant stars are far below detection, so even a positive density excess would denote point-like sources as a class (brightest giants at low redshift, globular/UCD-like compact sources, foreground stars, or artefacts), adjudicated by the pixel and catalogue checks below - not individual intracluster stars.

## Results

Per-cluster primary density excesses (per arcmin^2): 1049_[KLI2012]_1340 -4.358+-3.757 (UL95 6.162); 1049_[KLI2012]_490 -4.841+-4.781 (UL95 7.840); 1049_[KLI2012]_9 -7.413+-4.366 (UL95 7.160); 1049_XMMXCS_J100012.3+021246.7 4.358+-4.617 (UL95 11.929); 1049_AK3_J095940.32+023112 4.953+-3.809 (UL95 11.201); 1049_[KLI2012]_935 1.349+-1.384 (UL95 3.618); 1049_[KLI2012]_681 0.819+-0.999 (UL95 2.458); 1049_[KLI2012]_123 -7.304+-9.872 (UL95 16.190); 1049_HIROCS_J100103.2+024546 -5.836+-4.314 (UL95 7.076); 1049_[FGH2007]_84 5.516+-5.192 (UL95 14.032); 1049_[KLI2012]_1216 0.444+-0.623 (UL95 1.466); 1049_[KLI2012]_112 -3.746+-4.760 (UL95 7.806); 1049_[KLI2012]_176 -5.456+-4.079 (UL95 6.690); 1062_NAME_RRB2014_RM_J035250.8-492809.2 -1.351+-1.312 (UL95 2.152). Pooled: all-control -2.231+-1.044 (-2.1 sigma); rotations-only -3.3 sigma; offsets-only -1.2 sigma. The frozen pass rule requires pooled >=3 sigma with both control sets >=2 sigma and no single cluster contributing over half the pooled excess; the verdict under that rule is stated in the claim. Secondary magnitude bins, control-by-control counts/areas/coverages, member counts, and planted-recovery ratios are in the attached tables. The catalogue-level planted test (seed 20261213, synthetic point positions uniform in each real zone, identical membership/estimator) tests the counting code path only; it is not a detection-completeness measurement. Detection-completeness context is the published muse_starcounts catalogue-level injection result (F158 galaxy-to-star leakage <=0.0055 in its fields), not recomputed here.

## Bright contributors, catalogue and pixel checks

The 20 brightest real-zone point-like sources are tabulated (bright20.csv) with nearest-member and nearest-sample2 separations and a dated SIMBAD 2-arcsec cone check: 1049_[KLI2012]_631 m20.00 sep-member 6.1arcsec SIMBAD[NONE]; 1049_[KLI2012]_176 m20.00 sep-member 8.8arcsec SIMBAD[NONE]; 1049_AK3_J095940.32+023112 m20.00 sep-member 14.0arcsec SIMBAD[COSMOS2020 Classic 1158770]; 1049_[KLI2012]_123 m20.01 sep-member 6.4arcsec SIMBAD[NONE]; 1049_[KLI2012]_1216 m20.01 sep-member 11.3arcsec SIMBAD[NONE]; 1049_[KLI2012]_631 m20.02 sep-member 6.5arcsec SIMBAD[COSMOS2015 1003451]; 1049_[KLI2012]_123 m20.03 sep-member 7.6arcsec SIMBAD[[BIO2015] COSV-0258115111]; 1049_[KLI2012]_9 m20.03 sep-member 6.3arcsec SIMBAD[NONE]. Sources within 2 arcsec of a red-sequence sample2 galaxy are flagged as a shredding proxy in the table; they remain in the counts (no post-hoc removal was frozen). Pixel cutouts for the brightest 12 (20 if an excess candidate had passed) are in the montage and pixel_quant.csv, with visual classes in pixel_visual.csv; counts are not rescaled by pixel classes (muse_starcounts amendment A3 showed the pooled star sample carries a single-visit artefact component that must not be subtracted post hoc). The latent/persistence predecessor test does not apply: densities rest on pooled multi-visit L3 catalogues and no individual faint source is claimed.

## Limits and systematics

- Morphology: r50/fwhm point-like cuts at faint magnitudes admit compact galaxies and artefacts; the pixel sample bounds, but does not subtract, that contamination. Galaxy-to-star leakage from the parent starcounts injections is <=0.0055 in F158 fields.
- Membership/zone: radius plus red-sequence slice only; projected clusters and field galaxies inside member discs are excluded by construction, but foreground/background point-like sources cancel only in expectation against the controls.
- Depth steps: mosaic depth steps between a zone and its rotations/offsets are the known failure mode in these fields (clusterLF); rotation controls share the same disc footprint and mitigate, but do not eliminate, this systematic.
- Program 1061: no starcounts reliability range exists; the primary interval is applied unchanged and Abell densities should be read with that caveat. No completeness correction is applied anywhere; densities are as-catalogued in the frozen interval.

## Checks not done

Pixel-level injection completeness was not done (catalogue-level planted test only, as frozen). Gaia cross-matching of individual contributors was not done (SIMBAD cones and sample2 neighbours only). Spectroscopic membership was not available. The live Skydex validator was not run by the agent; the offline validator result is recorded in the work tables. No individual-object claim is made anywhere in this entry.

