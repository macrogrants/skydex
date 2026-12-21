---
id: jades-gs-bd-23-ers-yd9-moving-brown-dwarf
name: "JADES-GS-BD-23 = [LBW2011] ERS.YD9"
short_description: "A z ~ 8 galaxy candidate catalogued since 2011 is a cold brown dwarf moving 66 mas/yr at an SED distance of 1.0-1.5 kpc"
claim: "The HST z ~ 8 galaxy candidate [LBW2011] ERS.YD9 (Lorenzoni et al. 2011) is the JWST brown dwarf JADES-GS-BD-23 (Hainline et al. 2025): a source sits where the JWST-only motion predicts in the HST 2009-09-20 stack (tie SNR 6.3), with weaker support from a 2010-10 to 2012-02 stack (tie SNR 3.8), and JWST forced photometry at those positions is empty, so it moved 0.94\" in 14.15 yr (66.3 ± 4.3 mas/yr). Chance that noise peaks sit at both predicted spots: 7.4e-05; that a static source sits near the prediction and JWST misses it: 5.1e-05 (95% upper limit 0.00023; it depends on the assumed Gaussian position error and the 3-sigma search radius). With solar-neighbourhood velocity ellipsoids (Gaussian tails, approximate) the thick disk is disfavoured at > 3 sigma for d > 625 pc (all three published SED distances are >= 1010 pc); the halo is consistent for 300-1750 pc."
claim_type: link
status: candidate
kind: brown-dwarf
moving: false
discoverer: "HST source: Lorenzoni et al. 2011 (2011MNRAS.414.1455L); brown dwarf: Hainline et al. 2025 (arXiv:2510.00111); link and proper motion: Andrew Montague (@montnyc)"
discovered_date: "2026-12-15"
viewer: data-plot
images:
  cutout: findings/assets/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/cutout.webp
  cutout_label: "JWST NIRCam F150W · 2023-11-15 · 4\" field (N up, E left)"
  cutouts:
    - src: findings/assets/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/blink_2009.webp
      label: "HST WFC3/IR stack · 2009-09-20"
      crosshair: { ra_deg: 53.112612, dec_deg: -27.742107 }
    - src: findings/assets/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/blink_2011.webp
      label: "HST WFC3/IR stack · 2010-10 to 2012-02"
      crosshair: { ra_deg: 53.112642, dec_deg: -27.742100 }
    - src: findings/assets/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/blink_2023.webp
      label: "JWST NIRCam F150W · 2023-11-15"
      crosshair: { ra_deg: 53.112891, dec_deg: -27.742144 }
  crosshair: false
  fov_arcsec: 4
  scale_label: '1" = 1330 AU at 1330 pc'
  figure: findings/assets/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/three_epoch.webp
  figure_caption: "The same 4\" field in HST 2009, HST 2010-10 to 2012-02 and JWST 2023, centred on the 2023 position. Red ticks mark the position measured in each image; green + is the ERS.YD9 catalogue position (not corrected for the catalogue frame offset), purple x the JADES catalogue position."
coords:
  ra_deg: 53.112891
  dec_deg: -27.742144
  epoch_mjd: 60263.864
identifiers:
  - "JADES-GS-BD-23"
  - "JADES 153326"
  - "[LBW2011] ERS.YD9"
  - "[BIO2015] ERSZ-2270244312"
summary_rows:
  - label: proper motion
    value: "66.3 ± 4.3 mas/yr"
    dim: "(E, N) = (65.8, -8.0) · HST 2009 -> JWST 2023, 14.15 yr"
  - label: identity
    value: "found at the predicted spot in HST 2009, supported in 2010-2012; gone in JWST forced photometry"
    dim: "chance: noise peaks at both spots 7.4e-05 · static source near the prediction and missed by JWST 5.1e-05 (model-dependent)"
  - label: tangential velocity
    value: "318-472 km/s (heliocentric)"
    dim: "over the three SED fits and their statistical distance errors (1010-1500 pc)"
  - label: population test
    value: "thick disk disfavoured (> 3 sigma, approximate) for d > 625 pc"
    dim: "900 pc with a hotter, more lagging thick disk · halo consistent at 300-1750 pc · Bensby+2014 local ellipsoids"
  - label: catalogue frame
    value: "ERS.YD9 offset consistent with the catalogue frame offset (2009 stack)"
    dim: "Bouwens+2015 frame offset (-156, 381) mas from 129 sources in the 2009 stack; ERS.YD9 residual at the 68th percentile"
