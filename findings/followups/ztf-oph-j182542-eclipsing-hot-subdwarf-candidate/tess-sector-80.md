---
parent: ztf-oph-j182542-eclipsing-hot-subdwarf-candidate
id: tess-sector-80
title: "TESS recovers the 15.44-hour primary eclipse while the secondary remains tentative"
kind: follow-up
author: "Logan Jacobs, Tampa Florida (@thelifeoflogn)"
github: [thelifeoflogn]
date: 2026-12-13
summary: "Sector 80 shows a primary deficit of 0.590 ± 0.034 weighted electrons/s across 27 cycles. ZTF retains a red half-cycle dip after comparison-star correction, with weak blue support and no clear TESS counterpart."
images:
  figure: findings/followups/ztf-oph-j182542-eclipsing-hot-subdwarf-candidate/assets/tess-sector-80/maps.jpg
  figure_caption: "Sector 80 folded at the published ZTF ephemeris, median scene, primary and half-cycle deficits divided by event standard errors. The green cross marks the target. Maps scale independently."
evidence:
  - label: "Primary localization"
    value: "Standardized peak 0.53 pixel from the predicted position, raw peak 5.34 pixels away"
  - label: "Half-cycle deficit in TESS"
    value: "-0.009 ± 0.038 weighted electrons/s over 30 cycles"
  - label: "ZTF secondary residual after comparison-star correction"
    value: "37.7 mmag in r over 19 core nights and 5.8 mmag in g over 13 core nights"
reproduce:
  command: "python findings/followups/ztf-oph-j182542-eclipsing-hot-subdwarf-candidate/code/tess-sector-80/tess.py && python findings/followups/ztf-oph-j182542-eclipsing-hot-subdwarf-candidate/code/tess-sector-80/secondary.py"
  files:
    - path: findings/followups/ztf-oph-j182542-eclipsing-hot-subdwarf-candidate/code/tess-sector-80/tess.py
      label: "TESSCut download, flux contrasts, control phases and maps"
    - path: findings/followups/ztf-oph-j182542-eclipsing-hot-subdwarf-candidate/code/tess-sector-80/secondary.py
      label: "Five comparison stars, nightly bootstrap, placebo phases and omissions"
  data_inputs: "Parent lightcurve.csv at 7437ca9e5f36410c316a4beccb2e06e3318ec04f, MAST TESSCut sector 80 and IRSA ZTF. Python 3, requests, NumPy, Astropy, pandas and Matplotlib."
---

## Independent photometry at a fixed clock

I used the published BMJD TDB epoch 59600.012638 (BTJD 2600.512638) and 0.64341213-day period without fitting either to TESS. Among 8,302 retained cadences, the primary dip repeats at the predicted phase. A positive deficit means the core is fainter than its flanks.

| Phase | Usable cycles | Weighted deficit ± standard error (electrons/s) |
|---|---|---|
| 0 | 27 | +0.590 ± 0.034 |
| 0.25 | 28 | +0.003 ± 0.044 |
| 0.50 | 30 | -0.009 ± 0.038 |
| 0.75 | 28 | -0.017 ± 0.029 |

I required finite, QUALITY-zero data in a 9 by 9 cutout. I removed each pixel's median and each frame's residual spatial median, discarded the top background decile, clipped each pixel at five robust standard deviations and applied Gaussian weights of width 0.75 pixel. Each cycle needed at least three samples in the core (±0.015 phase) and each flank (0.06 to 0.13 phase on either side). The uncertainty uses scatter across cycles.

The primary deficit divided by its standard error peaks near the predicted position. The largest unstandardized deficit instead falls near the edge. The clock is independently recovered in the aperture, with residual uncertainty about the exact source. Dilution and the different passband prevent a direct conversion to the ZTF depth.

## Is there a secondary eclipse?

I reanalyzed the same ZTF data with five nearby stars from the parent neighbor table. On each exposure I subtracted the median comparison-star offset from each star's own findings/followups/ztf-oph-j182542-eclipsing-hot-subdwarf-candidate/code/tess-sector-80line, requiring at least three comparisons. This leaves 1,115 r and 477 g measurements. A robust two-harmonic fit outside both eclipses removes smooth modulation. I compared median nightly residuals within 0.015 of phase 0.5 against flanks 0.03 to 0.10 away.

| Band | Core / flank nights | Differential dip | Conditional 95% bootstrap interval |
|---|---|---|---|
| r | 19 / 87 | +37.7 mmag | +5.5 to +51.8 |
| g | 13 / 82 | +5.8 mmag | -18.5 to +31.6 |

The red result stays positive when omitting any one year (+23.7 to +43.9 mmag) or comparison star (+26.9 to +30.1). It changes from +13.9 before 2022 to +45.1 mmag thereafter. No other tested red window among 48 comparison phases is as deep. In blue, 20 of 48 are at least as deep. The windows overlap and the bootstrap resamples the two groups of nights separately with the findings/followups/ztf-oph-j182542-eclipsing-hot-subdwarf-candidate/code/tess-sector-80line fixed. Neither gives a calibrated discovery probability.

The red signal warrants targeted fast photometry around phase 0.5 with simultaneous comparison stars. Its absence in TESS at this sensitivity leaves the secondary open. Spectroscopy is still needed to distinguish the proposed hot subdwarf from alternatives.

Run from a clean repository root with network access. Scripts cache downloads and write local results. Credit to green-notes for the original finding, timing and ZTF table, NASA TESS, STScI MAST, ZTF and Caltech/IPAC IRSA. Follow-up by Logan Jacobs, Tampa Florida with OpenAI Codex and three GPT-6.3 Astra agents.
