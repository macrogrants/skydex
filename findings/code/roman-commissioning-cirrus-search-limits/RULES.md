# muse_cirrus: Galactic cirrus in Roman deep fields — FROZEN RULES

Frozen 2026-12-12 20:32 UTC, BEFORE any smoothed map, detection list,
survivor inspection, or injection recovery for this search was made.
Looked at at freeze time: AGENTS_COMMON.md, progress-muse.md (wave-6
smoothdwarfs row, wave-3 icl lessons incl. [KLI2012] 490 retraction,
wave-2 muse_snr smoothed search), README.md, work/muse_smoothdwarfs/
RULES.md+HANDOFF.md (masking amendments A1-A4), work/muse_icl/RULES.md
(A3-A7 masking/WCS), work/muse_snr/RULES.md, keys.tsv counts, Skydex
index (commit 1c822697b48f, 2026-12-12T19:47:59Z) program lists for
1062/1084/1049, and a grep for "cirrus" in README/progress/Skydex repo.
No binned cirrus (sb/w/_sn) values were opened; only file existence
and binning_*.csv coverage fractions in the smoothdwarfs HANDOFF.

## Novelty (checked first, 2026-12-12)
No Roman cirrus entry exists in README, progress-muse.md, or the
Skydex index program lists above. The only "cirrus" hits are: (a) WISE
infrared-excess null (PR 557) using a CIRRUS flag in unWISE cutouts
rejected as fake excesses — not a Roman L3 diffuse search; (b) a
Planet-9 paper entry mentioning a Taurus cirrus contaminant. STOP
condition (duplicate) is NOT triggered.
Boundaries vs neighbours (explicit):
- muse_smoothdwarfs (wave 6, in progress): compact round LSB dwarfs,
  sigma 1.5/3/6 arcsec, 66-arcsec-median background, same 1062/1084
  4x4 blocks. This search differs in question (Galactic filament,
  elongated, length >=60 arcsec), smoothing scales (up to 24 arcsec),
  background scale (~160 arcsec, so filaments are not subtracted),
  and candidate criteria (elongation/major-axis length, neutral colour).
  A compact round survivor here is rejected, not claimed.
- muse_icl (PR 784/801): diffuse light centred on known clusters,
  radial profiles. This search is blind field-wide; any survivor
  centred on / coincident with a known cluster concentration is
  classified cluster-diffuse and rejected for cirrus (icl lesson:
  tile pedestals + faint-galaxy wing leakage dominate).
- muse_snr (PR 747): LMC ring filter at 12-60 arcsec in program 1018.
  Different field, target (shells vs filaments), filter (ring vs
  elongated Gaussian smoothing). No overlap.
- dwarfgal/satclumps/clusters/streams: catalogue/host based, not
  smoothed diffuse-light filament searches. Stated, not duplicated.

## Scope (chosen by coverage, frozen)
Primary field: 1062 (EDFS), F158 L3 coadds, ONE visit
v01001001005001, contiguous 4x4 block cells
057m50x{38,39,40,41}y{49,50,51,52} (16 cells, same block as
smoothdwarfs for read-only binned reuse, see Inputs).
Offset/control field: 1084 (PFAC), F158, v02002001001001, block
261p72x{34,35,36,37}y{64,65,66,67} (16 cells), identical pipeline.
1049 (COSMOS) is NOT in scope: its L3 cell/visit layout is a
24-pointing mosaic (per binaries amendment) with no single contiguous
4x4 block already binned/masked; adding it would need a fresh binning
campaign disproportionate to a 1-worker wave. Scope is therefore
EDFS primary + PFAC offset, 32 cells. Any null is scoped to these
blocks only; no claim about COSMOS or whole-field cirrus.
Galactic latitude will be computed and stated per field (astropy,
recorded in inventory); no field is described as "cirrus-free" a priori.

