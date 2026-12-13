# muse_kepnss4 RULES — frozen 2026-12-13T16:00Z, BEFORE any TAP fetch for Kepler or Roman matching

Task: wave-11 cross-match of Gaia DR4 NSS / black-hole-candidate / exoplanet-candidate
tables to the Roman Kepler-field tile program 1087 — the remainder of muse_gaia4nss
(deep fields 1049/1062/1084, PR997/1085) to Kepler. First Roman characterisations of
DR4 NSS systems in that footprint. DR4 classifications/periods quoted as catalogue
values only; no orbital-parameter claims beyond table fields stated.

Machine/folders: max 1 computing worker, 1-min load re-checked before each launch
(<35; load 11.0-11.9 at gate checks 2026-12-13 ~15:55-16:00Z, other sessions active),
keep 1 core free, nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR threads=1 set before
numpy, <=~20 GB. Folders ONLY code/muse_kepnss4, work/muse_kepnss4, skydex/muse_kepnss4.
No git/PRs/submissions. Read-only method source: work/muse_gaia4nss/RULES.md+HANDOFF.md
and code/muse_gaia4nss/ scripts (copied/adapted, not edited).

## Novelty gate (done 2026-12-13T15:44-16:00Z, before this freeze; PASS = proceed)
- Skydex index commit 732db32d60d003694e5d988e3ccd8bb70e2dcbb2 (2026-12-13T15:44:33Z,
  864 findings): grep nss/kepler shows NSS entries (ELG-34/35, quadruples, SB1 audit...)
  all outside the Kepler footprint; Kepler-tile entries are PM/WD/transit
  (roman-ps1-kepler-field-faint-proper-motion-candidates, wd-forced-photometry,
  roman-kepler-transit-recovery) — no DR4 NSS census/characterisation of 1087.
- code/skydex/match.py (60 arcsec) at (290.7,44.5),(280,44),(295,40),(300,47): 0 matches.
- Disk: no code/work/skydex muse_kepnss4, muse_kepgaia4new, muse_kepxp4 folders exist on
  this disk at gate time (wave-10 kepgaia4new running elsewhere/not yet on disk; re-check
  before drafting and flag overlaps vs its RULES/outputs if they appear). Prior NSS work:
  muse_gaia4nss deep fields only (1049/1062/1084) — Kepler is its stated remainder;
  muse_gaiadr4bulgenss = bulge cone; muse_gaiadr4nsslmc = LMC cone. Neither covers 1087.
- Distinct from wave-10 muse_kepgaia4new (DR4-new sources x Kepler; this search matches
  NSS/BH/EXO orbital tables regardless of DR3-newness) and muse_kepxp4 (XP spectra).

## Footprint (frozen from cached pm products, no Gaia yet)
Source: work/pm/kepler1087/footprint_det.csv (17,784 detector footprints) and
work/pm/kepler1087/obj.parquet (n=11,205,030 consolidated Roman F146 rows;
raMean 279.240-302.049, decMean 36.436-52.705; plan.txt: 145.5 deg2 covered >=once,
98.7 deg2 >=twice; exposures 2026-10-09..2026-11-03, MJD 61322.5-61348.0).
Frozen TAP BOX (0.05-deg margin): ra 279.18-302.10, dec 36.38-52.76.
In-footprint status for counting = propagated/catalogue position matched to a master
row (below), not the box alone. obj.parquet epochMean is the PS1 epoch (code/pm/
42_kepler_first.py:19 context) and is NOT used as the Roman epoch; Roman mag =
31.4-2.5*log10(psf_flux) F146 (code/pm/43_kepler_roman.py:29).

## NSS table list (frozen; identical to muse_gaia4nss verified inventory)
Provenance: full TAP inventory + must-return controls already run and cached by
muse_gaia4nss (work/muse_gaia4nss/raw/, RULES Step 1: 120 gaiadr4 tables; all controls
PASS) — reused read-only, NOT re-queried here:
1. BH: gaiadr4.bh_two_body_orbit (126 rows) — reuse cached bh_all.csv (global list,
   footprint-independent). Filter to box locally.
2. EXO: gaiadr4.gaia_exoplanet_candidates joined to gaiadr4.gaia_source (9,586 joined
   rows) — reuse cached exo_joined_all.csv. Filter locally.
3. NSS2: gaiadr4.nss_two_body_orbit (5,901,111) — NEW box queries for Kepler box:
   columns source_id,solution_id,solution_type,subtype,ra,dec,pmra,pmdec,parallax,
   period,eccentricity,mass_function,significance,gof. Dec strips of 1.0 deg
   (36.38..52.76, chunking only), sequential (1 request at a time), timeout 180 s/
   attempt, 3 attempts, backoff 5/10/15 s, generic UA "sky-kepnss4/1.0 public-data
   research read-only TAP". A strip ending UNAVAILABLE = that strip NOT CHECKED,
   recorded; no silent reformulation.
4. NSS2S: gaiadr4.nss_two_body_orbit_supp (37,603) — same columns/strips/budget.
5. NSSM: gaiadr4.nss_multiple_orbits (16,681) — same (+period2).
nss_masses (no coordinates) excluded from positional matching, as before.
Canary: after fetch, before matching counts are trusted, one 2-arcsec cone round-trip
per fetched table (NSS2/NSS2S/NSSM TOP-1 fetched row, 1=CONTAINS syntax per gaia4nss
diagnosis) must return that source_id; failure = that table NOT CHECKED. Cached
gaia4nss controls for BH/EXO cited as provenance, plus local box-filter sanity counts.

