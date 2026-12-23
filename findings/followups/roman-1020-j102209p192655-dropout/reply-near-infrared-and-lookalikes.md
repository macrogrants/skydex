---
parent: roman-1020-j102209p192655-dropout
id: reply-near-infrared-and-lookalikes
title: "Reply: lookalike and JWST results hold up, and we have corrected our FeLoBAL fits"
kind: follow-up
author: "Chris Roberts (@thechrisroberts)"
date: "2026-12-23"
summary: "We re-ran three scripts from the third follow-up and got the same main results. In our own photometry all 82 lookalikes are detected in F087. Only 1 of 8 FeLoBAL matches survives measured near-infrared photometry, so we corrected our entry."
plot:
  mode: scatter
  x_label: 'F129 / F213 flux ratio (higher is bluer)'
  y_label: 'F087 / F129 flux ratio'
  legend_pos: top-right
  series:
  - label: Compact sources with similar colours (our photometry)
    style: points
    color: '#8a8f98'
    points:
    - [5.470, 0.328, 0.009]
    - [4.659, 0.336, 0.005]
    - [2.746, 0.239, 0.009]
    - [2.711, 0.540, 0.002]
    - [1.430, 0.768, 0.004]
    - [0.628, 0.137, 0.006]
    - [0.565, 0.143, 0.008]
    - [0.539, 0.145, 0.007]
    - [0.532, 0.189, 0.009]
    - [0.508, 0.169, 0.017]
    - [0.502, 0.131, 0.014]
    - [0.501, 0.125, 0.006]
    - [0.501, 0.126, 0.006]
    - [0.500, 0.128, 0.011]
    - [0.499, 0.129, 0.018]
    - [0.492, 0.171, 0.010]
    - [0.489, 0.178, 0.011]
    - [0.487, 0.151, 0.006]
    - [0.486, 0.140, 0.011]
    - [0.485, 0.137, 0.013]
    - [0.483, 0.144, 0.013]
    - [0.482, 0.134, 0.005]
    - [0.481, 0.123, 0.014]
    - [0.481, 0.147, 0.005]
    - [0.477, 0.135, 0.022]
    - [0.474, 0.121, 0.012]
    - [0.474, 0.127, 0.021]
    - [0.473, 0.183, 0.012]
    - [0.470, 0.118, 0.015]
    - [0.462, 0.190, 0.026]
    - [0.461, 0.147, 0.014]
    - [0.454, 0.132, 0.022]
    - [0.453, 0.145, 0.008]
    - [0.453, 0.135, 0.010]
    - [0.452, 0.126, 0.027]
    - [0.451, 0.126, 0.015]
    - [0.447, 0.126, 0.008]
    - [0.446, 0.084, 0.040]
    - [0.444, 0.164, 0.037]
    - [0.441, 0.141, 0.017]
    - [0.441, 0.141, 0.015]
    - [0.439, 0.137, 0.028]
    - [0.436, 0.132, 0.019]
    - [0.435, 0.123, 0.009]
    - [0.433, 0.165, 0.026]
    - [0.433, 0.177, 0.024]
    - [0.433, 0.165, 0.026]
    - [0.431, 0.141, 0.009]
    - [0.430, 0.207, 0.032]
    - [0.430, 0.150, 0.016]
    - [0.429, 0.134, 0.007]
    - [0.427, 0.142, 0.009]
    - [0.426, 0.115, 0.011]
    - [0.426, 0.110, 0.008]
    - [0.424, 0.127, 0.034]
    - [0.423, 0.091, 0.020]
    - [0.420, 0.142, 0.022]
    - [0.419, 0.187, 0.024]
    - [0.418, 0.091, 0.024]
    - [0.418, 0.091, 0.024]
    - [0.417, 0.128, 0.015]
    - [0.417, 0.108, 0.025]
    - [0.417, 0.107, 0.041]
    - [0.416, 0.128, 0.018]
    - [0.416, 0.172, 0.012]
    - [0.415, 0.191, 0.009]
    - [0.415, 0.080, 0.021]
    - [0.414, 0.099, 0.016]
    - [0.414, 0.148, 0.016]
    - [0.414, 0.132, 0.013]
    - [0.413, 0.099, 0.013]
    - [0.411, 0.182, 0.020]
    - [0.410, 0.133, 0.008]
    - [0.409, 0.161, 0.032]
    - [0.407, 0.163, 0.013]
    - [0.406, 0.124, 0.021]
    - [0.405, 0.084, 0.027]
    - [0.404, 0.080, 0.025]
    - [0.403, 0.157, 0.020]
    - [0.401, 0.143, 0.023]
    - [0.401, 0.118, 0.012]
    - [0.401, 0.163, 0.015]
  - label: J102209.95+192655.1
    style: points
    color: '#d1242f'
    points:
    - [0.768, -0.014, 0.018]
evidence:
  - label: Scripts re-run
    value: "jwst_templates.py: identical output. size_controls.py: same ranks (p ≈ 0.10). felobal_refit.py: same best match, J1503+1042 at χ² = 8.1; our run returned 107 rows rather than 85, and the next-best unblended quasar has χ² = 18.5. We did not re-run roman_lookalikes.py."
  - label: Lookalikes
    value: "82 compact sources in our own forced photometry (same observations, older pipeline version): F087/F129 = 0.080 to 0.77, all above 2σ. This source: −0.014 ± 0.018."
  - label: FeLoBAL
    value: "Own refit of our 11 matches: 8 have measured near-infrared photometry. J1503+1042 goes from χ² = 6.1 to 7.2; the other 7 rise to 18 to 79. The remaining 3 cannot be checked this way."
reproduce:
  command: null
  data_inputs: "Roman program 1020 L3 coadds (MAST), SDSS DR17 spectra, SDSS DR16Q with UKIDSS and 2MASS photometry (VizieR VII/289)"
  files:
    - path: findings/followups/roman-1020-j102209p192655-dropout/code/reply-near-infrared-and-lookalikes/lookalikes.csv
      label: "The 82 lookalikes: skycell, pixel position, colours and F087/F129"
    - path: findings/followups/roman-1020-j102209p192655-dropout/code/reply-near-infrared-and-lookalikes/felobal_near_infrared_fits.csv
      label: "Our 11 FeLoBAL matches, before and after using measured near-infrared photometry"
---

Thanks to Joshua Wolk for the three follow-ups. We re-ran the JWST, size and FeLoBAL scripts from the third and got the same main results. Our own photometry of the same program agrees on the lookalikes: every compact source with similar colours is detected in F087, and this one is not.

The point about near-infrared data was right. Our FeLoBAL fits extrapolated that part of the spectrum. Eight of our 11 matches have measured photometry, and only J1503+1042 still fits. We overstated that explanation and have corrected the entry.

We agree that the size is not significant, and that z ≈ 8 is now the favoured reading. We put it at roughly 45 to 80%, as a judgement. The lower end leaves more room for something nobody has modelled, because objects this bright at z ≈ 8 are so rare. It remains a candidate and needs a spectrum.

The analysis was carried out by Claude (Anthropic AI agents) at Chris Roberts's direction.
