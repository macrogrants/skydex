# muse_smoothpfsc: full-footprint smoothed LSB dwarf search in PFAC (1084) — FROZEN RULES

Frozen 2026-12-13 02:08 UTC, BEFORE any detection map, survivor list, or
pixel inspection was made for this search.

## Disclosure of what was already seen (required)
Wave-6 muse_smoothdwarfs results WERE seen before this freeze, in
work/muse_smoothdwarfs/RULES.md and HANDOFF.md and in progress-muse.md:
16 PFAC (1084) F158 cells (visit v02002001001001, cells
261p72x34-37y64-67) plus 16 EDFS cells were searched; 1252 deduped
S/N>=6 survivors pooled (1062: 662, 1084: 590) were pixel-classified
A artefact 873 / H halo-wing 359 / G galaxy 10 / U unclear 10 /
D diffuse 0 after Amendment-6 core-dominance adjudication of the
3 provisional-D survivors (all in 1062, not PFAC); no candidate passed.
This wave-7 search therefore cannot be blind to those 16 PFAC cells:
they are handled by exact dedupe (below), and headline counts for the
EXTENSION are reported separately from pooled counts. No pixel data
for any other 1084 cell was downloaded or viewed before this freeze.
At freeze time I looked only at: AGENTS_COMMON.md, progress.md
sections 2, 3, 7, progress-muse.md (smoothdwarfs rows), wave-6
RULES.md/HANDOFF.md/code (read-only), keys.tsv counts for program
1084 L3 F158/F106 coadds, the listing of cached catalogues in
work/highz/cat/1084/ and work/muse_clusters/cat/ (file names and, for
sample2/merged 1084, row counts and ra/dec ranges), and wave-6
results tables (survivors.csv positions for prog=1084, counts.csv).

## Relationship to wave-6 and boundaries
Extends wave-6 muse_smoothdwarfs (published entry
roman-edfs-pfac-smoothed-lsb-dwarf-search-limits, PR 914) from its
4x4 PFAC block to the full usable program-1084 F158 footprint, with
the identical frozen statistic (quoted verbatim below). PFAC/1084
only; 1062/EDFS is NOT re-searched here. Boundaries vs dwarfgal
(host-targeted), satclumps (catalogue point-source clumps),
sizeoutliers (catalogue sizes) and clusters/icl (known clusters)
are exactly as in wave-6 RULES (blind field search, diffuse smoothed
light, compact sources masked, no host, no distance claim). This
entry is an EXTENSION entry referencing the wave-6 entry; it does
not replace it and does not re-claim its blocks.

## Footprint definition (frozen, exact)
Primary filter F158, program 1084, ONE coadd per distinct sky cell,
selected as follows from data/index/keys.tsv (bucket listing) —
no other selection is permitted without a dated amendment:
- Candidate cells = distinct sky-cell names with at least one
  roman/public/1084/L3/r01084_p_<visit>_<cell>_f158_coadd.asdf key,
  INTERSECTED with the cached-catalogue cells in
  work/highz/cat/1084/<cell>.parquet (the cells from which the
  read-only merged/sample2 1084 catalogues in work/muse_clusters/cat/
  were built; this is the "reachable from cached/sample2 catalogues"
  condition, since catalogue_mask needs catalogue sources there).
- At freeze (metadata only): 918 distinct F158 cells in keys.tsv,
  940 cached-catalogue cells, intersection = 918 cells (all F158
  cells are cached; 22 cached cells have no F158 coadd and are
  EXCLUDED, listed in results/inventory.csv).
- Chosen coadd per cell (deterministic preference, frozen):
  (1) visit v02002001001001 if that cell has an F158 coadd there
  (the wave-6 primary visit; 220 cells, includes the 16 wave-6
  block cells unchanged); else (2) the lexicographically earliest
  visit (visit strings sort chronologically by epoch block) that
  has an F158 coadd for that cell.
