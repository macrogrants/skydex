---
id: roman-faint-red-gaia-orphan-unknown-objects
name: 'Faint and red Roman-only orphans with no Gaia DR3 or DR4 counterpart: dispositioned unknown-objects table, 1 pixel-pass unknown(s)'
batch_count: 30
short_description: 'Faint/red Roman sources with no Gaia DR3/DR4 match: 1 UNKNOWN pixel-pass finalist(s), rest dispositioned; no class claim'
claim: 'Faint-tier (20<F158<=23) point-like Roman sources with extreme colours and no Gaia DR3 or DR4 counterpart within 1 arcsec (proper-motion propagated; no catalogue neighbour within 5 arcsec in either release) in programs 1049/1062/1084 and the LMC 1006 pointing were dispositioned against fresh SIMBAD/NED/VizieR cones and the Skydex index, and a capped brightest-first finalist sample (top 5 per field x red/blue stratum) was pixel-vetted. Finalist verdicts: KNOWN-SIMBAD 10, KNOWN-CROSSID (NED/VizieR<2as, pixel PASS, predG<21.5) 5, UNKNOWN-PIXEL-PASS-EXTRAPOLATED (predG<21.5 but predG extrapolated beyond calibration range; A4) 4, ARTEFACT-PIXEL-FAIL 4, EXPECTED-BELOW-GAIA (predG>=21.5, pixel PASS) 4, UNKNOWN-PIXEL-NOT-VERIFIED 2, UNKNOWN-PIXEL-PASS 1. 1 finalist(s) pass pixels with predicted G below 21.5 and no SIMBAD/NED/Skydex counterpart are listed as UNKNOWN-PIXEL-PASS with no class or redshift claim (VizieR TAP was unreachable from kurn -- connect timeout on both CDS hosts -- and is NOT_CHECKED for every finalist): 1062-48920 (ra 58.77000, dec -49.42969, F158 21.52, primary colour -0.481, predG 21.21); . Shifted-position (+-60 arcsec) controls give the expected chance no-match (orphan) fractions per field, magnitude bin and colour stratum in tables.txt; most faint extreme-colour orphans are expected below the Gaia limit (predicted G>=21.5 from the DR4-matched calibration).'
claim_type: candidate-population
status: candidate
kind: roman-gaia-faint-red-orphan-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS), 1062 (Euclid Deep Field South), 1084 (PFAC) and 1006/1018 (LMC), public products via STScI; Gaia DR4 and DR3 via ESA TAP (deep-field cone rows reused read-only from muse_gaia4new/muse_gaiaorphans caches; LMC cones queried fresh here); SIMBAD Harvard mirror, NED and VizieR TAP cones queried fresh here; Skydex index via match.py'
reproduce:
  command: "sh findings/code/roman-faint-red-gaia-orphan-unknown-objects/run_all.sh"
  files:
    - path: findings/code/roman-faint-red-gaia-orphan-unknown-objects/run_all.sh
      label: "Gated pipeline in order (all staged code files): run_all.sh; 00_stepzero.py stepzero parent aggregates; 01_lmc_gaia_query.py fresh DR3+DR4 LMC cones with canaries; 02_match_select.py propagated DR3+DR4 matching with shifted controls and finalist selection; 03_cones.py fresh SIMBAD/NED/VizieR cones with canaries; 03b_skydex.py Skydex match.py; 04_pixels_deep.py deep pixel vetting; 05_pixels_lmc.py LMC pixel vetting; 06_verdicts_fig.py verdicts and figures; 07_draft.py this entry; photlib.py (copied range-read coadd reader); calcut.py and common.py (copied L2 cutout readers); thresholds.json (frozen colour gates, mirrors RULES.md)"
    - path: findings/code/roman-faint-red-gaia-orphan-unknown-objects/RULES.md
      label: "Frozen rules (dated, before selection): parent cuts, colour gates from step-zero percentiles, match radii, predicted-G threshold, finalist cap, verdict hierarchy"
    - path: findings/code/roman-faint-red-gaia-orphan-unknown-objects/HANDOFF.md
      label: "Agent handoff: scope/novelty check vs bright gaiaorphans (PR825), state, failures and not-checked items"
    - path: findings/assets/roman-faint-red-gaia-orphan-unknown-objects/tables.txt
      label: "UNKNOWN-OBJECTS verdict table (all finalists), counts and +-60 arcsec shifted controls per field/magnitude/colour stratum, step-zero aggregates, thresholds, Gaia LMC query and cone logs, cone-cache manifest with row counts"
    - path: findings/assets/roman-faint-red-gaia-orphan-unknown-objects/fig_colour_mag.png
      label: 'Figure fig_colour_mag.png'
    - path: findings/assets/roman-faint-red-gaia-orphan-unknown-objects/fig_counts_controls.png
      label: 'Figure fig_counts_controls.png'
    - path: findings/assets/roman-faint-red-gaia-orphan-unknown-objects/fig_pixel_contact_1049_1062.png
      label: 'Figure fig_pixel_contact_1049_1062.png'
    - path: findings/assets/roman-faint-red-gaia-orphan-unknown-objects/fig_pixel_contact_1084.png
      label: 'Figure fig_pixel_contact_1084.png'
  data_inputs: "Roman faint parents built here from read-only pm masters (1049/1062), 1084 L3 sky-cell catalogues (work/highz/cat/1084), and the 1006 8-filter matched sample (work/muse_lmcbe/sample_01001001_047.parquet, read-only; 1018 itself is F146-only so LMC colours are the 1006 epoch, 8-20 days before 1018). Gaia: deep DR3 cached rows (muse_gaiaorphans) and DR4 cone rows (muse_gaia4new) reused read-only with their must-return controls; LMC DR3+DR4 queried fresh in 01_lmc_gaia_query.py with Sirius/round-trip canaries on both tables. SIMBAD via the Harvard TAP mirror (ESA SIMBAD TAP attempt recorded in tables.txt), NED TAP, VizieR TAP (II/246/out 2MASS), all canary-checked in 03_cones.py; Skydex via code/skydex/match.py on the existing index (03b_skydex.py)."
