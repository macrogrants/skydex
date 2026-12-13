---
id: roman-kepler-tile-colour-changing-sources
name: 'Colour-changing sources in the Roman Kepler tile overlap test (program 1043 in the 1087 footprint)'
short_description: 'Kepler-tile overlap colour change: 10 unknown object(s), D and pixel checks stated'
claim: 'Measurement entry. Program 1087 (the Kepler tile proper) is F146 only in the public bucket (988 exposures; every bucket key carries f146), so no Roman two-filter colour exists there and the two-filter denominator in 1087 is zero by construction. The searchable Kepler-field sample is the overlap sub-tile in program 1043 (main pointing RA 294.32 Dec +46.39, inside the 1087 cone union): 3 epochs (2026-09-20, 2026-10-23, 2026-11-15) in F062 and F158 with 4 undithered repeats each (24 exposures, 432 on-disk L4 detector catalogues, 1,001,009 kept detections). Repeat-pair scatter measured before freezing gives error inflation k up to 9.66 at 17-18 mag and 1.08 at 24-26 mag; the frozen screen (D>=0.35 mag, S>=6, sigma_C<=0.12, mag 18-26.5, nn>=1.5 arcsec, sn>=10, no image_flags cut) yields 102 screen passer(s), 24 pixel finalist(s), 10 pixel PASS. Controls: mag-bin scramble 60,65,59,56,61 passers; wrong-star 40,49,40,36,45 passers (5 realisations each). Catalogue injections 0.3 mag: 203/2000; 0.5 mag: 1029/2000; 0.8 mag: 1954/2000. UNKNOWN objects (pixel PASS, no Skydex hit within 5 arcsec, no Gaia DR4 vari propagated match within 1 arcsec, no SIMBAD counterpart within 2 arcsec): lab 3419 RA 294.247335 Dec 46.413049: D=1.217 mag, S=14.1, extreme epochs 0 to 1, pixel D=1.904 mag. lab 309 RA 294.277133 Dec 46.322763: D=0.609 mag, S=8.3, extreme epochs 0 to 2, pixel D=0.350 mag. lab 19499 RA 294.239969 Dec 46.360986: D=0.572 mag, S=8.1, extreme epochs 0 to 2, pixel D=0.385 mag. lab 20885 RA 294.372831 Dec 46.462977: D=0.501 mag, S=7.7, extreme epochs 0 to 2, pixel D=0.292 mag. lab 6351 RA 294.297834 Dec 46.315652: D=0.482 mag, S=7.4, extreme epochs 0 to 2, pixel D=0.295 mag. lab 24702 RA 294.195631 Dec 46.558252: D=0.498 mag, S=7.4, extreme epochs 0 to 2, pixel D=0.265 mag. lab 23961 RA 294.038827 Dec 46.441843: D=0.543 mag, S=7.3, extreme epochs 0 to 2, pixel D=0.299 mag. lab 6275 RA 294.407544 Dec 46.299170: D=0.488 mag, S=7.3, extreme epochs 1 to 0, pixel D=0.253 mag. lab 19560 RA 294.285548 Dec 46.382006: D=0.482 mag, S=7.1, extreme epochs 0 to 2, pixel D=0.538 mag. lab 6781 RA 294.316844 Dec 46.316904: D=0.527 mag, S=7.1, extreme epochs 0 to 2, pixel D=0.335 mag. No physical class is claimed for any object; UNKNOWN means only that the frozen disposition checks found no counterpart.'
claim_type: 'candidate list'
status: candidate
kind: cross-epoch-colour-change-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-kepler-tile-colour-changing-sources/fig_screen.png
    label: 'Delta-colour range versus significance for sources with at least 2 usable epochs (sampled points) and frozen-screen passers (x). Lines are the frozen D=0.35 mag and S=6 gates.'
  - src: findings/assets/roman-kepler-tile-colour-changing-sources/fig_epoch_colours.png
    label: 'Epoch F062-F158 colours for the 24 pixel finalists; PASS labels use the final verdicts after the visual override recorded in the rules.'
  - src: findings/assets/roman-kepler-tile-colour-changing-sources/montage_finalists.png
    label: 'L2 pixel stamps (25x25 px) for the 10 pixel-PASS finalists at both extreme epochs in both primary filters. All 24 finalist montages were viewed before verdicts were finalised.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-kepler-tile-colour-changing-sources/fig_screen.png
  figure_caption: 'Delta-colour screen plane for the 1043 overlap sub-tile in the 1087 Kepler footprint.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1087 Kepler tile (F146 only; audit denominator)
