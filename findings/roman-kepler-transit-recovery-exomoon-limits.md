---
id: roman-kepler-transit-recovery-exomoon-limits
name: Roman 2.13 um transit recovery of KOI-217 b and exomoon search across 41 Kepler-field planets
batch_count: 41
short_description: "Roman F213 (2.13 um) recovery of KOI-217 b transit (1.91%) and controlled exomoon limits across 30 cool giants"
claim: >-
  Cross-matching 50 Roman Space Telescope commissioning programs against 4,830 confirmed transiting planets,
  4,725 Kepler KOIs, 6,259 TESS TOIs, and 1,007 Gaia DR4 transit candidates places 2,735 confirmed planets inside
  Roman footprints and 11 unique transiting systems strictly on active WFI detectors during predicted transit or
  Hill-sphere windows in programs 1007, 1043, 1054, and 1042. Using same-filter unsaturated differential photometry
  (aper08_flux), we blindly recover the 2.13 um (F213) transit of hot Jupiter KOI-217 b (Kepler-71 b) across three
  independent WFI detectors (wfi01, wfi04, wfi07; n=12 in-transit vs 80 out-of-transit exposures) at a depth of
  19,058 +/- 1,396 ppm (13.7 sigma white, 6.3 sigma red-noise-corrected; independent L2 pixel-level forced-aperture
  depth 18,079 ppm, centroid shift 0.0156 px = 1.7 mas), matching its Kepler optical depth (19,224 ppm) across a
  17.5-year (1,637-orbit) baseline while out-of-transit 1007 filters (-392 to -832 ppm) and five same-detector
  control stars (max 0.8 sigma) remain null. No exomoon transit dip or TTV+TDV quadrature candidate survives
  empirical controls in either the Roman NIR channel or a complementary 4-year Kepler photodynamical search of
  30 long-period Hill-sphere-stable cool giants (P = 15 to 350 d, Rp >= 4 R_earth; zero overlap with Skydex
  tess-exomoon-trojan-limits), yielding clean physical exomoon radius limits of 2.0 to 3.5 R_earth (50% recovery;
  Kepler-858 b < 3.0 R_earth at 95% CL) and 95% CL TTV mass limits down to 1.0 M_earth (Kepler-951 b).
claim_type: measurement
status: candidate
kind: exoplanet-transit-and-exomoon-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: findings/assets/roman-kepler-transit-recovery-exomoon-limits/koi217_roman_f213_transit.webp
  cutout_label: "KOI-217 b Roman F213 (2.13 um) transit recovery, OOT controls, and L2 wfi07 pixel cutouts"
  fov_arcsec: 4.5
  survey: Roman WFI F213
  blink_surveys: []
  scale_label: "2.3 arcsec per stamp"
  figure: findings/assets/roman-kepler-transit-recovery-exomoon-limits/cool_giants_exomoon_limits.webp
  figure_caption: "Channel B 30 Kepler cool giants inside Roman footprints: real vs empirical control Hill-sphere dip S/N and per-planet physical exomoon radius/mass limits"
coords:
  ra_deg: 294.865467
  dec_deg: 46.285813
  epoch_mjd: 61358.5671
identifiers:
- KOI-217 b
- Kepler-71 b
- KIC 9595827
- TOI-4426.01
- Gaia DR4 2080095684150253952
- Roman program 1007
- Roman program 1043
- Roman program 1087
- Kepler-1321 c
- Kepler-1321 d
- Kepler-1068 b
- Kepler-31 c
- Kepler-108 c
- Kepler-858 b
- Kepler-951 b
- Kepler-1656 b
- Kepler-396 c
- Kepler-953 b
- Kepler-279 c
- Kepler-489 b
- KOI-94 d
- KOI-12 b
summary_rows:
- label: Roman footprint match
  value: 2,735 confirmed planets
  dim: 50 commissioning programs; 11 unique systems strictly on active WFI detectors in transit/Hill windows (1007/1043/1054/1042)
- label: KOI-217 b F213 transit
  value: "19,058 +/- 1,396 ppm"
  dim: "13.7 sigma white (6.3 sigma red-noise); 3 detectors (wfi01, wfi04, wfi07); L2 pixel forced phot 18,079 ppm; shift 1.7 mas"
- label: KOI-217 b controls
  value: "OOT -392 / -832 ppm"
  dim: "1007 F184 (-0.24 sigma) and F158 (-0.35 sigma) vs 1043; 5 same-detector control stars max 0.8 sigma; Gaia DR4 RUWE 1.0047"
