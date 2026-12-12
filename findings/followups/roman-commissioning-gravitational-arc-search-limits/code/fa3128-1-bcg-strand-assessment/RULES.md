# muse_bcglens — frozen rules for FA3128-1 (written 2026-12-12, BEFORE any new measurement in this folder)

## Disclosure of prior exposure (unavoidable, single feature)
FA3128-1 has already been seen by the muse_arcs search (PR 765 draft,
skydex/muse_arcs/). Before writing this file I read only:
- work/muse_arcs/HANDOFF.md, inspection_notes.md, results/features.csv,
  results/zoom_log.csv, results/simbad_features.csv (provenance copies, read-only);
- code/muse_arcs/{l3io.py,03_zoom.py,04_checks.py} (method code, not results);
- progress.md §§2,3,7 and progress-muse.md (arcs entries).
What the arcs agent already recorded, and which I therefore cannot un-see:
- two thin concentric curved strands wrapping the SW side of a bright galaxy
  ~10-15 arcsec NE of the zoom cross at approx (52.73287,-52.47144), runs NW-SE;
  strands seen in both F158 and F062 native zooms (figs FA3128-1.png/FA3128-1B.png,
  I have NOT re-opened the pixels of those PNGs for this task);
- approx length 10-18 arcsec, width <1 arcsec, tau ~15 deg wrt the frozen
  Abell 3128 centre (52.7347,-52.472); outer strand ~15 arcsec, inner ~10 arcsec
  (radius from the bright galaxy, visual estimates only);
- nearest catalogue sources red (m158 19.1-21.7, C1=m_F062-m_F158 1.1-2.8);
  the strand itself uncatalogued;
- SIMBAD Harvard TAP (arcs agent, 2026-12-12): nearest galaxy-like to the
  approximate galaxy position was "NAME CMB2024 SPT-CL J0330-5228 BCG"
  (otype rG, rvz 0.43969, 6.3 arcsec from their approx position); nearest to
  the strand centroid "ACT-CL J0330.9-5228" (ClG, rvz 0.44, 4.5 arcsec);
- Skydex index check by arcs: within 30 arcsec only a table-row match
  (roman-j033138-522330-lsb-galaxy-candidate table row 24, 10.9 arcsec), no
  primary finding; explicitly NOT the PR 580 lens (263.57,+73.30).
No new pixel measurement, catalogue row selection for the BCG nucleus, or
catalogue cone in this folder's own name had been made when this file was
frozen. All criteria below are fixed now; amendments will be dated, with
reasons, and will state what had been seen at that point.

## Identity question to resolve from catalogue rows (not assumed)
The bright galaxy is hypothesised to be the BCG of the background cluster
SPT-CL J0330-5228 (z~0.44) projected on Abell 3128 (foreground, z~0.06).
SPT vs ACT names and any redshift disagreements must be resolved/recorded
from verbatim catalogue rows (SIMBAD Harvard TAP + NED TAP, this folder's
own queries, each with a must-return control: a name/cone query that must
return SPT-CL J0330-5228, ACT-CL J0330.9-5228 and Abell 3128 rows).

## Measurement plan (frozen)
1. BCG nucleus: from L4 catalogue rows (program 1061, cell 054m53x63y40
   visits; the L4 *_cat.parquet rows, cross-checked against the read-only
   L4-derived merged catalogue work/muse_clusters/cat/sample2_1061.parquet).
   Adopt as nucleus the brightest (smallest m158 / largest psf_flux) source
   within 20 arcsec of RA 52.7352, Dec -52.4706 (feature centroid in
   features.csv), after checking the candidate rows' flags/sharpness;
   record its ra_psf/dec_psf (or ra/dec), fluxes in every covering filter,
   sharpness, image_flags. If two rows within 2 arcsec compete, record both
   and adopt the brighter in F158; state the ambiguity.
2. Filters/zooms: L3 sky cell 054m53x63y40 covers the feature in five
   filters from keys.tsv (f062 v01001001004001, f106 v...005001,
   f146 v...007001, f158 v...006001, f213 v...003001). Render native-
   resolution zooms (half-width 40 arcsec) in ALL FIVE, range-read only
   (code copied/adapted from muse_arcs l3io.py into code/muse_bcglens/),
   delete nothing retained >10 GB (only ~100-pixel stamps retained).
   Verify per-filter coverage at the strand position (finite data).
