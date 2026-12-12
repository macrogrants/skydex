---
id: roman-commissioning-known-cluster-luminosity-functions
name: "Roman commissioning fields: galaxy luminosity functions of known clusters"
short_description: "Background-subtracted galaxy LFs for Abell 3128 and 18 known Roman-field clusters, with limits"
claim: "Background-subtracted galaxy luminosity functions (0.5 mag bins in F158, kron magnitudes) for 19 known clusters in Roman commissioning fields (Abell 3128 in program 1061 at z=0.060141, plus 18 wave-1 matched clusters in programs 1049, 1062 and 1084), measured in a frozen 180 arcsec aperture against identical-cut offset control apertures. Abell 3128 (ACO 3128 centre RA 52.46083, Dec -52.58000) shows a clear red-sequence excess: 402.8 +- 40.7 counts over 16 primary bins (9.9 sigma), all-source excess 1124.8 +- 117.7. A Schechter fit to the Abell red-sequence bins gives apparent mstar 20.25, alpha -0.54 (chi2 6.6/13), i.e. Mstar -16.90 with no K-correction; the faint-end slope is not a precision result (see limits). Far-offset secondary controls at 1200 arcsec give consistent Abell totals (R180 RS 370.9 +- 44.7; R600 RS 1147.1 +- 126.0). The other 17 measured clusters give red-sequence primary significances between -0.4 and 3.9 sigma, so no Schechter parameters are constrained for them under the frozen gate. [KLI2012] 123 in program 1049 formally reaches 8.2 sigma in the red-sequence cut but its parent peak was flagged as a depth-step suspect, its slice centre is C1=0.5, and its Schechter fit runs to the parameter bound, so it is reported as a probable mosaic depth artefact, not a cluster LF. [KLI2012] 631 could not be measured (only one valid offset control). No new cluster or member is claimed."
claim_type: measurement
status: candidate
kind: galaxy-cluster-luminosity-function-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-known-cluster-luminosity-functions/lf_all.webp
    label: "Red-sequence LF excess per 0.5 mag bin in R=180 arcsec for all 19 frozen clusters (filled points are primary bins; open points are flagged bins; errors include offset-control scatter)"
  - src: findings/assets/roman-commissioning-known-cluster-luminosity-functions/abell_detail.webp
    label: "Abell 3128 detail: red-sequence LF for the frozen R180 aperture and far-control secondaries at R180 and R600 (left), and radial red-sequence excess in annuli (right)"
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
  value: "19 frozen known clusters: Abell 3128 (1061) + 18 wave-1 matched (14 in 1049, 1 in 1062, 3 in 1084); 18 measured, [KLI2012] 631 NOT_MEASURED (one valid control)"
  dim: centres, aperture, colour slices, bins and primary-bin rules frozen in RULES.md before any LF bin was computed; Abell centre corrected by dated amendment A3 (see body)
- label: Abell 3128 red-sequence LF (primary)
  value: "excess 402.8 +- 40.7 counts, 9.9 sigma over 16 primary bins; all-source 1124.8 +- 117.7"
  dim: R=180 arcsec in F158 kron magnitudes, C1=F062-F158 slice 1.50+-0.20, controls at 300 arcsec; far-control secondaries tabulated separately
- label: Abell 3128 Schechter summary
  value: "mstar_app 20.25, alpha -0.54, chi2 6.6/13, Mstar(no K) -16.90 at z=0.060141"
  dim: least squares on binned excess counts; alpha is sensitive to faint-bin completeness and background systematics and is not a precision measurement
