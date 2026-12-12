---
id: roman-bcg-envelope-profiles-limits
name: 'Roman commissioning fields: BCG-centred envelope profiles and limits around known clusters'
short_description: 'BCG-centred envelope SB profiles (12-230 arcsec) for Abell 3128 + 6 known clusters: limits stated'
claim: 'BCG-centred surface-brightness profiles (12-230 arcsec, Abell 3128 to 420 arcsec) around Abell 3128 and six other verified cluster centres from the wave-1 matched set (programs 1049, 1061, 1062, 1084), with the central 12 arcsec core excluded, companions and stars masked, and a per-tile pedestal background (the PR801 tile-stitching lesson applied) plus far offset controls, quadrant and visit-token splits. 0 of 7 clusters meet the frozen detection criteria (integrated >3 sigma, at least two inner bins >2 sigma, at least 3 of 4 quadrants positive, no adequate visit token negative); this is a measurement/limits entry and no envelope scale is claimed where the frozen fit label is SCALE_UNCONSTRAINED. Largest integrated excesses: Abell3128 2.33 sigma; 1084_NSC_J174442+734146 0.74 sigma; 1049_[KLI2012]_935 0.03 sigma. Per-bin 95% surface-brightness limits and exponential-fit scales or unconstrained labels are stated per cluster. Distinct from PR784 clustercentric intracluster light (all sources masked): here the BCG core is excluded geometrically and its envelope beyond 12 arcsec is the signal.'
claim_type: null-result
status: candidate
kind: bcg-envelope-profile-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-bcg-envelope-profiles-limits/figs_profiles.webp
    label: 'BCG-centred F158 envelope excess surface brightness vs radius for the 7 frozen clusters (per-tile pedestal headline; errors from far offset-control scatter)'
  - src: findings/assets/roman-bcg-envelope-profiles-limits/figs_pooled.webp
    label: 'Pooled envelope profiles (left) and integrated 12-230 arcsec envelope flux per cluster (right)'
  crosshair: false
  fov_arcsec: 240
  survey: auto
  blink_surveys: []
  scale_label: 240 arcsec across
  figure: null
  figure_caption: null
coords:
  ra_deg: 52.7347
  dec_deg: -52.4720
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1061
- Roman WFI program 1062
- Roman WFI program 1084
- Abell 3128 (ACT-CL J0330.9-5228)
summary_rows:
- label: Clusters measured
  value: '7: Abell 3128 (1061) primary + 6 verified centres (4x1049 by published coverage, 1x1062, 1x1084 with Rvalid>=290 arcsec)'
  dim: centres frozen from the wave-1 matched set before any BCG profile; no re-centring on the brightest galaxy
- label: Per-cluster envelope results
  value: '- Abell3128 (program 1061): F(12-230 arcsec) 2.33 sigma, h = 140 arcsec (SCALE_UNCONSTRAINED), inner 95% SB limit 354 nJy/arcsec2 (mu 25.03 mag/arcsec2), quadrants 4/4 positive, adequate visit tokens 1 | - 1062_NAME_RRB2014_RM_J035250.8-492809.2 (program 1062): F(12-230 arcsec) -0.05 sigma, h = 140 arcsec (SCALE_UNCONSTRAINED), inner 95% SB limit 154 nJy/arcsec2 (mu 25.93 mag/arcsec2), quadrants 2/4 positive, adequate visit tokens 0 | - 1084_NSC_J174442+734146 (program 1084): F(12-230 arcsec) 0.74 sigma, h = 40 arcsec (EXP_PREFERRED), inner 95% SB limit 754 nJy/arcsec2 (mu 24.21 mag/arcsec2), quadrants 4/4 positive, adequate visit tokens 1 | - 1049_[KLI2012]_935 (program 1049): F(12-230 arcsec) 0.03 sigma, h = 400 arcsec (SCALE_UNCONSTRAINED), inner 95% SB limit 5,812 nJy/arcsec2 (mu 21.99 mag/arcsec2), quadrants 3/4 positive, adequate visit tokens 1 | - 1049_[KLI2012]_112 (program 1049): F(12-230 arcsec) -0.12 sigma, h = 5 arcsec (SCALE_UNCONSTRAINED), inner 95% SB limit 1,053 nJy/arcsec2 (mu 23.84 mag/arcsec2), quadrants 2/4 positive, adequate visit tokens 1 | - 1049_[KLI2012]_123 (program 1049): F(12-230 arcsec) -0.83 sigma, h = 5 arcsec (SCALE_UNCONSTRAINED), inner 95% SB limit 91.7 nJy/arcsec2 (mu 26.49 mag/arcsec2), quadrants 1/4 positive, adequate visit tokens 0 | - 1049_[KLI2012]_681 (program 1049): F(12-230 arcsec) -0.34 sigma, h = 5 arcsec (SCALE_UNCONSTRAINED), inner 95% SB limit 473 nJy/arcsec2 (mu 24.71 mag/arcsec2), quadrants 1/4 positive, adequate visit tokens 1'
  dim: F230 is the masked-area-corrected integrated excess 12-230 arcsec; h/scale label from the frozen exponential-vs-flat fit (grid 5-400 arcsec); inner SB limit is the 12-20 arcsec bin excess + 1.64 sigma
