---
parent: gaia-dr4-mass-ratio-reversal-3
id: heavy-but-not-dark
title: "Two companions are heavier than their giants, but TYC 3285-170-1's is luminous and the third reversal rests on a 0.58 Msun giant"
kind: refutation
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "Refits of DR4 epoch astrometry and RVs: the 3.6-sigma orbits are poorly constrained supplementary fits. TYC 3285-170-1's companion gives ~25% of the G light (K/K_dark = 1.64), the lead's ~4% at the DR4 parallax bias, and the third reversal needs an implausible 0.58 Msun giant."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (184, 112 and 170 transits after nssvet parsing), EPOCH_PARAMETERS_RVS_SINGLE (89, 54 and 82 epochs) and EPOCH_PHOTOMETRY for 5373830443304690176, 356597326269550208 and 5711064197286404992; gaiadr4 gaia_source, nss_two_body_orbit, nss_two_body_orbit_supp, nss_masses, nss_masses_supp, rvs_two_body_orbit, ap_xp, ap_rvs; public.tycho2 (TYC 3285-170-1 lies 0.2 arcsec from 356597326269550208); MAST GALEX catalogue (retrieved 2026-12-11 UTC)"
- label: Which DR4 solutions
  value: "Main table: SB1 (RVs only) for all three, significance 106.7, 31.1 and 95.2, P = 2380 +/- 57, 2194 +/- 136 and 1844 +/- 20 d. Supplementary table: OrbitalPoorlyConstrained for the lead (significance 3.59, P = 3224 +/- 795 d, a0 = 1.50 +/- 0.42 mas) and TYC 3285-170-1 (3.79, 2932 +/- 575 d, 2.36 +/- 0.62 mas), both longer than the ~1,890-d astrometric span; AstroSpectroSB1 for the third (38.4). The page's 3.6-sigma orbit, orbit plot, masses and -18.5% flux ratio come from the poorly constrained solution; its 106.7 sigma is the SB1"
- label: RV mass functions
  value: "DR4 SB1: f(M) = 0.567, 0.635 and 0.283 Msun. Edge-on, the companion outweighs the giant whenever M1 < 2.27, 2.54 and 1.13 Msun respectively. DR4's main mass table (SB1_M1, FLAME m1) gives m1 = 1.09 with m2 >= 1.55, m1 = 1.18 with m2 >= 1.59, and m1 = 1.59 with m2 >= 1.30 (no reversal) for the three"
- label: Astrometric orbit at the RV period
  value: "Holding P, e and Tp at the SB1 values, the epoch astrometry detects the orbit in all three: a0 = 1.056 +/- 0.014, 1.425 +/- 0.040 and 0.423 +/- 0.015 mas; 2 delta lnL = 781, 385 and 383 for 4 extra parameters; per-transit jitter falls from 0.30, 0.32 and 0.18 mas to 0.025, 0.052 and 0.051 mas"
- label: "UCAC2 11528655: joint refit"
  value: "P = 2402 +/- 62 d, e = 0.304, a0 = 1.066 +/- 0.014 mas (not 1.50), i = 70.1 +/- 0.6 deg; K = 13.91 +/- 0.13 km/s vs K_dark = 13.00: K/K_dark = 1.070 (68%: 1.038-1.101; 95%: 1.007-1.134) with the DR4 parallax bias (-0.061 mas, 20% of the parallax); 0.893 without it, 1.026-1.114 if the bias is off by 0.015 mas. For M1 = 1.09 Msun: M2 = 1.80 Msun and the companion gives 4.1% (2.3-5.7%) of the G light. Heavier than the giant, but not shown to be dark"
- label: "TYC 3285-170-1: joint refit"
  value: "P = 2333 +/- 131 d, e = 0.210, a0 = 1.520 +/- 0.042 mas, i = 76.5 +/- 0.9 deg; K = 15.20 +/- 0.30 km/s vs K_dark = 9.25: K/K_dark = 1.642 (68%: 1.564-1.729; 95%: 1.489-1.818), 1.514 without the bias correction (8% of the parallax). A dark companion predicts 1.000. The companion gives 22-29% of the G light (M_G = +1.3 to +1.7 beside a red-clump giant at M_G = +0.36) for M1 = 0.6-2.1 Msun"
- label: "Gaia DR4 5711064197286404992"
  value: "Reversal rests on DPAC's IsocLum m1 = 0.58 (0.31-0.84) Msun for a luminous giant (M_G = -2.52 at 4.5 kpc; FLAME L = 1,800 Lsun). FLAME gives 1.59 (XP) and 3.61 (RVS) Msun; for M1 = 1.59 the companion is 1.62 Msun (M2/M1 = 1.02), an ordinary dwarf invisible beside such a giant. K/K_dark = 1.148 (1.067-1.230) with the bias correction and 0.808 without: the bias is 42% of the parallax, so the light test is not possible"
