---
id: roman-m13-f213-excess-unknown-objects
name: "Roman M13 field: F213-excess sources in program 1055, radial census and unknown objects"
short_description: "M13 F213-excess census (1055): 15 TierP passers, 8 unknown pixel-pass, no excess"
claim: "A frozen F213-excess census in the Roman M13 field (program 1055; visit-2 coadd colours from the on-disk startable table) requires F158-F213>=+0.60, F158-F184>=+0.30 (each at least 3 sigma above threshold), locus residual in F106-F158 versus F158-F213 of at least +0.30 mag at 5 sigma (locus fitted per radial stratum), and nearest neighbour at least 1.0 arcsec, in the unsaturated TierP parent of 123326 sources (date-1 qual, errors <0.15 mag in F106/F158/F184/F213, 18.0<=m_F213<=25.0, sat_frac=0). Only 15 TierP sources pass (46 in the saturated-inclusive TierS diagnostic): 0 at r<5 arcmin, 5 at 5-8, 9 at 8-15 and 1 at 15+ arcmin. There is NO population excess: colour-shuffled controls give 235+/-14 passers (20 shuffles) and the -0.15 shifted box gives 71, against 15 real, with a blue mirror of 1441; the frozen excess rule fails in every stratum. Catalogue-level injection recovery through the gate is 10.7% for a +1.0 mag planted excess and 0.32% for +0.5 mag (0% for -0.5 mag). Pixel verification (visit-2 F158/F213 L2 cutouts plus single-exposure L4 PSF colours; all 15 passers, cap 40 not reached; Amendment A3 estimator calibration, v1 counts preserved in the bundle): 8/15 pass. Disposition of all 15: unknown pixel-pass 8, artefact pixel-fail 4, known catalogued 3 (Gaia DR3 <1 arcsec). No passer matches SIMBAD (fresh Harvard TAP cones, M13-centre cone canary passed 2026-12-13, or the on-disk SIMBAD field file), Gaia DR4 (cached cone propagated to 2026.87) within 1 arcsec, or the Skydex index within 2 arcsec. Dust-enshrouded AGB/carbon stars, reddened cool photospheres, compact red background galaxies, crowded-field coadd mismatches (severe in the M13 core, where the neighbour gate removes most rows) and cross-epoch variability are degenerate at these colours; no class, membership or redshift is claimed for any source. The headline UNKNOWN-OBJECTS table lists the 8 pixel-pass sources with no catalogue match as unknown objects with extreme F158-F213 colours only."
claim_type: new discovery (unknown objects; no class claim)
status: candidate
kind: m13-f213-excess-unknown-objects
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-m13-f213-excess-unknown-objects/fig_locus_controls.webp
    label: "F106-F158 vs F158-F213 locus (parent subsample) with gate passers by verdict, and real-vs-control counts per radial stratum (log scale)"
  - src: findings/assets/roman-m13-f213-excess-unknown-objects/fig_radial_rate.webp
    label: "Gate passers per 10k TierP by radial stratum; zero in the crowded core (r<5 arcmin)"
  - src: findings/assets/roman-m13-f213-excess-unknown-objects/pixel_montage_v2.webp
    label: "Visit-2 F158 L2 cutouts for the first 12 TierP gate passers by significance; red cross = catalogue position; title gives the Amendment-A3 v2 pixel verdict"
  crosshair: false
  fov_arcsec: 6.1
  survey: auto
  figure: findings/assets/roman-m13-f213-excess-unknown-objects/fig_locus_controls.webp
  figure_caption: "Locus and gate passers (left); real gate counts against shuffled, shifted and blue-mirror controls per radial stratum (right, log scale)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1055
summary_rows:
- label: TierP parent (unsaturated, claimable)
  value: "123,326"
  dim: "Date-1 qual startable rows; errors <0.15 in F106/F158/F184/F213, 18.0<=m_F213<=25.0, sat_frac=0; TierS diagnostic 142,767"
- label: F213-excess gate passers TierP / TierS
  value: "15 / 46"
  dim: "By stratum TierP: 0-2: 0, 2-5: 0, 5-8: 5, 8-15: 9, 15+: 1"
