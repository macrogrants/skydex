---
id: tess-ztf-p9c0002
name: P9c0002
short_description: "About 170 km object in Neptune's 3:2 resonance: found in TESS, seen in a 2017 CFHT image and seven ZTF seasons"
subtitle: "TNO candidate · a = 39.85 AU · e = 0.226 · i = 29.01 deg · TESS 2020, 2022 + CFHT 2017 + ZTF 2018-2025"
claim: "Candidate trans-Neptunian object (P9c0002) found by an AI-run blind shift-and-stack search of NASA TESS full-frame images (sectors 20 and 47) and recovered in stacks of 406 public ZTF r-band difference images from April 2018 to March 2025 and as a point source in a single archival CFHT MegaCam exposure of 2017-12-26, 0.18\" from the position predicted by the ZTF-only orbit. One N-body orbit fits the CFHT position and 27 ZTF stack positions over 7.0 years with an rms of 0.13\": a = 39.85 AU, e = 0.226, i = 29.01 deg, q = 30.8 AU, in Neptune's 3:2 resonance. r = 21.9, H_r ~ 6.8, roughly 125 to 240 km across."
claim_type: new discovery
kind: trans-neptunian-object
moving: true
discoverer: "Apple Lamps (@AppleLamps), with Claude (Anthropic)"
discovered_date: "2026-12-10"
viewer: solar-orbit
coords:
  ra_deg: 121.716417
  dec_deg: 49.220323
  epoch_mjd: 58113.501472
identifiers:
  - P9c0002
images:
  crosshair: false
  cutouts:
    - src: findings/assets/tess-ztf-p9c0002/cfht_2017_12_26.webp
      label: "CFHT MegaCam r · 2017-12-26 · single 140 s exposure · 10\" field · streak at top is a cosmic ray"
      crosshair: [0.5, 0.5]
    - src: findings/assets/tess-ztf-p9c0002/ztf_2020_21.webp
      label: "ZTF r · 2020-21 · 78 exposures co-added along the orbit · S/N 23 · 61\" field"
      crosshair: [0.5, 0.5]
    - src: findings/assets/tess-ztf-p9c0002/ztf_2020_21_control.webp
      label: "ZTF r · 2020-21 · same 78 exposures, each shifted 9-20\" at random · empty"
    - src: findings/assets/tess-ztf-p9c0002/ztf_2018_19.webp
      label: "ZTF r · 2018-19 · 44 exposures · S/N 16"
      crosshair: [0.5, 0.5]
    - src: findings/assets/tess-ztf-p9c0002/ztf_2019_20.webp
      label: "ZTF r · 2019-20 · 62 exposures · S/N 17"
      crosshair: [0.5, 0.5]
    - src: findings/assets/tess-ztf-p9c0002/ztf_2021_22.webp
      label: "ZTF r · 2021-22 · 28 exposures · S/N 11"
      crosshair: [0.5, 0.5]
    - src: findings/assets/tess-ztf-p9c0002/ztf_2022_23.webp
      label: "ZTF r · 2022-23 · 60 exposures · S/N 15"
      crosshair: [0.5, 0.5]
    - src: findings/assets/tess-ztf-p9c0002/ztf_2023_24.webp
      label: "ZTF r · 2023-24 · 78 exposures (script download) · S/N 17 · position predicted from 2018-2023"
      crosshair: [0.5, 0.5]
    - src: findings/assets/tess-ztf-p9c0002/ztf_2024_25.webp
      label: "ZTF r · 2024-25 · 48 exposures (script download) · S/N 12 · position predicted from 2018-2023"
      crosshair: [0.5, 0.5]
  cutout_label: "CFHT single exposure (10\"), then ZTF r difference images co-added along the orbit (S/N maps, 61\") · N up, E left"
  fov_arcsec: 61
summary_rows:
  - label: orbit
    value: "a 39.85 AU · e 0.226 · i 29.01 deg"
    dim: "q 30.8 AU · Q 48.9 AU · P ~ 252 yr · 3:2 with Neptune"
  - label: data
    value: "TESS 2020, 2022 · CFHT 2017 · ZTF 2018-2025"
    dim: "1 CFHT exposure · 406 ZTF exposures in 27 stacks · rms 0.13\""
  - label: brightness
    value: "r = 21.86 +/- 0.06 (CFHT) · H_r ~ 6.8 +/- 0.2"
    dim: "about 170 km at albedo 0.08, 125 km at 0.15"
  - label: stack S/N
    value: "52 in one CFHT exposure · 43 in ZTF stacks · 12 per TESS sector"
    dim: "ZTF scrambled-offset controls: 5.1 at most"
  - label: known check
    value: "no known object within 1.6' at eight epochs"
    dim: "MPChecker, JPL, SkyBoT, MPC ITF · 2026-12-10"
