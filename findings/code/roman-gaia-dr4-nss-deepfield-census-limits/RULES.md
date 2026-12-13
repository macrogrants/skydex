# muse_gaia4nss RULES — frozen 2026-12-13T05:30Z, BEFORE any footprint box fetch or Roman matching

Task: wave-8 cross-match of Gaia DR4 NSS / black-hole-candidate / exoplanet-candidate
lists (the tables the Skydex validator itself queries) to Roman deep-field footprints
programs 1049 (COSMOS), 1062 (EDFS), 1084 (PFAC). Roman counterparts characterized;
uncharacterized systems flagged. DR4 classifications are inherited as catalogue values,
not re-derived; no orbital claims beyond table fields quoted.

Machine: max 1 computing worker, load<27 gate before each launch (nothing at >=32),
nice -n 19 ionice -c3, thread vars =1 set before numpy, <=~20 GB. Folders ONLY
code/muse_gaia4nss, work/muse_gaia4nss, skydex/muse_gaia4nss. No git/PRs/submissions.

## Step 1 inventory (done 2026-12-13T05:16-05:28Z, before this freeze; no Roman matching)
Service: ESA Gaia TAP sync https://gea.esac.esa.int/tap-server/tap/sync, POST,
generic User-Agent "sky-gaia4nss/1.0 public-data research read-only TAP", sequential
(1 request at a time), timeout=120 s per attempt, 3 attempts per query, backoff
5/10/15 s. Unreachable after those retries = UNAVAILABLE/NOT CHECKED, branch stopped,
no scraping, no alternate endpoint substitution (recorded if ever used).
Scripts: code/muse_gaia4nss/01_tap_inventory.py, 02_controls.py; raw cached in
work/muse_gaia4nss/raw/ (ADQL + CSV + logs per query).
Prior validator advisories noted TAP read timeouts on exactly these tables
(skydex/ct1, skydex/s00200 validator_output.md); this run's stated timeouts above
are the retry budget that applies.

TAP_SCHEMA (120 gaiadr4 tables) verified 2026-12-13. Counts (SELECT COUNT(*)):
- gaiadr4.bh_two_body_orbit: 126 rows. Carries ra, dec, pmra, pmdec, period,
  eccentricity, inclination, m1/m2 + errors, phot_g_mean_mag, bp_rp, subtree fields.
- gaiadr4.gaia_exoplanet_candidates: 9,595 rows. Columns ONLY: source_id,
  gaia_candidate_id, gaia_confirmed_id, known_system, origin, solution_type,
  comments. No coordinates: positions/pm must come from join to gaiadr4.gaia_source.
- gaiadr4.nss_two_body_orbit: 5,901,111 rows. Carries ra, dec, pmra, pmdec, period,
  eccentricity, solution_type, subtype, mass_function, etc. (114 cols).
- gaiadr4.nss_two_body_orbit_supp: 37,603 rows. Same column set as two_body.
- gaiadr4.nss_multiple_orbits: 16,681 rows. Carries ra, dec, pmra, pmdec, period,
  period2, solution_type, subtype.
- gaiadr4.nss_masses: 4,323,300 rows, NO coordinates (solution_id/source_id/masses
  only). Excluded from positional matching; used, if at all, only as post-match
  annotation joined by source_id on already-matched rows. Not a matched list.

Must-return controls (02_controls.py, all PASS 2026-12-13T05:26-28Z; ESA syntax is
1=CONTAINS(...) — plain WHERE CONTAINS gives HTTP 400, diagnosed and fixed pre-match):
- BH: TOP-1 row of the table itself (Gaia-BHOI-044, source_id 2027584142692981504,
  ra 298.887021 dec 27.592919): by-source_id n=1 PASS; 0.02-deg cone n=1 PASS.
  Documented negative: Skydex gaia-dr4-mass-gap-bh-pair source 5270815309109405696
  returns n=0 in bh_two_body_orbit, as its entry states it lies outside that table.
- gaia_exoplanet_candidates: TOP-1 source_id 5375875638010549376 by-id n=1 PASS;
  gaiadr4.gaia_source join n=1 PASS; 2-arcsec cone round-trip n=1 PASS.
- nss_two_body_orbit / _supp / nss_multiple_orbits: TOP-1 row 2-arcsec cone
  round-trips each return that source_id, n=1 PASS each.