viewer_data:
  export_pill: "HST + JWST · JADES-GS-BD-23 = ERS.YD9"
  plot:
    title: "East offset of JADES-GS-BD-23 relative to its 2023-11-15 JWST position"
    mode: scatter
    x_label: "Year"
    y_label: "East offset (arcsec)"
    series:
      - label: "measured (HST stacks tied to JWST; JWST pairs)"
        color: "#c62828"
        style: points
        points: [[2009.719, -0.932, 0.061], [2011.623, -0.792, 0.147], [2022.876, -0.066, 0.007], [2023.874, 0.0, 0.0], [2023.908, 0.002, 0.013], [2023.964, 0.006, 0.011], [2024.001, 0.007, 0.011]]
      - label: "adopted motion: 65.8 mas/yr East"
        color: "#455a64"
        style: line
        points: [[2009.719, -0.932], [2024.001, 0.008]]
reproduce:
  command: "python3 -I findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/reproduce.py --cache ./bd23_cache --out findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/results.json && python3 -I findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/make_figures.py --results findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/results.json --cache ./bd23_cache --assets findings/assets/jades-gs-bd-23-ers-yd9-moving-brown-dwarf && python3 -I findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/build_md.py --results findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/results.json --out findings/jades-gs-bd-23-ers-yd9-moving-brown-dwarf.md"
  files:
    - path: findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/reproduce.py
      label: End-to-end measurement, identity tests, controls, nulls, kinematics, prior-report queries
    - path: findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/astrometry.py
      label: Relative astrometry (windowed centroids, local affine frame tie, error model)
    - path: findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/make_figures.py
      label: North-up cutouts
    - path: findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/build_md.py
      label: Writes this page from results.json
    - path: findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/results.json
      label: Every number on this page
    - path: findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/DETAILS.md
      label: Full evidence, error budget, controls and caveats (written from results.json)
    - path: findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/sweep_sources.json
      label: The proper-motion sweep that found this target (trials count)
    - path: findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/contamination_sweep.json
      label: Summary of the follow-up sweep for other movers in the same catalogue (sweep code not included)
    - path: findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/superseded_runs.json
      label: Earlier runs for this target, kept unedited
    - path: findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/gate0_manual.json
      label: Prior-report checks done by hand
    - path: findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/AMENDMENTS.md
      label: Dated method changes and the rules written before round-2 tests (freeze unverified)
  data_inputs: "JWST NIRCam L3 mosaics (STScI AWS Open Data, stpubdata); HST HAP single-visit drz products: 5 from 4 visits (2009-09-20) and 8 from 5 visits (2010-10 to 2012-02) (MAST); Bouwens et al. 2015 catalogue (VizieR J/ApJ/803/34)"
credit:
  observed_by: "JWST 1180 (PI Eisenstein, Daniel J.); JWST 1286 (PI Luetzgendorf, Nora); JWST 1895 (PI Oesch, Pascal); JWST 6541 (PI Egami, Eiichi); HST 11359 (PI O'Connell, Robert); HST 12061 (PI Faber, Sandra); HST 12062 (PI Faber, Sandra); HST 12177 (PI van Dokkum, Pieter)"
  measured_by: "Andrew Montague (@montnyc)"
  found_by: "HST source: Lorenzoni et al. 2011; brown dwarf: Hainline et al. 2025; link and motion: Andrew Montague (@montnyc)"
data:
  survey: "JWST NIRCam / HST WFC3-IR deep-field programs (see observed_by)"
  release: "MAST public"
  usage_rules: "Public archival data"
known_check:
  date: "2026-12-20"
  sources: ["arXiv API metadata (reproduce.py)", "SIMBAD TAP (reproduce.py; FAILED on the check date)", "Skydex main branch: all findings/*.md front matter scanned (unauthenticated) (1832 findings, reproduce.py) and open PRs (manual)", "arXiv full text of 15 brown-dwarf papers, OpenAlex, Zenodo (manual)"]
  result: "No published proper motion for JADES-GS-BD-23 and no published link to ERS.YD9. Unreachable on the check date: SIMBAD (CDS), VizieR (CDS), SIMBAD TAP in reproduce.py (CDS and Harvard mirrors, each tried 3 times). Not checked: ASAS-SN. Through the Skydex checker on 2026-12-20: AAVSO VSX: 0 variables within 20\"; NED: nearest object 3.9\" away (SSTSL2 J033227.28-274428.7), nothing at the target; SIMBAD: HTTP 404 (CDS), timed out (Harvard); Gaia DR3 / DR4: 0 sources within 15\"; 0 DR4 BH candidates within 20\"; Skydex internal dedup: 0 matches across 1856 findings."
reported_to: "not yet"
---

## Evidence