discovered_date: '2026-12-13'
viewer: figure
images:
  cutouts:
    - src: findings/assets/roman-faint-red-gaia-orphan-unknown-objects/fig_colour_mag.png
      caption: 'Parent faint point-like colour-magnitude distributions per field with frozen extreme-colour gates (dashed) and finalists (stars).'
    - src: findings/assets/roman-faint-red-gaia-orphan-unknown-objects/fig_counts_controls.png
      caption: 'Left: clean-orphan counts per field/stratum (red/blue extreme) and how many have predicted G<21.5. Right: clean-orphan fraction real vs +-60 arcsec shifted controls by F158 magnitude bin (pooled).'
    - src: findings/assets/roman-faint-red-gaia-orphan-unknown-objects/fig_pixel_contact_1049_1062.png
      caption: 'Contact sheet of 1049/1062 finalist pixel stamps (L3 coadd F158+F062, two visits each). Cross = catalogue position; metrics in tables.txt.'
    - src: findings/assets/roman-faint-red-gaia-orphan-unknown-objects/fig_pixel_contact_1084.png
      caption: 'Contact sheet of 1084 finalist pixel stamps (L3 coadd F158+F106). The four FAILs (38644, 126416, 62598, 95804) show offset/neighbour-dominated peaks; two finalists have no panel (not verified).'
  figure: findings/assets/roman-faint-red-gaia-orphan-unknown-objects/fig_counts_controls.png
  figure_caption: 'Clean-orphan counts and shifted-position controls: faint extreme-colour orphans are the expected no-match population, and predicted-G calibrates how many should have been seen by Gaia.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049 (COSMOS), 1062 (EDFS), 1084 (PFAC), 1006/1018 (LMC)
- Gaia DR4 gaiadr4.gaia_source and Gaia DR3 gaiadr3.gaia_source (ESA TAP)
- Skydex PR 825 (bright gaiaorphans, DR3 era; this entry is the disjoint faint tier)
summary_rows:
- label: headline unknown-objects verdicts
  value: 'KNOWN-SIMBAD 10, KNOWN-CROSSID (NED/VizieR<2as, pixel PASS, predG<21.5) 5, UNKNOWN-PIXEL-PASS-EXTRAPOLATED (predG<21.5 but predG extrapolated beyond calibration range; A4) 4, ARTEFACT-PIXEL-FAIL 4, EXPECTED-BELOW-GAIA (predG>=21.5, pixel PASS) 4, UNKNOWN-PIXEL-NOT-VERIFIED 2, UNKNOWN-PIXEL-PASS 1'
  dim: 'No class or redshift is claimed for any object; UNKNOWN-PIXEL-PASS means only: real centred point source in pixels, no DR3/DR4 match, predicted G<21.5 within calibration range, and no SIMBAD (Harvard mirror), NED or Skydex counterpart within the frozen radii. VizieR is NOT_CHECKED for all finalists (TAP connect timeout from kurn).'