- DR4 epoch: gaiadr4.gaia_source ref_epoch = 2017.5 (TOP-2000 sample unique value;
  BH control source also 2017.5). NSS/BH tables carry their own ra/dec/pmra/pmdec
  (TAP_SCHEMA descriptions give no epoch text for those columns); propagation below
  uses 2017.5 as the DR4 catalogue epoch, stated as metadata from gaia_source.

## Frozen matched lists (only verified-reachable tables above)
1. BH: gaiadr4.bh_two_body_orbit — fetch ALL 126 rows (small), filter to footprints locally.
2. EXO: gaiadr4.gaia_exoplanet_candidates joined to gaiadr4.gaia_source on source_id
   (ra, dec, pmra, pmdec, ref_epoch, parallax, phot_g_mean_mag, bp_rp) — fetch all
   9,595 joined rows (small), filter locally.
3. NSS2: gaiadr4.nss_two_body_orbit — box queries per field (explicit column subset:
   source_id, solution_id, solution_type, subtype, ra, dec, pmra, pmdec, parallax,
   period, eccentricity, mass_function, significance, gof), timeout 180 s/attempt
   stated here for these box queries only (3 attempts, same backoff). If a box query
   ends UNAVAILABLE, that field/list cell is recorded NOT CHECKED and no substitute
   query form is invented silently (any reformulation is a dated amendment).
4. NSS2S: gaiadr4.nss_two_body_orbit_supp — same columns, same box queries.
5. NSSM: gaiadr4.nss_multiple_orbits — same columns (+period2), same box queries.
Fetch all of a list first, cache CSV in raw/, then match locally. No per-object
cone queries against Roman positions (that would be matching before this freeze).

## Footprint boxes (frozen from cached-catalogue audit 00_footprint_audit.py, no Gaia yet)
Master extents (read-only cached Roman catalogues, audit 2026-12-13):
- 1049 COSMOS: work/pm/cosmos/roman_master.parquet n=1,076,260,
  ra 149.6339-150.8559, dec 1.6646-2.8866.
  BOX: ra 149.58-150.91, dec 1.61-2.94.
- 1062 EDFS: work/pm/edfs1062/roman_master.parquet n=1,121,310,
  ra 58.0291-59.7560, dec -49.8834--48.7634.
  BOX: ra 57.98-59.81, dec -49.93--48.71.
- 1084 PFAC: work/ucd/p1084_p00/master.parquet n=3,257,839,
  ra 261.1188-267.3002, dec 72.3223-73.8631.
  BOX: ra 261.07-267.35, dec 72.27-73.91.
Boxes carry 0.05-deg margin for Gaia pm propagation (~9.25 yr x pm; even 1 arcsec/yr
over the baseline is 0.0026 deg). In-footprint status for counting uses the master
catalogue match itself (a Gaia row counts for a field iff its propagated position
matches a master row of that field), not the box alone.

## Matching (frozen)
Epoch propagation: DR4 epoch 2017.5. Roman epoch per master row from its mjd column:
roman_year = 2000 + (mjd - 51544.5)/365.25. dt = roman_year - 2017.5.
ra_prop = ra + pmra*dt/(3.6e6*cos(dec)); dec_prop = dec + pmdec*dt/3.6e6 (pmra is
already mu_alpha* = pmra*cos(dec) in Gaia convention; the cos(dec) divisor converts
to a coordinate RA increment). Rows lacking pmra/pmdec/ra/dec form a separate
catalogue-position tier (matched at unpropagated position, counted separately,
never merged with the propagated tier).
Primary match: nearest Roman master row within 1.0 arcsec of the pm-propagated
position. Also record unpropagated separation for every match (diagnostic).
Units sanity: separation distribution median must be << 1 arcsec for the propagated
tier (prior waves: mas-level); if it is not, stop and diagnose, do not widen cuts.

## Roman characterization (frozen; cached catalogues read-only)
For each matched row take the nearest master row's columns:
- 1049: mag_f062, mag_f158 (AB, median psf), sn_f158, sharp, ext, fwhm, ell, r50,
  nn, nexp, nep, mjd.
- 1062: mag_f062/f087/f106/f129/f158/f184, same shape columns.
- 1084: flux columns f_f087... (nJy) -> AB = 31.4 - 2.5*log10(f); per-filter
  ext_f*, sharp_f*, r50_f*, ell_f*, snmax_f*, plus n, nexp, nep, nn, mjd.
