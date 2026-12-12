# Selection rules for the Trapezium quadruple search (fixed before any quartet search was run)

Written 2026-12-11T22:30Z. At this time: the release page, the release TIFF and its AVM header had been read; the Gaia
DR3 download for the footprint had been submitted but not yet read; no quartet enumeration, no kinematic test and no
catalogue cross-match of any system had been run. (Three rows of WDS near 10h37m -58d37m were seen in a connectivity test
of a VizieR mirror; they were not used to set any rule.) Any later change is listed under "Amendments" at the end with
its time, reason, and whether it was made after seeing results.

The task's cuts are applied as written. This file fixes the free choices.

## 0. Adopted constants
- Carina distance d = 2350 pc (task). K = 4.74047 km/s per (mas/yr * kpc).
- Internal velocity floor sigma_v,int = 2.0 km/s -> sigma_mu,int = 2.0 / (4.74047 d_kpc) mas/yr (0.1795 mas/yr at 2.35 kpc).
- A quartet is "Carina-consistent in parallax" if its inverse-variance weighted mean Gaia parallax (formal errors, no
  zero-point correction) lies in 0.35-0.50 mas (2.0-2.86 kpc). For such quartets d = 2350 pc is adopted for all physical
  scales and for the floor. For every other quartet d = 1/mean parallax.
- Gaia positions are epoch 2016.0. Separations and shapes use Gaia DR3 positions at 2016.0 on the tangent plane at the
  quartet centroid. Pixel coordinates in the Roman release image use positions propagated to 2026.81 (2026-10-23).