- label: Pooled profile (median of 7)
  value: '12-20 arcsec: -60 +/- 68 nJy/arcsec2 (n=7); 20-30 arcsec: -38 +/- 259 nJy/arcsec2 (n=7); 30-45 arcsec: -55 +/- 41 nJy/arcsec2 (n=7); 45-65 arcsec: -41 +/- 54 nJy/arcsec2 (n=7); 65-90 arcsec: -4 +/- 27 nJy/arcsec2 (n=7); 90-125 arcsec: -32 +/- 20 nJy/arcsec2 (n=7); 125-170 arcsec: -5 +/- 17 nJy/arcsec2 (n=7); 170-230 arcsec: 13 +/- 13 nJy/arcsec2 (n=7)'
  dim: per-bin median excess SB across clusters with valid bins; sigma is cluster-to-cluster scatter/sqrt(N)
- label: Detection criteria met
  value: '0 of 7'
  dim: 'frozen: F230>3 sigma, >=2 bins (r_out<=90 arcsec) >2 sigma, >=3/4 quadrants positive, no adequate visit token with F230<0'
- label: Injection recovery (superpixel level)
  value: 'h30_F1e+07: median recovery 1.99 (n=56); h30_F1e+08: median recovery 1.99 (n=56); h90_F1e+07: median recovery 1.13 (n=56); h90_F1e+08: median recovery 1.12 (n=56)'
  dim: synthetic exponentials h=30/90 arcsec injected at far offset controls on real superpixels before pedestal subtraction; baseline-subtracted; native-pixel masking not tested
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1061, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Cluster centres: wave-1 matched set (SIMBAD nearest galaxy-cluster names, via the muse_clusters and muse_icl searches).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1061, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: BCG envelope profiles and 95% limits; per-tile pedestal headline method
  plot:
    mode: line
    x_label: Radius from BCG centre (arcsec)
    y_label: Pooled median excess SB (nJy/arcsec2)
    y_ref: 0.0
    series:
    - label: "Pooled median (7 clusters)"
      color: "#257de0"
      points:
      - [16.0, -60.2, 68.3]
      - [25.0, -37.6, 259.3]
      - [37.5, -54.7, 41.1]
      - [55.0, -41.4, 54.3]
      - [77.5, -3.9, 27.1]
      - [107.5, -32.4, 20.2]
      - [147.5, -5.2, 17.3]
      - [200.0, 13.3, 13.1]
reproduce:
  command: 'See attached code bundle and run_all.sh; they rebuild every table from the public bucket products.'
  data_inputs: 'Public Roman bucket L3 F158 coadd sky cells (range-fetched, binned to superpixels, frames not retained) and wave-1 merged/sample2 L4 catalogues for masks'
---

## What was measured

