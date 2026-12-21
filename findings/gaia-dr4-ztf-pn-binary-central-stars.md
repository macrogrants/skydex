---
id: gaia-dr4-ztf-pn-binary-central-stars
name: PTB 31
batch_count: 7
short_description: Seven planetary nebulae whose central stars turn out to be close binaries, found with Gaia DR4, ZTF and TESS
subtitle: PTB 31 · Hen 2-112 · PHR J1007-5304 · H 1-7 · IPHASX J190319.0+142524 · Pa 50 · SaSt 3-166
claim: 'Seven catalogued central stars of planetary nebulae are candidate close binaries: each shows the same period, 0.05 to 1.18 d, in Gaia DR4 epoch photometry and in a second survey (ZTF for PTB 31, IPHASX J190319.0+142524, Pa 50, SaSt 3-166; TESS for Hen 2-112, PHR J1007-5304, H 1-7), under rules frozen before each search.'
claim_type: new discovery
status: candidate
kind: binary-central-stars-of-planetary-nebulae
moving: false
discoverer: '@joce, with Claude (Anthropic)'
discovered_date: '2026-12-14'
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 60
  survey: ps1
  blink_surveys: [ps1, dss2]
coords: {ra_deg: 275.224316, dec_deg: -20.803432, epoch_mjd: null}
identifiers: [PTB 31, PN G011.0-02.9, Gaia DR4 4091282148480443648, SaSt 3-166, PN G014.9-03.1, Gaia DR4 4096653198454533888, Pa 50, PN G035.9-02.9, Gaia DR4 4267584719119811968, IPHASX J190319.0+142524, PN G047.1+03.9, Gaia DR4 4506633764087096704, Hen 2-112, PN G319.2+06.8, Gaia DR4 5895030978161528192, PHR J1007-5304, PN G279.6+02.2, Gaia DR4 5356821582547892352, H 1-7, PN G345.2-01.2, Gaia DR4 5965810351256669952]
summary_rows:
- {label: PTB 31, value: P = 0.9754824 d · G = 19.43 · Gaia semi-amplitude 0.324 mag, dim: 'heated companion (irradiation); confidence: strong'}
- {label: SaSt 3-166, value: P = 0.3907631 d · G = 17.44 · Gaia semi-amplitude 0.045 mag, dim: 'ellipsoidal-like, low amplitude; confidence: moderate'}
- {label: Pa 50, value: P = 0.2249532 d · G = 20.34 · Gaia semi-amplitude 0.208 mag, dim: 'ellipsoidal or contact-like (flat maxima, sharp minima); confidence: variable is secure; link to the nebula less so'}
- {label: IPHASX J190319.0+142524, value: P = 0.2133701 d · G = 20.62 · Gaia semi-amplitude 0.39 mag, dim: 'heated companion (irradiation); confidence: good'}
- {label: Hen 2-112, value: P = 1.0501967 d · G = 18.42 · Gaia semi-amplitude 0.325 mag, dim: 'heated companion (irradiation), 0.65 mag peak to peak; confidence: strong'}
- {label: PHR J1007-5304, value: P = 1.1808216 d · G = 18.67 · Gaia semi-amplitude 0.288 mag, dim: 'heated companion (irradiation), 0.58 mag peak to peak; confidence: strong'}
- {label: H 1-7, value: P = 0.0536754 d · G = 17.03 · Gaia semi-amplitude 0.083 mag, dim: 'double-humped with unequal minima (eclipsing or ellipsoidal); confidence: strong; period also in Gaia DR4''s short-timescale table (corrected 2026-12-19)'}
- {label: blind benchmark, value: 'Gaia+ZTF: 25 of 48 known close binaries recovered; Gaia+TESS: 15 of 22', dim: 'same code, periods hidden; none at a wrong period'}
- {label: nulls, value: 'shuffled pairs: 1.1 chance passes per run vs 38 real; field stars: 7 of 707', dim: 'central stars: 33 of 782'}
viewer_data:
  plot:
    mode: phase
    x_label: PTB 31 orbital phase (P = 0.9754824 d, 0 = Gaia maximum light)
    y_label: Magnitude
    invert_y: true
    series:
    - label: PTB 31, Gaia DR4 G (62 visits, 2014-2020)
      color: '#1d4ed8'
      style: points
      points:
      - [0.0028, 19.1027, 0.0099]
      - [0.0107, 19.086, 0.0222]
      - [0.0166, 19.0811, 0.0111]
      - [0.0314, 19.111, 0.0081]
      - [0.0398, 19.1267, 0.011]
      - [0.0425, 19.094, 0.0146]
      - [0.071, 19.1297, 0.0156]
      - [0.0815, 19.14, 0.0135]
      - [0.0849, 19.1547, 0.0124]
      - [0.0924, 19.1194, 0.0244]
      - [0.1157, 19.2168, 0.016]
      - [0.1237, 19.1746, 0.0196]
      - [0.1415, 19.2552, 0.013]
      - [0.1469, 19.241, 0.0155]
      - [0.1473, 19.2497, 0.0148]
      - [0.1574, 19.2411, 0.0287]
      - [0.1608, 19.273, 0.0108]
      - [0.1864, 19.3276, 0.0276]
      - [0.1995, 19.3089, 0.0155]
      - [0.2146, 19.3606, 0.0152]
      - [0.2232, 19.3656, 0.0151]
      - [0.2363, 19.4217, 0.0195]
      - [0.2623, 19.4635, 0.0154]
      - [0.2642, 19.4733, 0.0233]
      - [0.2705, 19.4952, 0.0198]
      - [0.2904, 19.5418, 0.0284]
      - [0.2962, 19.5744, 0.0197]
      - [0.3219, 19.5908, 0.0152]
      - [0.3477, 19.6344, 0.0414]
      - [0.351, 19.6191, 0.0212]
      - [0.3721, 19.6552, 0.0226]
      - [0.3726, 19.6572, 0.013]
      - [0.3881, 19.6698, 0.0163]
      - [0.399, 19.7614, 0.0271]
      - [0.4269, 19.722, 0.0178]
      - [0.4485, 19.7059, 0.0281]
      - [0.464, 19.7022, 0.0158]
      - [0.4804, 19.6738, 0.0173]
      - [0.5269, 19.7754, 0.031]
      - [0.5527, 19.7532, 0.0187]
      - [0.5563, 19.736, 0.0285]
      - [0.5937, 19.7119, 0.0359]
      - [0.6028, 19.6792, 0.0227]
      - [0.6049, 19.6589, 0.0149]
      - [0.6155, 19.6638, 0.0213]
      - [0.6218, 19.6865, 0.0167]
      - [0.6285, 19.706, 0.0302]
      - [0.6402, 19.607, 0.0249]
      - [0.6543, 19.641, 0.0359]
      - [0.6695, 19.6077, 0.0167]
      - [0.7344, 19.5009, 0.0247]
      - [0.7602, 19.4094, 0.0267]
      - [0.7834, 19.401, 0.0305]
      - [0.7855, 19.43, 0.0277]
      - [0.8102, 19.3558, 0.0304]
      - [0.8592, 19.2576, 0.023]
      - [0.8672, 19.2254, 0.0143]
      - [0.901, 19.1919, 0.0155]
      - [0.9107, 19.1696, 0.0218]
      - [0.9371, 19.1054, 0.0192]
      - [0.9431, 19.1152, 0.0138]
      - [0.9894, 19.1016, 0.0172]
    - label: Pan-STARRS1 i (13 detections, 2010-2014, not used in the fit)
      color: '#b45309'
      style: points
      points:
      - [0.6116, 19.0005, 0.0209]
      - [0.6232, 19.002, 0.0217]
      - [0.5718, 19.0454, 0.0392]
      - [0.6048, 18.9709, 0.0182]
      - [0.6162, 19.0023, 0.0188]
      - [0.1609, 18.5416, 0.015]
      - [0.1726, 18.5872, 0.0142]
      - [0.4336, 18.9958, 0.0253]
      - [0.4456, 18.992, 0.0229]
      - [0.5598, 19.0059, 0.0223]
      - [0.5641, 18.8694, 0.0215]
      - [0.2059, 18.6336, 0.0164]
      - [0.1943, 18.592, 0.0163]
    - label: Pan-STARRS1 z (13 detections, 2010-2014, not used in the fit)
      color: '#7c2d12'
      style: points
      points:
      - [0.5134, 18.6274, 0.0223]
      - [0.9871, 17.8564, 0.0205]
      - [0.9989, 17.8767, 0.0196]
      - [0.3782, 18.329, 0.0309]
      - [0.3834, 18.4285, 0.033]
      - [0.2895, 18.4707, 0.0185]
      - [0.7018, 18.1807, 0.0299]
      - [0.2294, 18.1567, 0.0237]
      - [0.2439, 18.3219, 0.0224]
      - [0.7138, 18.2051, 0.026]
      - [0.1509, 17.9981, 0.0192]
      - [0.1623, 18.0622, 0.0185]
      - [0.7202, 18.1281, 0.0319]