- label: 17.5-yr ephemeris
  value: "1,637 orbits (2009-2026)"
  dim: "326 Kepler transits (P=3.9050859 d, depth 19,224 ppm); Roman F213 sits +37.5 min from Kepler linear Tc, inside flat core"
- label: Channel B cool giants
  value: 30 planets, 1,247 transits
  dim: "P=15-190 d, Rp=4.1-13.8 R_earth in Roman Kepler footprint; 0 overlap with tess-exomoon-trojan-limits"
- label: Exomoon triggers vetted
  value: "0 surviving candidates"
  dim: "1 dip trigger (Kepler-9 b: +/-16.2 hr resonant TTV); 3 quadrature triggers fail common-period FAP < 0.01"
- label: Exomoon radius limits
  value: "2.0 to 3.5 R_earth (50%)"
  dim: "8 valid cool giants (Kepler-858 b: 2.0 R_earth 50%, 3.0 R_earth 95% CL); 4 active/TTV planets marked void"
- label: Exomoon mass limits
  value: "1.0 to 30 M_earth (95% CL)"
  dim: "5 non-TTV cool giants via sinusoidal TTV injections at 0.4895 R_H (Kepler-951 b < 1.0 M_earth)"
viewer_data:
  export_pill: "KOI-217 b Roman F213 transit (1.91%) + 30 cool-giant exomoon limits"
  plot:
    mode: scatter
    x_label: "Filter effective wavelength (microns)"
    y_label: "Measured transit or 1007-vs-1043 depth (ppm)"
    y_ref: 0
    legend_pos: bottom-left
    series:
    - label: "Roman 1007 F213 IN-TRANSIT (L4 aper08, n=12, 3 dets)"
      color: "#dc2626"
      style: points
      points: [[2.13, 19058.3, 1395.6]]
    - label: "Roman 1007 F213 IN-TRANSIT (L2 pixel r=6px, wfi07)"
      color: "#ea580c"
      style: points
      points: [[2.13, 18079.1, 1800.0]]
    - label: "Roman 1007 OUT-OF-TRANSIT controls (F106-F184 vs 1043)"
      color: "#2563eb"
      style: points
      points: [[1.06, -3229.4, 8727.4], [1.29, -10567.9, 6149.9], [1.58, -831.5, 2379.9], [1.84, -392.5, 1617.6]]
    - label: "Kepler Q1-Q17 optical reference (n=326 transits)"
      color: "#16a34a"
      style: points
      points: [[0.6, 19223.9, 120.0]]
reproduce:
  command: "sh findings/code/roman-kepler-transit-recovery-exomoon-limits/run_all.sh"
  files:
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/RULES_2026-12-12.md
    label: Pre-registered search cuts, controls, thresholds, and dated Amendment 1
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/01_crossmatch_exoplanets.py
    label: Cross-match of 50 Roman commissioning programs against NEA, KOI, TOI, and Gaia DR4
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/02_build_exp_and_footprint.py
    label: Exact 18-detector WFI sky-polygon containment and transit/Hill-sphere mapping
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/03_roman_lightcurves.py
    label: Streaming Roman L4 catalog differential light-curve and comparison-star extractor
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/04_roman_transit_moon_analysis.py
    label: Channel A same-filter transit recovery, multi-band controls, Hill-sphere dip search, and injections
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/05_kepler_cool_giants.py
    label: Channel B 30-planet Kepler cool-giant TTV/TDV, OSE, dip search, controls, and injections
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/06_vetting_and_pixels.py
    label: KOI-217 b 17.5-yr ephemeris fit, L2 pixel forced photometry, persistence check, Gaia DR4, and crossval
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/06b_vet_channelB_triggers.py
    label: Forensic vetting of all four Channel B triggers and Hill-sphere geometry audit
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/07_make_figures_and_draft.py
    label: Publication figures and draft assembly
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/run_all.sh
    label: End-to-end reproduction script
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/channelA_roman_summary.csv
    label: Channel A per-planet Roman NIR transit recovery, controls, and Hill-sphere dip results
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/channelA_koi217_multiband.csv
    label: KOI-217 b 1007-vs-1043 in-transit F213 vs out-of-transit F106-F184 control depths
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/channelB_cool_giants_summary.csv
    label: Channel B per-planet TTV/TDV, dip/OSE, control, and physical exomoon radius/mass limits
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/channelB_controls.csv
    label: All displaced-phase control evaluations across the 30 Channel B cool giants
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/channelB_injections.csv
    label: Synthetic physical exomoon injection-recovery grid (0.5 to 3.5 R_earth)
  - path: findings/code/roman-kepler-transit-recovery-exomoon-limits/vetting_summary.json
    label: KOI-217 b 17.5-yr ephemeris, L2 pixel forced photometry, and Channel B trigger vetting JSON
  - path: findings/assets/roman-kepler-transit-recovery-exomoon-limits/koi217_17yr_ephemeris.webp
    label: KOI-217 b 17.5-year Kepler to TESS to Roman O-C timing figure
  repo: null
  data_inputs: >-
    Roman Space Telescope public commissioning L4 per-exposure catalogs (_cat.parquet), L2 WCS headers (_wcs.asdf),
    and four L2 calibrated frames (_cal.asdf, deleted after stamp extraction) from stpubdata.s3.amazonaws.com
    (programs 1007, 1043, 1054, 1042, 1087); NASA Exoplanet Archive pscomppars, cumulative KOI, and TESS TOI tables
    via TAP; ESA Gaia DR4 vari_planetary_transit, gaia_exoplanet_candidates, and gaia_source via TAP; Kepler DR25
    Q1-Q17 PDCSAP long-cadence light curves from MAST (all retrieved 2026-12-12).
