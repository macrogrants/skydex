---
id: roman-1020-kbo-candidates
name: SH-R1020-007
batch_count: 51
short_description: "51 Kuiper belt candidates in the first public Roman Space Telescope images; four seen on two dates, one at 66–81 AU"
claim: "51 slow-moving point sources (53 single-visit tracks) in Roman WFI programme 1020 (12 fields near the ecliptic, 2.5–7.7 h per visit) move as bodies at roughly 25–81 AU would, have no identification in SkyBoT on 2026-12-10 (2026-12-11 for the last two fields), and were found by a search that blindly recovered four known Kuiper belt objects; four of them are seen on two dates eight days apart, and for one, SH-R1020-057 = SH-R1020-059, a single orbit through both dates puts it 66–81 AU from the Sun."
claim_type: new discovery
status: candidate
kind: trans-neptunian-object-candidates
moving: true
discoverer: "Aleks Keda (@rokkeds)"
discovered_date: "2026-12-10"
viewer: solar-orbit
images:
  fov_arcsec: 21
  scale_label: "21″ across, north up, east left (native 0.11″ pixels resampled); centred on the candidate at each epoch"
  cutouts:
  - src: findings/assets/roman-1020-kbo-candidates/2026-10-24_1222_f106.webp
    label: "Roman WFI F106 · 2026-10-24 12:22 UT · peak S/N 21"
  - src: findings/assets/roman-1020-kbo-candidates/2026-10-24_1322_f158.webp
    label: "Roman WFI F158 · 2026-10-24 13:22 UT · peak S/N 19"
  - src: findings/assets/roman-1020-kbo-candidates/2026-10-24_1416_f087.webp
    label: "Roman WFI F087 · 2026-10-24 14:16 UT · peak S/N 23"
coords:
  ra_deg: 156.240553
  dec_deg: 10.037895
  epoch_mjd: 61337.54213
identifiers:
  - "SH-R1020-007 (lead candidate, own label)"
  - "SH-R1020-001 … SH-R1020-036 (own labels, see catalog.csv)"
  - "SH-R1020-041 … SH-R1020-047 (field added 2026-12-11)"
  - "SH-R1020-048 … SH-R1020-061 except SH-R1020-052 (field finished 2026-12-11)"
  - "SH-R1020-057 = SH-R1020-059 (one body on two dates, 66–81 AU)"
  - "SH-R1020-048 = SH-R1020-049 (one body on two dates)"
  - "SHK20001 … SHK20061 (tracklet labels used in the Minor Planet Center submissions)"
summary_rows:
  - label: candidates
    value: "51 uncatalogued (53 tracks), AB 23.7–26.2"
    dim: "49 clear in the images, 4 weak; one may be 2023 FY54"
  - label: lead SH-R1020-007
    value: "AB 23.7 · 2.40″/h · 27 of 28 exposures"
    dim: "7 filters · line fit ±32 mas · ≈43 AU if circular"
  - label: seen on two dates
    value: "4 bodies · SH-R1020-057 = -059 at 66–81 AU"
    dim: "one orbit fits both dates to 8–18 mas; wrong pairs leave 365–1450 mas"
  - label: known bodies recovered blind
    value: "4 Kuiper belt objects"
    dim: "three within 0.05–0.15″ of JPL Horizons as seen from Roman"
  - label: null control
    value: "0 false tracks in 24 shuffled-time runs"
    dim: "2 runs per field, same cuts as the real search"
  - label: data
    value: "Roman WFI PID 1020, 12 fields, 14–56 exposures each"
    dim: "2026-09-15 to 2026-11-29 · L4 source catalogues + L2 images"
  - label: arc
    value: "2.5–7.7 hours per visit"
    dim: "one field seen twice, 8 days apart: four bodies linked across; all other distances assume a circular orbit"
