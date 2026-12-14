# RULES — muse_1061orphan (Roman program-1061 bright sources with NO Gaia DR3 and NO Gaia DR4 counterpart)

Frozen: 2026-12-13 (kurn clock), BEFORE any Gaia DR3/DR4 matching of the
parent sample in this search. Step-zero aggregates only were seen before
this freeze (`00_stepzero.py` -> `stepzero.json`: parent counts per F158
mag tier under candidate point-like cuts, neighbour-distance counts,
coverage/detection counts, exposure cadence, Gaia cache sizes; NO Gaia
match, NO orphan list). Amendments appended dated with reason and what
had been seen; no frozen gate is loosened after seeing survivors.

## Novelty / dedup gate (done first, on disk)
- Wave-19 brief scope: program 1061 field ONLY (Abell 3128 field).
- Distinct from `muse_romanredorphan` (faint tier 20<F158<=23, extreme
  colours, deep fields 1049/1062/1084 + LMC; bright tier here and 1061-only
  field) and from `muse_gaiaorphans` PR825 (bright F158<=20, deep fields
  1049/1062/1084, Gaia DR3 only) and `muse_keporphanx` PR1372 (Kepler tile
  1087, F146). `muse_1061varnative` PR1373 is a native-variable search in
  this field (time series, different selection); `muse_roman213excess`
  1061 pivot is an F213-excess colour census (its top-40 pixel-passed rows
  are deduped by position in 03b and never re-claimed by position);
  `muse_1061pmroman` stopped scoped (span 0.282 d, no Roman PM measurable).
- Skydex index check on finalists via `code/skydex/match.py` (recorded).

## Question
Roman program-1061 (Abell 3128 field, one visit per filter:
F062 36 exposures, F106/F146/F158/F213 18 each, imaging span
MJD 61339.877-61340.159 = 0.282 d on 2026-10-26/27, from exposures_1061.csv)
bright point sources with NO Gaia DR3 counterpart AND NO Gaia DR4
counterpart, using PM-propagated Gaia positions at frozen radii.
**Single visit: no Roman proper motion is measured or possible in this
field** (span 0.282 d; cf. muse_1061pmroman scoped stop). At F158<=20 Gaia
is essentially complete for ordinary stars, and Abell 3128 cluster
members are expected in Gaia, so a propagated bright orphan is anomalous
(very red/faint in G, high proper motion missed, artefact, or genuinely
uncatalogued). No physical class is claimed for any survivor.

## Parent sample (frozen; read-only sibling cache)
- Source: `work/muse_roman213excess/parent1061_dedup.parquet` (read-only;
  provenance: compactgal master `work/muse_compactgal/master/1061_0.parquet`,
  greedy brightest-F158 dedup within 1.5 arcsec, 495,068 rows).
- Primary mag: EE-corrected aper02 F158 magnitude
  m158 = 31.4 - 2.5*log10(f2_f158 / 0.6184147) (EE fraction from the
  roman213excess audit).
- HEADLINE bright tier (frozen): m158 <= 20.0, S/N158 = f2/e2 >= 10,
  ext_f158 <= 0.5 (point-like flag in this master), finite position.
  Step-zero counts: m158<=20 rows 3,042; S/N>=10: 3,035; +ext<=0.5: 1,985.
  No fwhm cut (step-zero: fwhm_f158<=0.6 would keep only 320/1,985 and
  skew strata to 19.5-20 because saturated bright stars inflate fwhm;
  fwhm is recorded per row and morphology is judged at pixel stage).
  No image_flags cut (OTHER_BAD_PIXEL lesson).
- Mag strata (frozen): S1 <=18.0; S2 18.0-19.0; S3 19.0-19.5; S4 19.5-20.0.
- FAINT CONTROL stratum (completeness falloff only, never headline):
  20.0 < m158 <= 21.5, same point-like cuts (step-zero rows 5,549 before
  point cuts), matched with identical radii.
- Epoch: single F158 visit median MJD 61340.0983 (exposures_1061.csv) for
  every parent (decimal year = 2000 + (MJD-51544.0)/365.25); filters are
  sequential within 0.28 d so one epoch is used for all parents (stated).

