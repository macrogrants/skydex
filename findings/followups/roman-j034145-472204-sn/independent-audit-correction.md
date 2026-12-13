---
parent: roman-j034145-472204-sn
id: independent-audit-correction
title: "Independent math & code audit correction: NIR template tail, SLSN bound, photometry, and host mass"
kind: correction
author: "gwam (@novagwamrtx-hub)"
date: "2026-12-13"
repo: "https://github.com/novagwamrtx-hub/roman-pid1089-transients"
summary: "Independent math & code audit fixed 6 critical bugs (zero-padded v19 NIR tail, -19 d SLSN cut, uncorrelated main-entry SNRs, Phase 4 MAP/boundary errors, host stellar mass): 8 classes fit the single epoch equally well; only Ib & Ic-BL are disfavored."

evidence:
  - label: Core-collapse NIR bug (C1)
    value: "v19-* templates zero-padded >10,300 A; fixed at 10,100 A + alpha_NIR~U[2,4] + native-NIR SNANA/Nugent check"
  - label: SLSN-I phase cut (C2)
    value: "Removed artificial -19 d phase floor: SLSN-I restored from dlnZ=-20.3 to dlnZ=-0.31 (chi2=7.05)"
  - label: Main-entry photometry (C3)
    value: "Upgraded flagship F062 from 24.98 AB (+34.1s pixel-MAD) to 24.69 +/- 0.10 AB (+12.5s correlated); TR/VAR caveated"
  - label: Phase 4 MAP & bounds (C4/C5)
    value: "Replaced hard-coded x1=0 medians (chi2=25.5) & fake 35 mag zeros with 160 joint posterior draws (all MAP chi2 match <=0.10)"
  - label: Host stellar mass & lines (C6)
    value: "Fixed 1e-32 & solar nu*L_nu(5500A)=2.821e33 erg/s on native 4,912-pt EAZY grid -> log M*=8.42 [7.43-8.64], z=1.13 [0.42-1.80]"
  - label: Public reproducibility repo
    value: "https://github.com/novagwamrtx-hub/roman-pid1089-transients (commit 23c2ab4, automated verify_audit_all.py PASS)"
---

## Audit Correction Summary

Following publication of PRs `#1012` (parent finding) and `#1044` (initial follow-up), we commissioned an independent, read-only mathematical and code audit (`Claude Sonnet 5.5`, `reasoning_effort = 15`). That audit identified **six critical (`C1–C6`) and nine moderate (`M1–M9`) errors** that invalidated the initial supernova subtype classification, "ruled out" list, and main-entry pixel-MAD significances. Both the parent entry and the `psf-photometry-prism-and-sn-modeling` follow-up have been corrected in place, and the full audited codebase, SVO filter curves, EAZY templates, and derived tables are now public at **https://github.com/novagwamrtx-hub/roman-pid1089-transients**.

### What Changed (Superseded Initial Claims vs. Audited Results)