viewer_data:
  export_pill: "51 KBO candidates · Roman WFI PID 1020 · four seen on two dates"
  default_r_au: 43
  dots: [[155.28191, 19.31943, 71], [155.49544, 19.11977, 41], [155.33705, 19.55876, 51], [155.36292, 19.67133, 36], [155.44356, 19.22395, 36], [156.24055, 10.0379, 43], [156.80943, 9.74844, 41], [156.37123, 9.82454, 42], [156.85021, 9.86841, 43], [156.39965, 10.28179, 43], [156.4685, 10.3109, 63], [156.38076, 9.74939, 41], [156.7164, 9.93284, 36], [156.57719, 9.90239, 41], [156.3697, 10.10427, 41], [156.54165, 9.75912, 47], [156.52624, 10.22625, 53], [156.55349, 10.10989, 41], [156.28525, 10.02684, 41], [229.53981, -3.85282, 40], [317.61525, -11.5545, 49], [317.89142, -11.70073, 36], [317.79283, -11.57129, 46], [317.70068, -11.6824, 32], [319.42459, -15.93384, 35], [319.73538, -16.19477, 42], [320.81716, -20.55267, 49], [320.76009, -20.41853, 31], [322.66831, -25.20229, 46], [322.32849, -25.04768, 44], [322.02901, -24.87224, 43], [321.85902, -25.20144, 36], [323.55569, -29.51188, 39], [304.52152, -29.75567, 33], [304.35239, -29.89923, 39], [304.45041, -29.79675, 34], [304.65815, -29.77443, 34], [304.49796, -29.73098, 38], [304.91767, -29.9429, 52], [304.8105, -30.07156, 32], [140.81332, 26.72161, 37], [140.52294, 26.83064, 43], [140.75657, 26.61189, 38], [140.65138, 27.15555, 45], [140.6406, 26.96755, 30], [140.67007, 26.82113, 41], [140.7603, 27.21963, 30], [140.92956, 26.48327, 73], [140.95007, 26.93715, 59], [141.17946, 26.65087, 30], [140.85089, 27.01669, 25]]
reproduce:
  command: "python3 findings/code/roman-1020-kbo-candidates/roman_kbo_search.py --program 1020 --ra 156.5 --dec 10.0 --cache ./cache --stamps"
  files:
    - path: findings/code/roman-1020-kbo-candidates/roman_kbo_search.py
      label: Search, null control, orbit-plausibility cut, SkyBoT comparison, image cut-outs
    - path: findings/code/roman-1020-kbo-candidates/catalog.csv
      label: "53 single-visit tracks (51 bodies) + 4 recovered known objects: position, motion, brightness, checks"
    - path: findings/code/roman-1020-kbo-candidates/detections.csv
      label: Every single measurement behind every track (time, filter, RA, Dec, magnitude)
    - path: findings/code/roman-1020-kbo-candidates/two_date_links.csv
      label: "Bodies seen on both dates of the field at RA 140.84°: tracks, positions used, fit quality, distance range"
    - path: findings/code/roman-1020-kbo-candidates/sh-r1020-057-059_distance_scan.csv
      label: "SH-R1020-057 = -059: chi-squared of the two-date orbit fit against distance from the Sun, with the orbit at each distance; the last column is the rise in chi-squared above its minimum after rescaling the minimum to the 26 degrees of freedom, not a distance"
    - path: findings/code/roman-1020-kbo-candidates/sh-r1020-057-059_ephemeris.csv
      label: "SH-R1020-057 = -059: where to look, 2026-12-15 to 2027-04-01, with the line of allowed positions"
    - path: findings/code/roman-1020-kbo-candidates/known_recovery.json
      label: Recovered known objects against JPL Horizons computed for the Roman spacecraft
    - path: findings/code/roman-1020-kbo-candidates/fields.csv
      label: The 12 fields searched, with track counts and shuffled-time results
    - path: findings/code/roman-1020-kbo-candidates/ambiguous_asteroid_turning_zone.csv
      label: 18 distant-like tracks in the one field where asteroids mimic them (not claimed)
  repo: null
  data_inputs: "Public bucket s3://stpubdata/roman/public/1020/ (L4 *_cat.parquet per exposure and detector; L2 *_cal.asdf for cut-outs), read over HTTPS without credentials"
credit:
  observed_by: "Nancy Grace Roman Space Telescope, Wide Field Instrument, programme 1020 “CAR-168: Backgrounds” (NASA / STScI)"
  measured_by: "Source positions and fluxes from the Roman Science Operations Center L4 catalogues; alignment, track linking and image checks by Aleks Keda with Claude (SkyHunter)"
  found_by: "Aleks Keda (@rokkeds), working with Claude (Anthropic) as an AI research assistant"
data:
  survey: "Roman WFI commissioning / early operations, programme 1020"
  release: "Public files in s3://stpubdata/roman/public as of 2026-12-10 (catalogue files dated 2026-12-05 to 2026-12-09)"
  usage_rules: "Public NASA data in the STScI open-data bucket; no proprietary period indicated in the bucket. Cut-outs are derived from the public L2 images."
