---
parent: roman-j164117-363601-transit-like-eclipses
id: cfht-subaru-membership-and-binary-cmd
title: "23-yr CFHT/Subaru astrometry confirms M13 membership; optical g, r, i puts star on M13's binary sequence (−0.67 mag)"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-23"
summary: "Archival 2003–2004 CFHT MegaPipe (g/r/i, 5,800 s) and 2009 Subaru images confirm M13 membership, while aligned optical photometry puts the star +2.64σ redder (−0.67 mag brighter) on M13's binary track, strongly favoring a grazing M-dwarf pair."
images:
  figure: findings/followups/roman-j164117-363601-transit-like-eclipses/assets/cfht-subaru-membership-and-binary-cmd/diagnostic.webp
  figure_caption: "Left: 23.3-year proper motion from Gaia-tied 2003 CFHT r and 2009 Subaru Rc cutouts (with 10″ CFHT r inset), moving with M13 cluster members. Center: Sub-pixel-aligned CFHT optical CMD (i vs g − i, 593 point sources) showing the target +2.64σ redder (−0.67 mag brighter) on M13's equal-mass binary locus. Right: Folded Roman F146 light curve comparing grazing binary and best non-grazing fits."
evidence:
  - label: "23-yr proper motion (CFHT + Subaru → Roman)"
    value: "μ = (−1.86, −1.38) mas/yr (2003 CFHT r, 23.3 yr, SNR 51.7, tie 14–15 mas) and (−2.21, −1.97) mas/yr (2009 Subaru Rc, 17.1 yr, tie 8–11 mas), consistent with M13 (−3.09, −2.53) mas/yr; direct 2003→2009 differential PM across 428 M13 stars is 0.52σ from the cluster."
  - label: "Optical binary sequence (CFHT g, r, i)"
    value: "g = 24.79 (SNR 14.3), r = 23.38 (SNR 51.3), i = 22.74 (SNR 28.7); at fixed i = 22.74 (n = 77), g − i = 2.045 is +2.64σ redder than M13's single-star median 1.626 ± 0.159 (96.1st pct) and g − r = 1.408 is +2.50σ redder (94.8th pct). At g − i ≈ 2.05, the target sits −0.665 mag brighter than single M13 stars (i = 23.405), matching an equal-mass binary (−0.753 mag)."
  - label: "Roman F146 centroids & free limb darkening"
    value: "In-transit centroid shifts are (−0.07 ± 0.24, −0.69 ± 0.31) mas (Oct 2) and (+0.00 ± 0.34, +0.16 ± 0.28) mas (Nov 4), ruling out a resolved blend. Event depths match (8.87 ± 0.33% vs 8.50 ± 0.34%). Grazing geometry remains preferred by 2.16–2.62σ (Δχ² = 4.65–6.84) across realistic NIR M-dwarf limb darkening."
reproduce:
  command: "uv run --with astropy --with numpy --with scipy --with matplotlib --with pillow --with certifi python3 findings/followups/roman-j164117-363601-transit-like-eclipses/code/cfht-subaru-membership-and-binary-cmd/audit_m13_candidate.py"
  data_inputs: "Public CADC FITS cutouts of CFHT MegaPipe G003.250.423+36.460 (G 1500s, I 2100s), G025.250.432+36.461 (R 5800s), and Subaru Suprime-Cam SCLA.402.253 (Rc 350s), Gaia DR3 TAP astrometry, and the parent finding's Roman F146 lightcurve.csv."
  files:
    - path: findings/followups/roman-j164117-363601-transit-like-eclipses/code/cfht-subaru-membership-and-binary-cmd/audit_m13_candidate.py
      label: "End-to-end CADC cutout astrometry, aligned 3-band CFHT CMD, free-LD fit, and figure script"
    - path: findings/followups/roman-j164117-363601-transit-like-eclipses/code/cfht-subaru-membership-and-binary-cmd/results.json
      label: "Machine-readable astrometry, optical photometry, CMD slices, and light-curve fit results"
---

## Summary of Tests

This follow-up addresses three of the open questions listed in the parent entry for **Roman J164117.35+363601.5**: proper-motion membership in M13, optical color-magnitude leverage against the equal-mass binary sequence, and free-limb-darkening sensitivity of the grazing preference.

## 1. M13 Proper-Motion Membership (23.3-Year Baseline)

Public CADC cutouts recover the star cleanly in deep archival 2003–2004 CFHT MegaPipe stacks (`r` 5,800 s, `i` 2,100 s, `g` 1,500 s) and a 2009 Subaru Suprime-Cam `Rc` stack (350 s). Tying each archival cutout to 102–105 Gaia DR3 reference stars (propagated to the archival epoch; tie RMS 7.6–15.1 mas in `r`/`Rc`) and comparing against the 2026.84 Roman position yields:

