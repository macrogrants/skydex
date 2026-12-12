# muse_lensedgal (wave-8) — galaxy-galaxy strong lenses by individual ellipticals: RULES frozen before inspecting lens surroundings

Frozen 2026-12-12 20:34 UTC, before any feature search around any lens in this
search was run and before any lens stamp was viewed or measured for this search.
What had been read before freezing (read-only): AGENTS_COMMON.md, progress-muse.md
(lensedqso PR740 limits line; arcs PR765; bcglens FA3128-1 PR790), README.md,
work/muse_lensedqso/{HANDOFF.md,RULES.md} and its code, work/muse_arcs/HANDOFF.md,
work/muse_bcglens/HANDOFF.md, work/lens/RULES_2026-12-11.md and the PR580 entry
head, and the Hendrik roman-wfi-lens-candidates-hendrik entry head. No lens
surroundings for 1062/1084/1049 ellipticals had been inspected for this search.
Resource caps for this agent: 1 computing worker, nice -n 19 ionice -c3,
OMP/OPENBLAS/MKL/NUMEXPR threads=1 set before numpy, start a worker only while
1-min load <27 and nothing at >=32, <20 GB per process, own folders only,
no git/PRs/publishing.

## Boundary (novelty, stated and respected)
- THIS search: blue arc / double-counterimage features at rho = 2-10 arcsec
  around individual massive red ellipticals (galaxy-galaxy strong lensing) in
  programs 1062, 1084, 1049, detected as catalogue sources distinct from the
  lens and verified at pixel level.
- NOT lensed quasars (PR740, muse_lensedqso): that search required BLUE POINT
  sources (r50<=0.20) at rho 0.5-3.0 arcsec in opposite pairs; it was blind to
  extended/blended arc features and to rho>3 arcsec. Point-like single/double
  features here are recorded but are not the claim class of this search
  (extended arc or extended counterimage required, see pixel rules).
- NOT cluster giant arcs (PR765, muse_arcs): tangential arcs at cluster scale
  (10-600 arcsec from cluster centres) around 19 known clusters. Systems here
  are centred on individual ellipticals at 2-10 arcsec.
- NOT the BCG strand FA3128-1 (PR790, muse_bcglens): a thin strand at 6.2 arcsec
  from the BCG of the background cluster SPT-CL J0330-5228 projected on Abell
  3128, judged an arc-like strand of uncertain origin with NO counterimage and
  not claimed. Lesson adopted here: a single strand/arc with no counterimage
  or second image is never claimed in this search either (recorded as
  arc-like, origin uncertain). FA3128-1 itself (52.737216,-52.470283) is
  excluded by the 10-arcsec centre cone below if it ever entered the sample
  (it is in program 1061, not searched here).
- NOT PR580 (roman-j173416p731800-lens-candidate, 263.570746,+73.300260):
  arc at 1.60 and counter-image at 0.98 arcsec, found by the earlier
  residual-segment lens search (rho 0.4-4.0 arcsec) in 1062/1084/1049.
  Excluded: any system with lens centre within 10 arcsec of that position.
- NOT Hendrik roman-wfi-lens-candidates-hendrik: 1062_A ring at r~1.2 arcsec
  (58.92575,-48.95660) is inside this search inner radius; any system with
  lens centre within 10 arcsec of that position is excluded. 1020_A is in
  program 1020, not searched here.
- Known catalogued lenses (lenscat / COWLS / Faure08 lists in work/lens/known/,
  read read-only) are positive controls, never new claims: any system whose
  lens centre is within 5 arcsec of a known-lens entry is flagged KNOWN.

## Fields, catalogues, colours (inherited calibrations, reused read-only)
- Programs 1062 (EDFS/HLTDS), 1084 (PFAC deep), 1049 (COSMOS). Master
  catalogues: work/highz/master/<prog>_*.parquet (1062, 1084) and
  work/muse_lensedqso/master1049_*.parquet (1049), linked/deduped exactly as
  muse_lensedqso 02_samples.py (0.5 arcsec dedup keeping highest snmax_f158).
- Magnitudes AB = 31.4 - 2.5 log10(flux_nJy); aper02 (f2/e2, r=0.2 arcsec) for
  colours and feature fluxes; aper04 (f4) F158 for lens magnitude.
- Primary blue filter B and colour C = B-F158 (f2): 1062/1049 B=F062;
  1084 B=F106, falling back to F129 where F106 S/N<5 (same rule as PR740).
  Colour error from f2/e2 propagation.

## Frozen lens sample (individual ellipticals)
Same cuts as PR740 lens sample (so the sample is inherited, not tuned here):
F158 aper04 mag in [17.0,21.0]; F158 f2 S/N>=20; B f2 S/N>=5;
C >= 1.5 (F062 fields) / >=0.8 (1084 F106) / >=0.4 (1084 F129 fallback);
r50_f158 >= 0.22 arcsec. Lens-mass proxy for ranking (not a mass claim):
massproxy = (21.0 - mag158_f4) + max(0, C - redcut), descending.
Blue-galaxy control ellipticals: same mag/S/N/r50 cuts, C at least
0.8 mag (F062) / 0.5 mag (1084) below the red cut (PR740 bluegal sample),
ranked by (21.0 - mag158_f4) descending. Controls are the matched-magnitude
comparison population; each control system is pixel-inspected identically.

