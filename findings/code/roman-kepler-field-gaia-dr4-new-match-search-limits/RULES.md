# muse_kepgaia4new — frozen rules

Date frozen: 2026-12-13 15:57 UTC, BEFORE any Gaia DR4 matching for the
Kepler tile (after the novelty gate below, before sample matching counts).
Worker cap (task brief): **max 1 computing worker**, 1-minute load <35
re-checked before every launch, keep 1 core on kurn free, everything
`nice -n 19 ionice -c3`, thread vars
OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=NUMEXPR_NUM_THREADS=1
set before numpy import, <=~20 GB per process. Folders ONLY:
`code/muse_kepgaia4new/`, `work/muse_kepgaia4new/`,
`skydex/muse_kepgaia4new/`. No git/PRs/submissions.

## Question
Gaia DR4-new Roman matches in the Kepler-field Roman tile(s), program 1087:
(a) Roman sources newly matched in DR4 (DR4 match, no DR3 counterpart,
parallax/PM-supported), and (b) DR4 sources with no DR3 counterpart that
gain a Roman proper-motion match (i.e. the DR4 match lands on a known
Roman-vs-PS1 mover from the pm Kepler lists). Field remainder of
muse_gaia4new (1049/1062/1084, PR 1210) and muse_gaiadr4new (stopped
duplicate; its cached 1049 tiles are NOT this field and are not re-queried
or reused here).

## Novelty gate (done 2026-12-13 before this freeze; PASSED, proceed)
- Skydex index (`code/skydex/match.py --program 1087`, index commit
  718a119bd1ae6ff779cee92c5c9772e2f1e1f85c 2026-12-13T13:57:12Z, 845
  findings): program-1087 lines include the DR3-era Kepler PM batch
  `roman-ps1-kepler-field-faint-proper-motion-candidates` (804 objects,
  PR 875) and ONE single-object DR4 entry,
  `gaia-dr4-2080412755816404224-accelerating-white-dwarf`
  (RA 295.602784, Dec +46.336754 — inside this tile) — that object is
  flagged "known Skydex DR4 object, not re-claimed" in this search.
  No Kepler-tile DR4-vs-DR3 newly-matched entry exists in the index.
- `work/muse_gaia4new/RULES.md`+`HANDOFF.md` (read fully): samples are the
  gaiaorphans bright samples of 1049/1062/1084 only (F158<=20); matching
  recipe and new-match definition (a)-(d) below replicate that search.
  No 1087 coverage. PR 1210 objects are deep-field only (dedupe check
  within 2 arcsec recorded anyway).
- `skydex/muse_gaiadr4*/` + `work/muse_gaiadr4*/RULES.md`/`HANDOFF.md`
  audited: gaiadr4new = stopped duplicate of gaia4new (1049/1062/1084),
  gaiadr4bulgenew = 1054 bulge, gaiadr4agnvar = 1062+1018, gaiadr4ecliptic
  = 1020/1083, gaiadr4m13 = 1055, gaiadr4lmcpm/lmcxp/varlmc = 1018/1006,
  gaiadr4nss/alert/sso/bulgepm/bulgenss/exobulge = other footprints.
  None covers program 1087 / the Kepler tile. Kepler DR4-new is NOT
  substantively covered; proceed. (If this gate had failed: stop, HANDOFF
  with duplicate evidence, no counts — not the case.)

## Kepler Roman footprint (exact, frozen)
Program 1087, F146 only. 988 L4 exposure catalogues (dates 2026-10-09,
2026-10-10, 2026-11-03 per `work/pm/kepler1087/plan.txt`), 17,784
exposure-detector footprints (`work/pm/kepler1087/footprint_det.csv`),
145.5 deg^2 covered at least once. Search cones frozen = the pm tile
cones `work/pm/kepler1087/cones.csv`: 314 cones, radius 0.5 deg, whose
union covers the footprint with 21% overlap and no gaps (pm plan note).
The Roman sample (below) is built from exactly these 988 exposures, so
the sample footprint is by construction inside the cone union.