BCG-centred envelope surface-brightness profiles in Roman L3 F158 coadds
around seven verified cluster centres: Abell 3128 (program 1061,
52.7347, -52.4720) first, plus six centres from the wave-1 matched set
selected by a frozen algorithm on published coverage only (four program-1049
clusters with the largest published annulus coverage among Rvalid>=290 arcsec
clusters, the single 1062 cluster, and the single 1084 cluster with
Rvalid>=290 arcsec). The centre used is the verified cluster centre itself;
no brightest-galaxy re-centring was done (the brightest catalogue source
within 60 arcsec sits 30-55 arcsec from several centres and is often a
duplicated row, so it is not a verified BCG identification). For Abell 3128
a labelled sensitivity profile at the SIMBAD BCG position used by the
FA3128-1 strand follow-up (52.737216, -52.470283; the background
SPT-CL J0330-5228 BCG projected on Abell 3128) is tabulated separately.

This measurement is distinct from the parent intracluster-light search
(PR784), which measured clustercentric diffuse light with the BCG and all
catalogue sources masked. Here the central 12 arcsec is excluded
geometrically (sources inside it are not masked), companions and stars
outside it are masked with the same magnitude-grown radii, and the envelope
beyond 12 arcsec is the signal. Radial bins are 12-20, 20-30, 30-45, 45-65,
65-90, 90-125, 125-170, 170-230 arcsec (Abell 3128 additionally 230-310 and
310-420 arcsec).

Background is the headline systematics fix from the [KLI2012] 490 follow-up
(PR801), where a flat apparent excess was shown to be a tile-pedestal
stitching artefact: each tile's pedestal (weighted median usable SB in the
centre's far annulus, 280-400 arcsec, or 420-600 arcsec for Abell 3128, from
that tile's own assigned superpixels) is subtracted before binning. A global
mosaic-annulus background (the PR784 method) is tabulated per cluster for
comparison only. Eight far offset controls per cluster (500 arcsec ring,
700 arcsec for Abell 3128) with their own per-tile pedestals give the per-bin
errors (control scatter, including coadd/flat systematics empirically).
Quadrant profiles and per-visit-token splits (adequate = valid bins covering
at least 70% of the 12-230 arcsec annulus area) are reported per cluster.
Exponential fits SB = A exp(-r/h) (h grid 5-400 arcsec) are compared with a
flat model; scales at a grid edge or within dChi2<4 of flat are labelled
SCALE_UNCONSTRAINED and no scale is claimed. Per-bin absolute limits are
excess + 1.64 sigma. Where the integrated flux is below 3 sigma the
tabulated h is a fit to noise-level bins and is not a measured envelope
scale. For Abell 3128 every contributing tile's pedestal fell back to the
program-median annulus pedestal (flagged in the tables; pedestal range
zero), so its headline is effectively a median-pedestal subtraction,
unlike the other six clusters (contributing-tile pedestal ranges
569-2136 nJy/arcsec2, mostly measured per tile). Visit-token splits are
mostly single-token adequate or inadequate (tiles are deduplicated by
position across visits), as tabulated. Profiles rest on multi-exposure L3 coadds; no faint
point source from a single exposure is claimed, so the predecessor-exposure
latent-image test does not apply (bright-star halos are handled by masks,
quadrants and the nearest-bright-source distance in the tables). Diffraction
spikes are not modelled (stated limitation).

Synthetic exponential envelopes (h = 30 and 90 arcsec, integrated flux
1e7 and 1e8 nJy within 12-230 arcsec) were injected at the far offset
controls on the real superpixel maps, before pedestal subtraction, and
recovered with the identical machinery (superpixel level only; native-pixel
masking is not tested). Recovery is baseline-subtracted per centre.

## Frozen rules and provenance

Rules were written to a dated file before any BCG-centred profile was
measured (novelty: Skydex index bc40040 match at Abell 3128 returns the
cluster/arc/ICL/jellyfish entries and an LSB table row only; no BCG-envelope
entry exists; the arcs search describes FA3128-1 strands wrapping the BCG
but makes no envelope surface-brightness profile). Code copies the
muse_icl L3 range-request reader and WCS/superpixel/mask machinery
(post-fix) into its own folder. No new cluster, lens or strand claim is made.
