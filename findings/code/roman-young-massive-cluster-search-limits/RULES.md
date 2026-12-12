# muse_ymclusters RULES — frozen 2026-12-12 (before any YMC-box count around the targets)

Young massive clusters (YMCs: blue, compact, mildly resolved star clusters,
age roughly 1-100 Myr, mass >~1e4 Msun) in the discs of the four wave-2 GC
hosts. Distinct from: muse_gc PR739 / muse_gc_outer PR853 (old/red,
point-like GCs, 2-35 kpc and 35-250 kpc; disjoint colour/morphology here);
muse_bluecompact PR845 (field-wide very-blue compact-EXTENDED sources in
1062/1084/1049, anti-dropout, point-like blue tier counted but never
promoted; no host-disc aperture, no annulus test); muse_lmcclusters (LMC).
Boundary folders only: code/muse_ymclusters/, work/muse_ymclusters/,
skydex/muse_ymclusters/. No git/PRs/submissions; read-only public queries.

## 0. Novelty scan FIRST (2026-12-12, before freezing)
Skydex index at work/skydex_index/ (commit 1c822697b, match.py as-is,
no rebuild): match.py --program 1089/1020/1049 lists no young-cluster /
YMC entry for these hosts or fields; findings.csv grep for "young massive",
"ymc", "young cluster", "star cluster" returns only an unrelated Hyades
black-hole test. Host cones (600 arcsec) return only transients, the
PR619 dwarf, movers, white-dwarf and TDE tables. No code/*ym* exists.
No duplicate found; proceed. Parent boundaries read read-only:
work/muse_gc/HANDOFF.md, work/muse_gc_outer/HANDOFF.md, their RULES.md
(distances, visit sets, coverage method, calibration loci).

## 1. Targets, distances, visit sets (identical to parent GC search)
| target | prog | ra, dec | dist Mpc (method) | M_B | DM |
| NGC 1433 | 1089 | 55.506354, -47.222014 | 9.04 (NED-D) | -19.06 | 29.78 |
| NGC 3213 | 1020 | 155.322197, 19.651721 | 21.984 (CF3-Z) | -17.73 | 31.71 |
| NGC 7145 | 1020 | 328.334196, -47.882563 | 23.60 (NED-D) | -20.04 | 31.86 |
| PGC 028923 | 1049 | 150.043203, 2.155949 | 27.79 (CF3-Z only) | -17.59 | 32.22 |
Visit/filter sets identical to parent section 1 (one set per target;
NGC1433 1089 epoch 05033 7 filters; NGC3213 1020 visit 03002 7 filters;
NGC7145 1020 visits 05017/05018/05037/05038/05057/05058/05077;
PGC028923 1049 epoch 01001 F062+F158 only).
Sample: read-only reuse of the parent pre-cut matched catalogue
work/muse_gc/sample/<target>_matched.parquet (F158 seeds in family-L
cells, 100 px inset, matched within 0.35 arcsec in every visit filter;
255561/184406/186609/103124 rows). No rebuild, no parent file edited.
Coverage positions: work/muse_gc/sample/<target>_f158pos.parquet (read-only).

## 2. Frozen selection (primary box)
Base (all must hold, fluxes aper02, AB = 31.4 - 2.5log10(nJy)):
- S/N(158) >= 8 and S/N(062) >= 5; colour error sigma(F062-F158) <= 0.35 mag
  (propagated from aper02_flux_err in both filters).
- nn_distance_158 >= 0.8 arcsec (blend guard); |sharpness_158| <= 2.0.
  Image/psf flags recorded, NOT used as cuts (OTHER_BAD_PIXEL lesson).
Blue colour (young, possibly lightly reddened; old GC box was 0.7-2.8):
- -0.6 <= F062-F158 <= 0.9.
Magnitude (M158 = mag158 - DM; YMCs M_V roughly -8.5 to -15 for
1e4-1e6 Msun at 10-100 Myr, F158 offset stated as an approximation):
- -15.0 <= M158 <= -8.5.
Resolved-compact morphology — Tier A (primary):
- 0.18 < r50_158 <= 0.45 arcsec and r50_062 <= 0.40 arcsec (both finite);
  ellipticity_158 <= 0.45 and ellipticity_062 <= 0.55 (where finite).
  Parent calibration (bright sources, GC RULES calibration note):
  point-source r50 locus p16 0.126-0.130 (F158) / 0.098-0.100 (F062),
  medians 0.13-0.16 / 0.10-0.11, so 0.18 is above the stellar locus;
  >0.45 admits mostly background galaxies / HII complexes, excluded.
Tier B (point-like blue, counted separately, never a candidate on
catalogue values alone): base+blue+mag with 0.08 <= r50_158 <= 0.18 and
ellipticity_158 <= 0.45. A Tier B source may be promoted only by the
frozen pixel rule in section 5 (resolved vs stars in its own stamp).
Separation statement (frozen): single stars sit on the r50 point locus
(<=0.18, Tier B) whatever their colour; background galaxies are
predominantly r50_158 > 0.45 and/or redder than 0.9 and/or elliptical,
and their disc-area rate is measured by the annulus/offset controls;
HII knots are blue and can be Tier-A-sized, so they are separated only
at pixel/catalogue stage (irregular/multiple, >0.45, or catalogued HII
= classified HII-knot, not a cluster; see section 5). No cut below
claims a clean Tier A/B separation at 22-28 Mpc where a 5 pc cluster
is ~0.04 arcsec intrinsically — that incompleteness is in section 6.
Secondary colours (vetting flags only, not in the primary count):
where S/N>=5 in that filter, F106-F158 in [-0.8,1.0],
F129-F158 in [-0.8,0.9], F158-F184 in [-1.0,1.0] (F064/F087 reported
where present in the sample). A survivor >2 sigma (colour error) outside any
measured secondary range fails the individual-candidate test.

## 3. Signal, controls (frozen before counts)
Signal disc: 1-20 kpc (bins 1-5, 5-10, 10-20), r<1 kpc nucleus excluded
from any pass. Buffer 20-30 kpc in neither signal nor control.
Control A (annulus): 30-60 kpc same centre, scaled by covered area
(section 4). YMCs trace discs, so the annulus samples field sky at
similar Galactic latitude/depth.
Control B (offset/shuffled positions): RNG seed 20261212; centres at
uniform azimuth, displacement 45-90 kpc from target, kept iff covered
fraction of the 1-20 kpc disc >= 0.5 and centre distance > 40 kpc
(no overlap with signal disc); max 300 tries, first 12 kept in RNG
order; >=8 required else FAILED (stated, not a pass). Counts
coverage-corrected to full disc area.
Control C (colour scramble, diagnostic only): 50 permutations (seed
20261212) of F062-F158 among base sources with r<90 kpc; Tier-A-box
count in 1-20 kpc recomputed. Diagnostic, never a pass (parent precedent).
Control D (magnitude sidebands): M158 in [-17,-15] and [-8.5,-6.5],
same colour/Tier-A morphology, disc excess vs Control A reported.
Errors: Poisson sigma^2 = N_in + N_ctrl*(A_in/A_ctrl)^2 (covered areas).

## 4. Coverage
Parent method (GC section 4): grid step 8 arcsec; a point is covered if
>=2 F158 catalogue sources (f158pos) within 20 arcsec. Covered fractions
for disc, each bin, annulus and offset discs reported; all rates scaled
by covered area; searched area stated per target.

## 5. Pass/fail, pixel classification, catalogue checks (frozen)
Population pass (a claimed YMC system, not expected a priori) requires
ALL: (i) Tier A disc excess vs Control A >= 5 sigma; (ii) bright-core
subwindow M158 in [-13,-8.5] Tier A excess >= 3 sigma vs Control A;
(iii) real disc count > offset mean + 3 sd (requires >=8 offsets).
Failure of any => census/limits outcome, no system claim.
Individual candidates: every Tier A disc survivor (and Tier B survivors
promoted by pixel, capped rule below) is pixel-checked in L3 coadd stamps
(F158 primary; F062 second filter where a stamp is fetched) and classified
cluster / star / galaxy / HII-knot / artefact by this frozen rule:
- cluster: peak within 2 px of centre, stamp moment ellipticity <=0.5,
  no second peak >30% of main within 7 px, moment radius larger than the
  stellar-locus radius expected at that magnitude (stamp neighbour stars
  where present) or catalogue r50 in Tier A, symmetric light (no tail /
  spike through centre), detected in F062 stamp at same position.
- star: light concentrated/separable as point locus in stamp moments.
- galaxy/HII-knot: extended, elliptical, irregular/multiple, or light
  rising to larger aperture than a compact profile.
- artefact: single-pixel/speck, spike, edge, or absent in second filter.
Catalogue promotion: a Tier B source becomes a candidate only if its
stamp is classified cluster by the rule above AND it passes section 2
base/blue/mag. (Pixel work is automated moments + a PNG montage viewed
by the agent for every disc Tier A survivor and every Tier B survivor
that the automated rule promotes; if Tier A disc survivors exceed 300,
automated classification stands for all and visual viewing covers all
automated passers plus the 50 brightest automated reject-adjacent cases
— this cap is frozen here, before counts, with the reason: bounded
manual viewing; automated rule applied to 100% regardless.)
Known-object checks per candidate (controlled, dated): SIMBAD Harvard
TAP cone 2 arcsec (control cone on NGC 1433 must return NGC 1433) and
NED TAP cone 2 arcsec where the NED path responds; Skydex match.py
(no rebuild) 2 arcsec. A match within 2 arcsec typed as cluster, HII,
galaxy or star = known/contaminant, not new. Failures recorded as
"not checked (reason)". No candidate is claimed with a failed/ unchecked
catalogue path presented as checked.
Latent (persistence) test: catalogue is multi-filter matched from one
visit set per target (NGC7145 filters span several visits), and pixel
stamps are L3 coadds. Per AGENTS_COMMON, multi-filter detection alone
does NOT exclude a latent. Rule: any individual candidate that would be
claimed gets the latent test (preceding-exposure saturated-star check,
code/transients2/21_latent_check.py reference) or is downgraded to
"unclaimed survivor — latent not checked". If no individual is claimed,
state that explicitly (latent n/a for a claim, not a passed test).

## 6. Injection / completeness (frozen plan, catalogue-level model)
Pixel-level injection into tiles is NOT done (stated). Catalogue-level:
20000 synthetic YMCs per target per half-light radius hl in {3,5,10} pc:
M158 uniform [-14,-8], F062-F158 uniform [-0.4,0.7]; fluxes perturbed by
empirical aper02 errors (binned median err vs flux, recomputed from the
matched sample, all radii); observed r50_F158 = sqrt(r50star^2 +
(0.5*hl_arcsec)^2) with r50star ~ N(0.13,0.015), r50_F062 likewise
N(0.103,0.012), plus measurement scatter 0.03*(10/SN) arcsec; ellipticity
drawn from the bright point-source distribution truncated <=0.45.
Recovered = Tier A box (section 2). Recovery reported vs hl and mag bin;
headline hl=5 pc. This model is stated as approximate: it measures the
colour/mag/SN/size-box transfer, not real catalogue detection of
resolved sources on galaxy light (inner-disc completeness is worse,
parent GC diagnostic caveat applies inside 2-10 kpc and is stated).

## 7. Limits and positive control (frozen)
95% limit per target (Tier A, disc): N < (max(excess,0)+1.645*sigma_cons)
 / (recovery_hl5 x coverage_disc), sigma_cons = max(Poisson, offset sd
scaled to disc area if >=8 offsets). Covered-area-only limit (no
coverage extrapolation) also reported. Tier B limits reported with a
star-contamination caveat, never as clean YMC limits.
Positive control: SIMBAD all-types cones (disc radius in degrees, TOP
200) per host before survivor inspection in 02_select (script 00),
objects typed Cl*/HII/Em* etc. listed; each such known object inside
the disc is checked against the frozen box in the matched sample
(blind recovery: catalogued-and-recovered / catalogued). Control cone
NGC1433 must return NGC 1433. If a TAP path errors, record not checked.
Sequence: 00_positive_control -> 01_calibration (loci/errors only, no
YMC counts) -> 02_select_counts -> 03_inject -> 04_pixel -> 05_catalogue
-> 06_limits_fig -> 07_make_draft + staging + offline validator.
Amendments appended below with date/reason BEFORE any count they affect.
Amendments: none at freeze time.
Clarification A1 2026-12-12 (before any YMC count; Tier B pixel scope):
Tier B disc survivors are expected to number in the hundreds-thousands
(disc blue stars). Pixel-promotion probe = the 30 brightest (lowest
mag158) Tier B disc survivors per target, pixel-checked by the same
automated rule; promotion rate reported per target. No Tier B source
outside that probe can become an individual candidate in this search.
Reason: bounded pixel work on a tier that is predominantly stars;
automated Tier A pixel classification still covers 100% of Tier A.
Amendment A2 2026-12-12 (injection formula correction, before any limit
or draft used the injection output; discovered from the first chain
log line "r158_med=34.226" for NGC1433 hl=3pc): section 6 as written
used (0.5*hl_arcsec) with hl_arcsec = hl_pc * (arcsec/kpc), i.e. a
factor 1000 too large (pc vs kpc) and a spurious factor 0.5. Corrected
model, thresholds unchanged: hl_arcsec = hl_pc * ka / 1000 (ka in
arcsec/kpc), r50_obs = sqrt(r50star^2 + hl_arcsec^2). Also report
Tier B recovery (base+blue+mag with r50_158<=0.18) from the same draws,
so the inclusive point-like tier has a stated transfer alongside the
resolved tier. No selection cut, aperture, control or pass threshold
changes; the A2 injection is rerun (+06 limits) after the running
pixel catalogue steps, which do not use the injection.