known_check:
  date: "2026-12-10"
  sources:
    - "IMCCE SkyBoT cone search, 300″ around every track at its epoch, with a motion match (service answered for all 37 tracks)"
    - "JPL Horizons, ephemerides computed for the Roman spacecraft (@-211), for the four matched bodies and for 2023 FY54"
    - "Field added on 2026-12-11 (RA 304.62°, Dec −29.87°): IMCCE SkyBoT cone search, 300″ around each of its 7 tracks at its epoch, run on 2026-12-11 (service answered for all 7)"
    - "Field finished later on 2026-12-11 (RA 140.84°, Dec +26.88°): IMCCE SkyBoT cone search, 300″ around each of its 13 candidates at its epoch, run on 2026-12-11 (service answered for all 13)"
    - "Skydex findings as of 2026-12-10 (no entry for Roman programme 1020 moving objects)"
    - "Hugging Face dataset rpinho1/roman-1083-ecl-moving-objects (a different programme and field)"
    - "Skydex findings as of 2026-12-12: roman-1020-two-visit-object-52au (P. M. Cao, A. Cao, A. Cao) is the body withheld here as SH-R1020-052; no other entry holds SH-R1020-048/-049, -051, -057/-059 or -060"
  result: "Four tracks are known objects (131696 2001 XT254, 523730 2014 OH394, 2025 NP548, 2001 ON108). The other 33 have no distant known body within 300″; neither have the 7 tracks of the field added on 2026-12-11, nor the 13 candidates of the field finished later that day (SkyBoT lists only main-belt asteroids, 0–4 per cone, none moving like them). One of them, SH-R1020-012, lies 3.4σ along the uncertainty line of the poorly known 2023 FY54 (6 observations, orbit code 9) with a rate 8% lower; identity unresolved. The automated Skydex check lists, for the lead candidate, four main-belt asteroids 160–210″ away (SkyBoT, geocentric; they move 35″/h or faster, the candidate 2.4″/h) and a background galaxy 10″ away (NED); neither is the moving source. The MPC database and the MPC isolated tracklet file were not queried directly."
reported_to: "Minor Planet Center (ADES PSV, observatory code 289), 2026-12-11: submission ID 2026-12-11T06:46:55.887_0000COdW (30 tracklets, 180 positions) and submission ID 2026-12-11T07:06:31.409_0000COdn (7 tracklets, 42 positions), both accepted for processing; submission ID 2026-12-11T14:26:47.300_0000COgy (14 tracklets, 84 positions): 78 positions accepted for processing, the 6 of SHK20052 flagged by the MPC as a near-duplicate of observations it already held, so SH-R1020-052 is not claimed here. Single-night tracklets, no designations. On 2026-12-12 the 2026-10-24 tracklets of SHK20051, SHK20052 and SHK20060 (18 positions) were sent under the same trkSub values so that the MPC can join the two dates; SHK20057 and SHK20059, both in the third submission, are one body."
---

## Evidence
- **Blind recovery of known objects.** The search was not told about any known body. It returned four catalogued Kuiper belt objects. Against JPL Horizons ephemerides computed for the Roman spacecraft itself, the measured mid-arc positions are off by 0.07″ (131696 2001 XT254), 0.05″ (523730 2014 OH394) and 0.15″ (2001 ON108), all inside the JPL 3σ uncertainty, and the measured rates agree to 0.003″/h. 2025 NP548 is 12.6″ from its prediction with a matching rate; its orbit has no published covariance.
- **Shuffled-time null control.** For every field the same search with the same cuts was repeated twice with the exposure times permuted. In 24 such runs no false track passed. Eleven shuffled tracks that did pass were made of detections of real tracks and are not counted.
- **Real images.** Every track was cut out of the public L2 images at three epochs. For 49 of the 53 candidates the source is clear at the predicted place (median peak ≥ 5σ in a single pixel); four are weak (SH-R1020-003, -004, -005, -061) and are flagged in the catalogue. In the cut-outs the stars and galaxies stay fixed while the source walks.
- **Motion fits a distant orbit.** Each candidate's speed and direction match, within 0.25″/h, what a body on a circular low-inclination orbit at some distance between 20 and 150 AU would show from Roman at that place and time. Tracks that do not fit are not claimed.
- **Seen in many filters.** Candidates are detected in 4 to 7 of the 7 filters and in 7 to 27 exposures; 39 of the 53 tracks have at least 10 detections.

