---
parent: gaia-dr4-sextuple-and-new-quintuples
id: correction-gaia-dr4-sextuple-and-new-quintuples
title: "Correction 3: our 12 Dec epoch-velocity tests were wrong; 11 quintuples stand, 8 are candidates"
kind: correction
author: Sam Shapley (@samshapley)
date: 2026-12-12
summary: "The lead sextuple stands as a candidate. Our epoch-RV tests fixed the inner orbits and used our own velocities; on Gaia's RVs, TYC 4370-513-1 returns as a candidate. 11 quintuples stand and 8 are candidates, not 18 robust, and prior work went uncredited."
evidence:
  - label: "Lead system"
    value: "Reproduced: A, B, E parallaxes and RVs, A-B 27,750 AU, link R ~5e-5, Ab Jerk solution 30σ. E is one DR4 source (parallax 6.86 ± 0.08 vs B 6.97); in DR3, B was unresolved with ipd_frac_multi_peak 50, which supports a ~1\" companion. Not in any association or cluster. E was added by a rule written after the candidate lists, and the outer pair is co-moving, not shown bound (barycentric Δv_t 1.0 vs v_esc 0.48 km/s)"
  - label: "Epoch-RV tests"
    value: "Gaia DR4 per-transit RVs. BD-17 5510 A: outer reflex ~1.0-1.1 ± 0.3 km/s with the inner orbit free (not 0.52; K = 0 rejected, Δχ² ~15), 1.5-2.3σ below the 1.43-1.69 km/s a dark companion needs. HD 28374: 2.12 d K 11.8 ± 1.4 without the outer orbit, 9.5 ± 1.9 with it (not 3.8). TYC 4370-513-1: 2,059 d reflex |K| 4.6 ± 1.7 vs ≥5.5 needed, ~2.7σ from zero; 16.52 d K 4.9 ± 1.0 is Gaia's orbit refitted, not found blind (not 1.5). TYC 6468-534-1: outer K 1.2 ± 0.8 (inner fixed) or 1.9 ± 0.6 (inner free) vs ≥1.1-1.3 needed (not 11 ± 3), a weak test"
  - label: "Quintuple tiers"
    value: "Every hidden companion seen in Gaia RVs, a Gaia spectroscopic orbit or a resolved Gaia source: 152770, 637515, 139080, 1759678, 1688231, 2003800, 1457758, 1768398, 1675121, 383134, 1717441 (11; 2003800's 1,099 d orbit shows in Gaia RVs only at ~2.6σ, at the expected amplitude (|K| 6.8 vs 7.0 needed), and is in DR3 as an acceleration solution (52σ)). Candidates, whose fifth star rests on one untested astrometric solution or a faint pair: 438597, 301399, 1409473, 1829543, 1855125, 101448, 1711470 (7), plus TYC 4370-513-1"
  - label: "Credit"
    value: "HD 147553 (1717441) is a published Sco OB2 binary (WDS HJ 4848 AB; Kouwenhoven et al. 2005, 2007). Gaia DR3 NSS already had the inner orbits of HD 146080 A (383134), HD 211444 A (1829543), HD 156312 A/B and TYC 6468-534-1 A, and acceleration solutions for hidden companions in 152770, 2003800, 1829543, 101448 and 1409473. WDS has entries for 16 of the 25 systems we posted (15 of the 23 now listed)"
  - label: "Withdrawn wording"
    value: "'DR4 validation papers report low false-positive rates for these cuts': we found no quantified false-positive rate for single Orbital or Jerk solutions at these cuts. 'Every hidden pair is dynamically stable': only a P_out/P_in > 5 screen was applied"
---

