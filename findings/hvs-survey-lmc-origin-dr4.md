---
id: hvs-survey-lmc-origin-dr4
name: HVS Survey hypervelocity stars — LMC origin re-traced with Gaia DR4
batch_count: 21
short_description: "Gaia DR4 back-tracing confirms about half of the 21 HVS Survey stars point to the LMC, not Sgr A*"
subtitle: Confirmation of Han et al. 2025 · 9–10 of 21 LMC-favoured in 4 MW+LMC models · ~0.4–1.6 expected if all came from Sgr A*
claim: "Re-tracing the 21 HVS Survey hypervelocity stars with Gaia DR4 proper motions through a moving Milky Way + LMC model (reflex motion and dynamical friction; MW 0.8 or 1.5e12 Msun, LMC 1 or 2e11 Msun), 9–10 stars are LMC-favoured in every model (HVS 6, 7, 9, 12, 15, 16, 22, 23, 24 in all four; HVS 10 in three) against 0.4–1.6 expected from Galactic-Centre ejectees (binomial p <= 1e-6 per model), confirming Han et al. 2025 at the population level; individual assignments differ from theirs for 7 stars."
claim_type: confirmation
status: candidate
kind: hypervelocity-star-origin
moving: false

discoverer: "DeepTrain (Abhi Panigrahi, @panigrahiabhi)"
discovered_date: "2026-12-10"

viewer: figure

images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: "findings/assets/hvs-survey-lmc-origin-dr4/paths.webp"
  figure_caption: "Back-traced distance to Sgr A* (left) and to the LMC centre (right) vs look-back time, MW 1.5e12 + LMC 2e11 Msun model. Thick: catalogue values; faint: 30 Monte Carlo draws; dots: closest approach. S5-HVS1 (control) returns to Sgr A* 4.8 Myr ago; HVS 7 and HVS 9 approach the LMC centre (about 13 and 6 kpc) but stay 18–24 kpc from Sgr A*; HVS 4 is closer to Sgr A*."

coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null

identifiers:
  - "HVS 6 = Gaia DR4 3867267443277880320"
  - "HVS 7 = Gaia DR4 3799146650623432704"
  - "HVS 9 = Gaia DR4 3830584196322129920"
  - "HVS 10 = Gaia DR4 3926757653770374272"
  - "HVS 12 = Gaia DR4 3809777626689513216"
  - "HVS 15 = Gaia DR4 3794074603484360704"
  - "HVS 16 = Gaia DR4 3708104343359742848"
  - "HVS 22 = Gaia DR4 3897063727354575488"
  - "HVS 23 = Gaia DR4 2681450921590663296"
  - "HVS 24 = Gaia DR4 3810351984075984768"
  - "HVS 1 = Gaia DR4 577294697514301440"
  - "HVS 4 = Gaia DR4 699811079173836928"
  - "HVS 5 = Gaia DR4 1069326945513133952"
  - "HVS 8 = Gaia DR4 633599760258827776"
  - "HVS 13 = Gaia DR4 3804790100211231104"
  - "HVS 14 = Gaia DR4 3859275333773935488"
  - "HVS 17 = Gaia DR4 1407293627068696192"
  - "HVS 18 = Gaia DR4 2872564390598394368 (DR3 2872564390598678016)"
  - "HVS 19 = Gaia DR4 3911105521632982400"
  - "HVS 20 = Gaia DR4 3800802102817768832"
  - "HVS 21 = Gaia DR4 834069905716511488 (DR3 834069905715968640)"

