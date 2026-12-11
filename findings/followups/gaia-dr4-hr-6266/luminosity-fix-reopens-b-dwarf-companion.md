---
parent: gaia-dr4-hr-6266
id: luminosity-fix-reopens-b-dwarf-companion
title: "Orbit and ~3 Msun companion confirmed; the giant is ~2.6x more luminous than stated, so an ordinary B8-9 V companion is not excluded"
kind: audit
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "A DR4 refit confirms the 4.4-yr orbit and a 2.6-3.2 Msun companion. But the page's M_G = -2.63 uses the orbit-corrupted single-star parallax; the giant is M_G = -3.90 (L ~2,500 Lsun), so a coeval B8-9 V star adds only ~2% of G light, which the photocentre test cannot exclude."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (56 transits after nssvet parsing), EPOCH_PARAMETERS_RVS_SINGLE (30 epochs), EPOCH_PHOTOMETRY; gaiadr4 gaia_source, nss_two_body_orbit_supp, nss_masses_supp, rvs_two_body_orbit, ap_xp, ap_rvs; Hipparcos (public.hipparcos, public.hipparcos_newreduction) in the Gaia archive; MAST CAOM search and the Swift UVOT image sw00043203001um2_sk.img with its exposure map; Castelli-Kurucz (ck04) models and the CALSPEC Vega spectrum (retrieved 2026-12-11 UTC)"
- label: Joint orbit refit
  value: "nssvet joint_fit of 56 transits + 30 RVS epochs: P = 1609.5 +/- 7.4 d, e = 0.226, i = 51.3 deg, a0 = 2.68 mas; chi2 59.6 for 56 transits (jitter 0.060 mas), 18.4 for 30 RVs. Matches DR4 (1599.1 +/- 12.8 d, e = 0.235, i = 52.8 deg, a0 = 2.71 mas) and the RVS-only orbit (P = 1552 +/- 37 d, K = 10.03 +/- 0.16 km/s, e = 0.225)"
- label: Which parallax
  value: "The orbit is only in nss_two_body_orbit_supp (solutions missing from the main table), so gaia_source keeps a single-star solution with the orbit unmodelled: parallax 2.179 +/- 0.100 mas, RUWE 4.52, excess noise 0.94 mas (a single-star fit to the epoch data gives 2.21 mas). The orbital parallax is 1.447 +/- 0.018 mas (1.503 after the tentative_parallax_bias of -0.057 mas)"
- label: Giant luminosity
  value: "The page's M_G = -2.63 is G = 5.682 at 2.179 mas with no extinction. With the orbital parallax (665 pc) and GSP-Phot A_G = 0.466: M_G = -3.90, L = 2,540 Lsun (2,330-2,740 across the DR4 and refit parallaxes), not ~950 Lsun. GSP-Phot (489 pc) and FLAME (L 1,439 and 1,019 Lsun; M 5.43 and 4.99 Msun) also used the short distance; DPAC's IsocLum m1 = 6.33 Msun fits the corrected luminosity"
- label: Companion mass vs giant mass
  value: "Dark companion / from K and i (bias-corrected DR4 orbit): M1 = 4.99 -> 2.61 / 2.57 Msun; 5.43 -> 2.74 / 2.70; 6.33 -> 2.99 / 2.95; 7.00 -> 3.17 / 3.12. The companion is 2.6-3.2 Msun for any plausible giant mass"
- label: Hidden-star light budget
  value: "Coeval 2.94 Msun main-sequence star (B8-9 V, M_G = +0.3 +/- 0.3): 4.2 mag fainter than the giant in G, companion share beta_G = 0.016-0.027, predicted K/K_dark = 1.05-1.09. Inner pair of F2 V stars (2 x 1.47 Msun): beta_G = 0.004, K/K_dark = 1.012. Dark companion: 1.000. With the page's M_G = -2.63 a B8-9 V star would have carried ~7% of the light and been easy to exclude"
- label: "Photocentre test: DR4 values"
  value: "K/K_dark = 0.989 +/- 0.038 from the bias-corrected DR4 orbit (0.952 without the correction); nss_masses_supp fluxratio = -0.004 (-0.021 to +0.014). On these numbers a B8-9 V companion sits 1.6-2.7 sigma high"
- label: "Photocentre test: this refit"
  value: "K_proj = 9.90 km/s vs K_dark = 9.23 km/s: K/K_dark = 1.073 (68%: 1.017-1.133; 95%: 0.965-1.197), above 1 in 90% of 4000 draws, implying beta_G = 0.022 (0.005-0.037), the B8-9 V value. Without the bias correction 1.034"
- label: Astrometric precision
  value: "Astrometry alone at the DR4 orbit gives parallax 1.512 +/- 0.027 mas against DR4's 1.447 +/- 0.018. Bootstrapping the 56 transits gives a0 sin i / parallax to +/- 8% (1.341 +/- 0.104 AU), 2-3 times DR4's formal error; the DR4 value (1.4375) lies at the 83rd percentile. The test is not decisive at the 2-7% level a B dwarf needs"
- label: UV coverage
  value: "Swift UVOT UVM2 image 00043203001 (2012-07-03, 531 s, the pointing the page cites for 2SXPS) contains the star 10 arcsec inside its edge at full exposure. It is saturated: 48,934 counts in a 5 arcsec aperture = 1.02 counts per 11.03 ms frame (limit about UVM2 = 10.6 Vega). Models predict UVM2 = 10.2-10.7 for the giant alone (E(B-V) 0.15-0.25), and a B8-9 V companion would add about half the UVM2 light, so the image tests nothing"