reproduce:
  command: 'uv run python -I findings/code/gaia-dr4-ztf-pn-binary-central-stars/scripts/22_package.py out ''<discoverer>''  # after the steps in README.md'
  files:
  - {path: findings/code/gaia-dr4-ztf-pn-binary-central-stars/README.md, label: Step-by-step rebuild commands}
  - {path: findings/code/gaia-dr4-ztf-pn-binary-central-stars/PREREGISTRATION.md, label: 'Search rules, frozen before the periodograms were run, with three dated amendments'}
  - {path: findings/code/gaia-dr4-ztf-pn-binary-central-stars/catalog.csv, label: 'The seven candidates: ids, periods, ephemerides, amplitudes, false-alarm numbers, notes'}
  - {path: findings/code/gaia-dr4-ztf-pn-binary-central-stars/tier_a_all_33.csv, label: 'All 33 stars that passed, with the 29 known ones labelled'}
  - {path: findings/code/gaia-dr4-ztf-pn-binary-central-stars/benchmark_known_binaries.csv, label: 'Blind benchmark: 48 known close binaries, recovered or not'}
  - {path: findings/code/gaia-dr4-ztf-pn-binary-central-stars/field_star_control_passes.csv, label: 'Field-star null: the 7 comparison stars that passed'}
  - {path: findings/code/gaia-dr4-ztf-pn-binary-central-stars/tier_b_gaia_only_not_claimed.csv, label: 145 Gaia-only periods with no second survey (not claimed)}
  - {path: findings/code/gaia-dr4-ztf-pn-binary-central-stars/amendment2_panstarrs_test.csv, label: Pan-STARRS1 test of the Gaia-only list (no new star passes)}
  - {path: findings/code/gaia-dr4-ztf-pn-binary-central-stars/amendment3_tess_test.csv, label: 'TESS test of the Gaia-only list, per sector (23 pass, 3 of them new)'}
  - {path: findings/code/gaia-dr4-ztf-pn-binary-central-stars/amendment3_tess_field_star_controls.csv, label: The same TESS test on field comparison stars}
  - {path: findings/code/gaia-dr4-ztf-pn-binary-central-stars/scripts/25_tierA3_tess.py, label: TESS light curves and the frozen TESS test}
  - {path: findings/code/gaia-dr4-ztf-pn-binary-central-stars/summary.json, label: Every count quoted on this page}
  - {path: findings/code/gaia-dr4-ztf-pn-binary-central-stars/scripts/pnlib.py, label: 'Cleaning, periodogram, permutation test and the frozen match rule'}
  - {path: findings/code/gaia-dr4-ztf-pn-binary-central-stars/scripts/08_match.py, label: Match rule and shuffled-pair null}
  - {path: findings/code/gaia-dr4-ztf-pn-binary-central-stars/lightcurves/PTB31_gaia_dr4_g.csv, label: PTB 31 Gaia DR4 G light curve (one of 13 light-curve tables)}
  repo: null
  data_inputs: Gaia DR4 EPOCH_PHOTOMETRY and EPOCH_ASTROMETRY via ESA DataLink (gea.esac.esa.int); ZTF data-release light curves via db.ztf.snad.space; Pan-STARRS1 DR2 detections and TESS full-frame cutouts (TESScut) via MAST; Chornay & Walton (2021) Table A1 via VizieR J/A+A/656/A110; known binaries from drdjones.net/bcspn (read 2026-12-14).
