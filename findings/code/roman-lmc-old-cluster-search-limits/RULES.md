# muse_oldclusters - frozen rules (written before any density maxima for this search)

Frozen: 2026-12-12 (before computing any density map or peak list for the old-cluster search).
Amendments below must be dated; none may be added after seeing a candidate list without stating what had already been seen.
Read-only source work: work/muse_lmcclusters/RULES.md and HANDOFF.md (young-cluster boundary).

## Question and boundary vs wave 5
Old/red point-source density clusters in the Roman LMC field (program 1018) that do NOT
match a catalogued LMC cluster. Complement of muse_lmcclusters (wave 5): that search used
channel B = bright sources mag<=20.5 as a single-band substitute for a blue/young lever and
its primary all-source channel. This search uses disjoint magnitude channels (below) that
exclude the bright upper-main-sequence lever, so a survivor here is not a re-detection of the
wave-5 bright channel by construction (overlap is recorded per merged group vs wave-5 list).
Distinct from muse_gc (external-galaxy GC systems) and muse_satclumps (deep fields).

## Single-band limitation (stated, not hidden)
Program 1018 is F146 only (865 exposures, all F146; inventory in wave-5 RULES/sample_summary).
There is NO colour information, so no red colour cut can be measured in these data.
"Old/red" is therefore implemented as a frozen single-band magnitude proxy, distinct from the
young search: an old population has no bright blue upper main sequence, but many faint
turn-off/subgiant/lower-RGB stars and a modest number of mid-brightness RGB stars.
Any survivor is a density candidate only; an "old cluster" reading must rest on pixel
morphology, the absence of a bright (mag<=20.5) excess of wave-5 type at its centre, and the
known-cluster catalogue - never on a Roman colour. Colour-shuffled control: NOT APPLICABLE,
stated here and in any draft.

## Sample (frozen; copied helper, same cuts as wave 5 for comparability)
- Primary: date-A (d0) linked reference catalogues work/lmc/lc/wfiNN_d0_ref.parquet,
  18 detectors (built by earlier LMC work, read-only). Date-B (d1) catalogues used only as
  independent confirmation density at candidate centres (wave-5 amendment A1 rationale:
  pooled d0+d1 dedup at 0.5 arcsec non-uniformly inflates density; d0-only primary).
  Areas covered only on date B are NOT searched (limitation).
- Point-source cuts (frozen): psf_flux_err>0, SNR>=10, F146 mag=31.4-2.5log10(psf_flux)<=22.5,
  0.35<=sharpness<=1.10. is_extended NOT a cut (crowded field; recorded per candidate if
  available); image_flags not used (OTHER_BAD_PIXEL lesson).
- Channels (frozen, disjoint, distinct from wave-5 B=mag<=20.5):
  F (primary old/faint): 20.5 < mag <= 22.5.
  M (secondary old RGB): 18.5 < mag <= 20.5.
  Counts expected from wave-5 sample_summary distributions only (no peaks seen):
  d0 cut 1,452,904; bright mag<=20.5 273,045; hence F ~1.18M, M ~0.21M by subtraction.

## Coverage and statistic (frozen, same geometry as wave 5)
Tangent plane about (80.5,-69.5); 2-arcsec grid over pooled d0 bounding box.
Coverage mask = cells with >=1 pooled reference source, dilated 3 cells.
Usable only if covered fraction inner disk >=0.85 and annulus >=0.70.
Scales R = 15,30,60 arcsec. N_in disk(R); N_ann annulus 1.5R-3R.
Background B = N_ann*(A_in_cov/A_ann_cov) from mask convolutions.
Excess E=N_in-B; S=E/sqrt(B*(1+A_in_cov/A_ann_cov)).
Field gradient handling (frozen statement): the 1.5R-3R annulus estimates the local field
at each position (not a global mean), covered-area ratios correct for footprint holes, and the
primary control (below) randomises positions only within 240x240 arcsec blocks so the
large-scale bar gradient and coverage are preserved while <240 arcsec clustering is destroyed.
Known limitation: a steep gradient across the annulus itself biases E; this is exactly what
the block-shuffle control measures, and real counts are reported against it at every threshold.
Thresholds (frozen): F: S>=7 and E>=40. M: S>=6 and E>=12. All scales/channels.
Peaks = local maxima of S (maximum filter diameter 2R). Merge across scales/channels by
descending S, suppress within 60 arcsec. Merged above-threshold list is complete; no top-N cut.