viewer_data:
  export_pill: "a = 39.85 AU · e = 0.226 · i = 29.01 deg · H_r ~ 6.8"
  el:
    a: 39.85255
    e: 0.22626
    i: 29.01341
    node: 2.09569
    peri: 61.61832
    M0: 40.86799
    n: 0.0039176
    epoch: 2461000.5
  obs_jd:
    - 2458114.001472
    - 2458440.931826
    - 2458466.362002
    - 2458521.787564
    - 2458783.151009
    - 2458855.71225
    - 2458870.32282
    - 2458951.29179
    - 2458967.764321
    - 2459195.969411
    - 2459222.57302
    - 2459228.722406
    - 2459240.216191
    - 2459259.536663
    - 2459524.179368
    - 2459593.40442
    - 2459609.883753
    - 2459905.972545
    - 2459932.322727
    - 2459947.123686
    - 2459987.383455
    - 2460272.474122
    - 2460310.580058
    - 2460326.158762
    - 2460346.173002
    - 2460354.072697
    - 2460362.323009
    - 2460630.617803
    - 2460650.976955
    - 2460684.662596
reproduce:
  command: "python3 findings/code/tess-ztf-p9c0002/p9c0002.py stack 2020-11-20 2021-03-05"
  files:
    - path: findings/code/tess-ztf-p9c0002/p9c0002.py
      label: "Orbit fit, ephemeris, and ZTF download-and-stack with controls (one file)"
    - path: findings/code/tess-ztf-p9c0002/astrometry.csv
      label: "CFHT single-exposure position and 27 ZTF stack positions, with residuals"
    - path: findings/code/tess-ztf-p9c0002/ztf_season_stats.json
      label: "Per-season stack S/N, odd/even split, per-image statistics, control results"
    - path: findings/code/tess-ztf-p9c0002/cfht_measure.py
      label: "CFHT frame: Gaia DR3 astrometric solution, source position, magnitude, unmatched-source count"
    - path: findings/code/tess-ztf-p9c0002/README.md
      label: "What each file is and how to rebuild the numbers"
  repo: null
  data_inputs: "NASA TESS full-frame images, sectors 20 and 47, camera 1 CCD 1 (MAST); ZTF public science-minus-reference difference images, r band, 2018-2025 (IRSA IBE; the script lists and downloads them); CFHT MegaCam exposure 2237119p, extension ccd05 (CADC)"
credit:
  observed_by: "NASA TESS; Zwicky Transient Facility (Palomar 48-inch, public data releases via IRSA); CFHT MegaCam, program 17BP99 (PI J.-C. Cuillandre), exposure 2237119 of 2017-12-26, via the Canadian Astronomy Data Centre"
  measured_by: "Apple Lamps (@AppleLamps) with Claude (Anthropic)"
  found_by: "Apple Lamps (@AppleLamps) with Claude (Anthropic)"
data:
  survey: "NASA TESS full-frame images; Zwicky Transient Facility (ZTF); CFHT MegaCam"
  release: "TESS FFIs via MAST; ZTF public data releases via IRSA; CFHT processed image via CADC (public since 2023-08-01)"
  usage_rules: "Public archival data. CFHT data obtained through the Canadian Astronomy Data Centre."
known_check:
  date: "2026-12-10"
  sources:
    - "MPC MPChecker (30' radius, V < 25, eight epochs from 2017 to 2024)"
    - "JPL Small-Body Identification (two-pass, 0.5 deg field, six epochs)"
    - "IMCCE SkyBoT cone search (0.25 deg, five epochs answered, one gave no reply)"
    - "Pan-STARRS1 DR2 stack catalogue at the CFHT position"
    - "MPC isolated tracklet file (8.97 million unidentified observations compared with the ephemeris, 1995-2026)"
    - "JPL Small-Body Database (orbit comparison, 188 objects with 28.3 < i < 29.8 deg and q > 15 AU)"
    - "Han et al. 2026 (TNOs found in TESS data), 11 objects and 8 candidates"
    - "Existing Skydex entries and their attached catalogues"
  result: "No known object at the position at any epoch. The nearest catalogued bodies are main-belt asteroids 1.6' to 8' away that move 24 to 46 arcsec per hour; this object never exceeds 4. At the CFHT position the Pan-STARRS1 stack catalogue has no source within 4.9 arcsec, so the CFHT point source is not a star or galaxy. NED lists two galaxies 4.4 and 5.4 arcsec from it; both are separate, fainter sources in the CFHT frame. No unidentified MPC observation lies within 10' of the ephemeris. No catalogued orbit matches: the closest in the inclination band is 16 deg away on the sky at its own epoch. The same MPChecker, JPL and SkyBoT queries return 2004 XA192 when pointed at that known object."
