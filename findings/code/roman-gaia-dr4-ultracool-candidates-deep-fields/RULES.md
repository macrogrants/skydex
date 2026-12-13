# muse_gaiadr4ucool RULES — frozen 2026-12-13 21:42 UTC (before any candidate selection/matching)

Machine: load<27 start, never >=32; 1 worker; nice -n 19 ionice -c3;
OMP/OPENBLAS/MKL/NUMEXPR=1 before numpy. Own folders ONLY
code/muse_gaiadr4ucool/, work/muse_gaiadr4ucool/, skydex/muse_gaiadr4ucool/.
No git/PRs/publishing. Coordinator stages locally; PR only for confirmed new finding.

## Novelty gate (done first, on disk)
- muse_ydwarfpm (work/muse_ydwarfpm/RULES.md+HANDOFF.md): late-T/Y PM+colour
  candidates in COSMOS 1049 + Kepler 1087 PM *bulks* (ACS/PS1 first epoch),
  0 new. Fields overlap only 1049; method = bulk PM x Roman F062-F158/HSC-PS1.
  NOT this search: no Gaia DR4 BP-RP/PM/parallax selection, no 1062/1084.
- muse_gaia4pm (work/muse_gaia4pm/RULES.md+HANDOFF.md, PR 1096): DR4 high-PM
  (>100 mas/yr) + PM-anomaly in deep fields, bright Roman sample F158<=20,
  NO colour selection (no BP-RP, no Roman red colour). 13 new high-PM listed.
  NOT this search: colour+astrometry ultracool selection; any overlap
  (e.g. a gaia4pm rid also passing here) is flagged known_gaia4pm, never re-claimed.
- gaia4 / muse_gaia4new / muse_gaiaorphans: DR4-new/orphan (no-DR4-counterpart)
  searches; this search requires a DR4 counterpart, disjoint by construction.
Verdict: NOT duplicate. Proceed with colour+astrometry remainder only.

## Step-zero aggregates (only data seen before freeze)
work/muse_gaiadr4ucool/results/step0_aggregates.json (00_step0_aggregates.py):
DR4 cached boxes (work/muse_gaia4pm/gaia/gaia4_{1049,1062,1084}.csv =
gaiadr4.gaia_source cones, read-only reuse) and bright Roman samples
(work/muse_gaiaorphans/sample_*.parquet). Key aggregates:
BP-RP p95 ~2.96-2.99, p99 ~3.8-3.9 in all fields; Roman F062-F158 p95 ~2.71-2.73,
p99 ~3.38-3.52 (1049/1062); 1084 F106-F158 p95 0.54 p99 1.22, F129-F158 p95 0.46 p99 0.83.
No candidate identity was inspected.

## Parents (frozen)
- Gaia DR4: gaiadr4.gaia_source cached boxes above (20,881 / 36,492 / 51,378 rows).
  Limitation stated: all_source_astrometry-only sources not in gaia_source are missed.
- Roman: own extended parent built like muse_gaiaorphans/01_build_samples.py but
  F158<=21.0 (step-zero gaia4 freeze claim_f158_max=21.0), sn_f158>=10, same
  point-like cuts (1049/1062: ext<=0.5, 0.5<=sharp<=1.1 from roman_master;
  1084: ext<=0.5, ell<=0.5, 0.3<=sharp<=1.3 from highz cats, 0.6arcsec clustering).
  Counts recorded in selection log; pixel vet uses L3 stamps.

## Primary selection (ALL required; frozen)
Gaia (per DR4 row):
 G1 phot_g_mean_mag <= 21.5, finite BP, RP; BP-RP >= 2.50
 G2 pm_snr = sqrt((pmra/e)^2+(pmdec/e)^2) >= 5, finite pmra/pmdec/errors>0
 G3 parallax > 0 and parallax/parallax_error >= 3
Roman (matched, see Matching):
 R1 point-like parent above, finite mag_f158 <= 21.0, sn_f158>=10
 R2 red Roman colour (sn>=5 in each band used):
   1049: F062-F158 >= 3.00
   1062: F062-F158 >= 3.00 AND F087-F158 >= 0.90
   1084: F106-F158 >= 0.90 AND F129-F158 >= 0.60
 R3 (headline-nearby subset, reported separately): pm_tot>=20 mas/yr OR
    parallax_snr>=10. Primary passers failing R3 are Tier-B (listed, not headline).
Matching: propagate Gaia (ref_epoch, else 2017.5) with PM to Roman epoch
(per-field median sample mjd; 1084 median exposure mjd from data/index/exposures_1084.csv
if available else 61327.37 as gaia4pm), linear; nearest within 1.0 arcsec,
both-ways nearest required for headline. Step-zero gaia4 separation p99 (<=2arcsec
clear matches) was 0.20-0.26 arcsec per field.
No spectral-type claim beyond "ultracool/brown-dwarf candidate consistent with
gates"; no distance claim except 1000/parallax pc quoted as inferred if plx_snr>=3.

