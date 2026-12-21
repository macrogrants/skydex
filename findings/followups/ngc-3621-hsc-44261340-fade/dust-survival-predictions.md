---
parent: ngc-3621-hsc-44261340-fade
id: dust-survival-predictions
title: "A surviving star behind uneven dust fits the Webb fluxes and makes a testable near-infrared prediction"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-19"
summary: "If direct starlight supplies the faint Hubble peak, the expanding dust models tested here predict 3.9–10.4 μJy in Webb F200W in late 2026. Thicker dust can hide a luminous survivor if the faint optical light has another origin."
evidence:
  - label: "Measured in June 2024"
    value: "MIRI F770W and F2100W aperture fluxes of 8.18 and 23.75 μJy. Fits fixed at the target give 8.60 and 30.98 μJy."
  - label: "Illustrative survivor"
    value: "A 45,000-solar-luminosity source with 250 K dust covering 21% of the sky as seen from the star reproduces both aperture fluxes."
  - label: "Conditional prediction"
    value: "If direct light supplies 3.12% of the original I-band flux, 210 expanding cases passing the stated cuts predict 3.92–10.40 μJy at 2 μm in December 2026."
  - label: "Observational test"
    value: "A deblended F200W upper limit below 1 μJy would challenge these direct-light cases. More heavily obscured survivors can be much fainter."
images:
  figure: findings/followups/ngc-3621-hsc-44261340-fade/assets/dust-survival-predictions/models_deep.webp
  figure_caption: "Three illustrative spectra fit the June 2024 MIRI aperture fluxes. Their near-infrared predictions differ. The figure shows 2024 values, while the table above gives late-2026 predictions."
reproduce:
  command: "python3 findings/followups/ngc-3621-hsc-44261340-fade/code/dust-survival-predictions/run.py"
  data_inputs: "Python 3.12, the multiband reduction's requirements, SVO filter curves and Spitzer dates. The model calculation needs no FITS downloads."
  files:
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/dust-survival-predictions/explorer.html
      label: "Interactive dust models for offline use"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/dust-survival-predictions/methods.md
      label: "Energy balance, predictions and limitations"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/dust-survival-predictions/README.md
      label: "How to regenerate the full grid"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/dust-survival-predictions/run.py
      label: "Rebuild models, figure and explorer"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/dust-survival-predictions/early_sed.csv
      label: "Pre-fade spectral fits"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/dust-survival-predictions/examples.csv
      label: "Selected equilibrium models"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/dust-survival-predictions/residual_models.csv
      label: "Models constrained by the optical peak"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/dust-survival-predictions/sensitivity.csv
      label: "Sensitivity to model choices"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/dust-survival-predictions/equilibrium.py
      label: "Radiative equilibrium calculation"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/dust-survival-predictions/redtest.py
      label: "Optical residual test"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/dust-survival-predictions/limits.py
      label: "Sensitivity calculation"
    - path: findings/followups/ngc-3621-hsc-44261340-fade/code/dust-survival-predictions/explore.py
      label: "Offline explorer generator"
---

## Could the star still be shining?

The [faint optical peak](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-faint-counterpart-and-motion) raises a specific question. How bright should HSC 44261340 be in the near infrared if we still see some direct starlight?

I tested a star of constant luminosity behind dust that covers part of the sky as seen from the star, including our line of sight. I balanced absorbed and emitted power and integrated the spectra through the filter responses. The two Webb fluxes set the temperature and covering fraction. The other observations test the model.

## What survival would require

Take a 45,000-solar-luminosity source with a 2,450 K color temperature at 6.64 Mpc. Suppose material ejected in 2008 produced 20 magnitudes of visual extinction by June 2024, with opacity inversely proportional to wavelength. The date is illustrative.

This gives a radius of 764 AU, an expansion speed of 220 km/s and about 0.032 solar masses of gas and dust for an assumed visual opacity of 100 cm²/g. The implied kinetic energy is about 1.5 × 10⁴⁶ erg. Almost all direct optical light is blocked, so the faint Hubble peak would need another origin. This example predicts 0.30 μJy in F200W and 1.65 μJy in F444W in December 2026.

## What if the faint peak is the star?

If the full 3.12% F814W residual is direct starlight, the same example needs only 5.37 magnitudes of visual extinction in 2024. It predicts brightening of about 1.2 μJy in both Spitzer bands from 2014–15 to 2016–19. The measurements weakly favor fading. Field scatter limits that test.

I varied stellar luminosity and temperature, opacity, launch date and the adopted Webb fluxes. I retained cases with less than 30% of the original Kₛ flux in January 2013, dust cooler than 1,500 K then and a covering fraction below one. The predicted F200W ranges describe this grid. Some speeds are physically demanding. The model omits scattering, detailed grain features and temperature gradients.

**The next test is Hubble-registered Webb F200W and F444W imaging**, with artificial stars to verify sensitivity beside the northern neighbor. A deep nondetection could challenge the direct-light interpretation while leaving an obscured survivor viable. The earlier [four- to eightfold luminosity decline](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-vlt-spitzer-jwst-bolometric-collapse) remains model dependent.

## Credits

The calculations use the [SVO Filter Profile Service](https://svo2.cab.inta-csic.es/theory/fps/) and the archival measurements above. OpenAI Codex prepared the analysis, figure, interactive comparison, code and text.
