---
parent: gaia-dr4-pi-sculptoris
id: long-period-companion-not-shown-dark
title: "Long period is loosely constrained; across the favoured periods the companion gives 5-18% of the light, so it is not shown to be dark"
kind: audit
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-11'
summary: "Two DR4 supplementary solutions (P = 3399 and 3039 d) both exceed Gaia's 1887-d span. A joint refit favours P = 3100-3500 d, where K/K_dark = 1.09-1.39: the companion gives 5-18% of the G light (14% at best). Dark only near P = 3600 d (2 dlnL = 4.5). Hipparcos flagged it in 1997."
evidence:
- label: Data checked
  value: "Gaia DR4 DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) EPOCH_ASTROMETRY (102 transits after nssvet parsing, 1,887-d span) and EPOCH_PARAMETERS_RVS_SINGLE (71 epochs, 1,956-d span, median error 0.17 km/s); gaiadr4 gaia_source, nss_two_body_orbit (no row), nss_two_body_orbit_supp, nss_masses_supp, nss_orbital_alternative_validation_criteria_k1_a0, rvs_two_body_orbit, ap_xp, ap_rvs; gaiadr3 nss_two_body_orbit (no row); public.hipparcos (retrieved 2026-12-11 UTC)"
- label: Two DR4 solutions
  value: "Both only in the supplementary table. AstroSpectroSB1: significance 30.2, P = 3399 +/- 87 d, e = 0.103, a0 = 49.8 +/- 1.6 mas, i = 151.5 deg, K = 5.48 +/- 0.25 km/s, efficiency 0.039. OrbitalAlternative: significance 9.8, P = 3039 +/- 189 d, e = 0.140, a0 = 40.9 +/- 4.2 mas, i = 154.4 deg. The RV-only orbit gives P = 3537 d, K = 5.39 km/s. The page's claim quotes the first period and its numbers the second"
- label: Joint refit
  value: "nssvet joint_fit started from either solution converges to P = 3238 +/- 138 d, e = 0.113, a0 = 45.21 +/- 0.26 mas, i = 153.7 deg, K = 5.99 +/- 0.04 km/s; chi2 103 for 102 transits (jitter 0.184 mas), 65.6 for 71 RVs. P is 1.72 times the astrometric span"
- label: Period profile
  value: "Joint likelihood with P fixed (e, Tp and the linear terms free): best near 3200 d; 2 delta lnL within 4 for P = 3100-3500 d, where K/K_dark = 1.09-1.39 and the companion gives 4.8-17.7% of the G light (M1 = 1.32 Msun). K/K_dark reaches 1.0 only at P = 3600 d (2 delta lnL = -4.5); longer periods give K/K_dark < 1 and fit worse (-8.8 at 3800 d, -24 at 4500 d)"
- label: Light share at the best fit
  value: "K/K_dark = 1.30 (68%: 1.17-1.42): the companion supplies 15.1% (9.5-19.4%), 14.3% (9.0-18.3%) or 13.0% (8.2-16.6%) of the G light for M1 = 1.0, 1.32 or 2.0 Msun. DR4's own flux ratio, +0.034 (-0.022 to +0.100), comes from the AstroSpectroSB1 solution and does not establish darkness"
- label: Companion mass
  value: "Over P = 3100-3500 d and M1 = 1.32 Msun: 1.31-1.53 Msun if dark, 1.76-2.23 Msun from K and i. At the best fit, from K and i: 1.90 / 2.13 / 2.57 Msun for M1 = 1.0 / 1.32 / 2.0 (dark: 1.21 / 1.38 / 1.71)"
- label: Giant
  value: "G = 4.98, BP - RP = 1.18, M_G = +0.82 at the orbital distance (67.8 pc); GSP-Spec calibrated Teff = 4764 K, log g = 2.81, [M/H] = -0.27: a red-clump giant of L ~ 40-45 Lsun, whose mass can lie anywhere from ~1 to ~2 Msun. FLAME gives 1.10 and 0.96 Msun but uses the 50.9 pc GSP-Phot distance; DPAC IsocLum gives 1.32. The companion outweighs the giant only for the lighter giant masses"
- label: Ordinary companions
  value: "A single 1.8-2.2 Msun main-sequence star would supply ~25-35% of the G light, too much; an F dwarf of ~1.4-1.5 Msun (M_G ~ 2.8-3.3) with a lighter K/M partner supplies ~9-14%, matching the best fit"
