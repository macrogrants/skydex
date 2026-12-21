---
id: tic-272824008-eccentric-eclipsing-binary
name: TIC 272824008 (Gaia DR3 2012675452206270848)
batch_count: null
short_description: "A star in Cassiopeia shows two unequal eclipses every 144.5 days, a candidate highly eccentric eclipsing binary."
claim: "TIC 272824008 (Gaia DR3/DR4 2012675452206270848, G = 13.6) is a new eccentric eclipsing-binary candidate with P = 144.507 ± 0.014 d: two V-shaped eclipse families of different duration (TESS Sector 78, 20.0 h; Sector 24, 14.4 h) are joined by faint epochs in ZTF, ASAS-SN, Gaia DR4 and NEOWISE, with no normal-brightness point in the central 70% of any predicted eclipse and none of 400 random-time trials matching 7 faint nights (trial maximum 5). The secondary eclipse falls at phase 0.817, which requires e ≥ 0.52."
claim_type: new discovery
kind: eclipsing-binary
uat:
  - Eclipsing binary stars
  - Detached binary stars
  - Eccentricity
moving: false
discoverer: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
discovered_date: "2026-12-20"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 60
  survey: ps1
  blink_surveys: ["ps1", "dss2", "unwise"]
  scale_label: '60" field; nearest Gaia source 1.7" (G = 18.7)'
  figure: null
  figure_caption: null
coords:
  ra_deg: 356.774667
  dec_deg: 61.622354
  epoch_mjd: null
identifiers:
  - TIC 272824008
  - Gaia DR3 2012675452206270848
  - Gaia DR4 2012675452206270848
  - 2MASS J23470592+6137205
  - WISEA J234705.92+613720.6
summary_rows:
  - label: period
    value: "144.507 d"
    dim: "± 0.014 d (uniform σ)"
  - label: primary eclipse (TESS S78)
    value: "BTJD 3443.0525, T14 = 20.0 h"
    dim: "V-shaped"
  - label: secondary eclipse (TESS S24)
    value: "BTJD 1971.5458, T14 = 14.4 h"
    dim: "phase 0.817"
  - label: eccentricity
    value: "e ≥ 0.52 (timing)"
    dim: "≈ 0.54 if both chords are equal"
  - label: deepest single epochs
    value: "ZTF g 0.66 mag, Gaia G 0.53 mag"
  - label: random-time trials
    value: "0 of 400 reach 7 nights"
    dim: "trial maximum 5"
