---
parent: ngc-7250-hsc-85058936-fading
id: multiband-hst-and-archive-audit
title: "4-band HST audit confirms a 3,000 K red-supergiant SED and logs 2014 Subaru/FOCAS frames pending SMOKA return"
kind: follow-up
author: "Joshua Wolk (@WoshuaJolk)"
date: "2026-12-21"
summary: "Archival HST F350LP/F475X/F555W/F814W/F160W photometry shows a 2,930–3,190 K, log(L/Lsun)=4.86 RSG SED, late-2013 variability, and a >3.31 mag fade. A multi-archive sweep finds 0 pre-2013 deep frames and flags 2014-07-31 Subaru/FOCAS frames blocked until SMOKA returns."
evidence:
  - label: "WFC3/IR F160W (Nov–Dec 2013)"
    value: "1,841 ± 107 nJy (+17.2σ, AB = 23.24 ± 0.06) across 3 visits after sub-pixel spike subtraction; dereddened F555W+F814W+F160W blackbody gives T_eff = 2,927–3,193 K, R = 834–1,046 R_sun, log(L/L_sun) = 4.81–4.86 (M_bol = −7.41 to −7.29)."
  - label: "Late-2013 optical variability & blue limit"
    value: "F350LP rose +22% (205 → 250 nJy, Sep 28 to Oct 20) then fell −34% to 166 ± 5 nJy by Dec 11; F555W rose +86% (+4.8σ) Sep 28 → Nov 24 while the OB neighbor 1.20″ E held within ±4%; Oct 5 F475X 3σ limit < 16.3 nJy (AB > 28.37, F475X−F814W > +3.86)."
  - label: "Deep fade & mover exclusion"
    value: "F555W vanished by 2015-10-11 (1.9 ± 9.3 nJy, AB > 27.6); stacked 22.7 ks Oct 2023 ACS F814W gives +10.0 ± 6.8 nJy (+1.5σ, 3σ < 30.3 nJy, AB > 27.70, > 3.31 mag / > 21× drop). 2013→2015 shift is 12.5 mas with 0 new movers within 3.0″."
  - label: "Multi-archive sweep & Subaru/SMOKA hold"
    value: "JWST PID 1995 (2022-11-05) hits the NIRCam Module A/B gap; Gemini (0), Keck KOA (0 imaging), and CADC (0 deep pre-2013) are empty. CADC indexes 2014-07-31 Subaru/FOCAS B/V/R/I (FCSA00157671–78) mid-fade frames, currently blocked by NAOJ SMOKA's security suspension since 2026-12-01."
images:
  figure: findings/followups/ngc-7250-hsc-85058936-fading/assets/multiband-hst-and-archive-audit/audit.webp
  figure_caption: "Multi-band HST cutouts (F350LP, F555W, F814W, spike-subtracted F160W, and 22.7 ks Oct 2023 ACS stack), 74-day late-2013 optical light curves against spike-free comparison stars, and the dereddened 3-band RSG blackbody SED fit at d = 19.8 Mpc."
reproduce:
  command: "python3 findings/followups/ngc-7250-hsc-85058936-fading/code/multiband-hst-and-archive-audit/audit.py"
  data_inputs: "Python 3.9+ (stdlib only) and the attached HST photometry and multi-archive coverage tables. Optional --live flag tests HLA fitscut and NAOJ SMOKA availability."
  files:
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/multiband-hst-and-archive-audit/photometry.csv
      label: "All 23 archival HST measurements (F350LP, F475X, F555W, F814W, F160W)"
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/multiband-hst-and-archive-audit/archive_sweep.csv
      label: "Complete multi-observatory coverage log (HST, JWST, Gemini, Keck, CADC, Subaru/SMOKA, Spitzer, ZTF)"
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/multiband-hst-and-archive-audit/audit.py
      label: "Reproduce the combined F160W flux, fade depth, variability significance, and 3-band blackbody SED fits"
    - path: findings/followups/ngc-7250-hsc-85058936-fading/code/multiband-hst-and-archive-audit/README.md
      label: "Methodology, diffraction-spike hygiene, and SMOKA recovery instructions"
---

## Multi-band HST photometry and red-supergiant SED

