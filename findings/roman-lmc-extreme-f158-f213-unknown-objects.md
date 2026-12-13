---
id: roman-lmc-extreme-f158-f213-unknown-objects
name: "Roman LMC field: extreme F158-F213 colour sources in program-1006 colours, TierP census and unknown objects"
short_description: "LMC extreme F158-F213 census: 4 TierP passers, 1 unknowns, shuffle 24"
claim: "A frozen extreme-colour census in the Roman LMC field (program 1018 footprint; colours from the overlapping program-1006 pointing on 2026-11-09) requires F158-F213>=+0.60 and F158-F184>=+0.30 (each at least 3 sigma above threshold, nearest neighbour at least 1.2 arcsec) in the unsaturated TierP parent of 519115 sources (18.0<=F158<=23.0, both-epoch 1018 saturation at most 0.2). Only 4 TierP sources pass (6 in the saturated-inclusive TierS diagnostic, 58 beyond both colour thresholds before the significance and neighbour cuts), against shifted-box counts of 53 (shift -0.30), 20 (-0.15), 1 (+0.15) and 0 (+0.30), 24+/-5 shuffled-colour passers (20 shuffles), and a blue mirror of 6. Program 1018 saturates below F158 17.5 (both-epoch unsaturated fraction 0.000 in every bin below 17.5, 0.929 at 18.0-18.5), so bright extreme-red objects are outside the claimable TierP sample: SIMBAD Mi* stars matched to joined rows have median F158 14.16 and 0 of 40 reach the TierS parent, and known-object recovery through box X is therefore a saturated-regime diagnostic, not a TierP completeness measure. Pixel verification on program-1006 L2 cutouts (all 4 TierP passers, cap 60 not reached): 1/4 pass the primary form (peak, aperture colour, neighbour guard, bright-star latent test); 0 pass the frozen-form latent diagnostic. Disposition of all 4 TierP passers: unknown pixel-pass 1, known catalogued 0, pixel fail 2, no 1006 coverage 1. Dusty AGB/carbon stars, heavily reddened cool photospheres, YSO disk excess, compact red background galaxies and crowded-field blends are degenerate at these broad-band colours; no class is claimed for any source. The headline unknown-objects table lists 1 source(s) with extreme F158-F213 colours, primary pixel pass, and no SIMBAD (fresh cones) or on-disk OGLE/VMC/VSX/Gaia match within 2 arcsec; they are reported as unknown objects only."
claim_type: new discovery (unknown objects; no class claim)
status: candidate
kind: lmc-extreme-f158-f213-unknown-objects
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-lmc-extreme-f158-f213-unknown-objects/colour_colour.webp
    label: "TierP colour-colour locus (F106-F158 vs F158-F213, subsample) with the frozen extreme box threshold and matched SIMBAD Mi* points"
  - src: findings/assets/roman-lmc-extreme-f158-f213-unknown-objects/funnel_controls.webp
    label: "Frozen-box counts: real passers against shifted-box, shuffled and blue-mirror controls (log scale)"
  - src: findings/assets/roman-lmc-extreme-f158-f213-unknown-objects/colour_mag.webp
    label: "F158-F213 versus F158 for the TierP subsample, box X passers, and the F158=18 saturation boundary"
  - src: findings/assets/roman-lmc-extreme-f158-f213-unknown-objects/pixel_montage.webp
    label: "L2 F158 cutouts for the TierP extreme passers pixel-checked (all of them, cap 60); red cross = catalogue position"
  crosshair: false
  fov_arcsec: 6.1
  survey: auto
  figure: findings/assets/roman-lmc-extreme-f158-f213-unknown-objects/funnel_controls.webp
  figure_caption: "Real box-X counts against colour-shifted, shuffled and blue-mirror controls (log scale)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- Roman WFI program 1006
summary_rows:
- label: TierP parent (unsaturated, claimable)
  value: "519,115"
  dim: "Of 545092 saturated-inclusive parent and 745251 common-valid; m_F158 18.0-23.0, both-epoch sat<=0.2, SNR>=10 in F106/F129/F158/F184/F213"
- label: Extreme box X passers TierP / TierS diagnostic
  value: "4 / 6"
  dim: "Locus beyond both thresholds without sig/nn: TierP 58; shuffle X 24+/-5; blue mirror 6"