credit: {observed_by: 'ESA Gaia (DPAC); Zwicky Transient Facility (Palomar, Caltech/IPAC); NASA TESS (MIT, MAST); Pan-STARRS1 (IfA Hawaii, STScI/MAST)', measured_by: 'Survey pipelines (Gaia DPAC, ZTF/IPAC, PS1 IPP); period analysis by the submitter', found_by: '@joce, with Claude (Anthropic)'}
data: {survey: Gaia DR4 epoch photometry x ZTF public data release x TESS full-frame images x Pan-STARRS1 DR2, release: 'Gaia DR4 (ESA archive, 2026-12); ZTF via SNAD mirror, ''latest'' release, data to 2024-09; TESS sectors 8 to 104; PS1 DR2', usage_rules: 'All public. Cite Gaia DPAC, ZTF and Pan-STARRS1. Central-star identifications from Chornay & Walton (2021).'}
known_check:
  date: '2026-12-14'
  sources: ['D. Jones list of binary central stars, all tables (drdjones.net/bcspn)', 'SIMBAD (Harvard mirror): object type and full reference list', AAVSO VSX (VizieR B/vsx copy; the AAVSO site itself blocked scripted access), ZTF periodic variables (Chen et al. 2020), Gaia DR3 variability classifier, Gaia DR4 variability tables, 'arXiv full text: 2410.03589, 2501.06056, 2502.18651 (ZTF central-star surveys), 2101.01800 and 2209.00352 (Gaia DR2/DR3), 2302.08008, 2104.07934 (K2), 2409.06332 and 1911.09991 (TESS)', web search by nebula name and PN G number, skydex.org/llms.txt]
  result: 'No earlier period or binary claim for any of the seven. Two had been flagged as variable without a period: PHR J1007-5304 is in the Gaia DR2 variability-candidate table of Chornay et al. (2021), and Hen 2-112 is NSV 20150 in VSX. Gaia DR4 itself classes Pa 50 and IPHASX J190319.0+142524 as ''ECL'' with no period and no link to the nebulae. A fourth TESS pass, BRAN 229 (0.306 d), is a known eclipsing binary (WRAY 15-327, Gaia DR3) whose link to the nebula is unclear (Chornay & Walton 2022) and is not claimed. NED, OpenAlex and Zenodo were not queried by hand; CDS Strasbourg was down, so SIMBAD and VizieR were read from mirrors. Corrected 2026-12-19: H 1-7''s period is in Gaia DR4''s vari_short_timescale table; see Corrections.'