## Gaia catalogues (frozen, read-only caches; no new TAP query for matching)
- DR3: `work/muse_roman213excess/gaia_DR3_1061cone.csv` (9,813 rows;
  ref_epoch column present, 2016.0). DR4:
  `work/muse_roman213excess/gaia_DR4_1061cone.csv` (10,309 rows;
  ref_epoch 2017.5). Both were queried by muse_roman213excess with
  must-return canaries (their HANDOFF/RULES); coverage verified at
  step-zero: cache spans RA 51.25-54.04, Dec -53.30..-51.61, fully
  enclosing the parent footprint RA 52.09-53.33, Dec -53.11..-52.09.
- Propagation (frozen): each Gaia source with finite pmra/pmdec is moved
  from its ref_epoch to the Roman epoch (single group, one epoch for the
  whole field): ra += (pmra*dt/3.6e6)/cos(dec), dec += pmdec*dt/3.6e6.
  Sources without finite PM stay at catalogue position (catalogue tier).

## Match radii and orphan definition (frozen)
- PRIMARY radius: 1.0 arcsec to the PM-propagated position. A parent is
  an ORPHAN (primary) iff NO DR3 source AND NO DR4 source within 1.0".
- Sensitivities reported (never redefine orphan): 0.5" and 2.0" tiers;
  nearest DR3 and DR4 propagated distances (search to 5") per parent;
  unpropagated (catalogue-position) nearest distance per parent.
- A parent with a catalogue-position match <=1.0" but propagated
  distance >1.0" is flagged PM-SUSPECT (possible high-PM Gaia star with
  discrepant PM), never headline UNKNOWN.
- An orphan with a propagated Gaia neighbour in 1-2" is flagged NEAR-GAIA
  and excluded from headline UNKNOWN (kept in the orphan table).

## Controls (frozen)
- C1 Shifted positions: parent RA/Dec shifted by +30" Dec, -30" Dec,
  +30"/cos(dec) RA, -30"/cos(dec) RA (4 shifts), identical radii and
  propagation; orphan rates per stratum S1-S4 + faint stratum. The
  shifted matched fraction estimates the chance-match probability at
  1.0"; reported per stratum, no threshold tuned on it.
- C2 Positive control: parents with a propagated Gaia match <=0.3" are
  the matched control set (their per-stratum counts are the completeness
  denominator); no artificial injection is claimed — catalogue-level
  completeness is measured directly by the C1 chance rate. (Planted test
  in brief = staging planted-bad-file test below; a synthetic-source
  injection through Gaia catalogues is impossible and is recorded as
  such, not faked.)
- C3 Faint-stratum control: orphan rate at 20-21.5 (expected higher)
  vs S1-S4 — a flat rate would indict the matching, a rising rate
  matches known Gaia completeness falloff.
- C4 Cluster split: orphan counts inside 600 arcsec of Abell 3128 centre
  (52.725, -52.39) vs outside, per stratum (members expected in Gaia).

## Headline eligibility (frozen gates, applied before pixel vetting)
An orphan (primary definition) becomes a PIXEL FINALIST iff ALL hold:
  G1 bright tier (m158<=20, S/N>=10, ext<=0.5) [by parent construction]
  G2 nearest propagated DR3 AND DR4 distance > 2.0" (no NEAR-GAIA flag)
  G3 catalogue-position nearest DR3/DR4 distance > 1.0" (no PM-SUSPECT)
  G4 nn_arcsec >= 2.0" (nearest deduped-master neighbour; no blend flag)
  G5 cell-edge interior: 200<=x<=4800 and 200<=y<=4800 px (coadd edges)
  G6 coverage: ncov_f158 >= 1 (no coverage flag; step-zero: 68/3,035
     bright S/N rows have ncov=0 and are counted at this gate)