## Matching (frozen)
DR4 epoch 2017.5 (gaiadr4.gaia_source ref_epoch, gaia4nss-verified). Roman epoch:
median MJD of footprint_det.csv -> roman_year = 2000+(mjd-51544.5)/365.25 (single
field epoch stated; per-row Roman epoch not in obj.parquet semantics above).
Propagate: ra_prop = ra + pmra*dt/(3.6e6*cos(dec)); dec_prop = dec + pmdec*dt/3.6e6.
- Tier P (propagated): rows with ra/dec/pmra/pmdec, propagated position in box.
- Tier C (catalogue): rows lacking pm, unpropagated position in box; counted separately.
Primary match (both tiers): nearest obj.parquet row (raMean/decMean) within 1.0 arcsec.
Record unpropagated separation for every match. Units sanity: median propagated
separation must be <<1 arcsec (deep-field precedent: ~7-11 mas); if not, stop/diagnose.

## Characterisation tiers (frozen; single-filter F146 master)
Columns: mag (F146 AB), snr, sharp, ext, fwhm, ndate, nDetections, epochMean(PS1, unused).
- Characterized = matched AND finite mag AND snr>=5.
- Point-like (pm-agent definitions, cf. gaia4nss RULES): ext<=0.5 AND 0.5<=sharp<=1.1.
  No rejection on image_flags/OTHER_BAD_PIXEL. No colour available in 1087 products
  used here (single filter F146) — stated as a limit, not invented.
Report per matched row: NSS type/subtype, period/eccentricity/mass_function as in table,
separation, Roman F146 mag, sharp/ext/fwhm, ndate.

## Controls (frozen)
Shifted positions: propagated Tier-P in-box positions shifted +60/-60 arcsec in RA
(cos(dec)-corrected) and +/-60 arcsec in Dec (4 shifts), re-matched to obj.parquet at
same 1.0-arcsec radius, per list. Real vs each shift reported. NSS real >> shifts is
expected (real stars); shift rate measures chance-alignment density, stated as such.

## Novelty / flagging (frozen)
Flagged "first Roman characterization here" iff characterized AND point-like AND
(a) NO hit within 2 arcsec in Skydex index (match.py, index version recorded;
existing Kepler PM/WD published sources excluded by this test), AND
(b) source_id not in muse_gaia4nss deep-field matched set (work/muse_gaia4nss/
matches_all.csv — disjoint footprints expected; checked and stated).
Per-object entries ONLY for BH/EXO flagged rows passing pixel confirmation.
NSS2/NSS2S/NSSM matched rows = census in a scoped entry (counts, mag distributions,
brightest exemplars pixel-checked); individual NSS binaries not claimed as new objects.
Dedupe vs muse_kepgaia4new: re-check disk before drafting; flag any flagged source that
is also a kepgaia4new DR4-new match (its RULES/outputs if present), stated per-object.
SIMBAD: NOT CHECKED unless a BH/EXO finalist needs it (then TAP with must-return control).

## Pixel checks (frozen; needed only for claimed subset)
Subset: all BH/EXO rows that would be claimed, plus up to 6 brightest (Roman F146 AB)
flagged NSS2 rows. Stamps from program-1087 L3 F146 coadds (keys.tsv) via photlib
pattern copied from muse_gaia4nss, small PNGs kept, bulky data deleted after use.
Point-like at pixel level = source peak within ~1 arcsec of cross, compact (1-3 px core,
no extended halo/blend dominating). Latent test: obj ndate>=2 => stated INAPPLICABLE
(multi-date) with ndate quoted; ndate==1 claimed sources require predecessor-exposure
test (code/transients2/21_latent_check.py pattern) or are downgraded/stated not-checked.

## Drafting / staging (frozen)
Draft skydex/muse_kepnss4/ only per criteria above; else scoped census/limits entry
("first Roman characterisations first, else scoped limits"). Limits <=95 files,
<4 MB total, <=500 KB/file, <=150 KB/image, short_description <=120 chars. Staging
script: grep-before-sed leftover-path test as if-grep-then-exit (fails on hit),
proven with planted bad file in scratch dry-run; offline validator
(skydex_repo/scripts/check_finding.py --offline) run and logged.
Credit: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and
Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao,
with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".

## Amendments
### A1 — 2026-12-13T16:20Z (implementation conformance; counts seen, no flagging yet)
First match pass used obj.parquet raMean/decMean: median propagated separation
0.106 arcsec (vs units-sanity expectation <<1 arcsec, deep-field precedent ~0.007)
diagnosed from pm source code/44_kepler_combine.py:15,45: raMean/decMean are PS1
positions, rra/rdec are the Roman positions; mag/sharp/fwhm/snr/ext/tR are Roman.
Fix: match against rra/rdec (Roman), record per-row tR. No radius/box/list/threshold
change. v1 outputs kept as matches_v1_ps1positions.csv. Also noted: obj.parquet is
PS1-anchored (11,205,030 PS1 objects with Roman counterpart; 220,964 further
ps1_orphans rows lack Roman characterization) — completeness limit stated in entry.
Canary syntax fix (CIRCLE, gaia4nss-proven form) at 2026-12-13T16:06Z likewise
implementation conformance; canaries PASS.
### A2 — 2026-12-13T16:35Z (pixel-route implementation; no threshold change)
L3-coadd header WCS parsed from the first gwcs block gave absurd pixels (the block
is not the image transform) and no 1087 cell catalogue exists on disk: first pixel
attempt = NO_CELL for all 7 subset rows. Pixel route changed to L2: per-exposure L4
catalogue pixel (x_psf/y_psf/det) for the obj best exposure (ie/det), stamp from that
exposure-detector _cal.asdf (downloaded once, rendered, deleted). Subset, point-like
pixel criterion and latent rules unchanged.
