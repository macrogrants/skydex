# muse_kepcolvar RULES -- frozen BEFORE any delta-colour selection

Date frozen: 2026-12-13 21:52 UTC (kurn clock).
Written after novelty check and audit only (00_audit.py: schemas, counts,
exposure epochs, and within-visit repeat-pair scatter). No per-source
cross-epoch colour, delta-colour, or survivor statistic had been computed
at freeze time. Later changes only by dated amendment with reason; no
amendment may loosen a gate after seeing passers.

## Novelty gate (checked first, 2026-12-13) -- PASS with scope correction
- muse_deepcolvar (wave 13, concurrent): cross-epoch delta-colour census
  in deep fields 1049/1062/1084 only. This task is the Kepler-tile
  remainder and does not recount those fields.
- Kepler tile proper is program 1087 (314 cones, 145.5 deg2 at least once):
  bucket audit shows every 1087 key is F146 only (988 on-disk F146 L4
  catalogues; obj.parquet 11,205,030 rows, single Roman filter F146).
  A Roman delta-colour between epochs is therefore impossible inside
  1087 alone: the two-filter denominator is zero by construction.
  This is stated as a limitation everywhere, not hidden.
- Overlapping multi-filter coverage of the same sky exists in program
  1043 (main pointing RA 294.32 Dec +46.39, inside the 1087 cone union;
  diff1007 census: shared 1007/1043/1087 region 4.66 deg2). Program 1043
  main visits give 3 epochs (2026-09-20, 2026-10-23, 2026-11-15) in
  F062 and F158 with 4 undithered repeats per epoch-filter. That overlap
  sub-tile is the searchable Kepler-tile colour sample in this task.
- Program 1007 (single night 2026-11-14/15, one 5-min visit per
  pointing-filter) and program 1085 (single-night visits in the CT1
  index listing) cannot give cross-epoch colours; excluded from the
  primary search, stated here.
- Prior 1043 work is achromatic (pixel differencing appear/vanish in
  diff1007; catalogue nuclear/point-source brightness variability by
  Hendrik et al. on Skydex): none selects on (mag_A - mag_B) changing
  between epochs. muse_photrepeat (PR1017) calibrates deep-field repeat
  scatter; muse_zpdrift (PR1046) and muse_zpconsist (PR864) bound
  zeropoint systematics below 0.02 mag. None is a Kepler-field
  delta-colour census.

## Question (frozen)
Which Roman point-like sources in the Kepler-field overlap sub-tile
(program 1043 main pointing, inside the 1087 footprint) have an
F062-F158 colour that changes between the 3 epochs by far more than the
measured repeatability and systematics floors, survive pixel checks in
both filters at both extreme epochs, and are not explained by a Gaia
DR4 variable match or a SIMBAD counterpart? Headline is an
UNKNOWN-OBJECTS table (measured quantities only, no class claim).

## Samples (frozen, on-disk only, no bucket downloads for catalogue stage)
- 1087 audit only: keys.tsv filter counts + obj.parquet metadata
  (11,205,030 rows). No colour search possible (F146 only).
- 1043 primary: L4 catalogues on disk at work/diff1007/cat1043/
  (read-only reuse, nothing edited there): 24 exposures = epochs 0,1,2
  x filters f062,f158 x 4 repeats, 18 detectors each (432 files).
  Epoch MJD spans: E0 61303.41-61303.43, E1 61336.92-61336.94,
  E2 61359.31-61359.33. Primary colour C = mag(f062) - mag(f158).
- Other 1043 dates/filters (17 dates exist in the program) are NOT
  searched; stated limitation. Cross-epoch source identity by sky
  position (0.5 arcsec clustering/matching, below).