reported_to: "not yet"
---

## Evidence
- A blind shift-and-stack search of NASA TESS full-frame images, run by Claude, found a slow source in sector 20 (camera 1, CCD 1, December 2019 to January 2020) with S/N 9.8, and again in sector 47 (same camera and CCD, January 2022) with S/N 9.6. Each detection was made without knowledge of the other. The two link on one bound orbit with chi-square 0.12 for 2 degrees of freedom, 738 days apart, at a distance near 32 AU.
- TESS, refined on the track: S/N 12.1 and 12.2. The two halves of each sector give 6.9 and 6.9 (sector 20) and 4.6 and 8.9 (sector 47), and all six time slices of each sector are positive. Stacking the same pixels along the mirrored track gives -0.2 and 0.3.
- The same search of the same CCD recovered the known object 2004 XA192 at S/N 57, and the same sector 20 to 47 link recovered TESS TNO-3 of Han et al. 2026, both without being told where they were. Of 60 synthetic movers of TESS magnitude 18 to 21 injected into the sector 20 pixels before the reduction, 46 were recovered.
- ZTF is independent data from a different telescope. The orbit family from the TESS link was used to co-add public ZTF r-band difference images along the predicted track. A point source appeared at one member of the family, at S/N 7.5 in the first 14 exposures tried.
- A single exposure shows it directly. CFHT MegaCam exposure 2237119 (r band, 140 s, 2017-12-26, 11 months before the first ZTF stack position) has a point source 0.18" from where the orbit fitted to ZTF alone puts the object. It has S/N 52, r = 21.86 and the same width as the stars on the chip (0.73" against 0.75"). Pan-STARRS1 has nothing there, and the nearest known asteroid at that time is 10' away. The exposure was found by the page author, then measured independently with a new Gaia DR3 astrometric solution for the chip (70 stars, rms 0.02").
- How likely is a chance match? On the whole CCD (91 square arcminutes), six star-like sources of similar brightness have no Pan-STARRS1 stack source within 2": this one, two cosmic-ray streaks half as wide as the seeing (one of them 6" away, visible in the cutout), and three that sit 2.2 to 2.6" from a catalogued source. The chance of an unrelated one landing within 0.3" of a given point is about 3 in a million.
- With the orbit refined, the source is present in every ZTF season. S/N by season, with the two halves (odd and even exposures) in brackets: 2018-19 15.6 (10.5, 11.6), 2019-20 17.0 (10.9, 13.0), 2020-21 23.4 (16.9, 16.2), 2021-22 10.5 (6.5, 8.3), 2022-23 15.2 (11.4, 10.1), 2023-24 17.4 (12.1, 12.4), 2024-25 12.1 (8.8, 8.4). All 406 exposures together give S/N 43.
- Prediction test: an orbit fitted only to data up to March 2023 put the object within 0.7" of where it was then found in the 2023-24 and 2024-25 seasons, and on the right pixel in three exposures from spring 2018 (S/N 4.3).
- Control: every exposure was shifted by a random 9 to 20" before stacking, 200 times per season. The largest S/N this produced at the search position was 5.1. The largest S/N anywhere else in the real 61" maps is 4.5. The control frame in the cutouts shows one such run.
- Per exposure the object is invisible (mean S/N about 2), but the measured value at the predicted position is positive in 95 to 100% of exposures in every season. At four positions 15" away it is positive in about 50%, with a mean of 0.0 to 0.1 and a scatter of 1.0.
- It behaves like one object: 27 independent groups of 14 to 16 ZTF exposures and the CFHT exposure give positions that fit one orbit to 0.13", and the ZTF magnitudes agree with each other to 0.18 mag.

