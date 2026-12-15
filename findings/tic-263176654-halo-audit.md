---
id: tic-263176654-halo-audit
name: "TIC 263176654.01"
withdrawn: true
short_description: "Withdrawn. This candidate audit did not establish a planet around a star born in another galaxy."
claim: "Gaia velocities predict a stellar companion at the published TESS period and near eclipse phase, strongly disfavoring the planet interpretation of TIC 263176654.01."
claim_type: link
kind: "Exoplanet candidate audit, likely grazing stellar binary"
moving: false
discoverer: "Logan Jacobs, Tampa Florida"
github: [thelifeoflogn]
discovered_date: "2026-12-14"
viewer: figure
images:
  survey: dss2
  fov_arcsec: 100
  figure: findings/assets/tic-263176654-halo-audit/audit.png
  figure_caption: "Gaia velocity means in eighth-cycle bins with formal errors and separate fits to unbinned visits. TESS median losses in 15-minute bins. Dotted lines mark Bashi et al.'s predicted dip."
coords:
  ra_deg: 17.90061253
  dec_deg: -80.34561889
  epoch_mjd: 57936.375
identifiers: ["TIC 263176654", "Gaia DR3 4631496645276178048", "Gaia DR4 4631496645276178048", "2MASS J01113747-8020390", "L 11-3"]
summary_rows:
  - {label: "TESS period", value: "5.104095 d", dim: "Bashi et al."}
  - {label: "Gaia velocity swing", value: "32.83 km/s", dim: "semi-amplitude at TESS period"}
  - {label: "Minimum mass", value: "0.25 solar", dim: "circular, primary 0.664 solar"}
viewer_data: {}
reproduce:
  command: "python3 findings/code/tic-263176654-halo-audit/rebuild.py"
  files:
    - path: findings/code/tic-263176654-halo-audit/eccentric.py
      label: eccentric.py
    - path: findings/code/tic-263176654-halo-audit/field.py
      label: field.py
    - path: findings/code/tic-263176654-halo-audit/gaia.csv
      label: gaia.csv
    - path: findings/code/tic-263176654-halo-audit/hosts/protocol.md
      label: hosts/protocol.md
    - path: findings/code/tic-263176654-halo-audit/plot.py
      label: plot.py
    - path: findings/code/tic-263176654-halo-audit/protocol.md
      label: protocol.md
    - path: findings/code/tic-263176654-halo-audit/README.md
      label: README.md
    - path: findings/code/tic-263176654-halo-audit/rebuild.py
      label: rebuild.py
    - path: findings/code/tic-263176654-halo-audit/rv_protocol.md
      label: rv_protocol.md
    - path: findings/code/tic-263176654-halo-audit/tess/inputs.csv
      label: tess/inputs.csv
    - path: findings/code/tic-263176654-halo-audit/tess/measure.py
      label: tess/measure.py
    - path: findings/code/tic-263176654-halo-audit/tess/pixel_protocol.md
      label: tess/pixel_protocol.md
    - path: findings/code/tic-263176654-halo-audit/tess/pixels.csv
      label: tess/pixels.csv
    - path: findings/code/tic-263176654-halo-audit/tess/pixels.py
      label: tess/pixels.py
    - path: findings/code/tic-263176654-halo-audit/tess/pixels.txt
      label: tess/pixels.txt
    - path: findings/code/tic-263176654-halo-audit/tess/protocol.md
      label: tess/protocol.md
    - path: findings/code/tic-263176654-halo-audit/tess/QLP-development.csv
      label: tess/QLP-development.csv
    - path: findings/code/tic-263176654-halo-audit/tess/QLP-test.csv
      label: tess/QLP-test.csv
    - path: findings/code/tic-263176654-halo-audit/tess/README.md
      label: tess/README.md
    - path: findings/code/tic-263176654-halo-audit/tess/run.py
      label: tess/run.py
    - path: findings/code/tic-263176654-halo-audit/tess/stats.txt
      label: tess/stats.txt
    - path: findings/code/tic-263176654-halo-audit/tess/timing.py
      label: tess/timing.py
    - path: findings/code/tic-263176654-halo-audit/tess/timing.txt
      label: tess/timing.txt
    - path: findings/code/tic-263176654-halo-audit/velocities.py
      label: velocities.py
  data_inputs: "Gaia DR4 RvsEpochParametersSingle and NSS, TESS QLP and TESScut, NASA Exoplanet Archive. Two manifests pin the public inputs."