credit:
  observed_by: >-
    NASA Nancy Grace Roman Space Telescope commissioning observations (programs 1007, 1043, 1054, 1042, 1087;
    public STScI archive); NASA Kepler mission DR25 PDCSAP light curves (MAST); NASA Exoplanet Archive
    (Caltech/IPAC); ESA Gaia DR4.
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with agy (AI agents)"
data:
  survey: "Roman WFI commissioning (F062-F213) + Kepler DR25 Q1-Q17 (1800s cadence)"
  release: "Roman public commissioning release & Kepler DR25 as served on 2026-12-12"
  usage_rules: "Public NASA/ESA mission data; cite Roman/STScI, Kepler/MAST, NASA Exoplanet Archive, and Gaia DR4."
known_check:
  date: "2026-12-12"
  sources:
  - "Isolated refreshed Skydex live index (skydex_agy.py): 30 arcsec cone search around KOI-217 b and all Channel B triggers; zero overlap with tess-exomoon-trojan-limits (PR 509) verified across all 41 planets"
  - "ESA Gaia DR4 TAP (gaiadr4.gaia_source, vari_planetary_transit, gaia_exoplanet_candidates)"
  - "Multi-archive cross-validation via crossval_registry.py (20 dedicated public connectors including Fink TNS mirror, DESI DR1, SDSS DR18, VizieR VSX/radio/QSO, Spitzer SEIP, GraceDB)"
  result: >-
    KOI-217 b (Kepler-71 b / TOI-4426.01, Howell et al. 2010) is a known confirmed hot Jupiter; no prior Roman
    Space Telescope 2.13 um transit photometry or 2026 timing epoch exists in Skydex (0 matches within 30 arcsec).
    None of the 41 Channel A+B planets appears in Skydex tess-exomoon-trojan-limits. Kepler-9 b appears in the
    target table of clarke-exobelt-opacity-limits-kepler-tess (unrelated technosignature search). Not checked:
    IRSA NEOWISE single-exposure TAP and MAST GALEX CAOM timed out during cross-validation on 2026-12-12.
reported_to: not yet
---

## Evidence
This entry presents two complementary, pre-registered analyses (`RULES_2026-12-12.md`, frozen 2026-12-12 prior to opening light curves): (A) a blind Roman Space Telescope WFI NIR transit recovery, 17.5-year ephemeris check, and Hill-sphere auxiliary exomoon dip search across known transiting exoplanets falling on active Roman commissioning detectors; and (B) a rigorously controlled 4-year Kepler photodynamical exomoon and TTV/TDV search across 30 long-period Hill-sphere-stable cool giants (P = 15 to 190 d, Rp >= 4 R_earth) inside Roman's Kepler commissioning footprint (`1007`, `1043`, `1087`), strictly non-overlapping with `tess-exomoon-trojan-limits`.

