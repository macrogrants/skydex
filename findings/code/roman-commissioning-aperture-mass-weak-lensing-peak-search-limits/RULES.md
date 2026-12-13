# muse_weakpeak - frozen rules (dated, before any aperture-mass map)

Date frozen: 2026-12-13 (wave 15). Written AFTER the step-zero audit in
section 1 (catalogue/schema/exposure counts only, plus read-only reuse of the
published muse_shear2pt source products for 1062/1084 described below) and
BEFORE any aperture-mass / tangential-shear map, peak count, or per-cell S/N
was computed for this task. No peak statistic in 1049/1062/1084 was looked at.
Any later change = dated amendment stating what had already been seen.

## 0. Novelty FIRST (stop-if-duplicate gate, checked before freezing)
- Skydex index work/skydex_index/VERSION.txt at freeze time: commit
  70f1cc9f54a659af77409a2a2d03c6a0bfca5beb, 2026-12-13T03:23:57Z, 769 findings.
  grep -iE "shear|aperture|weak.?lens|peak" findings.csv: hits are the known
  cluster tangential-shear measurement, void/supercluster aperture galaxy
  censuses (counts of galaxies, no shapes), and unrelated laser/periodogram
  peaks. No aperture-mass weak-lensing peak catalogue/map entry exists.
- muse_shear2pt (PR1034, code/muse_shear2pt): FIELD two-point xi+/xi- vs pair
  separation for 1062/1084, no cluster/map centre anywhere in the estimator.
  This task: a smoothed tangential-shear (aperture-mass) MAP on a fixed grid
  and its local-peak catalogue vs rotated-source noise. Distinct statistic.
- muse_clustershear (PR988 lineage): cluster-CENTRED tangential stack around
  19 known clusters (mean e_t vs cluster-centric radius). This task has no
  known centre in the estimator; known clusters enter only as post-hoc
  disposition matches (section 6). Distinct.
- PR700 muse_clusters (red-sequence/overdensity search, no shapes) and
  PR874 clusterLF (luminosity functions): no shear map. Distinct.
- No pre-existing code/work/skydex muse_weakpeak folders (verified). STOP
  rule not triggered. If the maps turn out to reproduce only the shear2pt or
  clustershear headline numbers with no new peak information, the entry is
  a limits/measurement entry and says so; no duplicate claim is made.

## 1. Step-zero audit (scope provenance, counts/schema only)
- Shapes live only in per-exposure L4 F158 catalogues (ellipticity +
  orientation_sky; parent sample2 catalogues have no shape columns; cached
  L3 cats have ellipticity but no orientation). Reused read-only audit
  (muse_clustershear via muse_shear2pt work/muse_shear2pt/results/
  audit_reuse.csv, source_counts.csv): orientation_sky = astronomical PA
  N-through-E (median WCS agreement 0.25 deg, n=200), phi_math = 90deg-PA_sky,
  e = |e| exp(2i phi_math); extended sigma_e 0.25-0.26 at m20-23.5,
  semimajor 0.54 arcsec (20-22) / 0.37 (22-23.5); at m25-26.5 semimajor
  0.14 arcsec = PSF size, classification unreliable. Per-exp-det PSF median
  vector amplitude median ~0.018.
- 1062/1084 source products: work/muse_shear2pt/results/sources_<prog>.parquet
  (schema verified: ra,dec,m158,...,n_det,e1c,e2c,e1u,e2u,semi_med,nn_med,
  frac_ext; 228279 rows 1062, 108528 rows 1084; primary counts there
  82053/44030 under the cuts in section 3). These are componentwise-median
  PSF-corrected (per-exp-det bright-star median vector subtracted)
  ellipticities matched within 0.6 arcsec to sample2 parents, built by the
  frozen muse_shear2pt code from the public L4 F158 catalogues (1062: all 16
  F158 OK exposures; 1084: first 12 F158 OK by exp id). Reuse is read-only
  copy-in with provenance stated; this task does not refetch those fields.
- 1049 (not in shear2pt): ALL 24 F158 quality-OK exposures in
  data/index/exposures_1049.csv are fetched slim (same columns/cuts as
  muse_shear2pt 02_fetch) and sources built with the same code logic
  (per-exp-det PSF vector, 0.6 arcsec match to sample2_1049). 1049 is a
  60 s COSMOS mosaic; depth is shallower - stated limit, no correction.
