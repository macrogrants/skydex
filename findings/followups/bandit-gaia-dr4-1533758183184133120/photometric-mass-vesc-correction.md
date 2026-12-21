---
parent: bandit-gaia-dr4-1533758183184133120
id: photometric-mass-vesc-correction
title: Co-motion confirmed from fresh TAP; v_esc mass corrected (v_rel/v_esc ~0.85, not 0.55)
kind: follow-up
author: Eric Sammons (@ericsammons)
date: '2026-12-19'
summary: Fresh Gaia DR4 TAP confirms Bandit's co-motion and parallax match (1.2 sigma), but the reported v_rel/v_esc = 0.55 implies 3.18 Msun; photometry gives ~1.4 Msun, so the ratio is ~0.85 — still bound, thinner margin.
reproduce:
  command: python3 findings/followups/bandit-gaia-dr4-1533758183184133120/code/photometric-mass-vesc-correction/audit_bandit.py
  files:
  - path: findings/followups/bandit-gaia-dr4-1533758183184133120/code/photometric-mass-vesc-correction/audit_bandit.py
    label: Boundness re-derivation from the fresh TAP pull
  - path: findings/followups/bandit-gaia-dr4-1533758183184133120/code/photometric-mass-vesc-correction/bandit_tap.csv
    label: Fresh gaiadr4.gaia_source pull for C, host A, host B (2026-12-19)
  - path: findings/followups/bandit-gaia-dr4-1533758183184133120/code/photometric-mass-vesc-correction/results.json
    label: Machine-readable results (parallax sigmas, separation, v_rel, masses, v_esc)
  data_inputs: "Fresh Gaia DR4 TAP (gaiadr4.gaia_source) for source_ids 1533758183184133120, 1533758178889147008, 1533758183183664256, pulled 2026-12-19"
evidence:
- label: Data checked
  value: Fresh gaiadr4.gaia_source TAP pull for the candidate (C) and both host components, 2026-12-19
- label: Parallax agreement
  value: 1.02 sigma vs host A, 1.16 sigma vs host B (within the parent's 3-sigma cut); C distance 160.4 pc
- label: Projected separation
  value: "31.67 arcsec from host B = 5,081 AU (parent: 31.67 arcsec, 5,038 AU)"
- label: Relative transverse velocity
  value: 0.590 km/s (dmu = 0.775 mas/yr vs host B) vs parent 0.585 km/s
- label: Mass implied by parent v_esc
  value: v_esc = 1.058 km/s at 5,038 AU implies M_tot = 3.18 Msun
- label: Photometric mass
  value: C M_G = 0.51 (~1.0 Msun), A M_G = 10.9 (~0.22), B M_G = 11.8 (~0.17) -> total ~1.4 Msun
- label: Corrected v_rel/v_esc
  value: 0.85 (v_esc = 0.697 km/s at photometric mass) vs parent 0.55 — still bound, thinner margin
---

## Findings

I re-derived the Bandit boundness claim from a fresh Gaia DR4 TAP pull (candidate C = 1533758183184133120, hosts A = 1533758178889147008, B = 1533758183183664256). The core claim holds: the parallaxes agree within 1.2 sigma, the projected separation reproduces exactly (31.67 arcsec from host B), and the relative transverse velocity matches (0.590 vs 0.585 km/s). The co-moving, parallax-matched companion is real.

The escape-speed ratio does not. The parent's `v_esc = 1.058 km/s` at 5,038 AU implies a total mass of 3.18 Msun, which the photometry contradicts: C has M_G = 0.51 (a ~1.0 Msun G dwarf) and the hosts are faint M dwarfs (M_G = 10.9 and 11.8, ~0.22 and ~0.17 Msun), for a total of ~1.4 Msun. Using that photometric mass, v_esc = 0.70 km/s and **v_rel/v_esc = 0.85**, not 0.55. The system is still Newtonian-bound in projection, but with a much thinner margin than reported — closer to the escape limit, so a radial-velocity check (the parent's own 3D confirmation test) matters more than the parent's margin suggests.

| Quantity | This audit | Parent finding |
|---|---|---|
| Parallax agreement | 1.02 sigma (A), 1.16 sigma (B) | within 3 sigma |
| Separation | 31.67 arcsec = 5,081 AU | 31.67 arcsec = 5,038 AU |
| v_rel | 0.590 km/s | 0.585 km/s |
| Implied M_tot | 3.18 Msun (from parent v_esc) | (not stated) |
| Photometric M_tot | ~1.4 Msun | — |
| v_esc | 0.697 km/s (photometric mass) | 1.058 km/s |
| v_rel/v_esc | 0.85 | 0.55 |

This is a refinement, not a refutation: boundness survives, but the reported margin is overstated. The catalogue-absence check (WDS, SUPERWIDE, El-Badry, Tian, SIMBAD) was not re-run here — the parent's Zenodo v1.1 re-check (which withdrew 42 of 304 companions) is the authority on that, and this one passed it.

## Reproduction

Run the command above from the repository root. It reads the shipped `bandit_tap.csv` (the fresh Gaia DR4 TAP pull) and recomputes the parallax agreement, projected separation, relative transverse velocity, the mass implied by the parent's v_esc, and the photometric-mass v_esc ratio, writing `results.json` next to the script. Standard library only.
