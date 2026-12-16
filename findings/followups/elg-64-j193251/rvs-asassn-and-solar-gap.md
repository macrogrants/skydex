---
parent: elg-64-j193251
id: rvs-asassn-and-solar-gap
title: "No orbit in DR4 epoch astrometry; eccentric orbits loosen the mass limits, and the unseen minimum fell in Gaia's Sun gap"
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-16
summary: "DR4 epoch astrometry fits a single star; no orbit (FAP 0.44). At e = 0.5 the worst orientation allows 1.2 M☉ at 11 yr (page: 0.46). Field stars stay flat in eclipse; the 73.5-d gap is Gaia's 45° Sun limit. RVS: v sin i ≲ 56 km/s."
evidence:
  - label: Epoch astrometry
    value: "72 transits (624 CCDs) reproduce AGIS within 0.01σ. Single star: jitter 0.060 mas; acceleration Δχ² 1.4. Orbit search 30 d–40 yr: best Δχ² 18.4 (45 d), FAP 0.44. Eclipse-phased orbits: best Δχ² 4.05"
  - label: Companion mass limits (3σ, dark)
    value: "Circular: 0.26 / 0.45 / 0.91 M☉ at 11.1 / 15 / 20 yr. e = 0.5, worst orientation: 1.20 / 4.06 / 19.3 M☉ (the page's apastron case: 0.53 / 2.29 / 12.6). WD/NS exclusion holds only for near-circular orbits"
  - label: Data checked
    value: "Gaia DR4 EPOCH_ASTROMETRY, EPOCH_PHOTOMETRY of ELG-64 and its 39 nearest field stars of G 14.5–17, EPOCH_SPECTRUM_RVS (27 transits, albireo), Gaia DR3 statistics, ASAS-SN Sky Patrol V3 V and g light curves (with 11 comparison stars), JoHantgen et al. 2026"
  - label: Field control
    value: "On the five eclipse visits, 38 field stars (G 14.7–16.9, 6–98″) have median ΔG −0.0004 mag and 95% of visit medians within 0.010 mag, while ELG-64 is 0.15–1.21 mag faint. The two >5σ cases are an intrinsic variable (+0.35) and a −0.03 blip"
  - label: Why the minimum was missed
    value: "ELG-64 was within 45° of the Sun from 2014-12-13 to 2015-02-21 (minimum 29.6° on 2015-01-17). Gaia cannot observe there, which is the page's 73.5-d gap (last transit at 44.7°, next at 47.9°); ground surveys had only twilight"
  - label: Gaia DR3
    value: "Per-CCD G scatter 0.037 mag, above 98% of 616 field stars of the same magnitude, from an independent processing cycle; DR3 used ~27 of the 41 DR4 transits in its window"
  - label: RVS spectra
    value: "No DR4 epoch RV is valid. FoV1 stack: −52.5 ± 6.3 km/s, v sin i ≲ 56 km/s (Δχ² = 4). In-eclipse line strength 0.89 ± 0.31 of out-of-eclipse. FoV2 stacks barely detect the star (Δχ² ≤ 6.5) at wrong velocities"
  - label: ASAS-SN
    value: "No V epoch from 2012-03-16 to 2015-02-12. ELG-64 supplies ~23% of the 8\" aperture, so even the 1.21-mag point would be a 15% drop. g band 2018.26–2026.89 shows nothing at that level; ELG-64's lowest bins (late 2025 and 2026) are shared by both neighbours and within 1σ of the comparison stars"
images:
  figure: findings/followups/elg-64-j193251/assets/rvs-asassn-and-solar-gap/audit.webp
  figure_caption: "(a) Gaia DR4 G of ELG-64 (red) and of field stars within 2′ (grey) through the eclipse; shaded: ELG-64 within 45° of the Sun, where Gaia cannot observe. (b) ASAS-SN Sky Patrol V3: g-band 30-day bins divided by an 11-star comparison ensemble (blue) and single V epochs (grey), both in an aperture where ELG-64 supplies ~23% of the light; red lines: what 0.7 and 1.21 mag dimmings of ELG-64 would look like. (c) RVS template detection vs velocity (albireo) for FoV1 and FoV2 stacks; dashed: −52.5 km/s. (d) RVS line strength per FoV1 transit vs eclipse depth. (e) Best orbit (Δχ² vs a single star) in the DR4 epoch astrometry at each period; dashed and dotted: 95th and 99th percentiles of the best Δχ² in noise-only simulations; shaded: periods allowed by the photometry. (f) 3σ dark-companion mass limits from edge-on orbits with conjunction at the eclipse, for circular orbits and for eccentric ones at the median and worst orientation."
  crosshair: false
