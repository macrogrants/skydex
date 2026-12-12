# muse_bcgenvelope — frozen rules for BCG-centred envelope profiles

Frozen: 2026-12-12 (before any BCG-centred pixel profile is measured in this
task). Design checks before freezing: AGENTS_COMMON.md; progress-muse.md
(ICL PR784, [KLI2012] 490 follow-up PR801, arcs PR765, bcglens PR790);
work/muse_icl/{RULES,HANDOFF}.md and work/muse_490/{RULES,HANDOFF}.md
(read-only); catalogue geometry only (merged/sample2 positions+fluxes near
the frozen centres, and the already-published icl cluster_final.csv
coverage column used for the sample algorithm below). No L3 pixel in this
task had been binned or profiled when these rules were frozen.

## Novelty check and boundary (done first)
- Skydex index bc40040 (match.py 52.7347 -52.4720 120 arcsec, 2026-12-12):
  matches are the cluster-limits, arc-limits/tables, ICL-limits, jellyfish
  entries and an LSB-dwarf table row. No BCG-envelope / cD-envelope entry.
  Grep for "BCG envelope|cD envelope|BCG-centred" over work/muse_icl,
  muse_arcs, muse_bcglens, muse_clusters and progress-muse.md: no hits.
- BOUNDARY vs PR784 (icl): ICL measured *clustercentric* diffuse light with
  the BCG and every catalogue source masked (its inner bin starts at the
  cluster centre but the central bright source is masked out), bins to
  290/450 arcsec, one annulus background over the stitched mosaic, and
  integrated ICL fractions. THIS task measures *BCG-centred envelope*
  profiles: centre = verified cluster centre (below), the central 12 arcsec
  core is excluded geometrically, sources inside that core are NOT masked,
  companions/stars outside it ARE masked, radial bins are envelope bins
  (12-230 arcsec, Abell extension to 420), and the headline background is
  per-tile (PR801 lesson), not one mosaic annulus. No ICL fraction, no new
  cluster, no lens/strand claim is made here.
- BOUNDARY vs arcs/bcglens (PR765/PR790): those are morphology searches for
  tangential strands around clusters / FA3128-1 around the Abell 3128 BCG.
  This task makes no strand/arc measurement and claims no lensing.

## Sample (frozen algorithm, Abell 3128 first)
Source list, read-only: work/muse_icl/results/clusters_chosen.csv (the wave-1
deduplicated matched-cluster centres, Abell 3128 = 52.7347,-52.4720 prog 1061).
Selection algorithm (applied mechanically by 00_setup.py):
- Abell 3128 (primary);
- the single 1062 cluster (NAME RRB2014 RM J035250.8-492809.2);
- 1084: clusters with published icl Rvalid >= 290 arcsec (only
  NSC J174442+734146 qualifies; the other two have Rvalid=15);
- 1049: the four Rvalid=290 clusters with largest published icl cov_ann
  (935, 112, 123, 681 in that order).
Total 7 clusters. Exclusions are by the published coverage/geometry column
only, before any BCG profile exists; [KLI2012] 490 is excluded from the
sample (its PR801 systematics verdict makes it a poor envelope target;
its tile-pedestal lesson is nevertheless applied to every target).
Profile centre for every cluster = its verified cluster centre exactly.
No brightest-galaxy re-centring: a catalogue check showed the brightest
source within 60 arcsec sits 30-55 arcsec from several centres (often
duplicated rows), so re-centring would be an unverified BCG identification.
Centre offsets are instead bounded by the quadrant profiles and, for
Abell 3128 only, a labelled sensitivity profile at the SIMBAD BCG position
used by muse_bcglens (52.737216,-52.470283, the SPT-CL J0330-5228 BCG
projected on Abell 3128; identity caveat stated in outputs).

## Data, tiles, masking (frozen; copied from muse_icl read-only)
- L3 F158 coadds only (no second filter in this task). l3io.py and the
  WCS/superpixel/mask machinery are copied from code/muse_icl/ into
  code/muse_bcgenvelope/ (post-A7 WCS fix). Frames are fetched by HTTP
  range requests, binned to 10x10 superpixels (0.55 arcsec) and the native
  frame is released; only superpixel caches are retained, deleted after
  profiles+injections, du reported.
