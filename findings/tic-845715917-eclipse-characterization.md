---
id: tic-845715917-eclipse-characterization
name: 'TIC 845715917 group: eclipse characterization'
short_description: A previously flagged crowded source repeats its eclipses every 4.24 days
claim: Archival TESS analysis characterizes a 4.2383-day repeating eclipse signal in a previously flagged source
  group near TIC 845715917; host identity and companion properties remain unresolved.
claim_type: archival characterization of a previously flagged candidate
kind: candidate eclipsing stellar system
moving: false
discoverer: Rudraksh Monga (@whyismynamerudy)
discovered_date: '2026-12-11'
viewer: data-plot
coords:
  ra_deg: 149.96284343261667
  dec_deg: -66.07556858168127
identifiers:
- TIC 845715917
- TIC 845715911
- TIC 372095377
- TIC 372095348
- Gaia DR4 5245835160846589440
- Gaia DR4 5245835160855110016
- Gaia DR4 5245835160855109888
images:
  cutout: null
  fov_arcsec: 60
  survey: dss2
  cutout_label: Public survey context at the favored source; not a resolved eclipse measurement
summary_rows:
- label: Photometric repeat
  value: 4.238316 d
  dim: formal ±0.000004 d, conditional cycle count
- label: Primary timings
  value: '41'
  dim: 8 sectors, 2195.45-day span
- label: Prior status
  value: TTC Table 2 flag
  dim: not a first-detection claim
- label: Host
  value: Unresolved
  dim: TIC 845715917 favored, not uniquely established
viewer_data:
  plot:
    mode: phase
    x_label: Hours from predicted primary eclipse
    y_label: Relative blended aperture flux
    y_ref: 1
    series:
    - name: Actual TESS S64 phase-bin means (six eclipses)
      points:
      - - -5.993466055500694
        - 0.9996698224683206
      - - -5.522379952044211
        - 1.0006353991384174
      - - -5.040324253327627
        - 0.9996784935547965
      - - -4.558280114442969
        - 0.9996369820560611
      - - -4.087171370414371
        - 1.0006554149119182
      - - -3.5958898174964515
        - 1.0005943692538064
      - - -3.1236708749784157
        - 1.000328162523494
      - - -2.65145194322233
        - 0.9999243517513129
      - - -2.1514554340263
        - 1.000947691744755
      - - -1.6792365150758997
        - 0.9980584541634041
      - - -1.2070176023860566
        - 0.9943066015268686
      - - -0.7113105315301306
        - 0.9887110246488446
      - - -0.23979976143772902
        - 0.9855451296347817
      - - 0.23741667760380855
        - 0.986002969307689
      - - 0.7241586455576694
        - 0.988607699846253
      - - 1.1951089487224902
        - 0.9937530797197678
      - - 1.6818509019212797
        - 0.9986151116370755
      - - 2.159055916985232
        - 0.9995690621543779
      - - 2.630588583790292
        - 1.0008145565705915
      - - 3.1262850645645006
        - 1.0003309780530385
      - - 3.5985039122169837
        - 1.0007663457346603
      - - 4.070722754436752
        - 1.0009119023580313
      - - 4.570719168637879
        - 1.0003681682299812
      - - 5.0429379985434934
        - 0.9997811803328774
      - - 5.515156823533794
        - 1.0001131100573883
      - - 6.006453105126709
        - 1.0003100245025327
reproduce:
  command: python3 findings/code/tic-845715917-eclipse-characterization/analyze.py
  files:
  - path: findings/code/tic-845715917-eclipse-characterization/analyze.py
    label: Portable timetable calculation and optional real-photometry refit
  - path: findings/code/tic-845715917-eclipse-characterization/eclipse_timings.csv
    label: 41 derived primary timings with uncertainties
  - path: findings/code/tic-845715917-eclipse-characterization/phase_binned_photometry.csv
    label: 26 measured phase-bin means, not simulated data
  - path: findings/code/tic-845715917-eclipse-characterization/results.json
    label: Exact fit, public input URLs and checksums, and limits
  - path: findings/code/tic-845715917-eclipse-characterization/catalog_checks.json
    label: Dated catalog responses and bounded duplicate check
  - path: findings/code/tic-845715917-eclipse-characterization/README.md
    label: Reproduction scope and limitations
  - path: findings/code/tic-845715917-eclipse-characterization/live_checker_report.md
    label: Exact pre-submission live validator outcomes, including errors and NED match
  repo: null
  data_inputs: Eight public MAST QLP light curves at exact URLs and hashes in results.json; TESS S64 pixel product
    hash for the displayed derived means. No raw data attached.