- EXCLUDED areas (stated): (a) the 22 cached cells with no F158
  coadd; (b) repeat/duplicate F158 coadds of an already-chosen
  cell in other visits (not searched separately — searching them
  would double-count the same sky at different depths; per-cell
  empirical MAD noise absorbs depth differences between chosen
  coadds, and per-cell resid sigma/noise are reported); (c) all
  non-F158 filters except F106 second-filter checks for
  provisional diffuse survivors; (d) program 1062 entirely;
  (e) any cell failing download/parse (recorded failed, excluded,
  no substitution).
- Searched area reported per cell and summed = finite,
  unmasked-usable (w>=0.3), edge-trimmed superpixel area
  (0.55 arcsec superpixels), exactly as wave-6 cells.csv.
  Nominal cell area 5000x5000 native at 0.055 arcsec = 0.00584 deg2.

## Identical statistic (wave-6 verbatim, as amended 1-4 BEFORE wave-6 detection)
Masking (wave-6 RULES M1 as replaced by Amendments 2-3):
"M1 source list changes to the icl precedent: sample2_<prog>.parquet
(quality-selected, 17<=m158<=26.5; ...) plus merged-catalogue rows
with m158<17." "M1 radii therefore adopted = icl A4 exactly:
m<17:20, <18:12, <19:8, <20:5, <21:3, <22:2, <24:1.2, else 0.8 arcsec."
"M2. Non-finite native pixels excluded. Superpixel usable if
unmasked-finite fraction >=0.3; value = mean SB (nJy/arcsec2;
MJy/sr x 1e15/206265^2) over unmasked finite native pixels only."
"M4. Coverage weight w = unmasked-finite fraction per superpixel."
Binning: 10x10 native to 500x500 superpixels of 0.55 arcsec.
Background/detection (wave-6 D1-D5, verbatim):
"D1. Per cell block-median background: 8x8-superpixel blocks
(4.4 arcsec), block value = median SB over usable superpixels
(empty blocks take cell median); median-filter block grid 15x15
(~66 arcsec); bilinear upsample to 500x500 by block centres
(map_coordinates). Residual = SB - background on usable
superpixels, 0 elsewhere (w=0)."
"D2. Normalised Gaussian smoothing of residual at sigma 1.5, 3, 6 arcsec:
G(resid*w)/G(w), scipy gaussian_filter, mode=constant."
"D3. Noise per cell/kernel: 1.4826 x MAD of smoothed residual over
superpixels with w>=0.5 and >=30 superpixels from edge. S/N = smoothed
/ that sigma."
"D4. Peaks: local maxima (maximum_filter footprint ceil(2*sigma) odd) per
kernel; deduped across kernels within 10 arcsec keeping highest S/N.
Counts at S/N >=4,5,6,7,8,10 per kernel and deduped. SURVIVOR
(inspection set) = deduped S/N>=6.0. Every survivor pixel-inspected."
"D5. Validity: peak >=15 arcsec (27 superpixels) from cell edge; Gaussian
weighted unmasked fraction G(w) at sigma=3 arcsec at peak >=0.5;
peak superpixel w>=0.3."
Controls (wave-6 K1-K2, verbatim):
"K1. Rotate180 of residual and w per cell, rerun D2-D4."
"K2. Sign-inverted residual, rerun D2-D4."
"Report real vs K1 vs K2 counts at every D4 threshold, per field and pooled."
Candidate rules C1-C8 verbatim from wave-6 RULES (numerical
S/N>=7 in >=1 kernel AND >=5 in another, D5 ok; ring profile
declining r<=3 > 6-12, connected S/N>=3 radius >=2 arcsec; C3 wing
rejection within M1 radius+5 arcsec of m158<22 or within 3 arcsec
of m158<24 or monotone gradient toward brightest source within
15 arcsec; C4 native stamp 60x60 arcsec classified
D/G/H/T/C/A/U, only D passes; C5 second filter S/N>=3.5 within
3 arcsec; C6 Skydex index + SIMBAD/NED cones radius max(10 arcsec,
Re), each path controlled on a known object first, failures
recorded not-checked; C7 candidate = passes C1-C6 and class D;
C8 latent test NOT APPLICABLE for L3 coadds, stated in any draft).
ONE DECLARED CHANGE from wave-6, required by the brief: the
second filter for 1084 here is F106 (not wave-6's F184), with the
same C5 threshold/definition. F106 visit preference (frozen):
v06001001001001 if the cell is present there (222 cells, exactly
the cell set of F158 visit v06002001001001), else the
lexicographically earliest F106 visit containing the cell; if no
F106 coadd exists for a provisional survivor's cell, C5 =
not checked/failed and it cannot be a candidate.
Pixel classes operational (wave-6 Amendment 4, verbatim):
"A artefact if edge_ok false, or peak-superpixel coverage w<0.3, or
fraction of superpixels with finite fraction <0.5 within 12 arcsec >0.25,
or native row/column spike ratio >2.5.
H halo-wing if C3 wing flag, or 3-6 arcsec sector toward the nearest
catalogue source exceeds the opposite sector by factor >2 with a
m158<22 source within 20 arcsec.
G ordinary galaxy if native central (r<0.55 arcsec) mean excess exceeds
the 3-6 arcsec ring by factor >6 with a catalogue source within 2 arcsec.
D diffuse dwarf-like only if C1 passes, binned ring profile declines
(r0_3 > r6_12), connected S/N>=3 equivalent radius >=2 arcsec, and none
of A/H/G apply. Otherwise U unclear."
(Precedence A > H > G > D > U, per wave-6 Amendment 4.)
Amendment-6 core-dominance adjudication (verbatim): a class-D
survivor with "nat_r0_055>=1000 and both adjacent rings <=5% of it"
is reclassified G if present in the second filter (C5 pass), else
A; original operational class preserved in output. Here
"second filter" = F106 per above.

## Dedupe vs wave-6 (frozen)
Wave-6 PFAC survivors = work/muse_smoothdwarfs/results/survivors.csv
rows prog=1084 (590 rows expected; positions read at analysis time,
not at freeze beyond the count disclosed above). Extension counts
exclude: (a) all survivors in the 16 wave-6 block cells
(261p72x34-37y64-67, visit v02002001001001 — same coadds, same
binned maps reused read-only-copied with provenance, detection
rerun identically in this pipeline and cross-checked against
wave-6 counts for those cells); (b) any remaining survivor within
10 arcsec of a wave-6 PFAC survivor position. Pooled counts
(extension + wave-6-block PFAC, this pipeline's rerun of the block
cells) are also reported, and pooled further with wave-6's own
published PFAC counts for comparison.

## Injections (frozen reuse statement)
Wave-6 injection grid is CITED, not rerun as a full grid:
exponentials n=1, b/a=0.7, Re=2,4,8,16 arcsec x mu_e=24-28,
10 pooled per config (5/field), superpixel-level disk-max recovery
(wave-6 Amendment 5), recovery at S/N>=5 complete at mu24-25 all
Re and mu26 for Re>=4, falling at mu27-28 (full grid in wave-6
results/injections.csv and entry tables). A small rerun subset on
new-extention cells (same recipe/seed family) MAY be run and will
be reported separately as a subset check; if run, its definition
is recorded here by dated amendment before its results are
inspected. Native-pixel injection (masking re-run) remains NOT DONE,
as in wave-6.

## Execution rules (frozen)
Tile-by-tile, resumable per cell: range-fetch only the needed
coadd data block, bin, detect, pixel-classify in the same pass
while the native frame is in memory (values identical to wave-6
separate stages; this is an execution optimisation, not a
statistic change — any numeric deviation in the optimised pixel
diagnostics must be recorded by dated amendment with a
wave-6-cell cross-check). Native frames never retained; binned
superpixel npz retained (<30 GB total retained). Max 1 computing
worker, load<35 launch gate (start nothing at >=40), keep 1 core
free, nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR threads=1
set before numpy import in every script. Folders ONLY
code/muse_smoothpfsc, work/muse_smoothpfsc, skydex/muse_smoothpfsc.
No git/PRs/submissions. Skydex via code/skydex/match.py on the
existing index (no rebuild by this agent). SIMBAD/NED cones ONLY
for finalists passing all prior frozen checks, each service
controlled first on Abell 3128 (600 arcsec cone) as in wave-6,
failures recorded NOT CHECKED with date/reason; generic client
name, no personal details in any request.

## Draft rule
Extension entry in skydex/muse_smoothpfsc/ referencing the wave-6
entry roman-edfs-pfac-smoothed-lsb-dwarf-search-limits: candidate
entry only if >=1 NEW (extension-area, deduped) survivor passes
C1-C6 + class D after A6 adjudication; otherwise scoped limits
extension (footprint/area, real vs controls extension-only and
pooled, wave-6 injection grid cited, survivor classification
summary, failures/not-checked). Credit Muse Ember 1.1 ONLY per
wave-7 brief (entry credit lines: discoverer "@pmcao, Anna Cao,
Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with Muse
Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao,
with the analysis carried out by Muse Ember 1.1 (AI agent) on the
public products" — carried over from wave-6 as corrected).
Staging: <=95 files, <4 MB total, <=500 KB/file, <=150 KB/cutout,
proven grep-before-sed planted-file test (if grep ...; then
exit 1; fi), scratch dry-run, offline validator recorded.

## Amendments
(none at freeze; append dated amendments with reason and what
had been seen before any change.)

## Amendment 1, 2026-12-13 (bug fix before any second-filter result was used)
First run of 05_secondfilter.py grouped by a one-element list,
so the cell key was a tuple, the F106-visit lookup always missed,
and every provisional survivor was written "no F106 coadd" with
C5=False. That output was recognised as a bug from the log
(all 29 cells, including cells known from inventory to have
F106 coadds) and discarded without interpreting any value; the
grouping was fixed to groupby("cell") and the stage rerun.
No other rule changed.

## Amendment 2, 2026-12-13 (overlap accounting; after full detection, before novelty checks)
What was seen: the chosen coadds come from several visit
tessellations (v020/v040/v060/v080/v100...) whose sky cells overlap
on the sky (e.g. identical survivor ra/dec in cells
270p72x63y37 and 270p72x63y63, both v10002001001003). Per-cell
area/count sums therefore double-count overlapping sky. The frozen
per-cell pipeline and counts are unchanged and remain the headline
pipeline counts; in addition, unique-sky accounting is reported:
unique covered area by rasterising valid superpixels onto a common
tangent-plane grid (10_unique.py, approximate), and extension
survivors sky-deduped within 10 arcsec. No cut or class changed.

## Amendment 3, 2026-12-13 (final C4 adjudication of the 6 provisional finalists; after stamp inspection and cone checks)
What had been seen: after Amendment-6 adjudication, 6 extension
survivors (S3108, S8050, S11198, S11235, S12303, S13542) passed
C1+C5 and class D operationally; SIMBAD/NED cones (controls OK)
returned no SIMBAD rows and NED neighbours at 11-13 arcsec for
three of them (S8050, S11198, S12303); Skydex match.py found no
match within 60 arcsec for five and table rows at 33 arcsec for
S3108, whose sky position is also survivor S29375 (1.1 arcsec away,
higher S/N) classified G in an overlapping coadd. Native stamps
(60x60 arcsec, figs/stamps/<pid>.png) for all six were then
inspected: every one is dominated by a bright compact core, a
diffraction-spike streak through the peak, or wing leakage at the
edge of a large masked bright neighbour — none shows isolated
smooth diffuse light. Frozen C4 defines class D as diffuse light
"not dominated by a high surface brightness core" (the text wave-6
Amendment 6 applied); the Amendment-4 operational proxy missed
these because their adjacent rings are elevated. The six are
therefore reclassified out of D by 11_adjudicate_final.py with
per-object reasons (S3108 G, S8050 H, S11198 G, S11235 H,
S12303 H, S13542 A), preserving prior classes in columns.
Consequence: zero extension candidates pass C1-C6; the entry is a
scoped limits extension. No other survivor class changes.
