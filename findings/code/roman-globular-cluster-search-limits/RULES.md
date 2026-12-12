# muse_gc RULES — frozen 2026-12-12 (before any GC candidate counts around the targets)

Globular-cluster (GC) candidates around nearby galaxies in Roman commissioning
fields. Distinct from dwarfgal (the LSB dwarf near NGC 1433, Roman
J034248.2-473222, PR 619, is published and is NOT re-claimed here) and from the
wave-1 galaxy-cluster search. Skydex index check (match.py, no rebuild,
2026-12-12): no GC entry exists for these fields/targets; entries in the
NGC 1433 field are a nano transient (PR 517), the PR 619 dwarf, and unrelated
search tables. Program 1089 index entries list no GC finding.

Boundary: folders only code/muse_gc/, work/muse_gc/, skydex/muse_gc/.
No git/PRs/submissions; read-only public queries only.

## 1. Target galaxies (chosen before GC counts, from prior catalogues)

Source of the list: the dwarfgal host table
`work/dwarfgal/hosts/host_list.csv` (50MGC galaxies <30 Mpc in/near Roman
footprints; columns dist_mpc, dist_method "NED-D"/"CF3-Z"/"Karachentsev",
M_B, n_inside = exposures with the centre on a detector, inside_filts).
Frozen inclusion rule: (i) centre inside a detector footprint (n_inside>0)
in program 1089, 1049 or 1020 (the programs named in the brief);
(ii) distance <= 28 Mpc; (iii) M_B <= -17 (a GC system is plausible in
number only for a fairly luminous galaxy; N_GC ~ S_N x 10^{-0.4(M_V+15)},
so M_B=-17 gives ~16 GCs per unit S_N before any aperture/magnitude loss);
(iv) both F062 and F158 coverage at the centre (inside_filts).

| target | prog | ra, dec (J2000) | dist Mpc (method) | M_B | DM | GCLF peak F158* | primary mag window |
|---|---|---|---|---|---|---|---|
| NGC 1433 (primary) | 1089 | 55.506354, -47.222014 | 9.04 (NED-D) | -19.06 | 29.78 | 21.3 | 19.8-22.8 |
| NGC 3213 | 1020 | 155.322197, 19.651721 | 21.984 (CF3-Z) | -17.73 | 31.71 | 23.2 | 21.7-24.7 |
| NGC 7145 | 1020 | 328.334196, -47.882563 | 23.60 (NED-D) | -20.04 | 31.86 | 23.4 | 21.9-24.9 |
| PGC 028923 | 1049 | 150.043203, 2.155949 | 27.79 (CF3-Z) | -17.59 | 32.22 | 23.7 | 22.2-25.2 |

*GCLF peak: adopted M_F158,peak = -8.5 +- 0.7 (turnover M_V ~ -7.4 for a
sigma~1.2 mag Gaussian GCLF, minus V-H ~ 1.1-1.8 for an old population;
the +-1.5 mag window below and the +-0.7 uncertainty are carried through).
Primary window = peak +- 1.5 mag (789/1000 of a sigma=1.2 Gaussian).
Excluded by the frozen rule, for the record: NGC 300 (2.09 Mpc, centre
outside footprint, n_inside=0), PGC 054545 (13.26 Mpc, M_B=-15.67),
PGC 135733 (26.65 Mpc, M_B=-14.40), NGC 2822 (20.46 Mpc, no F062 at centre),
NGC 3227 (19.03 Mpc, n_inside=0).

Identity check (before freezing distances): Harvard SIMBAD TAP cone
60 arcsec at each host-list position returned the named galaxy for
NGC 1433 ("NGC 1433", Sy2, 0.6 arcsec from host-list position), NGC 3213,
NGC 7145, NGC 2822; PGC 028923 returned only COSMOS field galaxies in the
top 5 (its 50MGC/CF3-Z distance is therefore the least certain of the four
and any result for it is stated more cautiously). Control cone on
NGC 1433 returned objects as required. Script/result:
code/muse_gc/00_simbad_targets.py, work/muse_gc/simbad_targets.csv (2026-12-12).
Distances are NOT re-derived here; a +-10% distance error shifts the peak
window by +-0.21 mag, inside the adopted +-0.7.