- Roman program 1043 main pointing overlap sub-tile (F062/F158, 3 epochs)
- Gaia DR4 vari_summary cones via ESA TAP (finalists only)
- SIMBAD cones via Harvard TAP (finalists only)
summary_rows:
- label: 'Frozen screen passers'
  value: '102'
  dim: 'D>=0.35, S>=6, sigma_C<=0.12, mag window, nn>=1.5'
- label: 'Pixel PASS'
  value: '10'
  dim: 'of 24 finalists (cap 24, ranked by S)'
- label: 'UNKNOWN objects'
  value: '10'
  dim: 'pixel PASS plus no Skydex/DR4-vari/SIMBAD counterpart as frozen'
- label: 'Controls (scramble / wrong-star, 5 each)'
  value: '60,65,59,56,61 / 40,49,40,36,45'
  dim: 'screen passers per realisation'
- label: 'Catalogue injection recovery'
  value: '0.3 mag: 203/2000; 0.5 mag: 1029/2000; 0.8 mag: 1954/2000'
  dim: '2000 trials per delta, first-epoch F062 jump'
reproduce:
  command: sh findings/code/roman-kepler-tile-colour-changing-sources/run_all.sh
  files:
  - path: findings/code/roman-kepler-tile-colour-changing-sources/tables.txt
    label: 'Concatenated result tables and logs'
  - path: findings/code/roman-kepler-tile-colour-changing-sources/run_all.sh
    label: 'Gated sequential chain, 1 worker, load<40 start gate'
  - path: findings/code/roman-kepler-tile-colour-changing-sources/RULES.md
    label: 'Frozen rules with dated freeze and amendments'
  - path: findings/code/roman-kepler-tile-colour-changing-sources/00_audit.py
    label: '00_audit.py'
  - path: findings/code/roman-kepler-tile-colour-changing-sources/01_build_screen.py
    label: '01_build_screen.py'
  - path: findings/code/roman-kepler-tile-colour-changing-sources/02_controls_inject.py
    label: '02_controls_inject.py'
  - path: findings/code/roman-kepler-tile-colour-changing-sources/03_pixel.py
    label: '03_pixel.py'
  - path: findings/code/roman-kepler-tile-colour-changing-sources/03b_visual_override.py
    label: '03b_visual_override.py'
  - path: findings/code/roman-kepler-tile-colour-changing-sources/04_disposition.py
    label: '04_disposition.py'
  - path: findings/code/roman-kepler-tile-colour-changing-sources/05_figs_entry.py
    label: '05_figs_entry.py'
  - path: findings/code/roman-kepler-tile-colour-changing-sources/calio.py
    label: 'calio.py'
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
reported_to: not yet
observed_by:
  telescope: Nancy Grace Roman Space Telescope
  program: '1087 Kepler tile (F146 audit) and 1043 overlap sub-tile (F062/F158 epochs); Gaia DR4 and SIMBAD disposition queries 2026-12-13'
---

## What was searched

The Kepler tile proper is program 1087: bucket audit shows every 1087 key is F146 (988 exposures, dates 2026-10-09, 2026-10-10 and 2026-11-03; master catalogue 11,205,030 rows, single Roman filter). A Roman delta-colour between epochs is therefore impossible inside 1087 alone; that zero denominator is the first result and is stated wherever counts appear. The searchable overlap is program 1043 at RA 294.32 Dec +46.39, inside the 1087 cone union (shared 1007/1043/1087 region 4.66 deg2 in the diff1007 census): epochs 2026-09-20, 2026-10-23 and 2026-11-15, filters F062 and F158, four undithered repeats per epoch-filter, 24 exposures and 432 on-disk L4 detector catalogues reused read-only. Program 1007 (single night) and program 1085 (single-night visits in the visit index) give no cross-epoch colour and are excluded from the primary search. Other 1043 dates and filters on disk were not searched (stated limit).