credit:
  observed_by: NASA TESS mission, MIT Quick-Look Pipeline and MAST; ESA Gaia mission and DPAC for supporting source
    diagnostics
  measured_by: Rudraksh Monga, with AI-assisted analysis code and evidence review
  found_by: 'Prior eclipse-like flag: Kostov et al. (2025), TESS Ten Thousand Catalog Table 2. This report: archival
    period/timing characterization by Rudraksh Monga.'
data:
  survey: TESS QLP and target pixels; supporting Gaia source diagnostics
  release: Public MAST QLP products, sectors 10, 11, 36, 37, 38, 63, 64, 90; prior Gaia DR4 archive diagnostics
  usage_rules: Public archival observations. Only compact derived measurements and code are included; no raw pixels,
    bulk archive data or illustrative simulations.
known_check:
  date: '2026-12-11'
  sources:
  - TTC J/ApJS/279/50 Tables 2, 3, 4 via VizieR, 180-arcsec cone and table-3 positive control
  - AAVSO VSX via VizieR, 180-arcsec cone and RR Lyr positive control
  - NASA Exoplanet Archive confirmed planets and TOIs, surrounding box and TIC aliases
  - 'Villanova TESS EB field export and TIC 91961 control: unusable response, unknown'
  - 'SIMBAD Harvard TAP, 5-arcsec cone: timeout, unknown'
  - Skydex main at 133d6f9c6f336ca11bd89f89774031ac8bb2e9a2 and 8 open PRs; IDs and bounded positional/text checks
  - 'Skydex external checker; NED TAP 15-arcsec follow-up: nearby WISE/2MASS records, no assigned prefphytype or
    redshift in returned rows'
  result: 'Previously flagged: TTC Table 2 contains TIC 372095377, 845715911 and 845715917. No rows in TTC Tables
    3/4 or queried NASA tables. Four neighboring VSX variables have other periods/classes, not this source group.
    Catalog failures and ASAS-SN coverage remain unresolved; no universal novelty clearance. NED also contains WISEA
    J095950.94-660433.1 about 1.4 arcsec away; returned physical type and redshift are blank. This is catalog context,
    not a confirmed binary solution or a secure source classification.'
reported_to: Prior-catalog author contacted by the submitter; group meeting invitation received, no candidate-specific
  validation. No formal clearing-house submission.
---

## Evidence