credit:
  observed_by: "ESA Gaia and DPAC, NASA TESS, MIT QLP, STScI MAST and TESScut"
  measured_by: "Survey teams for archive products. Logan Jacobs with OpenAI Codex for the cross-survey epoch analysis and controls."
  found_by: "Bashi et al. reported the transit candidate. Gaia DPAC measured the SB1 orbit and Sean Russell highlighted it. Logan Jacobs tested the match in time and companion mass."
data:
  survey: "Gaia and TESS"
  release: "Gaia DR4 and TESS sectors 1, 13, 28, 66, 68, 93, 95"
  usage_rules: "Public archive analysis. ESA Gaia data retain CC BY-NC 3.0 IGO terms. Original survey files are fetched separately."
known_check:
  date: "2026-12-14"
  sources: ["Gaia DR3 and DR4", "ExoFOP-TESS", "NASA Exoplanet Archive PSCompPars and TOI", "SkyDex and GitHub", "OpenAlex", "arXiv", "Zenodo", "VSX", "SIMBAD via SkyDex checker"]
  result: "Known candidate and known single-lined binary. This tests their association. No claim of first identification."
reported_to: "not yet"
---

## Evidence

The star moves fastest toward us about a quarter cycle after the dip. At the dip itself its radial velocity falls through the system velocity, just where a companion crossing in front of the star would put it. The motion is far too large for a planet.