## Frozen feature pool (catalogue sources distinct from the lens)
A source is a feature candidate iff: F158 f2 S/N>=8; B f2 S/N>=5;
F158 f2 mag in [19.0,26.0]; absolute blue C <= 1.00 (F062) / 0.45 (F106) /
0.30 (F129); not itself in the lens sample; centre-to-lens rho in
[2.0,10.0] arcsec. Morphology recorded per feature: point-like
(r50_f158<=0.20) vs extended (r50_f158>0.22; between = compact-intermediate,
recorded, counts as extended only if r50>0.22 in F158 or B).
Blue-vs-lens contrast (per lens): feature C <= lens C - Delta, with
Delta = 0.8 (F062) / 0.5 (F106) / 0.4 (F129) mag. For bluegal controls the
contrast test is replaced by feature C <= control-galaxy C (identical
geometry otherwise), as in PR740.

## Frozen catalogue finder (Tier A = sent to pixel inspection)
For each lens, features in the annulus passing contrast form a system.
- DOUBLE (Tier D): >=2 features with a pair satisfying: angle at lens
  >=120 deg; rho ratio (outer/inner) <=4; image-image colour identity
  |C1-C2| <= max(tol0, 2.5 sigma_diff), tol0 = 0.35 (F062) / 0.25 (F106) /
  0.20 (F129); F158 f2 flux ratio <=10; lens projection fraction along the
  pair segment in [0.15,0.85]; perpendicular distance from lens centre to
  the pair line <= 0.30 + 0.10*sep arcsec.
- SINGLE-EXTENDED (Tier A1): exactly the passing features include >=1
  extended feature (r50>0.22 in F158 or B) and no double pair. Point-like
  singles only are counted/logged, NOT sent to pixel inspection and never
  claimed here (PR740 territory).
- Pixel-inspection cap (stated in advance): at most 48 real systems and at
  most 48 bluegal-control systems, priority Tier D before Tier A1, within
  tier by massproxy descending then by min(feature sn158f2) descending then
  RA ascending. If Tier A counts exceed the cap the truncation is reported
  and any claim is limited to the inspected subset. The catalogue finder
  itself is run on the FULL lens sample (no cap) for the population counts.
- Controls at catalogue level (same finder, reported next to real):
  (a) shifted lens positions (+60,+60) and (-60,-30) arcsec, original lens
  colour kept for contrast; (b) bluegal control ellipticals (pixel-inspected
  identically, cap above); (c) colour-shuffled feature pool x3 seeds
  (colours permuted within filter-B group, positions/fluxes unchanged).

## Pixel inspection (decisive; L3 coadds, multi-filter)
For each inspected system fetch L3 sky-cell coadds of its cell in B (primary
blue filter of the lens) and F158, grouped by (program,cell,filter) so each
cell/filter is fetched once. Measurements per feature and per lens, identical
for real and control: aperture flux r=0.30 arcsec (6 px) minus local annulus
(0.55-0.9 arcsec median) background, in each filter -> pixel colour and S/N;
second moments in an 11x11 px box (extended: 21x21) -> major/minor axes and
PA; tangential deviation tau = angle between major axis and the tangent at
the feature position angle about the lens (0 deg = tangential); centroid
offset from catalogue position; sharpness = number of connected pixels above
50% of (peak-background) (single-pixel spikes fail); antipode aperture (for
singles: aperture at the point opposite the lens at the same rho) flux in B
and F158. Classification per feature (one label): arc-candidate (extended,
tangential tau<=35 deg and major/minor>=1.5, or part of a Tier D double),
tidal/spiral-arm (extended, pointing to a neighbour galaxy or radial rather
than tangential, or centred on a separate galaxy core), neighbour (separate
catalogued galaxy centred at the feature), artefact (fails sharpness or
seen in only one filter at <3 sigma or centroid offset >0.5 arcsec).
System CLAIM criteria (all required for a candidate claim):
 (1) Tier D double at catalogue level, still a double at pixel level:
     both features pixel-detected at S/N>=5 in >=2 filters at catalogue
     positions within 0.5 arcsec;
 (2) pixel colours: each feature bluer than the lens pixel colour by
     >=0.5 mag (F062 fields; >=0.4 mag for the 1084 colour) and the two
     features agree within 0.5 mag;
 (3) morphology: at least one feature extended+tangential (tau<=35 deg,
     major/minor>=1.5) OR both features compact but each >=3 connected px
     at half peak and neither is the core of a separate extended galaxy
     (no red extended source centred within 0.5 arcsec in F158 pixel
     moments with lens-like colour);
 (4) geometry stated: rho1, rho2, angle at lens, sep, flux ratio from
     pixel positions, all inside the frozen catalogue ranges;
 (5) known-object checks show no catalogued lens/galaxy explaining the
     features, and the system is not KNOWN/excluded above.
