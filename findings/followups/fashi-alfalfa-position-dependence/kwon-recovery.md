---
parent: fashi-alfalfa-position-dependence
id: kwon-recovery
title: FASHI DR2 matches 56 of 142 dark galaxy candidates and 119 of 142 comparison sources
kind: follow-up
author: Wentao Li (@VictorLiwentao)
date: '2026-12-22'
summary: FASHI DR2 matches 39% of the Kwon dark galaxy candidates and 84% of comparable ALFALFA sources with optical positions. Thirteen of the 56 candidate matches repeat the Arecibo position exactly. The gap is largest for weak signals.
evidence:
  - label: Matched pairs
    value: Of 142 pairs, only the control matched in 66 and only the candidate matched in 3.
  - label: Recovery gap
    value: 44.4 percentage points, with a 95% spatial bootstrap interval of 32.0–54.4 points.
  - label: Optical check
    value: Rematching controls without nearby velocity-matched DESI or SDSS spectra gives 56 versus 116.
images:
  figure: findings/followups/fashi-alfalfa-position-dependence/assets/kwon-recovery/recovery.png
  figure_caption: Each comparison uses the same number of dark galaxy candidates and controls. The signal-to-noise cuts use ALFALFA values for both members of each pair.
reproduce:
  command: python3 findings/followups/fashi-alfalfa-position-dependence/code/kwon-recovery/audit.py
  data_inputs: Kwon et al. Table 1, ALFALFA α.100, FASHI DR1 and DR2, DESI DR1 and SDSS DR18.
  files:
    - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-recovery/README.md
      label: Methods, sources, checks and limitations
    - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-recovery/audit.py
      label: Offline analysis and figure
    - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-recovery/audit_sample.csv
      label: Candidate and control records
    - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-recovery/counts.csv
      label: All paired comparisons
    - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-recovery/plan.md
      label: Analysis decisions
    - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-recovery/build.py
      label: Full reconstruction from public surveys
    - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-recovery/verify.py
      label: Independent implementation of the radio match
    - path: findings/followups/fashi-alfalfa-position-dependence/code/kwon-recovery/sources.csv
      label: Archive queries and input checksums
---

## Findings

How often does a second radio survey recover gas clouds with no obvious visible galaxy? We paired each of [Kwon et al.'s 142 ALFALFA candidates](https://doi.org/10.3847/1538-4365/ade0b8) with a unique ALFALFA source with an optical position, matching on sky location, velocity, signal-to-noise, line width and integrated flux.

Arecibo and FAST sources had to be each other's closest neighbor within 3 arcmin and 100 km/s. FASHI DR2 matched **56 candidates and 119 controls**. The median absolute velocity difference for the 56 was 8.65 km/s. [Zhang et al.](https://arxiv.org/abs/2606.31539) list the same 56 candidate associations in Table 3. Thirteen have identical published coordinates, leaving 43 with distinct positions.

| Check | Candidates | Controls |
|---|---:|---:|
| Tighter matching on all five properties | 43/89 | 76/89 |
| Five or more other FAST sources 6–30 arcmin away | 41/86 | 79/86 |
| Both ALFALFA signal-to-noise ratios below 8 | 22/88 | 71/88 |
| Both at least 10 | 19/22 | 20/22 |

After checking 410,355 DESI and 499,038 SDSS galaxy redshifts, we selected new controls without a spectrum within 3 arcmin and 300 km/s. The comparison remained 56 versus 116. Eight 15-arcmin shifts gave 8 candidate and 12 control associations in 1,136 trials per group. The analysis is exploratory. Resampling 17 sky regions tests spatial sensitivity alone.

## Implications

Of the [five Skydex starless candidates](https://skydex.org/alfalfa-lsdr10-hi-udgs-and-dark-halos) from this sample, only AGC 219134 matched. Its two coordinates repeat exactly, while its reported line widths differ by 111.47 km/s. A resolved gas map would help test the association.

Missing entries cannot establish that the clouds are spurious. [Wolk reports an Apertif detection of AGC 311353](https://skydex.org/hi-dark-apertif-fashi-wallaby-census), which lacks a DR2 match here. We could not retrieve that cube for a fresh reduction. Uneven coverage, radio interference and optical guidance in FAST source extraction could all affect recovery. The gap measures catalog selection and cannot establish a false detection rate.

Wentao Li (@VictorLiwentao), with AI assistance from GPT-Astra 6.3.