- Tiles: read-only work/muse_icl/results/tiles_<prog>.csv, kept if the
  actual tile centre is within ann_outer+250 arcsec of any selected centre
  in that program (annuli below). Each superpixel is assigned to the
  nearest kept tile centre in the program tangent plane (no double count).
- Masks: sample2_<prog> sources plus merged_<prog> m158<17, A4 radii
  (m<17:20", 17-18:12, 18-19:8, 19-20:5, 20-21:3, 21-22:2, 22-24:1.2,
  >=24:0.8 arcsec), EXCEPT sources within 12 arcsec of a selected BCG
  centre are not masked (central core components). Superpixel usable if
  finite>=0.5 and masked/finite<=0.9; SB = mean over finite unmasked
  native pixels; weighted by unmasked-finite fraction. Diffraction spikes
  not modelled (stated limitation, bounded by quadrants/controls).
- Units: SB nJy/arcsec2 = MJy/sr * 1e15/206265^2; AB SB = 31.4-2.5log10(SB).

## Radial bins, backgrounds, controls (frozen)
- Bins (arcsec), all clusters: 12-20,20-30,30-45,45-65,65-90,90-125,125-170,
  170-230. Abell 3128 additionally: 230-310,310-420 (per-cluster only).
  r<12 arcsec is the excluded core (coverage reported, never a bin).
- HEADLINE background = per-tile pedestal (PR801): for each centre, each
  assigned tile's pedestal is the weighted median usable SB of its assigned
  superpixels in the centre's annulus (others 280-400, Abell 420-600 arcsec;
  >=50 usable superpixels required, else the tile's usable superpixels at
  r>ann_outer within the mosaic and <1100 arcsec from the centre, else the
  7-cluster program median annulus pedestal; every fallback flagged).
  Pedestal is subtracted from that tile's superpixels before binning.
- Comparison background (reported per cluster, never headline): one global
  annulus weighted median over the mosaic (the PR784/PR801-failing method),
  so the pedestal correction size is visible.
- Far offset controls: 8 centres on a ring at 500 arcsec (others) /
  700 arcsec (Abell), every 45 deg, same bins/annulus-per-tile method,
  each with its own per-tile pedestals. Control scatter per bin (sample SD
  of valid controls, coverage>=0.6) is the per-bin sigma. Fallback if <4
  valid controls in a bin: pixel-scatter estimate (annulus MAD/sqrt(N/25)),
  bin flagged ctrl_poor and excluded from fits/integration.
- Quadrant profiles (4x90 deg) for each BCG centre, per-tile method.
- Visit splits: tiles carry their L3 visit token (parsed from the key).
  Profiles are recomputed per visit token using only superpixels whose
  assigned tile belongs to that token (pedestals unchanged). A token is
  "adequate" for a cluster if valid bins (coverage>=0.6, masked<=0.7) cover
  >=70% of the 12-230 arcsec annulus area. Adequate-token excesses and
  their spread are reported per cluster; a headline detection that rests
  on a single token is labelled as such (no detection is claimed anyway).