reported_to: not yet
---

## Evidence

**The search.** I took the 2,117 central stars in Chornay & Walton (2021), matched 2,030 to Gaia DR4, and pulled each one's Gaia DR4 epoch photometry and ZTF light curve. 782 stars had enough data in both surveys. The rules were written down before any periodogram was run (`PREREGISTRATION.md`): a star passes only if one of the top three Lomb-Scargle peaks in Gaia G and one of the top three in ZTF g or r fall at the same frequency (or a 2:1 harmonic) within 0.001 cycles/day, both with false-alarm probability below 1e-2 and one below 1e-4, and both survive 1,000 shuffles of the magnitudes.

**Result.** 38 stars passed the frequency match; 33 also passed the shuffle test. 29 of the 33 are already known (25 close binaries in D. Jones's list, two cool-companion rotators, K 1-6 and TS 1). 4 are not in any list I could find.

**Blind benchmark.** 48 known close binaries had usable data in both surveys. With their periods hidden, 28 passed the frequency match and 25 passed the full rule (52%), every one at the published period or its 2:1 harmonic. 0 came out at a wrong period. The misses are mostly low-amplitude systems first found with Kepler or TESS.

**Shuffled-pair null.** Pairing each star's Gaia peaks with another star's ZTF peaks, ten times over, gave [1, 3, 1, 1, 0, 2, 1, 0, 1, 1] passes of the frequency match: 1.1 on average against 38 real. So about one of the 38 is a chance match, before the shuffle test. One star not in any list, PHR J1726-2117, passed the match and then failed the shuffle test (Gaia permutation FAP 0.09). It is not claimed.

**Field-star null.** For each target I took the nearest Gaia DR4 star 20 to 120 arcsec away with G within 0.5 mag and ran the same code. 7 of 707 passed the full rule (1.0%), 3 of them with periods under a day. Central stars pass at 33 of 782 (4.2%). Ordinary field variables exist at the 1% level, so each claim rests on the Gaia source being the true central star (see Confidence).

**Southern extension with TESS (Amendment 3, frozen before the TESS data were pulled).** 145 stars had a strong Gaia-only period and no usable ZTF data. For the 91 of them with periods under 1.2 d and TESS coverage I made TESS full-frame light curves (up to four sectors each) and asked whether the Gaia frequency stands out against 1,000 nearby control frequencies (p ≤ 0.005) in at least two sectors, with the TESS flux maximum where the Gaia ephemeris predicts. 23 passed. Blind benchmark: 15 of 22 known binaries with the right Gaia period passed. 4 unlisted stars passed: Hen 2-112, PHR J1007-5304 and H 1-7 are claimed here; BRAN 229 is a known eclipsing binary and is not. The same test on 29 field comparison stars with "strong" Gaia-only periods passed 1. All three new stars pass in 4 of 4 sectors, and their Gaia light curves survive 1,000 shuffles (FAP ≤ 0.001).

**Kill tests on the four Gaia+ZTF stars** (all four pass all five; the three TESS stars pass the first four, and TESS is their independent survey):

- *Neighbours.* No Gaia DR4 source within 10 arcsec shows the period (highest power at the candidate frequency 0.35, against 0.66 to 0.99 for the candidates). Hen 2-112 and H 1-7 sit in compact nebulae that Gaia breaks into a dozen or more faint spurious sources; none carries the period.
- *Scan angle.* Adding Gaia scan-angle terms changes the fitted amplitude by 5% or less; scan angle alone explains under 22% of the variance in every case (all seven).
- *Split halves.* Each survey's first and second half give the same phase, within errors, for all seven (H 1-7's Gaia amplitude differs between halves, 0.093 ± 0.009 against 0.065 ± 0.008 mag, as expected when a double-humped curve is fitted with one sinusoid).
- *Second method.* Phase-dispersion minimisation, which shares no code with the Lomb-Scargle path, returns the same periods for six stars and twice the period for H 1-7 (0.10735 d).
- *Third survey.* Pan-STARRS1 DR2 detections from 2010-2014 were not used to find anything. For PTB 31 and Pa 50 they fall on the Gaia+ZTF ephemeris: chi-square drops from 827 to 90 (PTB 31, 26 points in i and z) and from 272 to 102 (Pa 50, 43 points in g r i z), and only 0.6% and 1.8% of nearby trial frequencies do as well. For IPHASX J190319.0+142524 (22 points, 12% of trial frequencies do as well) and SaSt 3-166 (bright nebula, 9%) Pan-STARRS1 decides nothing.

