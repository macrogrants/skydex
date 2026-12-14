# RULES — muse_1026orphan (Roman program 1026 sources with NO Gaia DR3 and NO Gaia DR4 counterpart)

Frozen: 2026-12-13, BEFORE any Gaia DR3/DR4 matching of the parent sample
in this search. Step-zero aggregates only were seen before this freeze
(`00_stepzero.py`: parent counts per mag tier, S/N, sharpness and
nearest-neighbour counts from the sibling cache; NO Gaia match, NO orphan
list). Amendments appended dated with reason and what had been seen; no
frozen gate is loosened after seeing survivors.

## Scope note (from the task brief — read first)
Program 1026 is a SINGLE exposure (one 101.2 s F146 exposure,
2026-10-23T04:04:00.853–04:05:45.215 UTC, 18 detectors,
r0102601001001001001_0001; the sibling `muse_1026varnative` agent audited
this and stopped its period search for exactly this reason). This search
is therefore a CATALOGUE-LEVEL orphan census only:
- Pixel evidence = stamps from that SAME single exposure. There is no
  second Roman epoch, filter or detector view in program 1026.
- NO latent/persistence claim and NO multi-epoch claim is made or
  implied. The latent-image test is NOT RUN here (it needs predecessor
  exposures on the same detector, outside this program's single-exposure
  scope); verdicts carry that caveat explicitly (see Verdicts).
- No physical class is claimed for any source ("candidate" only).

## Novelty / dedup gate (done first, on disk)
- Wave-19 `muse_1026orphan` is this agent; no pre-existing
  `muse_1026orphan` folders were found (code/, work/, skydex/ checked).
- Distinct from: `muse_1026varnative` (program 1026, Roman-native PERIOD
  search; scoped stop, zero searched sources, UNKNOWN table empty — its
  single-exposure catalogue cache is REUSED read-only here as the parent
  input, its counts are not an orphan result);
  `muse_keporphanx` (same observable in the program 1087 Kepler tile —
  different footprint/program); `orphanx`/`muse_gaiaorphans`/
  `muse_romanredorphan` (deep fields 1049/1062/1084 + LMC).
- Skydex index check on finalists via `code/skydex/match.py` (recorded).

## Question
Roman program-1026 (single F146 exposure, 0.268 deg2 summed detector
footprint around 282.25, +38.33) bright point sources with NO Gaia DR3
counterpart AND NO Gaia DR4 counterpart, using PM-propagated Gaia
positions at frozen radii. At F146 <= 20 Gaia is essentially complete for
ordinary stars, so a propagated orphan is anomalous (very red/faint in G,
high proper motion mishandled, artefact, or genuinely uncatalogued). No
physical class is claimed for any survivor.

## Parent sample (frozen; read-only sibling cache)
- Input: `work/muse_1026varnative/results/sources_snr5.parquet`
  (read-only): all S/N>=5 rows of the 18 per-detector L4 catalogues of the
  single exposure (156,835 rows; columns ra_psf, dec_psf, psf_flux,
  psf_flux_err, sharpness, is_extended, x_psf, y_psf, det, snr, mag).
- HEADLINE parent (bright tier, frozen): is_extended == False,
  S/N >= 10, 0.3 <= sharpness <= 1.3, F146 mag <= 20.0.
  Step-zero count: 7,562 (<=17: 763; 17-18: 1,411; 18-19: 2,135;
  19-19.5: 1,432; 19.5-20: 1,821). No image_flags cut (the known
  OTHER_BAD_PIXEL cost lesson). One row per source: the single exposure
  gives at most one row per source per detector, and the sibling audit
  counted 0 cross-detector pairs within 1 arcsec, so no clustering is
  needed or applied. rid = row index in the parent table (sorted by mag).
  Position = ra_psf/dec_psf; det, x_psf, y_psf retained for pixel stamps.
- Mag strata (frozen): S1 <=18.0; S2 18.0-19.0; S3 19.0-19.5; S4 19.5-20.0.
- FAINT CONTROL stratum (completeness falloff only, never headline):
  same cuts with 20.0 < mag <= 21.5. Step-zero count: 7,100.
- Nearest-neighbour distance (nn_arcsec) computed against the full
  point-like S/N>=5 set (64,123 rows) for the blend gate G4.

## Gaia catalogues (frozen; fresh ESA TAP cone/box queries, cached here)
- Footprint box (frozen): RA 281.700–282.804, Dec 38.061–38.654 (sibling
  audit bounding box), padded by 60 arcsec on every side for the query
  (parents near an edge may match a Gaia source just outside the box;
  propagation moves positions by at most ~1 arcsec for typical PMs, and
  the shifted controls use the same padded set).