## 1. Star samples
- S0: every Gaia DR3 source in the release-image footprint padded by 2000 px (220").
- S1: S0 with a 5- or 6-parameter solution (astrometric_params_solved = 31 or 95).
- S2 (eligible as quartet members): S1 with parallax_over_error >= 5 ("standard"), or with G > 16.5 and
  3.5 <= parallax_over_error < 5 ("relaxed").
- No RUWE cut and no magnitude cut. RUWE is recorded and RUWE >= 1.4 is flagged per star.

## 2. Quartet enumeration and geometric cuts (in cut-flow order)
- G0: every 4-subset of S2 whose six pairwise separations are all <= 15" (cliques of the 15" neighbour graph).
- G1: d_1 >= 0.7".
- G2: geometry tier. Tier P: d_6/d_1 <= 3.0. Tier S: 3.0 < d_6/d_1 <= 4.0 and d_2/d_1 < 2.0 (the task's "no hierarchical
  tight inner binary" read as: the closest pair is not more than twice as tight as the next pair). Anything else fails.
- G3: physical size. Carina-consistent quartets: d_6 <= 15" (already true). Others: d_6 * d <= 30,000 AU with d = 1/mean parallax.
- Descriptive only (never cuts): convex-hull topology (triangle + 1 interior star, or convex quadrilateral) and the
  Procrustes RMS residual (translation, scale, rotation, reflection and labelling all optimised) against the centred
  equilateral triangle {(1,0), (-1/2, +sqrt3/2), (-1/2, -sqrt3/2), (0,0)}, with the template normalised to unit RMS radius
  and the residual quoted as sqrt(mean squared point distance) in those units (0 = identical shape).

## 3. Kinematic consistency (K1)
- For each star x_i = (parallax, pmra, pmdec) with covariance C_i built from the Gaia formal errors and the three
  correlation coefficients (parallax_pmra, parallax_pmdec, pmra_pmdec), plus diag(0, sigma_mu,int^2, sigma_mu,int^2).
- m = generalised-least-squares mean of the four; chi2 = sum_i (x_i - m)^T C_i^-1 (x_i - m), 9 degrees of freedom.
- Pass: p(chi2, 9) >= 0.01, i.e. chi2 <= 21.666.
- Relaxed tier (K1R): a quartet with one or more "relaxed" stars additionally must be Carina-consistent in parallax and have
  proper-motion-only chi2 (6 dof, same floor) with p >= 0.20 (chi2_pm <= 8.558). Such quartets are labelled tier "R".
- Gaia formal errors are used as given (no inflation). Nothing here can show a system is bound; passing means
  "consistent with common distance and motion within the stated errors".

## 4. Isolation (I1) and Poisson false-alarm (F1)
- Centroid = unweighted mean position; R_4 = largest distance of a member from the centroid.
- A non-member star j is "co-moving with the quartet" if (x_j - m)^T (C_j + C_m + diag(0, s^2, s^2))^-1 (x_j - m) <= 11.345
  (p >= 0.01, 3 dof), with C_j from Gaia, C_m the covariance of the quartet mean and s = sigma_mu,int.
- Magnitude window: G_j <= G(faintest member) + 1.5 (no bright limit).
- I1 (primary, strict): candidates for co-moving neighbours are ALL S1 stars. Require zero co-moving neighbours with
  centroid distance <= 2.5 R_4. A faint star with loose astrometry that cannot be excluded counts against the quartet.
- I1b (pre-registered variant, reported alongside, never used to fill the ranked table): the same test with candidate
  neighbours restricted to S2 stars (astrometry of the same quality as the members).
- Recorded, not cut: number of Gaia sources WITHOUT 5/6-parameter astrometry in the magnitude window within 2.5 R_4
  (untestable neighbours), and the total number of Gaia sources of any kind within 2.5 R_4.
- F1: N_ann = number of co-moving stars (same definition, same window, same candidate set as the isolation variant in
  use) with centroid distance in [3 R_4, 12 R_4]; Sigma_kin = (N_ann + 1) / (135 pi R_4^2) (the +1 keeps the estimate
  from being zero); lambda = Sigma_kin pi R_4^2 = (N_ann + 1)/135.
  P_false = P(N >= 3 | lambda) = 1 - exp(-lambda)(1 + lambda + lambda^2/2): the chance that a member has three or more
  unrelated co-moving stars inside the quartet circle. Require P_false < 1e-3. P(N >= 4 | lambda) is also tabulated.
- The per-quartet Poisson number ignores the number of places searched. The field-wide false-alarm rate is measured with
  the controls in section 6 and both are reported.

## 5. Footprint (FP)
- All four stars, at epoch 2026.81, must map through the refined image WCS to 50 <= x <= 45680-51 and 50 <= y <= 28406-51
  (0-based array pixels, y from the top), and the centroid must fall on image pixels that are not blank mosaic border.
- For the cut flow FP is applied first (quartets wholly inside the image), so that real and control counts refer to the same area.

## 6. Controls and injections (each with fixed seeds, identical code path)
- C1 global shuffle: the astrometric record (parallax, proper motions, their errors and correlations, parallax_over_error,
  ruwe, solution type) is permuted among S1 stars within 0.25-mag bins of G over the whole field; positions and
  photometry stay. 20 realisations.
- C2 local shuffle: the same permutation restricted to 5' x 5' cells and 0.5-mag bins of G. 20 realisations.
- C3 position scramble: every S0 star is displaced by a random vector, direction uniform, length uniform in area between
  20" and 60"; astrometry and photometry stay with the star. 20 realisations.
- For each control: number of quartets surviving each cut, mean and standard deviation over realisations, and the
  fraction of realisations with at least as many final survivors as the real data.
- Injection: 1000 synthetic quartets of tier-P shape (d_6 uniform in 3"-15"), G of the four within 1.5 mag of each other
  with the brightest uniform in 11-17.5, true parallax 1/2.35 mas, true proper motion = median of Carina-consistent
  S2 stars plus a 1.0 km/s per-axis internal dispersion, Gaia errors and correlations copied from a real S1 star within
  0.1 mag, observed values drawn from that covariance. Placed at random positions inside the footprint, in batches with
  injected quartets at least 5' apart. Recovery fraction is reported per cut and against the G of the faintest member.
  Gaia's own losses for close pairs (< ~2") and in nebulosity are NOT simulated; the efficiency is an upper bound.

## 7. Ranking (both tracks)
- Only quartets passing FP, G1-G3, K1 (and K1R where it applies), I1 and F1 are ranked.
- Order: tier P standard, then tier P relaxed (R), then tier S standard, then tier S relaxed; within a class by
  floor(log10 P_false) ascending; ties broken by topology (triangle + interior star first) and then by smaller Procrustes RMS.
- Surviving quartets that share one or more stars are one group: the best-ranked is listed, the others are noted under it.
- Fewer than five are listed if fewer than five pass. Near misses are listed separately with the criterion each fails.
- Priority-2 fallback (survey footprints) is considered only if Priority 1 gives fewer than 3 in a track, and anything
  from it is labelled as a planned-survey-footprint object with no Roman image.

## 8. Track 1 (catalogued systems)
- Catalogued systems are taken from: WDS (rows grouped by WDS designation), Tokovinin MSC, the Salukvadze Trapezium
  catalogue, Abt & Corbally (2000), and SIMBAD objects of type '**' (double or multiple star), restricted to systems
  whose primary lies inside the image footprint (FP rule on the primary).
- A catalogued system counts as a catalogued quadruple only if the catalogue lists exactly four distinct components for
  it. Systems with more or fewer components are listed separately and are not ranked.
- Component positions are rebuilt from the catalogue (primary position plus the most recent position angle and separation
  of each pair) and each is matched to the nearest S0 Gaia source within 1.5", the Gaia position being propagated to the
  catalogue's last-observation epoch; the match distance is reported. A component with no match, or two components
  matched to one source, makes the system "not testable with Gaia DR3".
- "Confirmed" means: the four matched sources pass G1-G3, K1, I1 and F1 exactly as in Track 2 (with members required to be
  in S2). Failures are listed with the first criterion failed and all criteria failed.

## 9. Novelty audit (Track 2 survivors)
- Radii: 30" around the centroid and 3" around each star. Catalogues: WDS, MSC, Salukvadze, Abt & Corbally, El-Badry et al.
  (2021), SIMBAD (all objects), and Carina/Gum 31 membership and YSO catalogues found by searching VizieR.
- A WDS/SIMBAD/MSC entry that links two or more of the four stars is reported whatever its type. A star being a known
  member or YSO is reported but is not a prior quadruple entry. A catalogue that could not be queried is "not checked".

## Amendments
(none at the time of writing)

### Event log (not rule changes)
- 2026-12-11T22:52Z: a dry run of the complete pipeline (real data plus one realisation of each control) was made on the
  26 of 42 Gaia tiles downloaded so far, using the AVM WCS and an empty coverage mask, to test the code and its speed.
  Its cut-flow numbers were seen (0 final survivors in that partial real sample); no individual quartet was inspected and
  no rule was changed as a result.

## Amendments
1. 2026-12-11T23:00Z. Number of control realisations raised from 20 to 200 per control (C1, C2, C3). Reason: one search
   takes about 2 s, so the Monte Carlo error on the control means can be made small at no cost. Made after the dry run and
   after the real cut flow was seen (0 final survivors). It changes no cut and no threshold.
2. 2026-12-11T23:22Z. Second field added. The same Track 2 search, with every cut and threshold unchanged, is also run
   on the calibrated (L2) images of Roman program 1083 around the Orion Nebula (visit prefix r0108303, 2160
   detector-exposures, 2026-10-08), because the Carina search returned no survivor and the task's Priority 1 includes
   other public Roman WFI fields. Field-specific definitions, fixed here before the Orion search is run:
   - Footprint: a star is "in the image" if it lies inside at least one detector polygon (wcsinfo.s_region) of those
     exposures and at least 5.5" (50 px) from every edge of that polygon; the quartet centroid must satisfy the same.
     There is no release raster, so the blank-block test of the Carina image does not apply.
   - Gaia sample: bounding box of the detector polygons padded by 4'.
   - G0 stays "all six separations <= 15"" (so at about 400 pc the search covers d_6 <= about 6,000 AU; it does not
     use the 30,000 AU allowance, which would make the clique enumeration in the cluster core intractable). G3 as
     written: d_6 * d <= 30,000 AU with d = 1/mean parallax (no quartet is "Carina-consistent" there).
   - K1R (relaxed parallax for G > 16.5) is not used in this field: it was defined for Carina-consistent quartets.
   - Controls C1, C2, C3 with 200 realisations each, and 1000 injections at the distance 1/(median parallax of S2
     stars with 2.2 < parallax < 2.9 mas), 1 km/s per axis internal dispersion, as in Carina.
   Made after seeing the Carina results and after the Track 1 test of theta1 Ori (WDS 05353-0523), before any blind
   search of the Orion field.
