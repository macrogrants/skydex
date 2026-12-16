---
id: orcus-vanth-hst-circumbinary-null
name: 'Orcus–Vanth: a Hubble search for outer moons'
short_description: No additional moon survived checks across six Hubble visits
claim: No convincing additional moon on the tested circular, coplanar tracks at barycentric radii of 20,000–300,000 km in the 2006 ACS/HRC data.
claim_type: null-result
kind: trans-Neptunian circumbinary satellite search
moving: true
discoverer: Maia Karpovich (@thunkii)
discovered_date: '2026-12-16'
viewer: data-plot
images: {cutout: findings/assets/orcus-vanth-hst-circumbinary-null/cutout.webp, cutout_label: Orcus and known moon Vanth • HST ACS/HRC F606W •
    2006-10-31, fov_arcsec: 1.5845697255606845, crosshair: false, scale_label: '1.58″ field, north up, east left'}
coords: null
identifiers: [(90482) Orcus, 2004 DW, (90482) Orcus I Vanth, S/2005 (90482) 1]
summary_rows:
- {label: Integration, value: 48 × 275 s}
- {label: Search radius, value: '20,000–300,000 km'}
- {label: Exposure check, value: 360/360 at Δmag 8.0}
viewer_data:
  plot:
    mode: scatter
    x_label: F606W contrast to Orcus (mag)
    y_label: Visit-level recovery, worse sense (%)
    y_ref: 90
    series:
    - label: 20–30 thousand km
      points:
      - [7.4, 100.0]
      - [7.5, 100.0]
      - [7.6, 100.0]
      - [7.7, 100.0]
      - [7.8, 100.0]
      - [7.9, 100.0]
      - [8.0, 100.0]
      - [8.1, 100.0]
      - [8.2, 100.0]
      - [8.3, 99.8]
      - [8.4, 99.25]
      - [8.5, 96.95]
      - [8.6, 89.7]
      - [8.7, 74.75]
      - [8.8, 53.85]
      - [8.9, 34.15]
      - [9.0, 19.65]
      - [9.1, 10.1]
      - [9.2, 3.6]
      - [9.3, 1.6]
      - [9.4, 1.0]
      - [9.5, 0.5]
      - [9.6, 0.15]
    - label: 30–50 thousand km
      points:
      - [7.4, 100.0]
      - [7.5, 100.0]
      - [7.6, 100.0]
      - [7.7, 100.0]
      - [7.8, 100.0]
      - [7.9, 100.0]
      - [8.0, 100.0]
      - [8.1, 100.0]
      - [8.2, 100.0]
      - [8.3, 100.0]
      - [8.4, 100.0]
      - [8.5, 99.7]
      - [8.6, 97.6]
      - [8.7, 89.55]
      - [8.8, 73.7]
      - [8.9, 54.9]
      - [9.0, 33.55]
      - [9.1, 18.15]
      - [9.2, 7.85]
      - [9.3, 3.4]
      - [9.4, 1.5]
      - [9.5, 0.5]
      - [9.6, 0.25]
    - label: 50–100 thousand km
      points:
      - [7.4, 100.0]
      - [7.5, 100.0]
      - [7.6, 100.0]
      - [7.7, 100.0]
      - [7.8, 100.0]
      - [7.9, 100.0]
      - [8.0, 100.0]
      - [8.1, 100.0]
      - [8.2, 100.0]
      - [8.3, 100.0]
      - [8.4, 100.0]
      - [8.5, 99.95]
      - [8.6, 99.05]
      - [8.7, 94.2]
      - [8.8, 82.65]
      - [8.9, 63.15]
      - [9.0, 42.85]
      - [9.1, 24.95]
      - [9.2, 13.5]
      - [9.3, 7.25]
      - [9.4, 3.6]
      - [9.5, 1.5]
      - [9.6, 0.75]
    - label: 100–200 thousand km
      points:
      - [7.4, 100.0]
      - [7.5, 100.0]
      - [7.6, 100.0]
      - [7.7, 100.0]
      - [7.8, 100.0]
      - [7.9, 100.0]
      - [8.0, 100.0]
      - [8.1, 100.0]
      - [8.2, 100.0]
      - [8.3, 100.0]
      - [8.4, 100.0]
      - [8.5, 99.85]
      - [8.6, 98.5]
      - [8.7, 93.7]
      - [8.8, 80.75]
      - [8.9, 61.75]
      - [9.0, 41.05]
      - [9.1, 23.8]
      - [9.2, 12.1]
      - [9.3, 6.55]
      - [9.4, 2.75]
      - [9.5, 1.3]
      - [9.6, 0.8]
    - label: 200–300 thousand km
      points:
      - [7.4, 100.0]
      - [7.5, 100.0]
      - [7.6, 100.0]
      - [7.7, 100.0]
      - [7.8, 100.0]
      - [7.9, 100.0]
      - [8.0, 100.0]
      - [8.1, 100.0]
      - [8.2, 100.0]
      - [8.3, 100.0]
      - [8.4, 100.0]
      - [8.5, 99.7]
      - [8.6, 98.2]
      - [8.7, 91.95]
      - [8.8, 77.8]
      - [8.9, 57.35]
      - [9.0, 37.95]
      - [9.1, 21.1]
      - [9.2, 11.15]
      - [9.3, 5.25]
      - [9.4, 2.2]
      - [9.5, 1.2]
      - [9.6, 0.5]