- label: selection
  value: 'Faint parents 20<F158<=23 point-like; extreme-colour gates are step-zero percentiles (tables.txt); finalists top-5 brightest per field x red/blue (cap 40)'
  dim: 'Clean orphan = no <=1 arcsec propagated match and no <=5 arcsec catalogue neighbour in either Gaia release.'
- label: controls
  value: 'Shifted +-60 arcsec orphan fractions per field/magnitude/colour in tables.txt and fig_counts_controls.png'
  dim: 'At F158 21-23 most positions have no Gaia counterpart by chance (below the Gaia limit); orphan status alone is not novelty evidence.'
---

# Faint and red Roman-only orphans (no Gaia DR3, no Gaia DR4): unknown-objects table

## Headline: per-object verdicts first

- **1049-101635** (1049 blue, RA 150.06987, Dec 2.62752, F158 21.48, primary colour -0.181, predicted G 21.18): **KNOWN-SIMBAD** — SIMBAD: HIT: COSMOS2015 876326 (G); NED: HIT: SDSS J100016.77+023739.0; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=0.87 off=1.0px snr=199.6).
- **1049-116294** (1049 blue, RA 150.58920, Dec 2.18073, F158 21.53, primary colour -0.192, predicted G 21.22): **KNOWN-SIMBAD** — SIMBAD: HIT: COSMOS2015 579742 (G); NED: HIT: SDSS J100221.40+021050.6; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=0.97 off=0.5px snr=240.2).
- **1049-2319** (1049 blue, RA 149.94365, Dec 2.15102, F158 21.65, primary colour -0.207, predicted G 21.33): **KNOWN-SIMBAD** — SIMBAD: HIT: COSMOS2015 559437 (G); NED: HIT: SDSS J095946.47+020903.8; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=0.90 off=1.2px snr=224.2).
- **1049-15187** (1049 blue, RA 150.18766, Dec 2.08678, F158 21.81, primary colour -0.458, predicted G 21.24): **KNOWN-SIMBAD** — SIMBAD: HIT: SDSS J100045.03+020512.5 (G); NED: HIT: SDSS J100045.03+020512.5; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: HIT<2as: roman-hst-cosmos-faint-proper-motion-candidates, roman-ucd-candidate-variability-search-limits; pixels: PASS (deep panels=4 peakfrac=1.00 off=0.0px snr=227.4).
- **1049-100003** (1049 blue, RA 150.26494, Dec 2.77555, F158 22.08, primary colour -0.671, predicted G 21.29): **KNOWN-SIMBAD** — SIMBAD: HIT: COSMOS2015 969217 (G); NED: HIT: SDSS J100103.59+024632.0; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: HIT<2as: roman-commissioning-blue-compact-source-followup-limits; pixels: PASS (deep panels=4 peakfrac=0.89 off=1.0px snr=236.9).
- **1049-790** (1049 red, RA 150.03516, Dec 2.28667, F158 20.00, primary colour 4.434, predicted G 24.68): **KNOWN-SIMBAD** — SIMBAD: HIT: COSMOS2015 651322 (G); NED: HIT: COSMOS 1640908; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=1.00 off=0.0px snr=296.2).
- **1049-46185** (1049 red, RA 150.10687, Dec 1.78278, F158 20.05, primary colour 4.668, predicted G 24.99): **KNOWN-SIMBAD** — SIMBAD: HIT: COSMOS2015 326636 (G); NED: HIT: zCOSMOS 805710; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=0.97 off=0.5px snr=222.8).
- **1049-14312** (1049 red, RA 149.71697, Dec 2.26478, F158 20.07, primary colour 4.597, predicted G 24.93): **KNOWN-SIMBAD** — SIMBAD: HIT: COSMOS2015 637065 (G); NED: HIT: COSMOS 1724791; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: 2 match(es) 2-10as: roman-hst-cosmos-faint-proper-motion-candidates, roman-ucd-candidate-variability-search-limits; pixels: PASS (deep panels=4 peakfrac=0.97 off=0.5px snr=267.5).
- **1049-22274** (1049 red, RA 150.08034, Dec 1.93930, F158 20.09, primary colour 3.719, predicted G 23.99): **KNOWN-SIMBAD** — SIMBAD: HIT: COSMOS2015 425518 (G); NED: HIT: COSMOS 0886247; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=0.94 off=0.5px snr=240.5).
- **1049-22520** (1049 red, RA 150.18292, Dec 1.90665, F158 20.16, primary colour 4.004, predicted G 24.37): **KNOWN-SIMBAD** — SIMBAD: HIT: zCOSMOS 811690 (G); NED: HIT: COSMOS 0892379; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=1.00 off=0.0px snr=274.4).
- **1062-48920** (1062 blue, RA 58.77000, Dec -49.42969, F158 21.52, primary colour -0.481, predicted G 21.21): **UNKNOWN-PIXEL-PASS** — SIMBAD: pass (no SIMBAD<2as); NED: pass (no NED<2as); VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=0.96 off=0.5px snr=781.5).
- **1062-450938** (1062 blue, RA 58.22795, Dec -49.45379, F158 21.80, primary colour -0.518, predicted G 21.40): **UNKNOWN-PIXEL-PASS-EXTRAPOLATED (predG<21.5 but predG extrapolated beyond calibration range; A4)** — SIMBAD: pass (no SIMBAD<2as); NED: pass (no NED<2as); VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=0.91 off=1.0px snr=739.3).
- **1062-127759** (1062 blue, RA 58.77695, Dec -49.31429, F158 21.95, primary colour -0.607, predicted G 21.36): **KNOWN-CROSSID (NED/VizieR<2as, pixel PASS, predG<21.5)** — SIMBAD: pass (no SIMBAD<2as); NED: HIT: WISEA J035506.40-491850.0; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=0.99 off=0.5px snr=519.8).
- **1062-39263** (1062 blue, RA 58.26842, Dec -49.17757, F158 22.10, primary colour -0.476, predicted G 21.80): **EXPECTED-BELOW-GAIA (predG>=21.5, pixel PASS)** — SIMBAD: pass (no SIMBAD<2as); NED: pass (no NED<2as); VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=1.00 off=0.0px snr=616.2).
- **1062-132944** (1062 blue, RA 59.12313, Dec -48.97448, F158 22.20, primary colour -0.705, predicted G 21.39): **UNKNOWN-PIXEL-PASS-EXTRAPOLATED (predG<21.5 but predG extrapolated beyond calibration range; A4)** — SIMBAD: pass (no SIMBAD<2as); NED: pass (no NED<2as); VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=0.97 off=0.5px snr=644.3).
- **1062-461076** (1062 red, RA 58.20472, Dec -49.13981, F158 20.41, primary colour 1.331, predicted G 21.04): **KNOWN-CROSSID (NED/VizieR<2as, pixel PASS, predG<21.5)** — SIMBAD: pass (no SIMBAD<2as); NED: HIT: WISEA J035249.12-490823.5; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=0.89 off=1.2px snr=502.6).
- **1062-55689** (1062 red, RA 58.52239, Dec -49.54669, F158 20.48, primary colour 1.410, predicted G 21.13): **KNOWN-CROSSID (NED/VizieR<2as, pixel PASS, predG<21.5)** — SIMBAD: pass (no SIMBAD<2as); NED: HIT: WISEA J035405.36-493247.9; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=0.94 off=0.5px snr=587.4).
- **1062-277761** (1062 red, RA 58.12573, Dec -49.42968, F158 21.03, primary colour 1.460, predicted G 21.69): **EXPECTED-BELOW-GAIA (predG>=21.5, pixel PASS)** — SIMBAD: pass (no SIMBAD<2as); NED: HIT: WISEA J035230.06-492546.9; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=2 peakfrac=0.95 off=0.5px snr=910.8).
- **1062-450168** (1062 red, RA 58.36158, Dec -49.40234, F158 21.56, primary colour 2.337, predicted G 22.41): **EXPECTED-BELOW-GAIA (predG>=21.5, pixel PASS)** — SIMBAD: pass (no SIMBAD<2as); NED: HIT: WISEA J035326.74-492408.7; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=0.73 off=0.7px snr=253.9).
- **1062-849** (1062 red, RA 58.63885, Dec -49.38733, F158 21.76, primary colour 1.331, predicted G 22.39): **EXPECTED-BELOW-GAIA (predG>=21.5, pixel PASS)** — SIMBAD: pass (no SIMBAD<2as); NED: HIT: WISEA J035433.38-492313.6; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=0.90 off=1.0px snr=217.5).
- **1084-126324** (1084 blue, RA 265.79037, Dec 72.89128, F158 20.07, primary colour -1.206, predicted G 18.82): **KNOWN-CROSSID (NED/VizieR<2as, pixel PASS, predG<21.5)** — SIMBAD: pass (no SIMBAD<2as); NED: HIT: WISEA J174310.00+725328.9; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=3 peakfrac=1.00 off=0.0px snr=1863.4).
- **1084-72144** (1084 blue, RA 262.01167, Dec 73.28777, F158 20.26, primary colour -1.243, predicted G 18.96): **UNKNOWN-PIXEL-PASS-EXTRAPOLATED (predG<21.5 but predG extrapolated beyond calibration range; A4)** — SIMBAD: pass (no SIMBAD<2as); NED: pass (no NED<2as); VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=3 peakfrac=0.91 off=1.0px snr=1601.0).
- **1084-38644** (1084 blue, RA 263.66509, Dec 73.17194, F158 20.81, primary colour -1.540, predicted G 19.13): **ARTEFACT-PIXEL-FAIL** — SIMBAD: pass (no SIMBAD<2as); NED: pass (no NED<2as); VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: FAIL (deep panels=4 peakfrac=0.19 off=2.5px snr=1379.0).
- **1084-126416** (1084 blue, RA 265.71916, Dec 72.91339, F158 20.95, primary colour -0.697, predicted G 20.34): **ARTEFACT-PIXEL-FAIL** — SIMBAD: pass (no SIMBAD<2as); NED: HIT: WISEA J174252.44+725448.2; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: FAIL (deep panels=3 peakfrac=0.12 off=3.0px snr=1410.1).
- **1084-100956** (1084 blue, RA 265.57648, Dec 73.03844, F158 21.13, primary colour -3.125, predicted G 17.45): **UNKNOWN-PIXEL-NOT-VERIFIED** — SIMBAD: pass (no SIMBAD<2as); NED: pass (no NED<2as); VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: NOT_VERIFIED (deep NO_PANEL).
- **1084-6360** (1084 red, RA 265.16754, Dec 72.89295, F158 20.06, primary colour 1.135, predicted G 19.30): **KNOWN-CROSSID (NED/VizieR<2as, pixel PASS, predG<21.5)** — SIMBAD: pass (no SIMBAD<2as); NED: HIT: WISEA J174040.29+725333.9; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=4 peakfrac=1.00 off=0.0px snr=1568.4).
- **1084-62598** (1084 red, RA 262.45088, Dec 73.33323, F158 20.16, primary colour 1.493, predicted G 18.96): **ARTEFACT-PIXEL-FAIL** — SIMBAD: pass (no SIMBAD<2as); NED: HIT: WISEA J172948.16+731959.8; VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: FAIL (deep panels=3 peakfrac=0.22 off=3.2px snr=909.5).
- **1084-142142** (1084 red, RA 265.34840, Dec 73.10185, F158 20.21, primary colour 3.235, predicted G 16.88): **UNKNOWN-PIXEL-NOT-VERIFIED** — SIMBAD: pass (no SIMBAD<2as); NED: pass (no NED<2as); VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: NOT_VERIFIED (deep NO_PANEL).
- **1084-16274** (1084 red, RA 264.62966, Dec 72.68705, F158 20.51, primary colour 1.150, predicted G 19.73): **UNKNOWN-PIXEL-PASS-EXTRAPOLATED (predG<21.5 but predG extrapolated beyond calibration range; A4)** — SIMBAD: pass (no SIMBAD<2as); NED: pass (no NED<2as); VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: PASS (deep panels=3 peakfrac=0.52 off=1.4px snr=1082.5).
- **1084-95804** (1084 red, RA 264.53033, Dec 73.00694, F158 20.82, primary colour 2.981, predicted G 17.80): **ARTEFACT-PIXEL-FAIL** — SIMBAD: pass (no SIMBAD<2as); NED: pass (no NED<2as); VizieR 2MASS: NOT_CHECKED (VizieR canary failed); Skydex: pass (no Skydex<10as); pixels: FAIL (deep panels=3 peakfrac=0.01 off=30.3px snr=54.0).