- DR3: `gaiadr3.gaia_source` via https://gea.esac.esa.int/tap-server/tap/sync
  (columns source_id, ra, dec, pmra, pmdec, phot_g_mean_mag, ref_epoch).
- DR4: `gaiadr4.gaia_source`, same endpoint/columns. Canary first
  (a query that must return rows — the field centre cone — checked in
  the same script run; failure = Gaia NOT CHECKED, recorded, never a
  silent empty match). Query date, client `muse1026orphan/1.0`, <=1
  concurrent request to the host; responses cached under
  work/muse_1026orphan/gaia/ with the ADQL logged.
- Propagation (frozen): each Gaia source with finite pmra/pmdec is moved
  from its ref epoch to the Roman epoch (2026-10-23 -> decimal year
  2026.81 via MJD 61336.17006, MJD/365.25 convention as in
  muse_keporphanx): ra += (pmra*dt/3.6e6)/cos(dec), dec += pmdec*dt/3.6e6.
  Sources without finite PM stay at catalogue position (catalogue tier).

## Match radii and orphan definition (frozen)
- PRIMARY radius: 1.0 arcsec to the PM-propagated position. A parent is
  an ORPHAN (primary) iff NO DR3 source AND NO DR4 source within 1.0".
- Sensitivities reported (never redefine orphan): 0.5" and 2.0" tiers;
  nearest DR3 and DR4 propagated distances (search to 5") per parent;
  unpropagated (catalogue-position) nearest distance per parent.
- A parent with a catalogue-position match <=1.0" but propagated
  distance >1.0" is flagged PM-SUSPECT, never headline UNKNOWN.
- An orphan with a propagated Gaia neighbour in 1–2" is flagged
  NEAR-GAIA and excluded from headline UNKNOWN (kept in the tables).

## Controls (frozen)
- C1 Shifted positions: parent RA/Dec shifted by +30" Dec, -30" Dec,
  +30"/cos(dec) RA, -30"/cos(dec) RA (4 shifts), identical radii and
  propagation; orphan rates per stratum S1-S4 + faint stratum. The
  shifted matched fraction estimates the chance-match probability at
  1.0" (~1% expected); real matched fractions measure completeness.
- C2 Positive control: parents with a propagated Gaia match <=0.3" are
  the matched control set (per-stratum counts = completeness
  denominator). No synthetic injection through the Gaia catalogues is
  possible and none is claimed. (The brief's "planted test" = the
  planted-bad-file staging test below.)
- C3 Faint-stratum control: orphan rate at 20-21.5 vs S1-S4.

## Headline eligibility (frozen gates, before pixel vetting)
A bright orphan becomes a PIXEL FINALIST iff ALL hold:
  G1 tier S1-S4 (F146 <= 20.0) [by parent construction]
  G2 nearest propagated DR3 AND DR4 distance > 2.0" (no NEAR-GAIA)
  G3 catalogue-position nearest DR3/DR4 distance > 1.0" (no PM-SUSPECT)
  G4 nn_arcsec >= 2.0" (no close Roman neighbour / blend)
  G5 sharpness in [0.3,1.3] [by parent construction; single-detector value]
Cap: at most 40 pixel finalists, ranked by mag ascending, tie-break rid
ascending — frozen here, before any orphan is known. All other eligible
orphans stay catalogue-level (count stated).
NOTE: unlike muse_keporphanx there is NO multi-date gate (G5 there):
program 1026 has one epoch by construction. Single-exposure status is
carried in every verdict and in the entry text instead.

## Pixel vetting (frozen; capped finalists; SAME exposure only)
For each finalist: fetch the L2 `_cal.asdf` for its detector from the
public bucket (in memory / deleted after use — the exposure is
r0102601001001001001_0001 for every finalist), cut a stamp centred on
the catalogue position via the WCS (12 arcsec field). Automated check:
background-subtracted centroid offset < 2 px and brightest-pixel offset
< 12 px. Visual check: I view every stamp myself — PASS = on-centre
point-like source, no spike/bleed/trail morphology through the centre;
FAIL = artefact/edge/neighbour explains it; UNCLEAR otherwise.
Only PASS can be UNKNOWN. The stamp proves a point-like source in this
one exposure; it does NOT test persistence/latent origin, motion,
variability or colour, and no such claim is made.

## Known-object checks (fresh, per pixel finalist)
(a) Gaia DR3 + DR4: the census matching itself (above), per-row nearest
    propagated and catalogue distances recorded.
(b) SIMBAD TAP cone 30 arcsec (Harvard mirror; canary on a known SIMBAD
    object first; failure = NOT CHECKED named). Identity radius 2".
(c) NED TAP cone 30 arcsec (canary likewise). Identity radius 2".
(d) Skydex index `match.py` cone 10 arcsec.
Query dates, radii, generic client names, <=1 concurrent per host;
responses cached under work/muse_1026orphan/cones/ with a query log.
A service that cannot be reached is recorded NOT CHECKED for that row —
never as a pass.

## Verdicts (frozen; no class claim)
UNKNOWN-OBJECTS headline row iff: primary orphan + G1-G5 + pixel PASS
(same-exposure stamp) + SIMBAD/NED cones done with no hit within 2" +
Skydex no hit within 10". Such rows are labelled UNKNOWN with the
single-exposure caveat in the table (latent/multi-epoch: NOT TESTED —
single-exposure census). If SIMBAD or NED is NOT CHECKED for a row, the
verdict is UNKNOWN-NED-NOT-CHECKED / UNKNOWN-SIMBAD-NOT-CHECKED (never
plain UNKNOWN), following the muse_keporphanx Amendment A3 precedent.
Otherwise: NEAR-GAIA / PM-SUSPECT / BLEND-SUSPECT(nn) / PIXEL-FAIL /
PIXEL-UNCLEAR / KNOWN-<catalogue> / NOT-PIXEL-VETTED-CAP /
NOT-CHECKED-<reason>. "Candidate/new object" appears only in the verdict
sense; no stellar/extragalactic class is asserted.

## Deliverables (frozen)
- Headline UNKNOWN-OBJECTS table (rid, RA/Dec, F146/stratum, det,
  sharpness, nn, nearest DR3/DR4 propagated + catalogue distances,
  pixel verdict, SIMBAD/NED/Skydex outcomes, verdict) + full orphan
  and verdict tables in one bundled tables.txt.
- Real vs C1 (4 shifts) orphan/matched counts per stratum incl. faint
  control stratum; sensitivities at 0.5"/2.0".
- Figures (PNG <=150 KB each, every one viewed): (1) orphan fraction vs
  F146 stratum (real vs shifted mean); (2) gate funnel counts;
  (3) pixel stamps of UNKNOWN rows (in the entry as assets, viewed).
- Draft entry `skydex/muse_1026orphan/<id>/` with `claim:` and
  `reproduce:` naming ALL staged files; `images.figure` set.
  House credit EXACTLY:
  discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
- Staging limits <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image,
  short_description <=120 chars; stage script fails on limits and uses
  the if-grep-then-exit-1 leftover-path test, proven with a planted bad
  file in a scratch dry run; offline validator
  (`scripts/check_finding.py --offline` in a scratch skydex checkout)
  exit 0 logged. No git/PR.
- HANDOFF.md kept current in work/muse_1026orphan/.

## Not checked / limitations (to state in the entry)
Single exposure: no latent/persistence test, no motion, no variability,
no colour (F146 only) — orphanhood is a catalogue statement about this
one snapshot, never a class. Gaia completeness is colour-dependent
(very red sources can be bright in F146 yet faint/absent in G).
PS1/CatWISE counterpart status not re-derived (Gaia/SIMBAD/NED/Skydex
only). Pixel vetting covers the frozen cap of 40 brightest gate-passing
orphans; remaining eligible orphans are catalogue-level only. Parent
sample is the sibling cache reused read-only (provenance stated).
progress-muse.md and PLAN_BACKGROUND.md: not present on this host
(checked 2026-12-13, as in sibling muse_* agents); dedup is by
program/observable plus the Skydex program check.

## Amendments
- A1 (2026-12-14, implementation only; no gate/radius/cap changed):
  pixel stamps are centred on the catalogue pixel position (x_psf, y_psf)
  in the cal image, not re-projected through the WCS, because this host's
  asdf/gwcs versions do not convert the files' gwcs tags (TaggedDict, no
  .invert — verified 2026-12-13 on the wfi01 _wcs.asdf). The catalogue
  position is the pipeline's own WCS-derived position, so the centred
  cutout is the same stamp. 03_match.py also had a mechanical index guard
  fixed after a crash on no-neighbour rows (before any count was seen;
  the run was repeated in full). 05b_pixels_retry.py recovered 26
  FETCH_FAILED stamps (S3 timeouts in 05_pixels.py) with the resumable
  downloader; finalists and gates unchanged.
