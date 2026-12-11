---
id: hd-181327-astrometric-planet-candidate
name: "HD 181327 astrometric planet candidate (unverified, AI-found)"
short_description: "Unverified, AI-found candidate: a 2-Jupiter-mass planet inside a young star's debris disk"
claim: "Unverified candidate, found and analysed by AI systems and submitted by a non-astronomer: Gaia DR4 epoch astrometry of HD 181327 is fitted better by the orbit of a companion of about 2 Jupiter masses with a period of about 5 years than by single-star motion. We are not sure it is real; no independent data and no expert review confirm it."
claim_type: new candidate
status: candidate
kind: exoplanet-candidate
moving: false

discoverer: "Joel K"
github:
  - JoelKronander
discovered_date: "2026-12-09"

viewer: figure

images:
  cutout: null
  fov_arcsec: 60
  survey: auto
  figure: "findings/assets/hd-181327-astrometric-planet-candidate/frame-calibration.webp"
  figure_caption: "Left: Hipparcos-minus-Gaia DR4 position offsets in 1991.25 for 203 bright stars within 15 degrees (grey), their median (plus) and HD 181327 (star). Right: orbital period in our own fit from Gaia DR4 alone, with the Hipparcos position uncorrected, and with it corrected for the local offset. An independent package gives periods about half a year longer (see Inferred)."

coords:
  ra_deg: 290.7458034
  dec_deg: -54.5384482
  epoch_mjd: 57936.375

identifiers:
  - "HD 181327"
  - "HIP 95270"
  - "Gaia DR4 6643589352010758400"
  - "TIC 360689837"

summary_rows:
  - label: status
    value: "Candidate, not sure"
    dim: "not verified, not peer reviewed, no expert review"
  - label: how it was found
    value: "By AI systems"
    dim: "an AI coding agent ran the search, a second AI reviewed it; the submitter is not an astronomer"
  - label: period
    value: "about 5 yr"
    dim: "4.8 (4.2 to 6.0) in our fit; 5.5 (4.7 to 6.8) in an independent package"
  - label: companion mass
    value: "about 2 M_Jup"
    dim: "2.0 (1.6 to 2.3) and 2.2 (1.9 to 2.8), assuming a 1.36 M_Sun star"
  - label: orbit vs single star
    value: "ln evidence ratio +16.7"
    dim: "Gaia alone; +15.8 with the 1991 Hipparcos position"
  - label: orbit vs open-ended curvature
    value: "+4.0 on Gaia alone"
    dim: "only +1.0 on the subset Gaia's own pipeline used; +18.0 with Hipparcos"
  - label: independent confirmation
    value: "none"
    dim: "archival velocities are neutral; imaging cannot reach it"
  - label: system context
    value: "water ice in the outer ring (JWST, 2025)"
    dim: "found earlier, beyond about 90 au, 28 times farther out; no link to the candidate is claimed"

viewer_data: {}

reproduce:
  command: null
  files:
    - path: findings/code/hd-181327-astrometric-planet-candidate/evidence_table.csv
      label: Evidence for each model, data selection and prior (the scale-free columns are the ones quoted)
    - path: findings/code/hd-181327-astrometric-planet-candidate/two_code_comparison.csv
      label: Ten fits in two codes (ours and ExoPlanetLab), Gaia alone and with Hipparcos
    - path: findings/code/hd-181327-astrometric-planet-candidate/injection_test.csv
      label: Injection test, 7,200 simulated data sets (counts and distributions per case)
    - path: findings/code/hd-181327-astrometric-planet-candidate/controls_3000.csv
      label: The same fits on 3,000 quiet stars, 199 accelerating stars and the first 323 controls
    - path: findings/code/hd-181327-astrometric-planet-candidate/controls_all323.csv
      label: First control run, 323 bright stars
    - path: findings/code/hd-181327-astrometric-planet-candidate/local_frame_offsets.csv
      label: Hipparcos-minus-DR4 offsets of the 203 nearby bright stars
    - path: findings/code/hd-181327-astrometric-planet-candidate/frame_corrected_orbit.csv
      label: Orbit fits with the Hipparcos position corrected (earlier fixed-prior evidence values, superseded for the curvature comparison)
    - path: findings/code/hd-181327-astrometric-planet-candidate/rv_evidence_ratio.csv
      label: Test of archival HARPS velocities against the predicted orbit
  repo: null
  data_inputs: "Gaia DR4 epoch astrometry and nss_acceleration_astro row for source 6643589352010758400; gaia_source rows and epoch astrometry for the control and nearby stars; Hipparcos 2007 reduction (catalogue I/311 and the intermediate astrometric data, Java tool 2014 release, star 95270); Hipparcos-Gaia Catalogue of Accelerations (EDR3) and Kervella et al. 2022 proper-motion anomalies; HARPS spectra and velocities from the ESO archive, DACE and HARPS-RVBank; published NACO masking and PIONIER limits; ALMA archive CO cubes."