## Counts and controls (summary; full tables in tables.txt)

- 1049 red: parent 47, clean orphans 46, of which predicted G<21.5: 0, predicted G>=21.5: 46.
- 1049 blue: parent 47, clean orphans 23, of which predicted G<21.5: 7, predicted G>=21.5: 16.
- 1049 none: parent 5050, clean orphans 4659, of which predicted G<21.5: 217, predicted G>=21.5: 3911.
- 1062 red: parent 35, clean orphans 35, of which predicted G<21.5: 2, predicted G>=21.5: 33.
- 1062 blue: parent 35, clean orphans 10, of which predicted G<21.5: 4, predicted G>=21.5: 6.
- 1062 none: parent 3343, clean orphans 2993, of which predicted G<21.5: 765, predicted G>=21.5: 2224.
- 1084 red: parent 78, clean orphans 76, of which predicted G<21.5: 36, predicted G>=21.5: 40.
- 1084 blue: parent 79, clean orphans 44, of which predicted G<21.5: 16, predicted G>=21.5: 28.
- 1084 none: parent 8983, clean orphans 8247, of which predicted G<21.5: 1668, predicted G>=21.5: 5363.
- LMC red: parent 5824, clean orphans 0, of which predicted G<21.5: 0, predicted G>=21.5: 0.
- LMC blue: parent 5815, clean orphans 0, of which predicted G<21.5: 0, predicted G>=21.5: 0.
- LMC none: parent 722729, clean orphans 17, of which predicted G<21.5: 7, predicted G>=21.5: 8.

