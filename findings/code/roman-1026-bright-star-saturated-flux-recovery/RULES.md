# muse_1026brightflux RULES - frozen 2026-12-13

Task: Bright Gaia DR4 stars (G<13) in the single program-1026 F146 exposure
(101.19905 s, 2026-10-23T04:04:01-04:05:45 UTC, exposure
r0102601001001001001_0001, 18 detectors) x Roman saturated-flux recovery:
L2 aperture growth curves vs Gaia-predicted F146 flux, frozen outlier
gates, unsaturated controls. Measurement entry only. Single-epoch limits
stated everywhere: this is ONE epoch, so a flux deficit cannot be separated
from intrinsic variability at that instant by timing; only the saturation
signature (DQ saturated pixels + aperture growth) is used, and no
variability, period or transient claim is made for any star.

Freeze statement: this file was written on 2026-12-13 BEFORE any Gaia DR4
query for this footprint, before any L2 pixel photometry for this task, and
before any flux ratio was computed. The only prior knowledge used is the
published sibling audit of this exposure (single 101 s epoch; catalogue
PSF F146 range 12.2-27.0 AB over S/N>=5 rows; code/muse_1026varnative) and
the Kepler-field saturation precedent (code/exoplanet/kepler/
06d_saturation_gaia.py, 14_pixel_check.py). No bright-star flux ratio for
1026 has been looked at. Any later change is a dated amendment below.

Machine: 1 computing worker; start a worker only while 1-min load <40,
NEVER at >=48 (rechecked before every launch in run_all.sh); nice -n 19
(no ionice on this macOS host; recorded); thread vars =1 set in
os.environ before numpy AND in shell. No git/PRs/submissions. Bucket and
ESA Gaia TAP are read-only public queries only, generic client name, no
personal details in any request. Raw L2/L4 files are fetched by range
requests / one at a time and deleted; only small cutout summaries retained.

House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"

Brief files: AGENTS_COMMON.md read on this host. progress-muse.md and
PLAN_BACKGROUND.md were glob-checked 2026-12-13 and do not exist on this
host (as recorded by every sibling muse_* agent); dedup here is by
program/observable (1026 x bright-star saturation) plus a Skydex index
program check (--program 1026).

## 1. Samples (frozen)

Gaia query: ESA TAP gaiadr4.gaia_source, cone radius 0.80 deg centred on
the 1026 target (282.25000, +38.33334) [covers the full detector bounding
box RA 281.700-282.804, Dec 38.061-38.654], phot_g_mean_mag < 20 for the
cone pull (bright sample and controls come from the same cone).
Canary first: a cone on Sirius (101.287, -16.717, 0.1 deg) must return
rows before the science cone is trusted; failure = Gaia NOT CHECKED and
no ratio is quoted.
Columns: source_id, ra, dec, pmra, pmdec, parallax, ref_epoch,
phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, ruwe (if present),
phot_variable_flag (if present). BP-RP = phot_bp - phot_rp where finite.

Proper-motion propagation: DR4 positions propagated to the Roman exposure
mid-epoch 2026-10-23T04:04:53 UTC (2026.81) using pmra/pmdec where finite,
else catalogue position. Matching radius frozen at 2.0 arcsec to the
nearest L4 catalogue row or, failing a catalogue row, to the detector WCS
projection (see sec.3).

BRIGHT sample B (primary): G < 13.0, inside a detector footprint
(catalogue match on that detector, or WCS pixel position inside
[60, 4028] x [60, 4028]), finite BP-RP in [-0.5, 3.5].
Bright stars failing the colour/footprint/isolation cuts are COUNTED and
listed as excluded with the reason, never silently dropped.

ISOLATION (frozen): a star is isolated if no other DR4 source with
G < 20 lies within 2.5 arcsec, and no other DR4 source lies within
8 arcsec with G < G_target + 3.0. Non-isolated stars are measured if
possible but excluded from the outlier table (sec.4).

CONTROL sample C (unsaturated calibrators, frozen): DR4-L4 matches within
1.5 arcsec with G in [16.5, 19.0], BP-RP in [0.0, 2.5], ruwe < 1.4 (where
present), phot_variable_flag != VARIABLE (where present), catalogue
warning_flags == 0, catalogue image_flags SATURATED bit (bit 1, value 2)
clear, sharpness in [0.3, 1.3] where present, isolated per above,
catalogue centroid >60 px from any detector edge, and zero DQ-SATURATED
(bit 1) pixels within 0.8 arcsec in the L2 stamp. From C, a deterministic
subsample of at most 8 per detector (seed 1026, sorted by source_id) is
measured on L2; the full C count and the calibration scatter are reported.
C is the "unsaturated controls" of the task: the prediction in sec.4 is
fit ONLY on C, so by construction the controls are unsaturated.

