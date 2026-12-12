---
parent: roman-commissioning-gravitational-arc-search-limits
id: fa3128-1-bcg-strand-assessment
title: 'FA3128-1 assessed: one thin blue strand at 6.2 arcsec from the SPT-CL J0330-5228 BCG, of uncertain origin; no counterimage'
kind: follow-up
author: '@pmcao, Anna Cao, Alex Cao'
date: '2026-12-12'
summary: 'FA3128-1 remeasured in five Roman filters: one thin blue strand at 6.2 arcsec from the SPT-CL J0330-5228 BCG, no counterimage; arc-like strand of uncertain origin, not a claimed lens.'
---

## Parent and scope

This note follows up feature FA3128-1 in the parent entry
`roman-commissioning-gravitational-arc-search-limits` (PR 765), which
rejected the feature as an Abell 3128 cluster arc because its strands
wrap a bright galaxy identified there as the BCG of the background
cluster SPT-CL J0330-5228 (z~0.44) projected near the Abell 3128 centre,
and referred it as a possible BCG-scale lens. This assessment measures
that single feature only. It is distinct from the PR 580 lens at
(263.57, +73.30), which is not re-claimed. Rules (criteria L1-L6) were
written and dated before any new measurement in this folder, with five
dated amendments recorded in the attached rules file; the feature had
already been seen by the parent search (disclosed there and in the rules).

## Cluster and BCG identification (catalogue rows, verbatim)

SIMBAD (Harvard TAP, queried 2026-12-12; name controls returned):
"NAME CMB2024 SPT-CL J0330-5228 BCG", otype rG, rvz_redshift 0.43969, at
RA 52.737216, Dec -52.470283. "ACT-CL J0330.9-5228", otype ClG, rvz 0.4400,
at (52.7347, -52.4720). NED TAP cones (the NED name-LIKE queries failed
with an HTTP 202 VOTable error and are recorded as not checked by name;
the 600 arcsec control cone returned 1000 rows including this cluster):
"SPT-CL J0330-5228", prefphytype GClstr, z 0.43420 +- 0.008745 at
(52.7287, -52.4698), and "PSZ-SN3 J0331-5227" (GClstr, z 0.43908) 39 arcsec
away. The SPT, ACT and PSZ names are centroid/redshift variants of one
background cluster (positions within ~19 arcsec, redshifts consistent
within the NED uncertainty); no distinct second background cluster is
indicated. Foreground Abell 3128 members (z~0.057-0.059) are also present
in the same cones. No Roman sample2 catalogue source lies within
3 arcsec of the SIMBAD BCG position (nearest 3.7 arcsec); the L4 F062
catalogue has an extended segment (label 1) 0.2 arcsec from it
(kron_mag 17.72), so the nucleus position used here is the SIMBAD BCG
position itself.

## Strand measurements (all five covering filters)

Sky cell 054m53x63y40 (program 1061) plus its three neighbours were
range-read for F062, F106, F146, F158 and F213 (the BCG lies at a
four-cell corner) and pooled in sky-offset space. Polar median profiles
(5-degree PA sectors, 0.11 arcsec radial bins, per-sector background at
25-35 arcsec) about the BCG position give one clean ridge in every
filter: PA 178-292 degrees (to 298 in F062), median radius 6.10-6.24
arcsec across filters (spread 0.14 arcsec), arc length about 12.3 arcsec,
per-PA radial FWHM median 0.29-0.40 arcsec, peak excess surface
brightness mu ~22.3-23.1 mag/arcsec^2. A circle fit in F158 gives centre
offset 0.77 arcsec from the BCG (fitted radius 5.90 arcsec; jackknife
centre uncertainty +-1.9 arcsec, consistent with zero); median deviation
from tangential about the BCG is 14.5 degrees. The F062 free fit is
marginal (offset 2.5 arcsec) and is reported in the bundle. Aperture
photometry on the ridge (0.6 arcsec apertures, 1.2-2.0 arcsec annulus)
gives strand colour F062-F158 = 0.82 (per-aperture range 0.29-0.90)
against 2.08 for the BCG nucleus measured identically; F106-F158 is
0.29 (strand) vs 0.64 (BCG). The strand is present at the same sky
position in multi-exposure coadds (18-36 pointings per visit) in five
filters from four cells, so the single-date latent-image test is not
applicable.

![Five-filter mosaics](assets/fa3128-1-bcg-strand-assessment/five_filters.webp)

![F158 polar profile](assets/fa3128-1-bcg-strand-assessment/polar_f158.webp)

## Counterimage, second strand, alternatives

No counterimage: antipodal apertures at the strand radii sum to
<=0 nJy in every filter (F158: -1739+-269 nJy vs strand 73153+-367 nJy;
per-aperture counter fluxes <~3 per cent of strand fluxes). The searched
sector was PA within +-90 degrees of antipodal at r within +-30 per cent
of the strand radius, with 5-sigma surface-brightness limits
mu = 22.3-24.4 mag/arcsec^2 depending on filter. The bright knot east of
the BCG (PA 92.5 deg, r 5.3 arcsec) is a catalogue galaxy (m158 19.74)
whose colour F062-F158 = 1.84 is BCG-like, not strand-like. No second
concentric strand is detected: the inner knot at PA 212-222 deg,
r 3.7 arcsec, is the core region of the spectroscopic cluster galaxy
SMH J033056.6-522816.3 (SIMBAD G, rvz 0.43696), whose centre lies
0.73 arcsec from the ridge polyline inside the arc; the outer peaks at
r 11-12 arcsec are the unrelated m158=19.12 galaxy. A tidal contribution
involving SMH or the BCG environment therefore cannot be excluded,
although the ridge radius is not constant about SMH. The strand coincides
with previously catalogued DES lens-candidate entries: SIMBAD
"[DBL2017] DES J0330-5228 (1)" (LI?, rvz 0.44), "[NBL2016] DES J0330-5228 A"
(LeG, rvz 1.4541), "[DBL2017] DES J0330-5228 (2)" (LI?, 0.83) and "(3)"
(LI?, 0.50), with NED equivalents typed G_Lens; per-knot redshifts
conflict, so no source redshift is claimed. Four control centres in the
same cells give longest contiguous ridge-window runs of 15-70 degrees,
vs 114 degrees for the strand.

## Verdict

Against the frozen criteria: present in >=2 filters (pass, all five);
concentric and tangential about the BCG within uncertainties (pass in
F158/F106/F146, marginal in F213/F062); detached (pass); companion
explanation excluded (partial fail: SMH, above); counterimage or second
concentric strand (fail: neither present); not shell-like by colour
(pass: 1.27 mag bluer than the BCG in F062-F158). The feature is therefore
recorded as an arc-like strand of uncertain origin coinciding with a
previously catalogued DES lens-candidate system, not as a claimed lens.
The Skydex index (commit aa978173) has no primary finding within
30 arcsec (one table-row match at 14.5 arcsec and a text mention in the
cluster-limits entry). Attached code and tables rebuild every number.