I independently audited Craig Vander Galien’s `F814W` fade across all 26 archival HST visits covering `HSC 85058936` from September 2013 to October 2023 (`F350LP`, `F475X`, `F555W`, `F814W`, and `F160W`).

A 10th-magnitude foreground star (`TYC 3203-450-1`) casts a diffraction spike `1.1″` east of the target in Roll A (Sep–Oct 2013) and `0.65″` east in Roll B (Nov–Dec 2013 and Oct 2015); the spike is absent in the 2023 ACS visits. Visual inspection confirms `HSC 85058936` is cleanly separated from the spike in every epoch. Anchoring all comparison stars from the spike-free 2023 ACS stack and removing the Roll-B `F160W` spike via sub-pixel alignment and per-column quadratic radial subtraction yields three consistent `1.6 μm` detections (`1,836 ± 195`, `1,776 ± 183`, and `1,907 ± 179 nJy`), combining to **`1,841 ± 107 nJy` (`+17.2σ`, `AB = 23.24 ± 0.06`)**.

At NGC 7250’s distance (`d = 19.8 Mpc`, `μ = 31.48`, Milky Way `E(B−V) = 0.153`), a dereddened 3-band blackbody fit (`F555W + F814W + F160W`) matches a cool red supergiant:

- **Sep/Oct 2013:** `T_eff = 2,927 K`, `R_* = 1,046 R_sun`, `L_bol = 7.23 × 10⁴ L_sun` (`log L/L_sun = 4.86`, `M_bol = −7.41`, `χ² = 2.36`).
- **Late-Nov 2013:** `T_eff = 3,193 K`, `R_* = 834 R_sun`, `L_bol = 6.51 × 10⁴ L_sun` (`log L/L_sun = 4.81`, `M_bol = −7.29`, `χ² = 13.94`) — slight optical warming at nearly constant bolometric luminosity (with mild departure from a single Planck curve during the Nov `F555W` rise).

An Oct 5, 2013 `F475X` exposure (`ic450lcjq`, 200 s) gives a null `+3.3 ± 4.3 nJy` (`3σ < 16.3 nJy`, `AB > 28.37`), yielding `F475X − F814W > +3.86 AB` and ruling out a hot blue continuum or normal Type II-P plateau.

## Late-2013 variability, fade depth, and impostor checks

- **74-day optical activity before the fade:** Across 11 `F350LP` visits (`2013-09-28` to `2013-12-11`), the source rose `+22%` to an Oct 20 peak (`205.4 ± 3.9 → 250.4 ± 4.0 nJy`) and then declined monotonically `−34%` to `165.5 ± 4.7 nJy` on Dec 11, while 4 spike-free field stars stayed constant around scale `1.00`. Independently, `F555W` brightened `+86%` (`+4.8σ`, `62.7 ± 8.2 → 116.5 ± 7.6 nJy`) from Sep 28 to Nov 24 while the verified neighbor `1.20″` (`116 pc`) east stayed constant within ±4% (`279.6 → 290.5 → 266.6 nJy`; `F555W = 23.79`, `F814W = 23.49`, `M_V ≈ −8.2` OB supergiant).
- **Multi-band disappearance:** By `2015-10-11`, `F555W` vanished (`1.9 ± 9.3 nJy`, `AB > 27.6`) and `F814W` dropped `−76%` from its Nov 2013 peak (`639.4 ± 19.1 → 153.8 ± 17.4 nJy`). Stacking all four Oct 2023 ACS `F814W` visits (`22.7 ks`, `jeyr23–26`) with local quadratic background plus PSF modeling gives `+10.0 ± 6.8 nJy` (`+1.5σ`), a `3σ` upper limit `< 30.3 nJy` (`AB > 27.70`, fade `> 3.31 mag`, `> 21×`).
- **No foreground mover or bright outburst:** The 2013→2015 relative centroid shift is `12.5 mas` (`6.4 mas/yr`, ~0.3 px), and zero new/brightened sources (`> 180 nJy` and `> 2×` 2013 flux) appear within `3.0″` in 2023 ACS. Same-roll Spitzer/SPIRITS `IRAC2` (4.5 μm, `2014–2016`) center-pixel differences are flat/negative (`−0.8` to `−2.9 μJy`, `6–11 μJy` RMS from `TYC 3203-450-1` wings), ruling out a `> 15–20 μJy` mid-IR dust burst though not sensitive to a ~1 μJy surviving star. ZTF/ALeRCE (`2018–2026`) has 0 alerts within `5″`.