credit:
  observed_by: "ESA Gaia mission and DPAC (Gaia DR4); ESA Hipparcos; ESO HARPS, NACO and PIONIER; ALMA (archival and published data)"
  measured_by: "AI systems directed by Joel K: an AI coding agent ran the fits, and Claude (Anthropic) reviewed them and re-ran the main checks. ExoPlanetLab 1.2.0 (D. Hobbs) was used unchanged as an independent fitting code."
  found_by: "An AI coding agent running a search set up by Joel K, who is a computer scientist and not an astronomer"

data:
  survey: "Gaia DR4 epoch astrometry"
  release: "Gaia DR4 (2 December 2026); Hipparcos 2007 reduction; ESO HARPS archive"
  usage_rules: "Only derived quantities and small derived tables are included. No raw survey data are redistributed."

known_check:
  date: "2026-12-11"
  sources:
    - "Gaia DR4 archive: gaia_exoplanet_candidates, nss_two_body_orbit, nss_acceleration_astro"
    - "ExoFOP-TESS page for TIC 360689837"
    - "arXiv search for HD 181327, newest first, and web searches on 2026-12-10 and 2026-12-11"
    - "arXiv:2611.26774 (Lagrange et al., Gaia DR3 companion search in 94 debris-disk stars, accepted by A&A)"
    - "arXiv:2501.01387 (Fox and Wiegert, MNRAS 2026, doi:10.1093/mnras/stag1600)"
    - "Skydex findings folder, searched for this star's names on 2026-12-11"
    - "NASA Exoplanet Archive (lookup failed on both days)"
    - "SIMBAD (lookup failed on both days)"
  result: "No planet detection or planet candidate from data was found for this star in the sources that answered. Gaia DR4 lists it in nss_acceleration_astro, so the non-linear motion itself is Gaia's result; it is not in gaia_exoplanet_candidates or nss_two_body_orbit. ExoFOP lists no TOI or CTOI. Two papers bear on it. Lagrange et al. (arXiv:2611.26774) analysed this star with Gaia DR3, the Hipparcos-Gaia proper-motion difference and imaging, and report no companion; our digitised reading of their limit figure puts their 90 percent exclusion near 8 Jupiter masses at this orbit, above the candidate, but their text quotes 1 to 2 Jupiter masses beyond about 3 au, and if the text is right the candidate is in tension with it. Fox and Wiegert (arXiv:2501.01387) propose a different planet from a model of the disk: 2 to 4 Jupiter masses on a circular orbit near 70 au, to explain an arc seen by HST. That is a proposal and not a detection, it lies about 20 times farther out than this candidate, and it would accelerate the star 100 to 200 times less than Gaia measures, so it is not the source of this signal; neither proposal supports or excludes the other. The NASA Exoplanet Archive and SIMBAD lookups returned errors, so those two are unknown, not clear."

reported_to: "not yet"
---

## Evidence

**Read this first: we are not sure this is real.**

- **Found by AI.** An AI coding agent ran the search and the fits on the public Gaia data. A second AI system (Claude, from Anthropic) reviewed the work and re-ran the main checks. Two AI systems agreeing is not independent confirmation.
- **The submitter is not an expert.** Joel K is a computer scientist, not an astronomer, and cannot vouch for the astrophysics himself.
- **Nobody qualified has checked it.** No astronomer has reviewed it, it is not peer reviewed, and no independent measurement confirms it.
- Treat every number below as provisional. The work was done in the nine days after the Gaia DR4 release.

What the checks show, strongest first, with the weak points marked:

- **The curved motion is Gaia's own result.** Gaia DR4 flags non-linear motion for this star (table `nss_acceleration_astro`, significance 7.2). Refitting the public epoch astrometry reproduces that solution (chi-square 595.06 against the catalogue's 595.04). About one in ten Gaia sources of this brightness has such a solution, and this one is small for its class. Our claim is the interpretation: that the curve is part of a closed, roughly 5-year orbit.
- **Orbit against a single star.** A Keplerian orbit is preferred with a ln evidence ratio of +16.7 on Gaia alone (599 along-scan CCD observations, 68 transits) and +15.8 when the 1991 Hipparcos position is added. On the 396 observations that Gaia's own non-single-star pipeline used, the figures are +14.0 and +12.1.
- **Orbit against open-ended curvature (weak on Gaia alone).** With a scale-free prior on the acceleration terms, the orbit beats an acceleration-plus-jerk model by +4.0 on Gaia alone (3.7 to 4.4 depending on the longest period allowed). An independent package, ExoPlanetLab 1.2.0, run unchanged, gives +2.9 to +3.0. On Gaia's 396-observation subset the margin is only +1.0. So Gaia alone shows curved motion clearly and a closed orbit only modestly.
- **Adding Hipparcos (depends on a correction we made).** With the 1991 Hipparcos position the margin over curvature rises to +18.0 (+14.6 on the subset), because steady curvature cannot hold for 26 years. This step relies on shifting the Hipparcos position by about 1 mas to match the Gaia DR4 frame, a correction we measured ourselves from about 200 nearby bright stars (figure, left).
- **Injection test.** We simulated 7,200 data sets at Gaia's real scan times and fitted each one. With a planet like the candidate put in, 74 of 300 (Gaussian noise) and 81 of 300 (resampled real residuals) gave a result like the measured one (margin 2.5 to 5.5 and period 4.5 to 6.5 years). With a 12-year companion tuned to give the same acceleration, 3 and 4 of 300 did; with 20- to 80-year companions, 0 or 1; with no signal, none. The measured result is therefore 20 to 25 times more likely under the candidate than under the best long-period alternative (conservative lower bound 7.5 to 8). The window is our choice; other reasonable windows give 17 to 68. With no signal, none of 1,200 data sets came near the orbit-over-single value (largest +1.5).
- **Controls.** The same fits on 3,000 bright stars that Gaia treats as single: 2 reach this star's curvature evidence and 1 reaches its orbit-over-single value. Both are distant blue supergiants with strong Hipparcos-Gaia accelerations. None of the 2,683 controls closer than 200 pc does (a cut we made after seeing the result). Limit of this test: the controls exclude stars in Gaia's non-single-star tables, so it cannot say how often Gaia's own acceleration solutions are spurious. Among 199 stars that Gaia does flag as accelerating, 29 reach the orbit-over-single value, so that value alone is not special.
- **A stellar companion instead of a planet.** A companion above 13 Jupiter masses beyond 8 au fits 0.34% of the Gaia-only posterior and none of it once Hipparcos is included. A pair of nearly equal stars whose light cancels most of the wobble is excluded by archival HARPS line shapes, NACO masking and PIONIER interferometry taken together, for all four such pairs we built. No one of the three does it alone, and the HARPS statistic was chosen after seeing the data.
- **Published limits.** One published search found no companion, and one paper proposes a different planet much farther out; both are described in the known-object check. The Hipparcos-Gaia proper-motion difference agrees with the orbit's prediction within 1 sigma in both published catalogues.
- **Internal consistency.** Halves of the data (by field of view, by CCD strip, by time) agree within 1.9 sigma, and dropping any one transit lowers the evidence by at most 15%. Scan-angle terms, which would point to an instrument artefact, are not preferred (+0.7 and -0.3).
- **One check went the wrong way.** Between Gaia DR3 and DR4 the change in the catalogue proper motion in Dec is 3.0 sigma away from what the orbit predicts (2.4 sigma with inflated errors); the change in RA matches. The DR4 epochs cut to the DR3 time span do match, which points to calibration differences between releases, but we cannot show that.
- **Independent data.** None confirms it. Archival HARPS velocities (2003 to 2017) are neutral: ln evidence ratio between -0.4 and +0.4 across four reductions.

## Measured

- Gaia DR4 acceleration: 0.0699 +/- 0.0098 mas/yr^2 in RA and -0.0061 +/- 0.0076 in Dec; jerk 0.0254 +/- 0.0201 (RA) and 0.0732 +/- 0.0164 (Dec) mas/yr^3.
- Excess scatter about a single-star fit: 41.8 micro-arcseconds, against a median of 7.9 for the first 323 control stars.
- Photocentre semi-major axis: 91 micro-arcseconds (68% range 74 to 116) with Hipparcos; 103 (79 to 170) on Gaia alone.
- Hipparcos-minus-DR4 position offset in 1991.25: (+0.69, +0.76) mas for this star; median (+1.11, +0.85) mas for 203 bright stars within 15 degrees. A second measurement with 191 stars gives (+1.17 +/- 0.07, +0.82 +/- 0.05).
- HARPS: 64 exposures on 26 nights (2008 to 2017) plus two from 2003; scatter about 15 m/s.

## Inferred

These assume a dark companion, a stellar mass of 1.36 solar masses and the DR4 parallax of 20.86 mas. Ranges are 68% unless stated.