- label: Controls (no population excess)
  value: "real 15 vs shuffle 235+-14"
  dim: "Shifted -0.15 box 71, +0.15 box 8; blue mirror 1441; frozen excess rule fails in every stratum"
- label: Pixel verification (cap 40, all 15)
  value: "v2 8/15 pass (v1 0/15)"
  dim: "Peak + single-exposure L4 PSF colour + nn + latent2 (Amendment A3); v1 uncorrected-aperture counts preserved"
- label: Unknown objects (headline)
  value: "8"
  dim: "TierP + gate + pixel pass + no SIMBAD/Gaia DR3/DR4/Skydex match within 2 arcsec; no class claimed"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1055 (M13 mosaic and F146 time series, visits 2026-10-02 and 2026-11-04/05); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: fresh SIMBAD Harvard TAP cones 2026-12-13 (M13-centre cone canary passed), on-disk SIMBAD field file, Gaia DR3 via the startable table, cached Gaia DR4 cone propagated to the Roman epoch, and the Skydex index (match.py)."
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055
  release: First public commissioning release
notes: |
  Attached: dated frozen rules with Amendments A1-A4, step-zero audit, funnel/control/shuffle/injection/recovery tables, per-passer disposition and pixel tables (tables_bundle.txt), scripts, and figures. Colours are the visit-2 (date-1) coadd magnitudes in the on-disk M13 startable table (work/m13/results/startable.parquet, read-only), matched at 0.12 arcsec upstream; no fresh wide catalogue join is used (crowding lesson). Distinct from muse_m13orphan (Gaia-absence selection, parallel wave; overlap flagged per row in disposition.csv), muse_m13wd (blue WD box, opposite tail), muse_m13deepvar/muse_m13pmroman/muse_m13brightflux (variability/PM/flux), and muse_gaiadr4m13 (Gaia-selected). The 1062/1084 F213 absence found by muse_roman213excess does not apply here: 1055 has 28 F213 exposures (963 L4 catalogues).
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the step-zero audit, frozen census with controls and injection, pixel verification (v1 and Amendment-A3 v2), disposition, figures, this entry and the tables bundle."
  data_inputs: "Read-only work/m13/results/startable.parquet; program 1055 public bucket (L4 catalogues for pixel positions, L2 cal images for cutouts, visit 2); data/index/exposures_1055.csv and keys.tsv; on-disk SIMBAD field file work/m13/ext/simbad_field_0p75deg.csv; cached Gaia DR4 cone (muse_gaiadr4m13 results); fresh SIMBAD Harvard TAP cones 2026-12-13; Skydex index match.py"
  files:
    - findings/code/roman-m13-f213-excess-unknown-objects/run_all.sh
    - findings/code/roman-m13-f213-excess-unknown-objects/RULES.md
    - findings/code/roman-m13-f213-excess-unknown-objects/tables_bundle.txt
    - findings/code/roman-m13-f213-excess-unknown-objects/00_stepzero.py
    - findings/code/roman-m13-f213-excess-unknown-objects/01_census.py
    - findings/code/roman-m13-f213-excess-unknown-objects/02_pixel.py
    - findings/code/roman-m13-f213-excess-unknown-objects/02b_pixel_v2.py
    - findings/code/roman-m13-f213-excess-unknown-objects/03_disposition.py
    - findings/code/roman-m13-f213-excess-unknown-objects/04_figures.py
    - findings/code/roman-m13-f213-excess-unknown-objects/04b_montage.py
    - findings/code/roman-m13-f213-excess-unknown-objects/05_finalize.py
    - findings/code/roman-m13-f213-excess-unknown-objects/06_make_entry.py
    - findings/code/roman-m13-f213-excess-unknown-objects/07_bundle.py
    - findings/code/roman-m13-f213-excess-unknown-objects/common.py
    - findings/code/roman-m13-f213-excess-unknown-objects/calcut.py
---
# Roman M13 field (1055): F213-excess sources and unknown objects

## Headline UNKNOWN-OBJECTS table (8 pixel-pass, no catalogue match)
No class, cluster-membership or redshift claim is made for any row.
Gaia DR4 separation is to the cached DR4 cone propagated to 2026.87
(match threshold 1 arcsec; all eight are >4 arcsec). y = F158-F213
(coadd catalogue), y_PSF = single-exposure L4 PSF colour, y_d0 =
visit-1 F087-F213.

