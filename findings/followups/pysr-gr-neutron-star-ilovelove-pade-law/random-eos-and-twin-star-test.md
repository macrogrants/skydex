---
parent: pysr-gr-neutron-star-ilovelove-pade-law
id: random-eos-and-twin-star-test
title: Two-variable I-Love-Love law holds on 240 random equations of state and on twin stars
kind: follow-up
author: Joshua Wolk (@WoshuaJolk)
date: '2026-12-21'
summary: With its constants frozen, the two-variable law predicts the moment of inertia to 0.04% RMS on 240 new random equations of state and 0.08% on twin stars. Against a polynomial given the same two inputs the gain is 2 to 3 times, not 6 to 10.
reproduce:
  command: python3 findings/followups/pysr-gr-neutron-star-ilovelove-pade-law/code/random-eos-and-twin-star-test/stress_test.py --dataset ./gr_ns_output/ns_gr_dataset.csv --out results.json
  files:
  - path: findings/followups/pysr-gr-neutron-star-ilovelove-pade-law/code/random-eos-and-twin-star-test/stress_test.py
    label: Random and twin-star equations of state, independent solver, same-input baseline
  - path: findings/followups/pysr-gr-neutron-star-ilovelove-pade-law/code/random-eos-and-twin-star-test/results.json
    label: All numbers quoted here
  data_inputs: No observational data. ns_gr_dataset.csv is written by the finding's reproduce_gr_ns_laws.py.
images:
  figure: findings/followups/pysr-gr-neutron-star-ilovelove-pade-law/assets/random-eos-and-twin-star-test/figure.webp
  figure_caption: RMS error in the moment of inertia for the frozen two-variable law, a 5-parameter log-polynomial in the same two inputs, and the frozen one-variable law.
evidence:
- label: New stars
  value: 1,800 on 240 random equations of state, 731 twin stars on 72 more
- label: Two-variable law
  value: 0.042% hadronic, 0.038% hybrid, 0.078% twin stars (RMS), worst star 0.33%
- label: Same-input 5-parameter polynomial
  value: 0.117%, 0.104%, 0.194%
- label: One-variable law
  value: 0.69%, 0.64%, 0.62%
- label: Precision needed on Λ₃
  value: 12%, 9.5%, 7% at 1.2, 1.4, 1.8 M⊙ for 0.3% in Ī
---

## What was tested

The finding scored its law on 19 held-out equations of state chosen by hand. This test draws 120 random piecewise polytropes and 120 random hybrids with a first-order phase transition, keeps those that are causal and reach $1.97\,M_\odot$, and scores every star above $0.9\,M_\odot$ with the published constants. It also covers stars on a second stable branch after a strong phase transition (twin stars), which the finding did not include.

A separate solver, written with a different form of the tidal equation and a different way of extracting the moment of inertia, agrees with the finding's solver to $1.2\times10^{-8}$ in $\bar I$ and $5\times10^{-8}$ in $\Lambda_2$ on six stars.

## What holds

- The two-variable law keeps its accuracy. RMS error is 0.042% on random hadronic stars and 0.038% on random hybrids, the same as on the finding's hadronic and hybrid test stars.
- Twin stars are harder, at 0.078% RMS and 0.33% at worst, but the law does not break.

## What needs adjusting

- The quoted gain of 6 to 10 times compares a law using $\Lambda_2$ and $\Lambda_3$ with polynomials using $\Lambda_2$ alone. The best 5-parameter log-polynomial in both inputs, fitted to the same training stars, reaches 0.08 to 0.21% on the finding's test sets and 0.10 to 0.12% on the random ones. The law is 2 to 3 times better than that. The rest of the gain comes from adding $\Lambda_3$.
- The one-variable law has 0.64 to 0.69% RMS error on random equations of state (3.6% at worst), against 0.26 to 0.33% on the finding's test sets. Published fits degrade in the same way (Yagi and Yunes 2017: 0.69 to 0.72%). The hand-picked set understates how much the relation between $\bar I$ and $\Lambda_2$ varies.
- To use the two-variable law at the 0.3% level, $\Lambda_3$ must be known to 7 to 12%, which current detectors cannot do.