## Measured
CFHT MegaCam, exposure 2237119p, ccd05, r.MP9602, 140.157 s, mid-exposure 2017-12-26 12:02:07.2 UTC: RA 121.716417, Dec +49.220323 deg (ICRS, Gaia DR3 at the image epoch, 70 stars, rms 0.013" and 0.021"), r = 21.86 +/- 0.06 (zero point from 32 Gaia stars transformed to r), FWHM 0.73". The archive WCS is off by about 1" at this corner of the chip, so the new solution matters. Residual against the final orbit: 0.00" in RA, -0.04" in Dec.

ZTF stack positions (ICRS, topocentric Palomar, epoch = weighted mean time of the group). Each row is the peak of a matched-filter stack of 14 to 16 r-band difference images co-added along the orbit, so these are not single-exposure measurements. The full table with residuals is attached as `astrometry.csv`.

| UTC (mean) | RA (deg) | Dec (deg) | S/N | r mag |
|---|---|---|---|---|
| 2018-11-18 10:21 | 125.478305 | +47.864056 | 8.7 | 22.18 |
| 2018-12-13 20:41 | 124.999755 | +48.193963 | 9.1 | 21.92 |
| 2019-02-07 06:54 | 123.045655 | +48.542513 | 9.3 | 21.95 |
| 2019-10-26 15:37 | 128.158244 | +46.630477 | 8.5 | 22.20 |
| 2020-01-21 19:44 | 126.471618 | +47.595127 | 9.7 | 22.11 |
| 2020-04-11 19:00 | 124.491866 | +47.108542 | 8.8 | 22.22 |
| 2020-04-28 06:20 | 124.574520 | +46.851522 | 6.9 | 22.44 |
| 2020-12-12 11:15 | 130.365749 | +46.234728 | 9.4 | 22.28 |
| 2021-01-08 01:45 | 129.598818 | +46.523932 | 9.1 | 22.24 |
| 2021-01-14 05:20 | 129.385364 | +46.573031 | 12.2 | 22.04 |
| 2021-01-25 17:11 | 128.970643 | +46.640471 | 11.5 | 22.26 |
| 2021-02-14 00:52 | 128.281354 | +46.674633 | 10.1 | 22.34 |
| 2021-11-05 16:18 | 133.164396 | +44.728724 | 7.6 | 22.31 |
| 2022-01-30 09:12 | 131.361758 | +45.638662 | 7.2 | 22.38 |
| 2022-11-22 11:20 | 135.466320 | +43.848628 | 8.1 | 22.22 |
| 2022-12-18 19:44 | 135.091470 | +44.180011 | 6.3 | 22.36 |
| 2023-01-02 14:58 | 134.711186 | +44.351349 | 7.7 | 22.21 |
| 2023-02-11 21:12 | 133.373144 | +44.617053 | 8.4 | 21.94 |
| 2023-11-23 23:22 | 137.680427 | +42.752546 | 6.2 | 22.34 |
| 2024-01-01 01:55 | 137.046021 | +43.217205 | 9.4 | 21.80 |
| 2024-01-16 15:48 | 136.586468 | +43.373978 | 6.4 | 22.16 |
| 2024-02-05 16:09 | 135.920575 | +43.505662 | 7.3 | 21.91 |
| 2024-02-13 13:44 | 135.655117 | +43.530859 | 8.0 | 22.08 |
| 2024-02-21 19:45 | 135.387670 | +43.539259 | 5.5 | 22.47 |
| 2024-11-16 02:49 | 139.809888 | +41.535407 | 7.4 | 22.32 |
| 2024-12-06 11:26 | 139.694986 | +41.772470 | 7.5 | 22.48 |
| 2025-01-09 03:54 | 138.985501 | +42.169103 | 6.1 | 22.32 |

