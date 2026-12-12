# muse_orionyso RULES frozen 2026-12-12T22:32:40Z (before any Roman colour counted)
Written after step-zero inventory of metadata/availability only (01_stepzero.py,
work/muse_orionyso/stepzero.json). No master flux, colour, candidate count, or
SIMBAD cone sample had been computed or looked at when frozen (SIMBAD name tests
on two known controls and a 0.05-deg otype census only, to confirm the query path).

## Step-zero audit (frozen numbers, read-only reuse)
Program 1083 Orion mosaic 2026-10-08T07:40:06 to 18:58:48 UTC (orionvars
orion_exposures_index.csv): 2160 detector-exposures = 8 pointings x 5 filters
(F062,F106,F146,F158,F213) x 3 subexposures (_0001,_0002,_0003) x 18 detectors;
432 detector-exposures and 24 unique exposures per filter (144 per filter per
subexposure). Detector reference positions RA 82.81-84.94, Dec -6.39 to -4.37.
Program 1028 F146 imaging epoch at the Trapezium (83.81875,-5.387224):
36 L4 catalogues = 2 exposures x 18 detectors, already fetched read-only in
work/muse_orionvars/l4_1028 (2026-10-08T20:24:06 and 20:32:52 UTC per orionvars
RULES). It adds only a second F146 epoch in the core; it cannot add a colour,
so it is used only as a F146 repeat-agreement quality flag for survivors with a
1028 match, never as a colour input.
Read-only master (work/irvar/master/orion_master.parquet): 3762493 sources,
RA 82.730-85.026, Dec -6.469 to -4.283 (2.789 deg2 field per irvar HANDOFF).
Availability (n>=1 / n>=3 detections): F062 634384/37408, F106 1145267/126297,
F146 1699173/228632, F158 1486212/204816, F213 1061343/153069;
all five n>=1: 165863, all five n>=3: 32295. Master fluxes are per-filter
medians of usable psf_flux (03_master.py), errors are median psf_flux_err,
sat_<f> is the saturated-detection fraction, pflag_<f> is the max psf_flags,
ext_<f> is the mean is_extended fraction, cov_<f> is detector-exposure coverage.

## Novelty (checked before freezing)
orionvars (PR930 boundary in progress-muse.md/handoff): WITHIN-NIGHT VARIABILITY
only (same-filter repeat range, 6687 catalogue passers, 0/50 pixel-verified);
its red subset (F106-F213>=1.0) was a variability subset, never a YSO colour
census, and it reported no YSO candidate list or recovery rate. Trapezium work
(PR584/PR882; figures/orion_trapezium): Gaia multiplicity/geometry of theta1
Ori A-E, Roman saturated, no colour census. irvar (PR840): archival-vs-Roman
1.5-mag changes, one confirmed dimmer 2MASS J05345802-0537587, no colour
selection. Skydex index (work/skydex_index/findings.csv): a Cep OB3b YSO
variable (different field), the Orion dimmer, trapezium null, 1083 tracklets;
no Orion YSO colour census. Dyson IR-excess search is all-field generic, not
an Orion-field YSO census with a SIMBAD positive control. Verdict: distinct.
STOP condition: if the frozen box below merely reproduces the orionvars red
variability subset as a candidate list, no census is claimed (colours only).

## Why these colours, and the degeneracies (stated before counting)
Roman AB bands sample 0.62,1.06,1.46,1.58,2.13 um. A Class II disk adds thermal
emission longward of ~1 um: K/F213 excesses of ~0.5-2 mag over the photosphere
are typical in disk models (inner rim ~1400 K plus disk continuum), and a
Class I envelope is redder still, rising to 2.13 um. Unreddened photospheres:
A stars have F106-F213 ~0.0-0.2, K dwarfs ~0.4-0.7, late M dwarfs ~0.8-1.1.
Extinction (Cardelli-like, A_lam/A_V approx 0.86,0.38,0.22,0.18,0.11 at the
five bands) reddens by E(F106-F213)~0.27 A_V, E(F146-F213)~0.11 A_V,
E(F158-F213)~0.07 A_V, E(F062-F106)~0.48 A_V: A_V=5 alone gives
F106-F213~1.3. DEGENERACY IS THE POINT: with no band beyond 2.13 um, a
reddened field/background star, a reddened ONC member without a disk, an
M dwarf, a background elliptical/dusty galaxy, and a carbon star/AGB can all
sit in a red box. This census therefore tests whether colours ALONE can
isolate known YSOs in this field; a pass is a red-excess candidate, never a
confirmed YSO.

