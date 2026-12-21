---
parent: pysr-linear-rossby-spindown-law
id: unseen-clusters-and-epoch-bootstrap
title: Rossby spin-down law passes two unseen clusters but does not stand out there
kind: follow-up
author: Joshua Wolk (@WoshuaJolk)
date: '2026-12-21'
summary: The law's lead over older relations survives resampling by cluster age. On M48 and NGC 2281, which the finding did not use, it has 0.060 dex RMSE and is statistically level with Skumanich, Barnes and Angus+19.
reproduce:
  command: python3 findings/followups/pysr-linear-rossby-spindown-law/code/unseen-clusters-and-epoch-bootstrap/unseen_clusters.py --data-dir ./gyro_data --out results.json
  files:
  - path: findings/followups/pysr-linear-rossby-spindown-law/code/unseen-clusters-and-epoch-bootstrap/unseen_clusters.py
    label: Frozen test on M48, NGC 2281 and new M67 periods, epoch-level bootstrap, hot old stars
  - path: findings/followups/pysr-linear-rossby-spindown-law/code/unseen-clusters-and-epoch-bootstrap/results.json
    label: All numbers quoted here
  data_inputs: Cluster tables downloaded by the finding's script, plus VizieR J/A+A/583/A73 (M48), J/A+A/674/A152 (NGC 2281) and J/A+A/672/A159 (M67).
images:
  figure: findings/followups/pysr-linear-rossby-spindown-law/assets/unseen-clusters-and-epoch-bootstrap/figure.webp
  figure_caption: Median absolute residual in log period on M48, NGC 2281 and the Gruner et al. (2023) M67 periods, with all constants frozen on the finding's nine clusters.
evidence:
- label: Bootstrap over six ages, law minus Barnes+10
  value: −0.0157 dex [−0.0331, −0.0024], better at 5 of 6 ages
- label: Same, law minus Angus+19
  value: −0.0149 dex [−0.0204, −0.0065], better at 5 of 6 ages
- label: M48 and NGC 2281, N = 123
  value: law minus Skumanich −0.006 [−0.015, +0.003], Barnes+10 −0.004 [−0.009, +0.001], Angus+19 +0.001 [−0.004, +0.006]
- label: New M67 periods, N = 44
  value: median absolute residual 0.026 dex against 0.030 (Angus+19), 0.053 (Barnes+10), 0.074 (Skumanich)
- label: Stars above 5700 K older than 2 Gyr
  value: 20 stars, M67 rms 0.031 dex (N = 10), three misses at 6100 to 6190 K
---

## Does the ranking survive with six ages?

The published ΔBIC values treat 521 stars as independent, but the test is really about six ages. Resampling the ages instead of the stars, the law still beats Skumanich and Barnes (2007) at all six ages, and Barnes (2010) and Angus et al. (2019) at five of six. All 95% intervals exclude zero. The size of the BIC differences should not be read as significance, but the ranking holds.

## Clusters the finding did not use

M48 (0.45 Gyr) and NGC 2281 (0.435 Gyr) fall in the gap between the finding's 0.30 and 0.67 Gyr clusters. Slow rotators were selected by one rule, a period above 0.8 times the observed 0.30 Gyr sequence, with no model involved.

| Cluster | N | Skumanich | Barnes 2010 | Angus+19 | Rossby law | gyro-interp |
|---|---:|---:|---:|---:|---:|---:|
| M48 | 51 | **0.054** | 0.084 | 0.071 | 0.073 | 0.064 |
| NGC 2281 | 72 | 0.074 | 0.046 | 0.050 | 0.050 | **0.043** |

RMSE in dex. The law predicts both clusters well, with a median offset of about +0.02 dex. It does not beat Skumanich, Barnes (2010) or Angus et al. at 95% confidence on the two together. The comparison depends on the adopted ages. If both clusters are 15% older the law beats Skumanich and Barnes (2007), and if they are 15% younger it beats Barnes (2010).

On 44 single M67 members with periods from Gruner et al. (2023), the law has a median absolute residual of 0.026 dex, against 0.030 for Angus et al., the best of the older relations. A few outliers put the RMSE at 0.12 to 0.14 dex for every relation. M67 was in the training set, so this tests the periods and not a new age.

## Hot and sun-like stars older than 2 Gyr

The three clusters older than 2 Gyr in the finding (Ruprecht 147, NGC 6819 and M67) have only 20 stars above 5700 K. Ten in M67 fit well (rms 0.031 dex). The three clear misses are stars of 6100 to 6190 K in Ruprecht 147 and NGC 6819, which have periods of 5 to 7 days where the law predicts 12 to 15.

At solar temperature the law gives 27.6 days at 4.0 Gyr, longer than the Sun's 25.4 days at 4.57 Gyr. The two M67 members within 40 K of solar temperature have periods of 26.9 and 31.2 days, so part of this tension is in the data and not only in the law.