- Residuals of all 28 positions against the orbit: rms 0.14" in RA and 0.11" in Dec, largest 0.31".
- TESS positions (21" pixels, not used in the fit): RA 127.0033, Dec +47.4983 at JD 2458855.712 and RA 131.9366, Dec +45.5372 at JD 2459593.404. The orbit passes 2" and 8" from them.
- ZTF stacks: median r = 22.22, scatter 0.18 mag, not calibrated against field stars. Scaled to the same distances, the calibrated CFHT magnitude is 0.28 mag brighter. The CFHT value is used for H; the difference is either flux lost in the ZTF stacks or brightness variation.

## Inferred
- N-body orbit (Sun and the four giant planets, object as a test particle). Heliocentric osculating elements, ecliptic J2000, epoch JD 2461000.5 TDB: a = 39.853 +/- 0.004 AU, e = 0.22626 +/- 0.00007, i = 29.0134 +/- 0.0001 deg, node 2.0957 deg, argument of perihelion 61.618 deg, mean anomaly 40.868 deg. Perihelion 30.836 AU, aphelion 48.9 AU, period about 252 years. The errors assume 0.45" per ZTF position, about three times the scatter actually seen, and 0.15" for CFHT.
- Resonance: the nominal orbit and 14 clones drawn from four times the covariance (of the ZTF-only fit, which the CFHT point changed by less than its errors) were integrated for 20 million years. In all 15 the angle 3L - 2L_Neptune - perihelion longitude librates between about 50 and 310 deg and never circulates. The object is a plutino with a large libration amplitude, about 110 to 125 deg.
- It was 32.7 to 34.0 AU from the Sun over the observed arc and is at 34.4 AU on 2026-12-10, moving outward from a perihelion passage in the late 1990s.
- H_r = 6.8 +/- 0.2 from the CFHT magnitude, r = 21.86 at 32.69 AU from the Sun and 31.87 AU from Earth, with no phase correction and no knowledge of the light curve. For H_V = 7.2 (assuming V - r = 0.4) the diameter is about 240 km at a geometric albedo of 0.04, 170 km at 0.08 and 125 km at 0.15.

## Confidence
Claude's estimate is better than 99% that the object is real and on this orbit. This is a judgment, not a computed probability. It rests on three independent instruments agreeing, a single CFHT exposure with a point source 0.18" from the predicted place, seven separate ZTF seasons each showing the source in both halves, a prediction that held in two later seasons, and controls that stay below S/N 5.1. That it is new rests on the catalogue checks listed above, made on 2026-12-10.

## Left out
- Only one single-exposure position exists so far (CFHT). The object is about 1.5 mag below the ZTF single-exposure limit, so the ZTF positions are stack peaks. No ADES file is attached and nothing has been sent to the Minor Planet Center.
- TESS positions are not in the fit because TESS pixels are 21" wide.
- 20 of 426 ZTF r exposures were dropped for anomalous noise in the cutout (masked or edge regions), before stacking and without reference to the signal.
- Three exposures from spring 2018 show the object at S/N 4.3 at the predicted place. They are not in the fit.
- ZTF g-band exposures were downloaded and are not used. An early g stack showed nothing, which is expected for a red object near g = 23.
- In TESS sector 47 one of the six time slices is about four times brighter than the others, most likely a star residual under the track. Without that slice the sector 47 S/N is about 10.
- The TESS search code and stacks are not attached. The search is still running on other fields.

## Open questions
- New images on two or more nights would give the single-exposure astrometry the Minor Planet Center needs. At r ~ 21.9 the object is within reach of a 2 m class telescope in a few minutes. Predicted position for 2026-12-11 06:00 UTC: RA 143.6378, Dec +39.4729 deg (09h 34m 33s, +39d 28m 22s), uncertainty well under 1". It is observable from the north from now through spring 2027; `p9c0002.py eph` gives other dates.
- Other archives should contain it as a single-exposure source: further CFHT exposures, Pan-STARRS1 single epochs, the Legacy Surveys northern imaging (BASS and MzLS) and Subaru HSC have not been searched yet.
- A colour and a light curve would fix H and the size, and would say whether the 0.28 mag difference between CFHT and the ZTF stacks is real variation.
- The resonance result uses a 20 Myr integration of 15 clones. A longer run with more clones would give the libration amplitude and its stability.

## Reproduce
`findings/code/tess-ztf-p9c0002/p9c0002.py` is one file with three commands. `stack 2020-11-20 2021-03-05` lists the ZTF r exposures on the track from IRSA, downloads 100" difference-image cutouts, co-adds them along the orbit and prints the S/N at the predicted position, the odd/even split and the scrambled control. A test run from an empty directory found 99 exposures and gave S/N 25.5 (18.8 and 17.3 in the two halves, control at most 5.1); it takes 15 to 30 minutes, mostly IRSA queries. The numbers on this page come from a slightly smaller set of 406 exposures over all seasons. `fit astrometry.csv` redoes the N-body fit from the attached positions. The CFHT frame is at the Canadian Astronomy Data Centre as 2237119p.fits.fz, extension 6 (ccd05); the object is at pixel 1099.6, 4577.7. `eph <date>` gives the predicted position. It needs numpy, scipy, astropy and rebound. TESS: full-frame images of sectors 20 and 47 from MAST.

## Corrections
- 2026-12-10: first posting.