summary_rows:
  - label: LMC-favoured
    value: "9 in all 4 models (+HVS 10 in 3)"
    dim: "HVS 6, 7, 9, 12, 15, 16, 22, 23, 24"
  - label: GC-favoured
    value: "8 in all 4 models"
    dim: "HVS 1, 4, 5, 8, 18, 19, 20, 21"
  - label: neither centre
    value: "3"
    dim: "HVS 13, 14, 17"
  - label: chance level
    value: "0.4–1.6 LMC-favoured expected if all from Sgr A*"
    dim: "held-out mocks; p <= 1e-6 per model"
  - label: position-matched control
    value: "4.2% / 8.3% false LMC-favoured"
    dim: "GC mocks near the LMC-favoured stars (heavy / light model)"
  - label: control star
    value: "S5-HVS1 -> Sgr A* in all models"
    dim: "4.8 Myr flight, ~1770 km/s; P_LMC = 0"
  - label: Gaia DR4 gain
    value: "pm errors 3.0x smaller than DR3"
    dim: "local quasars: zero point <= 0.017 mas/yr"

viewer_data: {}

reproduce:
  command: null
  files:
    - path: findings/code/hvs-survey-lmc-origin-dr4/results.csv
      label: Per-star P(GC), P(LMC), P(neither), closest approaches, flight times and classes in 4 models, with Han et al. 2025 values
    - path: findings/code/hvs-survey-lmc-origin-dr4/mock_confusion.csv
      label: Misclassification rates from held-out mock ejectees (GC and LMC origins) per model
    - path: findings/code/hvs-survey-lmc-origin-dr4/lmc_excess_test.csv
      label: Observed LMC-favoured counts vs expectation if all stars came from Sgr A*
    - path: findings/code/hvs-survey-lmc-origin-dr4/lmcmodel.py
      label: Moving MW+LMC model (reflex motion, dynamical friction) and test-particle integrator; checked against galpy to 0.1 pc
  repo: null
  data_inputs: "Gaia DR4 gaia_source (via gaiadr4.dr3_neighbourhood) for the 21 HVS Survey stars and S5-HVS1, ESA Gaia TAP; HVS Survey RVs and distances from Brown et al. 2014 as tabulated in Han et al. 2025 (arXiv:2502.00102) Table 1."

credit:
  observed_by: "ESA Gaia DR4 (astrometry); MMT HVS Survey (Brown et al. 2014; RVs and spectroscopic distances)"
  measured_by: "Claude agents (Anthropic) for DeepTrain"
  found_by: "Abhi Panigrahi (DeepTrain) · X: @page501_"

data:
  survey: "Gaia DR4 gaia_source; HVS Survey (Brown et al. 2014)"
  release: "Gaia DR4 (public 2026-12-02)"
  usage_rules: "Gaia: CC BY-NC 3.0 IGO, credit the Gaia Collaboration. Published HVS Survey values: cite Brown et al. 2014 and Han et al. 2025."

known_check:
  date: "2026-12-10"
  sources:
    - "arXiv: 11 submissions since 2026-12-02 matching hypervelocity / runaway / high-velocity / Magellanic+velocity, LaTeX searched for all 21 Gaia IDs and 'HVS Survey', 'Han et al'"
    - "Zenodo: 483 records since 2026-12-02 (9 queries); all files of 289 astronomy records searched, plus the 84 MB Astro-Hunter archive (24984304)"
    - "OpenAlex metadata and full text from 2026-12-02 for all 21 IDs and key phrases"
    - "Skydex findings (pulled 2026-12-10)"
    - "Han et al. 2025 (arXiv:2502.00102) — the result being confirmed"
  result: "No DR4-era re-analysis of the HVS Survey origins found. The only hit (Perryman, Zenodo 24923472) is a review that mentions the HVS Survey and Han et al. without new analysis. The LMC-origin hypothesis and DR3-based classification are Han et al. 2025's; this entry is an independent confirmation with DR4 proper motions and a different MW+LMC model."

reported_to: "not yet"
---