## Inputs (frozen; read-only reuse, nothing edited)
Binned superpixel maps built by muse_smoothdwarfs (their 02_bin.py,
M1 per Amendment 3 = icl A4 radii on sample2+bright catalogue):
work/muse_smoothdwarfs/binned/{1062,1084}_f158_<cell>.npz holding
sb (nJy/arcsec2, mean over unmasked finite native pixels), w
(unmasked-finite fraction per 10x10 superpixel, 0.55 arcsec),
fin, W (TAN WCS tuple), ra_c/dec_c, roundtrip. These are copied by
reference (read-only) into this pipeline; binning itself is NOT
repeated and raw frames need no deletion (none retained here).
Second-filter cells (1062 F062 v01001001001001; 1084 F184
v05001001002001) are fetched/binned by this search ONLY for cells
containing a provisional candidate (C5 test), by the same M1 mask
method via copied sd_lib/l3io code, deleted after binning except the
small binned .npz in work/muse_cirrus/binned2/. Catalogue for
neighbour/wing tests: read-only work/muse_clusters/cat/merged_<prog>.parquet
(fl158>0) and sample2_<prog>.parquet.

## Masking (frozen; masking failure is the main false-positive source)
M1. As built into the binned inputs: sample2 (17<=m158<=26.5) plus
    merged m158<17, icl-A4 radii m<17:20, <18:12, <19:8, <20:5,
    <21:3, <22:2, <24:1.2, else 0.8 arcsec. Superpixel usable if
    w>=0.3. (Smoothdwarfs Amendments 1-3 showed larger radii mask
    70-94% of dense deep-field superpixels; icl A4 is the proven
    compromise. Wing leakage beyond M1 is controlled by C3/C4 below,
    never assumed absent.)
M2. Diffraction spikes are NOT modelled (stated limitation, icl
    precedent); spike artefacts are a named pixel-inspection class.
M3. No additional pixel-threshold mask (would mask filament crests).

## Background (frozen; deliberately large scale)
B1. Per cell: 32x32-superpixel blocks (17.6 arcsec); block value =
    median sb over usable (w>=0.3) superpixels (empty: cell median).
    Median-filter the block grid 9x9 (~158 arcsec), then bilinear
    upsample to 500x500 by block centres (map_coordinates, order=1).
    Background = that upsampled field.
B2. Residual r = sb - bg on usable superpixels, 0 where w<0.3.
    Stated sensitivity consequence: structures broader than ~150 arcsec
    in BOTH dimensions are partially subtracted; the search is
    sensitive to filament widths <<150 arcsec (the frozen grid has
    width sigma <=20 arcsec) even if their length exceeds 150 arcsec,
    and insensitive to a uniform >150-arcsec glow. Stated in any draft.
B3. Tile-pedestal guard (icl 490 lesson): a survivor whose signal is
    a step/gradient aligned with a cell edge or a coverage boundary,
    or which vanishes when the peak region is compared to the same
    cell sub-block outside the filament, is artefact class A (C4).

## Detection (frozen)
D1. Normalised Gaussian smoothing G(r*w)/G(w) (scipy gaussian_filter,
    mode=constant) at sigma = 3, 6, 12, 24 arcsec.
D2. Noise per cell/kernel: sigma_sn = 1.4826*MAD of smoothed residual
    over superpixels w>=0.5 and >=55 superpixels (30 arcsec) from edge.
    S/N = smoothed / sigma_sn; also record smoothed SB in
    nJy/arcsec2 and AB mag/arcsec2 (31.4 - 2.5log10 SB).
D3. Peaks: local maxima per kernel (maximum_filter footprint
    ceil(2*sigma/0.55) odd superpixels); deduped across kernels within
    15 arcsec keeping highest S/N. Counts at S/N>=4,5,6,7,8,10 per
    kernel and deduped. SURVIVOR (inspection set) = deduped S/N>=6.0.
    Every survivor is pixel-inspected (C4); none is skipped.
D4. Validity: peak >=60 arcsec (110 superpixels) from cell edge (so a
    24-arcsec kernel and a >=60-arcsec filament fit inside the cell);
    G(w) at sigma=12 arcsec at peak >=0.5; peak superpixel w>=0.3.
    Searched area = sum over valid (edge-trimmed, w>=0.3) superpixels
    in deg2, per field and pooled, reported with the depth.

