---
id: izanamisia-probable-isolated-black-hole-gaia-dr4
name: 'Izanamisia: a probable lone black hole, the only one of 1,359 Gaia lensing events to pass a strict test'
short_description: Probable lone black hole of about 5 Suns that bent a background star's light, seen by Gaia
subtitle: GaiaDR4-ULENS-0826 · θE = 4.60 mas · M = 4.9 M☉ under pure lensing · dark lens · independent refit of all 1,359 DR4 events
claim: 'Izanamisia (GaiaDR4-ULENS-0826), found by Gaia''s microlensing team (DPAC; Wyrzykowski et al. 2026) and Kaczmarek et al. (2026), is a dark lens and probably an isolated black hole: an independent refit of all 1,359 Gaia DR4 microlensing events finds it the only one to pass a strict black-hole rule, with θE = 4.60 (+0.43/-0.38) mas and M = 4.92 (+1.34/-0.53) solar masses under pure lensing; the far less likely u0 > 0 solution (odds of order 1e-3) gives about 3.2 solar masses.'
claim_type: independent test of a published candidate
kind: isolated-black-hole-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 281.48821
  dec_deg: 16.96681
  epoch_mjd: 57616.0
identifiers:
- Izanamisia
- GaiaDR4-ULENS-0826
- GaiaDR3-ULENS-197
- Gaia DR4 4511290951726598656
- doi:10.5281/zenodo.25104126
images:
  figure: findings/assets/izanamisia-probable-isolated-black-hole-gaia-dr4/figure.webp
  figure_caption: 'How well each kind of lens fits Izanamisia, by lens mass (profile Δχ², uncalibrated). Black: a dark lens; blue: a dark lens plus a brightness-tracking centroid term; orange and vermillion: a luminous star or equal-mass binary, which fail. Vertical line: 2.5 M☉. DPAC and Kaczmarek et al. values shown with bars.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: lens mass (pure lensing)
  value: 4.92 +1.34/-0.53 M☉
  dim: DPAC 5.81, Kaczmarek et al. 5.44; > 2.5 M☉ at > 3σ after calibration
- label: Einstein radius
  value: θE = 4.60 +0.43/-0.38 mas
  dim: Δχ² = 145 for the deflection
- label: darkness
  value: luminous lens worse by Δχ² ≥ 107
  dim: at every mass; also an equal-mass binary
- label: alternative
  value: u0 > 0 · 3.2 [2.7, 3.8] M☉
  dim: brightness-tracking term; odds of order 10⁻³ (uncertain by ~10×)
- label: every model
  value: lens > 1.5-2.0 M☉ at 3σ
  dim: ''
- label: field null test
  value: tracking template on 40 constant stars
  dim: median |b| 0.65 mas (max 1.8) against 5.2 for Izanamisia
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 vari_microlensing table, epoch astrometry and photometry (ESA/DPAC, via the Flatiron Bhumi service); OGLE EWS, KMTNet and ZTF light curves. Full method and numbers: doi:10.5281/zenodo.25104126.'
credit:
  observed_by: ESA Gaia (DPAC); OGLE; KMTNet; ZTF
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'Found and named by Gaia''s microlensing team (DPAC; Wyrzykowski et al. 2026), its strongest black-hole lens candidate (5.81 M☉), and reported as a 5.44 M☉ black hole in the golden sample of Kaczmarek et al. (2026). Zenodo reanalyses by E. James and R. Kadlec; also posted on Skydex by N. Andrews (gaia-dr4-4511290951726598656, 2026-12-11). Independent refit of all 1,359 DR4 events, the tracking-term analysis and calibration by Varun Mathur.'
data:
  survey: Gaia DR4 + ground microlensing surveys
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Wyrzykowski et al. 2026, arXiv:2612.04044 (Gaia DR4 microlensing events, DPAC)
  - Kaczmarek et al. 2026, arXiv:2612.06217 (golden-sample black hole, 5.44 M☉)
  - James 2026, doi:10.5281/zenodo.24812458; Kadlec 2026, doi:10.5281/zenodo.24964774
  - Skydex gaia-dr4-4511290951726598656 (N. Andrews, 2026-12-11)
  - arXiv, Zenodo and GitHub searches (2026-12-10)
  - SIMBAD (Gaia DR3 4511290951726598656, the source star, no object class) and NED (WISEA J184557.15+165800.6 at 0.3 arcsec, the AllWISE counterpart of the same Gaia source)
  - 'Skydex entries tested (3; verdicts in the body): gaia-dr4-4511290951726598656, ogle-2017-blg-0074, gaia-dr4-4037665327298357120'
  result: 'Discovered and named by DPAC and reported as a black hole by Kaczmarek et al. (2026); E. James and R. Kadlec posted Zenodo reanalyses, and N. Andrews posted the event on Skydex (gaia-dr4-4511290951726598656) with θE = 4.81 ± 0.46 mas and 5.45 ± 0.95 M☉. This entry is an independent test, not a discovery claim; it agrees on a dark lens and adds that the black-hole mass depends on the u0 < 0 solution.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104126 (2026-12-11).
