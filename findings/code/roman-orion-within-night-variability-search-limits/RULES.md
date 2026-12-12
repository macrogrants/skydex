# muse_orionvars RULES frozen 2026-12-12T20:35Z before survivor inspection
Written after step-zero inventory of metadata only (program/exposure lists, irvar
HANDOFF and RULES text, keys.tsv counts). No per-source repeat-flux ratio or
candidate list had been computed or looked at when frozen.

Novelty boundary: irvar (code/irvar, work/irvar/HANDOFF.md, PR840) searched Roman
2026 vs archival surveys 1998-2020 for changes of 1.5 mag or more, all channels,
with displaced controls, injections, pixel and latent checks. Orion result: one
confirmed deep dimmer 2MASS J05345802-0537587. That search is NOT repeated here.
Trapezium work is Gaia geometry, not variability. Theta1 Ori A-E are saturated in
every Roman exposure (figure README) and excluded from flux variability.
DISTINCT scope: variability WITHIN Roman 2026-10-08 Orion data only, same-filter
repeats spanning minutes (3-subexposure triplets) to hours (mosaic overlaps and
program 1028 F146 epoch). irvar carried a max/min 1.5 shortvar label but never
selected on it nor ran controls or injections on it.

Data: program 1083 Orion mosaic 2026-10-08, 8 pointings x 5 filters x 3
subexposures x 18 detectors = 2160 L4 catalogues, on disk read-only in
work/irvar/l4/orion with master and det tables in work/irvar/master.
Program 1028 F146 imaging epoch at target 83.81875,-5.387224: 2 exposures
2026-10-08T20:24:06 and 20:32:52 UTC, 36 L4 catalogues in bucket
roman/public/1028/L4/r0102808009 prefix. Program 1083 RA303 field out of scope.
No archival comparison. No grism or prism modes.

Frozen quality cuts: detection usable if psf_flags==0, finite psf_flux>0 and
psf_flux/psf_flux_err>=5. No image_flags veto except SATURATED rule below;
OTHER_BAD_PIXEL cost measured and reported, not used as veto.
Source-filter usable: n_usable>=3, or n>=2 including a 1028 detection (F146 only);
median S/N>=20; SATURATED in under 50 percent of detections in that filter.
First-exposure trailing check: aggregate per subexposure-number (_0001,_0002,_0003)
FWHM, sharpness and ensemble median log-flux reported; if _0001 ensemble offset
exceeds 0.05 mag vs later subexposures, flag it and give sensitivity count without
_0001 as a dated amendment.

Frozen metric: dm_range = max-min of AB mag from psf_flux within one filter.
Ensemble sigma_pair: per filter and per 1-mag bin of median AB mag, robust
1.4826*MAD scatter of pairwise dm between repeat detections of same source.
PASS rule: dm_range>=0.50 mag AND dm_range>=6*sigma_pair(bin) AND n rule above.
YSO-interest subset frozen: median F106-F213>=1.0 mag, labelled red subset; main
sample is all usable point sources; no other colour cut selects passers.
Trapezium A-E positions from figures/orion_trapezium/stars.csv reported for
saturation status only.

Controls frozen: (1) displaced positions +10 arcsec Dec, identical cuts;
(2) scrambled ensemble: fluxes permuted across sources within same exposure and
magnitude bin, 3 scrambles seed 20261212; (3) injections: random 2 percent of
usable source-filters seed 20261212, one detection scaled by plus/minus 0.3, 0.5,
1.0 mag, recovery vs amplitude and magnitude; (4) positive controls: irvar
consensus objects J05345802 and V2455 Ori within-night dm_range reported
(null expected, stated plainly).

Verification frozen: pixel-verify every passer (if over 50, top 50 by
dm_range/sigma, truncation stated): forced aperture on L2 cutouts must reproduce
dm_range within 0.3 mag and same sign else FAIL artefact. Latent test for every
brightening passer: same detector and pixel in preceding 1-2 exposures checked
for saturated or AB<17 star via L4/L2; absent in _0001 present in _0002/_0003 at
same sky position is latent signature; verdict per passer. Catalogue checks:
SIMBAD/VSX controlled mirrors, Skydex index read-only, TNS mirror only if
transient-like; dates recorded, failures as not checked. No submissions anywhere.
Any draft: Muse Ember 1.1-only credit per progress-muse.md wave rule; staging
limits at most 95 files and under 4 MB with fail-if-exceeded script.

Machine: 1 worker, nice -n 19 ionice -c3, thread env vars =1 before numpy import,
load gate under 27 per launch and nothing at 32 or above, under 20 GB own folders.
Read-only reuse of work/irvar; edits only in own three muse_orionvars folders.

Amendments: none yet.

Amendment A1 (2026-12-12, after frozen selection was run; no cut changed):
The scrambled control as frozen permuted magnitudes across sources within a
1-mag bin and same exposure. That destroys source identity and injects up to
~1 mag differences by construction (138k passers), so it is not a valid null
for dm_range and is NOT used for inference. It is retained in the log as a
record of the flaw. Replacement control (same pass cuts, no new threshold):
ensemble bootstrap - for each quality group, draw n mag deviations with
replacement from the pooled deviations (det mag minus source-filter median mag)
of all quality detections in the same filter and 1-mag bin, recompute dm_range,
apply frozen pass rule; 3 bootstraps seed 20261212. Groups are exchangeable
within bin under the null of no source-specific variability beyond the pooled
repeat-scatter distribution.