Visit/filter sets used (one set per target, chosen from
work/highz/cat/<prog>/meta_0.csv coverage/exptime at the centre BEFORE
counts; cached L4 catalogues of L3 sky-cell coadds, family-L cells only):
- NGC 1433 (1089, epoch 05033): F158 05033001001001 (366 s),
  F062 05033001005001 (122 s), F087 05033001003001, F106 05033001006001,
  F129 05033001007001, F184 05033001002001, F213 05033001004001.
- NGC 3213 (1020, visit 03002): F213 03002001001001, F062 03002001002001,
  F106 03002001003001, F129 03002001004001, F158 03002001005001,
  F184 03002001006001, F087 03002001007001 (441 s each).
- NGC 7145 (1020): F158 05017001001001, F184 05018001001001,
  F087 05037001001001, F213 05038001001001, F062 05057001001001,
  F106 05058001001001, F129 05077001001001 (184 s each).
- PGC 028923 (1049 COSMOS, epoch 01001): F062 01001001001001 (207 s),
  F158 01001001002002 (207 s). No other filter is used for this target.

## 2. Matched point-source sample (built per target from the visit set)

Per family-L cell (100 px unique-area inset, as in code/highz/04_master.py):
F158 detections are seeds; F062 (and F106/F129/F184/F087/F213 where in the
set) detections are matched within 0.35 arcsec (tangent-plane KDTree).
Fluxes: aper02_flux per filter (AB mag = 31.4 - 2.5 log10(flux_nJy));
psf_flux recorded for checks. A source enters the analysis sample only if
it is point-like and detected in both F158 and F062:

- S/N(aper02) >= 8 in F158 and >= 5 in F062.
- fluxfrac_radius_50 (r50): <= 0.22 arcsec in F158 and <= 0.20 arcsec in
  F062. (Point-source r50 in these filters is ~0.07-0.12 arcsec; a GC at
  9-28 Mpc, half-light radius 2-5 pc, is only mildly broadened. The bright
  field-star r50 distribution per target/filter is printed by the
  calibration step (section 6) BEFORE radial counts; if the column units
  or scale contradict these numbers, a dated amendment A1 is written
  before any radial count is looked at, with the calibration values.)
- |sharpness| <= 2.0 in F158 (same amendment provision as r50).
- ellipticity <= 0.5 in F158; is_extended == False in F158.
- nn_distance >= 0.8 arcsec in F158 (rejects blends/crowded knots).
- image_flags/psf_flags are recorded but NOT used as cuts (the
  OTHER_BAD_PIXEL lesson, AGENTS_COMMON.md).

GC colour/magnitude box (primary, frozen):
- 0.7 <= F062-F158 <= 2.8 (old populations: low-z EAZY templates span
  1.0-2.5 for intermediate/old SEDs; metal-poor GCs bluer, metal-rich
  redder; the box is deliberately wider than either sub-population).
- F158 AB mag inside the target's primary window (table above).
- Secondary colours (vetting/reporting, not part of the primary count):
  F106-F158 in [0.0, 1.1] and/or F129-F158 in [-0.2, 0.7] and
  F158-F184 in [-0.5, 0.8], where measured.

## 3. Radial range and backgrounds

Physical radii (kpc at the adopted distance) converted per target.
Primary aperture 2-35 kpc, bins 2-5, 5-10, 10-20, 20-35 kpc.
The 0-2 kpc bin is reported separately (galaxy disk light dominates;
resolved disk stars contaminate) and is never used for a pass.
Background A (annulus): 50-90 kpc annulus around the same centre, scaled
by covered area (section 4). Background B (offset centres): up to 20
centres drawn with RNG seed 12345 uniformly in azimuth at radii
2-4x the 35-kpc angle from the target, kept only if their 2-35 kpc
aperture coverage fraction >= 0.8 and they lie >35-kpc-angle away from
the target centre; the first 12 kept centres are used, in RNG order
(algorithm frozen here; centres are not hand-picked after seeing counts).
Control C (colour scramble): the full point-source sample's
(F062-F158) colours are permuted among sources within the target field
50 times (seed 12345); the GC-box count in 2-35 kpc is recomputed each
time. Control D (magnitude sidebands): primary-window excess is compared
with the two adjacent 1.5-mag sideband windows on the bright and faint
side (same colours/cuts), reported per bin.

## 4. Coverage areas