| Issue | Superseded Initial Claim (PR #1012 / #1044) | Audited & Corrected Result (2026-12-13) |
|---|---|---|
| **C1: `v19-*` zero-padded NIR tail** | Anchored Rayleigh-Jeans extension at `10,620–11,000 Å` (where `v19` flux is `≤ 3.5e-8`), zeroing `F184/F213` and falsely ruling out `II-P`, `IIn`, `Ic` while pushing `II-L`/`II-hot` to `z ~ 1.2–1.8`. | Truncated at verified `10,100 Å` edge, marginalized over $\alpha_{\rm NIR} \in [2,4]$, and cross-checked with native-NIR (`1000–25,000 Å`) SNANA/Nugent templates: **8 classes fit equally well (`χ² = 5.0–7.1`, `Δln Z ≤ 1.33`)**. Only `SN Ib` (`Δln Z = −6.0`) & `v19` `SN Ic-BL` (`−19.4`) are strongly disfavored. |
| **C2: `SLSN-I` phase floor** | Hard `-19 d` phase floor pinned `SLSN-I` at `-19.0 d` (`Δln Z = −20.3`, falsely "ruled out"). | Removed floor (`[-42, +35] d`): **`SLSN-I` survives (`Δln Z = −0.31`, `χ² = 7.05`)**. |
| **C3: Main-entry photometry & TNS hold** | Raw `r = 0.1925"` aperture mags (`F062 24.98 AB`) and uncorrelated pixel-MAD SNRs (`+34.1σ`, `3σ > 27.61 AB`), `T_obs = 8,360 K`. | Flagship upgraded to Gaia PSF-total fluxes & correlated sky noise (`F062 24.69 ± 0.10 AB`, `+12.5σ` stat, `3σ > 26.23 AB`, `T_obs = 7,960 +680/−600 K`, `χ² = 7.22 / 5`). Companions `TR`/`VAR` explicitly caveated pending local remeasurement. TNS submission held (`reported_to: "not yet"`). |
| **C4 & C5: Phase 4 predictions** | Hard-coded rounded marginal medians with `x1 = 0` (`SN Ia` `χ² = 25.5` vs Phase 2 `6.3`), fake `35.0 mag` ("absent") at template boundaries, and overclaimed `2–3 mag` separation of all pairs. | Replaced with 160 joint posterior draws + exact joint MAP (all MAP `χ²` match Phase 2 `≤ 0.10`), gated pre-template epochs as `unconstrained`, replaced discontinuous Sobolev heuristic (`M5`) with empirical `sncosmo` templates + accurate emission vs. absorption wavelengths, and reported honest overlapping 16–84% bands (`M4`). |
| **C6 & M7: Host SED & stellar mass** | Extra `1e-32` bug in script + wrong solar V-band denominator (`4.59e32` vs `2.82e33`), coarse-grid line aliasing (`z_med = 1.57`), bins summing to `95.3%`, and non-comparable `r = 0.35"` fit. | Native `4,912`-point (`0.9 Å`) EAZY FSPS integration + exact $(\nu L_\nu)_\odot(5500\text{ \AA}) = 2.821 \times 10^{33}\text{ erg s}^{-1}$ gives `z_med = 1.13 [0.42–1.80]`, `log M* = 8.42 [7.43–8.64]`, CDF bins summing to `1.000`, `F087→F106` break still not significant (`p = 0.21`). |
| **M1–M3, M6, M8, M9** | Single-seed identifiability noise (including non-likelihood `t_exp` in M0), unsupported `t_exp ≤ 11.1 d` global bound, unverified Prism radiometry, metadata inaccuracies (`9.4'`, `6.3"`, `56/56`, HST `Nov 9–12`, JPL timeout), no bundled code. | Fixed via 3-seed × `nlive = 350` Phase 3 audit + true fixed-$z$ conditional fits, honest Prism non-control caveat, corrected metadata (`9.19'`, `6.7"`, `56/65`, 7 completed HST visits `Nov 9–14 & 18`, JPL `HTTP 400`, `71.101 nJy/(MJy/sr)`), and full self-contained GitHub repo. |

### What Still Holds Unchanged

- **All three objects remain genuine, stationary, previously unreported astrophysical discoveries** in Roman PID 1089 (7-band detections, same-roll `PA = 169.3°` `F158`, `51–56+` clean L4 single exposures, dithered raw L2 `3×3 DQ_OR = 0`, `< 0.0114 "/h` motion limit, and independent JWST `jw02107` counterpart for `Roman VAR J034207`).
- **Flagship PSF-total calibration (`2.2–4.8%` agreement with STScI L4 `psf_flux`), observed thermal continuum (`T_obs = 7,960 +680/−600 K`, `log R_ph = 14.62–14.74`, low dust `A_V ≤ 0.6`), and rest-frame NUV (`< 3400 Å`) exclusion of normal `SN Ia` at `z ≥ 1.0`** all verified cleanly.