MID band M (reported, not a headline sample): G in [13.0, 16.5], same
isolation/colour rules, measured identically; used only to show where
recovery breaks down as a function of predicted magnitude.

## 2. L2 aperture growth (frozen)

For every B, C-subsample and M star: range-request cutout from the L2
_cal.asdf of its detector (code copied from code/lmc/calcut.py into this
folder as calcut.py/common.py, unedited except the docstring path),
converted to nJy/pixel with the file photometric conversion
(njy_per_dn = conversion_megajanskys * pixel_area * 1e15, as in calcut).
Stamp half-size: 90 px for B and M, 40 px for C.
Centroid: catalogue x_psf/y_psf of the matched row where present;
otherwise the WCS projection of the PM-propagated DR4 position.
Circular aperture fluxes (background-subtracted, background = median of
the annulus 70-85 px for B/M, 25-38 px for C; NaN pixels ignored,
DQ-flagged pixels NOT masked in the growth sum except DO_NOT_USE-bit
pixels are counted and reported separately) at radii in pixels:
[2, 4, 7.33, 12, 20, 30, 45, 65, 85] for B/M (clipped to those fully
inside the stamp), [2, 4, 7.33, 12, 20, 30] for C.
Recorded per star: growth curve F(r), F at R30 = 30 px (3.30 arcsec) as the
headline recovery aperture, F65/F12 growth ratio, DQ SATURATED pixel count
within 0.4 and 0.8 arcsec, DO_NOT_USE count within the largest aperture,
peak pixel, distance to stamp/detector edge, catalogue psf_flux and
aper08/aper16 fluxes and flags of the matched row.
Pixel scale used for arcsec conversions: 0.11 arcsec/px (7.33 px = 0.8 arcsec
as in the Kepler precedent).

## 3. Predicted F146 flux (frozen)

Fit on C only, using the L2 R30 aperture magnitude of the controls:
(F146_L2_R30 - G) = a + b*(BP-RP) + c*(BP-RP)^2, iterative 3.5-sigma
robust clipping (4 iterations, robust sigma = 1.4826*MAD), exactly the
06d_saturation_gaia precedent form. Predicted magnitude for any star:
G + a + b*(BP-RP) + c*(BP-RP)^2; predicted flux in the same nJy aperture
system. Flux-ratio recovery = F_L2(R30) / F_pred. Also reported:
catalogue-based ratio using aper16_flux with its own C-fit (a secondary
cross-check, never the headline).
Prediction validity gate (frozen): the C-fit residual robust scatter must
be <= 0.06 mag and the median C ratio in [0.97, 1.03] per detector-group
check; if this fails, ratios are reported as NOT CALIBRATED and NO outlier
is tabled. (Values are the frozen method gate, not tuned to 1026 results.)

## 4. Headline outlier gate (frozen) - flux-ratio outliers tabled ONLY if ALL pass

A bright star enters the entry's outlier table iff:
 (i)   in B (G<13), isolated, finite colour, measured on L2;
 (ii)  predicted F146 <= 15.0 mag (deep in the expected saturation regime
       for a 101 s exposure);
 (iii) recovery ratio F(R30)/F_pred < 0.80 (more than 20% of the predicted
       flux missing inside 3.3 arcsec);
 (iv)  saturation signature present: >=1 DQ-SATURATED pixel within
       0.8 arcsec of the centroid;
 (v)   growth signature: F(R65)/F(R12) > 1.15 (flux still being recovered
       outside the core, as expected for bleed/wings; R65 inside stamp);
 (vi)  prediction validity gate of sec.3 passes;
 (vii) no neighbour contamination: no other DR4 source with
       G < G_target + 1.0 within the R65 aperture (7.2 arcsec).
Stars failing any item are NOT in the outlier table; their measurements
(all B stars) are in the work tables bundle and summarised by counts and
by predicted-magnitude bins. A star passing (i)-(vii) is called a
"saturated-flux-recovery outlier (single epoch)": measured deficit +
saturation/growth signature. It is NOT called variable, and no cause
beyond the stated signature is asserted.

## 5. Controls (frozen)
- Unsaturated controls C: sec.1/3. Report n(C), n measured on L2,
  fit coefficients, residual scatter, median ratio, and the fraction of C
  with ratio < 0.80 (expected ~0; reported honestly whatever it is).
- Displaced/negative control: the same B-star L2 apertures re-measured at
  positions shifted by +20 arcsec in Dec (same detector, where inside),
  and the same Gaia cone matched to catalogue rows shifted by 60 arcsec:
  both must give ~no matched bright sample / background-level shifted
  fluxes. Counts reported.