- label: Known-object recovery (diagnostic)
  value: "Mi* TierS parent 0/40 matched rows"
  dim: "SIMBAD Mi* median F158 14.16 (saturated regime); box-X pass in TierP 0 for Mi*, C*, Y*O, PN, Em*, VMC and ext LPV groups; LP* TierS 1 pass"
- label: Pixel verification (cap 60, all passers)
  value: "primary 1/4"
  dim: "Peak/aperture/neighbour/bright-star latent primary form; frozen-form latent diagnostic recorded separately"
- label: Unknown objects (headline)
  value: "1"
  dim: "TierP + box X + primary pixel pass + no SIMBAD/ext match within 2 arcsec; no class claimed"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1018 (F146 time series) and 1006 (eight-filter LMC mosaic); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: fresh SIMBAD Harvard TAP cones on 2026-12-13 (NGC 6543 and BAT99 109 must-return controls passed), plus OGLE/VMC/VSX/Gaia/EROS/MACHO tables in the project ext catalogue (read-only)."
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release
notes: |
  Attached: dated frozen rules including the pixel-detector debug amendment, step-zero audit, control and recovery tables, per-passer disposition and pixel table (tables_bundle.txt), scripts, and figures. Program 1018 is F146-only (865 exposures, 2026-11-17 and 2026-11-29/30) and saturates below F158 17.5; TierP claims therefore start at F158 18.0 and TierS is diagnostic only. Colours come from program 1006 pointing visit 01001001 idx 047 (2026-11-09) joined on the date-B sid through the earlier lmcmira/lmcvar products (read-only). Distinct from the LMC PN census (very blue box), the LMC WR census (blue plus wind box), the LMC YSO census (red screen at +0.10/+0.05 with variability promotion; this is the extreme tail at +0.60/+0.30 with no variability requirement and no class claim), the Be proxy and the RGB/AGB CMD census.
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the parent samples, frozen census with controls, pixel verification, disposition, figures and this entry from the read-only lmcmira/lmcvar products and the public bucket."
  data_inputs: "Read-only work/muse_lmcrgb/matched_all.parquet (lmcmira epochs_all x lmcvar colors.parquet on det,sid); program 1006 L2/L4 public bucket for pointing 01001001/047 pixel cutouts; fresh SIMBAD Harvard TAP cones 2026-12-13 (NGC 6543, BAT99 109 controls passed); project ext catalogue work/lmcvar/ext/ext_all.parquet (OGLE/VMC/VSX/Gaia/EROS/MACHO on disk); Skydex index match.py on headline unknowns"
  files:
    - findings/code/roman-lmc-extreme-f158-f213-unknown-objects/run_all.sh
    - findings/code/roman-lmc-extreme-f158-f213-unknown-objects/RULES.md
    - findings/code/roman-lmc-extreme-f158-f213-unknown-objects/tables_bundle.txt
    - findings/code/roman-lmc-extreme-f158-f213-unknown-objects/00_stepzero.py
    - findings/code/roman-lmc-extreme-f158-f213-unknown-objects/01_simbad.py
    - findings/code/roman-lmc-extreme-f158-f213-unknown-objects/02_parent.py
    - findings/code/roman-lmc-extreme-f158-f213-unknown-objects/03_census.py
    - findings/code/roman-lmc-extreme-f158-f213-unknown-objects/04_pixel.py
    - findings/code/roman-lmc-extreme-f158-f213-unknown-objects/05_disposition.py
    - findings/code/roman-lmc-extreme-f158-f213-unknown-objects/06_figures.py
    - findings/code/roman-lmc-extreme-f158-f213-unknown-objects/07_make_entry.py
    - findings/code/roman-lmc-extreme-f158-f213-unknown-objects/08_bundle.py
---
# Roman LMC field (1018): extreme F158-F213 sources and unknown objects

## Headline unknown-objects table
| RA (deg) | Dec (deg) | det (1006) | F158 | F158-F213 | F158-F184 | F106-F158 | nn (arcsec) | min IR sigma |
|---|---|---|---|---|---|---|---|---|
| 80.453400 | -69.207575 | wfi08 | 21.77 | +0.70 | +0.39 | +1.07 | 1.36 | 3.1 |