## Frozen sample, quality and magnitude cuts (before counting)
Base tiers from master rows only:
- Tier A (full colour): n>=3 in all five filters.
- Tier B (NIR colour, embedded allowed): n>=3 in F106,F146,F158,F213 (any F062).
Primary sample is Tier B; Tier A recovery is reported as a subset.
Per-filter quality for F106,F146,F158,F213 (and F062 in Tier A): sat_<f><0.50,
pflag_<f>==0, median-flux SNR f_<f>/e_<f>>=20. Extendedness: ext_f106<0.50 and
ext_f213<0.50 (rejects the extended tail; galaxies that survive are reported,
not assumed absent). Magnitude limits: 14.0<=AB(F213)<=23.5,
AB(F106)<=24.5, AB(F146)<=24.5 (AB=31.4-2.5log10(f_nJy)); the SNR>=20 cut
binds first at the faint end. No OTHER_BAD_PIXEL veto (orionvars/AGENTS cost
lesson); master pflag is the psf_flags maximum.

## Frozen colour box (primary) and tiers
PRIMARY red-excess box (all three required, Tier B colours):
  F106-F213 >= 1.20  AND  F146-F213 >= 0.55  AND  F158-F213 >= 0.35
(Excess beyond late-M photospheric colours in three independent long-baseline
colours; a single-band artefact cannot pass all three unless F213 itself is
corrupted, which the pixel check tests.) No F062 cut: embedded sources are
faint/reddened in F062 and reddening moves F062-F106 by a different lever arm.
STRONG tier: F106-F213>=1.80 AND F146-F213>=0.90 AND F158-F213>=0.50.
BLUER tier (reported, not candidates): primary thresholds minus 0.4/0.2/0.15.

## Controls frozen
(1) Shifted boxes: apply the primary box to colours shifted by
(-0.80,-0.40,-0.25) mag in (F106-F213,F146-F213,F158-F213) [bluer control]
and by (+0.80,+0.40,+0.25) [redder control]; same quality sample; counts
reported side by side. (2) Field locus: primary-box pass rate and density in
three strata by angular distance from ONC centre (83.81875,-5.387224):
core <0.15 deg, mid 0.15-0.60 deg, far >0.60 deg (all inside the mosaic).
Uniform field-star locus contamination predicts similar far-stratum density
scaled by area; a YSO population predicts core concentration. (3) Colour-
colour locus figure (F106-F213 vs F146-F213, primary sample, box and shifted
boxes drawn). No scrambled colours: permuting magnitudes across sources is
invalid for a locus statistic (orionvars Amendment A1 lesson).

## Positive control frozen (SIMBAD cone)
One SIMBAD TAP cone (Harvard mirror, POST, path confirmed 2026-12-12 on
2MASS J05345802-0537587 -> otype Y*O and V2455 Ori -> Or*; CDS host returned
404 and is recorded as failed, Harvard mirror is the path used):
centre (83.88,-5.37), radius 1.7 deg, all otypes, columns main_id,otype,ra,dec.
STRICT control: otype = Y*O within 1.0 deg of ONC centre AND matched to a
master source within 1.0 arcsec (denominator = matched strict YSOs).
LOOSE control (reported separately, never pooled with strict): otype in
(Y*O, Y*?, TT*, Or*) by the same 1.0-deg/1.0-arcsec rule; Or* (Orion variable)
and Y*? (uncertain) are labelled loose because they include non-YSO variables.
Recovery = strict (resp. loose) controls inside the frozen Tier-B quality +
primary box, divided by the matched denominator. Every non-recovered control
gets a reason: no Tier-B match is impossible by construction (matched), so
quality fail (which cut), magnitude fail, or colour fail (which colour).
Saturated bright YSOs (e.g. Trapezium A-E) are expected in the fail count.

