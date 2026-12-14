# muse_gaiadr41007xp RULES — frozen 2026-12-14 09:44 UTC, BEFORE any Gaia matching/classification count for program 1007

Search: Gaia DR4 XP spectra/parameters (AP-XP/GSP-Phot in gaiadr4.ap_xp,
gaiadr4.ap_class) for bright Roman point sources in program 1007 (17-pointing
mosaic, RA ~294.3, Dec +46.4, one night 2026-11-14/15): XP stellar-class
outliers (WD-like / subdwarf-like / giant-like) with Roman characterisation.
Method: muse_bulgegaia4xp (PR1259, bulge 1054) read-only — canary-first
sequential cached TAP, PM-propagated <2 arcsec matching, shifted controls,
frozen gaia4xp class clauses copied exactly, supplementary HR diagnostics,
pixel cap 30. Adaptations for 1007 stated here before unblinding.

## Dedup gate (done first, 2026-12-14, on disk)
- muse_bulgegaia4xp: AP-XP classification of bulge 1054 ONLY (PR1259).
- muse_gaia4xp: deep fields 1049/1062/1084 only. muse_gaiadr4lmcxp: LMC only.
- muse_kepxp4 / muse_m13xp4 / muse_eclipticxp4 (wave-11/12 XP agents):
  Kepler tile / M13 / ecliptic 1020-1083 only; grep for 1007 in their
  code/work = no substantive hits (checked 2026-12-14).
- code/work/skydex muse_1007* agents (alert4, brightflux, colvar, cosmic,
  crosstalk, ebls, hotpixels, nss, orphan, persistence, pmroman, skyflat,
  varnative, widebin): grep ap_xp|gspphot|xp_class in their own code/work
  (excluding the ebls scratch skydex mirror) finds no AP-XP classification;
  1007nss only records gaia_source column names incl distance_gspphot.
- Verdict: Gaia DR4 XP classification x Roman 1007 NOT substantively covered.
  Proceed. No XP/classification count was taken before this freeze.
  (Seen before freeze: AGENTS_COMMON.md, PLAN_BACKGROUND.md, progress.md /
  progress-muse.md tails, bulgegaia4xp RULES/HANDOFF/code, sibling sample
  SCHEMAS and column names only, sibling Gaia box bounds from 1007nss/
  1007brightflux RULES.)

## Machine / access (frozen)
Own folders ONLY code/muse_gaiadr41007xp/, work/muse_gaiadr41007xp/,
skydex/muse_gaiadr41007xp/. Kurn only; no Mac compute. 1 computing worker;
start only while 1-min load <40, never >=48 (rechecked in run_all.sh);
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR=1 in os.environ before numpy
in every script. ESA TAP sequential (1 request at a time, >=0.6 s spacing,
backoff retries), generic UA sky-gaiadr41007xp/1.0, results cached under
work/muse_gaiadr41007xp/. No git/PRs/submissions/external reports.

