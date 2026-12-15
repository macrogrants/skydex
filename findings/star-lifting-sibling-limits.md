---
id: star-lifting-sibling-limits
name: Star lifting limits from wide-binary and open-cluster siblings
batch_count: null
short_description: No mined star found among 119 wide-binary twin pairs, ~1,800 cluster stars or 6,071 subgiant pairs
claim: 'A search for stars whose surface chemistry or mass no longer matches the stars born with them (the expected trace of
  "star lifting", a civilisation mining its own star) finds no [Fe/H] mismatch without an ordinary explanation among 119
  wide-binary twin pairs (GALAH DR4, APOGEE DR17, Gaia DR3 GSP-Spec) and about 1,800 open-cluster stars compared with
  same-temperature siblings. Twins agree to 0.04-0.09 dex (robust sigma). Among 6,071 wide pairs within 500 pc that contain a
  subgiant and a main-sequence star, 81 (1.3 %) are inverted (the main-sequence companion is more massive than the turn-off,
  which mass loss from the evolved star would cause). That is the level expected from ordinary blue stragglers, and 48 of
  the 81 show signs of an unresolved companion. So at most ~1.6 % (95 %) of such subgiants can have lost enough mass to
  fall below their companion.'
claim_type: null-result
kind: technosignature-null-result
moving: false

discoverer: "Troy (@troymessinger), technosignature-search project"
github: [troymessinger]
discovered_date: "2026-12-15"

viewer: data-plot

images:
  cutout: null
  cutout_label: null
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null

identifiers: []

summary_rows:
  - label: wide-binary twin pairs (GALAH / APOGEE / GSP-Spec)
    value: "59 / 49 / 11"
    dim: "dTeff < 300 K, dlogg < 0.3; El-Badry et al. 2021 pairs with R < 0.1"
  - label: twin [Fe/H] scatter (robust sigma)
    value: "0.071 / 0.044 / 0.089 dex"
  - label: "[Fe/H] flags (>= 0.2 dex and >= 5 sigma)"
    value: "1 pair, 12 cluster stars; all explained"
    dim: "cool-star fit, RV mismatch, unresolved companion, fast rotation"
  - label: inverted subgiant pairs within 500 pc
    value: "81 of 6,071 (1.3 %)"
    dim: "48 with RUWE > 1.4 or a Gaia non-single-star solution"
  - label: lithium flags still unvetted
    value: "2 F-star pairs, 1 Praesepe star"

viewer_data:
  export_pill: "No mined star found among birth siblings"
  plot:
    mode: scatter
    title: "Empirical main-sequence ridge used for the inverted-pair test (wide binaries within 500 pc)"
    x_label: "BP-RP (mag)"
    y_label: "M_G (mag)"
    series:
      - label: "Main-sequence ridge"
        points: [[0.25, 1.913], [0.45, 2.526], [0.65, 3.494], [0.85, 4.669], [1.05, 5.65], [1.25, 6.358], [1.45, 6.937], [1.65, 7.451], [1.85, 7.966], [2.05, 8.502], [2.25, 9.056], [2.45, 9.652], [2.65, 10.226], [2.85, 10.86], [3.05, 11.479]]

reproduce:
  command: "Dispatch the star-lifting workflow (python -m pipeline.track_l.run)"
  files:
    - path: findings/code/star-lifting-sibling-limits/summary.json
      label: Pipeline summary (statistics per test, thresholds, top candidates, provenance)
  repo: "https://github.com/troymessinger/technosignature-search/tree/de14b9ccbce6f29ba89f4f2694e5267b117f2d30"
  data_inputs: "El-Badry, Rix & Heintz 2021 wide binaries and shifted chance-alignment catalogue (VizieR J/MNRAS/506/2269, CfA mirror); Hunt & Reffert 2023 open-cluster members (VizieR J/A+A/673/A114); GALAH DR4 allstar 240705; APOGEE DR17 allStarLite; Gaia DR3 astrophysical_parameters (GSP-Spec) and gaia_source (RUWE, RV, non_single_star). Method: docs/track_l.md; results: results/track_l/."

credit:
  observed_by: "GALAH (AAT/HERMES), SDSS-IV APOGEE, Gaia (ESA/DPAC)"
  measured_by: "technosignature-search pipeline (pipeline/track_l/), run in GitHub Actions by AI agents (Claude) for @troymessinger"
  found_by: "Troy (@troymessinger), technosignature-search Track L"

data:
  survey: "GALAH DR4, APOGEE DR17, Gaia DR3"
  release: "GALAH DR4 (allstar 240705); APOGEE DR17 (synspec_rev1); Gaia DR3"
  usage_rules: "Public archive data."

known_check:
  date: "2026-12-15"
  sources:
    - "Skydex findings: no entry mentions star lifting or stellar engineering"
    - "Literature known to us: star lifting proposed by Criswell (1985); wide-binary chemical homogeneity studied for planet engulfment (e.g. Hawkins et al. 2020, Spina et al. 2021); blue stragglers in wide binaries are known"
  result: "We know of no published search for star lifting using sibling chemistry or inverted-evolution pairs. This was a quick check, not a full review."