## Evidence
- **Control star.** S5-HVS1, the only hypervelocity star securely tied to Sgr A* (Koposov et al. 2020), traces back to the Galactic Centre in all four models, using only its DR4 parallax for distance. Its closest approach is 1.7 kpc (median of draws), 4.8 Myr ago, at about 1,770 km/s, and P(LMC) = 0.
- **Mock ejectees.** Stars launched from Sgr A* or from the LMC centre in each model were flown to today, cut to the HVS Survey sample, given the same errors, and traced back with the identical pipeline. On held-out mocks, true Sgr A* ejectees are labelled LMC-favoured 0–6% of the time; true LMC ejectees are labelled LMC-favoured 82–88% of the time and GC-only 0% of the time.
- **Position-matched control.** Sgr A* mocks landing within 20° and 25 kpc of each LMC-favoured star, with that star's own errors, are labelled LMC-favoured 4.2% (heavy model) and 8.3% (light model) of the time.
- **Astrometry.** DR4 proper motions agree with DR3 within 1.8σ for all 21 stars and are 3.0× more precise. Quasars within 1.5° have a mean DR4 proper motion within 0.017 mas/yr of zero.
- **Integrator.** The numpy leapfrog reproduces galpy (same potentials) to 0.1 pc over 300 Myr.

## Measured
- Gaia DR4 proper motions and errors for the 21 stars (DR4 source IDs above). HVS 18 and HVS 21 have new DR4 IDs.
- No new spectroscopy. RVs and distances are Brown et al. 2014's, as tabulated by Han et al. 2025.

## Inferred
- **Per-star probabilities.** P(origin within 1 kpc of Sgr A*), P(within 1 kpc of the LMC centre) and P(neither), from 5,000 Monte Carlo draws per star per model. Within 1 kpc, all HVS Survey stars have P ≤ 0.014 for both centres: current distances cannot localise origins to 1 kpc. Classification is therefore calibrated on mocks, using the 16th-percentile closest approach against thresholds set by 95% of true ejectees.
- **Classes.**
  - LMC-favoured in all 4 models: HVS 6, 7, 9, 12, 15, 16, 22, 23, 24. HVS 10 in 3 of 4.
  - GC-favoured in all 4 models: HVS 1, 4, 5, 8, 18, 19, 20, 21.
  - Neither: HVS 13, 14, 17.
- **Comparison with Han et al. 2025** ("9 out of 16" most likely LMC, using DR3 and the Garavito-Camargo et al. 2019 live simulation):
  - The count agrees.
  - With DR4, HVS 9, 10 and 16 move from "both, GC favoured" to LMC-favoured.
  - HVS 23 moves from "neither" to LMC-favoured, and HVS 24 from p_MW = 0.05 exactly at their cut to LMC-favoured.
  - HVS 19 and 20 move from "LMC favoured" to "GC favoured".
  - HVS 5 and 8 move from "neither" to (weakly) GC favoured.
  - HVS 13 moves from "LMC favoured" to neither.

## Confidence
- **Population level (computed):** high. LMC-favoured counts are 9–10 in every model, against 0.4–1.6 expected from Sgr A* ejectees (binomial p ≤ 1e-6 per model).
- **Individual stars (judgment plus mocks):** moderate. HVS 22 and HVS 23 are the least secure: Sgr A* mocks near them are mislabelled 25–33% of the time in the light model.
- HVS 5 and HVS 8 are GC-favoured only in a permissive sense. A straight-line DR4 test rejects a Sgr A* origin for both.

## Left out
- The deformation of the MW and LMC halos (the wake), the bar and the SMC. Rigid potentials are used, bracketed by two MW masses and two LMC masses.
- Gaia DR4 parallaxes for the HVS Survey stars, which are uninformative at 50–100 kpc.

## Open questions
- A live, deforming MW+LMC model (basis-function expansion or N-body) for the borderline stars (HVS 10, 12, 19, 20, 22, 23).
- Improved spectroscopic distances, now the largest error term, for HVS 9, 10, 15, 16, 22, 23 and 24.

## Reproduce
The full pipeline (model, Monte Carlo tracing, mocks, classifier, position-matched control, figure, priority re-check) is kept in the DeepTrain research repository under `docs/projects/searches/hypervelocity-dr4/lmc-tracing/`. The attached tables are its outputs, and `lmcmodel.py` is the model.

## Corrections
- 2026-12-10: first draft (not posted).