## Measurement deliverable and limits (frozen)
Per cluster: excess SB per bin (headline per-tile method), sigma_bin
(control scatter), coverage/masked fractions, integrated envelope flux
F_env = sum excess_SB*area/(1-masked_frac) over valid bins 12-230"
(Abell: also to 420"), and its sigma from control scatter.
Exponential fit: SB=A*exp(-r_mid/h), A>=0, h grid 5-400 arcsec, weighted by
1/sigma_bin over valid bins; also flat fit. Report h_best, A_best, chi2s,
and per-bin absolute limits SB95 = excess+1.64*sigma_bin (converted to AB
mag/arcsec2 where positive). "Envelope scale" is reported only as the fit
result with its chi2; no scale is claimed where h_best sits at a grid edge
or the flat fit is within dChi2<4 of the exponential (labelled
SCALE_UNCONSTRAINED). Pooled profile: median excess SB per bin across the
7 clusters (and across non-Abell only), scatter/sqrt(N), same fit.
No detection claim requires: F230>3sigma AND >=2 bins >2sigma AND >=3/4
quadrants positive AND (if any adequate visit token exists) no adequate
token with F230<0. Anything else is reported as limits. This is a
measurement/limits entry either way (coordinator decides publication).

## Injections (frozen, superpixel level, labelled)
At each far-offset control centre, synthetic exponentials
SB(r)=SB0*exp(-r/h), h=30 and 90 arcsec, total injected flux within
12-230 arcsec F_inj = 1e7 and 1e8 nJy (SB0 set from F_inj analytically),
added to superpixel SB before pedestal subtraction (pedestals recomputed,
masks/coverage unchanged; native-pixel masking is NOT tested, stated).
Recovery = baseline-subtracted recomputed F230 / F_inj (injected minus
uninjected at the same centre), pooled per (h,F_inj); also recovered h
from injected-minus-uninjected binned profile pooled over controls.
This tests the binned profile+pedestal machinery on real coadds only.

## Systematics stated (frozen list, all reported)
Per-tile vs global background difference; visit-token spread; quadrant
spread; masked/coverage fractions per bin; nearest m<17 source distance;
tile-pedestal range of contributing tiles; control scatter vs pixel
noise. Latent/persistence test: not applicable (multi-exposure L3 coadds,
no single-exposure point source claimed; stated in draft).

## Resources (binding)
Own folders only: code/muse_bcgenvelope/, work/muse_bcgenvelope/,
skydex/muse_bcgenvelope/. No git/PRs/publishing. Cap 1 computing worker,
nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 before
numpy import, memory <20 GB. Load gate: re-read 1-min load before every
launch/download-parse worker; launch only below 27, nothing at >=27.
Delete superpixel caches after profiles+injections; report du.
Read-only reuse: code/muse_icl/, work/muse_icl/results/, wave-1 catalogues.

## Draft rule (frozen)
Skydex draft in skydex/muse_bcgenvelope/ as a measurement/limits entry
(house credit: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by/measured_by three-name lines per AGENTS_COMMON 2026-12-11;
Muse Ember 1.1-only commit credit is the coordinator's, not in entry
text beyond the standard lines). Staging script with
`if grep -rn "<patterns>" ...; then exit 1; fi` leftover-path test proven
by a planted bad file in a scratch dry-run; <=95 files, <4 MB total,
<=500 KB/file, <=150 KB/image, short_description <=120 chars; offline
validator exit recorded. HANDOFF.md kept current from the start.

## Amendments
(none yet)
### A1 — 2026-12-12 (novelty-grep clarification; before any build/profile, no rule change)
The background novelty grep completed after freezing and returned two hits
that the frozen text summarised as no hits: (i) muse_arcs features.csv
describes the FA3128-1 strands wrapping the Abell 3128 BCG (morphology, no
envelope SB profile — boundary already stated); (ii) progress-muse.md lists
this task itself (bcgenvelope). No prior BCG-centred envelope profile
measurement was found in work/muse_icl, muse_arcs, muse_bcglens,
muse_clusters or the Skydex findings list. Proceeding as frozen.
### A2 — 2026-12-12 (implementation fix after first final run; no threshold change)
Seen on the first 04_final run: bins flagged ctrl_poor (fewer than 4 valid
far controls; pixel-scatter fallback sigma) were still included in the
headline F230/Fext integrals and in the exponential-fit bin set, contrary
to the frozen text above ("excluded from fits/integration"). No detection
verdict depended on the affected values at first sight (no cluster was
within a factor of two of the detection criteria), but the integration and
fit now exclude ctrl_poor bins exactly as frozen, and 04_final.py was
rerun. The superseded first-run numbers are not used anywhere. Also noted
for the draft: Abell 3128 per-tile pedestals fell back to the program
median for all contributing tiles (ped_flag=2), so its headline is
effectively a median-pedestal subtraction (flagged in tables), unlike the
other six clusters whose contributing tiles mostly measured their own
annulus pedestals (pedestal ranges 569-2136 nJy/arcsec2).