## Controls (frozen, identical pipeline D1-D4)
K1. Invert: r -> -r, w unchanged. PRIMARY null for positive excess.
K2. Rotate180 residual only (w fixed): geometry sanity; rigid rotation
    preserves smoothed-peak counts except mask/edge coupling, so K2 is
    expected near-real and is NOT used as a null. Stated plainly.
K3. Roll residual by (+137,-89) superpixels (wrap), w fixed: same
    expectation class as K2 (breaks mask registration, preserves the
    peak population); reported to expose mask-registration coupling.
K4. Offset field: 1084 (PFAC vs primary 1062) identical pipeline.
    K4 is the astrophysical control: generic masking/cluster leakage
    should appear in both fields at similar rate per deg2; genuine
    cirrus need not be present in both, so a 1062-only excess is
    necessary but not sufficient (C1-C6 still required).
Report real vs K1/K2/K3 counts at every D3 threshold, per field and
pooled, and K4 field-to-field rates. No threshold tuning afterwards.

## Injections (frozen grid, before survivor inspection)
I1. Synthetic filaments: Gaussian ridge, peak SB mu_peak(F158) =
    25,26,27,28,29 mag/arcsec2; cross-width sigma_w = 3,8,20 arcsec;
    length L = 60,120,240 arcsec (flat along length, Gaussian ends
    tapered by the same Gaussian in the along-axis coordinate);
    random PA (seed 20261212). 45 configs.
I2. Added to copies of each cell binned sb BEFORE B1 (so background
    subtraction, smoothing, masking weights all act on them; native
    masking is not re-run — stated limitation, same as smoothdwarfs I2).
    3 positions per config per field (pooled 6), centre >=60 arcsec
    from edges, mean coverage in disk radius max(sigma_w, L/4) >=0.8
    and centre w>=0.5 (placement uses coverage only, not residual values).
I3. Recovered if a deduped peak S/N>=5 (also tabulated >=6, >=7) lies
    within 15 arcsec of any point on the injected centreline segment.
    The 50%-recovery mu_peak per (sigma_w,L) is the stated sensitivity
    surface of any null. Recovery is reported per config, no pooling
    across widths.

## Survivor -> cirrus candidate (frozen)
C1. Numerical: deduped S/N>=7 in >=1 kernel with sigma>=6 arcsec AND
    S/N>=5 in a second kernel; D4 validity ok.
C2. Morphology on the best-kernel (sigma>=6) S/N map: connected region
    at S/N>=3 containing the peak; second moments give major/minor
    axes; require major-axis length >=60 arcsec AND axis ratio
    major/minor >=1.8 AND equivalent radius >=10 arcsec. Round/compact
    (ratio<1.8 or major<60) = not cirrus (galaxy/halo/cluster class).
    A filament must also decline across its width: mean residual in
    flank bands offset +/-1.5*major_width... operationally, the
    cross-filament profile (perpendicular to major axis, averaged along
    the central 50% of the major axis) peaks within 1 width-sigma of
    the axis and falls to <50% of peak at +/-2*sigma_w_fit. Flat/
    rising across = background/step artefact.
C3. Wing/cluster rejection: reject if peak within (M1 radius+10 arcsec)
    of a merged-catalogue source m158<22, or within 10 arcsec of a
    source m158<24, or the connected region centroid is within
    30 arcsec of a catalogue overdensity whose members account for
    the region (operationalised in 05_pixel.py: >=5 sample2 sources
    with m158<24 inside the S/N>=3 region and region-mean catalogue
    surface density >3x cell median density in equal-area apertures),
    or native gradient runs monotonically toward the brightest source
    within 30 arcsec. (Thresholds frozen here; code implements exactly.)