This tests a lead for [Rohan Naidu’s hunt](https://skydex.org/hunts). [Bashi et al.](https://doi.org/10.1093/mnras/stag1386) reported a grazing candidate on their accreted-halo list with [Fe/H] = −0.934 and warned about binaries. [Sean Russell, AS-027](https://doi.org/10.5281/zenodo.25089054) already highlighted the Gaia spectroscopic binary and acceleration. This audit connects the measured velocities to the eclipse predictions. The hunt remains open.

## Measured

The DR3 position propagated to J2017.5 matches DR4 within 0.01 arcsec. The ID also matches [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=263176654). ICRS coordinates above use J2017.5. The star moves about 0.35 arcsec per year.

* **Gaia.** A floating-mean search from 1 to 40 days on 43 clean velocities peaks at 5.10397 days. At the published TESS period of 5.104095 days, an error-weighted sinusoid explains 95.36% of the weighted variation. The first 25 visits predict the last 18 with 93.6% less weighted squared error than the training mean. The amplitude is 32.83 km/s (visit bootstrap 95% interval 30.48–35.40). The falling crossing is −0.0110 cycles from BJD TDB 2458330.0693 (−0.0226 to +0.0010). This test fixed the period to the TESS value.
* **TESS.** With that published clock held fixed, the median central loss was 1,307 ppm in 15 events in sectors 1, 13 and 28 and 1,675 ppm in 17 events in sectors 66, 68, 93 and 95. Both odd and even events dimmed. Simple aperture flux gave 1,359 and 1,723 ppm. Sector 95, beyond the original search, gave 1,399 ppm in four events. It is included in the later split. The best early secondary at phase 0.497 failed in later data (−311 ppm).
* **Localization.** Across 34 usable pixel events, simultaneous profile fits gave median losses equivalent to 1,797 ppm of target light at the target and 134 ppm at Gaia 4631495885066016128 about 21 arcsec away. The median paired contrast was 1,561 ppm. All 2,000 shifted controls were lower. Injecting losses into control differences classified the two positions correctly 100% and 99.7% of the time in aggregate. **Sector 95 alone failed localization** (295 of 2,000 controls at least as strong and about 88% injection recovery). The prespecified two-split requirement for unique attribution failed.

## Controls and limitations

Without a period prior, the same velocity search recovered a 5.37385-day Gaia binary at 5.37358 days. The largest power for 51 Peg was 0.316, below the 0.5 threshold. At the TESS period, zero of 10,000 shuffles of velocity/error pairs and zero of 1,000 field stars with similar sampling and errors reached the target power. None of 10,000 log-uniform periods on these visits matched it either. In a further test, none of 1,000 shuffles matched the peak when the entire 1–40 day frequency search was repeated. The random trials do not measure a planet probability. TESS recovered WASP-18 b at 0.941439 days without a period prior. Zero of 2,000 common phase shifts matched the dip in either main split, and 8 did in sector 95 alone. Shifts overlap.

The search considered four [Sun et al.](https://doi.org/10.1093/mnras/stag1502) candidates and the Bashi accreted finalist. The prior binary tip was known. Against the short binary, 795 of 10,000 simulated sets of five unrelated periods from 1 to 40 days gave some match within 1% including half and double periods. Only 162 of 10,000 matched in the same slot. Period agreement alone is insufficient. Test plans were frozen locally in stages, with pixel tests specified after light-curve inspection. Some earlier TESS observations overlap the published selection. Gaia catalog and epoch fits reuse the same spectra.

## Inferred

Gaia reports 5.103804 ± 0.000312 days, K₁ = 33.52 ± 1.47 km/s and eccentricity 0.057 ± 0.036. The periods differ by 0.93 combined standard errors. The nominal Gaia period carried forward from the published eclipse epoch misses the later dips. The tighter TESS period fits the velocities well.

For a primary of 0.664 solar masses from Bashi et al., the circular fit gives a mass function of 0.0187 solar masses and an edge-on minimum companion mass of 0.250 solar masses. The Gaia elements give 0.256. Even taking a 0.50 solar mass primary, lowering the Gaia amplitude by three quoted errors and raising eccentricity by three yields 0.180. This sensitivity check is illustrative. An exploratory eccentric fit at the TESS period places conjunction 0.024 cycles early. Forcing it to the published eclipse time increases chi-squared by 5.48 for one constraint. The phase agreement is imperfect.

## Confidence

The 5.1-day spectroscopic companion is stellar under these assumptions. A grazing stellar eclipse is the leading explanation of the dips. An unrelated blended variable or another component remains possible. Neither an accreted birthplace nor a third body follows from this analysis.

## Left out

One of 44 velocities had a nonzero outlier status. Restoring it yields 32.81 km/s. Dropping any one clean visit gives 32.03–33.23 km/s. Sectors 27, 67 and 94 lacked usable target coverage in the tested products. Pixel and aperture series share exposures.

NASA confirmed and TOI queries returned the TOI-700 control and no target row. ExoFOP listed no TOI for this ID. OpenAlex recovered Bashi by Gaia ID. Identifier and coordinate-string checks in arXiv, Zenodo and OpenAlex cannot exclude earlier work. Direct SIMBAD requests failed. The SkyDex checker recovered L 11-3 and the Gaia binary. It found no VSX entry within 20 arcsec. Its NED and Gaia planet requests timed out. A direct retry retrieved 9,595 Gaia DR4 exoplanet candidate rows with no matching source ID. No novelty inference relies on those absences.

## Open questions

Resolved photometry at a predicted eclipse and precise velocities through conjunction could test the remaining timing offset and distinguish the faint neighbor. This audit concerns only the proposed 5.104-day planet.

## Reproduce

Run the command above in a dedicated copy. See the [analysis notes](https://github.com/macrogrants/skydex/tree/main/findings/code/tic-263176654-halo-audit) for input hashes, time conversions, assumptions, local freezes and survey credits.

## Corrections

2026-12-14 (Tampa) · Withdrawn. Publication was authorized only for a solution to the hunt. This audit did not establish a qualifying planet and was submitted in error. The measurements remain unchanged.
