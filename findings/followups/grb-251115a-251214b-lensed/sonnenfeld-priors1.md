---
# Follow-up template for an existing Skydex finding.
# Save as: findings/followups/<parent-id>/<slug>.md
# Never edit someone else's parent finding; add a follow-up instead.

parent: grb-251115a-251214b-lensed                 # Required: existing findings/<parent>.md slug
id: sonnenfeld-priors1                  # Required: unique lowercase slug under this parent
title: Prior on the Einstein radius of the lens 
kind: follow-up                             # Required: follow-up | correction (use 'correction' if refuting or correcting a claim)
author: Alessandro Sonnenfeld (@astrosonnen)     # Required: name and GitHub handle (used for edit ownership)
date: 2026-12-14                            # Required: UTC date of follow-up
summary: Used strong lensing measurements from the literature to get a prior on the mass of the lens, and its Einstein radius. It is consistent with theobserved image separation.

reproduce:
   command: python3 findings/followups/grb-251115a-251214b-lensed/code/sonnenfeld-priors1/get_lens_mass_prior.py
   files:
     - path: findings/followups/grb-251115a-251214b-lensed/code/sonnenfeld-priors1/get_lens_mass_prior.py
       label: Given the rest-frame r-band Luminosity of the lens, predicts its lensing mass. Computes the Einstein radius as a function of source redshift.
   #data_inputs: "Distance between Images 1 and 2 and the lens."

# Strongly encouraged when you have imaging/figures: sky cutout(s) and/or figure rendered as the left-hand thumbnail on the follow-up card (tap to open full-size modal; same schema as main finding `images:`)
# Save local images under findings/followups/<parent-id>/assets/<slug>/ (WebP/JPEG/PNG/SVG, <= 150 KB each)
images:
   figure: findings/followups/grb-251115a-251214b-lensed/assets/sonnenfeld-priors1/theta_ein_vs_zs.png
   figure_caption: "Probability distribution of the Einstein radius of the lens, as a function of the source redshift. At each redshift, bounds mark 95% and 68% enclosed probability."

# Optional: set to true later if you need to retract your own follow-up
# withdrawn: true
---

## Rationale

I wanted to check if the supposed lens galaxy can produce an Einstein radius comparable to the observed one.

## Setup

Given the de-reddened DES griz photometry, I obtained the rest-frame r-band luminosity. It is log10(L_r h^2/L_r,Sun) = 10.30 (confirmed by Claude). I assumed an average size for this luminosity and redshift of 2.4kpc (I do not trust the DES measurement of size, given that the galaxy is barely resolved).
Then I used the model of Euclid Collaboration: Sonnenfeld et al. (2026, arXiv:2611.00224) to obtain a probability distribution for the total projected mass enclosed within 5kpc/h, for a galaxy of that luminosity, size, and redshift. Finally, I computed the probability distribution in Einstein radius, as a function of source redshift.

## Findings

For most source redshifts, the model is consistent with an Einstein radius of 0.5'' (corresponding to an image separation of 1''). The galaxy could be a strong lens.