3. Strand astrometry (reproducible, stated method): centre polar coordinates
   (r, PA) on the adopted BCG nucleus. In each filter, build the radial
   profile in PA sectors of 5 deg width (full 360 deg), radial bins 0.055*
   2 arcsec (2 native pixels... actual L3 pixel scale read from header;
   bins = 2 pixels), using the median pixel value per (PA,r) bin.
   Subtract a per-sector background = median profile value at r in
   [25,35] arcsec. A strand ridge = a local radial peak exceeding
   5x the MAD-based sigma of the background-subtracted profile in
   r in [3,25] arcsec, contiguous in PA. For each ridge in each filter:
   - ridge points: (PA_bin centre, r_peak) with r_peak refined by parabolic
     interpolation on the 3 bins around the peak;
   - radius: median r_peak over the ridge PA extent;
   - length: PA extent (deg) x radius, in arcsec, for the contiguous run
     above threshold (5-deg bins);
   - width: radial FWHM from the median (over ridge PAs) background-
     subtracted profile, half-maximum crossings linearly interpolated;
   - curvature centre: algebraic circle fit (least squares) to the ridge
     points converted to (east,north) offsets from the BCG nucleus;
     report fitted centre offset (arcsec and PA) from the BCG nucleus,
     fitted radius, and RMS residual of ridge points about the circle;
   - surface brightness vs radius: peak (background-subtracted) median
     profile value converted to AB mag arcsec^-2 using the header
     conversion_megajanskys and pixel_area (MJy/sr -> mag/arcsec^2:
     mu = 31.4 - 2.5log10(flux_nJy_per_arcsec2)); report in each filter.
4. Colours: (a) catalogue colours of the BCG nucleus and of every catalogue
   source within 30 arcsec of the strands (m_F062-m_F158 = C1, and any
   other filter-pair colours available from the L4 rows / sample2 table,
   defined explicitly); (b) aperture photometry of the strands themselves
   (uncatalogued): circular aperture radius 0.6 arcsec centred on the
   ridge at 5 equally spaced PAs along each strand, local background from
   an annulus 1.2-2.0 arcsec (this removes most BCG halo light at fixed
   radius, to first order), summed per (filter, strand); colours
   F062-F158 and F106-F158 etc. with errors from the pixel MAD propagated
   over the aperture area. Strand colour is compared with the BCG nucleus
   catalogue colour and with the field (sources 60-120 arcsec away) median.
   Aperture placed on the BCG halo is a known contaminant; the annulus
   subtraction and the comparison with equal-radius apertures at PAs
   without a strand (controls, same r from BCG) are the stated mitigation.
5. Counter-feature search (frozen extent): in F158 and F062, search PA in
   [strand_mean_PA+180-90, strand_mean_PA+180+90] deg at r within
   +-30% of each strand radius, AND record the full 360-deg radial-peak
   survey from step 3 (so any other peak is reported). Detection limit:
   5-sigma (MAD of background-subtracted profile) surface brightness at
   each strand radius, in mag/arcsec^2, per filter.
