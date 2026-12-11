# Pre-registration: high-multiplicity star systems (star-multiples)

Written 2026-12-11 02:20 UTC, before any candidate list was built or inspected.
Changes after this point are logged at the bottom with date and reason; nothing above the log is edited.

## Goal

Find bound star systems with 6 or more members, each member backed by its own evidence, that are new
or that add members to systems already in catalogues. A record claim needs 8 or more robust members
(the confirmed record is 7: AR Cas, nu Sco; Tokovinin 2017 arXiv:1701.01135 lists unconfirmed
candidates up to 12).

## Context checked before writing this

- Skydex `gaia-dr4-exotic-multiples` (Ricardo Pinho, 2026-12-10): a blind Gaia DR4 assembly of NSS orbits,
  Gaia eclipsing binaries, acceleration solutions and resolved companions. 18 systems with 5–8 stars;
  the best is PM J10251-3245 with 6 robust and 8 at most. It uses no TESS light curves.
  Skydex `sdss-j023012-quintuple` (same author), `j-3193`, `kpp-1497-two-inner-orbits` and
  `hd-102579-b-eclipses` are quintuples and quadruples.
- My edge: TESS light curves (independent eclipse periods per resolved member, located with pixel
  checks), Gaia DR4 `nss_resolved_pair` close bound pairs, and checks of each member that are stricter
  than counting catalogue flags.
- Systems already on Skydex count as "known". I report one only if I add a member that the Skydex
  entry does not have, and I credit the entry.

## Sample