3. 2026-12-11T23:10Z (Track 1, recorded with amendment 2). For catalogued systems with more than four components the
   4-subsets of the top-level components are tested for information only. Two details were fixed after the first run
   of that test on the other-field systems (the first run listed 14,950 subsets for theta1 Ori, many of them
   duplicates): (a) a Gaia source is assigned to only one top-level component (the one with the smallest match
   separation), and (b) the deliverable table lists the classical A,B,C,D subset, every passing subset, and counts for
   the rest. Neither changes a test threshold; (a) removed one duplicate "pass" ({A,C,E,Na} = {A,B,C,E} with B's Gaia
   source counted for Na).

## Event log (continued)
- 2026-12-11T22:57Z-23:05Z. Gaia download finished (38 tiles, 226,251 sources in the padded footprint). WCS refinement:
  the first centroiding pass kept only 25 stars because the display stretch clips the core of 91% of Gaia stars at 255;
  the centroid was changed to a smoothed-maximum start with a 2.5 px Gaussian weight and the fit sample to G >= 18
  (brighter stars held out as a check). This concerns the image astrometry only, not any search cut.
- 2026-12-11T23:00Z. Real Carina search on the full data: 0 survivors (cut flow in deliverables). Amendment 1 follows.
- 2026-12-11T23:38Z. A bug in two new plotting/pixel-check callers (epoch passed where an epoch difference was expected,
  which moved the Orion stars by about 4" along their proper motions) was found by viewing the first Orion plate and
  fixed before any number from those scripts was used. The search, controls, tables of the Carina field and the WCS
  fit never used the faulty call.
- 2026-12-11T23:33Z. Orion search run after amendment 2: 0 survivors.

## Amendment 4 (2026-12-12T00:12Z): Priority-2 fallback on planned survey footprints (no Roman image)
Triggered by the task's own rule: Priority 1 gave 0 strong candidates in both tracks (Carina release image and the
Orion L2 field). Everything found under this amendment is labelled "planned survey footprint with no Roman image".
Footprints are taken only from the public APT files of the approved programs 1430 (Galactic Plane Survey), 1400
(High-Latitude Wide-Area Survey) and 1420 (Galactic Bulge Time-Domain Survey), downloaded from the STScI Roman
program pages; nothing about the footprints is taken from memory.
(a) Track 1. Classical Trapezium-catalogue entries (Salukvadze I/134 main entries, Abt & Corbally 2000 rows) are
    "inside" if their position is inside a RegionTarget outline polygon or within 15' of a fixed-target position, and
    "edge" if only within a tile half-diagonal of a planned tile centre (or 25' of a fixed target). Each is matched to
    WDS and tested exactly as the other-field systems of amendment 3 (same component matching, same Step-2 tests). New
    limit: the informational enumeration of 4-subsets is capped at the first 18 top-level components that own a Gaia
    source. Written after the footprint script had listed 58 systems and after about ten lines of the test log had been
    seen (all "fails" or "not testable"); no threshold was changed.
(b) Track 2. Blind search in the single-pointing "Deep+Spec" fixed targets of program 1430 whose position is not
    inside the Carina release image (that one is already searched on the real image). Search region: disc of radius
    600" about the APT target position, stars and quartet centroid inside it at epoch 2026.81. Justification measured
    on real WFI exposures of program 1059: a disc of 847" about the mean of the 18 detector centres lies inside the
    convex outline of the detectors for any roll, and 75% of a 600" disc falls on a detector at least 5.5" from an
    edge. Not modelled: roll angle, detector gaps (so about a quarter of the disc is not on a detector in a single
    exposure), dithers, and the assumption that the APT position is placed at the centre of the detector array.
    Gaia sample: cone of 600" + 240". Cuts: identical to section 2-5 with G0 <= 15" and G3 as written; quartets with
    any relaxed-parallax star (parallax_over_error < 5) are NOT accepted in these fields (the relaxation was defined
    for Carina). Controls: C2 and C3 only, 50 realisations per field (C1, the global shuffle, was the least
    demanding control in both Priority-1 fields and is skipped). No injections. The time-domain mosaics of program 1430,
    the wide-area regions of programs 1430 and 1400 (about 1,100 and several thousand square degrees) and the bulge
    fields of program 1420 are not blind-searched.
    Written before any Gaia data of these fields were downloaded.

## Event log (continued, 2026-12-12)
- About 00:25Z. Amendment 4(b) search run: 14 fields (the Deep+Spec field "NGC3324_Carina" lies inside the Carina
  release image and was skipped as planned). The first Gaia download of the field "Window_355_-0.3" was cut at the
  service's default 50,000 rows; it was repeated with an explicit row limit (69,014 rows; both responses kept) and the
  search of that field redone before any survivor was examined. No cut was changed. Result: 1 quartet passes every
  cut (T2-SURVEY-1, field NGC5269+NGC5281); controls C2/C3 (50 realisations per field) give 0.04/0.06 passing
  quartets per realisation summed over the 14 fields.
- Amendment 4(a) test finished: 58 catalogue entries inside or at the edge of planned survey regions; none passes.
- The novelty-audit script was changed after it stopped on a SIMBAD mirror time-out: a SIMBAD failure is now recorded
  as "not checked" and the remaining catalogues are still queried. This changes no test.
- The pixel-coordinate header of the Orion table was corrected after an independent centroid check showed a median
  offset of about 0.8 px between measured star positions and the pipeline WCS of the reference exposure.
