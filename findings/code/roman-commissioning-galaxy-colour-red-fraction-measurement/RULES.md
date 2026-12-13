# muse_quench — frozen rules

Date frozen (v1): 2026-12-12 (UTC). Written BEFORE any colour histogram,
colour-magnitude distribution, separator, or red fraction was computed for
this entry. The only data inspected before this file was written: the
Skydex index (novelty gate, below), the faintcounts catalogue schemas and
its frozen morphology thresholds, and per-filter presence/area tables.
No quench colour was looked at.

## Topic and naming (frozen)
Galaxy colour bimodality / colour-selected red fraction vs magnitude in
the Roman commissioning deep fields 1049 (COSMOS), 1062 (EDFS) and 1084
(PFAC). The measured quantity is named "colour-selected red fraction"
throughout. It is NOT a physically identified quiescent fraction: a red
observed-frame colour can be produced by an old/passive population, by
dust reddening of a star-forming galaxy, by redshift moving spectral
features through the bands, or by an obscured AGN, and these are
degenerate in two-band catalogue colours alone. No age, metallicity,
specific star-formation rate, or quenching claim is made from colours
alone. This degeneracy statement appears in the entry itself.

## Novelty gate (done first, 2026-12-12, before step-zero)
Skydex index work/skydex_index (commit 70f1cc9f54a659af77409a2a2d03c6a0bfca5beb,
769 findings) grepped for quiescent / bimodal / red-fraction / galaxy-colour:
no prior entry measures a galaxy colour bimodality or a red fraction vs
magnitude. Nearest distinct entries, checked by their own stated scope:
- roman-commissioning-faint-galaxy-counts: number counts vs magnitude with
  explicitly NO colour cut on the primary sample (its RULES.md).
- roman-commissioning-red-compact-source-search-limits: extremely red
  POINT sources (compact/obscured-AGN-like), morphology-selected.
- roman-commissioning-pfac-photoz-validation-limits: colour photo-z
  validated on DESI in 1084; no bimodality separator, no red fraction.
- Clusters / red-sequence searches measure overdensities around red
  sequences in apertures; no field-galaxy red fraction vs magnitude.
Conclusion: not a duplicate. Proceed. (Re-checked against the staged
entry names in skydex_repo/findings/ at drafting time.)