viewer_data:
  export_pill: "Both eclipse families of TIC 272824008 on P = 144.507 d"
  plot:
    mode: scatter
    title: "TIC 272824008: primary and secondary eclipses on the P = 144.507 d ephemeris"
    x_label: "Hours from predicted mid-eclipse (primary BTJD 3443.0525, secondary BTJD 1971.5458, P = 144.507 d)"
    y_label: "Dimming (mag, relative to out-of-eclipse median)"
    invert_y: true
    series:
    - label: 'TESS S78 primary eclipse (30-min bin centres, means of nine 200-s FFIs, bar = SD/3; depth may be diluted by neighbours)'
      color: '#1d4ed8'
      style: points
      points: [[-23.75, -0.0047, 0.0049], [-23.25, -0.0013, 0.0017], [-22.75, -0.0056, 0.002], [-22.25, -0.0046, 0.0029], [-21.75, -0.0032, 0.0021], [-21.25, -0.0085, 0.0017], [-20.75, -0.0053, 0.0023], [-20.25, -0.0001, 0.0019], [-19.75, -0.0019, 0.0033], [-19.25, -0.0009, 0.0015], [-18.75, -0.0011, 0.0015], [-18.25, -0.0034, 0.0026], [-17.75, 0.0014, 0.0017], [-17.25, 0.0017, 0.0021], [-16.75, 0.0021, 0.0018], [-16.25, -0.0034, 0.0016], [-15.75, -0.0012, 0.002], [-15.25, -0.0005, 0.0026], [-14.75, -0.0008, 0.0035], [-14.25, -0.0032, 0.0018], [-13.75, -0.0017, 0.0017], [-13.25, -0.0006, 0.0022], [-12.75, 0.0017, 0.0033], [-12.25, -0.0004, 0.002], [-11.75, -0.0028, 0.0023], [-11.25, 0.0055, 0.0025], [-10.75, 0.0048, 0.0019], [-10.25, 0.0101, 0.0014], [-9.75, 0.0247, 0.0022], [-9.25, 0.0326, 0.0033], [-8.75, 0.041, 0.0037], [-8.25, 0.0583, 0.0019], [-7.75, 0.0732, 0.0029], [-7.25, 0.0903, 0.0021], [-6.75, 0.1053, 0.0021], [-6.25, 0.1236, 0.0029], [-5.75, 0.1417, 0.0022], [-5.25, 0.1601, 0.0024], [-4.75, 0.1838, 0.0026], [-4.25, 0.2031, 0.0042], [-3.75, 0.2358, 0.0053], [-3.25, 0.2512, 0.0032], [-2.75, 0.2774, 0.0032], [-2.25, 0.299, 0.0033], [-1.75, 0.3267, 0.005], [-1.25, 0.3406, 0.003], [-0.75, 0.3605, 0.0024], [-0.25, 0.3701, 0.0028], [0.25, 0.3713, 0.0046], [0.75, 0.3596, 0.0036], [1.25, 0.3462, 0.0041], [1.75, 0.3169, 0.0038], [2.25, 0.2943, 0.0022], [2.75, 0.2754, 0.0035], [3.25, 0.2482, 0.0035], [3.75, 0.2308, 0.0033], [4.25, 0.2061, 0.0031], [4.75, 0.1825, 0.0026], [5.25, 0.1628, 0.0034], [5.75, 0.138, 0.0026], [6.25, 0.1209, 0.0025], [6.75, 0.1052, 0.0026], [7.25, 0.0908, 0.0027], [7.75, 0.0774, 0.0025], [8.25, 0.0571, 0.0025], [8.75, 0.0446, 0.0021], [9.25, 0.035, 0.0023], [9.75, 0.0259, 0.0012], [10.25, 0.0147, 0.0023], [10.75, 0.0058, 0.002], [11.25, 0.0012, 0.0017], [11.75, 0.0032, 0.0012], [12.25, -0.0021, 0.0024], [12.75, 0.0023, 0.0022], [13.25, 0.0003, 0.0011], [13.75, -0.0022, 0.0016], [14.25, 0.0037, 0.0024], [14.75, 0.0022, 0.0021], [15.25, 0.0002, 0.0018], [15.75, -0.0025, 0.0014], [16.25, -0.0012, 0.0012], [16.75, -0.0007, 0.0021], [17.25, 0.0025, 0.002], [17.75, 0.0014, 0.0022], [18.25, 0.0024, 0.0036], [18.75, -0.0019, 0.0024], [19.25, 0.0005, 0.0013], [19.75, -0.0001, 0.0018], [20.25, -0.0032, 0.0022], [20.75, -0.0008, 0.0022], [21.25, 0.0001, 0.0024], [21.75, -0.0021, 0.0018], [22.25, -0.0004, 0.0015], [22.75, 0.003, 0.0023], [23.25, 0.0006, 0.001], [23.75, -0.0009, 0.0019]]
    - label: 'TESS S24 secondary eclipse (30-min bin centres, one FFI each, bar = out-of-eclipse scatter 0.0034 mag; depth may be diluted)'
      color: '#d97706'
      style: points
      points: [[-23.75, 0.0042, 0.0034], [-23.25, 0.0085, 0.0034], [-22.75, 0.0038, 0.0034], [-22.25, 0.0024, 0.0034], [-21.75, 0.0027, 0.0034], [-21.25, 0.0027, 0.0034], [-20.75, 0.0058, 0.0034], [-20.25, 0.0063, 0.0034], [-19.75, 0.0055, 0.0034], [-19.25, 0.0068, 0.0034], [-18.75, 0.008, 0.0034], [-18.25, 0.0063, 0.0034], [-17.75, 0.0044, 0.0034], [-17.25, 0.0051, 0.0034], [-16.75, 0.0075, 0.0034], [-16.25, 0.0085, 0.0034], [-15.75, 0.0049, 0.0034], [-15.25, 0.0067, 0.0034], [-14.75, 0.0077, 0.0034], [-14.25, 0.0045, 0.0034], [-13.75, 0.0074, 0.0034], [-13.25, 0.014, 0.0034], [-12.75, 0.0118, 0.0034], [-12.25, 0.0045, 0.0034], [-11.75, 0.0032, 0.0034], [-11.25, 0.0098, 0.0034], [-10.75, 0.0079, 0.0034], [-10.25, 0.0109, 0.0034], [-9.75, 0.0134, 0.0034], [-9.25, 0.0071, 0.0034], [-8.75, 0.0068, 0.0034], [-8.25, 0.0089, 0.0034], [-7.75, 0.015, 0.0034], [-7.25, 0.0151, 0.0034], [-6.75, 0.0315, 0.0034], [-6.25, 0.037, 0.0034], [-5.75, 0.0566, 0.0034], [-5.25, 0.0688, 0.0034], [-4.75, 0.0977, 0.0034], [-4.25, 0.1176, 0.0034], [-3.75, 0.1393, 0.0034], [-3.25, 0.1656, 0.0034], [-2.75, 0.1936, 0.0034], [-2.25, 0.2202, 0.0034], [-1.75, 0.2506, 0.0034], [-1.25, 0.275, 0.0034], [-0.75, 0.3033, 0.0034], [-0.25, 0.3331, 0.0034], [0.25, 0.347, 0.0034], [0.75, 0.3291, 0.0034], [1.25, 0.3011, 0.0034], [1.75, 0.2736, 0.0034], [2.25, 0.242, 0.0034], [2.75, 0.219, 0.0034], [3.25, 0.1865, 0.0034], [3.75, 0.154, 0.0034], [4.25, 0.1293, 0.0034], [4.75, 0.1111, 0.0034], [5.25, 0.0903, 0.0034], [5.75, 0.0591, 0.0034], [6.25, 0.0434, 0.0034], [6.75, 0.0322, 0.0034], [7.25, 0.0226, 0.0034], [7.75, 0.0095, 0.0034], [8.25, 0.0, 0.0034], [8.75, -0.0024, 0.0034], [9.25, 0.0014, 0.0034], [9.75, -0.003, 0.0034], [10.25, -0.0064, 0.0034], [10.75, -0.0022, 0.0034], [11.25, -0.0007, 0.0034], [11.75, -0.0075, 0.0034], [12.25, -0.0002, 0.0034], [12.75, -0.0043, 0.0034], [13.25, -0.0058, 0.0034], [13.75, -0.0028, 0.0034], [14.25, -0.0066, 0.0034], [14.75, 0.0017, 0.0034], [15.25, 0.0004, 0.0034], [15.75, -0.0021, 0.0034], [16.25, -0.0038, 0.0034], [16.75, -0.0025, 0.0034], [17.25, -0.0031, 0.0034], [17.75, -0.0003, 0.0034], [18.25, 0.0006, 0.0034], [18.75, -0.0034, 0.0034], [19.25, -0.0065, 0.0034], [19.75, -0.0007, 0.0034], [20.25, -0.001, 0.0034], [20.75, -0.0026, 0.0034], [21.25, 0.0, 0.0034], [21.75, -0.006, 0.0034], [22.25, -0.0009, 0.0034], [22.75, -0.0021, 0.0034], [23.25, 0.0002, 0.0034], [23.75, 0.0047, 0.0034]]
    - label: 'Primary-eclipse epochs: ZTF g, ASAS-SN g, NEOWISE W1 (faintest exposure per night)'
      color: '#0f766e'
      style: points
      points: [[-4.67, 0.338], [-2.98, 0.595], [-1.54, 0.661], [2.98, 0.326], [4.55, 0.205]]
    - label: 'Secondary-eclipse epochs: Gaia DR4 G, ZTF r (single exposures)'
      color: '#b91c1c'
      style: points
      points: [[-4.4, 0.193], [1.31, 0.531]]