## Roman sample (frozen; built before matching, from pm cache read-only)
Source files: `work/pm/kepler1087/roman/*_f146.parquet` (988 L4 per-exposure
catalogues, columns incl. ra_psf/dec_psf, psf_flux/psf_flux_err, sharpness,
is_extended, x_psf/y_psf, det). Read-only reuse; no re-download.
Per-detection cuts (frozen, analogues of gaia4new/gaiaorphans bright sample
adapted to the single F146 filter of this program):
- F146 AB = 31.4 - 2.5*log10(psf_flux[nJy]) <= 20.0
- S/N = psf_flux/psf_flux_err >= 10
- is_extended == False; 0.3 <= sharpness <= 1.3
- No image_flags cut (OTHER_BAD_PIXEL cost lesson, AGENTS_COMMON).
Clustering: detections linked within 1.0 arcsec (greedy grid clustering in
RA/Dec order); a cluster is a sample source iff >=3 detections.
Sample source position: median ra_psf/dec_psf of its detections.
Sample magnitude: median F146 of detections. Epoch: per-detection MJD from
`footprint_det.csv` (exp -> mjd map); sample epoch = median MJD of its
detections; field epoch = median of sample epochs (for propagation).
Tiers (frozen): T1 F146<=19.0; T2 19.0<F146<=20.0.
Recorded per source: n_detections, n_distinct_dates (MJD integer days),
n_detectors, median sharpness, best (highest S/N) detection exp/det/x/y
(for pixel stamps), min separation to another sample source.

## Gaia queries (frozen)
Service: ESA TAP sync `https://gea.esac.esa.int/tap-server/tap/sync`,
generic UA `sky-kepgaia4new/1.0`, sequential 1 concurrent, timeout 180 s,
max 3 attempts/query with 5 s back-off. Read-only; failures recorded per
cone as NOT CHECKED for that cone (never trusted as empty).
1. Must-return canary FIRST on gaiadr4.gaia_source: Sirius-field cone
   (RA 101.287, Dec -16.716, r=0.1 deg) must return >0 rows, else STOP
   (DR4 branch NOT CHECKED). Also a 2-arcsec round-trip on a returned row.
2. DR4: CIRCLE cones r=0.5 deg at the 314 cones.csv centres, columns
   source_id,ra,dec,pmra,pmra_error,pmdec,pmdec_error,parallax,
   parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,ruwe,
   ref_epoch; cache each cone CSV under work/muse_kepgaia4new/gaia/;
   merge dedupe by source_id. Cones failing after retries are logged
   and excluded; footprint completeness = succeeded cones / 314 stated.
   (BETWEEN boxes are known to hit the server 60 s cap from gaia4new A1/A2;
   cones are the frozen path.)
3. DR3 (read-only reuse, no re-query): merge pm cache
   `work/pm/kepler1087/gaia/cone_*.parquet` (314 DR3 cones; dedupe by
   source_id; columns verified: pmra/pmdec+errors, parallax+error,
   phot_g_mean_mag, bp_rp; no ref_epoch column -> 2016.0 frozen).

## Matching (frozen; replicates gaia4new/gaiaorphans recipe)
Propagate each Gaia source with finite pmra/pmdec from its ref_epoch
(DR4: per-row ref_epoch if finite else 2017.5; DR3: 2016.0) to the field
median Roman epoch; 2-parameter sources stay at catalogue position.
- Primary tier: propagated position within 1.0 arcsec.
- Catalogue tier: no-PM sources at catalogue position within 1.0 arcsec.
  (In the gaiaorphans recipe both reduce to: distance to propagated
  position <=1.0" for PM sources, catalogue distance <=1.0" otherwise;
  implemented identically for DR4 and DR3.)
- Extended tier (recorded, never a match): 1.0-5.0 arcsec.
- Sensitivity tally at 2.0 arcsec recorded, does not define "new".
Identical radii/tiers for DR4 and DR3.

### New-match definition (frozen, = gaia4new (a)-(d) with Kepler dedupe)
A Roman source is a **DR4-new candidate** iff ALL of:
(a) DR4 match in the 1.0 arcsec primary/catalogue tier;
(b) parallax S/N >=3 (parallax>0, finite) OR proper-motion S/N >=3
    (sqrt((pmra/pmra_err)^2+(pmdec/pmdec_err)^2));
(c) NO DR3 match in the same 1.0 arcsec tiers (a DR3 extended-tier
    neighbour 1-5 arcsec does NOT disqualify but is recorded);