---

## Evidence
- Method: a joint photometric and astrometric microlensing fit, with our own code, of all 1,359 Gaia DR4 events with epoch astrometry (216 mass profiles), adding OGLE, KMTNet and ZTF photometry where available; a strict black-hole rule; a gate against brightness-tracking centroid shifts; placebo trials and injections into real data.
- Izanamisia's deflection is θE = 4.60 (+0.43/-0.38) mas (Δχ² = 145); a luminous main-sequence lens is worse by Δχ² ≥ 107 at every mass.
- False positives: no injected lens below 2.5 M☉ passed the rule, including 24 profiled Izanamisia-like confusers; but only 11 profiled lenses below 2.5 M☉ carried a tracking term, and tuned mimics of 3.2-3.5 M☉ passed with masses inflated 1.6-5 times.
- Null test: Izanamisia's tracking template fitted to 40 constant stars in its field gives median |b| 0.65 mas (maximum 1.8) against 5.2, so there is no time-correlated systematic in its scans.

## Measured
- M = 4.92 (+1.34/-0.53) M☉ under pure lensing, in agreement with DPAC (5.81 M☉) and Kaczmarek et al. (5.44 M☉); heliocentric tE = 107.7 d (Kaczmarek et al. 107.6 d); after calibration M > 2.5 M☉ at more than 3σ.
- Three bright controls show that DR4 Einstein radii do not read high and probably read low (factor 0.78 ± 0.06).

## Inferred
- The black-hole mass depends on the astrometry selecting the u0 < 0 solution. A centroid shift that tracks the source brightness lets u0 > 0 fit almost as well, at M = 3.2 [2.7, 3.8] M☉; such shifts appear in one in ten to one in five unblended DR4 events with an along-scan signal, which gives the alternative odds of order 10⁻³, uncertain by about a factor of ten. In every model the lens exceeds 1.5-2.0 M☉ at 3σ.
- If confirmed, the second isolated stellar-mass black hole with a measured mass, after OGLE-2011-BLG-0462, and the first found by an all-sky survey.

## Confidence
Probable, not confirmed: dark in every model, a black hole under the favoured u0 < 0 solution. The odds of the alternative rest on the measured prevalence of tracking terms. AI agreement is not independent confirmation.

## Skydex entries tested
- `gaia-dr4-4511290951726598656` (this object): supported, with a refinement: dark lens confirmed; θE 4.60 (+0.43/-0.38) against 4.81 ± 0.46 mas and M 4.92 (+1.34/-0.53) against 5.45 ± 0.95 M☉; the black-hole mass rests on the u0 < 0 solution (u0 > 0 gives 3.2 [2.7, 3.8] M☉ at odds of order 10⁻³). The event is DPAC's strongest black-hole lens candidate and in the golden sample of Kaczmarek et al. (2026).
- `ogle-2017-blg-0074`: partly supported for the headline lens: the ≈ 1.3 M☉ mass is reproduced (M = 1.30 [1.12, 1.47] M☉, θE = 1.74 ± 0.25 mas), but the light test does not establish that the lens is dark (luminous lens worse by only Δχ² = 3.2). The batch's other two lenses show no significant deflection in this refit (Δχ² < 4).
- `gaia-dr4-4037665327298357120`: does not pass the strict black-hole rule in this refit (θE = 0.74 ± 0.17 mas); its darkness is not tested individually.

## Left out
Events without epoch astrometry; Anubysia (a published candidate of Kaczmarek et al.) is discussed in the paper and is not confirmed at our light-curve geometry.

## Open questions
- Keck adaptive-optics or HST imaging (May-September) for a 3-6% neighbour 0.09-0.17″ from the source (PA ≈ 170°) and for lens light; the lens will sit 0.17″ from the source in mid-2027.
- Gaia DR5's longer baseline.

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104126.

## Corrections