6. Alternative hypotheses to test (frozen):
   (a) Tidal stream / merger tails: catalogue companions within 30 arcsec
       of the strand ridge locus (positions, mags, colours, sizes if
       available); does the ridge connect (profile continuity above
       threshold, no gap >15 deg in PA) into a companion centre, and is a
       companion centre within 1.5 arcsec of the extrapolated ridge?
   (b) Shell/ripple system from a merger: >=2 concentric complete-ish rings
       centred on the BCG nucleus with BCG-like colours favour shells;
       thin (FWHM <1.5 arcsec), incomplete (PA extent <180 deg), bluer
       than BCG favours lens. Both can be concentric+tangential, so
       concentricity alone does NOT distinguish them (see verdict rules).
   (c) Satellite trail / straight artefact: a straight feature has a
       circle-fit radius >> its length and fitted-centre offset >> radius;
       tested by the curvature fit residuals/radius directly.
   (d) Foreground Abell 3128 structure: strand-adjacent catalogue sources'
       colours/sizes vs Abell red-sequence colour at their magnitudes
       (from sources near the Abell centre / sample2 field medians) and
       the BCG's own colour; a strand colour matching the BCG nucleus
       (z~0.44 object) rather than foreground members weakens (d) but
       colours alone cannot prove membership/redshift for uncatalogued
       diffuse light — stated as such.
   (e) Detector/latent artefact: strands are in L3 multi-exposure coadds
       in >=2 filters (and, if present, multiple visits per filter);
       latent images of saturated stars fall at fixed detector pixels and
       would not reproduce at the same sky position across filters with
       different detectors/visits. State applicability/outcome explicitly:
       the single-date latent test is NOT applicable to multi-visit L3
       coadd features reproduced in >=2 filters at the same sky position;
       if a strand appeared in only one filter/visit cell, this verdict
       route is closed and it is recorded as not checked / rejected.
7. Catalogue checks (frozen): SIMBAD Harvard TAP and NED TAP:
   - must-return controls first: name lookup SPT-CL J0330-5228,
     ACT-CL J0330.9-5228, Abell 3128 (each service); a control that fails
     voids that service's empty results (recorded as NOT CHECKED).
   - cones (30 arcsec) on the adopted BCG nucleus and on the strand
     centroid (52.7352,-52.4706); wider 120 arcsec cone on the BCG for
     cluster-member rows with redshifts (to resolve SPT/ACT/Abell).
   - quote main_id/prefname, otype/prefphytype, ra, dec, rvz/z verbatim;
     record every conflict (name, type, redshift, position) between rows.
   Skydex index: match.py cones (30 arcsec and 120 arcsec) on BCG and
   strand centroid with the existing index snapshot (no rebuild unless
   stale beyond the arcs check; record index id if printed).

## Candidate criteria for a BCG-lens claim (frozen; ALL must pass)
L1. Present in >=2 filters: ridge peaks at the same (r, PA extent) within
    0.3 arcsec in radius in at least two filters, each >5 sigma.
L2. Concentric+tangential about the BCG nucleus: circle-fit centre offset
    from the BCG nucleus <=2.0 arcsec AND <=20% of the fitted radius, for
    the outer strand (and reported for the inner); median tangential
    angle of ridge points wrt the BCG centre within 25 deg of tangential.
L3. Detached: radius >=3 arcsec and >=3x the radial FWHM from the nucleus.
L4. No companion/merger explanation: no catalogue galaxy with centre
    within 1.5 arcsec of the ridge locus or its PA-extrapolation, and no
    threshold-level continuity of the ridge into such a companion (test 6a).
L5. Geometry consistency: EITHER a counter-feature at the opposite PA
    (within 90 deg of antipodal) at radius within +-25% of a strand
    radius, OR a second concentric strand whose circle-fit centre also
    satisfies L2 — absence of both fails L5.
L6. Not shell-like by colour/morphology: strand aperture colour differs
    from the BCG nucleus catalogue colour by >0.3 mag in F062-F158
    (bluer) at >2 sigma, OR a counter-feature with the strand colour is
    found (L5 first branch). Two concentric BCG-coloured diffuse rings
    fail L6 (shell degeneracy) even if L1-L5 pass.
If L1-L6 all pass: verdict "BCG-lens candidate" (no lens model, no source
redshift claimed). If L1-L4 pass but L5/L6 fail: "arc-like strands of
uncertain origin". If any of L1-L4 fail: "rejected", with the failed
criterion named. A Skydex draft in skydex/muse_bcglens/ is made ONLY if
the verdict is BCG-lens candidate; otherwise a scoped limits/rejection
note is written for the coordinator (no draft entry) — coordinator decides.
Any draft must reference PR 765 (the muse_arcs parent entry) as parent,
use the default three-name credit, and pass the staging rules (<=95 files,
<4 MB total, <=500 KB/file, <=150 KB/image, short_description <=120 chars,
leftover-path test `if grep ...; then exit 1; fi` BEFORE any sed, proven
with a planted bad file in a scratch dry run, offline validator exit 0).