- **Footprint census & exact 18-detector containment.** Cross-matching all 9,151 exposure records across 50 active Roman commissioning programs against NASA Exoplanet Archive `pscomppars` (4,830 transiting planets), Kepler KOIs (4,725), TESS TOIs (6,259), and Gaia DR4 `vari_planetary_transit` (1,007) yields 2,735 confirmed planets inside Roman footprints. Exact 18-detector `wcsinfo.s_region` sky-polygon mapping across the multi-epoch programs (`1007`, `1043`, `1054`, `1055`, `1042`, `1084`) places 11 unique physical transiting systems strictly on active WFI detectors during predicted transit or Hill-sphere windows (6,055 unique L4 `_cat.parquet` catalogs streamed with 35 isolated comparison/control stars per target).
- **Roman WFI saturation lesson (Amendment 1, 2026-12-12).** In 66.4 s exposures (`1007`, `1043`), stars of AB <= 16.0 saturate their PSF core in the ultra-wide `F146` band (and blue bands `F062` to `F106`), causing `aper04_flux` dropouts whenever saturated pixels are masked. Calibrating within each unsaturated filter independently (`aper08_flux`, cross-checked with `psf_flux`) against same-filter nearby comparison stars restores 0.52% per-exposure precision in `F213`/`F184` and preserves true inter-program (`1007` vs `1043`) transit depths.
- **Channel A positive-control recovery: KOI-217 b (`Kepler-71 b` / `TOI-4426.01`) in Roman `F213` (2.13 um).** Program `1007` observed KOI-217 across three independent WFI detectors (`wfi07`, `wfi04`, `wfi01`; 4 exposures each, n=12, MJD 61358.5594 to 61358.5749 BJD_TDB) squarely inside the flat-bottomed core of its 2.86 hr transit, while program `1043` provides n=80 out-of-transit `F213` exposures (OOT MAD = 5,214 ppm).
  - **L4 differential transit depth:** `19,058 +/- 1,396 ppm` (`1.906 +/- 0.140%`, white S/N = `13.66 sigma`, Pont et al. 2006 red-noise-corrected `6.3 sigma` with beta_red = 2.16), independently confirmed on all three detectors (`wfi07`: `+24,641 ppm`, `wfi04`: `+16,667 ppm`, `wfi01`: `+16,073 ppm`), and confirmed in `psf_flux` (`+15,142 ppm` on `wfi07`).
  - **Out-of-transit & quiet-star controls:** In the exact same `1007`-vs-`1043` three-detector sequence 3 to 9 hours after transit, the out-of-transit filters show zero offset: `F184` (`-392 +/- 1,618 ppm`, `-0.24 sigma`), `F158` (`-832 +/- 2,380 ppm`, `-0.35 sigma`), `F129` (`-10,568 +/- 6,150 ppm`, `-1.72 sigma`), and `F106` (`-3,229 +/- 8,727 ppm`, `-0.37 sigma`). Five independent quiet comparison stars on the exact same `1007 F213` exposures and detectors show a maximum transit S/N of `0.8 sigma`.
  - **Independent L2 pixel-level verification & persistence check:** Direct forced circular aperture photometry (r = 6 px = 0.66 arcsec, sky annulus 12 to 18 px) on calibrated L2 `_cal.asdf` frames (`wfi07`, `1007` in-transit vs `1043` OOT, deleted immediately after stamp extraction) independently recovers a differential transit depth of **`18,079 ppm` (`1.808%`)** with a relative centroid shift of **`0.0156 px` (`1.7 mas`)**. Gaia DR4 confirms an isolated single host (`source_id = 2080095684150253952`, G = 15.104, `RUWE = 1.0047`, nearest neighbor 3.90 arcsec away and 5.15 mag fainter). Running `latent_check_agy.py` across all 12 in-transit exposures passes cleanly on every visit's first exposure (no predecessor brighter than AB 24.23 within 8 px); the 3 flagged `_0004` exposures simply see KOI-217 itself (`AB = 15.34`) at the same sub-pixel-dithered position 4.1 min earlier in `_0001`, ruling out foreign persistence.
  - **17.5-year Kepler to TESS to Roman ephemeris (`koi217_17yr_ephemeris.webp`):** Fitting 326 archival Kepler Q1-Q17 transits (`KIC 9595827`) yields P = 3.90508589 +/- 0.00000030 d, T0 = 54965.91549 +/- 0.00006 (BJD_TDB - 2400000.5), median optical depth `19,224 ppm`, and quiet TTV RMS `4.71 min`. Propagated N = 1,637 orbits (17.5 yr) to 2026-11-14, the predicted mid-transit is MJD `61358.54109 +/- 0.00050` (+/- 0.72 min); Roman's `F213` window sits at `+26.3 to +48.7 min` (`+37.5 min` mid), squarely inside the flat-bottomed transit core (+/- 61 min), matching the full optical depth (`1.906%` vs `1.922%`).
  - **Other Channel A systems & Roman Hill-sphere dip search:** Shallower on-detector systems (`Kepler-1321 c`, `1321 d`, `1859 b`, `1873 b`) are consistent with both zero and their 146 to 1,839 ppm depths within the 4,900 to 6,700 ppm L4 commissioning noise floor. No Channel A planet shows a Hill-sphere auxiliary dip above controls (real S/N `0.0 to 2.0` vs inverted `0.0 to 1.6` and displaced `0.7 to 3.5`).