## Detection cuts (frozen, applied before any colour statistic)
Per detection row: psf_flux > 0 finite; sn = psf_flux/psf_flux_err >= 10;
is_extended == False; psf_flags == 0; edge >= 20 px (from x_psf/y_psf
against 4088 px detector extent); NO image_flags cut (OTHER_BAD_PIXEL
lesson); fraction kept with image_flags != 0 reported (audit: 0.5001).
mag = 31.4 - 2.5 log10(psf_flux); magerr = 1.0857 psf_flux_err/psf_flux.
Within (epoch,filter), detections across the 4 undithered repeats are
clustered at 0.5 arcsec into epoch-filter sources (n >= 2 kept, else
dropped); epoch-filter mag = median of cluster mags, med_kerr = median
of k(mag)*magerr. Master sources are epoch0-f062 clusters; every other
epoch-filter cluster is attached within 0.5 arcsec. A source may enter
via epoch0 f062 only (stated completeness limit).
Source-level: median mag in EACH primary filter within [18.0, 26.5];
median nn_distance >= 1.5 arcsec; >= 2 usable epochs (each primary
filter has >= 2 kept detections of the source in that epoch).

## Error model (frozen; floors measured in audit before freeze)
Audit repeat pairs (consecutive undithered repeats, matched <0.5 arcsec,
same epoch/filter/detector): 632,950 pairs. Robust sigma_z of
dmag/sqrt(err1^2+err2^2) by mag bin (max over f062/f158, floored at 1.0):
  17-18: 9.659   18-20: 5.555   20-22: 2.267
  22-24: 1.323   24-26: 1.078   26-28: 1.00 (floor)
Per epoch-filter: sigma_stat = 1.2533 * median(k(mag_i)*magerr_i)/sqrt(n);
sigma_ef = sqrt(sigma_stat^2 + 0.025^2). The 0.025 mag per epoch-filter
floor exceeds the zpdrift within-visit drift bound (0.0188 mag, 1084)
and zpconsist colour offsets (<0.02 mag); not tuned on survivors.
C_e = magA,e - magB,e; sigma_C,e = sqrt(sigma_A,e^2 + sigma_B,e^2);
D = max C_e - min C_e over usable epochs; S = D / sigma_D for the
achieving pair.

## Frozen catalogue screen (ALL required for a screen passer)
1. >= 2 usable epochs; 2. every usable epoch sigma_C,e <= 0.12 mag;
3. D >= 0.35 mag; 4. S >= 6; 5. source-level cuts above.
Record per passer: per-epoch colours/sigmas/mags/n, D, S, extreme
epochs, median nn, image_flags fraction. Nothing below the screen is
promoted; near-misses are sensitivity context only.

## Controls and injections (frozen)
1. Mag-bin scramble: within 0.5-mag bins of overall median f062 mag,
   permute per-epoch colour vectors among sources with >= 2 usable
   epochs (seed 20261213, 5 realisations) and recount screen passers
   with source sigmas carried along.
1b. Wrong-star control (A1-style): within each mag bin, replace each
   source f158 epoch medians with those of a seeded random other source
   in the same bin (same epoch set where available), recompute D/S with
   original sigmas, 5 realisations.
2. Split-half diagnostic (vetting): for passers with >= 4 detections in
   each extreme epoch-filter, split by repeat order parity (odd/even
   ord), recompute D per half; replication iff each half D >= 0.5 full D.
   Untestable recorded as untestable, not as pass.
3. Catalogue injections: 2000 trials (seed 20261213): random usable
   source, add Delta_inj to f062 mag in FIRST usable epoch only,
   Delta_inj in {0.30, 0.50, 0.80}; recovery = fraction passing frozen
   screen, per Delta_inj. Screen efficiency only, not pixel injection.
4. Planted staging proof: scratch staged tree with planted local-path
   string and planted oversize file must make staging script exit
   non-zero.

## Pixel vetting (frozen; capped at 24 finalists by S descending)
Extreme epochs e_lo/e_hi; in each extreme epoch and primary filter take
representative exposure = kept detection with highest sn (record
exp/det/x_psf/y_psf/mjd). Fetch that detector L2 cal.asdf by ranged
reads only (calio method copied into own code dir; nothing retained).
Aperture photometry r=4 px, background = median border of 25x25 stamp;
r=2 px also recorded. Pixel PASS iff ALL: (a) aperture flux > 0 in all
4 reps; (b) sign of pixel Delta C (hi-lo) matches catalogue; (c)
|Delta C_pix| >= 0.5 |Delta C_cat| AND >= 0.15 mag; (d) centroid
(positive-part first moment, r=4 box) offset e_lo vs e_hi < 0.33 arcsec
(3 px) in each filter; (e) no other kept catalogue detection within
1.5 arcsec in any representative exposure. Save stamps (npz) and a
montage PNG per finalist (2 epochs x 2 filters); VIEW every montage;
montage anomalies override automated PASS to FAIL with reason recorded.
Latent test: for each rep exposure, same detector in the 2 preceding
sel exposures (any filter, MJD order); brightest source within 6 px of
candidate pixel; est_latent = 1.2e-4 F1 + 0.19*1.2e-4 F2; FAIL iff
est_latent >= 20% of that filter aperture-flux deviation between
extreme epochs. Predecessors outside the sel set / other programs are
NOT checked (limitation stated); epochs are days apart.