(d) not within 2.0 arcsec of any dedupe list: pm Kepler lists
    `work/pm/kepler1087/products/kepler_candidates.csv` (804),
    `kepler_confirmed_all.csv`; `list_known.csv` published-motion rows;
    Skydex gaia-dr4-2080412755816404224 position; gaia4new PR1210
    new_candidates (deep fields; overlap not expected, still checked).
    Matches to (d) are flagged with the list name and excluded from "new".
Class (b) of the question: DR4-matched, no DR3 match, parallax/PM S/N>=3
objects that DO fall on a pm Kepler list object are tallied separately as
"DR4-new gain on a Roman PM object" — reported, not claimed as new.
Report per tier (T1/T2/ALL): DR4-matched, DR3-matched, both, new per (b),
new without (b), DR4-only any, parallax-tier subset (parallax S/N>=3),
real vs each shifted control.

### Controls (frozen)
Shift every Roman sample position by +-60 arcsec in RA and Dec (4 shifts,
cos(dec) applied), re-run identical DR4 and DR3 matching; report
matched/new counts per shift. Chance new-match rate = shifted new counts.

## Per-object follow-up for new candidates (frozen, in order)
1. DR4 astrometry (parallax/SN, PM/SN, total PM, G/BP/RP/BP-RP, RUWE),
   implied distance 1000/parallax pc only if parallax S/N>=3 (inferred,
   Lutz-Kelker caveat).
2. Roman: F146 median, n_detections, n_dates, n_detectors, sharpness.
3. Dedupe flags from (d) + DR3 extended neighbour + nearest sample source.
4. Skydex index check via code/skydex/match.py cones (10 arcsec) on the
   index version recorded at gate time (or later rebuild noted).
5. Pixel check (claimed subset only): L2 F146 stamps for the best
   detection exposure of each claimed candidate (needed stamps only;
   downloaded _cal.asdf deleted after rendering). PASS = compact stellar
   PSF centred within ~2 px of the cross; absent/offset/blended = FAIL.
   Ranked subset frozen: all parallax-S/N>=3 new candidates plus the
   highest PM-S/N new candidates, at most 24 stamps; only pixel-PASS
   objects are claimed individually; other new matches are listed as
   unpixelchecked population counts.
6. **Latent statement (frozen):** candidates are pooled-catalogue sources
   (>=3 detections; dates/detectors recorded), not single-exposure claims,
   so the latent-predecessor test is inapplicable to the claimed
   *population*. Any candidate with detections on a single date is
   flagged single-date; for a claimed single-date candidate the
   predecessor-exposure test (same detector/pixel in the preceding
   exposure, bright-star check) is run on its stamp exposure sequence or
   the object is not claimed and recorded NOT CHECKED.

## Skydex drafting (frozen)
Draft in skydex/muse_kepgaia4new/ ONLY for objects passing (a)-(d) plus
pixel PASS; otherwise a scoped limits/search entry. Credit (task brief):
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Staging proven: grep-before-sed planted-bad-file test in a scratch dry-run,
offline validator exit 0, limits <=95 files / <4 MB / <=500 KB per file /
<=150 KB per cutout / short_description <=120 chars; staging script fails
if file-count or total-size limits are exceeded.

## Amendments
### A0 — 2026-12-13 (before any matching; epoch conversion correction)
Seen while building the sample: muse_gaia4new/03_match.py converts the
Roman MJD with `2016.0+(mjd-51544.5)/365.25`, which for mjd~61358 gives
year ~2042.7 (51544.5 is MJD of J2000.0). The correct conversion to Julian
year is `2000.0+(mjd-51544.5)/365.25` (= 2026.8 for this field, matching
pm tR~2026.84). This search uses the correct conversion; radii, tiers and
the new-match definition are unchanged. Consequence vs PR1210 counts may
differ slightly for high-PM sources; disclosed here, not hidden.

### A1 — 2026-12-13 (after first DR4 pass, BEFORE matching; query mechanics only)
Seen: cones 61, 297, 311 failed with HTTP 503 after 3 attempts each
(311/314 cones succeeded, 9,382,245 unique DR4 rows). Amendment: one
additional retry round for failed cones only (cached cones skipped),
same endpoint/UA/columns. If still failing: recorded NOT CHECKED, and
sample sources whose position falls only in failed cone(s) are counted
and excluded from DR4-new claims (DR3 side has no such hole).

(none other; any later change dated here with reason, before use)
