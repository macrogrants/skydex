# muse_smoothdwarfs: smoothed-coadd LSB dwarf search — FROZEN RULES

Frozen 2026-12-12 20:13 UTC, BEFORE any smoothed map, detection list,
survivor inspection, or injection recovery was made for this search.
Looked at at freeze time: AGENTS_COMMON.md, progress-muse.md (wave-6 row
and boundaries), README.md Skydex list, keys.tsv inventory counts and
existence of the named cells, columns of the read-only merged catalogues
in work/muse_clusters/cat/, and icl/dwarfgal/satclumps handover lessons.
No pixel data for the chosen cells had been downloaded or viewed.
Amendments appended at the end with date/reason; none at freeze.

## Boundaries (explicit, per brief)
- dwarfgal (work/dwarfgal, PR 619/658): host-targeted diffuse (channel A)
  and resolved-red-giant (channel B) search around named hosts in
  1060/1089/1061/1049. This search is a blind field-block search in
  1062/1084 with no host and no distance claim; blocks avoid those fields.
- satclumps (wave 4): resolved point-source overdensity clumps from
  catalogues. This search masks compact sources and looks for diffuse
  smoothed light; a catalogue clump with no diffuse excess is not a
  survivor here.
- sizeoutliers (wave 4): catalogue r50-for-magnitude extremes. This search
  does not select on catalogue sizes; size is only a classification check.
- clusters/icl: known-cluster centres and diffuse light around them. This
  search is field-block blind, not centred on any known cluster; the icl
  lesson (tile pedestals and faint-galaxy wing leakage dominating diffuse
  signals, incl. the [KLI2012] 490 retraction) is the main false-positive
  model.

## Fields and coverage (exact, keys.tsv at freeze)
Primary F158, one visit per field, contiguous 4x4 sky-cell blocks:
- 1062 (EDFS): v01001001005001, cells 057m50x{38,39,40,41}y{49,50,51,52}
- 1084 (PFAC): v02002001001001, cells 261p72x{34,35,36,37}y{64,65,66,67}
32 cells total, each 5000x5000 native = 500x500 superpixels at 0.55 arcsec
(10x10 native binning). Searched area = finite, edge-trimmed area below,
reported in deg2 per field. No other cells/filters in the primary search.
A named cell that fails download/parse is recorded failed and excluded;
no substitution except by dated amendment before survivor inspection.
Second filter (confirmation only, same cell names, 16/16 present per
field in keys.tsv): 1062 F062 v01001001001001; 1084 F184 v05001001002001.

## Masking plan (frozen; masking failure is main false-positive source)
M1. Catalogue mask at native resolution before binning: all rows of
    read-only merged_<prog>.parquet with fl158>0, radius (arcsec) by m158:
    m<17:60, <18:36, <19:24, <20:15, <21:8, <22:4, <23:2, <24:1.2, else 0.8.
    (Enlarged vs icl A4 for m<21, deliberately.) Positions via cell WCS
    from the header; world2pix verified per cell on a known catalogue
    source (recorded; eta-bug lesson from icl A7).
M2. Non-finite native pixels excluded. Superpixel usable if unmasked-finite
    fraction >=0.3; value = mean SB (nJy/arcsec2; MJy/sr x 1e15/206265^2)
    over unmasked finite native pixels only.
M3. No pixel-threshold wing mask beyond M1 (avoids masking dwarf centres);
    wing leakage controlled by C3 rejection and the rotated control.
M4. Coverage weight w = unmasked-finite fraction per superpixel.

## Background and detection (frozen)
D1. Per cell block-median background: 8x8-superpixel blocks (4.4 arcsec),
    block value = median SB over usable superpixels (empty blocks take
    cell median); median-filter block grid 15x15 (~66 arcsec); bilinear
    upsample to 500x500 by block centres (map_coordinates). Residual =
    SB - background on usable superpixels, 0 elsewhere (w=0).
D2. Normalised Gaussian smoothing of residual at sigma 1.5, 3, 6 arcsec:
    G(resid*w)/G(w), scipy gaussian_filter, mode=constant.
D3. Noise per cell/kernel: 1.4826 x MAD of smoothed residual over
    superpixels with w>=0.5 and >=30 superpixels from edge. S/N = smoothed
    / that sigma. Empirical depth also reported (per-superpixel robust
    sigma of residual per field).
D4. Peaks: local maxima (maximum_filter footprint ceil(2*sigma) odd) per
    kernel; deduped across kernels within 10 arcsec keeping highest S/N.
    Counts at S/N >=4,5,6,7,8,10 per kernel and deduped. SURVIVOR
    (inspection set) = deduped S/N>=6.0. Every survivor pixel-inspected.
