# muse_voiddwarfs — frozen rules (written BEFORE any in-void dwarf count)

Date frozen: 2026-12-13 02:03 UTC. Any later change = dated amendment
stating what had already been seen. No in-void Tier-1 count, ranking, or
pixel stamp for this search had been computed at freeze time. At freeze
time I had read: AGENTS_COMMON.md, progress.md §§2,3,7, the muse_voids
section of progress-muse.md, work/muse_voids/HANDOFF.md + RULES.md +
regions_all.csv + centres_summary.csv + summary.txt, the parent-sample
column list of work/muse_mergers/parent_1049.parquet, and the headers of
the dedupe tables (smoothdwarfs/satclumps/clusters). Load gate per brief:
max 1 computing worker, start only while 1-min load <35 (read 12.74 at
freeze), keep 1 core free, nice -n 19 ionice -c3, thread vars =1.

## Question
Are there small/faint extended (apparent dwarf-galaxy-like) sources inside
the frozen wave-6 (muse_voids) 2D void apertures in programs 1049/1062/1084,
at a rate (per unit area) above the field rate outside the voids under
identical cuts? Apparent only: NO distance, NO 3D void membership, NO
dwarf luminosity claim. Void membership is 2D projected only (inherited
caveat: most sources have no redshift; a 2D underdensity is not a 3D void).

## Frozen void definition (read-only reuse of muse_voids outputs)
- Fields 1049 (COSMOS), 1062 (EDFS), 1084 (PFAC).
- Void centres: work/muse_voids/centres_<prog>.csv rows with
  eligible=True AND void_full=True (R=4.0 arcmin apertures, threshold
  N<=0.60x eligible-centre median, depth-qualified coverage>=0.90,
  bright-source exclusion as frozen there). Counts frozen there:
  109 / 86 / 87 void centres.
- Void union: union of the R=4 arcmin circles about those centres.
  A source is IN-VOID iff its centre lies within 4.0 arcmin of any
  void_full centre. (This matches the muse_voids void-galaxies union
  definition.)
- Frozen region list (all covered): work/muse_voids/regions_all.csv
  rows limit=full (20 regions: 7x1049, 7x1062, 6x1084, components with
  >=5 grid cells). Per-region tables are reported for every region.
- Searched/control area (frozen, for area normalisation): 0.25-arcmin
  grid points over each field bounding box; a point is in the searched
  (eligible) area if within 4.0 arcmin of any eligible centre
  (eligible=True, void or not) in centres_<prog>.csv. In-void area =
  searched points within 4.0 arcmin of any void_full centre; control
  area = searched points not in-void. Areas = point count x (0.25 arcmin)^2,
  reported in arcmin^2 and deg^2, per field and pooled. This eligible-centre
  union is the stated footprint proxy (residual <10% aperture coverage
  holes inherited from muse_voids are a stated bias).

## Parent sample (frozen, read-only)
work/muse_mergers/parent_<prog>.parquet (64073/90041/217586 rows; frozen
there: 18.0<=m158<=24.0, median aper08 S/N>=8, median is_extended>0.5,
semimajor>=0.12 arcsec, fluxfrac_radius_50>=0.12 arcsec, psf_flags==0,
nrows>=3, nvis>=2). Not edited here.

## Tier-1 dwarf-candidate catalogue definition (frozen, apparent only)
A parent row is a Tier-1 dwarf-candidate iff ALL hold:
- magnitude: 22.0 <= m158 <= 24.0 (faint end of the parent sample);
- size (small but resolved): 0.20 <= r50 <= 1.00 arcsec AND
  0.20 <= semimajor <= 1.50 arcsec;
- not elongated/blended-looking: ellipticity <= 0.75;
- isolation (catalogue): nn_distance >= 2.0 arcsec;
- colour: match within 0.6 arcsec to work/muse_clusters/cat/sample2_<prog>.parquet
  (read-only; C1 = m_short - m158 as defined there) with finite C1 and
  -0.5 <= C1 <= 2.5 (broad galaxy-like range; excludes extreme-colour
  artefact tails). Unmatched rows FAIL Tier-1 (stated completeness cost);
- no OTHER_BAD_PIXEL-style flag cut (parent already requires psf_flags==0;
  that inherited cost is stated, not silently widened).
Tier-1 is an apparent catalogue class, not a dwarf identification:
background galaxies, blends and artefacts are expected contaminants and
are bounded by the pixel stage and the control-field rate.

## Rates (frozen)
Per field and pooled: Tier-1 count in-void, Tier-1 count in control area,
areas above, rates per deg^2 with Poisson errors (sqrt(N)); rate ratio
void/control with propagated Poisson error. Also Tier-1 fraction of all
parent galaxies in-void vs control (per-galaxy rate), and per-region
Tier-1 counts/rates for all 20 frozen regions (region assignment: nearest
region centre by angular separation among regions of the same field;
a source in the union may be assigned to the nearest region even outside
that region's own cells — the union membership is primary, region is a
bookkeeping partition). Photo-z tier (1084 only, descriptive): Tier-1
sources matched within 1 arcsec to work/muse_photoz/sample_photoz.parquet
with finite z_phot — report median z_phot in-void vs control, with wave-3
limits inherited (NMAD 0.086 valid z<0.5 only, slope 0.24); 1049/1062
photo-z NOT CHECKED (no wave-3 table). No distance is claimed from photo-z.