Characterized = matched AND at least one filter with finite AB mag and (where an
sn column exists) sn >= 5 in F158 or the deepest available filter. Report per-filter
mags, a colour (e.g. F062-F158 or F106-F158) where both exist, sharp/ext/r50.
Point-like (frozen, pm-agent definitions): 1049/1062 ext <= 0.5 AND
0.5 <= sharp <= 1.1; 1084 median over filters of ext_f* <= 0.5 AND median
sharp_f* in [0.3, 1.3]. No rejection on image_flags/OTHER_BAD_PIXEL.

## Controls (frozen)
Shifted positions: Gaia propagated positions shifted +60 and -60 arcsec in RA
(cos(dec)-corrected) and +/-60 arcsec in Dec (4 shifts), re-matched to the same
master catalogues at the same 1.0-arcsec radius, per list per field. Report real
vs each shift. Expected: BH/EXO real counts may exceed shifts only if true
counterparts exist in footprint (lists are sparse); NSS real counts will greatly
exceed shifts because NSS sources are real stars with Roman counterparts — the
shift rate measures chance alignment density, stated as such.

## Novelty / flagging criteria (frozen)
A matched, characterized, point-like Roman counterpart is flagged
"DR4-list system with Roman characterization here" iff:
(a) its propagated position has NO hit within 2 arcsec in the Skydex index
    (code/skydex/match.py against the built index; index version/date recorded,
    and match.py itself run before any claim), and
(b) it is point-like per above, and
(c) for the pixel-checked subset only: a pixel stamp confirms a point-like source
    at the position.
Per-object Skydex entry drafts are made ONLY for BH and EXO flagged rows that also
pass (c) pixel confirmation. NSS2/NSS2S/NSSM are general orbit catalogues
(5.9M/37.6k/16.7k rows): their matched rows are reported as a characterization
census (counts, mag/colour/size distributions, brightest exemplars pixel-checked)
in a scoped matching-statistics/limits entry for the coordinator to decide on —
individual NSS binaries are not claimed as new objects; the DR4 classification is
quoted as a catalogue value only.
SIMBAD: only via TAP with a must-return control, only if a BH/EXO finalist needs
an object-type check beyond the DR4 tables and the Skydex index; otherwise recorded
NOT CHECKED. No SIMBAD scraping.

## Pixel checks (frozen)
Subset: all BH/EXO rows that would be claimed under the criteria above, plus up to
6 brightest (Roman F158-equivalent AB) flagged NSS rows per list for the census
entry. Stamps fetched only as needed (L3 sky-cell cutouts via the copied photlib
pattern from prior waves), rendered small PNGs kept, bulky data deleted after use.
Latent-image test: applies to single-date/single-visit claims. Deep-field masters
rest on many visits; for any pixel-subset source with nep >= 2 across distinct
visits the latent test is stated INAPPLICABLE (multi-visit) with its nep/ndet
quoted; for a single-visit source the predecessor-exposure test
(code/transients2/21_latent_check.py pattern) is mandatory before claiming.

## Drafting / staging (frozen)
Draft in skydex/muse_gaia4nss/ only per criteria above; otherwise the scoped
matching-statistics/limits entry. Limits: <=95 files, <4 MB total, <=500 KB/file,
<=150 KB/image. Staging script must fail on limit breach and include the
leftover-path test written as if-grep-then-exit (never negated grep under set -e),
proven with a planted bad file in a scratch dry run; offline validator
(skydex_repo/scripts/check_finding.py --offline) run and logged.
Credit (Muse Ember wave wording):
discoverer: "@pmcao, Anna Cao, Alex Cao"
found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
observed_by names Roman programs/PI archive + Gaia DR4 ESA TAP (no personal details
in any external request).

## Amendments
### A1 — 2026-12-13T05:45Z (implementation conformance fix; matched-row counts already seen, no novelty flagging yet)
Seen in first 04_match pass: (i) filter keys parsed as "f158" instead of "158"
made all mag_f158 NaN (selection unaffected; median propagated separation
6.6 mas confirmed units); (ii) characterized flag required sn_f158>=5, but
RULES text freezes "sn>=5 in F158 or the deepest available filter" — 10 matched
rows have finite F062/F106 mags (12.0-14.8) with no F158 detection and were
wrongly uncharacterized. Fix: parse filter keys correctly; characterized =
>=1 finite-mag filter with sn>=5 in any such filter (sn_f* / snmax_f*). No
threshold, radius, box or list change. Diagnostics script field-key bug
(int 1049 vs "1049") fixed likewise. Rerun of 04_match/05 follows.