plot:
  mode: scatter
  x_label: "Orbital period (yr); eclipse-phased edge-on orbits, d = 2.735 kpc, M1 = 1.40 Msun"
  y_label: "3-sigma dark-companion mass limit from Gaia DR4 epoch astrometry (Msun)"
  y_log: true
  legend_pos: top-left
  series:
    - label: "Circular"
      color: "#111111"
      style: line+points
      points:
        - [11.1, 0.26]
        - [12.0, 0.29]
        - [13.0, 0.33]
        - [15.0, 0.45]
        - [17.5, 0.64]
        - [20.0, 0.91]
        - [25.0, 1.80]
        - [30.0, 3.62]
    - label: "e = 0.5, eclipse at apastron (the page's case)"
      color: "#e67e22"
      style: line+points
      points:
        - [11.1, 0.53]
        - [12.0, 0.77]
        - [13.0, 1.13]
        - [15.0, 2.29]
        - [17.5, 5.40]
        - [20.0, 12.63]
        - [25.0, 61.30]
        - [30.0, 233.74]
    - label: "e = 0.5, worst orientation"
      color: "#c0392b"
      style: line+points
      points:
        - [11.1, 1.20]
        - [12.0, 1.57]
        - [13.0, 2.15]
        - [15.0, 4.06]
        - [17.5, 8.92]
        - [20.0, 19.28]
        - [25.0, 86.97]
        - [30.0, 309.06]
reproduce:
  command: python3 -I findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/audit.py
  files:
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/audit.py
      label: Offline audit (numpy; about 1 minute) printing every quoted number; --figure draws the diagnostic plot
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/rebuild.py
      label: Rebuilds the Gaia tables from the archive (TAP, DataLink); documents the albireo fits and the ASAS-SN Sky Patrol V3 requests
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/astrometry.py
      label: Per-transit astrometric models, Thiele-Innes orbit search and eclipse-phased orbit fits (numpy)
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/transits.csv
      label: Per-transit along-scan astrometry from DR4 EPOCH_ASTROMETRY (72 transits, 624 CCDs)
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/catalog.csv
      label: Gaia DR4 and DR3 archive values used, as published
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/gaia_epoch_phot.csv
      label: Gaia DR4 EPOCH_PHOTOMETRY G/BP/RP of ELG-64 and the field stars within 2′
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/dr3_stats.csv
      label: Gaia DR3 photometric statistics of the 616 stars of G 15.4–15.95 within 15′
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/rvs_epoch_flux.csv
      label: The 27 Gaia DR4 RVS epoch spectra (normalised flux, 846–870 nm)
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/rvs_epoch_flux_error.csv
      label: Their published flux errors
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/rvs_transits.csv
      label: Per-transit albireo velocities, detection Δχ² and FoV1 line strengths, with the eclipse depth at each transit
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/rvs_chi2_vs_velocity.csv
      label: albireo template-detection Δχ² vs velocity for the in- and out-of-eclipse stacks of each field of view
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/rvs_false_peak_pairs.csv
      label: albireo Δχ² at −52.5 km/s and of the best peak > 60 km/s away, for all 36 pairs of out-of-eclipse FoV1 transits
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/rvs_vsini_curves.csv
      label: albireo Δχ² vs v sin i for the out-of-eclipse FoV1 stacks
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/rvs_stack_velocities.csv
      label: albireo velocities of the stacks (light free)
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/rvs_stack_fits.csv
      label: albireo line strengths of the stacks at −52.5 km/s
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/albireo_template_on_rvs_grid.csv
      label: The albireo BOSZ template (6500 K, log g 4.0, [M/H] 0) at −52.5 km/s on the RVS grid, for the numpy cross-check
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/asassn_v3_V_epochs_to_2015apr.csv
      label: ASAS-SN Sky Patrol V3 V-band epochs of ELG-64 up to 2015 April
    - path: findings/followups/elg-64-j193251/code/rvs-asassn-and-solar-gap/asassn_v3_g_30d_bins.csv
      label: ASAS-SN Sky Patrol V3 g-band 30-day bins of ELG-64, its two blended neighbours and an 11-star comparison ensemble
  data_inputs: "ESA Gaia DR4 TAP and DataLink (EPOCH_ASTROMETRY, EPOCH_PHOTOMETRY, EPOCH_SPECTRUM_RVS, EPOCH_PARAMETERS_RVS_SINGLE), Gaia DR3 TAP, ASAS-SN Sky Patrol V3 (star 82786953, release 85548276addd484b). Tools: albireo commit 02dd285 with the BOSZ 2024 node 6500 K / log g 4.0 / [M/H] 0.0."