- Sample2 parent counts (schema audit only): 1049: 140022 rows,
  ra 149.637-150.856, dec 1.666-2.887. Known-cluster disposition list:
  work/muse_clusterLF/results/clusters_final.csv (14x1049, 1x1062, 3x1084
  in scope; 1061 excluded).

## 2. Source sample (frozen, identical cuts in all three fields)
PRIMARY shear sources per field from the sources_<prog> products:
sample2 m158 in [20.0,24.0] finite, frac_ext >= 0.5, semi_med >= 0.20 arcsec,
nn_med >= 1.0 arcsec, |median e_corr| < 0.9, n_det >= 1. NO colour cut, NO
cluster-member exclusion (field map statistic; foreground dilution stated).
e = e1c + i e2c (PSF-vector-corrected catalogue ellipticity, uncalibrated
response - stated limit). STAR diagnostic sample: frac_ext < 0.5,
m158 in [17.5,21.5], |e_corr| < 0.9, n_det >= 1 (same products).

## 3. Map estimator (frozen)
Tangent plane per field: ra0/dec0 = median ra/dec of primary sources;
x = (ra-ra0) cos(dec0) * 3600, y = (dec-dec0) * 3600 (arcsec).
Scales: sigma in {60, 120, 240} arcsec (aperture labelled by
R_ap = 2 sigma = {120, 240, 480} arcsec). Kernel w(r) = exp(-r^2/(2 sigma^2)),
truncated at r < 2.5 sigma. Grid step = sigma; grid covers the primary
bounding box inset by 2.5 sigma on every side (edge cells excluded by
construction).
Per cell: phi = atan2(dy, dx) for source minus cell centre (math frame, E=x,
N=y); u = e * exp(-2i phi); e_t = -Re(u) (tangential-positive, same sign
convention as clustershear/shear2pt), e_x = -Im(u).
  G = sum(w e_t)/sum(w)     (E-mode aperture-mass/tangential-shear map)
  B = sum(w e_x)/sum(w)     (45-degree B-mode map, same kernel)
Cells kept only if n_eff = (sum w)^2 / sum(w^2) >= 30 AND raw n(r<2.5sigma)
>= 50 (positions/weights only, decided before any trial). This masks empty
mosaic holes without looking at e.
Rotation noise (frozen): 100 trials per field per scale, seed 20261213;
per trial every source PA is rotated by delta ~ U[0, pi) (e *= exp(2i delta),
|e| and positions kept), G_rot and B_rot maps recomputed on identical cells.
sigma_G(cell) = std over trials of G_rot (ddof=1); SNR_E = G/sigma_G.
SNR_B = B/sigma_B analogously. Star maps: identical estimator on the star
sample with 50 rotation trials (seed 20261213), SNR_star at primary cells
by nearest star-grid cell.

## 4. Peak catalogue (frozen)
Per field/scale: local maxima of SNR_E on the kept grid (strictly greater
than all 8 neighbours that are kept cells), SNR_E >= 4.0 = catalogue peaks;
>= 5.0 = strong subset. Non-maximum suppression: sort by SNR_E descending,
suppress any peak within 2 grid steps (2 sigma) of a stronger kept peak.
Coordinates: cell centre converted back from tangent plane.
False-peak estimation (frozen): the identical peak finder (thresholds and
suppression) is run on each of the 100 rotation SNR maps (trial G_rot /
sigma_G of that cell) per field/scale. Report per field/scale: real counts
at >=4 and >=5, rotation-trial mean/min/max and 95th percentile counts,
excess = real - rotation mean. B-mode peak counts at >=4 (same finder on
SNR_B) and star-map peak counts >=4 reported alongside as nulls.

## 5. Planted test (frozen, catalogue level)
Per field at scale sigma=120 arcsec only: plant at the kept grid cell
nearest the field centre a synthetic tangential pattern
delta_e = -g(r) exp(+2i phi), g(r) = 0.05 exp(-r^2/(2*120^2)), r<600 arcsec
(phi = source-centre math angle; this sign gives e_t contribution +g, the
clustershear A2-verified convention). Recompute G at the plant cell.
Pass (per field): (a) planted-minus-original G at that cell agrees with the
direct kernel-weighted mean of planted g over the same sources/weights
within 20%, AND (b) planted-cell SNR increases by >= 3 over the original.
Tests sign/scale/kernel machinery only, not PSF/response.