| ra | dec | stratum | r_arcmin | m_f213 | y | y2 | r_resid | y_psf_L4 | y_d0 | gaia_dr4_sep_as | nn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 250.6516 | 36.4861 | 8-15 | 11.2014 | 21.0012 | 0.9213 | 0.7138 | 1.4290 | 0.6135 | 2.1106 | 14.7767 | 6.6492 |
| 250.5767 | 36.5707 | 8-15 | 10.0037 | 21.0766 | 0.7690 | 0.4870 | 0.7388 | 0.6835 | 2.4070 | 8.4917 | 1.8552 |
| 250.6032 | 36.5925 | 8-15 | 11.8264 | 21.4845 | 0.7431 | 0.4795 | 0.9811 | 0.7894 | 2.0567 | 14.2548 | 2.6533 |
| 250.5387 | 36.5685 | 8-15 | 8.6177 | 20.7326 | 0.6810 | 0.5098 | 1.0253 | 0.3641 | 1.3801 | 4.6894 | 2.2705 |
| 250.7478 | 36.5389 | 15+ | 16.4279 | 21.2121 | 0.6837 | 0.3746 | 0.5172 | 0.8194 | 2.2748 | 26.4176 | 4.3663 |
| 250.6357 | 36.5461 | 8-15 | 11.5432 | 21.0214 | 0.6440 | 0.4996 | 1.0268 | 0.4350 | 1.9134 | 9.8893 | 1.0629 |
| 250.7127 | 36.5023 | 8-15 | 14.2673 | 21.8620 | 0.6943 | 0.5383 | 1.0682 | 0.5120 | 1.4486 | 10.8339 | 1.9672 |
| 250.5273 | 36.3308 | 8-15 | 9.2686 | 21.3128 | 0.6428 | 0.4092 | 1.2256 | 0.6044 | 1.8394 | 4.8900 | 2.3807 |

## All 15 TierP gate passers (disposition summary)
known_catalogued = Gaia DR3 <1 arcsec (3 rows, all also pixel-fail);
artefact_pixel_fail = pixel v2 fail with no catalogue match (4);
unknown_pixel_pass = the 8 rows above. Full per-row evidence
(SIMBAD field/fresh, Gaia DR3/DR4, Skydex, visit-1 colour, pixel
v1+v2) is in disposition.csv in the attached tables bundle.

| ra | dec | verdict | stratum | y | y_psf_L4 |
| --- | --- | --- | --- | --- | --- |
| 250.6516 | 36.4861 | unknown_pixel_pass | 8-15 | 0.9213 | 0.6135 |
| 250.3132 | 36.5076 | known_catalogued | 5-8 | 1.1518 | -0.2875 |
| 250.3161 | 36.4212 | known_catalogued | 5-8 | 1.2140 | -0.1145 |
| 250.4661 | 36.3383 | known_catalogued | 5-8 | 1.7031 | -0.2888 |
| 250.4612 | 36.2854 | artefact_pixel_fail | 8-15 | 1.4338 | 0.6869 |
| 250.5767 | 36.5707 | unknown_pixel_pass | 8-15 | 0.7690 | 0.6835 |
| 250.2742 | 36.5357 | artefact_pixel_fail | 8-15 | 1.0092 | -0.4559 |
| 250.3185 | 36.5143 | artefact_pixel_fail | 5-8 | 1.0829 | -0.2114 |
| 250.6032 | 36.5925 | unknown_pixel_pass | 8-15 | 0.7431 | 0.7894 |
| 250.5134 | 36.4005 | artefact_pixel_fail | 5-8 | 0.9432 | -0.3259 |
| 250.5387 | 36.5685 | unknown_pixel_pass | 8-15 | 0.6810 | 0.3641 |
| 250.7478 | 36.5389 | unknown_pixel_pass | 15+ | 0.6837 | 0.8194 |
| 250.6357 | 36.5461 | unknown_pixel_pass | 8-15 | 0.6440 | 0.4350 |
| 250.7127 | 36.5023 | unknown_pixel_pass | 8-15 | 0.6943 | 0.5120 |
| 250.5273 | 36.3308 | unknown_pixel_pass | 8-15 | 0.6428 | 0.6044 |