- label: Other inconsistencies
  value: "The page quotes parallax 0.3031 mas (supplementary solution) while catalog.csv uses 0.3804 (gaia_source), and its 3.3 kpc distance skips the -0.061 mas bias correction. The -18.5% flux ratio is unphysical; it follows from the poorly constrained a0 (1.50 mas against 1.07 in the refit), not from a dark companion"
- label: UV coverage
  value: "GALEX AIS covered the lead but lists no NUV or FUV source at the star (one FUV-only source 9.5 arcsec away); no GALEX catalogue entries for the other two"
plot:
  mode: scatter
  x_label: "System: 1 = UCAC2 11528655, 2 = TYC 3285-170-1, 3 = Gaia DR4 5711064197286404992"
  y_label: "RV amplitude over dark-companion prediction (K / K_dark)"
  series:
    - label: "This refit, DR4 parallax bias applied (68% range)"
      color: "#dc2626"
      style: points
      points:
        - [1, 1.070, 0.032]
        - [2, 1.642, 0.083]
        - [3, 1.148, 0.082]
    - label: "Same, without the bias correction"
      color: "#f59e0b"
      style: points
      points:
        - [1, 0.893]
        - [2, 1.514]
        - [3, 0.808]
    - label: "Dark companion: 1"
      color: "#6b7280"
      style: line
      points:
        - [0.5, 1.0]
        - [3.5, 1.0]
---

## Findings

- **The page mixes two kinds of DR4 solution.** Each star has a strong RV-only (SB1) orbit in the main table. The page's "3.6σ" orbit, sky plot, masses and −18.5% flux ratio come from a supplementary astrometric solution labelled `OrbitalPoorlyConstrained`, whose period (3224 ± 795 d) is longer than Gaia's observing span and disagrees with the RV period (2380 ± 57 d). The "106.7 sigma" is the SB1. A −18.5% flux ratio is unphysical; it reflects the poorly measured wobble (1.50 ± 0.42 mas), not a dark companion.
- **Two companions really are heavier than their giants.** The SB1 mass functions alone (0.57 and 0.64 Msun) put the companions of UCAC2 11528655 and TYC 3285-170-1 above the giant's mass for any giant lighter than 2.3–2.5 Msun.
- **TYC 3285-170-1's companion is luminous.** With the period fixed by the RVs, the epoch astrometry measures the photocentre orbit to 3% (a0 = 1.52 mas). The RV amplitude is 1.64 times what a dark companion on that orbit would produce, and still 1.51 without the parallax-bias correction. The companion supplies about a quarter of the G light, as a hidden pair of ordinary stars (e.g. an A-type dwarf with a lighter partner) would.
- **The lead's companion is not shown to be dark.** The refit wobble (1.07 mas) is much smaller than the supplementary 1.50 mas, and K/K_dark = 1.07 (1.04–1.10) means about 4% of the light comes from the companion. The DR4 parallax bias is 20% of this star's parallax, though, and without it the ratio falls to 0.89, so darkness is untested rather than excluded.
- **The third system has no real reversal.** It depends on a 0.58 Msun mass for a giant with L ≈ 1,800 Lsun; Gaia's FLAME masses are 1.6 and 3.6 Msun, and with 1.6 Msun the companion is the same mass as the giant. DR4's own main mass table shows no reversal. The parallax bias is 42% of the parallax, so no light test is possible.

## Conclusion

The batch claim, three heavier companions with near-zero optical flux, does not hold. TYC 3285-170-1's companion is luminous (K/K_dark = 1.49–1.82 at 95%, against 1.00 for a dark companion), the third system's reversal needs an implausibly light giant, and the lead's "zero flux" comes from a poorly constrained astrometric solution that the epoch data do not reproduce. UCAC2 11528655 remains a giant with a companion of about 1.8 Msun, heavier than itself; whether that companion is a neutron star or a hidden pair of dwarfs needs a parallax zero point better than 0.015 mas or spectra that search for the companion's light.

## Not checked

The SIMBAD, AllWISE and neighbour checks were not redone. Giant masses use the DR4 catalogue values (FLAME, IsocLum); no isochrone fits were made. The orbit refits assume a single Keplerian; an unmodelled third body could bias K/K_dark.

## Method

Joint Keplerian fit of the DR4 epoch astrometry and RVS epochs with nssvet `joint_fit` (maximum-likelihood jitters, 4000 Monte Carlo draws), started at each DR4 SB1 orbit, with the parallax corrected by the DR4 `tentative_parallax_bias`. K/K_dark is the RV amplitude on the astrometric branch over the amplitude a dark companion on the photocentre orbit would give, and β_G = B(1 − 1/(K/K_dark)) with B = M2/(M1 + M2), M2 from K, i and M1. Orbit detection: weighted linear fits at the fixed SB1 orbit against the single-star model, both with maximum-likelihood jitter. Plotted errors are half the 16–84% range.