## Roman sample (frozen; read-only sibling cache)
Source: work/muse_1007orphan/sample_1007.parquet (F146 clusters, n_det>=3,
median ra/dec/mag=F146 median, sharp_med, nn_arcsec, best_exp/best_det/
best_x/best_y; built by muse_1007orphan 02 from its F146 detection cache).
Cuts: 15.0 <= mag <= 20.0 AND nn_arcsec >= 2.0 AND 0.3 <= sharp_med <= 1.3.
Rationale: bulgegaia4xp bright point-like analogue (15<=ref<=19, nn>=2)
adapted to the orphan F146 sample (<=20 is that sample's headline bound).
<15 excluded as saturation-risk. Columns kept: rid, ra, dec, mag, sharp_med,
epoch_mjd, n_det, n_exp, nn_arcsec, best_exp, best_det, best_x, best_y.
Roman epoch for PM propagation: 2026.87 (1007 night 2026-11-14.5; sibling
convention). Roman multi-filter colours: NOT CHECKED in this search
(orphan cache is F146-only; varnative lightcurves not aggregated here);
roman_consistent is therefore neutral (True) for every row and colour is
stated NOT CHECKED in the entry — never claimed as a consistency pass.

## Gaia DR4 retrieval (frozen; canary first, sequential, cached, backoff)
Own TAP canary (01_canary.py) must PASS before any matching:
(a) control source_id 3836258810193119360 returns 1 gaia_source row +
1 ap_xp row + 1 ap_class row; (b) 1007 cone (294.32,+46.39,r=0.1deg)
gaia_source TOP 20 returns 20 rows. If canary fails, stop; no empty trusted.
Gaia box (frozen, sibling brightflux/1007nss expanded box):
RA 293.55-295.30, Dec 45.80-46.90. Fetch gaiadr4.gaia_source in 4 sub-boxes
(RA split 294.425, Dec split 46.35), sequential POST, cached per sub-box,
backoff (5 tries, 2/4/8/16 s). Columns: source_id, ra, dec, ref_epoch, pmra,
pmdec, parallax, parallax_error, phot_g_mean_mag, phot_bp_mean_mag,
phot_rp_mean_mag, bp_rp, ruwe, phot_variable_flag. Union deduplicated by
source_id, clipped to the box. bp_rp = phot_bp-phot_rp recomputed if the
stored column is absent/non-finite for a row.
AP-XP join: for unique matched source_ids (real + both shifted controls),
fetch gaiadr4.ap_xp (teff/logg/mh/feh_gspphot + errors where listed in
04_fetch_apxp.py, absmag_g_gspphot, radius_gspphot, distance_gspphot) and
gaiadr4.ap_class (classprob_dsc_combmod_star/galaxy/quasar) by source_id
IN-lists, chunk 5000 sequential POST, split-on-failure to halves (bulge A1).
Cached per chunk in work/muse_gaiadr41007xp/apxp_chunks/.
XP-classifiable iff ap_xp row exists with finite teff_gspphot+logg_gspphot.
No per-source XP coefficient/spectrum table in gaiadr4 TAP (bulgegaia4xp
inventory); full XP spectra NOT CHECKED, stated. No metallicity/distance
claimed from mh/feh/distance_gspphot (recorded only).

## Matching (frozen; epoch propagation mandatory)
Propagate Gaia from ref_epoch (2017.5) to Roman epoch 2026.87 (linear PM,
cos(dec) RA term; bulgegaia4xp 03_match method). Nearest neighbour; match
iff propagated sep < 2.0 arcsec. Controls: Roman positions shifted
+60 arcsec RA and -60 arcsec Dec (bulgegaia4xp). Real vs shifted counts
and class counts reported. 1007 is far less crowded than the bulge;
nn_d>=2 sample cut + pixel subset are the mitigations; no catalogue match
alone is claimed as a new object (all subjects are known Gaia sources).

## Classification (frozen; EXACTLY bulgegaia4xp/gaia4xp clauses, first match wins)
Parallax tier P3 iff parallax/parallax_error>=3 (MG then usable);
MG = G + 5*log10(parallax_mas/1000) + 5, only if P3.
T=teff_gspphot, g=logg_gspphot, bp=bp_rp.
1. WD-like: g>=7.0; OR (P3 AND MG>=7.0 AND bp<1.5 AND g>=6.0)
2. Giant-like: g<=3.5; OR (P3 AND MG<=-0.5 AND bp>=0.7)
3. Subdwarf-like: P3 AND 5.5<=MG<7.0 AND bp>=0.7;
   OR (not P3 AND 5.0<=g<6.5 AND T<=7500 AND bp>=0.7)
4. Dwarf-like: P3 AND 2.5<=MG<5.5; OR (not P3 AND 3.5<g<=5.0)
5. Unclassified: everything else, incl. no ap_xp row / non-finite T,g.
Claimed subset additionally requires DSC combmod galaxy<=0.5 AND
quasar<=0.5 when ap_class present; star prob recorded, no star cut.
Supplementary diagnostics (gaia4xp A3, pre-stated in bulgegaia4xp):
hr_wd_candidate = P3 AND MG>=7.0 AND bp_rp<1.5;
hr_subdwarf_candidate = P3 AND 5.5<=MG<7.0 AND bp>=0.7.
Diagnostics do NOT replace frozen xp_class; frozen WD-like may be zero
because GSP-Phot logg max in the gaia4xp calibration sample was 5.43.
Claimed-unusual (pre-pixel/pre-dedupe) = xp_class in
{WD-like, subdwarf-like, giant-like} AND xp_ok AND NOT
(ap_class galaxy>0.5 or quasar>0.5 when present). Roman colour neutral
(NOT CHECKED, above) — claimed-unusual is a catalogue-level subset only;
the pixel-verified subset is the only subset described as verified.

## Pixel subset (frozen)
Cap 30 ranked: (i) strong supplementary HR WD diagnostics: P3 AND MG>=10
AND bp_rp<=1.0 AND xp_ok AND ruwe<=1.4 (bulgegaia4xp A2 quality gate,
pre-stated here), non-overlapping, ranked plxsn desc; then (ii) top
non-overlapping claimed subdwarf-like with ruwe<=1.4 by plxsn desc.
Pixel test (bulgegaia4xp 08 adapted): in the F146 L2 exposure of the
sample row's best detection (best_exp/best_det/best_x/best_y from the
orphan cache; _cal.asdf fetched per exposure from the public bucket and
deleted after): source present, centroid offset <=0.30 arcsec, aperture
growth (r=0.4/r=0.2) within 0.60-1.30x the same-exposure growth of a nearby
brighter star (200-2000 px away, from det_1007.parquet rows of that
exp/det), no brighter neighbour within 1.2 arcsec (flux ratio from mags:
neighbour mag < cand mag + 2.0) with spike-wedge asymmetry (wedge toward
neighbour >3x opposite). pixel_pass = centroid+growth pass AND no such
neighbour (bulgegaia4xp rule). FAIL removes from pixel-verified subset.
If the L2 file cannot be fetched, verdict = PIXEL_NOT_CHECKED, not pass.
Claim rests on the multi-exposure F146 cluster (n_det>=3 over the night),
not a single pixel detection; the latent/persistence single-date test is
therefore stated inapplicable as frozen (as in bulgegaia4xp), EXCEPT the
best detection itself is checked only as a stamp, never as a discovery.