## Two-date links
Added on 2026-12-12. The field at RA 140.84°, Dec +26.88° was observed on 2026-10-24 and 2026-11-01, 7.7 days apart. Every track of the first date was paired with every track of the second, and for each pair one heliocentric orbit was fitted to all positions of both dates, scanning the distance and the line-of-sight velocity.
- **Four bodies are seen on both dates.** For the right pairs one orbit fits both dates to 8–18 mas per coordinate, about as well as a line fits each date alone. The closest wrong pairs leave 365–1450 mas. Details are in two_date_links.csv.
  - SH-R1020-048 = SH-R1020-049: 12 + 25 positions, 8 mas, 35–38 AU.
  - SH-R1020-057 = SH-R1020-059: 7 + 8 positions in five filters, 18 mas, 66–81 AU.
  - SH-R1020-051, listed from 2026-11-01 (15 positions), is also there on 2026-10-24 (8 positions, not listed before): 11 mas, 36–40 AU.
  - SH-R1020-060, listed from 2026-11-01 (18 positions), is also there on 2026-10-24 (13 positions, not listed before): 18 mas, 29–32 AU.
- **So the 53 single-visit tracks of this entry are 51 bodies.** catalog.csv keeps one row per track.
- **SH-R1020-057 = SH-R1020-059 is the most distant.** 15 positions, AB 25.8–26.2 in F062, F087, F106, F129 and F158. Eight days fix the distance but not the line-of-sight velocity. With that velocity set to zero, chi-squared (26 degrees of freedom, minimum 24.5) is lowest at 72–74 AU, within 1 of the minimum from 69 to 76.5 AU and within 4 from 65.5 to 81 AU (sh-r1020-057-059_distance_scan.csv). At 72 AU the orbit has a = 46 AU, e = 0.55, i = 17°, with the body near aphelion; at 80 AU it is nearly circular (a = 79 AU, e = 0.01). The data do not choose between them. The largest residual is 52 mas; 14 of the 15 are within 40 mas.
- **No third date was found.** Of 4,936 public Roman visits only these two cover the body. The CADC Solar System Object Image Search, run from June 2025 on orbits spanning 64–84 AU with line-of-sight velocities of −2, 0 and +2 km/s, returned three CFHT MegaCam CaHK exposures of 135 s (2026-01-13), far too shallow.
- **Where to look.** sh-r1020-057-059_ephemeris.csv gives the position for 73 AU at 0 h UT (geocentric, J2000) and the line along which the 66–81 AU orbits spread: 09 23 30.2 +26 38 41 on 2026-12-15 (line 3.3′ long), 09 22 54.2 +26 43 33 on 2027-01-01 (6.0′), 09 21 22.8 +26 52 27 on 2027-02-01 (11.9′), 09 19 53.5 +26 58 36 on 2027-03-01 (17.5′), 09 18 36.6 +27 01 29 on 2027-04-01 (22.4′). It moves 1.2–1.9″/h, comes to opposition near 2027-02-01 and stays observable until April. At AB 26 it needs an 8 m class telescope or a space telescope. A third date would give an orbit and a designation.
- **SH-R1020-052.** The body withheld here on 2026-12-11 is MOV-1020-G of P. M. Cao, A. Cao and A. Cao (Skydex entry roman-1020-two-visit-object-52au, 2026-12-11). They found it on both dates and fitted about 52 AU. The same pair fit here gives 50–56 AU and an inclination near 45°, in agreement. That link is theirs and is not claimed here.

## Measured
- Per candidate (catalog.csv): mid-arc ICRS position and UTC epoch, motion east and north in arcsec/hour, RMS about a straight line (8–45 mas), median Kron AB magnitude (23.74–26.18), number of detections and filters. Every single detection is in detections.csv.
- Positions come from the per-exposure L4 catalogues (PSF positions for point sources). Each exposure and detector was tied to the mean positions of bright stars; the remaining scatter of stars is 2–4 mas per axis.
- Lead candidate SH-R1020-007: RA 156.24055°, Dec +10.03790° at MJD 61337.5421 (UTC); +2.246″/h east, -0.848″/h north; AB 23.74; 27 detections over 2.7 h in 7 filters.
- Arcs: 2.5–2.8 h (28 exposures of 307 s) or 7.7 h (14 exposures of 120 s), one visit per field; the field at RA 140.84° was visited twice, on 2026-10-24 and 2026-11-01, with 28 exposures of 307 s over 2.7 h each time, and each of its tracks comes from one visit (1.8–2.5 h).
- Magnitudes are medians across different near-infrared filters and are not colour-corrected.