## Controls per radial stratum (frozen; identical code path)
Real gate counts are BELOW the shuffled-colour controls in total
(15 vs 235+-14) and in every stratum with any passers, and below the
-0.15 shifted box (71). The frozen population-excess rule fails in
every stratum; this entry therefore makes no population claim. The
blue mirror (1441) is large because the mirrored box overlaps the
ordinary locus tail; it is reported as frozen, not reinterpreted.

| stratum | n_tierP | n_gate | shift-0.30 | shift-0.15 | shift+0.15 | shift+0.30 | blue_mirror | shuffle_mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0-2 | 6094 | 0 | 0 | 0 | 0 | 0 | 5 | 0.0500 |
| 2-5 | 56662 | 0 | 2 | 1 | 0 | 0 | 36 | 14.1000 |
| 5-8 | 37440 | 5 | 21 | 11 | 5 | 4 | 308 | 71.4500 |
| 8-15 | 22469 | 9 | 139 | 52 | 3 | 1 | 1084 | 134.9500 |
| 15+ | 661 | 1 | 32 | 7 | 0 | 0 | 8 | 14.5000 |
| TOTAL | 123326 | 15 | 194 | 71 | 8 | 5 | 1441 | 235.0500 |

## Funnel and crowding
TierP after the nn>=1.0 arcsec gate: 0-2 arcmin 1754 of 6094 TierP
(71% of finite-colour core rows have nn<1 arcsec); 2-5: 15053/56662;
5-8: 29523/37440; 8-15: 21178/22469; 15+: 649/661. Gate passers occur
only at r>5 arcmin. The core is therefore stated as crowding-limited,
not as measured-empty at all magnitudes (funnel_strata.csv).

## Injection (planted test, catalogue level)
Every 10th TierP row (12333 rows): brightening F184+F213 by +1.0 mag
passes the gate for 10.7% (1320), +0.5 mag for 0.32% (40), and -0.5 mag
for 0%. The gate is thus an extreme-tail selector by design; pixel
completeness is not included. SIMBAD-field recovery aggregates
(recovery_counts.csv): no on-disk SIMBAD otype group matched to TierP
rows passes the gate (C* 3 matched, Mi*/SR*/PN/Y*O groups 0 gate
passers in TierP); TierS likewise 0. Known bright red stars sit
mostly outside TierP (saturation/magnitude cuts), stated in RULES.

## Pixel verification and latent test
All 15 passers were cut out in visit-2 F158 and F213 L2 images
(cap 40 not reached). Peak present and centred in both filters for
14/15 (one 4.2px offset). Amendment A3 (before disposition): the
v1 uncorrected r=3px aperture colour is EE-biased blue (EE fractions
differ by filter) and flunked every row (v1 0/15, preserved); the v2
primary test uses the like-for-like single-exposure L4 PSF-fit
colour (same 0.40 mag tolerance): 8/15 pass. Seven passers have
normal single-exposure colours against extreme coadd colours and
are judged coadd mismatches/blends (artefact/known rows) - the
second, independent check the catalogue search requires. Latent:
predecessor-exposure same-pixel aperture test (back-1, any filter)
passes for all 15 under v2 (NaN = no predecessor flux); the
frozen-form predecessor-peak column is diagnostic in the bundle.
Single-date/single-visit caveat does not apply to the colour
measurement (two visits agree in sign: y_d0 is red for all 8
unknowns, 1.38..2.41 on the F087-F213 pair), but the latent test
beyond back-1 was not run.

## Not checked / limits
Spectroscopy none. Fresh Gaia DR4 TAP cone not queried (cached cone
reused, propagated; core DR4 astrometry caveat does not affect these
r>5 arcmin rows). NED not queried. Latent beyond back-1 not run.
Pixel-level injection not run (catalogue level only). TierS rows
diagnostic only. The 15+ stratum locus rests on 2 bin centres
(Amendment A2). No F213-detected parent beyond the startable
date-1 qual sample was searched.
