---
parent: ngc-3621-hsc-44261340-fade
id: recovery-and-infrared-astrometry
title: Testing the predicted return of HSC 44261340 with Gemini and Spitzer
kind: follow-up
author: Will DePue (@0hq)
date: '2026-12-25'
summary: Gemini found no substantial return of the lost near-infrared light in early 2026. Spitzer favors the original Hubble star for the large decline. The predicted 2.7× red optical rise still needs a direct measurement.
images:
  figure: findings/followups/ngc-3621-hsc-44261340-fade/assets/recovery-and-infrared-astrometry/f02.webp
  figure_caption: Spitzer measurements and simulated changes at the original Hubble position and its northern neighbor.
evidence:
- label: Hubble F814W
  value: 3.0 ± 0.2 → 0.10 ± 0.04 µJy
- label: Gemini Kₛ return
  value: −2.7% · local scatter 11.2 percentage points
- label: Spitzer loss
  value: 10.56 / 8.40 µJy at 3.6 / 4.5 µm
- label: Siding Spring
  value: 1.91″ mismatch for a simple flash
reproduce:
  command: python3 findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/check.py
  files:
  - path: findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/report.md
    label: Full illustrated analysis, caveats and observing tests
  - path: findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/check.py
    label: Replay key numbers from the tables with Python 3
  - path: findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/adopt.csv
    label: Near-infrared estimates
  - path: findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/color_M2fit.csv
    label: Graphite shell examples
  - path: findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/color_inject.csv
    label: Photometric recovery checks
  - path: findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/depth_results.csv
    label: Simulated Hubble recovery sensitivity
  - path: findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/initial-tests.csv
    label: Historical register of 87 questions and first-pass outcomes
  - path: findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/jack.csv
    label: Ground-based consistency checks
  - path: findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/light.csv
    label: Spitzer light curve
  - path: findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/oxygen_ks.csv
    label: Silicate dust models and artificial star tests
  - path: findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/paired.csv
    label: Spitzer source localization trials
  - path: findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/recovery.csv
    label: Gemini recovery measurements
  - path: findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/sss_orphans.csv
    label: Siding Spring catalog entries
  data_inputs: HST F814W on 2003-02-03 and 2023-12-28, VLT Ks in January 2004 and 2013, Gemini South Ks on 2026-01-17 and 2026-02-07, IRSA Spitzer IRAC 2004 and 2014–19, JWST 2024 at ICRS 169.553735, −32.828286 deg. Siding Spring detections are catalog entries only.
---

## Findings

Craig Vander Galien identified the optical fade. Building on that result and archival work by Joshua Wolk and James Guillochon, we tested whether the source is brightening again and which star supplied the infrared light.

**The 2.7× prediction is still open.** Fitting the neighbor 0.285″ away separately gives about 3.0 µJy in Hubble F814W in February 2003 and 0.10 µJy in December 2023. For a steady star behind an expanding dust screen launched in 2008, the December 2026 forecast is about 0.27 µJy if the star supplies all the residual light. An unresolved blend can almost erase that rebound.

**Gemini measures a different wavelength.** We compared 25 early-2026 exposures with 2004 and 2013 VLT images. The measured return is consistent with zero. In artificial-source tests only 1 of 227 trials for a model predicting 60% recovery returned so little light, compared with 51 of 227 for one predicting 4%. Both predict a large optical rise.

**The large Spitzer change favors the Hubble star.** A simulated decline at the northern neighbor matched the observed preference for the Hubble site in 5 of 156 trials. The smaller later change could belong to either star.

Four February 2008 ground images favor a source already faint, which challenges the illustrative launch date. The February 2009 Siding Spring catalog positions miss the path expected for a flash at this star by 1.91″. We lack the images needed to test for blending. A repeat Hubble F814W exposure would test the recovery directly.

[Full analysis and figures](https://github.com/macrogrants/skydex/blob/main/findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/report.md) · [87 initial tests](https://github.com/macrogrants/skydex/blob/main/findings/followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/initial-tests.csv) · [Wider survey](https://skydex.org/hst-f814w-faders-infrared-219)