## Amendment A1 (2026-12-12; after step 1 catalogue rows only, before any L3 pixel of this folder, before own SIMBAD/NED queries)
Step 1 fetched the five L4 *_cat.parquet files for cell 054m53x63y40
(retained rows: results/l4_rows_within150as.csv). Pixel scale in the
parquet metadata is 1.5273e-05 deg = 0.055 arcsec, so the frozen radial
bin of 2 pixels = 0.11 arcsec (the RULES wording above is clarified, not
changed). The merged sample2 table shows SEVERAL bright sources within
~11 arcsec of the features.csv centroid (52.7352,-52.4706), e.g.
m158=18.83 at (52.734634,-52.471075) only 2.1 arcsec from that centroid,
m158=19.12 at (52.732957,-52.472399), m158=19.61 at (52.736834,-52.467729).
"Brightest within 20 arcsec" alone could therefore pick a neighbour, not
the wrapped nucleus. Amended adoption, fixed now before pixels:
the BCG nucleus is the brightest Roman catalogue source within 3 arcsec
of the SIMBAD BCG row position for SPT-CL J0330-5228's BCG (independent,
non-Roman-pixel evidence), provided such a source exists; the three
bright sample2 sources above are ALL carried through the polar-profile
and circle-fit machinery as named candidate centres, and curvature-centre
offsets are reported from each. Verdict criteria L1-L6 are evaluated
against the SIMBAD-matched nucleus. If no Roman source lies within
3 arcsec of the SIMBAD BCG row, that fact is recorded and the brightest
within 20 arcsec of the strand centroid is used with the ambiguity stated.

## Amendment A2 (2026-12-12; after stamp-fetch coverage check, before strand measurement)
Cell 054m53x63y40's L3 stamp centred on (52.7352,-52.4706) is only 30%
finite: the feature sits ~3-8 arcsec inside the cell's SW corner
(centre pixel ~(61,144) of 5000x5000), so a +-40 arcsec disc around the
BCG is mostly in neighbouring cells. Amended fetch (same filters/visits,
neighbouring cells of the same mosaic only): identify by header WCS
which adjacent cells (x62/x63/x64, y39/y40/y41 neighbourhood) contain
test points on a +-40 arcsec compass ring around the BCG, fetch those
cells' data arrays for the five filters, and pool pixels from all cells
per filter in sky-offset space (E,N relative to each trial centre).
Coverage fraction per (PA,r) bin will be reported so the counterimage
search extent is a measured coverage statement, not an assumption.
No strand profile has been measured yet at this amendment.

## Amendment A3 (2026-12-12; coverage-forced, before any profile measurement)
The frozen far control centres (offsets up to ~118 arcsec from the strand
centroid) lie outside the fetched stamps (main cell centred on the
strand centroid +-55 arcsec; neighbour cells centred on the BCG
+-55 arcsec; pooled full coverage is a ~50 arcsec-radius disc around
the BCG). Control centres are therefore moved INSIDE the pooled area:
offsets (E,N) from the BCG nucleus of (+38,+28), (-38,+26), (+34,-32),
(-30,-36) arcsec, same machinery, same r range [3,25] arcsec, coverage
fraction per control reported. Strand/BCG measurements unchanged.
No profile had been measured when this amendment was written.

