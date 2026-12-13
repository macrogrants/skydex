# muse_intragroupstars — frozen rules (written BEFORE any cluster count in this search)

Date frozen: 2026-12-13 ~14:10 UTC. Any later change = dated amendment stating
what had already been seen. Design checks done before freezing (no cluster
aperture/radial count computed): AGENTS_COMMON.md fully read; progress.md
§§2,3,7 read; progress-muse.md icl/clusters sections read; ICL RULES/HANDOFF/
results read (centres read-only); gc_outer RULES read (distinct: GC-box counts
around nearby galaxies). Calibration script 01_calibrate.py run BEFORE freezing
and inspected: morphology-match rates (100% of sample2 within 0.5 arcsec in all
4 programs), point-cut pass fractions (1049: 0.371, 1061: 0.148, 1062: 0.394,
1084: 0.189 of matched sample2), C1 (short-F158 colour) percentiles for bright
point-like sources and for faint point-like sources per program (in
work/muse_intragroupstars/results/calibration.txt), and extended-source
semimajor percentiles. NO count within any cluster aperture/annulus/bin was
computed or inspected before this file.

## Scope
NEW measurement (not a discovery claim by itself): resolved point-like source
counts BETWEEN galaxies around the 19 known clusters of the ICL search
(Abell 3128 + wave-1 matched clusters in 1049/1062/1084), galaxy bodies masked,
versus same-field annulus backgrounds and 8 offset controls per cluster
(ICL-style scatter errors), split by colour tier, with radial profiles and
catalogue-level clump injections. Distinct from wave-3 ICL (diffuse light
profiles, PR 784) and wave-6 gc_outer (GC-box counts around nearby galaxies,
PR 853): here the signal is resolved catalogue point sources outside masked
galaxy bodies, around clusters. Excess fractions are claimed only under the
frozen claim rule (§Pass); otherwise scoped limits. No individual source/core
is claimed (measurement entry); pixel checks are therefore not performed
unless that changes by dated amendment.

## Resources (binding)
Max 1 computing worker (this task); launch only while 1-min load < 35
(task gate; also never at >=32 without re-checking per AGENTS_COMMON 32-core
ceiling — in practice the stricter observed load is used), keep 1 core free;
`nice -n 19 ionice -c3`; OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 in os.environ
before numpy/scipy import; no process >~20 GB; retained footprint kept small
(cached catalogues are read-only reuse, nothing downloaded). Own folders only:
code/muse_intragroupstars/, work/muse_intragroupstars/,
skydex/muse_intragroupstars/. Read-only reuse: work/muse_icl/results/
clusters_chosen.csv (centres), work/muse_clusters/cat/{merged,sample2}_<prog>.
parquet, cached L3 morphology work/highz/cat/<prog>/ (1049/1062/1084) and
work/muse_clusters/catraw/1061/. No git/PRs/submissions; outside queries
read-only, generic client, none planned beyond the local Skydex index.

## Frozen cluster list (19, = ICL frozen list)
Machine-copied from work/muse_icl/results/clusters_chosen.csv into
work/muse_intragroupstars/results/centres19.csv by a short step before
freezing: Abell 3128 primary (1061, 52.7347, -52.4720, ACT-CL J0330.9-5228,
z=0.060 from ICL/wave-1) + 14 in 1049, 1 in 1062, 3 in 1084 (wave-1 matched,
deduped by SIMBAD name; see ICL RULES §Frozen cluster list). No other clusters.

## Skydex novelty check (done before counting, 2026-12-13)
Index work/skydex_index VERSION.txt: commit 718a119bd1ae6ff779cee92c5c9772e2f1e1f85c
(2026-12-13T13:57:12Z), 845 findings. match.py --csv centres19.csv radius 60
arcsec (output results/skydex_match60.csv): matches at these centres are the
prior BCG-envelope, arc, ICL, jellyfish, shear, cluster-limits and other
table entries at the same known clusters. grep of findings.csv for
"intracluster star|intragroup star|resolved star" -> no hits. No prior
resolved intragroup/intracluster star-count entry exists at these centres;
this measurement is new and distinct as scoped above. match.py used as-is,
no index rebuild by this agent.