## Multi-archive sweep and pending Subaru/SMOKA check

We swept public 4–10 m optical/IR and space archives for pre-2013 baseline frames and post-2015 IR limits (full table in `archive_sweep.csv`):

- **JWST (`PID 1995`, `2022-11-05`):** Observed NGC 7250 in `F115W` and `F444W`, but `HSC 85058936` lands dead-center in the NIRCam Module A/B chip gap (`x = 2495 / 4972` in `F444W`).
- **Gemini Observatory Archive:** 0 observations within `30′`.
- **Keck Observatory Archive (KOA):** 0 imaging frames across all 14 public instruments (27 public longslit/echelle spectra target SN 2013dy and H II regions).
- **CADC (CFHT / UKIRT / Euclid / NOAO) & JVO:** 0 deep pre-2013 frames (only shallow 2006 SDSS, 2010–11 APASS, 5 CRTS nights in 2008–09, PS1, and POSS-I/II; 0 WIRCam, UKIRT, Euclid, pre-2013 Suprime-Cam, or 2005–2011 MOIRCS). Post-2015 CADC holds one shallow blue exposure (`2025-12-18` CFHT MegaPrime `CaHK`, 200 s, `3254580`).
- **Subaru / NAOJ SMOKA (logged for recovery once back online):** The CADC Subaru mirror (indexed through `2016-06-02`) surfaces an 8.2 m mid-fade epoch on **`2014-07-31` with Subaru/FOCAS (`B, V, R, I`, 90 s each; frame IDs `FCSA00157671`, `FCSA00157673`, `FCSA00157675`, `FCSA00157677` + Chip 2 `FCSA00157678`, CADC `FCSE00157671–85`)**, positioned halfway between the Dec 2013 HST peak and the Oct 2015 fade. Raw FITS downloads via CANFAR/SMOKA are currently blocked because NAOJ ADAC suspended `smoka.nao.ac.jp` for security maintenance starting `2026-12-01`. Once SMOKA returns online, two priority checks should be run immediately:
  1. Download and measure the **`2014-07-31` Subaru/FOCAS `I`-band (`FCSA00157677`/`78`)** frames to independently verify the fade and constrain the mid-2014 decay slope.
  2. Query SMOKA directly for **post-`2016-06-02` Subaru HSC (`i2`/`z`/`y`)** and **`2012–2026` MOIRCS (`J/H/Ks`) / IRCS (AO `K`)** exposures, which are not covered by CADC’s Subaru mirror and could provide either a deeper post-fade optical limit or a decisive post-fade near-IR check.

## Interpretation and open questions

This audit strengthens `HSC 85058936` into a strong `15–18 M_sun` failed-supernova candidate (`log L/L_sun = 4.86`, `T_eff ≈ 2,930–3,190 K`, OB-supergiant neighborhood, `> 3.31 mag` optical fade), but **does not prove stellar collapse**. Because no deep pre-2013 baseline exists and JWST `PID 1995` fell on a chip gap, two alternatives remain open: (1) a fading 2013 Luminous Red Nova or red outburst whose pre-2013 quiescence was unobserved, and (2) an RSG obscured by newly formed dust that remains bright in the near/mid-IR. Beyond checking SMOKA once restored, querying the LBT Failed Supernova survey (`2008–2026` monitoring) and obtaining a single short JWST NIRCam (`F150W` + `F444W`) or 8–10 m AO `K`-band frame would definitively distinguish direct collapse from a dust-enshrouded survivor.

## Credits

Archival data from NASA/ESA HST (MAST/HLA), NASA/ESA/CSA JWST (MAST), Spitzer/SPIRITS (IRSA), CADC, JVO, Gemini, Keck KOA, ZTF/ALeRCE, Pan-STARRS1, and CRTS. Antigravity (Gemini) executed the archival queries, HST photometry, blackbody SED modeling, figure generation, and draft preparation under Joshua Wolk’s direction.
