# muse_galellip — frozen rules

Frozen: 2026-12-12 (wave 13). Written before any ellipticity-distribution
statistic was computed for this task. Only the catalogue schema (column
names in work/highz/cat/<prog>/*.parquet), the novelty grep, and the
neighbour HANDOFF boundaries were inspected before freezing.

## Novelty (checked first, stop-if-duplicate)
- No duplicate galaxy ellipticity-distribution measurement found:
  grep of progress-muse.md / README.md / work/skydex_index/findings.csv
  for "ellipticity distribution" / "galaxy ellipticity" returns nothing.
- Neighbours are distinct questions, not this measurement:
  - muse_psfshape (PR922): PSF ellipticity census of point sources
    (stars) per detector from per-exposure L4 catalogues. It supplies
    the stellar-locus concept, but measures no galaxy distribution.
  - muse_dustlane (PR823): edge-on dust-lane search; ellipticity>=0.60
    is a parent cut, pixel classification is the product, 0 clear.
  - muse_barfrac (PR905): barred-galaxy census; ellipticity 0.05-0.55
    is an inclination-proxy parent truncation, bar fraction is product.
  - muse_expdisk (PR924): pure-disk census; ellipticity terciles are a
    covariate of a concentration-quartile proxy, pixel census is product.
  - muse_clustershear: tangential shear around frozen cluster centres;
    no field galaxy ellipticity distribution vs mag/colour/size.
- This task proceeds: catalogue ellipticity distributions of resolved
  galaxies in deep fields 1049/1062/1084 vs magnitude/colour/size bins,
  with a stellar-locus quadrature correction per magnitude bin.

## Data and consolidation (frozen)
Input: cached L3-cell L4 catalogues in work/highz/cat/<prog>/
(1049, 1062, 1084), read-only, exactly as muse_expdisk/muse_mergers.
Consolidation: 0.5 arcsec grid (gx=round(ra*7200), gy=round(dec*7200)),
per (gx, gy, filt) medians over rows. Filters: primary f158; second
filter f062 (1049) or f106 (1062, 1084), same pairing as expdisk/dustlane.
Magnitude per filter group: flux = median kron_flux if >0 else median
aper08_flux; m = 31.4 - 2.5*log10(flux/nJy). S/N = median
aper08_flux/aper08_flux_err. Colour = m(second) - m(f158) per grid cell
where both exist (1049: F062-F158; others F106-F158; not pooled across
baselines for colour bins).

## Samples (frozen, per filter group)
Common: 19.0 <= m < 25.0, median S/N >= 10, median psf_flags == 0,
>=3 rows and >=2 distinct visits in that filter.
- Galaxies: mean is_extended fraction > 0.5, median semimajor >= 0.20
  arcsec, median fluxfrac_radius_50 >= 0.15 arcsec (same resolved cuts
  as the expdisk parent, for comparability; stated as a selection).
- Star locus: mean is_extended fraction <= 0.2, median semimajor
  < 0.25 arcsec, median fluxfrac_radius_50 < 0.20 arcsec. Same
  mag/S/N/rows/visits/psf_flags cuts. The star locus is drawn from the
  SAME catalogues and the same consolidation as the galaxies.
image_flags (incl. OTHER_BAD_PIXEL) is NOT a cut (house lesson).

## Estimator (frozen): deconvolution-lite, quadrature on <e^2>
Catalogue ellipticity e is the scalar 1-b/a in [0,1); the cached
catalogues carry no position angle, so no vector PSF subtraction is
possible. Per bin B:
  <e^2>_gal  = mean(e^2) over galaxies in B
  <e^2>_star = magnitude-matched stellar second moment: sum over mag
               bins M of (N_gal(B,M)/N_gal(B)) * <e^2>_star(M), where
               <e^2>_star(M) is from star-locus sources in the same
               field(s), same filter, same mag bin M. For a mag bin
               itself this reduces to that bin's star locus.
  D = <e^2>_gal - <e^2>_star
  e_rms_intrinsic = sqrt(max(0, D))
Errors by the delta method on D: Var(D) = Var(e_gal^2)/N_gal +
sum_M w_M^2 * Var(e_star^2)/N_star(M); sigma(e_rms_int) =
sqrt(Var(D))/(2*e_rms_int) when D>0; 1-sigma interval clipped at 0.
Bins with <30 galaxies or <30 mag-matched stars are reported with
n_star stated and flagged low_star_n; no bin is silently dropped.

Stated assumptions / limits of this estimator (printed in the entry):
1. Scalar quadrature assumes the PSF+noise contribution to <e^2> for a
   galaxy equals that of a star of the same magnitude in the same
   field/filter. PSF anisotropy is diluted in larger galaxies, so
   subtracting the full stellar <e^2> is conservative (biased low)
   for intrinsic rms, increasingly so in the largest size bins.
2. Noise/shape-measurement scatter differs between point and extended
   sources at fixed magnitude (surface-brightness effect); not modelled.
3. is_extended classification contaminates both samples, worsening at
   faint magnitudes; the faint-bin stellar locus is the least reliable.
4. No PA is available, so no per-source PSF-vector subtraction and no
   shear-like quantity is produced. No individual-galaxy intrinsic
   ellipticity is claimed anywhere (task rule).
5. No completeness correction: distributions describe catalogue-
   detected, resolved, S/N>=10 consolidated sources only, not a
   volume- or population-complete galaxy sample.

## Bins (frozen)
Magnitude (primary-filter mag): 19-21, 21-22, 22-23, 23-24, 24-25.
Colour: per-field terciles of galaxy colour (edges reported per field).
Size (median semimajor, arcsec): 0.20-0.35, 0.35-0.60, 0.60-1.00, >=1.00.
Per bin report: n_gal, mag-matched n_star effective count, mean e,
median e, rms e, p16/p50/p84/p90 e, fractions e>=0.3/0.5/0.6/0.8,
<e^2>_star, D, e_rms_intrinsic and its 1-sigma interval.
Scopes: pooled (all fields) and per field, primary filter; second
filter per field for the consistency check.

## Cross-checks (frozen)
- Split-half fields: per-field primary tables vs pooled; plus an
  internal split-half by gx parity (even/odd grid column) on the pooled
  primary sample per mag bin. Report the two intrinsic-rms values.
- Second filter: sources passing galaxy cuts in BOTH filters, per
  field. Per mag bin (primary mag): intrinsic rms in each filter (own
  star locus), median e difference (second-primary), Pearson/Spearman
  correlation of per-source e between filters, median |delta e|.
- Planted recovery (catalogue-level, tests estimator arithmetic and
  binning only): synthetic intrinsic e drawn once (seed 20261212),
  combined in quadrature with resampled real star-locus e, estimator
  rerun with an independent star resample; recovered vs true rms
  reported. This is not a pixel-level completeness claim.

## Boundaries with neighbour cuts (stated in entry)
- frac e>=0.60 here is a distribution statistic of the resolved parent
  above; it is NOT the dustlane edge-on sample (which adds
  semimajor 0.35-3 arcsec, nn>=2 arcsec, S/N>=15 and pixel inspection).
- The e<=0.55 barfrac parent truncation is not used here; the full
  observed distribution is tabulated, including e>0.55.
- expdisk ellipticity terciles describe its concentration proxy, not
  this distribution; no expdisk fraction is reproduced.

## Draft, staging, credit
Measurement draft in skydex/muse_galellip/ staged at <=95 files,
<4 MB total, <=500 KB per file, <=150 KB per figure file, with the
if-grep leftover-path test proven by a planted bad file in a scratch
dry run, then the offline validator. Credit (house): discoverer
"@pmcao, Anna Cao, Alex Cao"; found_by / measured_by those names plus
Muse Ember 1.1 (AI agent). Short description <=120 chars.
No git/PRs/publishing by this agent. No individual-object claims;
coords in the entry are null (measurement entry).
Latent-image test: inapplicable — no candidate rests on a single
exposure/date; inputs are consolidated multi-visit catalogues.

Amendments: none yet. Any later change is dated here with its reason.

Amendment A1, 2026-12-12 (interpretation only, after first measurement run;
no cut, bin edge, sample or estimator changed).
The second-filter matched check shows systematically higher e at the
shorter wavelength (median delta +0.013 to +0.051) that the quadrature
star subtraction does not remove, as expected if PSF circularization
(convolution) is not undone by subtracting the stellar <e^2>. The entry
therefore states assumption (6): the residual rms is filter- and
size-dependent, the size trend mixes intrinsic shape with the semimajor
segment definition and blends/trails, and 1049 has essentially no
AB 24-25 sources (n_gal=1, n_star=2), so pooled 24-25 is effectively
1062+1084. Per-field intrinsic rms differs (1084 higher). No numbers
were retuned.