- label: Other measured clusters (red-sequence primary significance)
  value: "1049_[KLI2012]_1340 RS 2.6 sigma; 1049_[KLI2012]_490 RS 1.3 sigma; 1049_[KLI2012]_9 RS 1.7 sigma; 1049_XMMXCS_J100012.3+021246.7 RS 3.9 sigma; 1049_AK3_J095940.32+023112 RS 1.2 sigma; 1049_[KLI2012]_935 RS 2.5 sigma; 1049_[KLI2012]_681 RS 0.4 sigma; 1049_HIROCS_J100103.2+024546 RS 3.1 sigma; 1049_[FGH2007]_84 RS 0.4 sigma; 1049_[KLI2012]_1216 RS -0.4 sigma; 1049_[KLI2012]_112 RS 1.6 sigma; 1049_[KLI2012]_176 RS 2.1 sigma; 1062_NAME_RRB2014_RM_J035250.8-492809.2 RS 3.1 sigma; 1084_[SPD2011]_11001 RS 2.0 sigma; 1084_NSC_J173609+723758 RS 3.3 sigma; 1084_NSC_J174442+734146 RS 3.7 sigma"
  dim: no Schechter parameters constrained for these clusters under the frozen gate (total significance >=5 sigma and at least 5 positive primary bins); binned LFs are the deliverable
- label: Flagged cases
  value: "[KLI2012] 123 (1049): 8.2 sigma formal, fit at bound, parent depth-step suspect - reported as probable artefact. [KLI2012] 631 (1049): NOT_MEASURED, one valid control."
  dim: neither case is a cluster LF claim
- label: Completeness limits for primary bins
  value: "1049 primary to about m158 24.5, 1062 to about 26.0, 1084 to about 26.5 (parent faintcounts galaxy completeness >=0.50, indicative only); 1061 has no parent completeness run, primary bins there require only control counts >=20"
  dim: bins failing completeness or control-count or coverage gates are tabulated but flagged non-primary and excluded from totals and fits
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1061, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Cluster centres: wave-1 muse_clusters peaks (SIMBAD matched) and SIMBAD ACO 3128 for Abell 3128."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1061, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Abell 3128 red-sequence LF excess is detected; other clusters are binned limits
  plot:
    mode: line
    x_label: m158 bin centre (AB)
    y_label: Abell 3128 RS excess counts per 0.5 mag (primary bins)
    y_ref: 0.0
    series:
    - label: "Abell 3128 RS excess (R=180 arcsec)"
      color: "#b03030"
      points:
      - [18.75, 6.25, 3.83]
      - [19.25, 14.50, 5.36]
      - [19.75, 20.00, 6.60]
      - [20.25, 44.00, 9.08]
      - [20.75, 46.00, 9.41]
      - [21.25, 42.50, 10.19]
      - [21.75, 33.00, 11.39]
      - [22.25, 43.50, 10.65]
      - [22.75, 34.50, 13.13]
      - [23.25, 39.25, 12.02]
      - [23.75, 31.00, 12.27]
      - [24.25, 27.50, 11.45]
      - [24.75, 9.25, 13.47]
      - [25.25, 7.25, 10.28]
      - [25.75, 1.75, 9.06]
      - [26.25, 2.50, 9.32]
reproduce:
  command: "See attached code bundle and run_all.sh; they rebuild every table from the parent L3 catalogues and SIMBAD queries recorded in the tables."
  data_inputs: "Parent wave-1 merged/sample2 L4 catalogues (work/muse_clusters/cat, read-only), SIMBAD Harvard TAP by-name redshifts, muse_faintcounts completeness tables used only as depth indicators."
---

## What was measured

Galaxy luminosity functions for 19 known clusters: Abell 3128 in program 1061, plus the 18 distinct wave-1 matched clusters used by the earlier jellyfish (PR746), arc (PR765) and intracluster-light (PR784) work (14 in COSMOS program 1049, 1 in program 1062, 3 in program 1084). Centres are the parent wave-1 peak positions, except Abell 3128 (see the centre correction below). Redshifts are SIMBAD Harvard TAP by-name rvz_redshift values queried on 2026-12-12, except Abell 3128 at z=0.060141 (task value; the SIMBAD resolver for ACO 3128 gives 0.0594 +- 0.0050). One cluster, the program 1062 cluster NAME RRB2014 RM J035250.8-492809.2, has a SIMBAD row with no redshift, so only an apparent-magnitude LF is reported for it. The full cluster table with redshifts, distance moduli (flat LCDM, H0=70, Omega_m=0.3), parent colour slices and centre provenance is in the attached tables (clusters_final.csv). Absolute magnitudes, where given, use M = m - DM with no K-correction and no evolution correction.