A Tier A1 single, however arc-like, is NEVER claimed (FA3128-1 lesson):
recorded as arc-like feature, no counterimage - uncertain origin.
Systems failing any of (1)-(5) are REJECTED with the failed item recorded.
Latent/persistence: detections rest on L3 coadds of many visits, not a
single date/visit, so the single-date latent test is inapplicable to the
catalogue detection; per-system ndet/ncov in F158 and B are recorded and
any feature resting on ncov=1 in both filters is flagged and not claimed.

## Positive control and injections (frozen plan)
- Known-lens check: for known lenses in work/lens/known/ (1049 graded list
  with thE/rarc; lenscat in all fields) whose lens centre is in the frozen
  lens sample (within 2 arcsec), report whether a Tier D/A1 system is found
  around them. PR580 and 1062_A are checked separately as known systems with
  rho<2 arcsec (outside the frozen annulus by design): reported as the
  inner-radius blind spot, not as failures of the 2-10 arcsec finder.
  DESJ0352-4928 (ring r~4.5 arcsec, 1062 field, from the Hendrik entry) is
  checked by name/position the same way.
- If no catalogued known lens with rho in [2,10] arcsec is recovered, that
  is stated plainly and sensitivity rests on injections: synthetic tangential
  arc + counterimage (elongated Gaussians, blue colours as measured fluxes in
  B and F158) injected into real fetched L3 stamps of inspected control
  systems, at rho = 3 and 6 arcsec, total F158 mags 22.0/23.5/25.0, recovered
  with the identical pixel aperture/moments code. Recovery fraction per
  (rho,mag) is the stated sensitivity; no deeper completeness is claimed.

## Known-object checks
Skydex index cone (match.py) at lens centre and each feature (10 arcsec);
SIMBAD and NED cones at lens centre (10 arcsec) with canary controls
(must-return, else NOT CHECKED with reason); lenscat/COWLS/Faure csv
cross-match within 5 arcsec (local files, read-only). Query date recorded.

## Draft rule
Draft in skydex/muse_lensedgal/ only if a system passes (1)-(5), with the
wave-8 house credit: Muse Ember 1.1-only attribution (generator writes
found_by/measured_by crediting Muse Ember 1.1 (AI agents) only), labelled
candidate, no lens model/redshift/Einstein radius claimed. Otherwise a
scoped limits entry: samples, frozen cuts and date, real-vs-control
Tier D/A1 counts, pixel verdicts per inspected system, positive-control
outcome, injection recovery, explicit blind spots (rho<2 arcsec,
catalogue-blended features not in the pool, pixel cap). Staging must enforce
<=95 files and <4 MB total, <500 KB per file, <150 KB per image, with a proven
planted-bad-file leftover-path test (grep-before-sed, explicit if-exit),
scratch dry-run, offline validator.

## Amendments
- (none at freezing, 2026-12-12 20:34 UTC). Any later change is appended here
  dated, with what had already been seen and why.
- 2026-12-12 20:45 UTC (implementation amendment, no rule change): first pixel
  run crashed on an all-NaN patch in the sharpness helper (feature in an
  uncovered cell region) before any verdict was written (6 partial cutouts
  kept, overwritten on rerun). Guard added (all-NaN patch -> sharpness 0).
  No cut, cap, or pass criterion changed; nothing had been unblinded.
- 2026-12-12 21:05 UTC (implementation amendment A3, no criterion change): the
  first-visit coadd chosen per (cell,filter) does not cover 12 of 96 inspected
  systems (all-NaN patches; mosaic visits are offset). Those systems were
  recorded REJECTED-for-no-data, not measured. Fix: fetch candidate visit files
  in order until the 21x21 patch at a group lens is >50% finite, and rerun the
  identical measurement/verdict code for those 12 systems only (PIXEL_ONLY),
  merging the rows. No threshold changed; the 12 systems had no measurements
  to unblind. DESJ0352-4928 pixel positive control uses the same fix.
- 2026-12-12 21:20 UTC (adjudication amendment A4, recorded before final verdicts):
  22 real Tier D systems pass the coded pixel criteria (1)-(3) before known checks;
  0 of 48 bluegal controls do (structural: criterion (2) is lens-relative blueness,
  which blue control lenses cannot supply; disclosed in the entry). Each pre-known
  passer was then adjudicated under RULES (3)/(5) as written: separate-extended-galaxy
  test from catalogue r50 and SIMBAD galaxies centred <1 arcsec on a feature, plus
  tangential-extended morphology from the pixel moments. 20 of 22 have no
  tangential-extended feature; the other 2 have exactly one marginal feature
  (maj/min 1.53) with a round/extended or artefact counter-feature. No system is
  promoted to a claim; reasons per system are in final_decisions.csv (script
  10_final_decisions.py). Catalogue Tier D rates equal shifted controls in all
  fields, so promoted compact-double subsets would be chance neighbour pairs.