## Pixel verification frozen
Survivors = Tier-B primary box. If >60, pixel-verify the top 60 by colour
excess significance (F106-F213-1.20)/sigma_colour, sigma from median e/f;
truncation stated. Forced aperture (radii as orionvars l2cut reader, copied
into own code dir) on one L2 exposure per filter F106 and F213 (the exposure
of a usable detection of that source, from orion_det read-only): aperture
F106-F213 must (a) reproduce the catalogue colour within 0.40 mag and
(b) remain >=0.90 mag, else FAIL (crowded ONC artefacts expected - orionvars
lesson: 0/50 catalogue passers reproduced at pixel level there). Nearest
master neighbour within 2 arcsec recorded per survivor as a crowding flag.
1028 F146 repeat: survivors with a 1028 match (0.3 arcsec, orionvars match
radius) get |AB_F146(1028 median)-AB_F146(1083 median)| reported; >0.5 mag
flagged, not auto-rejected (orionvars found a 10.4% spurious-pass level for
has-1028 groups, so agreement is supporting evidence only).

## Catalogue disposition frozen
Every survivor matched to the SIMBAD cone table within 1.0 arcsec (nearest;
3 arcsec nearest also recorded): Y*O/Y*?/TT* = known YSO-type (loose/strict
as above); Or* = known Orion variable; galaxy/AGB/star otypes (G*,AG*,Mira,
C*, *, etc.) = known contaminant class; no match = uncatalogued candidate.
Counts by disposition are the headline census table. Skydex index read-only:
nearest index entry within 10 arcsec recorded. TNS mirror only if a survivor
is transient-like (none expected; recorded not checked otherwise).

## Draft, staging, machine
Draft census/limits entry in skydex/muse_orionyso/ with house credit
(discoverer @pmcao, Anna Cao, Alex Cao; measured/found_by with Muse Ember 1.1
(AI agent), as in the muse_orionvars entry). Staging script must fail at
>95 files or >=4 MB (and the AGENTS_COMMON per-file limits), with a planted
bad-path dry-run proof and the offline validator on a scratch staged copy.
1 computing worker, nice -n 19 ionice -c3, thread env=1 before numpy import,
load gate <27 checked before every launch, nothing at >=32, <20 GB in own
folders. Own folders ONLY: code/muse_orionyso, work/muse_orionyso,
skydex/muse_orionyso. No git/PR/publishing/reports to any service.
Amendments: none at freeze (2026-12-12T22:32:40Z).

## Amendment A1 (2026-12-12T22:34:47Z, post-primary-run diagnostic; NO frozen cut changed)
Reason: primary recovery was 0 for every control type, so the mechanism must
be decomposed before any scoped-limit wording. Diagnostic (03b_diag.py,
labelled post-freeze): among SIMBAD controls matched to master within
1.0 arcsec, ignoring n/quality/saturation, the frozen colour box alone is met
by 156/1159 strict Y*O (33% of the 472 with all-NIR flux; median F213 AB 15.6),
24/449 Y*?, 7/856 TT* (median F106-F213 0.07), 105/1910 Or*, and 123/3214
ordinary * stars (6.3% of those with all-NIR flux). Through the frozen
Tier-B quality cuts the recovery is 0/1159, 0/449, 0/856, 0/1910 because
n_f106>=3 fails first (871 strict) and saturation next (108 strict). The
diagnostic SAMPLE for the headline remains the frozen one; the relaxed
numbers above are mechanism evidence only and are never pooled into the
headline recovery rate. Bug fix (no cut change): 03_census.py rebuilt the
survivors frame after adding SIMBAD columns, dropping them from
survivors.csv; fixed and rerun, all counts unchanged (901 primary, 896/4/1
disposition).