---

## Findings

**There is no orbit in Gaia DR4's epoch astrometry. The star fits a single-star model, and orbits phased to the eclipse do no better.** The companion-mass limits hold for circular orbits but loosen considerably for eccentric ones. The 2014–15 dimming itself holds up in Gaia's own data, and its minimum went unseen for a geometric reason: ELG-64 was too close to the Sun. The star's RVS spectra and ASAS-SN neither add to nor weaken the case for an occulter. They do correct one of the page's proposed checks, and they set a first limit on the star's rotation.

### Gaia DR4 epoch astrometry: no orbit, and looser limits for eccentric orbits

- **Clean reproduction.** The 79 DataLink rows give 72 transits and 624 CCDs, exactly DR4's matched transits and good along-scan observations. A single-star refit reproduces DR4's parallax and proper motion within 0.01σ.
- **A single star fits.** It leaves 0.060 mas of extra scatter per transit, the same as AGIS's excess noise (0.059 mas). An acceleration term improves χ² by only 1.4 (2 dof) and a jerk term by a further 1.8; DR4 has no acceleration solution for this star.
- **No photocentre shift during the eclipse.** The 16 eclipse transits sit −0.024 ± 0.039 mas from a fit to the other 56 (χ² 19.0 for 16), as the page found. The DR3-window transits need 0.067 mas of extra scatter, in line with DR3's RUWE of 1.12.
- **No orbit anywhere in 30 d–40 yr.** A full Thiele–Innes search, with eccentricity and periastron free, finds its best orbit at 45 d (Δχ² = 18.4); beyond 5.5 yr the best is 5.7. On a coarser grid the data reach Δχ² = 14.5, where 100 noise-only simulations give a median of 14.1 and a 95th percentile of 21.2, so the false-alarm probability is 0.44.
- **Orbits forced to match the eclipse do no better.** An eclipse needs an edge-on orbit with conjunction at the eclipse, which I put at 2014.97–2015.13. Such orbits improve the fit by at most Δχ² = 4.05 (two extra parameters).

Those eclipse-phased fits give 3σ upper limits on a dark companion's mass (M☉; d = 2.735 kpc, M1 = 1.40):