Gaia DR4 `gaia_source` with parallax > 5 mas (d < 200 pc) and parallax_over_error > 5. The nearer
volume is where companions are resolved best and where TESS pixels (21") cover the fewest blends.

## What counts as a member

Each member needs its own evidence. Three tiers:
**robust** (counted), **candidate** (counted only in the "upper" figure), **rejected**.

### A. Resolved Gaia sources (each is one star unless B adds more)

A resolved source joins a group link (pair i–j) as robust if all of these hold:
1. Parallax: |plx_i − plx_j| < 3 σ_combined, or the implied depth difference < 2 × the projected separation.
2. Projected separation s < 50,000 AU (inside the Galactic tidal limit for ~1 Msun, conservatively).
3. Tangential velocity difference Δv_t < Δv_max = 1.5 × sqrt(G M_tot / s) + 2σ_Δv
   (El-Badry et al. 2021 style; M_tot from the photometric masses of all known members).
4. Chance alignment: R_link < 1e-3, where R_link is the expected number of field stars in the
   same local 1° field within the link's (s, Δϖ, Δμ) box, from the local density with the positions
   shuffled (El-Badry 2021 approach, done on this sample). Candidate if 1e-3 ≤ R < 1e-2.
5. Not a member of an open cluster or moving group in Hunt & Reffert (2023/2024); if it is, the group
   is rejected (a cluster is not a bound multiple).
Pairs in Gaia DR4 `nss_resolved_pair` (physical pairs < ~4") count as robust links in their own right.

### B. Unresolved members within one Gaia source (each adds to that source's count)

- NSS `Orbital` / `AstroSpectroSB1` / `SB1` / `EclipsingSpectroSB1` solution: +1 (robust if
  significance ≥ 10 for astrometric, or the RV/eclipse solution has no "spurious" flags; candidate otherwise).
- `SB2`, `AstroSpectroSB2` or `EclipsingSpectroSB2`: +1 (the source holds 2 stars; the same companion
  is never counted twice).
- `nss_multiple_orbits` with two periods: +2, robust only if the inner/outer pair passes the stability test.
- `nss_acceleration_astro` with significance ≥ 10: +1 robust only if the acceleration cannot come
  from a resolved member (predicted |a| from that member < 1/3 of the measured value). Candidate otherwise.
- TESS: an eclipse or ellipsoidal period located on this source (pixel check, see Tests) adds +1 if it is
  not the same period as an NSS orbit already counted. A second, independent eclipse period on the
  same source adds +2 (a 2+2 quadruple) only if both periods are located on it.
- RUWE > 1.4 or ipd_frac_multi_peak > 10 alone: candidate (+1 upper) only, never robust.
- Literature/catalogue members (MSC, WDS, SB9, SIMBAD) count if their evidence is an orbit, a resolved
  orbit or RV variability in a refereed source; noted per member.

### Counting

`robust_n` = number of robust stars; `upper_n` = robust_n + candidate members.
Systems are ranked by robust_n, then by upper_n, then by the minimum over links of −log10 R.

## Tests for the best systems (robust_n ≥ 6, or upper_n ≥ 7)

1. **Chance alignment** per link (above), plus a whole-system check: positions shuffled by 0.5–2° in the
   same field, 1,000 trials; how often a group with the same number of links and members appears.
2. **TESS pixel check** for every eclipse period: difference-image centroid (in/out of eclipse) per sector,
   compared with all Gaia DR4 sources within 2.5 pixels (52"); the eclipse source is the one the
   centroid offset points to within 3σ, and the eclipse depth must be possible for that source given its
   flux share (depth_obs ≤ flux fraction). If two Gaia sources cannot be told apart, the member is a candidate.
3. **Gaia spurious-solution checks**: NSS `flags`, scan-angle solution types (`*ScanAngle*`), bright
   neighbour within 5" (Δ G < 3), and the period not within 5% of known Gaia scan-law aliases
   (~ 31.7, 62.9, 189 d).
4. **Dynamical stability**: Mardling & Aarseth (2001) criterion at every level of the hierarchy,
   using photometric masses, the NSS periods for inner orbits and projected separations (× 1.26
   for the statistical semi-major axis) for outer orbits. A level failing the criterion means the
   hierarchy is rearranged or the member is dropped to candidate.
5. **Known check**: Tokovinin MSC (VizieR J/ApJS/235/6 and the latest online version), WDS, SB9,
   SIMBAD, Gaia DR4 `gbms_multiples`, Kostov/Zasche multiply-eclipsing lists, all Skydex findings.

## What gets reported

- Ledger (`~/data/astro/ledger.jsonl`, project `star-multiples`): every system with robust_n ≥ 6, or robust_n ≥ 5
  and new, at stage found → vetting → vetted. Never `submitted`.
- Nothing public (Skydex, papers, posts) without Sam's yes, which goes through the coordinator.
- Negative results are reported as plainly as positive ones.

## Expected outcome, stated in advance

- A new robust 6: plausible (the 18 Skydex systems show such systems are within reach of DR4).
- A robust 7 (equal to the record): unlikely, perhaps 5–15%.
- A robust 8 or more (a record): ~1%.
- A robust 10: well below 1%. Tokovinin's census of very wide groups gives candidates up to 12, but
  none is confirmed, and no catalogue holds a confirmed 8.

## Change log

- 2026-12-11 02:40 UTC (before any results): the MSC version of 2026-06-19 (Tokovinin's site;
  VizieR was down) lists one 8-component system, eps Cha (WDS 11596-7813, grade 5, a young-group core
  with a 135" outer pair), five 7s (V773 Tau, Castor, 65 UMa, nu Sco, AR Cas) and 29 6s. So the
  catalogued maximum is 8, not 7. Record claim threshold raised: robust_n >= 9 beats the catalogue;
  robust_n = 8 equals it. Everything else unchanged.
- 2026-12-11 04:40 UTC (after looking at a 7.5% sample of raw links, before any group or candidate was seen):
  the raw links were dominated by G ~ 20.5 sources with spurious parallaxes toward the Galactic bulge
  (median plx 26 mas at G 20.5, clustered at l ~ 0, b ~ -5). Added quality cuts to the sample: sources with
  G >= 19 need parallax_over_error > 10 and astrometric_excess_noise < 1 mas, and sources with G > 18 within
  |l| < 30 deg, |b| < 15 deg are dropped. This removes faint ultracool companions in the bulge direction only.
- 2026-12-11 05:05 UTC: the first ranked list was led by groups of 13-28 sources with G ~ 21 and parallaxes of
  50-90 mas in crowded Galactic-plane fields (correlated spurious astrometry that the local-density R cannot
  catch, because the contaminants share it). Added to the sample cuts: M_G < 17.5, no G > 19 within |b| < 10 deg,
  and a BP-RP colour required for G < 19. No real candidate had been looked at.
\n
- 2026-12-11 05:30 UTC: groups whose brightest member has G >= 13 were all on globular clusters (NGC 1851, M79,
  M62, M30, M28, NGC 6388, NGC 6752, NGC 6934): spurious parallaxes of crowded-field stars. Systems now need a
  member with G < 13. Counting fixes (bugs, not rule changes): one companion seen by several NSS solutions with
  periods within 5% (P < 200 d) or 20% (longer) counts once; Gaia's "OrbitalAlternative*" solutions count as
  candidates (they are alternatives to the main fit); resolved members count as robust only when joined to the
  brightest member by links with R < 1e-3, as section A.4 says.


- (11 Dec 2026, 07:00) Stability rule applied to counting (test 4 made automatic): two Gaia orbital
  solutions on the same source (any of SB1/SB2/Orbital/AstroSpectroSB1/multiple-orbit) count as two
  companions only if their period ratio is > 5 (Mardling-Aarseth, q~1, moderate e); closer pairs are
  one companion seen twice (found 10 such double counts among robust-5 systems, e.g. SB1 1242 d +
  Orbital 2039 d). TESS periods keep the 5%/harmonic rule because a TESS signal may come from another
  star in the aperture. WDS (GSU copy) added to the known-check while CDS is down.

- (11 Dec 2026, 08:30) Close companions without colours. The "BP-RP required for G < 19" cut (05:05) was
  meant to drop spurious faint sources, but it also drops real close companions, whose BP/RP are blended.
  New rule: a DR4 source within 5" of a member of a robust>=5 system counts as a robust resolved member,
  without BP-RP, if parallax_over_error > 10, its astrometry is not flagged unreliable, its parallax is
  within 3 sigma (combined) of the member's, and dv_t < 1.5 v_orb + 2 sigma at the projected separation
  (`starmult/close.py`). Applied to all 120 members of the 36 robust-5 systems: 18 neighbours, 1 passes
  (in group 1586352). Also new: Gaia DR4 extra tables (rvs_two_body_orbit, nss_multiplicity, RV statistics,
  variability classes) checked for all members (`starmult/extra.py`); they add no further robust companion.