No class is claimed for any entry in this table (see degeneracy statement below). Unknown means exactly: TierP (unsaturated, F158 18.0-23.0), frozen extreme box X, primary pixel pass on program-1006 L2 cutouts, and no match within 2 arcsec in the fresh SIMBAD cones (0.6-degree all-object cone and 2-degree red-class cone) or in the on-disk ext catalogue (OGLE3/OGLE4, VMC, VSX, Gaia variables, EROS2, MACHO).

## What was searched
A frozen extreme-colour census in the Roman LMC field (program 1018 footprint; colours from the overlapping program-1006 pointing on 2026-11-09) requires F158-F213>=+0.60 and F158-F184>=+0.30 (each at least 3 sigma above threshold, nearest neighbour at least 1.2 arcsec) in the unsaturated TierP parent of 519115 sources (18.0<=F158<=23.0, both-epoch 1018 saturation at most 0.2). Only 4 TierP sources pass (6 in the saturated-inclusive TierS diagnostic, 58 beyond both colour thresholds before the significance and neighbour cuts), against shifted-box counts of 53 (shift -0.30), 20 (-0.15), 1 (+0.15) and 0 (+0.30), 24+/-5 shuffled-colour passers (20 shuffles), and a blue mirror of 6. Program 1018 saturates below F158 17.5 (both-epoch unsaturated fraction 0.000 in every bin below 17.5, 0.929 at 18.0-18.5), so bright extreme-red objects are outside the claimable TierP sample: SIMBAD Mi* stars matched to joined rows have median F158 14.16 and 0 of 40 reach the TierS parent, and known-object recovery through box X is therefore a saturated-regime diagnostic, not a TierP completeness measure. Pixel verification on program-1006 L2 cutouts (all 4 TierP passers, cap 60 not reached): 1/4 pass the primary form (peak, aperture colour, neighbour guard, bright-star latent test); 0 pass the frozen-form latent diagnostic. Disposition of all 4 TierP passers: unknown pixel-pass 1, known catalogued 0, pixel fail 2, no 1006 coverage 1. Dusty AGB/carbon stars, heavily reddened cool photospheres, YSO disk excess, compact red background galaxies and crowded-field blends are degenerate at these broad-band colours; no class is claimed for any source. The headline unknown-objects table lists 1 source(s) with extreme F158-F213 colours, primary pixel pass, and no SIMBAD (fresh cones) or on-disk OGLE/VMC/VSX/Gaia match within 2 arcsec; they are reported as unknown objects only.

## Step-zero and saturation audit (why TierP starts at F158 18.0)
Program 1018 has 865 exposures, all in F146, so it provides no colour; colours come from program 1006 pointing 01001001 idx 047 (2026-11-09). Saturation was measured: the both-epoch unsaturated fraction is 0.000 at every F158 bin below 17.5, 0.035 at 17.5-18.0, 0.929 at 18.0-18.5 and at least 0.99 at 18.5-20.0. In the brief wording, 1018 saturates below F158 17.5. The claimable TierP sample is therefore 18.0<=F158<=23.0 with both-epoch saturation at most 0.2; TierS (13<=F158<=23, no saturation cut) is a diagnostic with no per-star claims. The TierP locus sits at median F158-F213=-0.497 (q99=-0.218, q99.9=+0.394, q99.99=+0.625) and median F158-F184=-0.218 (q99.9=+0.282). Model colours: 0/42 reddened photospheres (T2500-8000 K, Av0-8) reach the joint +0.60/+0.30 corner, while 70/180 dusty disk/shell models do (dust213>=5: 59/72).

## Frozen selection and controls
Rules were frozen in a dated file on 2026-12-13 after the step-zero audit, fresh SIMBAD cones, and parent calibration aggregates, and before any box count: box X requires F158-F213>=+0.60 and F158-F184>=+0.30, each at least 3 sigma above threshold, nearest neighbour at least 1.2 arcsec, in TierP (TierS diagnostic). No optical colour cut is imposed. Controls with identical code paths: IR thresholds shifted by -0.30/-0.15/+0.15/+0.30 mag, 20 within-detector magnitude-bin shuffles of (F184,F213) jointly, a blue-mirror box, the no-significance locus count, model pass fractions, and SIMBAD/ext recovery and contaminant pass rates. A dated pixel-stage debug amendment (detector determination by sky position via the lmcbe sample; pass/fail criteria unchanged) is recorded in the frozen rules.