## Point-like sample (frozen)
Base: wave-1 deduped sample2_<prog>.parquet (inherited cuts, code/muse_clusters/
01_build_catalog.py + 01b_dedup.py: sn158>=5, snshort>=3, 17<=m158<=26.5,
psf_flags F158 == 0, finite C1; positions deduplicated).
Morphology join: nearest F158 row of the cached L3 catalogue (highz for
1049/1062/1084; muse_clusters catraw for 1061, which has no highz cache),
morphology deduped on a 0.5-arcsec grid (first row kept), match tolerance
0.5 arcsec (calibration: 100% matched). Point-like cuts (F158 morphology only,
identical thresholds to muse_gc parent §2): is_extended == False,
fluxfrac_radius_50 <= 0.22 arcsec, |sharpness| <= 2.0, ellipticity <= 0.5,
nn_distance >= 0.8 arcsec. Flags (image/psf) are not extra cuts beyond the
inherited sample2 psf_flags==0.
Primary sample further requires: sn158 >= 8, snshort >= 5, 20 <= m158 <= 26.5.
(m158<20 bright sources — mostly foreground stars and galaxy cores — are
excluded from the primary sample by the magnitude cut; stated limitation.)
Short filter per program (wave-1): 1049/1061/1062 = F062, 1084 = F106.
Colour C1 = m_short - m158 (catalogue C1 column).
Colour tiers (frozen from the pre-count calibration loci):
- F062 programs (1049, 1061, 1062): blue C1 < 0.7; mid 0.7 <= C1 <= 1.8;
  red C1 > 1.8. (Bright point-like median C1 1.6-1.8 in these fields;
  faint point-like median ~0.3-0.9.)
- F106 program (1084): blue C1 < 0.25; mid 0.25 <= C1 <= 0.60; red C1 > 0.60.
  (Bright point-like C1 p84=0.38, p95=0.49; faint median ~0.25.)
- "all" tier = union of the three tiers. Tiers are analysed separately and
  combined; the tier edges differ by short filter by construction (stated).

## Galaxy-body masking (frozen)
Mask catalogue per program: morphology-deduped F158 rows with
is_extended == True (the extended/galaxy population of the cached L3
catalogue). Mask radius per extended source from its catalogue size:
r_mask = clamp(4 * semimajor, 1.5, 12) arcsec (semimajor is in arcsec;
extended-source semimajor percentiles from calibration: median ~0.18,
p90 ~0.5-0.6, p99 ~1.2-2.6 arcsec, so most masks are 1.5 arcsec and only
large galaxies get up to 12 arcsec — stated plainly as a limitation: faint
small galaxies are masked only at their cores, and their outskirts leak;
the offset/annulus controls bound the leakage empirically).
A point source is EXCLUDED from all counts if it lies within r_mask of any
extended source (nearest-extended search radius 12 arcsec). Area fractions:
a grid point is masked if within r_mask of any extended source (same rule).
No magnitude-grown bright-star mask is applied to the point sample beyond
the m158>=20 primary cut (stated).

## Coverage and usable area (frozen)
Coverage proxy: a grid point (step 4 arcsec, tangent plane at the cluster
centre, galactocentric—cluster-centric—offsets in arcsec) is "covered" if
>= 1 merged-catalogue F158 source (work/muse_clusters/cat/merged_<prog>,
all fl158>0 detections) lies within 20 arcsec. Usable = covered AND not
masked. Usable area of any region = n_usable_grid * 16 arcsec^2.
Coverage fraction of a region = usable area / geometric area.
Grid extends to 850 arcsec (others) / 1250 arcsec (Abell) from the cluster
centre so that offset-centre apertures/annuli are included; regions beyond
the grid are not used. Edge effect within 20 arcsec of the catalogue
footprint edge understates coverage (stated); coverage fractions are
reported per bin/aperture/annulus regardless.

## Radial design, primary aperture, backgrounds, controls (frozen)
Bins (arcsec), mirroring ICL: others 0-15,15-30,30-50,50-75,75-105,105-140,
140-180,180-230,230-290; Abell 0-30,30-60,60-100,100-150,150-210,210-280,
280-360,360-450.
Primary aperture ("between galaxies", outside the core): others 30-180
arcsec (bins 30-50..140-180); Abell 60-360 arcsec (bins 60-100..280-360).
Background annulus (same centre): others 320-450 arcsec; Abell 550-700
arcsec. Density rho_bg = N_annulus_usable_counts / A_annulus_usable.
Offset controls: 8 centres at 360 arcsec (others) / 560 arcsec (Abell) from
the cluster centre, every 45 degrees (ICL A1 geometry), each with the same
aperture and annulus relative to itself and its own background density.
A centre (real or offset) is VALID for a tier if aperture coverage
fraction >= 0.5 and annulus coverage fraction >= 0.5 and annulus usable
area > 0. Cluster headline requires the real centre valid and >= 4 valid
offsets; otherwise the cluster/tier is recorded FAILED (coverage or
ctrl_poor) and cannot pass (limits quoted only where a valid real centre
exists, scoped to the usable area).
Excess count for a centre: E = N_ap - rho_bg * A_ap_usable (counts in the
usable part of the aperture only; no extrapolation to masked/uncovered
area). Per-bin excess counts analogously (bin count - rho_bg_centre *
A_bin_usable), rho_bg from that centre's own annulus.
Errors: sigma_scatter = sample SD (ddof=1) of the valid offset excesses
(ICL method; includes field-to-field systematics, not photon noise alone).
Poisson sigma (sqrt(N_ap + N_ann*(A_ap/A_ann)^2)) is reported secondarily.
Quadrants: the primary aperture split in 4 PA quadrants (east of north);
quadrant excess = N_quad - rho_bg(centre annulus) * A_quad_usable; a
quadrant is valid if its usable coverage fraction >= 0.5.