## Measured

| Nebula | PN G | Gaia DR4 source | G | Period (d) | T0, max light (BJD) | Gaia G semi-amp (mag) | Second survey | Second-survey phase offset from the Gaia ephemeris (cycles) |
|---|---|---|---|---|---|---|---|---|
| PTB 31 | 011.0-02.9 | 4091282148480443648 | 19.43 | 0.9754824 ± 3.9e-06 | 2457978.8057 | 0.324 | ZTF | ZTF r:+0.018 |
| SaSt 3-166 | 014.9-03.1 | 4096653198454533888 | 17.44 | 0.3907631 ± 2.6e-06 | 2458160.2741 | 0.045 | ZTF | ZTF g:-0.051; r:-0.031 |
| Pa 50 | 035.9-02.9 | 4267584719119811968 | 20.34 | 0.2249532 ± 4.5e-07 | 2458366.6319 | 0.208 | ZTF | ZTF g:-0.011; r:+0.013 |
| IPHASX J190319.0+142524 | 047.1+03.9 | 4506633764087096704 | 20.62 | 0.2133701 ± 4.6e-07 | 2457903.4262 | 0.39 | ZTF | ZTF r:+0.036 |
| Hen 2-112 | 319.2+06.8 | 5895030978161528192 | 18.42 | 1.0501967 ± 6.5e-06 | 2458184.3239 | 0.325 | TESS | TESS S011:-0.004; S038:+0.003; S065:-0.017; S099:+0.016 |
| PHR J1007-5304 | 279.6+02.2 | 5356821582547892352 | 18.67 | 1.1808216 ± 3.7e-06 | 2457884.4383 | 0.288 | TESS | TESS S009:-0.009; S010:-0.002; S036:+0.012; S037:+0.020 |
| H 1-7 | 345.2-01.2 | 5965810351256669952 | 17.03 | 0.0536754 ± 1.2e-07 | 2457596.5192 | 0.083 | TESS | TESS S012:-0.075; S039:-0.107; S066:-0.121; S093:-0.098 |