Grid points every 5 arcsec out to the larger of the 90-kpc angle and the
offset-aperture extent. A grid point is "covered" for the visit set if
>=2 F158 chosen-visit catalogue sources lie within 20 arcsec (catalogue-
level proxy, same idea as code/highz/04_master.py). Covered fractions
per radial bin / annulus / offset aperture are computed from this grid
and used to scale Background A and to state the aperture coverage
fraction of each target. Cells are family-L only (code/highz/cellwcs.py).

## 5. Candidate criteria and pass/fail

A credible GC *system* around a target requires ALL of:
(i) primary 2-35 kpc excess over annulus-scaled background
    >= 5 sigma, sigma^2 = N_in + N_ann*(A_in/A_ann)^2 (Poisson, both);
(ii) excess above the offset-centre distribution: real aperture count
    exceeds mean + 3 sd of the (coverage-corrected) offset counts;
(iii) the peak-centred magnitude bin (peak +-1.0 mag) excess alone is
    >= 3 sigma over its annulus background.
If these fail, the outcome for that target is a stated sensitivity/limit,
not a candidate list.

Individual GC *candidates* (listed only for a target passing (i)-(iii),
or listed as "box members" without a claim otherwise): pass section 2
cuts + primary colour/mag box + 2-35 kpc; no secondary colour (where
measured) outside its frozen range by more than its own 2-sigma colour
error; pixel check in the L3 cutout (point-like, not a background galaxy:
r50/ellipticity consistent with neighbouring stars, no obvious extended
morphology/bright neighbour) passes; SIMBAD Harvard TAP cone (2 arcsec,
with the NGC 1433 control above) and Skydex match.py (no rebuild) checked
per candidate — catalogued GCs/objects are flagged "known", not new.
Single-visit-set sources: the latent-image test
(code/transients2/21_latent_check.py) is run/stated for pixel-checked
candidates; a latent FAIL removes the candidate.

## 6. Injection / completeness plan (catalogue-level only, stated)

Pixel-level injection into L3 images is NOT done for the ensemble
(computation); pixel work is verification of top candidates only.
Catalogue-level injection: per target and filter, the median
aper02_flux_err as a function of flux is measured from field sources
(all radii) in the calibration step. 20000 synthetic sources per target:
positions drawn area-uniformly in 2-35 kpc on covered grid points;
F158 mags in 0.5-mag bins from peak-2.0 to peak+3.0 (equal numbers);
F062-F158 uniform in [0.9, 2.4]; F106-F158 = 0.28*(F062-F158) + N(0,0.05)
where that filter exists; fluxes perturbed by the empirical errors;
a trial is "recovered" if it passes the section-2 S/N cuts and the
primary colour/mag box. Recovery vs magnitude (and the position-coverage
fraction from section 4) gives the completeness corrected count:
N_corr(2-35 kpc) = excess / (recovery_peak_window x coverage x 0.789),
where 0.789 is the GCLF fraction in the +-1.5 mag window for sigma=1.2.
Specific frequency is reported cautiously as
S_N(2-35 kpc) = N_corr x 10^{0.4(M_B+15)} (M_B as M_V proxy, stated;
no claim that this is the total system S_N, since GCs beyond 35 kpc and
inside 2 kpc are excluded and the distance/peak-magnitude uncertainty is
a factor ~2).

## 7. Calibration-before-counts sequence

Script order enforces it: 01_build_sample.py builds matched samples and
prints the bright-star r50/sharpness/ellipticity distributions and the
empirical error-vs-flux tables (no radial GC counts printed);
02_analyse.py (radial excess vs all controls) is run only after this
RULES file and any amendment A1 are in place.
Amendments (dated, with reason and what had been seen) are appended below.

Amendments:
- Calibration note 2026-12-12 (after 01_build_sample.py calibration prints,
  before any radial count): bright-star (F158 AB 17.5-21, S/N>=20) r50
  lower locus is 0.126-0.13 arcsec (p16) in F158 and ~0.098-0.10 in F062
  for all four targets (medians 0.13-0.16 / 0.10-0.11 are inflated by
  bright galaxies; is_extended fraction 0.22-0.48 in that bright mix).
  Sharpness point locus is ~0.47-0.51 (p5-p95 ~0.2-0.7), i.e. inside the
  frozen |sharpness|<=2.0 (a weak cut, retained as frozen; r50 and
  is_extended do the morphological work). No threshold changed.
  Calibration files: work/muse_gc/sample/<target>_calibration.txt.