**This is a characterization of a previously flagged candidate, not a claim of discovering the cataloged stars or being first to detect their variability.** Kostov et al. (2025), [TTC Table 2](https://vizier.cfa.harvard.edu/viz-bin/VizieR-3?-source=J%2FApJS%2F279%2F50%2Ftable2), already lists TIC 372095377, 845715911 and 845715917 in this close source group. These are earlier unvetted eclipse-like flags, not three independent validated binaries. We have not established that the 4.24-day characterization is unpublished elsewhere.

Real public TESS photometry shows recurring primary eclipses across eight sectors. A conditional linear timetable fits 41 primary timings over 2195.4534750504226 days. Primary and half-phase features support an eclipsing stellar-system interpretation. Difference-image diagnostics across sectors localize the light loss toward the close group rather than the nominal light-curve target TIC 372095348, but cannot resolve its roughly 0.37–2.1 arcsecond components in TESS's approximately 21-arcsecond pixels. Overlapping apertures and SAP/DET products are not independent observations.

The interactive graph contains **actual measured** Sector 64 phase-bin means from six eclipses: 26 bins, 1348 exposures. It is diluted blended aperture flux, not an intrinsic eclipse depth or a fitted physical model. Coverage varies and the samples are not independent. The survey image is field context, not resolved evidence of the eclipsing pair.

Prior Gaia epoch-photometry and detector-sample audits found fading near a TESS-predicted primary at favored source Gaia DR4 5245835160846589440 / TIC 845715917, while the brighter neighbor stayed closer to its reference. The deep visit has processing/accumulation flags, and multiple CCD samples belong to one transit. Raw-window dimension inconsistencies, missing matched controls, source crowding and shared calibration prevent using it as a calibrated intrinsic depth, independent validation, or unique host assignment. These supporting diagnostics are qualitative in this report; the public timetable relies on TESS.

## Measured

The attached timing table retains full numerical values. A weighted fit conditional on the adopted primary cycle labels gives:

- Photometric repetition: **4.238316 ± 0.000004 days** (formal conditional error).
- Reference: **BTJD 3762.1097 ± 0.0010**, with BTJD = BJD(TDB) − 2457000.
- **41 primary timings**, spanning **2195.45 days**, in sectors **10, 11, 36, 37, 38, 63, 64 and 90**.
- Timing residual RMS: **5.30 minutes**.

Errors include the original event-level residual/cadence treatment, but do not quantify host ambiguity, alternate cycle assignments or a physical orbital period. Display rounding does not alter the attached derived values. Coordinates identify the favored catalog source, not a newly measured eclipse centroid.

## Inferred

Our working hypothesis is an eclipsing stellar system in the close group, with TIC 845715917 favored but not uniquely established. The 4.2383-day value is a photometric repeat, **not a measured dynamical orbit**. Twice-period/harmonic alternatives and source blending require further tests. We have not measured companion mass, radius, temperature, orbital separation or a planet probability. No simulation or illustrative orbit is evidence for this claim.

## Confidence

Qualitative assessment: recurring eclipses are credible; a stellar-eclipse explanation is favored. No calibrated false-alarm probability, host probability, discovery probability or population false-positive rate is claimed. Controls used during pipeline development and subsequent source checks were exploratory/exposed-data work, not a preregistered blinded discovery test.

## Known-object and duplicate checks

On 2026-12-11 (Toronto date), refreshed TTC Table 2 queries recovered the three earlier flags. Tables 3 and 4 returned no rows within 180 arcseconds; the table-3 positive control returned a row. The VSX query returned four neighboring variables; the listed eclipsing periods, 0.313243 and 2.712390 days, do not match this signal or identify this group. RR Lyr control succeeded. NASA confirmed-planet and TOI box/alias queries returned no matches. The live Villanova export failed its parser/control and SIMBAD timed out: **unknown**, not absent. The Skydex checker also encountered unavailable Gaia endpoints. It flagged nearby NED source WISEA J095950.94-660433.1 at about 1.4 arcseconds. A direct 15-arcsecond NED TAP query returns this WISE source and three 2MASS records, all with blank physical-type and redshift fields. The checker’s generic “Extragalactic” label is a fallback for an empty field, not a measured classification. These unresolved counterpart records are retained as catalog context, not evidence of an uncataloged object or a resolved eclipsing binary. Earlier ASAS-SN attempts were unusable/rate-limited and are not clearance.

The Skydex repository was checked by aliases, sky position (no existing point entry within 600 arcseconds), and text/patch checks of eight open PRs. This bounded search found no duplicate, but cannot exclude unindexed aliases, unpublished results or attachments not exposed by patches. A prior-author inquiry received a general meeting invitation, not a candidate-specific scientific verdict. No private correspondence is reproduced.

## Left out

No raw FITS, detector arrays, bulk catalog exports, credentials, local paths, or illustrative animations are attached. Timing inputs use native QUALITY=0 finite SAP_FLUX; the event fit and SNR/boundary gates are documented in code. Missing products and absent flux columns were not filled. Only eight available TIC 372095348 QLP products supply this timetable. Unusable epoch RVs, Gaia records without usable G data, unstable secondary localizations and uncalibrated response-transfer fits do not establish a mass or unique host. The six reserved validation hosts were not evaluated for this report.

## Open questions

1. Which component actually fades? Independent resolved measurements during and outside predicted eclipses could establish or refute the favored host.
2. Do component-specific spectra and usable radial velocities establish a stellar companion and physical orbit? No such mass measurement is available here.
3. Is this short-period characterization already known to the prior authors or elsewhere? Their catalog flag has priority; characterization novelty is unresolved.
4. Can fresh independent epochs test the frozen timetable and its harmonic alternatives? Current conditional errors should not be treated as complete future scheduling uncertainties.

## Reproduce

Run the command in the ledger to recompute the ephemeris from the attached derived timing table. For an independent refit of the **real photometry**, the same script accepts `--refit <directory>` containing the eight public MAST products pinned by URL and SHA-256 in results.json. No network fetch is implicit and no raw products belong in this repository. The source fitting functions come from the original timing analysis, whose hash is recorded. Before submission, the exact portable script was run against the eight original checksum-matched public QLP files on the existing workstation and reproduced all 41 selected timings and the quoted fit.

The compact package reproduces the timing regression and optional event fits, **not the full discovery search, pixel extraction, Gaia calibration or source localization**. The phase table is an explicitly derived measured-data product with its method/input hashes, not a simulated curve. README.md states all scope limits. catalog_checks.json retains query parameters, timestamps, response hashes, positive-control outcomes and service errors.

## Corrections

Initial report. Submission date denotes this characterization report, not a first-discovery date.