## 6. Disposition and claim gates (frozen)
Matching to known clusters (clusters_final.csv in-scope centres) within
2 sigma of the peak scale, and catalogue overdensity (sample2 all-source
counts within R_ap vs annulus R_ap..2R_ap area-scaled), are DISPOSITION
ONLY, computed for every catalogue peak; a match neither promotes nor
demotes a peak by itself in the headline counts.
A peak is CLAIM-READY only if ALL hold:
 C1 SNR_E >= 5.0 at its scale.
 C2 |SNR_B| at the same cell < 3 AND no B-mode peak >=4 within 2 sigma.
 C3 |SNR_star| at the nearest star cell < 3.
 C4 At its field/scale, the real >=5 peak count exceeds the 95th percentile
    of the 100 rotation >=5 counts.
 C5 Planted test passes in that field (section 5).
 C6 Catalogue disposition clean: overdensity ratio > 1.0 and no sample2
    source with m158 < 17 within 60 arcsec (bright-star artefact flag).
 C7 Pixel disposition: an L3 F158 stamp at the peak, viewed, shows extended
    galaxy light consistent with a mass overdensity and no edge/spike/latent
    signature. If the pixel step is not performed for a peak, C7 FAILS.
If no peak satisfies C1-C7: NO new cluster/mass claim; report peak counts
and S/N distribution vs rotation/B-mode/star nulls as a search/limits
measurement. Even claim-ready peaks are reported as weak-lensing peak
candidates with disposition, never as confirmed clusters (no redshifts,
no mass calibration).
Latent-image test: N/A for the map statistic (pooled multi-exposure shapes,
no single-date source claimed); stated in the entry. It applies to C7
pixel disposition if a stamp is inspected.

## 7. Discipline
1 worker, nice -n 19 ionice -c3, thread env =1 set before numpy import in
every script, load gate: start a worker only while 1-min load < 27, never
at >= 32 (re-checked per launch). Own folders only: code/muse_weakpeak,
work/muse_weakpeak, skydex/muse_weakpeak. No git/PRs/publishing. Draft:
exactly discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao
and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao
and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on
the public products". claim:/reproduce:/images complete; staging <=95
files, <4 MB total, <500 KB/file, <150 KB/image, planted-bad-file proof in
scratch dry run, offline validator exit 0. Maps are viewed (figures
inspected) before reporting.

## Amendments
### A1 - 2026-12-13 (crash fix, estimator unchanged)
First 04_maps.py run completed 1049 sigma=60 (printed in run_all.log:
kept 2983/4761 cells, 1 peak >=4, 0 >=5, B peaks 0, star peaks 1,
rotation >=4 mean 0.06) then crashed in the planted-test cell selection:
a flat kept-mask was broadcast against the 2-D distance grid. Fix changes
only that indexing line (kept.reshape via kept2d); kernel, cuts, grid,
rotations, peak finder and gates are unchanged. Rerun is deterministic
from the cached sources; the sigma=60 1049 line above is retained for
comparison with the rerun.
### A2 - 2026-12-13 (disposition crash fix, no statistic changed)
First 05_disposition.py run crashed on a prog dtype mismatch
(sample2_1049.0path) before printing any disposition row. Fix normalises
prog to int-string in two comparisons only; gates and matches unchanged.
The 04_maps results (peak_counts.csv, planted.csv) from the completed
gated run are retained as-is.
### A3 - 2026-12-13 (pixel disposition implementation notes)
C7 implementation: the single C1-C6 candidate (1062 sigma=120 peak,
SNR 5.25) lies 174 L3 pixels (9.6 arcsec) from a tile edge in every
nearest single tile (sky-cell corner junction), so 05b_pixels.py builds a
multi-tile L3 mosaic stamp in a common pixel frame and uses the largest
fully finite centred square. First mosaic attempt (12 candidate tiles)
yielded only 171 px (9.4 arcsec) half-width from footprint holes at the
junction; widened to the 40 nearest candidate tiles (other visits) with
the same rule. No gate threshold was changed; C7 passes only if the
resulting stamp is viewed and shows clean extended galaxy light with no
edge, spike or latent signature at the peak.