## Frozen pass criterion (per cluster, per tier incl. "all")
PASS iff ALL hold:
1. Real excess E_real > 3 * sigma_scatter;
2. at least 2 radial bins with r_out <= 180 arcsec (Abell <= 360) each have
   bin excess > 2 * sigma_bin_scatter (SD of valid offset bin excesses;
   bins also require real-centre bin coverage >= 0.5);
3. quadrant consistency: E_quad > 0 in >= 3 of 4 quadrants, with >= 3
   valid quadrants required;
4. E_real exceeds the offset mean by > 2 * sigma_scatter
   (E_real - mean(E_offsets) > 2 sigma_scatter).
Excess fraction (passing clusters): f_exc = E_real / N_ap_real (fraction of
the aperture primary-sample counts in excess of the annulus expectation;
N_ap_real is the usable-area count). 95% limit (non-passing, valid real
centre): E95 = max(E_real,0) + 1.64*sigma_scatter; f95 = E95 / N_ap_real.
CLAIM RULE (mirroring ICL): excess fractions are claimed in the draft only
for a tier in which >= 2 clusters PASS, or the primary Abell 3128 PASSes in
that tier. Otherwise the entry is a limits entry and any passer is
reported as a candidate excess (not a claimed fraction), per tier.

## Injection plan (catalogue-level clumps, frozen)
At each valid offset centre (per program, pooled analysis): inject
N_inj = {20, 50, 150} synthetic point sources with exponential radial
profile rscale = 60 arcsec (others) / 150 arcsec (Abell) truncated at the
aperture outer edge, azimuth uniform; magnitudes/colours resampled from
that program's real primary-sample (m158, C1) pairs; tier assigned by the
same edges. Synthetic sources landing outside the usable (covered,
unmasked) aperture area are excluded from both the injected-effective
count and the counts (pipeline-consistent). Recovery = (E_injected -
E_base) / N_inj_effective per tier pooled over offsets/programs, using the
identical counting machinery (baseline-subtracted, ICL A6 precedent).
This tests the counting/background/scatter machinery only; it does NOT test
catalogue completeness or point-cut losses for real faint stars (stated
sensitivity limit: real-star sensitivity is worse by the unknown point-cut
completeness at m158>24, bounded only by the bright-star calibration).

## Checks (frozen plan)
- Real vs annulus and vs offsets reported per cluster/tier: N_ap, rho_bg,
  E_real, offset excesses (mean/SD/max), Poisson sigma, coverage/masked
  fractions per bin, quadrant excesses, nearest extended-source distance.
- Injections (§above) per tier/N_inj.
- Skydex: match.py at all 19 centres (done pre-count, above) — recorded;
  no claimed individual source, so no per-source index checks.
- Latent/persistence: counts rest on L3 coadd catalogues aggregated over
  visits/cells (wave-1 merged/sample2 medians per source), not a single
  exposure or a claimed faint source; the predecessor-exposure latent
  test does not apply (same reasoning as ICL/jellyfish). Bright-point
  contamination is limited by the m158>=20 cut; diffraction spikes are not
  modelled (stated limitation).

## Draft rule (frozen)
skydex/muse_intragroupstars/ measurement/limits entry: staging script with
`if grep ...; then exit 1; fi` leftover-path test proven by a planted bad
file in a scratch dry-run (grep BEFORE any sed; no sed normalisation),
<=95 staged files, <4 MB total, <=500 KB/file, <=150 KB/image,
short_description <=120 chars, Muse Ember credit wording:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Offline validator exit code recorded. No "null result" in the title.
claim_type null-result if limits, measurement if fractions claimed
(coordinator pattern from ICL). No git/PRs by the agent.

## Sequence
01_calibrate.py (done, pre-freeze) -> 02_build_sample.py (point sample +
extended mask catalogue + merged coverage positions per program, saved
under work/) -> 03_counts.py (all 19 clusters: profiles, aperture excesses,
offsets, quadrants, per tier) -> 04_inject.py -> 05_figs_tables.py ->
06_make_entry.py -> stage script + scratch dry-run + planted test +
offline validator. Amendments appended below with date/reason/seen-state.

Amendments: none at freeze time.