## Tier-2 pixel-check subset (frozen ranking, before seeing Tier-1 survivors)
Pixel-checking every Tier-1 source (expected thousands) is not feasible;
the pixel subset is therefore frozen here, before any Tier-1 list is
inspected: per frozen region (20 regions), up to 3 Tier-1 in-void sources
ranked by (1) highest mean surface brightness proxy mu_r50 =
m158 + 2.5*log10(pi * r50^2) (most diffuse first — LSB dwarf-like),
tie-break (2) largest nn_distance, tie-break (3) smallest ra. Additional
Tier-2 eligibility (applied before ranking, frozen): nn_distance >= 3.0
arcsec AND no parent source with m158 < 20.0 within 20 arcsec (bright-
neighbour wing guard). Maximum 60 pixel targets; the truncation (Tier-1
total vs Tier-2 checked) is reported honestly. Every Tier-2 target is
pixel-checked; no other source is advanced as a candidate.

## Pixel criteria (frozen)
L3 F158 stamps (up to 3 visits, photlib logic copied from muse_voids /
muse_mergers; needed cells only, files deleted after use, nothing retained
except small PNG montages in work/). Quantitative PASS requires all:
finite fraction >=0.80; r=0.50 arcsec aperture flux >=5 sigma (sigma =
robust scatter of same-size apertures on a grid >=2 arcsec from centre);
flux(r<=0.11 arcsec)/flux(r<=0.50 arcsec) < 0.70 (extended, not
single-pixel). Visual class from the montage (single reviewer, this agent):
S smooth extended / G compact galaxy-like extended / A artefact
(spike, edge, hole, single pixel, detector pattern) / B blend (multiple
peaks within 2 arcsec) / U unclear. Pixel PASS = quantitative pass AND
class S or G. Second filter: stamp in the other available filter for the
cell where a meta key exists; record r=0.50 SNR (detection stated if
>=3 sigma; no-coverage recorded as not checked, not a failure). Latent
test: NOT APPLICABLE, stated (evidence is multi-visit L3 coadds, parent
nvis>=2; no single-date/single-visit source is claimed).

## Dedupe (frozen, read-only tables, flags not silent drops)
Tier-2 pixel passers matched against:
- work/muse_smoothdwarfs/results/survivors.csv (radius 10 arcsec);
- work/muse_satclumps/results/candidate_table_all.csv (radius 60 arcsec
  to the clump centre; flag overlap, clump is an aperture statistic);
- work/muse_clusters/results/candidates3_<prog>.csv (radius 60 arcsec).
Any match is flagged in the per-object table with table name and
separation; a matched object is not presented as new.

## Known-object checks (frozen, finalists = pixel passers only)
Skydex index via code/skydex/match.py (existing index, no rebuild),
radius 10 arcsec, added to the CSV input method of match.py --csv.
SIMBAD Harvard TAP cones, radius 10 arcsec, control cone on NGC 6543
through the same path first (must return a match); query date recorded;
failure of the path = "not checked" with reason. <=4 concurrent requests
per host (sequential here), generic client name, no personal details.
DESI/NED: not checked beyond the above unless a local read-only table is
already used by muse_voids for 1084 (stated per object).

## Candidate rule (frozen)
Candidate = Tier-1 AND Tier-2 pixel PASS AND second-filter detection or
no-coverage flagged AND no dedupe flag AND no SIMBAD match within
10 arcsec AND no Skydex match within 10 arcsec. Draft in
skydex/muse_voiddwarfs/ only for candidates passing all of the above;
otherwise a scoped limits entry (voids covered, areas, real vs control
rates, Tier-2 pixel outcomes, sensitivity bounded by parent cuts
m158<=24.0/sn08>=8 — no pixel injection was run, stated plainly).
Credit in any draft (Muse-Ember wave wording, as in the staged
muse_voids entry): discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
out by Muse Ember 1.1 (AI agent) on the public products".
Staging: <=95 files, <4 MB total, <=500 KB/file, <=150 KB/cutout;
leftover-path test written as `if grep ...; then exit 1; fi` proven with
a planted bad file in a scratch dry run; offline validator run;
scratch checkout deleted after.

## Amendments
### A1 - 2026-12-13 (after first 03_checks run; formatting bug only)
Seen: pixel stage complete (60 Tier-2 checked, 38 quant+visual S/G passers
before catalogue checks), Skydex 0/38 matches, dedupe 1 flag. SIMBAD
control (NGC 6543) OK but all 38 cones returned HTTP 400: the query used
%r on numpy float64 values, emitting np.float64(...) literals. Fix:
float() conversion before formatting; cones rerun identically otherwise.
No cuts changed. The 400 run is recorded in 03.log and superseded.

### A2 - 2026-12-13 (duplicate parent rows in Tier-2 R12)
Seen in the frozen Tier-2 table printed by 01: VD-1084-R12-1 and
VD-1084-R12-2 lie 0.27 arcsec apart (duplicate parent rows of one stamp
source, both on the spike in the montage, both pixel FAIL class A).
Handling: both were pixel-checked as frozen; they are counted once as one
object in any candidate presentation (moot here — both fail pixel).