Cuts were frozen in a dated rules file before any cross-epoch colour was computed. Detection cuts: sn>=10, point-like, psf_flags==0, edge>=20 px, no image_flags cut (50.01% of kept detections carry image_flags!=0). Error floors come from the data itself: 632,950 consecutive-repeat pairs give robust scatter inflation k of 9.66, 5.56, 2.27, 1.32 and 1.08 in the 17-18, 18-20, 20-22, 22-24 and 24-26 mag bins (maximum over the two filters), plus a 0.025 mag per epoch-filter systematics floor above the published zeropoint-drift bounds. The frozen screen is D>=0.35 mag at S>=6 with every usable epoch sigma_C<=0.12, median mags in [18, 26.5] in both filters and median neighbour distance >=1.5 arcsec.

## Controls, injections and pixel vetting

Real versus control screen counts: scramble 60,65,59,56,61, wrong-star 40,49,40,36,45 (passers per realisation; real = 102). Catalogue injections (2000 trials each, F062 jump in the first usable epoch): 0.3 mag: 203/2000; 0.5 mag: 1029/2000; 0.8 mag: 1954/2000. Finalists (capped at 24 by S) were pixel-checked in both filters at both extreme epochs from ranged L2 reads: aperture colour must agree in sign and at least half the catalogue amplitude and 0.15 mag, centroids must agree within 0.33 arcsec, no neighbour within 1.5 arcsec, and the latent/persistence test on the two preceding same-detector exposures must stay below 20% of the inter-epoch aperture deviation. Every montage was viewed; automated passes contradicted by morphology were overridden to FAIL (reasons in tables.txt).

## Disposition

Gaia DR4 vari_summary cones (5 arcsec, proper-motion propagated to the Roman median epoch) and SIMBAD cones (60 arcsec) were run for every finalist with must-return canaries, plus the Skydex index at 5 arcsec; failures are recorded as NOT CHECKED in tables.txt. UNKNOWN is defined exactly as pixel PASS plus no Skydex hit within 5 arcsec, no DR4 vari propagated match within 1 arcsec and no SIMBAD counterpart within 2 arcsec. UNKNOWN objects: lab 3419 RA 294.247335 Dec 46.413049: D=1.217 mag, S=14.1, extreme epochs 0 to 1, pixel D=1.904 mag. lab 309 RA 294.277133 Dec 46.322763: D=0.609 mag, S=8.3, extreme epochs 0 to 2, pixel D=0.350 mag. lab 19499 RA 294.239969 Dec 46.360986: D=0.572 mag, S=8.1, extreme epochs 0 to 2, pixel D=0.385 mag. lab 20885 RA 294.372831 Dec 46.462977: D=0.501 mag, S=7.7, extreme epochs 0 to 2, pixel D=0.292 mag. lab 6351 RA 294.297834 Dec 46.315652: D=0.482 mag, S=7.4, extreme epochs 0 to 2, pixel D=0.295 mag. lab 24702 RA 294.195631 Dec 46.558252: D=0.498 mag, S=7.4, extreme epochs 0 to 2, pixel D=0.265 mag. lab 23961 RA 294.038827 Dec 46.441843: D=0.543 mag, S=7.3, extreme epochs 0 to 2, pixel D=0.299 mag. lab 6275 RA 294.407544 Dec 46.299170: D=0.488 mag, S=7.3, extreme epochs 1 to 0, pixel D=0.253 mag. lab 19560 RA 294.285548 Dec 46.382006: D=0.482 mag, S=7.1, extreme epochs 0 to 2, pixel D=0.538 mag. lab 6781 RA 294.316844 Dec 46.316904: D=0.527 mag, S=7.1, extreme epochs 0 to 2, pixel D=0.335 mag. Measured quantities only; no physical class is claimed for any of them.

## Limits and not checked

Program 1087 contributes no colour denominator (F146 only). The overlap sample is one 1043 pointing and three epochs in two filters; sources entering only after epoch 0 in F062 are absent because the master list is epoch-0 F062 anchored (stated completeness limit). Latent predecessors outside the 24-exposure sel set and other programs were not checked. Gaia DR4 disposition uses vari_summary only (presence/period tables of sibling searches were not re-queried); SIMBAD is a cone disposition, not a spectroscopic classification. Ensemble diagnostic computed after the frozen screen (not used to retune any gate): eligible 17679 sources; C1-C0 median -0.025 mag MAD-scatter 0.148; C2-C0 median 0.080 mag MAD-scatter 0.148, so E0-E2 colour differences carry an ensemble offset that the scramble and wrong-star controls absorb only at population level. Pixel injections were not run; injection efficiency is catalogue-level only, as stated in the frozen rules.