Shifted-position controls (+-60 arcsec in RA/Dec, identical matching) are reported per field x magnitude bin x colour stratum in tables.txt and pooled in the figure. They give the expected chance no-match rate: at the faint end essentially every shifted position is also a clean orphan, so the real orphan counts at F158>21 are expected, not novel. The predicted-G calibration (DR4-matched sources in the same field, colour-binned G-F158 medians) is what separates "should have been seen by Gaia" (predicted G<21.5) from "expected below the Gaia limit" per object; both numbers are in the verdict table above.

Frozen colour gates (from step-zero parent percentiles, before any Gaia matching; RULES.md): 1049: red>=3.668, blue<=-0.181 (F062-F158); 1062: red>=1.327, blue<=-0.475 (F106-F184); 1084: red>=1.093, blue<=-0.503 (F106-F184); LMC: red>=0.686, blue<=-1.009 (F106-F184). Primary colour per field: 1049 F062-F158; 1062/1084/LMC F106-F184 where measured (1084 falls back per RULES if F184 is unavailable).

Pixel vetting: deep finalists on L3 coadd stamps in F158 plus a blue filter (F062 for 1049/1062, F106 for 1084), up to two visits each, via range-read photlib; LMC finalists on program-1006 L2 cal cutouts in F062/F158/F184/F213. The latent/persistence test that applies to single-date claims was adapted for the LMC (catalogued at S/N>=5 in the earliest filter exposure on its detector); deep-field parents require at least two visits/epochs, and per-finalist pixel notes record the outcome. See the pixel contact-sheet figure and tables.txt.