| P (yr) | circular | e ≤ 0.4, worst orientation | e = 0.5, worst orientation | e = 0.5, eclipse at apastron (the page's case) |
|---|---|---|---|---|
| 11.1 | 0.26 | 0.80 | 1.20 | 0.53 |
| 15 | 0.45 | 2.26 | 4.06 | 2.29 |
| 20 | 0.91 | 8.88 | 19.3 | 12.6 |
| 30 | 3.62 | 117 | 309 | 234 |

- **Circular orbits agree with the page.** My circular limits are 13–25% looser than the page's (0.23, 0.40, 0.78, 2.90 M☉), because they include the 0.06 mas jitter and the range of conjunction times.
- **The page's eccentric case isn't the worst one.** It puts the eclipse at apastron. With the orientation free, e = 0.5 allows up to 1.20 M☉ at 11.1 yr, where the page has 0.46, and 4.1 M☉ at 15 yr, where it has 1.93.
- **So white dwarfs and neutron stars at 11–18 yr are only partly excluded.** That holds only for near-circular orbits or favourable orientations. At e = 0.5, 81% of orientations exclude 0.6 M☉ at 11.1 yr. At 15 yr, 64% exclude 0.6 M☉ and 81% exclude 1.4 M☉.
- **Pre-Gaia positions can't help.** At G = 15.7, UCAC4, URAT1 and 2MASS positions are uncertain by 10 mas or more, which only constrains companions far above these limits.

### The dimming belongs to ELG-64

- **Field stars on the same transits stay flat.** I took Gaia DR4 epoch photometry for ELG-64 and its 39 nearest field stars of G 14.5–17 within 2′ (38 have enough later transits for a baseline). On the five eclipse visits ELG-64 is 0.15 to 1.21 mag faint. Across the same visits the field stars have a median ΔG of −0.0004 mag, with 95% of the 190 star-visits within 0.010 mag. Only two exceed five times their own scatter. One is an intrinsic variable 64″ away (+0.35 mag on the Feb 24 visit; from −1.25 to +0.22 mag at other times). The other is a −0.03 mag blip on a very stable G = 15.5 star (scatter 0.002 mag). The page's own check of the 5.9″ neighbour agrees.
- **The fresh archive data match the page's.** ELG-64's light curve, freshly retrieved, matches the parent's frozen data bundle transit by transit (73 matched transits, largest difference below 0.0001 mag).

- **Gaia DR3 saw it too.** DR3's photometry was processed independently. It gives ELG-64 a per-CCD G scatter of 0.037 mag, above 98% of the 616 stars of the same magnitude within 15′ (their median is 0.0075 mag).
- **DR3 seems to have dropped the deep points.** DR3 averaged about 27 transits (241 CCD observations), but DR4 has 41 transits in DR3's window, 18 of them in eclipse. With every transit, the scatter would be 32% in flux. DR3's 3.4% falls between what is left when only eclipse transits shallower than 0.1 mag (1.9%) or 0.25 mag (5.4%) are kept. That pattern fits DR3 rejecting the deep transits as outliers.

### Why nobody saw the minimum: the Sun

- **The gap is set by the Sun.** ELG-64 was within 45° of the Sun from 2014-12-13 to 2015-02-21, closest at 29.6° on 2015-01-17. Gaia keeps its spin axis 45° from the Sun, so it can only observe stars 45–135° from the Sun. The page's 73.5-day "scan gap" is this exclusion window. Gaia's last eclipse transit (2014-12-13 UTC) came at 44.7°, and its first after the gap (2015-02-25 UTC) at 47.9°.
- **Ground surveys would have seen only twilight.** From the ground the star was a twilight-only target over the same weeks (within 40° of the Sun from Dec 20 to Feb 13).
- **The proposed ASAS-SN check can't be done.** ASAS-SN Sky Patrol V3 has no V-band epoch of this field between 2012-03-16 and 2015-02-12. The ASAS-SN images from 2014-12-15 to 2015-02-15 that the page suggests checking do not exist there.
- **A repeat could hide its minimum the same way.** If the period is close to a whole number of years, the deep phase lands in the Dec–Feb conjunction again. Monitoring for a repeat should cover the September–November shelf and the late-February egress, not only the minimum.

### RVS spectra in and out of eclipse (albireo)

- **The spectra are faint.** All 27 DR4 epoch spectra have a median S/N of 0.18–0.81 per pixel, and DPAC published no valid epoch velocity for any of them. Eight fall in eclipse: 2 on the shelf (ΔG 0.15), 3 in the plunge (0.73–0.77, all deblended against the 5.9″ neighbour) and 3 at depth (1.17–1.20).
- **The FoV2 spectra of this star are unusable.** The 9 out-of-eclipse FoV1 transits give a clear template detection (Δχ² = 52) at −52.5 ± 6.3 km/s. The 10 FoV2 transits, at similar formal S/N, barely detect it (best Δχ² = 6.5, at +135 km/s; 0.0 at −52.5 km/s). FoV1 and FoV2 transits come in pairs 106 minutes apart, so this is instrumental. Everything below uses FoV1.
- **A first systemic velocity and a rotation limit.** The FoV1 stack gives about −52 km/s (tentative, given the faintness) and v sin i ≲ 56 km/s (Δχ² = 4; 10.0 at 100 km/s).
- **No velocity anomaly in eclipse.** The 4 in-eclipse FoV1 transits prefer +50 km/s over −52.5 km/s by Δχ² ≈ 10. That is not a Rossiter–McLaughlin signal: with v sin i ≲ 56 km/s, a 67%-covered disc shifts the lines by at most about 32 km/s. Such far-off peaks are also common in these spectra. In 14 of the 36 pairs of out-of-eclipse FoV1 transits, a peak more than 60 km/s from the true velocity beats it by Δχ² ≥ 7 (12 by ≥ 9.9). Among pairs of two deblended transits, like the plunge pair, it happens in 6 of 10.
- **No change in line strength.** At −52.5 km/s the in-eclipse stack's Ca II/Paschen lines are 0.89 ± 0.31 times their out-of-eclipse strength (1.25 ± 0.41 against 1.40 ± 0.20). This shows no extra Ca II absorption from gas in the occulter and no dilution by another light source, though the data can only exclude changes larger than about 60%. The single deepest transit (−2.2 ± 1.4) is 1.6σ from the mean once the errors are scaled to the out-of-eclipse scatter (χ² 23.8 for 8 dof); all four in-eclipse transits then give χ² = 4.2 for 4 dof. A plain numpy fit with the same template gives the same line strengths (1.40 ± 0.25 out of eclipse, 1.25 ± 0.52 in eclipse).

### ASAS-SN Sky Patrol V3

- **ELG-64 is heavily blended.** Sky Patrol estimates that neighbours supply about 77% of the g light in its 8″ aperture. So even the 1.21-mag point of 2014 December would be a 15% drop of the aperture flux, and the 0.15–0.2-mag shelf only 3–4%.
- **V band.** The first good points after the gap (2015 Feb 20–27, on the egress) average 0.979 ± 0.025 of the median. That implies ELG-64 was 9 ± 11% fainter, consistent with Gaia's +0.07 mag on Feb 25.
- **g band, 2018.26–2026.89.** Divided by an ensemble of 11 comparison stars 15–60″ away, no 30-day bin shows a drop near the 11–15% a 2014-like deep phase would produce. The ratio's lowest value, 0.94 (2020.31), comes from a high ensemble rather than a faint ELG-64.
- **The low bins of late 2025 and late 2026.** ELG-64 itself is lowest at 2025.82 and 2026.80 (0.949, 0.954). Both catalogue neighbours that share the aperture dip just as much, and against the ensemble these bins are 0.967 and 0.968, only −0.6σ and −0.7σ of the comparison stars' scatter.
- **No help with the period.** ASAS-SN can't test a shelf-level repeat, so it doesn't extend the page's P > 11.08 yr limit.

### Literature context

- **Main-sequence hosts are not unique.** JoHantgen et al. ([2026](https://doi.org/10.33232/001c.156224)) searched ASAS-SN light curves of stars with 13 < g < 14. They list main-sequence hosts with deep, months-long dimmings, which the page's comparison set (giants, plus J1407b around a pre-main-sequence star) leaves out:
  - **ASASSN-23ht (J073234−200049):** the closest analogue. An upper-main-sequence star with a single dip of about 1.2–1.4 mag lasting about 114 days in 2023 (RUWE 1.065, 3.6 kpc). The authors class it as a single-eclipse binary candidate that could also be a dipper.
  - **ASASSN-24fw and ASASSN-21qj:** upper- and lower-main-sequence stars with dimmings of 4.1 mag over about 8 months and 2.0 mag over about 608 days, attributed to dust.
- **What does set ELG-64 apart** is its measured grey colour.
- **Absence from that catalogue proves nothing.** ELG-64 (g ≈ 16.2) is outside the 13 < g < 14 range they searched.

### Not done

- **The parent's verifier.** It reruns and reproduces its results.json exactly.
- **NEOWISE.** I did not check the 2014 October NEOWISE visit (during the shelf), and WISE blends ELG-64 with the 5.9″ neighbour.
- **ZTF after DR24.** I did not check ZTF beyond DR24. If the period is about 12 yr, a shelf would be under way in September–December 2026, and ZTF, ATLAS or Rubin forced photometry of those months can test that directly.