## Amendment A4 (2026-12-12; after own SIMBAD cones + first survey run, before strand identification)
Own SIMBAD/NED cones (02_checks.py) returned, verbatim:
"NAME CMB2024 SPT-CL J0330-5228 BCG" (rG, rvz 0.43969) at
(52.737216,-52.470283); "ACT-CL J0330.9-5228" (ClG, 0.4400) at
(52.734700,-52.472000); NED "SPT-CL J0330-5228" (GClstr, z 0.43420
+- 0.008745) at (52.728700,-52.469800). No sample2 Roman source lies
within 3 arcsec of the SIMBAD BCG position (nearest 3.73 arcsec,
m158=20.38). The A1 fallback ("brightest within 20 arcsec") therefore
selected an unrelated m158=17.96 foreground galaxy 19.8 arcsec north,
and one survey run (04_measure.py first version) was executed about
that wrong centre; its "BCG" polar products are superseded and will be
overwritten. No strand ridge was identified from that run.
Amended adoption (fixed now): the BCG nucleus centre for all geometry
is the SIMBAD BCG sky position (52.737216,-52.470283) itself
(independent non-Roman evidence); Roman L4 sources within 5 arcsec of
it are examined for nucleus photometry and any blend is reported.
The three bright sample2 candidates remain as alt centres/controls.
Criteria L1-L6 are evaluated wrt the SIMBAD BCG position.
Also recorded: NED name-LIKE queries failed (HTTP 202 VOTable error
returned for prefname LIKE queries) -> NED name lookup NOT CHECKED;
NED cones DID return (29 rows/30as, 264/120as, 1000/600as control)
including the SPT-CL row above, so NED cone results are used.
SIMBAD name control: SPT and ACT name rows returned; "Abell 3128"
name LIKE returned 0 rows (the cone control returned 348 rows
including ACT-CL at the Abell centre position).

## Amendment A5 (2026-12-12; AFTER stage-3 ridge measurement, BEFORE verdict — interpretation only, cannot upgrade the verdict)
Stage-3 facts (08/09/10 scripts): one clean ridge in all five filters
(PA 178-298, r_med 6.1-6.2 arcsec); F158 circle centre offset 0.77 arcsec
from the BCG (jackknife +-1.9 arcsec), R 5.9 arcsec; DES lens entries
DES(2)/DES(3)/OWD2 lie 0.13-0.27 arcsec from the ridge polyline and
DES(1) 0.71 arcsec from it; the spectroscopic cluster galaxy SMH
J033056.6-522816.3 (z=0.43696) centre is 0.73 arcsec from the ridge
polyline (1.3 arcsec from the nearest ridge point, inside the arc);
the sample2 source m158=18.83 ("m18.83") centre is 0.16 arcsec from
the ridge polyline and no L4 row lies within 2.5 arcsec of it in the
four fetched cell catalogues (nearest 6.4 arcsec), i.e. in Roman pixels
it is a bright knot of the ridge, not a separately catalogued extended
galaxy in L4. Interpretation recorded now, before verdict evaluation:
(a) L4's "catalogue galaxy on the ridge" is applied to SMH (a genuine
spectroscopic galaxy close to the ridge) as a PARTIAL FAIL — a tidal
contribution from SMH cannot be excluded by position alone, although
the ridge radius is not constant about SMH (range 1.3-6.6 arcsec over
the arc) whereas it is about the BCG within uncertainties;
(b) m18.83 and the DES entries on the ridge are treated as ridge knots
(they coincide with the ridge in every filter), not as independent
companion galaxies, for L4; this is stated here so the verdict script
applies it transparently. (c) No counterimage strand and no second
concentric strand were found (stage-3 polar survey), so L5 fails
regardless of (a)/(b). The verdict is therefore at best
"arc-like strand of uncertain origin" under the frozen mapping; this
amendment does not and cannot raise it to BCG-lens candidate. No lens
model and no source redshift are claimed (DES entries carry mutually
inconsistent per-knot redshifts 0.5-1.45 in SIMBAD/NED rows).

## Controls stated up front
- Same radial-profile machinery run at 4 control centres (empty field
  positions 60-120 arcsec from the BCG in the same cell, fixed now by
  offsets (E,N) = (+90,+40), (-80,+70), (+60,-90), (-100,-60) arcsec from
  the strand centroid): any "ridge" the method finds there calibrates the
  false-peak rate at the same radii.
- Counter-PA equal-radius apertures (step 4b) as colour controls.
No threshold above is tuned after seeing the strand profiles; if a frozen
threshold proves unworkable (e.g. header pixel scale differs), the dated
amendment records the header value and the unchanged intent.

Machine rules: <=2 computing workers, load (1-min) <26 re-checked before
each launch, nice -n 19 ionice -c3, thread vars =1 before numpy, <=~20 GB,
Roman bucket range reads <=10 concurrent, other hosts <=4 concurrent,
generic User-Agent, read-only. Folders ONLY: code/muse_bcglens/,
work/muse_bcglens/, skydex/muse_bcglens/. No git/PRs/submissions.