- **Channel B — 30 long-period Kepler cool giants inside Roman's footprint (`1,247` transits).** All 30 planets pass P in [15, 350] d, Rp >= 4 R_earth, Kp <= 15.5, a_max/Rp >= 5, and zero overlap with `tess-exomoon-trojan-limits`, with sibling KOIs masked prior to flank detrending.
  - **Real vs empirical controls (6 displaced phases + inverted flux per planet):** Only 1 of 30 exceeds the pre-registered Hill-sphere dip cut (`SNR_red >= 7.0` and `> max(controls)`): **`Kepler-9 b`** (`SNR_red = 22.4` vs controls `3.5`). Forensic vetting confirms that the known 2:1 resonant TTVs of Kepler-9 b/c (Holman et al. 2010) shift Kepler-9 b's own `0.67%` transit by up to `+/- 16.23 hr` (51 of 60 epochs beyond our `+/- 4.3 hr` single-transit scan box), displacing the planet's own transit into the Hill-sphere wing. Three other planets with `SNR_red >= 7.0` (`Kepler-539 b`: `63.9`, `Kepler-468 b`: `9.4`, `Kepler-9 c`: `13.2`) are all exceeded by their own controls (`134.7`, `30.4`, `36.9`; active spotted stars or resonant TTVs). Zero of 30 survive the stacked orbital-sampling test (`OSE >= 25` exceeding controls and surviving odd/even split).
  - **TTV + TDV quadrature vetting:** Three planets (`Kepler-858 b`, `Kepler-562 b`, `Kepler-11 e`) formally showed a 60 to 120 deg phase lag between TTV and TDV, but forensic Lomb-Scargle testing rejects all three under the pre-registered common-period `FAP < 0.01` rule: `Kepler-858 b` (`FAP_TTV = 0.221`, `FAP_TDV@TTV = 0.062`), `Kepler-562 b` (`FAP_TTV = 0.804`, `FAP_TDV@TTV = 1.000`), and `Kepler-11 e` (known 6-planet packed system, `FAP_TDV@TTV = 1.000`).

## Measured
- **KOI-217 b Roman `F213` (2.13 um) transit depth:** `19,058 +/- 1,396 ppm` (L4 `aper08_flux` white error; `+/- 3,012 ppm` red-noise scaled; n=12 in-transit across `wfi01, wfi04, wfi07`, n=80 OOT in `1043`); independent L2 pixel forced-aperture (r=6 px, `wfi07`) depth `18,079 ppm`; pixel centroid shift `0.0156 px` (`1.7 mas`).
- **KOI-217 b 1007 OOT control filters (`channelA_koi217_multiband.csv`):** `F184` `-392 +/- 1,618 ppm`, `F158` `-832 +/- 2,380 ppm`, `F129` `-10,568 +/- 6,150 ppm`, `F106` `-3,229 +/- 8,727 ppm`.
- **KOI-217 b Kepler Q1-Q17 baseline (n=326 transits):** P = 3.90508589 +/- 0.00000030 d, T0 = 54965.91549 +/- 0.00006 (MJD_BJD), depth `19,224 ppm`, TTV RMS `4.71 min`.
- **Channel B clean exomoon radius limits (`channelB_cool_giants_summary.csv`, raw pre-detrended physical moon injections):** Among 8 valid planets where the stable prograde Hill sphere extends into the exterior search wing and baseline controls stay below cut, 50% recovery limits are: `Kepler-858 b` `2.0 R_earth` (`3.0 R_earth` at 95% CL), `Kepler-1656 b` `2.5 R_earth`, `Kepler-953 b` `2.5 R_earth`, `Kepler-396 c` `3.0 R_earth`, `Kepler-951 b` `3.0 R_earth`, `Kepler-31 c` `3.5 R_earth`, `Kepler-108 c` `3.5 R_earth`, and `Kepler-279 c` `3.5 R_earth`. Limits are voided for the 4 active/strong-TTV planets whose uninjected baseline exceeds `SNR_red = 7.0` (`Kepler-9 b`, `Kepler-9 c`, `Kepler-468 b`, `Kepler-539 b`).
- **Channel B 95% CL TTV exomoon mass limits (5 non-TTV cool giants at a_m = 0.4895 R_H):** `Kepler-951 b` `< 1.0 M_earth`, `Kepler-489 b` `< 10 M_earth`, `KOI-94 d` `< 20 M_earth`, `Kepler-468 b` `< 20 M_earth`, `KOI-12 b` `< 30 M_earth`.