Times are barycentric. Period errors come from a sinusoid fit with errors rescaled to reduced chi-square 1. Sky positions (ICRS, Gaia DR4, degrees): PTB 31 275.224316, -20.803432; SaSt 3-166 277.296927, -17.453654; Pa 50 286.880956, 1.305992; IPHASX J190319.0+142524 285.8293, 14.423469; Hen 2-112 220.128876, -52.582478; PHR J1007-5304 151.800813, -53.079029; H 1-7 257.614091, -41.880405.

For H 1-7 the listed period is the photometric one; the light curve folded on twice that (0.1073508 d) shows minima of unequal depth (about 17.05 and 17.17 mag), and TESS shows peaks at both 18.63 and 9.31 cycles/day in every sector.

ZTF amplitudes are lower limits where the nebula or a neighbour adds light to the ZTF aperture (PTB 31 has a G = 17.6 star 2.9 arcsec away; SaSt 3-166 sits in a bright compact nebula).

## Inferred

- **Hen 2-112 and PHR J1007-5304: heated companions.** Near-sinusoidal curves of 0.65 and 0.58 mag peak to peak (shape terms 0.052 ± 0.016 and 0.005 ± 0.007) with periods close to one day, which is why ground-based surveys would miss them. The listed periods are most likely the orbital periods.
- **H 1-7: a 2.58-hour binary.** Unequal minima point to an orbital period of 0.1073508 d, with eclipses or ellipsoidal distortion. That would make it one of the shorter-period central binaries known.
- **PTB 31 and IPHASX J190319.0+142524: heated companions.** Their light curves have peaked maxima and broad minima (second-harmonic shape term -0.073 ± 0.013 and -0.11 ± 0.051), like the known irradiated systems in this sample (-0.05 to +0.03). PTB 31's amplitude grows to the red (Pan-STARRS1 z above i), which fits a cool companion heated by a hot star and argues against a pulsating star, the class Gaia's multiclass classifier favours. If so, the listed periods are the orbital periods.
- **Pa 50 and SaSt 3-166: ellipsoidal or contact-like.** Flat maxima and sharp minima (0.116 ± 0.043 and 0.305 ± 0.068) match known systems whose true orbital period is twice the photometric one (Hen 2-428, Abell 41, JaSt 2-4). The orbital periods are then probably 0.4499064 d and 0.7815262 d. This is an inference from light-curve shape alone.
- No masses, radii or inclinations are claimed.

## Confidence

Judgment calls, except where a number is given.