| Archival Frame | Epoch | Baseline to Roman | Gaia Ref (RMS mas) | Target SNR | Implied PM `(μ_α*, μ_δ)` (mas/yr) |
| --- | --- | --- | --- | --- | --- |
| CFHT MegaPipe `r` (5,800 s) | 2003.55 | 23.29 yr | 102 (13.8, 15.1) | 51.7 | `(−1.86, −1.38)` |
| Subaru Suprime-Cam `Rc` (350 s) | 2009.79 | 17.05 yr | 105 (11.0, 7.6) | 23.7 | `(−2.21, −1.97)` |
| CFHT MegaPipe `g` (1,500 s) | 2004.52 | 22.33 yr | 105 (23.3, 23.8) | 15.1 | `(−0.65, −3.61)` |

In the same cutout, 146 Gaia DR3 M13 members have median proper motion `(−3.093, −2.534) mas/yr`. Independent of Roman's absolute WCS zero-point, direct differential astrometry between 2003 CFHT `r` and 2009 Subaru `Rc` across 428 cluster reference stars gives a target displacement of `(+4.7, +11.2) mas` (`0.52σ` from M13). A typical foreground Galactic disk M dwarf (15–80 mas/yr, or 350–1,800 mas over 23 yr) is ruled out; the system is a genuine M13 cluster member.

## 2. Deep Optical CMD: Equal-Mass Binary Sequence Excess

Aligning the 2003–2004 CFHT `g`, `r`, and `i` stacks to sub-pixel precision (`R → I` RMS `0.096 px`, `R → G` RMS `0.077 px`) and applying curve-of-growth aperture corrections yields AB magnitudes for the target of **`g = 24.786` (SNR 14.3), `r = 23.377` (SNR 51.3), `i = 22.740` (SNR 28.7)** (`g − r = 1.408`, `r − i = 0.637`, `g − i = 2.045`).

Evaluating unbiased horizontal magnitude slices across all 593 aligned M13 point sources at **`i = 22.74 ± 0.25`** (`n = 77` stars; comparing against single M13 stars `0.753 mag` fainter at `i = 23.49 ± 0.25`, `n = 123`, to predict an equal-mass twin binary's color):

| Color | Target | M13 Single Median ± MAD | Offset from Single | Twin-Binary Expected | Percentile |
| --- | --- | --- | --- | --- | --- |
| `g − i` | **2.045** | `1.626 ± 0.159` | **+2.64σ** | `1.838` (+1.30σ) | **96.1%** |
| `g − r` | **1.408** | `1.122 ± 0.114` | **+2.50σ** | `1.237` (+1.50σ) | **94.8%** |
| `r − i` | **0.637** | `0.519 ± 0.074` | **+1.61σ** | `0.600` (+0.50σ) | **90.9%** |

Vertically at the target's color (`g − i ∈ [1.85, 2.25]`), M13's single-star main sequence (`n = 57`) lies at **`i = 23.405`**, placing **Roman J164117.35+363601.5 `−0.665 mag` brighter** — squarely on M13's equal-mass binary track (`−0.753 mag`). This aligns with the parent entry's Roman NIR colors (`F087 − F146 = 0.345`, sitting `+0.01σ` on the pair locus vs `+0.81σ` off the single-star ridge).

## 3. Roman Centroids & Free-Limb-Darkening Transit Fit

- **In-transit centroids (`lightcurve.csv`):** Median in-transit minus out-of-transit shifts are `(−0.07 ± 0.24, −0.69 ± 0.31) mas` on 2026-10-02 and `(+0.00 ± 0.34, +0.16 ± 0.28) mas` on 2026-11-04/05, ruling out a resolved visual blend.
- **Individual event depths:** Fitting each date separately gives consistent depths of `8.87 ± 0.33%` (Oct 2) and `8.50 ± 0.34%` (Nov 4).
- **Free limb darkening (`n = 506` points):** Across realistic NIR M-dwarf quadratic limb-darkening laws from `(0.15, 0.20)` through `(0.45, 0.30)`, a grazing binary (`k = 0.95–1.00`, including an equal-mass twin `f = 1`) remains preferred over the best non-grazing dark-companion transit (`k = 0.29, b = 0.71`) by **2.16–2.62σ** (`Δχ² = 4.65–6.84`). Even under extreme optical-like limb darkening `(0.60, 0.30)`, grazing geometry is still preferred (`1.38σ`).

## Conclusion

Combining the 23.3-year astrometric membership confirmation, the `< 1 mas` on-star centroid, the **`+2.64σ` (`−0.665 mag`) optical binary-sequence excess** in CFHT `g, r, i` (echoed by Roman `F087 − F146`), and the **`2.2–2.6σ` V-shaped grazing preference** across free NIR limb darkening strongly supports the parent authors' preferred interpretation: **Roman J164117.35+363601.5 is almost certainly a grazing near-equal-mass M-dwarf eclipsing binary in M13**, rather than a single star hosting a transiting globular-cluster planet.