- Split control: C-fit repeated on even/odd detector halves; coefficient
  and scatter differences reported (single exposure, so this is a
  detector-systematics check, not a time split).

## 6. Planted test (frozen)
A synthetic stamp (known total flux, Gaussian core saturated to a plateau
with a one-sided bleed column, Poisson-free noiseless + background) is run
through the identical aperture-growth code: the unsaturated synthetic must
recover its input flux within 2% at R30, and the saturated synthetic must
show ratio < 0.80 at R30 with F65/F12 > 1.15 (i.e. the gate logic fires on
a planted saturated star and does not fire on a planted clean star).
Result reported before any real outlier is tabled; if the planted test
fails, the pipeline is fixed and re-planted, and the failure is recorded.

## 7. Outputs / draft (frozen)
- Figure(s) VIEWED by the agent: (a) recovery ratio vs predicted F146 for
  B+M+C with gates; (b) growth curves for gated outliers + median control
  growth; (c) L2 stamps (data + DQ) for each gated outlier and for two
  controls, capped at the gated list (cap 12 stamps; truncation stated).
- Draft entry in skydex/muse_1026brightflux/<id>/ with claim: and
  reproduce: naming every staged file, images.figure set, single-epoch
  limits stated in claim, summary, Measured and Left out; staging limits
  stated (<=95 files, <4 MB total, <=500 KB/file, <=150 KB/image,
  short_description <=120 chars).
- Staging script with if-grep-then-exit-1 leftover-path test, proven by a
  planted bad file in a scratch dry run; offline validator
  (scripts/check_finding.py --offline in a scratch Skydex checkout) exit 0.
- HANDOFF.md kept current in work/muse_1026brightflux/. No git/PR.

## Amendments
- A2 (2026-12-13, counts only - Gaia cone/catalogue counts, no L2 flux or
  flux ratio had been measured): the in-footprint mid band M contains 727
  stars (G 13-16.5), too many for half-90px stamp measurement of every
  one. M is therefore measured on a deterministic stratified subsample:
  isolated, finite-colour, in-footprint M stars, at most 60 per
  predicted-band bin (G 13-14, 14-15, 15-16.5), seed 1026. The full M
  count (727 in footprint) is still reported. B (66 in footprint) and the
  C subsample (141) are measured in full as frozen.
- A3 (2026-12-13, design correction recorded openly): the sec.5 displaced
  (+60 arcsec) Gaia-to-catalogue match count in 00_gaia.py used ALL
  catalogue rows; with ~161k deep rows the all-row match probability is
  of order unity and the count is uninformative (the raw count was
  computed and is retained in gaia_counts.json). The reported displaced
  negative control is the corrected count: displaced bright Gaia
  positions (G<13, in footprint) matched within 2 arcsec to catalogue
  rows with aper16 AB < 17 only, computed in 03_ratios.py. No bright-star
  flux ratio had been looked at when this correction was made.
- A4 (2026-12-13, QA correction BEFORE the entry was finalised; the v1
  catalogue-centred B/M measurements and their ratios are superseded and
  retained in work as l2_growth_v1.csv): viewing the L2 stamps showed the
  aperture centre (catalogue x_psf/y_psf, frozen in sec.2) offset from the
  bright saturated core for most B stars. The numerical check: the
  Gaia-position polynomial projection (fit per detector to catalogue
  rows, 00_gaia.py) differs from the matched catalogue centroid by a
  median 0.12 px for unsaturated controls but a median 12.9 px (90th
  percentile 17.2 px) for B stars - the catalogue PSF centroid of a
  saturated star is pulled off its core, while the sky position is not.
  Correction: B and M stars are re-measured (02c_remeasure.py) with the
  aperture centred on the Gaia PM-propagated polynomial projection,
  detector assigned by that projection; C measurements are unchanged
  (their catalogue-poly offset is <0.36 px, negligible at R30). All
  frozen thresholds (sec.3 validity, sec.4 gates) are unchanged and are
  applied only to the re-measured values in 03_ratios.py. The v1 outlier
  list (60 stars at catalogue centres) is NOT used anywhere in the entry.
- A1 (2026-12-13, before any L2 flux was measured): the copied calcut.py
  in code/muse_1026brightflux/ adds an in-memory DQ-block cache keyed by
  bucket key (identical returned arrays; avoids re-fetching the whole DQ
  block for every cutout on the same detector), and its docstring path was
  removed in the copied common.py. No science change. No 1026 flux ratio
  had been looked at when this amendment was made.
(dated amendments appended here with reason, and whether data had been
looked at, before any amended cut is applied.)