Cap: at most 40 pixel finalists, ranked by m158 ascending, tie-break
ra ascending. All other eligible orphans stay catalogue-level
(verdict NOT-PIXEL-VETTED-CAP, count stated). Ranking frozen here.
Single-visit adaptation: the keporphanx G5 (n_dates>=2) is unsatisfiable
by construction in 1061 (one visit per filter; step-zero ndet_f158==1 for
all bright rows). Every finalist therefore rests on a single visit set
and carries the qualifier in its verdict (see Pixel vetting).

## Pixel vetting (frozen; capped finalists)
For each finalist: fetch the L3 coadd cell stamps in F158 and F062
(visit 01001001006001 / 01001001004001) from the public bucket via
l3io range reads, cut at the master (x,y), measure peak offset, peak
S/N and peakfrac vs per-cell bright-star references (roman213excess
05c method, adapted). PASS = peak S/N>=5 and peak offset <=10 px in
BOTH filters; peakfrac-vs-star recorded as morphology diagnostic
(extended sources recorded, not failed for extension alone). Every
stamp is viewed by me in a contact montage: visual FAIL (diffraction
spike/bleed through centre, saturation artefact, edge, neighbour
explains it) overrides any metric PASS; only metric PASS + visual PASS
can be headline UNKNOWN.
Latent/persistence: 1061 has one visit per filter, so every source is
single-visit-set by design. A catalogue-level predecessor-exposure
check is attempted read-only from the muse_1061varnative per-exposure
light-curve cache (same-detector same-pixel bright predecessor in the
preceding exposure of the same filter sequence; result per finalist,
or NOT_RUN-NO-CACHE-ROW if the finalist is not in that cache). The
full L2 predecessor-pixel test is NOT RUN for coadd sources; this is
stated in every verdict and in the entry. Headline rows are therefore
labelled UNKNOWN-PIXEL-PASS-SINGLEVISIT, never plain UNKNOWN, and no
claim rests on latent exclusion.

## Known-object checks (fresh, per pixel finalist)
(a) SIMBAD TAP cone 30 arcsec (Harvard mirror; canary on Abell 3128
    600-arcsec cone first; failure = NOT CHECKED named);
(b) NED TAP cone 30 arcsec (canary NGC 1316; NED may be unreachable —
    failures recorded honestly as NOT CHECKED with attempts logged,
    never inferred from empties);
(c) Skydex index `match.py` cone 10 arcsec (existing index, no rebuild);
(d) position dedupe (2 arcsec) vs muse_roman213excess 1061 ranked40 /
    verdicts1061 rows and muse_1061varnative dispositions (read-only
    reuse), flagged never re-claimed.
Identity radius for (a)/(b) is <2 arcsec (hits at 2-30 arcsec recorded
as neighbours); Skydex identity radius 10 arcsec as frozen in keporphanx.
Query dates, radii, client `1061orphan/1.0`, <=1 concurrent per host,
requests cached under work/muse_1061orphan/cones/ with query log.

## Verdicts (frozen; no class claim)
UNKNOWN headline row iff: primary orphan + G1-G6 + pixel PASS (metric +
visual) + checks (a)-(d) done with no identity hit + latent check not
SUSPECT (NOT_RUN allowed, labelled) — verdict
UNKNOWN-PIXEL-PASS-SINGLEVISIT (UNKNOWN-NED-NOT-CHECKED suffix if NED
was unavailable, mirroring keporphanx Amendment A3;
UNKNOWN-SIMBAD-NOT-CHECKED likewise). Otherwise: NOT-PIXEL-VETTED-CAP /
NEAR-GAIA / PM-SUSPECT / BLEND-SUSPECT(nn) / EDGE / COVERAGE /
PIXEL-FAIL / PIXEL-UNCLEAR / KNOWN-<catalogue> / LATENT-SUSPECT.
No stellar/extragalactic class, distance or redshift is asserted.

## Deliverables (frozen)
- Headline UNKNOWN table (one row per pixel finalist-row: rid, RA/Dec,
  m158, stratum, S/N158, ext, fwhm, nn, x/y/cell, ncov, nearest DR3/DR4
  propagated + catalogue distances, dist to Abell 3128 centre, pixel
  metric + visual verdicts, SIMBAD/NED/Skydex/dedupe outcomes, latent
  outcome, final verdict) + full orphan table.