D5. Validity: peak >=15 arcsec (27 superpixels) from cell edge; Gaussian
    weighted unmasked fraction G(w) at sigma=3 arcsec at peak >=0.5;
    peak superpixel w>=0.3.

## Controls (frozen, identical pipeline)
K1. Rotate180 of residual and w per cell, rerun D2-D4.
K2. Sign-inverted residual, rerun D2-D4.
Report real vs K1 vs K2 counts at every D4 threshold, per field and pooled.

## Injections (frozen grid, before survivor inspection)
I1. Exponentials n=1, b/a=0.7, PA random (seed 20261212), Re=2,4,8,16 arcsec
    x mean SB within Re mu_e(F158)=24,25,26,27,28 (20 configs).
I2. Added to copies of each cell binned SB map BEFORE D1, through the same
    background+smoothing+detection. Native masking not re-run (limitation
    stated); positions >=3Re from any M1 mask (m<22) and >=30 arcsec from
    edges, on usable superpixels, so masking would not remove them.
    5 positions per config per field (10 pooled), seeded.
I3. Recovered if a peak S/N>=5 lies within max(3 arcsec, 0.5Re) of input.
    Also tabulated at >=6 and >=7 equivalent thresholds. 50% completeness
    surface per Re is the stated sensitivity of any null result.

## Survivor to candidate (frozen)
C1. Numerical: deduped S/N>=7 in >=1 kernel AND >=5 in another kernel; D5 ok.
C2. Size/profile on background-subtracted binned map (masked excluded):
    ring SBs r<=3, 3-6, 6-12 arcsec; S/N>=3 connected-region equivalent
    radius >=2 arcsec in best kernel; r<=3 SB > 6-12 SB (flat/rising =
    background/systematic, cf icl 490).
C3. Wing rejection: reject if peak within (M1 radius+5 arcsec) of a source
    m158<22, or within 3 arcsec of a source m158<24, or gradient on native
    stamp runs monotonically toward the brightest source within 15 arcsec.
C4. Native inspection: every survivor (>=6) gets a native stamp (re-fetched
    cell data block, 60x60 arcsec; second filter stamp if C1 passes)
    classified D diffuse dwarf-like / G galaxy / H halo-wing / T tidal or
    cluster diffuse / C compact clump / A artefact / U unclear. Only D passes.
C5. Second filter (same D1-D4 on named second-filter cell): S/N>=3.5 within
    3 arcsec of primary peak in any kernel. Failure = not a candidate.
C6. Novelty: Skydex index (work/skydex_index match.py) at position; SIMBAD
    and NED cones radius max(10 arcsec, Re), each path controlled on a
    known object first; failures recorded as not checked with reason/date.
    A cone match = known, unless clearly a different object, justified here.
C7. Candidate = passes C1-C6 and class D. Otherwise scoped limits only.
    No distance/membership claim.
C8. Latent test NOT APPLICABLE: evidence is L3 multi-exposure coadds; no
    single-date/single-visit source is claimed. Stated in any draft.

## Draft rule
Candidates only if >=1 passes C1-C6. Otherwise scoped limits entry:
area/depth, real-vs-control counts per threshold, injection grid (50%
surface), survivor classification summary, failures/not-checked.
Credit Muse Ember 1.1 ONLY (task brief, wave-6 override). Staging:
<=95 files, <4MB, <=500KB/file, <=150KB/cutout, planted-file proof,
offline validator recorded. No publishing/git/PR.

## Amendments
(none at freeze)

## Amendment 1, 2026-12-12 (before any detection map or survivor list)
Reason: one development cell (1062 F158 057m50x39y50) was binned with the
frozen M1 radii to test the code. Result: finite fraction 0.921 but only
7.6% of superpixels had unmasked-finite fraction >=0.3 — the enlarged
bright radii (60/36/24 arcsec) mask essentially the whole dense deep-field
cell, making a smoothed search impossible. No smoothed/detection map was
made or viewed. M1 radii are reduced to: m<17:30, <18:20, <19:14, <20:10,
<21:6, <22:3, <23:1.5, <24:1.0, else 0.8 arcsec (between the icl A4 table
and the original frozen table). All other rules unchanged. The test-cell
binned file was deleted and will be rebuilt under the amended mask.