## Catalogue and galaxy sample (frozen)
- Input catalogues (read-only reuse, other agents' files not edited):
  work/muse_faintcounts/cat/sources_dedup_<prog>.parquet — pooled per-filter
  median clusters matched to F158, 1.5 arcsec greedy dedup, built by
  code/muse_faintcounts/01_build.py + 01b_dedup.py from the public L3
  sky-cell L4 catalogues in work/highz/cat/<prog>/. Rebuilding that pooled
  catalogue is out of scope here; the reproduce block states the scripts
  in that bundle that rebuild it.
- Galaxy sample (frozen, same numeric cut as faintcounts Amendment A1,
  calibrated there on bright sources before any counts): sn158 >= 5,
  17.0 <= m158 <= 27.5 (m158 = kron-flux AB, aper08 fallback, as built),
  median pf158 == 0, r50158 >= 0.15 arcsec, fwhm158 >= 0.22 arcsec,
  kron_psf_ratio >= 1.25. image_flags are NOT a rejection (project lesson).
  No colour cut is applied to the galaxy sample itself.
- Colours are kron-flux AB colours: colour(a-b) = m_a - m_b =
  -2.5*log10(kronflux_a / kronflux_b), error propagated from kron_e in
  quadrature (in mag: 1.0857 * sigma_flux/flux per band, added in quadrature).
  Primary colour per field (frozen now, widest baseline whose two bands
  both cover the field at comparable area per the faintcounts
  multifilter summary):
  - 1049: F062-F158 (only F062+F158 present in 1049).
  - 1062: F062-F158 (F062 area 0.7303 vs F158 0.7301 deg2).
  - 1084: F106-F184 (no F062 in 1084; F106 1.4897 / F184 1.5014 deg2,
    vs F087 only 0.4038 deg2).
  Primary colours differ between 1084 and the other two fields; red
  fractions are therefore NOT directly comparable between 1084 and
  1049/1062 as physical quantities, and the entry says so.
- Colour-measurable (primary fractions): galaxy sample AND both colour
  bands have kron flux > 0 with S/N >= 5 per band. A looser S/N >= 3
  version is a stated sensitivity diagnostic only.
- Secondary colours (diagnostics, same separator algorithm):
  1062: F106-F184, F087-F158, F106-F158. 1084: F087-F184, F106-F158,
  F129-F184. 1049: none (no other bands present).

## Step-zero and the frozen separator (frozen algorithm, run before fractions)
Step-zero is aggregates only: colour histograms of the bright,
high-S/N subset. It runs BEFORE any fraction vs magnitude is computed.
- Step-zero sample: galaxy sample, m158 in [20.0, 24.0], S/N >= 10 in
  both colour bands, colour in [-2, 5].
- Histogram: 0.1 mag bins over [-2, 5], smoothed with a centred 3-bin mean.
- Peaks: peak1 = highest smoothed bin. peak2 = highest smoothed bin at
  least 0.8 mag (8 bins) from peak1. Valley = minimum smoothed density
  strictly between peak1 and peak2.
- Bimodality declared (per colour) iff valley density <= 0.70 *
  min(density at peak1, density at peak2). Threshold 0.70 frozen now.
- Separator: if bimodality declared, separator = centre of the valley
  bin. Otherwise separator = the equal-responsibility crossing of a
  2-component 1-D Gaussian mixture (EM, initialised at the 25th/75th
  percentiles, sigma floored at 0.05 mag, 200 iterations max) fitted to
  the same step-zero sample; the GMM is also reported as a diagnostic
  whenever bimodality is declared. Fractions are still reported in the
  non-bimodal case, flagged as a colour-selected split at a GMM crossing,
  not as two populations.
- Freeze: after step-zero runs, 01b_freeze.py copies the resulting
  separators + bimodality flags into thresholds.json and a dated
  amendment is appended to this file. 02_fractions.py reads only
  thresholds.json. No separator is adjusted after fractions are seen.

## Fractions vs magnitude (frozen)
- Magnitude axis: m158 (kron AB), 0.5 mag bins, edges 20.0..26.5.
- Per field and bin: N_gal (galaxy sample), N_col (colour-measurable),
  N_red (colour >= separator; redder = larger blue-minus-red-band mag),
  red fraction f = N_red/N_col, 1-sigma binomial error sqrt(f(1-f)/N_col),
  and a Wilson 95% interval in the table.
- A bin is "headline reliable" iff N_col >= 100 AND the faintcounts
  catalogue-level galaxy completeness at that bin centre (their
  inject_<prog>.csv, gal kind) is >= 0.30 AND the empirical
  colour-measurable fraction N_col/N_gal in that bin is >= 0.30.
  Other bins are tabulated, greyed in figures, and excluded from
  headline statements. No bin edges or thresholds change after seeing
  fractions.
- Completeness stated three ways: (a) empirical N_col/N_gal per bin;
  (b) faint galaxy completeness reused read-only from faintcounts
  injections (catalogue level only, pixel detection not modelled there
  either); (c) a colour-recovery injection here (03_inject_colour.py):
  bright galaxies (20<=m158<=24, step-zero colour S/N>=10 sample)
  split by the frozen separator into red/blue templates, fluxes scaled
  to a grid of true m158 keeping each template's colour, errors
  resampled from real sources in the same field/band within +-1 mag,
  observed flux = true + Normal(0, err); recovery = both bands S/N>=5.
  >=2000 trials per (field, kind, mag). If red-template recovery is
  materially below blue at faint mags, the red fraction there is
  labelled a lower bound (red/blue drop out of the BLUE band first).
  This injection is catalogue-level only; pixel detection/deblending
  are not modelled (stated).

## Controls (frozen)
- Colour shuffle: within each field, shuffle colours among
  colour-measurable galaxies across ALL magnitudes (seed 20261212,
  500 realisations), recompute f vs mag each time. The shuffled f vs mag
  is flat at the field-mean fraction by construction; the real-vs-shuffled
  slope comparison shows the magnitude trend is in the colour-magnitude
  association, not an artefact of binning/separator choice. (Shuffling
  within a mag bin would leave f unchanged and is not used.)
- Per-field splits: RA-median and Dec-median halves of each field;
  fractions in grouped bins 20-22, 22-24, 24-26 where N_col >= 100 in
  the half. Half-to-half differences are reported against binomial errors.
- Secondary colours: same fractions table per secondary colour with its
  own step-zero separator; consistency of the sense of the trend only,
  no cross-colour numerical equality claimed (different baselines/redshift
  sensitivity).

## What is not claimed / not checked (frozen expectations)
- No quiescent/age/metallicity/SFR claim (bands differ per field and
  dust/redshift are degenerate with age in two colours).
- No redshift is measured; fractions are apparent-magnitude fractions
  in each field's colour.
- No single-date or single-visit source is claimed, so the
  latent(persistence)-image test for single-date claims is not
  applicable to any individual object; stated in the entry.
- Known-object/catalogue checks: not applicable to a population
  fraction measurement (no individual candidates); stated as not checked
  with reason, rather than omitted.
- Cosmic variance between single pointings is not modelled.

## Draft limits and credit (frozen)
- House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
  out by Muse Ember 1.1 (AI agent) on the public products".
- Stage at most 95 files and <4 MB total, <=500 KB per file, <=150 KB per
  figure; claim:/reproduce:/images complete; planted-bad-file proof for
  the leftover-path test (grep-before-sed form); offline validator
  (skydex_repo/scripts/check_finding.py --offline) exit 0 on the staged
  entry. No git/PR/publishing by this agent.

## Amendments
- A1 (to be appended after step-zero, before fractions): the frozen
  separator values and bimodality flags per colour, copied from
  thresholds.json by 01b_freeze.py.

## Amendment A0a (2026-12-12, after first step-zero run, BEFORE freeze and BEFORE any fractions)
First step-zero implementation bug, found from its own output before any
fraction was counted: peak2 was defined as the global smoothed maximum at
least 0.8 mag from peak1, which for a unimodal distribution with a red
tail lands on the shoulder of peak1, so the "valley" between the peaks is
the endpoint and valley_ratio is identically 1.000 for every colour
(stepzero.log v1, preserved in work/muse_quench/stepzero_v1.log).
Correction, frozen now before rerunning step-zero: peak2 must be a LOCAL
maximum of the smoothed histogram (greater than or equal to both
neighbours), at least 0.8 mag from peak1, with density at least 20% of
peak1 (excluding tail noise wiggles); the valley is the minimum strictly
between the two peaks. All other frozen elements unchanged (0.1 mag bins,
3-bin smoothing, valley_ratio <= 0.70 bimodality rule, GMM-crossing
fallback when not bimodal, step-zero sample). No separator from v1 is
used; thresholds.json is written only from the corrected rerun.

## Amendment A1 (2026-12-12, after step-zero, BEFORE any fractions)
Step-zero (01_stepzero.py) run under the frozen algorithm above; separators frozen by
01b_freeze.py into thresholds.json. Fractions code (02+) reads only thresholds.json.
- 1049 F062-F158: separator 1.273 mag (gmm_crossing), bimodal=False (no qualifying second local peak; single peak at 0.85 mag), GMM mu 0.88/1.52 w 0.44/0.56 crossing 1.273, n=19979
- 1062 F062-F158: separator 1.768 mag (gmm_crossing), bimodal=False (no qualifying second local peak; single peak at 1.05 mag), GMM mu 1.12/1.82 w 0.55/0.45 crossing 1.768, n=84287
- 1062 F106-F184: separator 0.807 mag (gmm_crossing), bimodal=False (no qualifying second local peak; single peak at 0.25 mag), GMM mu 0.48/0.81 w 0.71/0.29 crossing 0.807, n=96485
- 1062 F087-F158: separator 1.341 mag (gmm_crossing), bimodal=False (no qualifying second local peak; single peak at 0.45 mag), GMM mu 0.71/1.34 w 0.65/0.35 crossing 1.341, n=96550
- 1062 F106-F158: separator 0.991 mag (gmm_crossing), bimodal=False (no qualifying second local peak; single peak at 0.25 mag), GMM mu 0.42/0.99 w 0.73/0.27 crossing 0.991, n=105669
- 1084 F106-F184: separator 0.868 mag (gmm_crossing), bimodal=False (no qualifying second local peak; single peak at 0.25 mag), GMM mu 0.47/0.87 w 0.71/0.29 crossing 0.868, n=156588
- 1084 F087-F184: separator 1.268 mag (gmm_crossing), bimodal=False (no qualifying second local peak; single peak at 0.55 mag), GMM mu 0.72/1.28 w 0.52/0.48 crossing 1.268, n=50074
- 1084 F106-F158: separator 1.047 mag (gmm_crossing), bimodal=False (no qualifying second local peak; single peak at 0.25 mag), GMM mu 0.45/1.08 w 0.73/0.27 crossing 1.047, n=165584
- 1084 F129-F184: separator 0.597 mag (gmm_crossing), bimodal=False (no qualifying second local peak; single peak at 0.25 mag), GMM mu 0.37/0.60 w 0.84/0.16 crossing 0.597, n=166519