## Controls (frozen)
1. Block-shuffle: positions uniform within own 240x240 arcsec block (magnitudes travel), 4 seeds.
2. Magnitude-shuffle: permute magnitudes among all d0 positions, 3 seeds, rerun F and M.
   Tests whether faint/mid sources cluster beyond the overall point-source distribution.
Report real vs control peak counts per channel/scale in the draft/table.

## Injections (frozen)
Into a block-shuffled catalogue (seed 99): Gaussian sigma=R/2 truncated 3sigma.
F: N_inj {40,80,160,320}; M: N_inj {10,20,40,80}; R {15,30,60}; 20 trials each at random
covered positions. Recovery = frozen threshold met at nearest grid point. Catalogue-level only.

## Positive control (frozen method)
(a) All SIMBAD-cone clusters (below) inside d0 coverage: compute F and M annulus densities
(KDTree, no mask correction, as confirmation statistic) at each catalogue position at
R=15/30/60; report fraction exceeding frozen S/E and the ranks.
(b) Named historically old/intermediate-age LMC globulars expected in/near the field -
NGC 1783, NGC 1916, NGC 1928, NGC 1939, NGC 1978, NGC 2005, NGC 2173, NGC 2210, NGC 2257 -
queried by name in SIMBAD; those inside coverage are reported individually (recovered if
F or M exceeds frozen threshold within 60 arcsec of catalogue position, or a merged peak
lies within 120 arcsec). Ages are literature labels for these named systems, not measured here.

## Known-cluster exclusion (frozen; queries actually run, failures = not checked)
SIMBAD TAP (Harvard mirror) cone 0.9 deg on (80.5,-69.5), otype IN (Cl*,ClG,ass);
control must return OGLE-CL LMC 370. Flag KNOWN if a catalogued cluster within 120 arcsec
of merged centre (name/separation recorded); 120-300 arcsec recorded as nearby, not auto-excluded.
VizieR Bica et al. 2008 J/ApJS/179/97 attempted (direct + TAP where feasible); failure recorded
as not checked by that route. Per-candidate separations from the cone list.

## Confirmation and pixel verification (frozen)
Date-B confirmation: for each merged group, d1 catalogue density in its own channel at its
own R (KDTree annulus, no mask correction): PASS if d1 S>=3 and d1 excess>0.
Pixel verification: every merged group gets an L3 F146 sky-cell cutout (preview PNG per cell
for all groups; full coadd cutout for any group passing catalogue+confirmation checks and for
the top positive-control examples), one cell at a time, file deleted after use, 1 worker.
Classify each: known cluster / old-cluster candidate / chance field fluctuation /
artefact (bright-star spikes, saturation, coverage or cell edge, margin<30 arcsec flagged).
A candidate may be drafted ONLY if ALL hold: above frozen threshold; not KNOWN (<=120 arcsec);
d1 confirmation PASS; pixel cutout shows a concentrated cluster at centre (not empty field,
single star, or edge artefact); Skydex index (match.py, 120 arcsec) shows no cluster entry
(individual variable-star table rows in this dense field are noted, not counted as a match).
Latent-image test: NOT APPLICABLE - multi-visit coadds (>=200 exposures, two dates) of a
cluster-scale overdensity, no single-date/single-visit faint source claimed; stated in draft.

## Skydex / novelty and draft rule
Check Skydex index (work/skydex_index) via code/skydex/match.py at each surviving candidate.
Credit: Muse Ember 1.1 ONLY (per wave-6 brief for this agent), overriding the three-name line.
Limits: <=95 files, <4 MB total, <=500 KB per file, <=150 KB per cutout/image; staging script
must fail if exceeded; planted bad-file proof of leftover-path grep; offline validator run;
no publishing/PR/submission.
If >=1 candidate passes all frozen checks: draft candidate entry in skydex/muse_oldclusters/.
Else: draft scoped limits entry stating coverage, single-band limitation, real vs control
counts, injection recovery, positive-control recovery, and per-object classification.

## Amendments
(none yet)