reported_to: "not yet"
---

## Evidence
- **Idea:** mining a star (star lifting) removes surface material and lowers its mass. Stars born together start with the same composition to a few hundredths of a dex, and in a coeval pair the more massive star always evolves first. A mined star should therefore differ chemically from its siblings, or be an evolved star lighter than its main-sequence companion.
- **Binary twins:** El-Badry et al. 2021 pairs with chance-alignment R < 0.1 and both stars G < 16, matched to each survey's clean stars (GALAH flag_sp = 0 and S/N > 30; APOGEE STAR_BAD unset, FE_H_FLAG = 0, S/N > 70; GSP-Spec first 13 flags 0). Errors are rescaled so that twins have unit robust scatter (APOGEE needs a factor of 3.9). A flag needs |d[Fe/H]| >= 0.2 dex and >= 5 sigma.
- **Open clusters:** Hunt & Reffert 2023 members with probability >= 0.7, open clusters only (globulars such as omega Cen have real spreads). Each star is compared with >= 5 siblings within 400 K and 0.5 in logg, which cancels Teff-dependent survey systematics such as cool dwarfs fitted too metal-poor. A flag needs >= 0.25 dex and >= 5 sigma.
- **Lithium:** Teff twins (within 150 K) and same-Teff cluster siblings, flagged at >= 1 dex and >= 4 sigma. Upper limits count only on the low side.
- **Inverted pairs:** an empirical main-sequence ridge from the pairs themselves. Evolved means > 1 mag above the ridge with BP-RP 0.55-1.3 and M_G 1.5-4.5. Inverted means the main-sequence companion is >= 0.5 mag brighter and >= 0.1 mag bluer.
- **Mimic checks on every flag:** RV offset > 5 km/s, Gaia RUWE > 1.4 or a non-single-star solution, Teff < 4000 K, vsini > 20 km/s.

## Measured
- [Fe/H] in twins: 0 of 59 GALAH pairs flagged, 1 of 49 APOGEE (a cool-star fit), 0 of 11 GSP-Spec. Median |d[Fe/H]|: 0.050 / 0.030 / 0.060 dex.
- [Fe/H] in clusters: 0 of 497 GALAH stars (24 clusters) and 12 of 1,304 APOGEE stars (55 clusters) flagged. All 12 show an RV mismatch, an unresolved companion, fast rotation or a cool-star fit.
- Lithium: 2 of 38 twin pairs flagged. Both are F stars at 6,050-6,300 K, where one star has A(Li) 2.6-2.9 and its companion only an upper limit of about 1.2. 2 of 384 cluster stars flagged: one in NGC 1901 with an RV mismatch, and a Li-rich F star in Praesepe (Gaia DR3 661221764391246080).
- Inverted pairs: 109,868 pairs within 500 pc, 6,071 with a subgiant and a main-sequence star, 81 inverted (1.3 %). 48 of the 81 have an unresolved-companion sign.

## Inferred
- The binary and cluster tests rule out star lifting that changes surface [Fe/H] by more than ~0.2-0.25 dex in the stars tested. They say nothing about mining that leaves the surface composition unchanged.
- An inverted fraction of 1.3 % is about the level expected from blue stragglers, which are made by mergers or mass transfer in inner binaries. Counting every inverted pair as possibly mined gives a 95 % Poisson upper limit of ~1.6 % for the fraction of such subgiants that lost enough mass to fall below their companion.

## Confidence
The counts are computed. The samples are small: spectroscopic surveys cover few wide pairs. The chance-alignment control is too small to use (12 GALAH pairs). The lithium flags and the 33 inverted pairs without a visible mimic have not been checked against the literature. Several of those 33 lie near young star-forming regions, where a pre-main-sequence star mimics a subgiant. No injection test has been run.

## Left out
- LAMOST (much larger lithium samples) is not used yet.
- Gaia DR3 photometry is not corrected for extinction; the 500 pc cut keeps this small but not zero.

## Open questions
- Literature and spectra for the cleanest inverted pairs, starting with those > 2 mag above the main sequence and away from young regions (evolved stars Gaia DR3 5685273640216928000, 2388125515929241856, 3591124135890093056, 333571285039145984, 4457978076733930240, 326392264384555136, 6548573091894783872).
- Rotation and activity of the Li-poor F-star twins (Gaia DR3 6814862752168548736, 5381650410515830272).
- Adding LAMOST lithium, and Gaia DR4 when it is released.

## Reproduce
Code: github.com/troymessinger/technosignature-search (pipeline/track_l/, workflow `star-lifting.yml`, dispatch on main). Results committed in de14b9c: results/track_l/summary.json (attached), candidates.csv and SUMMARY.md. Archive downloads run in GitHub Actions; a re-run queries the archives live.

## Corrections
None yet.