## Inferred
- **Distance.** 25–71 AU from the Sun for the single-visit tracks, from the rate alone, assuming a circular orbit in the ecliptic plane. A real orbit can differ by many AU, and none can be fitted from a few hours: the two single-visit estimates for the body SH-R1020-057 = -059 were 66 and 91 AU, and its two-date fit gives 66–81 AU. The four bodies seen on two dates have fitted distances of 29–32, 35–38, 36–40 and 66–81 AU; their orbits stay open.
- **Size.** With these distances the near-infrared absolute magnitudes are roughly 6.5–12.2, which for an albedo near 0.1 would mean about 15 km up to about 210 km. This ignores colour terms and is a rough guide only. SH-R1020-057 = -059 at 66–81 AU would be about 100–180 km for an albedo of 0.08–0.15.
- **Class.** "Kuiper belt candidate" here means only "moves like a body beyond Neptune". Dynamical class is unknown.

## Confidence
- That the 49 clear candidates are real moving sources: high. This is a judgment call resting on the image check, the zero shuffled-time false tracks and the recovery of known objects.
- That they are distant bodies and not something nearer: likely but not proven. In these fields (solar elongation 56–70°, and 89° and 80° for the two fields added on 2026-12-11) main-belt asteroids move tens of arcsec per hour and cannot pass for them. One field at elongation 124°, where asteroids slow down and turn back, was excluded from the claim for this reason.
- Expected false tracks in the batch: the shuffled-time control gives an upper limit of about 0.13 per field (0 in 24 runs, 95% confidence), i.e. at most one or two in the batch. This control does not catch time-correlated instrumental effects; those are addressed only by the orbit-plausibility cut and the image check.
- That each one is new: moderate. Only SkyBoT was searched, not the MPC database or its isolated tracklet file. On 2026-12-11 the tracklets were sent to the MPC, which runs its own identification.

## Left out
- **Field at RA 337.04°, Dec −8.53° (elongation 124°):** 179 tracks. 2001 ON108 was recovered there and is listed; 18 more distant-like tracks are in ambiguous_asteroid_turning_zone.csv and are not claimed; the rest are asteroid-like.
- **Field at RA 323.65°, Dec −29.66°:** 33 tracks moving 0.35–0.39″/h, all in one column of detectors, with the direction turning smoothly along the column. Treated as instrumental and dropped; they would only fit bodies beyond 200 AU. One ordinary candidate from this field is kept.
- Across the first 11 fields, 195 further tracks that are asteroid-like or fit no sensible orbit are not claimed.
- The field at RA 140.84°, Dec +26.88° was finished on 2026-12-11, each of its two visits searched on its own: 14 distant-like tracks, 13 kept as candidates (SH-R1020-048 to -061). SH-R1020-052 is withheld: the MPC flagged its six positions as a near-duplicate of observations it already held, so it was reported by someone else first (MOV-1020-G of P. M. Cao, A. Cao and A. Cao, see Two-date links). 4 more tracks there fit no sensible orbit. The field at RA 304.62°, Dec −29.87° was finished on 2026-12-11 and gave 7 candidates. One searched field (RA 316.39° Dec −7.21°) gave nothing.
- Fast movers are missed by design: seeds are limited to 45″ separation and trailed sources are cut as extended.
- The first exposure after a slew is dropped when it holds more than four times the median number of unmatched sources.

## Open questions
- A second visit. Any re-observation of these fields, by Roman or from the ground for the brightest (AB 23.7–24.5), would turn tracklets into orbits. None is known to the author: on 2026-12-11 a search along the predicted paths of the 30 clear candidates of the first ten fields found no matching detection in the public Rubin alerts served by Fink, and nothing deep enough in the MPC isolated tracklet file or among public DECam exposures of those fields.
- Which orbit does SH-R1020-057 = -059 follow: an eccentric one seen near aphelion at about 72 AU, or a nearly circular one near 80 AU? A third date decides, and the ephemeris above says where to look until April 2027.
- In the field seen twice (RA 140.84°, 8 days apart), are more bodies on both dates? Four are (see Two-date links). Tracks below the catalogue limit on one of the dates were not searched for in the images.
- Is SH-R1020-012 the lost object 2023 FY54? A joint orbit fit of its six MPC observations with these ten detections would settle it.
- Will the Minor Planet Center link any of these single-night tracklets to other observations? They were submitted on 2026-12-11 under observatory code 289 (see reported_to).
- Are the three weak candidates real? They need a stacked image along the track.
- What made the 33 co-moving tracks in one detector column?