reproduce:
  command: python3 findings/code/orcus-vanth-hst-circumbinary-null/run.py orcus-run
  files:
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/run.py, label: run.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/requirements.txt, label: requirements.txt}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/manifest.txt, label: manifest.txt}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/inputs.sha256, label: inputs.sha256}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/download.py, label: download.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/reduce.py, label: reduce.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/twist.py, label: twist.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/inject.py, label: inject.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/control.py, label: control.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/audit.py, label: audit.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/check.py, label: check.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/feature.py, label: feature.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/detail.py, label: detail.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/views.py, label: views.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/mask_reduce.py, label: mask_reduce.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/peakcheck.py, label: peakcheck.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/stress.py, label: stress.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/spot.py, label: spot.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/postcheck.py, label: postcheck.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/protocol.md, label: protocol.md}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/sources.txt, label: sources.txt}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/limits.csv, label: limits.csv}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/recovery7144.csv, label: recovery7144.csv}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/recovery7145.csv, label: recovery7145.csv}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/stress7146.csv, label: stress7146.csv}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/spot.csv, label: spot.csv}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/README.md, label: README.md}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/bright.py, label: bright.py}
  - {path: findings/code/orcus-vanth-hst-circumbinary-null/bright.csv, label: bright.csv}
  repo: null
  data_inputs: MAST HST GO-10860 visits 06–11, 48 public ACS/HRC F606W FLTs, j9qs06 through j9qs11.
credit: {observed_by: 'NASA/ESA Hubble Space Telescope, GO-10860 (PI Michael E. Brown), STScI/MAST', measured_by: 'Maia Karpovich (@thunkii),
    with archival reduction, search and simulations performed by an OpenAI assistant.', found_by: Maia Karpovich (@thunkii) — null search only;
    Vanth credited to Brown and Suer (IAUC 8812).}