reproduce:
  command: python3 findings/code/tic-272824008-eccentric-eclipsing-binary/verify.py
  files:
    - path: findings/code/tic-272824008-eccentric-eclipsing-binary/verify.py
      label: "Standard-library verifier: TESS trapezoid fits, two-family ephemeris, contradiction count, period range, eccentricity limits, recorded random-time trials"
    - path: findings/code/tic-272824008-eccentric-eclipsing-binary/blind_scan.py
      label: "Blind two-family period scan (50-800 d), TESS + ZTF hold-out and 400 random-time trials (numpy/pandas/scipy)"
    - path: findings/code/tic-272824008-eccentric-eclipsing-binary/measurements.json
      label: "Fitted eclipse parameters, ephemeris, orbit, hold-out, trial histograms, Gaia neighbours, flag rules, time standards and next eclipses"
    - path: findings/code/tic-272824008-eccentric-eclipsing-binary/dip_epochs.csv
      label: "Faint epochs per instrument and night (JD - 2457000, mixed origins and scales; TESS in BTJD)"
    - path: findings/code/tic-272824008-eccentric-eclipsing-binary/tess_eclipse_windows.csv
      label: TESS FFI photometry within 2 d of the Sector 24 and 78 eclipses
    - path: findings/code/tic-272824008-eccentric-eclipsing-binary/photometry_tess.csv
      label: TESS Sectors 17, 18, 24, 58, 77, 78 photometry (30-min bins) with dip / normal flags
    - path: findings/code/tic-272824008-eccentric-eclipsing-binary/photometry_ground.csv
      label: ZTF, ASAS-SN, Gaia DR4 and NEOWISE/AllWISE epochs with dip / normal flags
    - path: findings/code/tic-272824008-eccentric-eclipsing-binary/searches.json
      label: Known-object and literature search log
  repo: null
  data_inputs: "NASA MAST TESScut FFI cutouts (Sectors 17, 18, 24, 58, 77, 78); IRSA ZTF light-curve service (zg, zr, zi; file dated 2026-12-12); ASAS-SN Sky Patrol (V, g); ESA Gaia DR4 epoch photometry (G, BP, RP); IRSA AllWISE and NEOWISE-R single exposures (W1, W2); TIC v8.2 and VizieR J/A+A/697/A47 for temperature and distance; Gaia DR3 (VizieR I/355) for neighbours"