## Reproduce
- Code: findings/code/roman-1020-kbo-candidates/roman_kbo_search.py (single file; numpy, scipy, astropy, requests, pyarrow, asdf, lz4).
- Inputs: public files under s3://stpubdata/roman/public/1020/, read over HTTPS. Field centres are in fields.csv.
- Command for the first field: `python3 findings/code/roman-1020-kbo-candidates/roman_kbo_search.py --program 1020 --ra 156.5 --dec 10.0 --cache ./cache --stamps` (about 1 GB of catalogues, 3–6 minutes; `--stamps` adds 3 × 213 MB per track).
- The script was re-run from a clean directory on 2026-12-10 for the field at RA 319.499°, Dec −16.097° and returned the same two tracks.

## Corrections
- 2026-12-10: first posting.
- 2026-12-11: added the eleventh field (RA 304.62°, Dec −29.87°, observed 2026-10-25, 28 exposures over 2.7 h): 7 candidates, SH-R1020-041 to -047, all clear in the images; counts changed from 33 to 40 candidates and from 10 to 11 fields, and the ranges of magnitude, line-fit RMS and absolute magnitude were widened to include them. Recorded the two Minor Planet Center submissions (2026-12-11T06:46:55.887_0000COdW: the 30 clear candidates of the first ten fields; 2026-12-11T07:06:31.409_0000COdn: the 7 new ones). Nothing about the first ten fields was re-measured.
- 2026-12-11 (later): finished the twelfth field (RA 140.84°, Dec +26.88°, two visits on 2026-10-24 and 2026-11-01, 56 exposures): 13 candidates, SH-R1020-048 to -061 without -052, 12 clear in the images and one weak (-061). Recorded the third Minor Planet Center submission (2026-12-11T14:26:47.300_0000COgy). Counts changed from 40 to 53 candidates, 11 to 12 fields and 22 to 24 shuffled-time runs; the distance and line-fit RMS ranges were widened. Corrected the absolute-magnitude range: over all candidates it is 6.5–12.2 (the earlier lower end of 7.4 was wrong, SH-R1020-001 already gave 6.5), so the rough size range now reaches about 210 km instead of 140 km.
- 2026-12-12: two-date links in the twelfth field. The earlier statement that no body was linked across the two dates was wrong. That test took each first-date track, built orbits from its position and its rate measured over about two hours, and asked for one of them to land within 2″ of a second-date track with a rate within 0.1″/h. A two-hour rate is not precise enough for this: over eight days its error grows to several arcseconds, so the true pairs were missed. The new fit uses all positions of both dates at once, scanning distance and line-of-sight velocity, and links four bodies: SH-R1020-048 = -049, SH-R1020-057 = -059, and SH-R1020-051 and -060 with 2026-10-24 tracks not listed before. The count changed from 53 to 51 bodies (the 53 tracks stay in catalog.csv). The distance range changed from 25–91 AU to 25–71 AU for single-visit estimates, plus 66–81 AU for SH-R1020-057 = -059 from the two-date fit. Added two_date_links.csv, the distance scan and the ephemeris of SH-R1020-057 = -059, the 21 positions of the two 2026-10-24 tracks to detections.csv, the fourth Minor Planet Center submission, and the name of the earlier finder of SH-R1020-052.
- 2026-12-13: sh-r1020-057-059_distance_scan.csv had a wrong header on its last column. It was labelled geocentric_distance_au, but the numbers are 26 × (chi2 / 24.56 − 1): the rise in chi-squared above its minimum, with the minimum rescaled to the 26 degrees of freedom. The column is now named delta_chi2_rescaled. The file holds no distance from the Earth; r_au is the distance from the Sun. No number in the table or in the text changed: the ranges given for SH-R1020-057 = -059 (within 1 from 69 to 76.5 AU, within 4 from 65.5 to 81 AU) were read from this column, interpolated between its 1 AU steps, and stand. Found by AJ (@ajghergich) in the follow-up 057-059-distance-column.