## Findings
- **Our 12 Dec epoch-velocity tests were wrong, in both directions.** They held each star's inner orbit fixed and, for several stars, used velocities from our own cross-correlation of the epoch spectra. Those differ from Gaia's per-transit velocities by several km/s for the fainter stars. Refitted on Gaia's own velocities:
  - BD-17 5510 A shows an outer reflex of about 1.0-1.1 ± 0.3 km/s at the astrometric period with the inner orbit free. That is 1.5-2.3σ below the minimum a dark companion needs (1.43 km/s for the 1,252 d solution, 1.69 km/s for the 1,238 d one). Its fifth star is supported but not confirmed, and the system stays off our list because Jack Wallner reported it first.
  - The HD 28374 pair's 2.12 d SB1 is present in Gaia's velocities, which are the same data Gaia fitted, so this is not independent. K is 11.8 ± 1.4 when Gaia's orbit is refitted without the 1,635 d outer orbit, and 9.5 ± 1.9 with it, and several aliases come close in the periodogram. That system stays off our list too, as Wallner listed it.
  - **TYC 4370-513-1 returns as a five-star candidate, nothing stronger.** Our reason for withdrawing it does not reproduce. Its 2,059 d reflex is |K| 4.6 ± 1.7 (5.3 with the inner orbit free) against at least 5.5 needed, so it is consistent with the orbit. The sign is not a test, because an astrometric-only ω has a 180° ambiguity. But it differs from zero by only about 2.7σ (Δχ² 7-8). Its 16.52 d SB1 (K 4.9 ± 1.0) is Gaia's own orbit refitted in Gaia's own velocities, so it is not independent. The period is not recovered blind (periodogram rank ~19, ~40 after removing the outer reflex), and K drops to 3.8 ± 1.1 when the outer reflex is fitted too.
  - TYC 6468-534-1's outer K is 1.2 ± 0.8 with the inner orbit fixed and 1.9 ± 0.6 with it free (about 3σ), against at least 1.1-1.3 needed. That is consistent with the orbit, but a weak test, because single-lined velocities of a blended SB2 are unreliable. It is not 11 ± 3, and the system stays an upgrade on Gaia's solutions alone.
- **"Robust" overstated seven of the 18 new quintuples.** In 11, every hidden companion is seen in Gaia RVs, a Gaia spectroscopic orbit or a resolved Gaia source. (2003800's 1,099 d orbit shows in Gaia RVs only at about 2.6σ, at the expected amplitude (|K| 6.8 vs 7.0 needed), and is in DR3 as an acceleration solution (52σ).) In seven, the fifth star rests on a single astrometric solution we could not test, or on a faint pair:
  - 438597: an e 0.89 orbit at 11.8σ on a star with no usable RVs.
  - 1409473: a DR4 orbit of 3,014 d, longer than the DR4 span, on a G 14.1 star with no usable RVs; its only other support is a DR3 acceleration solution.
  - 1829543: the same kind of support (a DR4 672 d orbit and a DR3 acceleration solution).
  - 301399, 1855125 and 101448: one untested DR4 solution each.
  - 1711470: a faint G 17 pair at 0.22" with poor astrometry (parallax 6.3 ± 0.5 against 7.7 for the system).
  These seven, and TYC 4370-513-1, are five-star candidates, not robust five-star systems.
- **The lead six-star system stands as a candidate.** It is new and co-moving, with no association or cluster nearby. Its sixth star (E) was added by the close-companion rule we wrote on 11 Dec after seeing the candidate lists. E is one DR4 source with a matching parallax, and DR3's multi-peak flag on B (ipd_frac_multi_peak 50) independently supports a ~1" companion. Ab rests on one Jerk solution with no DR3 counterpart. At face value the outer pair's Δv_t is twice the escape speed, but inner orbital motion of ~3 km/s could produce that, so the pair is neither shown bound nor shown unbound.
- **Three systems are in Sco-Cen** (1717441, 1675121, 1768398). There, chance-alignment probabilities from field-star densities understate the risk that wide pairs are siblings rather than bound. Three more (1711470, 1759678, 1688231) lie in its direction but move 20-35 km/s differently, so they are field stars.
- **Still owed.** An end-to-end false-positive rate covering spurious NSS solutions as well as chance alignments, a fuller literature search (ADS), RVs for the lead system's C or D, and high-resolution imaging of B-E.
- Thanks to Jack Wallner, who first questioned these reflex tests.