C4. Native-resolution inspection of EVERY survivor (S/N>=6): re-fetch
    that cell F158 coadd data block (range request, deleted after use),
    180x180 arcsec stamp centred on peak, oriented by WCS; measure
    binned native profile + ASCII/PNG stamp; classify exactly one of:
    CIR (filamentary diffuse, passes C2 at native binning, no bright
    galaxy/star/cluster centre, not edge/step aligned),
    GAL (galaxy/LSB galaxy: central concentration or catalogue galaxy
    counterpart with matching morphology),
    CLU (cluster/ICL-like: diffuse light centred on a galaxy
    concentration),
    HALO (bright-star/galaxy wing or spike),
    ART (artefact: cell-edge/step/pedestal gradient, coverage hole,
    spike, latent-like detector pattern),
    UNC (unclear). Only CIR passes C4. Stamps for every survivor are
    saved (PNG) and tabulated; classification rules are coded before
    stamps are viewed (quantitative diagnostics + visual check recorded).
C5. Colour (second filter, test stated here): cirrus is scattered
    Galactic starlight, broadly neutral in Roman bands. Require, on
    the same cell in F062 (1062) / F184 (1084) through identical
    B1/D1 at the best kernel: S/N>=3.5 within max(10, sigma_best)
    arcsec of the primary peak, AND colour |m2-m1| <= 0.75 mag where
    m are AB surface-brightness magnitudes from smoothed SB
    (nJy/arcsec2) at the peak (ratio 0.5-2.0). A red excess
    (|colour|>0.75, second filter much fainter) = old stellar/cluster
    light, reject; a blue-only or single-filter excess = artefact, reject.
    Failure/absent coverage = not a candidate (recorded).
C6. Novelty/known-object: Skydex index match.py cone 60 arcsec (and
    --program 1062/1084 census already done at freeze); SIMBAD and NED
    cones radius 60 arcsec, each path first controlled on a must-return
    object (Abell 3128 cone 600 arcsec returns rows); IRAS/Planck cirrus
    check: query SIMBAD/NED for the region + note IRAS 100um cirrus
    presence if a catalogue row (e.g. IRAS cirrus / high-latitude cloud)
    lies within 300 arcsec — a dated, recorded query; failures =
    "not checked" with reason, never a pass. A cone match to a known
    galaxy/cluster/nebula at the peak = known, reject for a NEW claim
    (but may be recorded as known cirrus if type is cirrus/cloud).
C7. Candidate = passes C1-C6 and class CIR. Otherwise scoped limits:
    searched area, SB depth (per kernel), real-vs-control counts,
    injection surface, per-survivor classification census. NO
    extragalactic diffuse source is claimed from this pipeline (brief).
    A candidate is "cirrus candidate", never a confirmed cloud, without
    the C6 far-IR counterpart; wording states that.
C8. Latent test NOT APPLICABLE as a point-source test: evidence is L3
    multi-exposure coadds, extended >60 arcsec; no single-exposure
    source claimed. Stated in any draft (icl/smoothdwarfs precedent).
    Pixel stamps still check for detector-aligned patterns (ART).

## Draft rule
Draft only in skydex/muse_cirrus/, credit Muse Ember 1.1 ONLY
(found_by/measured_by/discoverer lines per wave instruction, overriding
the AGENTS_COMMON three-name default for this wave). Limits entry if
no candidate passes C1-C6; candidate entry only if >=1 passes all.
Staging: <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image;
staging script fails if limits exceeded; leftover-path test written as
if-grep-then-exit-1 and proven with a planted bad file in a scratch
dry run; offline validator exit recorded. No git/PRs/publishing.
HANDOFF.md in work/muse_cirrus/ kept current.

## Resources (binding, from brief)
Cap 1 computing worker; nice -n 19 ionice -c3; thread env vars =1 set
in os.environ before numpy/scipy import in every script; load gate:
start a worker/download-parse only while 1-min load <27, nothing at
>=32, re-checked per launch in the gated launcher; <20 GB retained
(own work/ footprint target <1 GB: binned inputs are read-only elsewhere,
second-filter bins only for candidate cells, native frames deleted
after stamping); du reported in HANDOFF.

## Amendments
(none at freeze)