## Amendment 2, 2026-12-12 (before any detection map or survivor list)
Reason: binning test cells showed the full merged catalogue (3.83M rows
in 1084, to very faint magnitudes) masks 94% of superpixels in a PFAC
test cell (w>=0.3 fraction 0.063) and 70-90% in EDFS cells: faint-end
overmasking makes the search impossible. No detection map was made.
M1 source list changes to the icl precedent: sample2_<prog>.parquet
(quality-selected, 17<=m158<=26.5; 439,792 rows 1062 / 658,682 rows 1084)
plus merged-catalogue rows with m158<17. Radii unchanged from Amendment 1.
C3 neighbour rejection still uses the full merged catalogue. All binned
test files deleted; binning restarted under this amendment.

## Amendment 3, 2026-12-12 (before any detection map or survivor list)
Reason: even Amendment-1 radii mask 91% of superpixels in PFAC (dense
deep field). Offline coverage test (catalogue+WCS only, no image data,
no detection) on two cells: Amendment-1 radii give superpixel usable
(w>=0.3) fractions ~0.10 (1062) / 0.063-0.086 (1084); the icl A4 radii
give 0.725 (1062 test cell) / 0.301 (1084 test cell), native masked
fractions 0.296 / 0.711. M1 radii therefore adopted = icl A4 exactly:
m<17:20, <18:12, <19:8, <20:5, <21:3, <22:2, <24:1.2, else 0.8 arcsec.
Wing leakage beyond these radii is controlled by C3+C4 as frozen.
Injection placement (I2) relaxed correspondingly: mean coverage in a
disk of radius Re >=0.8 and centre w>=0.5 (was: fully unmasked 3Re disk,
impossible in PFAC), >=30 arcsec from edges retained. All binned test
files deleted; binning restarted. No smoothed/detection map yet made.

## Amendment 4, 2026-12-12 (before detection counts and before pixel inspection)
Operationalisation of C4 classes in 05_pixel.py (quantitative native
diagnostics + ASCII/native stamps; precedence A > H > G > D > U):
A artefact if edge_ok false, or peak-superpixel coverage w<0.3, or
fraction of superpixels with finite fraction <0.5 within 12 arcsec >0.25,
or native row/column spike ratio >2.5.
H halo-wing if C3 wing flag, or 3-6 arcsec sector toward the nearest
catalogue source exceeds the opposite sector by factor >2 with a
m158<22 source within 20 arcsec.
G ordinary galaxy if native central (r<0.55 arcsec) mean excess exceeds
the 3-6 arcsec ring by factor >6 with a catalogue source within 2 arcsec.
D diffuse dwarf-like only if C1 passes, binned ring profile declines
(r0_3 > r6_12), connected S/N>=3 equivalent radius >=2 arcsec, and none
of A/H/G apply. Otherwise U unclear. Class D alone is not a candidate:
C5 second filter and C6 novelty are still required.

## Amendment 5, 2026-12-12 (after detection counts; before any injection recovery fraction was inspected)
The first injection run (peak-based recovery, identical to D4) took
about 18 sec per injection (full maximum-filter peak finding on every
injected cell). No recovery fraction from that partial run was looked
at (log progress lines only); the partial run was stopped and discarded.
Recovery is redefined operationally for the rerun: after the same
background subtraction and normalised Gaussian smoothing (same kernels,
same per-cell MAD noise), an injection is recovered at threshold T if
the maximum S/N over all kernels within max(3 arcsec, 0.5Re) of the
input position is >=T. On these smooth (sigma>=1.5 arcsec) S/N maps the
disk maximum coincides with the nearby local peak except in rare
merged-peak cases, which makes this slightly optimistic; the recorded
sn_at_input and disk maximum are both tabulated so the effect is
auditable. Grid, positions distribution, and thresholds 5/6/7 unchanged.

## Amendment 6, 2026-12-12 (after pixel inspection of the 3 operational-D survivors; applying frozen C4 text)
The 3 operational class-D survivors (S223, S225, S226; all in 1062 cell
057m50x39y50) were inspected at native resolution. All three are
core-dominated point sources: native mean excess within r<0.55 arcsec
is 3800-4460 nJy/arcsec2 while the 0.55-1 and 1-3 arcsec rings are
consistent with zero (-33..+4 nJy/arcsec2), i.e. no diffuse envelope at
the >=2 arcsec effective radius that C2/C4 require. Frozen C4 defines
class D as smooth diffuse light "not dominated by a high surface
brightness core"; the Amendment-4 operational G test (central/3-6 arcsec
ratio >6) missed these because their 3-6 arcsec ring is <=0. They are
therefore reclassified G (compact sky point source) — confirmed present
in the independent F062 coadd at S/N 19-29 (sigma 1.5 arcsec) — by
05b_adjudicate.py, which implements exactly this core-dominance test
(nat_r0_055>=1000 and both adjacent rings <=5% of it) for any class-D
survivor. Original operational class is preserved in the output.
No other survivor class is changed by this amendment.