## Disposition (frozen)
For every pixel PASS and every finalist:
1. Skydex match.py cone 5 arcsec (existing index, no rebuild).
2. Gaia DR4 vari cones: fresh ESA TAP (gaiadr4.vari_summary joined to
   gaiadr4.gaia_source), 5 arcsec, sequential, generic UA. Controls
   first: Sirius-field gaia_source cone (101.287,-16.716, 0.1 deg) and
   M13-field vari_summary cone (250.42,36.46, 0.1 deg) must return rows;
   failure = DR4 disposition NOT CHECKED. Propagate pmra/pmdec from
   ref_epoch to Roman median epoch MJD; report separations, in_vari
   flags, range_mag_g_fov, phot_g_mean_mag. Propagated match <1 arcsec
   to a vari_summary row = DR4-variable disposition (not unknown).
3. SIMBAD cones: CDS TAP, 60 arcsec TOP 50, Sirius control must include
   alf CMa; failure = NOT CHECKED. Hit <2 arcsec = counterpart; wider
   hits are field neighbours (stated).
UNKNOWN = pixel PASS + no Skydex hit <5 arcsec + no DR4 vari propagated
match <1 arcsec + no SIMBAD counterpart <2 arcsec. UNKNOWN-OBJECTS
table lists exactly those. No physical class claim for any object.

## Draft, staging, credit (frozen)
Draft entry only for UNKNOWN objects (confirmed new finding), else a
limits entry recording the zero two-filter denominator in 1087 and the
overlap-subtile sensitivity; local staging only, no git/PR/publishing.
House credit EXACTLY:
  discoverer "@pmcao, Anna Cao, Alex Cao"
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
Staging: <=95 files, <4 MB total, <=500 KB per file, <=150 KB per image;
staging script fails if any limit exceeded; leftover-path test as
if-grep-then-exit-1 (never negated grep under set -e); offline validator
exit 0. claim:/reproduce:/images complete. HANDOFF.md in own work dir.

## Resource rule (frozen; task-brief gates override AGENTS_COMMON)
1 computing worker; nice -n 19 ionice -c3; thread vars = 1 in shell AND
script tops before numpy; start a worker only while 1-min load < 40,
never start at >= 48; own folders only (code/muse_kepcolvar/,
work/muse_kepcolvar/, skydex/muse_kepcolvar/); read-only reuse of other
agents on-disk products (no edits there); read-only public queries;
nothing submitted anywhere; no git.

## Amendments
(none at freeze time)

## Amendment A1 (2026-12-13, technical fix only, before any passer computed)
01_build_screen.py crashed on sources with zero usable epochs
(nanargmin over an all-NaN row). Replaced nanargmin/nanargmax with
argmin/argmax over inf-filled arrays. No gate, cut, or definition
changes; the crash occurred before any screen statistic was printed.

## Amendment A2 (2026-12-13, technical fix only)
Same all-NaN argmin/argmax fix applied in 02_controls_inject.py
screen(). Crash occurred before any control count was printed.
No gate changes.

## Amendment A3 (2026-12-13, visual override record)
All 24 finalist montages were viewed. lab 8034 automated PASS was
overridden to FAIL: its E2 stamps show a second source within about
1 arcsec (double/blend morphology). All other automated PASS stamps
show a single centred point source in both filters at both extreme
epochs. Frozen criteria otherwise unchanged. Implemented in
03b_visual_override.py; automated table kept as pixel_vet_auto.csv.