## Measured counts: real versus controls
TierP holds 519115 sources; TierS holds 545092. Real box X: TierP 4, TierS 6 (2 TierS-only, in the saturated or bright regime, diagnostic only). Beyond both colour thresholds before significance/neighbour cuts: TierP 58, TierS 77. Shifted TierP counts decrease monotonically toward redder thresholds (53, 20, 4, 1, 0 for shifts -0.30/-0.15/0/+0.15/+0.30 over the colour-corner locus), and the shuffle control produces 24+/-5 passers, above the real count: there is no excess of joint extreme-colour sources over shuffled colours, because the locus extreme tail is largely single-band driven (faint F213 excursions) rather than a correlated F184+F213 population. The blue mirror selects 6 sources. TierS passers by magnitude: 1 at F158 16-17 (saturated, diagnostic; both-unsaturated fraction 0.000 in that bin), 1 at 19-20, 4 at 21-22 (all four TierP passers, in audit bins).

## Known-object recovery and disposition
Recovery through box X is near zero by construction of the tiers, and that is a measured result: SIMBAD Mi* (179 in the 0.6-degree cone) matched to joined rows have median F158 14.16 and F158-F213 +0.81, but 0 of 40 matched rows reach the TierS parent (bright saturated regime and/or parent quality cuts), so the extreme gate cannot be validated on known Mira stars in TierP. LP* gives 1 TierS pass (diagnostic) and 0 TierP; C*, cC*, Y*O, Y*?, PN, Em*, Be*, HII, OGLE Mira/SRV/OSARG, Gaia LPV, VMC (101 TierP-matched), VSX (578 TierP-matched) and the RR Lyrae negative control all give 0 TierP passes. In other words, the known very-red LMC population is bright and saturated in 1018, while the TierP extreme tail is faint (all 4 TierP passers have F158>=21.1); the two regimes barely overlap, and no TierP completeness correction is claimed. Per-passer disposition (all 4 TierP passers): unknown pixel-pass 1, known catalogued 0, pixel fail 2, no 1006/047 coverage 1. SIMBAD shifted-position control (+60 arcsec in Dec) matches 0 passers within 2 arcsec. Skydex index match.py (10 arcsec radius) on the headline unknown(s) returns a nearest neighbour at 1.52 arcsec in the roman-lmc-short-period-variable-candidates tables (full output in the bundle); no Skydex row lies within 1 arcsec, and the disposition definition above is SIMBAD fresh cones plus on-disk ext only. Pixel details for every passer (peak SNR and offset per filter, catalogue separation, aperture colour, predecessor latent magnitudes) are in the attached tables bundle; 3 of the 4 TierP passers carry the 1018 extended flag, recorded per source.

## Boundaries and interpretation
Distinct from the LMC PN census (PR 946: very blue optical box, PN recovery headline), the LMC WR census (blue plus wind box), the LMC YSO census (PR 942-family entry for this field: red screen +0.10/+0.05, strong +0.30/+0.15, variability promotion, 976 colour passers), the Be proxy, and the RGB/AGB CMD census (PR 940). This entry is the extreme tail beyond the YSO strong tier, with significance and neighbour cuts, pixel vetting of every passer, and an unknown-objects headline with no class claim. Degeneracy stated plainly: dust-enshrouded AGB/Mira/carbon stars, YSOs with disk excess, heavily reddened cool photospheres (only the T2500 Av8 model reaches +0.50/+0.25; none reaches +0.60/+0.30 in the grid), compact red background galaxies, and crowded-field catalogue mismatches can all sit at F158-F213>=+0.60 in broad bands to 2.13 um. Roman commissioning colours alone do not separate these classes; the deliverable is the measured TierP extreme census, its controls, its (saturated-regime) recovery limit, and the dispositioned passer list. Per-source rows for every passer are in the attached tables bundle.

## Reproduce
The attached code bundle contains the step-zero audit and model colours, the fresh SIMBAD cone script, the parent builder, the frozen census with controls and recovery, pixel verification with the predecessor latent tests, per-passer disposition, figures, this entry generator and the tables bundle. run_all.sh lists the commands in order; reproduce.files names every staged code file. Every number in the entry is in the attached tables bundle.