- **What is new.** Hainline et al. 2025 (arXiv:2510.00111) identified JADES-GS-BD-23 as a brown dwarf. Lorenzoni et al. 2011 catalogued the HST source ERS.YD9 as a z ~ 8 galaxy candidate. This page shows they are the same object and measures its 14-year proper motion. The prior-report check is incomplete: SIMBAD, ASAS-SN were not reachable or not checked (`known_check`).
- **Same object** (a post-hoc check: the method was not frozen before the HST source was seen). The JWST-only motion predicts where the dwarf was in each HST stack. The HST 2009-09-20 stack has a source 0.085" from that prediction (tie SNR 6.3). A weaker 2010-10 to 2012-02 stack supports it (tie SNR 3.8). Without using JWST, the ERS.YD9 catalogue position, corrected for the measured catalogue frame offset, lands 0.034" from the prediction. The 2023 position is empty in HST, and the old positions are empty in JWST forced photometry.
- **Chance alternatives.** Noise peaks at both predicted spots: 7.4e-05 (95% upper limit 0.00014; the second stack's peak has search SNR 5.3 and tie SNR 3.8, and the motion smears it by about 90 mas). A static source near the prediction that JWST misses: 5.1e-05 (95% upper limit 0.00023); this number is set mostly by the assumed Gaussian position error. A peak search near the 2010-2012 position does find an SNR 5.2 source in one F444W image (`DETAILS.md`).
- **Tests that could fail.** Stationary fakes through the JWST pair reach at most 18.2 mas/yr, against the observed 66.3. The JWST-only motion agrees with the adopted one to 0.01 and 0.44 sigma (E, N), though a stationary z = 14 galaxy control was marginal (p = 0.0331; JWST pair errors may be low by about 1.6x). Published brown-dwarf motions are recovered through JWST pairs (7 of 14 pairs measured, max |z| = 1.33; partly shared data). No known-answer object could be put through the HST tie.

## Measured

- Adopted motion (HST 2009 -> JWST 2023): (mu_E, mu_N) = (65.8, -8.0) ± 4.3 mas/yr per axis; 66.3 mas/yr in total. Displacement 0.939" = 15.4 sigma.
- HST 2010-10 to 2012-02 -> JWST: (64.6, -9.2) ± 12.0 mas/yr.

## Inferred

- **Distance** is not measured here. The three SED fits of arXiv:2510.00111 disagree and span 1010-1500 pc. That gives a tangential velocity of 318-472 km/s and a height of 0.80-1.20 kpc below the plane.
- **Population.** With Bensby et al. 2014 solar-neighbourhood velocity ellipsoids, which are only approximate at this height, the thin disk is disfavoured at > 3 sigma beyond 325 pc and the thick disk beyond 625 pc (900 pc with a hotter, more lagging thick disk). The halo is consistent at 300-1750 pc.

## Confidence

- **Same object:** high, computed.
- **The motion:** high, computed. It rests mainly on one HST stack.
- **Thick disk disfavoured:** computed, approximate.
- **Halo membership:** a judgment call. It needs a parallax or a radial velocity.

## Left out

- The full error budget, neighbour-galaxy tests, static-source details, controls, catalogue frame offsets and every excluded HST product: `findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/DETAILS.md`. Method changes, and a rule freeze that cannot be verified: `AMENDMENTS.md`.
- Not tried: a 2015.94 F153M image, a possible third HST epoch.

## Open questions

- A parallax (about 0.75 mas at 1330 pc) or a NIRSpec radial velocity would test halo membership.
- A follow-up sweep of Bouwens et al. 2015 z >= 6 candidates found this target as the only mover: 1 of 908 screened (0.11%; up to 4.4% if every untestable source moved; 653 of 1561 were not screened, and the test that removed 3 first-pass impostors was added after results were read; `contamination_sweep.json`).

## Reproduce

Run, in order:
1. `python3 -I findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/reproduce.py --cache ./bd23_cache --out findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/results.json`
2. `python3 -I findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/make_figures.py --results findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/results.json --cache ./bd23_cache --assets findings/assets/jades-gs-bd-23-ers-yd9-moving-brown-dwarf`
3. `python3 -I findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/build_md.py --results findings/code/jades-gs-bd-23-ers-yd9-moving-brown-dwarf/results.json --out findings/jades-gs-bd-23-ers-yd9-moving-brown-dwarf.md` (also writes `DETAILS.md`)

This run: started 2026-12-20T18:55:22+00:00, finished 2026-12-20T20:48:17+00:00, Python 3.12.15, numpy 2.5.5, scipy 1.18.1, astropy 8.0.3, photutils 3.1.1, s3fs 2026.9.0, requests 2.34.2.

## Corrections

- none