Catalogue disposition: fresh 2-arcsec cones per finalist — SIMBAD through the Harvard TAP mirror (canary: Abell 3128 cone; an ESA SIMBAD TAP canary attempt is recorded in tables.txt and was not used if it failed), NED (canary: NGC 1316), VizieR TAP II/246/out 2MASS (canary: Sirius field) — plus the Skydex index through match.py at 10 arcsec. A NED/VizieR infrared cross-identification is reported as KNOWN-CROSSID, not as an extragalactic classification.

## Not checked / failures

- Bulk orphans beyond the capped finalist sample (40) received no cone, Skydex-cone or pixel disposition; they are counted, not individually vetted.
- SIMBAD was checked through the Harvard mirror only when its canary passed; any NOT_CHECKED strings in the verdict table are the honest record (see tables.txt cone log).
- LMC colours are the program-1006 epoch (2026-11-09/10), 8-20 days before the 1018 F146 epochs; LMC positions are the 1006 catalogue positions. Crowding in the LMC makes catalogue colours and Gaia completeness worse than in the deep fields; predicted-G calibration is per-field for this reason.
- Two-parameter Gaia sources cannot be proper-motion propagated; they are handled by the catalogue tier and the 5-arcsec extended exclusion, exactly as stated in RULES.md.
- No object here has a spectrum; no class, distance or redshift is claimed for any finalist.