- Real vs C1 (4 shifts) orphan/matched counts per stratum incl. faint
  control stratum; sensitivity at 0.5"/2.0"; cluster split C4.
- Figures (PNG <=150KB each, every one viewed): (1) matched/orphan
  fraction vs m158 stratum (real vs shifted mean); (2) funnel counts
  (parent -> orphan -> gates -> pixel cap -> UNKNOWN); (3) pixel
  contact sheet(s) of finalist stamps (labelled by rid).
- Draft entry `skydex/muse_1061orphan/<id>/` with `claim:` and
  `reproduce:` naming ALL staged files; `images.figure` if a figure
  viewer block is used. House credit EXACTLY:
  discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
- Staging limits <=95 files, <4MB total, <=500KB/file, <=150KB/image;
  stage script fails on limits and uses pre-sed if-grep leftover-path
  test; planted-bad-file proof in a scratch dry run; offline validator
  exit 0 logged. No git/PR (coordinator local check; PR only for a
  confirmed new finding).
- HANDOFF.md kept current in work/muse_1061orphan/.

## Not checked / limitations (to state in entry)
Single visit per filter: no Roman PM, no latent exclusion (catalogue-
level attempt only, see above); Gaia completeness is colour-dependent
(very red sources can be bright in F158 yet faint/absent in G) —
orphanhood alone is not a class; cluster-field crowding (Abell 3128)
degrades Gaia completeness and blending; SIMBAD/NED/2MASS cones only
(no PS1/CatWISE re-derivation); pixel cap 40 brightest (rest
catalogue-level); row-level match uses sibling caches (provenance +
dedupe counts stated); L3 coadd stamps stack the 2 exposures per
pointing, they are not a second epoch.

## Amendments
(none at freeze)

## Amendment A1 — 2026-12-13 (mechanics; before verdicts, latent outcome not yet used)
03_latent.py first version required cache columns ra/dec; the
muse_1061varnative light-curve cache uses ra_psf/dec_psf/x_psf/y_psf
(schema printed in run log). All finalists were labelled
NOT_RUN-NO-CACHE-ROW by that mismatch. Fix: map ra_psf->ra,
dec_psf->dec, x_psf->x, y_psf->y, and order predecessor exposures by
(filt, det, median t) within the same filter sequence. No frozen gate,
radius or verdict rule changes; latent outcomes had not been inspected
(all values were the NOT_RUN label itself).

## Amendment A2 — 2026-12-13 (mechanics; before any per-object SIMBAD cone)
03_cones.py canary required the literal string "Abell 3128" among the
TOP 10 rows of a 600-arcsec SIMBAD cone. Both Harvard mirrors returned
10 rows (cluster members, otypes GiC/G/LIN/AGN; cached canary CSVs), so
the service and query path demonstrably work, but the arbitrary TOP-10
subset did not include the cluster entry itself and the canary was
marked failed. Fix to the keporphanx precedent: canary passes iff the
service returns rows. No per-object cone had been run when this was
amended (chain stopped at the canary stage); no frozen radius, verdict
or identity criterion changes.

## Amendment A3 — 2026-12-13 (mechanics bug; BEFORE any draft; buggy-run downstream discarded)
Diagnostic after the first full chain found several headline rows with a
Gaia DR4 catalogue source within 0.2 arcsec. Root cause in
01_match.py query(): chord = 2*sin(radians(rmax/ARCSEC)/2) applied
np.radians (degrees->radians) to an angle already in radians
(rmax/ARCSEC), shrinking the effective search radius from 5.0 to
0.087 arcsec. Matched parents pile at <=0.1 arcsec in the buggy run,
confirming the cap. Fix: chord = 2*sin((rmax/ARCSEC)/2). All
downstream products of the buggy run (select, latent, pixels, cones,
verdicts, pixel_visual) are DISCARDED and the chain rerun from
01_match with the frozen gates unchanged. No gate, radius or verdict
rule changes; the bug inflated orphans, it did not loosen any gate.