- label: Prior detection
  value: "Hipparcos (1997) gives an acceleration solution (multiplicity flag G) for HIP 7955 (HD 10537), spectral type K1 II/III. DR4 gaia_source keeps a single-star fit with the orbit unmodelled (parallax 19.02 +/- 0.67 mas, RUWE 17.6)"
plot:
  mode: scatter
  x_label: "Orbital period held fixed in the joint fit (days)"
  y_label: "RV amplitude over dark-companion prediction (K / K_dark)"
  series:
    - label: "Joint fit at fixed period"
      color: "#6b7280"
      style: line
      points:
        - [2600, 0.720]
        - [2800, 1.144]
        - [3000, 1.392]
        - [3100, 1.393]
        - [3200, 1.338]
        - [3300, 1.259]
        - [3400, 1.173]
        - [3500, 1.092]
        - [3600, 1.020]
        - [3800, 0.905]
        - [4000, 0.819]
        - [4500, 0.683]
    - label: "Periods within 2 dlnL = 4 of the best fit"
      color: "#dc2626"
      style: points
      points:
        - [3100, 1.393]
        - [3200, 1.338]
        - [3300, 1.259]
        - [3400, 1.173]
        - [3500, 1.092]
    - label: "Dark companion: 1"
      color: "#1d4ed8"
      style: line
      points:
        - [2600, 1.0]
        - [4500, 1.0]
---

## Findings

- **The orbit is real but longer than Gaia's baseline.** π Scl shows a ~45 mas photocentre wobble and a ~6 km/s RV orbit, and a joint refit of the DR4 epoch astrometry and RVS velocities fits both cleanly. The period (best ~3240 d) is 1.7 times Gaia's 1,887-day astrometric span, so period, eccentricity and wobble size trade off against each other.
- **The page mixes two DR4 solutions.** Its claim quotes the supplementary AstroSpectroSB1 period (3399 d); its numbers quote the supplementary OrbitalAlternative (3039 d, significance 9.8). Neither is in the main orbit table.
- **At the favoured periods the companion is not dark.** Profiling the joint likelihood over the period, P = 3100–3500 d fits within 2ΔlnL = 4, and there the RV amplitude is 9–39% larger than a dark companion on the measured photocentre orbit would produce: the companion supplies 5–18% of the G light (14% at the best fit). A dark companion fits only near P ≈ 3600 d, about 2σ from the best fit.
- **The mass ratio is not established.** The companion is 1.3–1.5 Msun if dark or 1.8–2.2 Msun from the RV amplitude (for a 1.32 Msun giant), while the giant, a red-clump star, could weigh 1–2 Msun. The companion outweighs it only for the lighter giant masses.
- **Ordinary stars can do it.** A single 1.8–2.2 Msun main-sequence star would be too bright, but an F dwarf with a lighter K or M partner gives the ~10–14% the best fit implies.
- **Not new.** Hipparcos already flagged π Scl with an acceleration solution in 1997.

## Conclusion

π Scl is a genuine, previously known binary with a 1.3–2.2 Msun companion on a ~9-year orbit. Over the periods the Gaia data favour, the companion contributes a few to ~18% of the G light, so a dark companion and a mass-ratio reversal are not established; a dark solution is disfavoured at about 2σ rather than excluded. Gaia DR5's longer baseline, or ground-based RVs over the next decade, would fix the period and with it the darkness test and the mass; a high-resolution spectrum could look for an F-dwarf contribution.

## Not checked

X-ray, SB9/WDS/TD-1 and AllWISE checks were not redone. The giant's mass was not re-derived from isochrones. Hipparcos intermediate data were not combined with Gaia to constrain the period.

## Method

Joint Keplerian fit of the DR4 epoch astrometry and RVS epochs with nssvet `joint_fit` (maximum-likelihood jitters, 3000 Monte Carlo draws, DR4 `tentative_parallax_bias` applied), started from each DR4 solution; a likelihood profile with the period held at 2600–4500 d and e, Tp and the linear terms refitted (total log-likelihood of astrometry plus RVs at their fitted jitters). K/K_dark is the RV amplitude on the astrometric branch over the amplitude a dark companion on the photocentre orbit would give; β_G = B(1 − 1/(K/K_dark)) with B = M2/(M1 + M2) and M2 from K, i and M1.
