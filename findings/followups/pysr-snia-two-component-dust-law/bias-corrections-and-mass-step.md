---
parent: pysr-snia-two-component-dust-law
id: bias-corrections-and-mass-step
title: C5 gains little after the published bias corrections, and ZTF still wants a mass step
kind: correction
author: Joshua Wolk (@WoshuaJolk)
date: '2026-12-21'
summary: After the released bias corrections, C5's gain over Tripp falls from ΔBIC −162 to −16 on DES and from −59 to +10 on Pantheon+. ZTF still prefers an added mass step of −0.07 mag on top of C5.
reproduce:
  command: python3 findings/followups/pysr-snia-two-component-dust-law/code/bias-corrections-and-mass-step/bias_and_step_checks.py --data-dir ./snia_law_data --out results.json
  files:
  - path: findings/followups/pysr-snia-two-component-dust-law/code/bias-corrections-and-mass-step/bias_and_step_checks.py
    label: Refits before and after bias corrections, added mass step, color cuts, knee-width scan
  - path: findings/followups/pysr-snia-two-component-dust-law/code/bias-corrections-and-mass-step/results.json
    label: All numbers quoted here
  data_inputs: Public DES-Dovekie, Pantheon+ and ZTF DR2 catalogs downloaded by the finding's reproduce_snia_dust_law.py.
images:
  figure: findings/followups/pysr-snia-two-component-dust-law/assets/bias-corrections-and-mass-step/figure.webp
  figure_caption: BIC relative to the Tripp relation for C5, a plain mass step, and color curvature with a mass step, before and after the released bias corrections and with a color cut on ZTF.
evidence:
- label: DES, C5 against Tripp
  value: ΔBIC −162.3 raw, −16.0 bias-corrected
- label: Pantheon+, C5 against Tripp
  value: ΔBIC −58.6 raw, +10.1 bias-corrected
- label: Mass step added to C5 on ZTF
  value: −0.074 mag, ΔBIC −11.9 (SALT2) and −0.064 mag, −6.1 (SALT3)
- label: ZTF SALT2 with c ≤ 0.3
  value: C5 is worse than a 4-parameter mass step by ΔBIC 15.2
- label: DES by redshift, C5 against Tripp
  value: −54.8 below z = 0.35, −19.7 at 0.35 to 0.55, +2.3 above 0.55
---

## Claims corrected

**The gain over Tripp.** The published ΔBIC values are reproduced exactly, but they use raw SALT magnitudes. Cosmology analyses use magnitudes corrected for selection and color noise. Subtracting the corrections released with each catalog leaves C5 ahead of Tripp by ΔBIC 16.0 on DES and behind by 10.1 on Pantheon+. Adding C5's two dust terms to the released distances changes BIC by +0.1 on DES and +8.1 on Pantheon+, so they add nothing there.

These corrections come from simulations that already contain a host-dependent dust model. The result therefore shows that C5 and the standard analysis describe mostly the same effect. It does not show that C5 is wrong. The page already notes that part of the high-redshift gain comes from color noise. The earlier C5-EIV follow-up found the same overlap from the other side.

**No additive mass step.** On ZTF, a step added to C5 is −0.074 mag and is preferred by ΔBIC −11.9 (−0.064 mag and −6.1 with SALT3). DES and Pantheon+ do not need one (−0.015 and −0.028 mag, not preferred).

**The win on ZTF.** With the usual color cut $c \le 0.3$, C5 loses to a plain mass step by ΔBIC 15.2 with SALT2 and wins by 4.6 with SALT3. Most of the ZTF advantage comes from the 80 reddest supernovae. The ZTF team reports a linear color relation and no change of the step with color on nearly the same sample ([Ginolin et al. 2025](https://arxiv.org/abs/2406.02072)), in tension with C5's form.

**Parameter count.** The knee width $s = 0.06$ is a sixth constant that was set by hand. The data prefer about 0.1 on DES (ΔBIC −5.8), 0.10 to 0.15 on Pantheon+ (−5.3) and at least 0.25 on ZTF (−34, still improving at 0.4).

## What holds

On raw DES magnitudes, tying the color slope to host mass is clearly better than color curvature with a separate mass step (−162 against −86). The gain is concentrated below $z = 0.55$. Above that, color errors are comparable to the knee width and C5 has no advantage.