- That the seven are periodic variables at the listed periods: high. Two independent surveys, a shuffle test, split halves and a second method agree; for PTB 31 and Pa 50 a third survey agrees too.
- That each variable is the central star: this depends on Chornay & Walton's match reliability (0.986, 0.999, 0.68, 0.945 for PTB 31, IPHASX J190319.0+142524, Pa 50, SaSt 3-166). Taking those at face value with the measured pass rates (0.4% for field stars under one day, 4.2% for central stars) gives a chance of a field interloper of roughly 0.1%, 0.02%, 5% and 0.6%. The three TESS stars have reliabilities 0.963, 0.92 and 0.991 (Hen 2-112, PHR J1007-5304, H 1-7); the field-star pass rate for the TESS test is 1 of 29. Pa 50 is the weak one: its nebula is only a "likely" planetary nebula and a field contact binary is not ruled out, though the star is blue in Pan-STARRS1 images, which a reddened contact binary at G = 20.3 would not be.
- That they are binaries rather than rotators or pulsators: likely but not shown. No spectra or radial velocities exist.

## Left out

- PHR J1726-2117 (0.3026 d): passed the frequency match, failed the shuffle test. Dropped.
- 145 stars show a strong Gaia-only period but have no usable ZTF data, mostly south of declination -31. They are listed in `tier_b_gaia_only_not_claimed.csv`; only those that passed the TESS test are claimed. The field-star null shows why: 6.6% of comparison stars also show a "strong" Gaia-only peak, many at 12 or 16 cycles/day, harmonics of Gaia's 6-hour spin.
- A Pan-STARRS1 test of that list (Amendment 2, frozen before the data were pulled) tested 38 stars; 4 passed, all known binaries (Hf 2-2, Abell 65, Abell 63, Kn 124). The best unlisted star, PTB 19 (1.688 d), reached p = 0.0045 against a threshold of 0.002 and is not claimed.
- Stars with fewer than 30 Gaia G points or fewer than 50 ZTF points in a band were not searched. No eclipse (box) search was run, so binaries that show only narrow eclipses are missed.
- BRAN 229 (0.306 d) passed the TESS test but is a known eclipsing binary with an unclear link to its nebula. Not claimed.
- Gaia-only periods longer than 1.2 d were not tested in TESS (the detrending removes them).
- The planned NOIRLab DECam check for southern stars could not be run: the Data Lab service was down on 2026-12-14.

## Open questions

- Spectra: emission lines from a heated companion (C III, N III) and radial-velocity curves would settle the binary nature and the true orbital periods of Pa 50 and SaSt 3-166.
- Multi-colour light curves from one telescope, to measure how amplitude changes with wavelength (rises to the red for heating, flat for ellipsoidal).
- Is Pa 50 a true planetary nebula, and is this star its nucleus?
- PTB 19 (1.688 d, Gaia only) and the Gaia-only periods longer than 1.2 d need a second survey. Is BRAN 229's 0.306-d eclipsing binary tied to the nebula?

## Reproduce

Code, frozen rules and tables are in `findings/code/gaia-dr4-ztf-pn-binary-central-stars/`. `README.md` lists the commands in order; `22_package.py` writes every number on this page into `summary.json`. Python 3.14, astropy 8.0.3, finufft 2.6.0. The periodogram code was checked against astropy's `LombScargle(fit_mean=True)` to 1e-9.

## Corrections

- 2026-12-19: Gaia DR4's `vari_short_timescale` table already gives H 1-7 a period of 0.053675 d, the same as mine. My check of the Gaia DR4 variability tables missed that table, so the Known check line "No earlier period ... for any of the seven" was wrong for H 1-7: its photometric period is Gaia DR4's, and what this entry adds for it is the TESS confirmation, the unequal minima and the link to the nebula. The same table lists Hen 2-112 (0.0802 d) and PHR J1007-5304 (0.0145 d) with periods unrelated to mine. Gaia DR4's `vari_classifier_feature` table also lists a Lomb-Scargle frequency matching my period for all seven stars: it comes from the same Gaia photometry and is a classifier input, not a vetted period, so the independent evidence here is the second survey.