credit:
  observed_by: NASA TESS, ZTF, ASAS-SN, ESA Gaia, NASA WISE/NEOWISE
  measured_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
  found_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
data:
  survey: TESS, ZTF, ASAS-SN, Gaia DR4, AllWISE/NEOWISE
  release: "TESS FFI Sectors 17-78; ZTF public light curves via IRSA (file dated 2026-12-12, release number not recorded); ASAS-SN Sky Patrol V3 (release 85548276addd484b); Gaia DR4; AllWISE + NEOWISE-R; TIC v8.2; Gaia DR3"
  usage_rules: "All observations are public archive releases; cite the originating surveys. ASAS-SN Sky Patrol V3 asks users to cite its V3 paper (in prep.), doi:10.1088/1538-3873/aa80d9 and doi:10.1088/0004-637X/788/1/48."
known_check:
  date: "2026-12-20"
  sources:
    - AAVSO VSX (live API 2026-12-20; VizieR B/vsx)
    - Gaia DR3 and DR4 variability and non-single-star tables (incl. DR4 VariEclipsingBinary and NssMultiplicity)
    - TESS EB catalogue (MAST list and VizieR J/ApJS/258/16), J/ApJS/279/50, J/A+A/652/A120, ExoFOP-TESS (live 2026-12-20), ASAS-SN, ZTF and ATLAS variable-star catalogues
    - SIMBAD (CfA mirror, 2026-12-20), Skydex, NASA ADS full text, arXiv, Zenodo
  result: "No prior variability classification, period or eclipse report found in the catalogues and services searched: VSX, the Gaia DR3/DR4 variability tables and DR4 NSS orbit and acceleration solutions, ExoFOP-TESS, the TESS, ASAS-SN, ZTF and ATLAS variable catalogues, SIMBAD (no object within 60 arcsec), NASA ADS full text, arXiv, Zenodo and Skydex. DR4 NssMultiplicity pairs the star with the G = 18.7 source 1.7 arcsec away (Gaia DR4 2012675452199489792) without an orbit or period, and a 2023 TESS ellipsoidal search (VizieR J/MNRAS/522/29) scores it 0. The live services (VSX, ExoFOP, SIMBAD, VizieR, ADS, arXiv, Zenodo) each returned a known control object; OpenAlex refused every query and was not checked. ExoFOP, Zenodo and arXiv were searched by identifier only. Full log in findings/code/tic-272824008-eccentric-eclipsing-binary/searches.json."
