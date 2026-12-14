---
# Follow-up template for an existing Skydex finding.
# Save as: findings/followups/<parent-id>/<slug>.md
# Never edit someone else's parent finding; add a follow-up instead.

parent: grb-251115a-251214b-lensed                 # Required: existing findings/<parent>.md slug
id: sonnenfeld-lens-models2                  # Required: unique lowercase slug under this parent
title: Singular isothermal ellipsoid model 
kind: follow-up                             # Required: follow-up | correction (use 'correction' if refuting or correcting a claim)
author: Alessandro Sonnenfeld (@astrosonnen)     # Required: name and GitHub handle (used for edit ownership)
date: 2026-12-14                            # Required: UTC date of follow-up
summary: Fitted the two image positions with an SIE model. Bimodal solution. One mode matches the observed time delay and flux ratio.

reproduce:
   command: python3 findings/followups/grb-251115a-251214b-lensed/code/sonnenfeld-lens-models2/fit_sie.py
   files:
     - path: findings/followups/grb-251115a-251214b-lensed/code/sonnenfeld-lens-models2/fit_sie.py
       label: Uses Glafic to fit a singular isothermal ellipsoid to the positions of the two images. Stores predicted image positions, time delays, and flux ratios.
   #data_inputs: "Distance between Images 1 and 2 and the lens."

# Strongly encouraged when you have imaging/figures: sky cutout(s) and/or figure rendered as the left-hand thumbnail on the follow-up card (tap to open full-size modal; same schema as main finding `images:`)
# Save local images under findings/followups/<parent-id>/assets/<slug>/ (WebP/JPEG/PNG/SVG, <= 150 KB each)
images:
    figures: 
       - src: findings/followups/grb-251115a-251214b-lensed/assets/sonnenfeld-lens-models2/sie_impos.png
         caption: "SIE lens model. Posterior probability of the two images of the afterglow. Assumed uncertainties were 0.3'' for Image 1 and 0.05'' for Image 2. The position angle of the mass was kept fixed to that of the light, 47 degrees East of North."

       - src: findings/followups/grb-251115a-251214b-lensed/assets/sonnenfeld-lens-models2/sie_dt_rmu.png
         caption: "SIE lens model. Posterior probability of the time delay (Image 2 - Image 1) and magnification ratio (flux 1 / flux 2), as a function of the distance of Image 1 from the lens. Dashed horizontal line indicate the observed values."

# Optional: set to true later if you need to retract your own follow-up
# withdrawn: true
---

## Rationale

I wanted to check if the observed image positions are consistent with the time delay and magnification ratio, assuming a singular isothermal ellipsoid (SIE) mass model. I fitted only the positions. 

## Setup

I assumed an uncertainty of 0.3'' for Image 1 and 0.05'' for Image 2. As the positions provide only four constraints, I kept the position angle of the SIE fixed to the value of the stellar light (47 degrees East of North). The free parameters of the model are: source position (x, y), SIE velocity dispersion, mass axis ratio. Source redshift is fixed to 2 (this only matters for the time delay). I sampled the parameter space with a Markov Chain Monte Carlo.

## Findings

The data wants a bimodal solution. In one mode, Image 1 is closer to the lens than Image 2 (mode 'near'). In the other mode, Image 1 is farther away (mode 'far').

The figure 'sie_dt_rmu' plots the predicted time delay and magnification ratio, as a function of the distance of Image 1 from the lens centre. In the 'near' mode, the time delay and flux ratio are inverted with respect to the observed one. The 'far' mode is spot on.