- label: Inner-pair stability
  value: "Outer orbit a = 5.62 AU, e = 0.235. Mardling & Aarseth (2001): an inner pair is stable for a_in < 0.85 AU, P_in < 166 d"
- label: Other checks
  value: "Hipparcos: spectral type F5 Ib-II, Hp scatter 0.007 mag, 5-parameter solution (parallax 2.27 +/- 0.47 mas, orbit unmodelled). GSP-Spec Teff 5,992 K (calibrated) to 6,254 K, log g 1.90-2.37. rv_assumed_sb2 = False and the X-ray non-detections are expected for a B dwarf at 2% of the light as for a quiet compact object, so neither discriminates"
plot:
  mode: scatter
  x_label: "Companion share of the G-band light (beta_G)"
  y_label: "RV amplitude over dark-companion prediction (K / K_dark)"
  series:
    - label: "Expected for a luminous companion (M1 = 6.33, M2 = 2.945 Msun)"
      color: "#1d4ed8"
      style: line
      points:
        - [0.0, 1.0]
        - [0.005, 1.016]
        - [0.01, 1.0325]
        - [0.015, 1.0496]
        - [0.02, 1.0672]
        - [0.025, 1.0855]
        - [0.03, 1.1043]
        - [0.035, 1.1239]
        - [0.04, 1.1441]
    - label: "Dark, F2 V pair, B8-9 V star"
      color: "#111827"
      style: points
      points:
        - [0.0, 1.0]
        - [0.0036, 1.012]
        - [0.0205, 1.069]
    - label: "This refit: 1.073"
      color: "#dc2626"
      style: line
      points:
        - [0.0, 1.073]
        - [0.04, 1.073]
    - label: "DR4 catalogue values: 0.989"
      color: "#f59e0b"
      style: line
      points:
        - [0.0, 0.989]
        - [0.04, 0.989]
---

## Findings

- **The orbit and the companion mass hold up.** A joint refit of the DR4 epoch astrometry and RVS velocities reproduces the 4.4-year orbit, and the RVS-only orbit agrees. The companion is 2.6–3.2 Msun for any giant mass from 5 to 7 Msun (3.0 Msun for DPAC's 6.33).
- **The giant's luminosity on the page is too low by a factor of about 2.6.** The orbit sits in the supplementary NSS table, so `gaia_source` still carries a single-star solution whose parallax (2.18 mas) is corrupted by the unmodelled 2.7 mas wobble. The page's M_G = −2.63 and L ≈ 950 Lsun come from that parallax with no extinction. The orbital parallax and GSP-Phot extinction give M_G = −3.90 and L ≈ 2,500 Lsun, which matches DPAC's 6.33 Msun mass for the giant.
- **That reopens the ordinary explanation.** A 2.94 Msun main-sequence star born with the giant (about 60–90 Myr ago) would be a B8–9 V dwarf, 4.2 mag fainter in G, carrying only about 2% of the light. It would raise K/K_dark to 1.05–1.09.
- **The photocentre test cannot decide.** DR4's catalogue values give K/K_dark = 0.99 ± 0.04, about 2σ below a B dwarf. This refit gives 1.07 (1.02–1.13), which is what a B dwarf predicts. The two differ mainly in parallax (1.512 vs 1.447 mas). Resampling the transits shows the key ratio is good only to about 8%, so neither result is decisive. A hidden pair of F2 V stars (K/K_dark = 1.01) cannot be told from a dark companion at all.
- **The archival UV image is saturated.** The page's "no UV counterpart" refers to catalogues. The Swift UVOT image taken with the cited X-ray pointing does contain the star, but it is saturated at 1.02 counts per frame. The giant alone is predicted to sit at the saturation limit, and a B dwarf would supply about half the UVM2 light, so the image constrains nothing.

## Conclusion

HR 6266 has a genuine 2.6–3.2 Msun companion on a 1,600-day orbit. Once the giant's luminosity is corrected, an ordinary coeval B8–9 V star would contribute only about 2% of the G light, and neither the DR4 flux ratio nor an independent refit of the epoch data can rule that out. It is also the most natural explanation, since a ~3 Msun compact remnant needs a much more massive star that died first without disrupting a 5.6 AU orbit. A dark remnant and a hidden F-star pair remain possible. A far-UV spectrum (e.g. HST/STIS), where a B8–9 V star would outshine the giant, or a blue high-resolution spectrum searching for broad He I 4471 and Mg II 4481 lines at the few-percent level, would decide.

## Not checked

The Tycho-2 proper-motion and X-ray checks were not redone. The B8–9 V and F2 V light shares use approximate main-sequence magnitudes, not isochrones. The UVOT readout streak, which can measure saturated stars, was not analysed. No XP-spectrum blue-excess test was made.

## Method

Joint Keplerian fit of the DR4 epoch astrometry and RVS epochs with nssvet `joint_fit` (maximum-likelihood jitters, 4000 Monte Carlo draws), parallax corrected by the DR4 `tentative_parallax_bias`. K/K_dark is the RV amplitude on the astrometric branch over the amplitude a dark companion on the photocentre orbit would give, and β_G = B(1 − 1/(K/K_dark)) with B = M2/(M1 + M2). The DR4 ratio's error combines the quoted K, a0, parallax and inclination errors with 0.015 mas on the bias. Precision check: 1,000 bootstrap resamplings of the transits at the DR4 orbit. Swift photometry: 5 arcsec aperture on the UVM2 sky image, background from a 27.5–35 arcsec annulus, exposure from the exposure map. UV predictions: Castelli–Kurucz spectra (6,250 K, log g 2.0; 12,000 K, log g 4.0) reddened with Cardelli et al. (1989), R_V = 3.1, through Gaussian approximations of the UVM2 and V passbands, relative to Vega.
