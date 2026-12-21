# Frozen rules: periodic white dwarf candidates in two surveys

Written 2026-12-17 (local), before any variability statistic or light curve of this sample was queried. Only the
catalogue itself was downloaded, and its size counted by magnitude, to fix the brightness limit.

## Question

Which white dwarf candidates show the same photometric period in Gaia DR4 epoch photometry and in a second survey
(ZTF, or TESS where ZTF has no usable data), and have no published period?

## Sample

Gentile Fusillo et al. (2021, MNRAS 508, 3877) main catalogue: Pwd > 0.75 and G < 18.0, 22,984 stars. Gaia DR4 ids by
direct lookup of the same source id, kept when the DR4 position is within 3 arcsec (white dwarfs move fast).

## Stage 1: preselection (summary statistics only)

From `gaiadr4.vari_summary`: at least 30 selected G transits, and `std_dev_over_rms_err_mag_g_fov` in the top 15% of
the sample. The cut is a quantile so that it cannot be tuned to results.

## Stage 2: two-survey period test

Identical to the hot-subdwarf search (`hsd-binaries-v2/PREREGISTRATION.md`, which points to
`pn-binaries/PREREGISTRATION.md`), with the same code unchanged: Gaia DR4 epoch photometry and ZTF (SNAD mirror),
Lomb-Scargle search from 1/30 to 24 cycles/day (so periods from 1 hour to 30 days; faster pulsations are out of reach),
top-3 peaks, the frequency-match rule, false-alarm limits, and the shuffle test with the two-stage compute rule
(Amendment 1 of the hot-subdwarf search).

Stars with no usable ZTF data and a Gaia top peak with Baluev FAP < 1e-6 and period under 4 d go to the TESS test
(`25_tierA3_tess.py ... adaptive`), unchanged, plus the Gaia shuffle test for every passer.

## Controls

1. Blind benchmark: sample stars with a period in VSX. Recovery = my period within 1% of the VSX period, or its double
   or half.
2. Shuffled-pair null from `08_match.py` (10 shuffles) for the ZTF arm; mismatched-pair null (`h14_a3_null.py`) for
   the TESS arm. A null pass rate comparable to the real one voids that arm.
3. Per-candidate checks before any claim: Gaia DR4 neighbours within 3 arcsec, split halves, a second period method,
   day aliases. White dwarfs are faint in TESS's 21-arcsec pixels, so TESS passers with a brighter Gaia neighbour
   inside 21 arcsec are flagged.

## Novelty rule

A passing star is "no published period" only if absent, with a period, from: VSX; Gaia DR3 and DR4 variability
tables; SIMBAD variable types; the VizieR catalogues of `h15_vizier_lit.py` extended with white-dwarf variability
lists found before the check is run; Zenodo and OpenAlex by Gaia id and name; and the Skydex repository searched by
Gaia id. Variability flags without a period are recorded and credited. Stars already published are reported as
recoveries.

## What is claimed

A period shared by two surveys. Not a binary: spots on magnetic white dwarfs, reflection from a companion, eclipses
and ellipsoidal light all give one. Expected false passes are measured by the nulls and reported.

## Amendment 1 (2026-12-18, written before any variability statistic or light curve of the fainter stars was queried)

Status when written: the G < 18 search is finished and published (46 stars claimed). Nothing has been queried for
fainter stars beyond the catalogue rows downloaded at the start.

- Second batch: the same catalogue and Pwd > 0.75 cut, with 18.0 <= G < 19.0 (about 49,400 stars).
- Everything else is unchanged: the stage-1 quantile (top 15%, computed within this batch), the two-survey test, the
  TESS arm with its mismatched-pair null, the shuffle tests, the consistency flags and the per-candidate checks.
- Expected to differ: Gaia errors are larger at this brightness, and TESS is rarely useful below G = 18, so the TESS
  arm may confirm little. That would be reported as such.
- Literature check: as before. OpenAlex's free daily budget covers about 150 full-text lookups, so they are spent on
  the stars with no published period found elsewhere, Gaia id first.