- **Period.** Our fit with the corrected Hipparcos position: 4.8 yr (4.2 to 6.0; 95% range 3.7 to 8.2). ExoPlanetLab with the Hipparcos intermediate data and the same correction: 5.5 yr (4.7 to 6.8; 95% range 4.1 to 10.5). The difference comes mostly from its heavier-tailed noise model. On Gaia alone: 5.5 yr (4.4 to 8.5) in our fit and 5.6 to 6.2 in ExoPlanetLab, with a tail to much longer periods.
- **Companion mass.** 2.0 Jupiter masses (1.6 to 2.3) in our fit; 2.2 (1.9 to 2.8) in ExoPlanetLab. On Gaia's own subset: 2.4 (2.0 to 3.0).
- **Orbit size.** Semi-major axis 3.2 au (2.9 to 3.7), about 0.066 arcsec on the sky, far inside the debris ring at 84 au.
- **Context, not evidence.** JWST has detected water ice in this star's outer debris ring, beyond about 90 au (Xie et al. 2025, Nature 641, 608, doi:10.1038/s41586-025-08920-4). The candidate lies about 28 times closer to the star, and nothing in this analysis connects the two.
- Eccentricity and inclination are poorly constrained (eccentricity 0.26, 0.08 to 0.52; inclination 43 degrees, 24 to 59). The orbit runs clockwise on the sky in every posterior draw of both codes.
- The orbit is tilted 24 degrees (13 to 35) from the debris disk's plane. Whether it turns the same way as the disk is unknown: the disk's rotation sense is not securely measured.
- Predicted velocity semi-amplitude 19 m/s (10 to 29), comparable to the star's activity scatter. Adding the HARPS velocities to the fit gives 4.3 yr (4.1 to 5.7) and 1.8 Jupiter masses.

## Confidence

A judgment, not a computed probability, and it is the reviewing AI's judgment: roughly 4 in 5 that a planet-mass companion is there, and roughly 2 in 3 that it is close to the orbit given here. An expert may well put both lower. We would not call this a detection. The evidence ratios above compare specific models and are not false-alarm probabilities. The largest unknown is how often Gaia DR4 acceleration solutions of this size are spurious for bright stars, which we could not measure.

## Left out

- FEROS spectra from 2017 and 2018 and three CHIRON exposures (2019, 2023) were located but not reduced.
- VLT/ERIS imaging frames in the ESO archive were not reduced. VLTI/GRAVITY observations exist but are not yet public.
- Our own fit uses only the Hipparcos position, not its proper motion. A variant using the Hipparcos-Gaia Catalogue of Accelerations gives a longer period, 6.1 yr (4.9 to 8.3); it reuses part of the Gaia data and is not the headline.
- The first analysis used a fixed, wide prior on the acceleration terms and gave larger margins over curvature (+9.5 on Gaia alone, +28.6 with Hipparcos). Those are superseded by the scale-free values above; one attached table still lists them and is labelled so.
- The limit curve of Lagrange et al. was digitised from their figure by us and has not been checked against their data.

## Open questions

- How often are Gaia DR4 acceleration solutions at this significance spurious for stars this bright? Our controls cannot answer it.
- Why do two codes differ by about 0.6 yr in period, and which noise model is right?
- Does the limit in Lagrange et al.'s text (1 to 2 Jupiter masses beyond 3 au) or the one in their figure apply at this orbit?
- Why does the DR3-to-DR4 proper-motion change in Dec miss the prediction?
- Gaia DR5 will roughly double the time baseline and should settle whether the orbit closes.
- A multi-year radial-velocity campaign could test the predicted signal, but the star's activity scatter is as large as the signal.
- Direct imaging cannot reach it at present: 0.066 arcsec is inside the innermost published limit (0.097 arcsec).

## Reproduce

All inputs are public and listed in `data_inputs`. The attached tables hold the evidence values, the two-code comparison, the injection and control results, the frame-offset measurements and the velocity test. Our own fitting code is in a private repository and is not attached, so our fits cannot be rebuilt from this entry alone. The independent fits can: ExoPlanetLab 1.2.0 (public, GPL-3.0, commit 05685a6) was run unchanged as

`python3 epl.py --source-mode gaia_dr4 --source-id 6643589352010758400 --rv-mode none --solver emcee --set evidence=1 --set n_fit=1 --set m_star_msun=1.36 --set parallax_mas=20.861 --seed 11`

with `--set astro_noise=gauss` for the Gaussian runs (seeds 12 and 13), and with `--set hipparcos=1 --set hip_id=95270 --set hip_rv=0.0739` plus the Hipparcos intermediate-data archive in place of `evidence=1` for the Hipparcos runs. For the frame-corrected run the Hipparcos reference position was shifted by the median offset in the frame table.

## Corrections

None yet.