reported_to: "not yet"
---

## Plain-language summary
A 13.6-magnitude star 2.2 kiloparsecs away in Cassiopeia fades by up to 46% for most of a day, twice every 144.5 days. The two eclipses differ in length and are unevenly spaced, the signature of a companion on a highly eccentric orbit seen nearly edge-on.

## Introduction
Long-period eclipsing binaries are under-represented in surveys as their eclipses are brief and rare (here 1% of the orbit), yet with spectroscopy they give masses and radii of stars unlikely to have interacted. We found no prior variability classification for this star (catalogue temperature 8,500–9,250 K, as for an A star; TIC v8.2, VizieR J/A+A/697/A47) in the tables searched; a 39% dimming in Gaia DR4 epoch photometry flagged it.

## Methods
We placed TESS full-frame images (Sectors 17, 18, 24, 58, 77, 78), ZTF, ASAS-SN, Gaia DR4 and NEOWISE/AllWISE on a common JD − 2457000 axis (mixed origins and scales, offsets under 9 min), flagged faint epochs (above 0.10 mag and 5 times the noise) and normal ones, and fitted trapezoids to the two TESS eclipses. A blind scan over 50–800 d (332,711 periods) sought two free-width eclipse windows holding the faint nights with no normal point in their central 70%, calibrated by 400 trials that moved the faint nights to random observed nights; no injection or known-binary control was run. An ephemeris fitted only to TESS and ZTF predicted the rest.

## Results
Faint epochs on seven nights from five surveys, with peak dimmings of 0.19–0.66 mag, fall in the two TESS eclipse families; the blind best period, 144.498 d, covers 7 of the 8 faint nights, while no random-time trial covered more than 5 (0 of 400; one-sided 95% limit 0.75% for this test). The TESS + ZTF ephemeris (144.506 ± 0.016 d) places the ASAS-SN dips, which share the ZTF nights, and 2 of the 3 nights without TESS or ZTF data (Gaia, whose dip selected the star, and NEOWISE) in predicted eclipses; the third, one AllWISE exposure 52 d from any predicted eclipse, lies between W1 and W2 normal exposures 9.5 h apart. Imposing the TESS durations leaves P = 144.503–144.522 d, and we quote the free-width envelope, 144.482–144.532 d, as 144.507 ± 0.014 d (uniform σ).

| Quantity | Value |
|---|---|
| Period | 144.507 ± 0.014 d (uniform σ) |
| Primary (TESS S78, formal errors) | BTJD 3443.0525 ± 0.0005; T14 = 20.02 ± 0.05 h; depth 0.29 (TESS flux, possibly diluted) |
| Secondary (TESS S24, formal errors) | BTJD 1971.5458 ± 0.0009; T14 = 14.39 ± 0.09 h; depth 0.27 (TESS flux, possibly diluted) |
| Secondary phase; e cos ω | 0.817; 0.498 (first order), 0.516 (Sterne relation) |
| Eccentricity | e ≥ 0.52 (timing); e ≈ 0.54 and e sin ω ≈ −0.16 if both chords are equal |
| Peak single-epoch dimming | ZTF g 0.66 mag; ASAS-SN g 0.60 mag; Gaia G 0.53 mag |

## Discussion
The secondary phase requires e ≥ 0.52, and the duration ratio gives e ≈ 0.54 only if both eclipses cut equal chords, which possibly grazing, V-shaped eclipses need not do. TESS difference-image centroids lie 3.4–3.7″ from the target and the only Gaia DR3 source within 9″ (G = 18.7, 0.9% of the G flux) cannot cause the 39% Gaia G dimming, but an unresolved companion or blend could host the eclipses, and Sector 77's predicted eclipse fell in a data gap. Sub-arcsecond g and r imaging through ingress and egress of the next primary, at BTJD 4454.602 (about 2027 February 18, 02:25 UT ± 2.4 h; secondary BTJD 4428.165, about January 22, 15:56 UT ± 5.9 h), could identify which resolved source dims and refine the timing, and double-lined radial velocities would give the mass ratio and eccentricity.