## Controls (frozen, run before/with selection counts)
 C1 Shifted cones: Roman positions shifted +-60arcsec in RA and Dec (4 shifts,
    cos-dec applied), identical matching+cuts; report real vs each shift per
    colour/mag stratum: BP-RP [2.5,3.0) / >=3.0 x F158 (<=19, 19-20, 20-21].
 C2 Colour-shuffle: permute Roman red colours among matched pairs (seed 20261213,
    200 perms) and separately permute Gaia BP-RP; report median/95% count vs real.
 C3 BP-RP error cut: TAP fetch (finalists/preliminary passers only) of
    phot_bp/rp_mean_flux_over_error for gaia_source; sigma_BP-RP =
    1.0857*sqrt(1/foe_bp^2+1/foe_rp^2); headline requires sigma<=0.20 mag.
    Canary cone first (Barnard star must return); failure => NOT CHECKED, downgrade.
 C4 Positive control / planted test: inject synthetic matches? At minimum:
    known red high-PM star in field boxes (from step-zero: BP-RP>=3, pm>=100,
    plx_snr>=10 DR4 rows matched in Roman parent) must be recovered by the
    pipeline if Roman colour also red — recorded, not claimed. Planted-test
    for staging script (bad local path) required separately.
 C5 Shifted colour box (diagnostic): BP-RP [2.0,2.5) with all else equal, counts only.

## Follow-up for headline passers (frozen, capped)
 Pixel vet: L3 coadd stamps via copied photlib (F158 + one redder/shorter filter
 where available), cap 30 objects (rank by BP-RP desc, then pm desc; all if <=30).
 PASS iff compact point source centred <0.3arcsec of Roman catalogue position,
 no neighbour within 1arcsec brighter than 50% of aperture flux. FAIL else.
 Latent: candidates are multi-exposure catalogue sources (nexp/nep recorded);
 if nexp<=2 or single visit, predecessor-pixel latent test stated/required —
 for 1084 singles use pop-sky screen if available else record NOT CHECKED and
 do not headline-claim single-visit-only objects.
 Dedupe: Skydex match.py 5arcsec (index VERSION recorded); gaia4pm candidates_new.csv
 (2arcsec / source_id), ydwarfpm published lists, pm lists — hits flagged known_*,
 excluded from UNKNOWN-OBJECTS headline (listed separately).
 SIMBAD/NED: fresh TAP cones (10arcsec) for finalists only, with Antennae
 (180.48,-18.52, 60arcsec) must-return controls per service (gaia4/07_checks pattern);
 failure => NOT CHECKED with date. Radius 10arcsec.

## Headline output
UNKNOWN-OBJECTS table: headline passers (primary+R3+BP-RP-error (or NOT CHECKED
downgrade)+pixel PASS/not-required+not known) with Gaia id, coordinates, G, BP-RP,
pm, parallax, Roman mags/colours, sep, dedupe/SIMBAD/NED outcomes.
If zero: scoped limits-style draft local only, with real-vs-control numbers.

## Credit (exact, frozen)
discoverer: "@pmcao, Anna Cao, Alex Cao"
found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
claim:/reproduce: naming all staged files; images.figure if needed.
Stage limits: <=95 files, <4MB total, <=150KB/image; planted bad-path test;
offline validator exit 0; view figures before HANDOFF.

## Amendment A1 — 2026-12-13 21:55 UTC (control correction only; NO thresholds changed)
Discovered in 02_select.py logs: the first colour-shuffle permuted colours only
within the already-Gaia-cut matched set (all BP-RP>=2.5), so its count is
invariant by construction (median == real by algebra, not evidence).
That control is DISCARDED as uninformative (recorded, not hidden).
Replacement (02b_shuffle.py, thresholds unchanged): match ALL Gaia
(G<=21.5, finite BP/RP/PM/plx) to the Roman parent both-ways <=1arcsec,
then (i) permute the Roman-red boolean among colour-finite broad matches,
(ii) permute BP-RP among broad matches, 200 permutations each (seed 20261213),
applying the unchanged frozen cuts to the unpermuted side. Real count in the
broad matching must reproduce the 22 preliminary passers (check recorded).

## Amendment A2 — 2026-12-13 (SIMBAD dedupe clarification; no colour/astro thresholds changed)
Fresh SIMBAD cones (10arcsec, Antennae control PASS 2026-12-13) for the 22
preliminary passers return, for two provisional headline objects, a 2MASS star
at the PM-consistent position: 1049 rid156735 = 2MASS J10030710+0219470 (LM*)
at 0.10arcsec; 1049 rid125310 nearest SIMBAD entry 2MASS J10002398+0221162 (*)
at 1.30arcsec, consistent with its 48 mas/yr PM over the ~26 yr 2MASS-2026
baseline (epoch difference stated; catalogue 2MASS epoch ~2000). Both are
therefore known_simbad and excluded from UNKNOWN headline (listed as known
stars whose Roman colours are consistent). Separations from a dedicated
re-query (04b_simbad_sep.py, headline+known objects) are in
results/simbad_separations_headline.csv. NED: control cone timed out
(2026-12-13T21:56:52Z) => NED NOT CHECKED for all objects.