## Known-object checks (frozen; honest NOT CHECKED)
For pixel-pass finalists only (<=30): (a) Skydex index match.py 2 arcsec
(local index; if the index/run fails, NOT CHECKED with reason);
(b) SIMBAD TAP cone (Harvard mirror, canary on a known object first in the
same script; failure = SIMBAD NOT CHECKED per row, never plain pass);
(c) NED TAP cone (canary first; failure = NED NOT CHECKED per row).
Sequential, generic UA, query dates logged. SIMBAD/NED hits <2 arcsec are
flagged KNOWN; absence is reported per service actually answered.
Dedupe (<2 arcsec on ra/dec where present, else source_id): vs
muse_1007orphan unknown_objects/orphans, muse_1007nss disposition,
muse_1007pmroman passers if present, muse_bulgegaia4xp + muse_gaia4xp
classified_unique_dedupe (geographically disjoint, run anyway),
muse_gaiadr4lmcxp/muse_kepxp4 tables with ra/dec if present. Lists absent
or without ra/dec = NOT_CHECKED recorded per list. Any overlap:
overlap_any_prior, never re-claimed.

## Draft rule (frozen)
Draft skydex/muse_gaiadr41007xp/roman-1007-gaia-dr4-xp-classification/ :
novel-class candidates first only if a pixel-verified non-overlapping
claimed subset survives; else scoped limits/measurement entry (wave-12:
limits-only stays local, coordinator decides). Entry must have claim:,
reproduce: naming every staged file, images.figure (viewer figure).
Staging: if-grep leftover-path test proven with planted bad file in scratch
dry-run; <=95 files, <4MB total, <=500KB/file, <=150KB/image enforced in
stage script; offline validator exit 0 recorded. Figures: checked
non-blank programmatically by the agent; visual viewing stated honestly
(coordinator views). Credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
Amendments: dated entries appended below; none at freeze time.