data: {survey: HST ACS/HRC F606W, release: 'Public MAST calibrated FLTs from GO-10860, observed 2006-10-31 through 2006-12-10', usage_rules: 'Public
    archival data. Derived cutout: NASA/ESA HST, M. E. Brown, STScI/MAST. No proprietary pixels or bulk images.'}
known_check:
  date: '2026-12-16'
  sources: [JPL SBDB 90482 (sat=true), Johnston’s Archive (90482), arXiv, OpenAlex, Zenodo, Skydex findings 847fdc3e]
  result: 'SBDB lists one confirmed satellite, Vanth. No prior Orcus/Vanth entry located in Skydex. Name-based literature checks found earlier
    orbit and physical studies; Zenodo results were inconclusive. No novelty or new object claimed. No fixed-coordinate cross-match: moving-system
    null, no point candidate to identify.'
reported_to: not yet
---

## Evidence

No additional companion survived the checks below. This is a search of one program, **not** a statement that the binary has no other moons. At the brighter benchmark, all 360 sampled exposure-level tracks passed. The cutout shows the known binary, not a candidate. The graph shows injection recovery on the combined visits, not a detection probability for every real moon.

- All 48 calibrated exposures from six visits (8 × 275 s each; 13,200 s total) were registered on Orcus rather than using sidereal mosaics. The fitted Vanth positions agreed with [Brown et al. (2010), Table 1](https://doi.org/10.1088/0004-6256/139/6/2700) within 2.1 mas. As a later blind localization check, the brightest filtered pixel outside a 7-pixel mask landed within 14 mas of Vanth on all six visits. This tests registration, not blind recovery on the outer orbital grid.
- Inverse-resample each visit in radius and phase following [Showalter et al. (2019), Eq. 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC6424524/). At circular radius a, sample the projected phase φ ± √(GM/a³)(t − mean t), about the barycenter. Use 850 km pixels, mean exposure midpoints with differential light-time correction, and a fixed apparent orbital plane fitted from published Vanth offsets. Filter before warping (difference of Gaussians of widths 1 and 3 pixels), subtract the annular median and normalize by the half-width between percentiles 15.8655 and 84.1345.
- Cap the largest visit contribution at the second largest plus 1.5 noise units, then robustly normalize the sum per radial bin. Require score ≥6, at least four visits above 1 and both alternating triplet sums above 2√3. These are screening scores, **not Gaussian significances**. Each direction used 1,353,662 correlated samples.
- Two adjacent samples passed, one feature near 282,400 km in Vanth's direction (peak 6.55). The other direction and the stationary control gave zero. On 4 November a trail crossed the location. On 26 November the core had multiple transient bright pixels and missing samples. A follow-up reduction also excluded pixels above 50 electrons and their immediate neighbors outside the binary core. The score fell to 2.38, and no sample passed anywhere (maximum 5.62). A post hoc time-permutation control (swap the first three orbital times with the last three) gave zero passing samples across both directions. None of these checks constitutes independent confirmation.

## Measured

Two distinct injection tests are reported to avoid conflating processed-image sensitivity with end-to-end performance. Contrast is relative to Orcus in F606W. Each recovery requires at least one passing sample in the 3 × 3 neighborhood of the true grid position. The later visual artifact review is not simulated.

| Barycentric radius (10³ km) | Δmag tested | Visit check, worse sense | FLT recovered at that Δmag (same / opposite) | FLT at Δmag 8.0 (same / opposite) |
|---|---:|---:|---:|---:|
| 20–30 | 8.5 | 96.95% | 23 / 32 | 36 / 36 |
| 30–50 | 8.6 | 97.60% | 35 / 36 | 36 / 36 |
| 50–100 | 8.7 | 94.20% | 29 / 33 | 36 / 36 |
| 100–200 | 8.7 | 93.70% | 32 / 34 | 36 / 36 |
| 200–300 | 8.6 | 98.20% | 35 / 35 | 36 / 36 |

**Combined visits:** translate a scaled empirical Orcus core into each filtered visit with background statistics fixed. Use 2,000 phases and radii drawn uniformly per bin and direction and reused across 0.1 mag steps. Select the faintest step with ≥92% in both senses and check with 2,000 new positions each. Shown are the smaller verification fractions (sampling error about 0.3–0.6 percentage points, not including systematic error). The graph shows this verification set.

**Calibrated exposures (FLT):** subsequent spot checks add translated native Orcus cores with Poisson noise to the 48 individual FLTs before refitting positions, masking, clipping, combining and rescanning. Six rings per bin per sense, six separated phases each, so **each count is out of 36**. At the visit-derived contrasts, 324/360 passed overall but only 23/36 in the innermost same-sense test. After seeing this, a separate brighter check at Δmag 8.0 with new seeds gave 360/360. The tracks on a ring are correlated. These are sampled sensitivities, **not** 90% end-to-end limits. The tests do not simulate pre-calibration detector effects, spatially varying PSFs or extra charge-transfer losses.

## Inferred

Adopt M = 6.32 × 10²⁰ kg, relative semimajor axis 8,980 km, binary period 9.5393 d and [barycentric fraction 0.137](https://arxiv.org/abs/2307.04848). The main grid is Keplerian. A separate visit-level stress test injects a fractional mean-motion correction (3/8)μ(1−μ)(8,980 km/a)², barycenter scatter 0.013 and 10% attenuation together. The ≥90% levels were 8.4, 8.5, 8.6, 8.6 and 8.5 mag; not an isolated dynamics test or a three-body integration.

For Orcus-like color and phase behavior use H_V ≈ 2.27 + Δmag (Brown et al.), V ≈ 19.24 + Δmag (JPL Horizons geometry, assumed 0.15 mag/degree), and D = 1329 × 10^(−H_V/5) / √p_V km. At Δmag 8.0 this means V ≈ 27.2 and about 37 km for p_V = 0.10 (26–59 km for 0.20–0.04). These are example conversions, not measurements of a moon.

## Confidence

No credible signal on these tracks in this data set. Confidence is qualitative. No independent instrument, external pipeline, held-out epoch or calibrated false-alarm probability. Masks and scrambled-time and FLT tests were follow-ups, not prospective selection criteria.

## Left out

Other programs, radii outside 20,000–300,000 km, inclined or eccentric orbits, full binary perturbations and variability are not covered. No orbit stability filter. The one rejected feature is described above. No fixed-sky transient, stellar or exoplanet catalogue match was attempted for this moving-target null; no surviving position or new designation is proposed.

## Open questions

Do more epochs and full binary integrations improve sensitivity near the inner edge? A denser exposure-level completeness experiment with independent PSFs is needed before assigning an exclusion probability at a given size.

## Reproduce

Install the pinned Python dependencies and run `python3 findings/code/orcus-vanth-hst-circumbinary-null/run.py orcus-run` from the repository root. See the attached README, SHA-256 manifest and tables. The input set is all 48 public 275 s ACS/HRC F606W FLTs from [MAST](https://archive.stsci.edu/missions-and-data/hst), program 10860 visits 06–11. The archive may reprocess files; the script stops on a hash mismatch.

## Corrections

None at initial submission.