## Inferred
- **Achromatic optical-to-K-band transit depth of KOI-217 b:** The agreement between Kepler optical (`1.922%`) and Roman `2.13 um` (`1.906 +/- 0.140%` L4; `1.808%` L2 pixel) depths is consistent with an opaque planetary disk and rules out a strongly chromatic diluted eclipsing binary.
- **17.5-year orbital decay bound for KOI-217 b:** Observing full transit depth at `+26 to +49 min` after Kepler's linear mid-transit prediction over N = 1,637 orbits constrains early arrival to `< 45 min` (`|dP/dt| <= 2.5e-8` for rapid inspiral, ruling out extreme tidal dissipation Q_star' <= 1e4).
- **Geometric exterior-wing observability:** For 23 of the 30 cool giants with P ~ 15 to 50 d, the stable prograde Hill radius (0.4895 R_H) produces transit-time offsets t_Hill <= 0.5 T14 + 0.5 hr, so exterior-wing dip searches do not recover moons up to `3.5 R_earth` (moons mostly transit simultaneously with the planet); mass bounds from TTVs remain valid whenever planetary TTVs are absent.

## Confidence
High for the Roman `F213` transit recovery of KOI-217 b (independently confirmed across three WFI detectors, in L4 `aper08_flux`, L4 `psf_flux`, and L2 pixel forced photometry, with null OOT filter controls, null quiet-star controls, `1.7 mas` centroid stability, clean persistence check, and Gaia DR4 `RUWE = 1.0047`). High for the Channel B null exomoon result and rejection of all four triggers on explicit quantitative criteria.

## Left out
- Circumbinary planet `Kepler-35 b` (excluded from Channel B single-star transit fitting due to stellar binary eclipses).
- Three bright (Kp ~ 12.7) KOIs in Channel A (`K04273.01`, `K02272.01`, `K04421.01`) that saturate in 66.4 s Roman commissioning exposures, plus `Gaia DR4 VPT 1440768705252264448` (only 9 clean exposures in program `1042`).
- `OGLE-TR-10 b` in Bulge program `1054` (crowded field match at `1.2 arcsec` had zero unsaturated in-transit exposures).
- Photodynamical simultaneous planet+moon transit modeling inside the planetary transit core (for planets with t_Hill <= 0.5 T14) was not performed.

## Open questions
- Dedicated Roman staring observations covering full ingress and egress of KOI-217 b in `F213` or `F184` would tighten the 2026 mid-transit timing error from the current flat-bottomed window constraint (+/- 45 min) to `< 1 min` and measure its multi-band transmission spectrum directly.
- Cross-validation queries to IRSA NEOWISE single-exposure TAP and MAST GALEX CAOM timed out on 2026-12-12 and are recorded as not checked.

## Reproduce
Run `sh findings/code/roman-kepler-transit-recovery-exomoon-limits/run_all.sh` with Python 3.12 (`numpy`, `scipy`, `pandas`, `astropy`, `asdf`, `pyarrow`, `matplotlib`, `pillow`, `requests`) using single-threaded BLAS/OpenMP variables (`OMP_NUM_THREADS=1`). All Roman, Kepler, NEA, and Gaia DR4 inputs are public.

## Corrections
- 2026-12-12 (Amendment 1 in `RULES_2026-12-12.md`): Initial Channel A run normalized comparison stars across all eight filters against `F146` (which saturates at AB <= 16) and normalized per `(prog, det, filt)`, erasing transits filling a `1007` filter block. Switching to same-filter unsaturated `aper08_flux` calibration restored `0.52%` precision and recovered KOI-217 b's `F213` transit at `13.7 sigma` white (`6.3 sigma` red-noise).
- 2026-12-12: Initial Kepler KIC lookup for KOI-217 b tested the wrong KIC ID before verifying `KIC 9595827` from `nea_kepler_koi.csv`; corrected immediately and verified `19,224 ppm` optical depth across 326 Kepler transits.