## Amendment A1 (2026-12-14, retrieval only, before any Gaia count)
First canary attempt 09:47Z returned HTTP 200 HTML ("Temporarily unavailable"
maintenance page from ESA TAP), which the bulge taplib CSV parser rejected.
taplib now rejects HTML bodies and retries with backoff (5 tries). No sample,
match, class or gate change. Sample count (24,755) was the only count seen;
no Gaia/AP-XP count exists yet. If ESA TAP remains down, the search stops at
the canary and reports TAP NOT CHECKED rather than inventing data.
## Amendment A2 (2026-12-14 ~10:00Z, retrieval only, before any match/class count)
ESA TAP served its maintenance HTML page on every attempt 09:47-09:59Z
(other gaiadr4 agents logging the same). The gaia_source union may therefore
be built, per sub-box, from the read-only cached DR4 cone survey
work/muse_kepgaia4new/gaia/gaia4_1087.csv (same gaiadr4.gaia_source TAP
family; columns incl. parallax/pmra/ruwe/phot; 71,778 rows fall in the
1007 box — sizing count only, disclosed) when its own TAP chunk fails.
Per-chunk provenance (ESA_TAP or A2cache_kepgaia4new) is recorded in
gaia_union_counts.json. The ESA canary (01_canary.py, incl. ap_xp/ap_class
rows) still gates all AP-XP use: 04/05 do not run until it PASSes.
No sample, match radius, class, control or pixel gate changes.
## Amendment A3 (2026-12-14 ~13:55Z, closeout only, before closeout diagnostics)
ESA TAP remained down through retry attempts 1-32 of the second chain
(09:47-13:53Z, >4 h; AIP mirror checked, no working sync endpoint).
Closeout diagnostics defined here BEFORE computing them, and NOT part of
the frozen XP classification: from cached gaia_source columns only,
hrwd_noapxp = P3 AND MG>=7.0 AND bp_rp<1.5; strong_noapxp = hrwd_noapxp
AND MG>=10 AND bp_rp<=1.0. These are parallax-HR diagnostics with NO
AP-XP logg/Teff support; no WD/subdwarf/giant class is assigned from them.
Frozen pixel tier requires xp_ok, so pixel = NOT CHECKED in closeout.
Skydex local-index cones (match.py) may run on strong_noapxp; failure =
NOT CHECKED. SIMBAD/NED cones are tied to pixel-pass finalists (none run),
so SIMBAD and NED = NOT CHECKED in closeout. The closeout entry is a
local limits draft; the frozen chain (01,04-10) resumes unchanged when
ESA TAP returns (exact command in HANDOFF).
## Amendment A4 (2026-12-14 ~14:20Z, retrieval endpoint only, before AIP canary)
ESA TAP remained down after 54 attempts (09:47-14:13Z). Sibling agents
muse_gaiadr4eclipticxp and muse_gaiadr41061xp completed the same frozen
chain via the Gaia@AIP partner async TAP (https://gaia.aip.de/tap/async;
sibling taplib MODE=aip read on kurn 2026-12-14). This search adopts the
identical endpoint switch: ESA sync first, AIP async on ESA maintenance
page, one switch per process logged. Same gaiadr4 tables, same ADQL, same
chunking/caching; the identical canary (control source_id
3836258810193119360 gaia_source+ap_xp+ap_class rows, 1007 cone TOP 20) must
PASS via whichever endpoint before AP-XP use. No sample, match, class,
control, pixel or cone gate changes. The A2 cached gaia_source union and
03 matching (21,453 real) are reused unchanged (coordinator instruction);
AIP is used for canary + AP-XP/AP-class fetch (and any gaia_source requery
only if a script requires it). If the frozen classification executes, the
closeout NOT-CHECKED draft entry is discarded (not staged/published).
## Amendment A5 (2026-12-14 ~15:55Z, retrieval chunking only, before classification)
First AIP AP-XP attempt with CH=5000 (bulge ESA chunking) drew HTTP 400
VOTable errors and 504s at the AIP partner endpoint; chunk 0 eventually
completed via splits but no classification ran. Adopting the successful
sibling muse_gaiadr4eclipticxp chunking unchanged: CH=1000, split-on-failure
to halves down to 500, empty-chunk recording (apxp_fetch_fails.txt) and
union-id filtering on concat. The CH=5000 chunk cache was moved aside to
apxp_chunks_ch5000_backup/ (not used). No sample/match/class/control/pixel
gate changes; classification had not run when this amendment was made.
## Amendment A6 (2026-12-14 ~21:45Z, retrieval endpoint only, before classification)
AIP async chunk queries (CH=1000 IN-lists) failed repeatedly (400/504) over
~6 h, writing only empty 10-byte chunk files (chunks 0-6 both tables); the
fetch pid was killed by this agent. ESA TAP sync returned CSV again at
21:45Z (control-row test). Fetch therefore resumes via ESA sync (taplib
tries ESA first in each process; AIP remains the logged fallback). Failed
empty chunk files were deleted; CH=1000 chunking retained. No gate changes.