## Method (frozen before computing any LF)

Rules were written to a dated file before any cluster-aperture magnitude histogram was computed (attached RULES.md). Sources are the parent wave-1 sample2 catalogues per program (F158 S/N >= 5, colour-partner S/N >= 3, 17 <= m158 <= 26.5 from median kron fluxes, deduped within 1.5 arcsec; no morphology cut exists in that catalogue, so stars remain in both aperture and controls and cancel in expectation under background subtraction). Magnitudes are m158 = 31.4 - 2.5 log10(kron flux in nJy), in 0.5 mag bins from 18.0 to 26.5. The primary aperture is R = 180 arcsec for every cluster. The red-sequence sample applies the parent wave-1 slice for that cluster, |C1 - C1c| <= 0.20 mag, where C1 = F062 - F158 (programs 1049, 1061, 1062) or F106 - F158 (program 1084); the all-source sample has no colour cut. Background per bin comes from offset control apertures of the same radius and cuts at 300 arcsec in the four cardinal directions (diagonals tried in frozen order if fewer than two cardinal controls are valid), scaled by covered area. Coverage per aperture is a catalogue-density proxy: the fraction of 10 arcsec grid points whose nearest merged-catalogue source lies within 30 arcsec. A control is valid only at coverage >= 0.80 and more than R+60 arcsec from every frozen centre. Errors combine Poisson counts in the aperture with the larger of the Poisson and control-scatter background variances. Primary bins additionally require at least 20 total control counts and, where a parent completeness measurement exists, faintcounts galaxy completeness >= 0.50 at the bin centre (1049, 1062, 1084; used as a depth indicator only, because that completeness was measured for a different, morphology-selected sample; program 1061 has no such run). No injections were invented for this work.

## Centre correction for Abell 3128 (dated amendment A3)

The first Abell run used a wrongly converted centre (RA 52.71083 instead of 52.46083 deg for SIMBAD resolver coordinates 03 29 50.6, -52 34 48), which placed the aperture 900 arcsec east of ACO 3128. A diagnostic count comparison exposed the error before any corrected LF was computed; the wrong-centre results are discarded and the correction, with the correct centre 52.46083, -52.58000, is recorded as amendment A3 in the attached rules. The parent-list centre 52.7347, -52.4720 is the SIMBAD ACT-CL J0330.9-5228 entry (rvz_redshift 0.44, a background cluster projected in the same field); it is retained in the tables for traceability but is not used for the Abell 3128 LF. With the corrected centre, the nearest parent v3 candidate is 30 arcsec away with slice centre C1c = 1.50.

## Results

Abell 3128 is the only cluster with a constrained Schechter summary under the frozen gate (red-sequence total significance >= 5 sigma and at least five positive primary bins): apparent mstar 20.25, alpha -0.54, chi2 6.6 for 13 degrees of freedom, from 16 primary bins in R = 180 arcsec. That alpha must not be read as a precision faint-end slope: for program 1061 there is no parent completeness measurement, the short-filter S/N cut in the parent sample removes faint red sources before the F158 limit, and background subtraction systematics grow toward faint bins (the control-scatter error term is tabulated per bin so the reader can see where it dominates). The far-offset secondary (controls at 1200 arcsec; the 1061 footprint is only about 45 by 60 arcmin, so 2400 arcsec controls fall outside the catalogue) gives consistent totals: R = 180 arcsec red-sequence excess 370.9 +- 44.7, and R = 600 arcsec excess 1147.1 +- 126.0. Annulus excesses, radial coverage, and the R = 90 arcsec secondary for all clusters are in the attached tables.

For the other measured clusters, primary red-sequence significances are: 1049_[KLI2012]_1340 RS 2.6 sigma; 1049_[KLI2012]_490 RS 1.3 sigma; 1049_[KLI2012]_9 RS 1.7 sigma; 1049_XMMXCS_J100012.3+021246.7 RS 3.9 sigma; 1049_AK3_J095940.32+023112 RS 1.2 sigma; 1049_[KLI2012]_935 RS 2.5 sigma; 1049_[KLI2012]_681 RS 0.4 sigma; 1049_HIROCS_J100103.2+024546 RS 3.1 sigma; 1049_[FGH2007]_84 RS 0.4 sigma; 1049_[KLI2012]_1216 RS -0.4 sigma; 1049_[KLI2012]_112 RS 1.6 sigma; 1049_[KLI2012]_176 RS 2.1 sigma; 1062_NAME_RRB2014_RM_J035250.8-492809.2 RS 3.1 sigma; 1084_[SPD2011]_11001 RS 2.0 sigma; 1084_NSC_J173609+723758 RS 3.3 sigma; 1084_NSC_J174442+734146 RS 3.7 sigma. Their binned excess tables are the deliverable; no Schechter parameters are claimed for them. Two cases need explicit flags. [KLI2012] 123 (program 1049) reaches 8.2 sigma in the frozen red-sequence cut, but the parent v3 peak was classified as a depth-step suspect, its slice centre C1c = 0.5 admits a broad field population, and the Schechter fit runs to the mstar bound; it is treated here as a probable mosaic depth artefact (the failure mode that forced the parent search from absolute-density to slice-fraction statistics), not as a cluster LF. [KLI2012] 631 (program 1049) has coverage 0.82 in the aperture but only one valid offset control, so it is NOT_MEASURED under the frozen rule. Several all-source excesses in program 1049 are significantly negative, which is the signature of mosaic depth steps between aperture and controls; for that reason the red-sequence sample is the primary science sample and the all-source sample is reported as a systematics diagnostic.

## Limits and systematics

- Completeness: primary bins are limited per program as stated above. Faint bins beyond those limits are tabulated and flagged, never silently included. For program 1061 the absence of a parent completeness run means the Abell faint bins (and hence alpha) carry an unquantified completeness systematic.
- Background subtraction: offset controls at 300 arcsec can sit inside a low-redshift cluster halo (at z = 0.17, 300 arcsec is about 0.9 Mpc) or across a mosaic depth step. Control scatter is included in the errors, but a step that affects the aperture and all controls coherently is not captured. The Abell far-control secondary bounds this effect for the one low-redshift cluster where it is largest.
- Membership: radius plus parent colour slice only. No spectroscopic membership, no morphology star/galaxy separation (the parent sample has no morphology columns), and no red-sequence slope fit. Projected clusters along the line of sight (Abell 3128 has the z = 0.44 ACT cluster in the same field) contaminate both samples; the colour slice and the centre choice are the only defences, stated as limits.
- Schechter fits: magnitude-form Schechter counts fitted by least squares to binned excesses. Where the frozen gate fails, or the fit hits a bound or chi2/dof exceeds 3, the entry reports NOT_CONSTRAINED or FIT_UNCONSTRAINED instead of parameters.

## Checks not done

Novelty: the Skydex index (639 findings, commit 1c822697) contains no galaxy-cluster luminosity-function entry; the nearest entries are the cluster search limits (PR700), jellyfish limits (PR746), arc limits (PR765) and intracluster-light limits (PR784), all on the same frozen cluster list. Position matches against the index were run for the frozen centres and are recorded in the work tables bundle. Pixel-level completeness injections were not done (catalogue-level parent completeness only, as stated). NED and redMaPPer/SPT/ACT re-queries beyond the parent SIMBAD matching were not done. The latent/persistence predecessor-exposure test does not apply: these LFs rest on pooled multi-visit L3 catalogues and no individual faint source is claimed. No individual-object claim is made anywhere in this entry.

