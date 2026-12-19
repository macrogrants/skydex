# HANDOFF muse_eclipticnss — COMPLETE 2026-12-13 (kurn the project root)
Folders ONLY: code/muse_eclipticnss/, work/muse_eclipticnss/, skydex/muse_eclipticnss/. No git/PRs.
Gates honoured: 1 worker, start only 1-min load <40 (loads 14-31 seen), never >=48,
nice -n 19 ionice -c3, threads=1 before numpy in every script. Read AGENTS_COMMON.md + progress-muse.md.
Dedup: gaiadr4ecliptic = stationary DR4 gaia_source/vari/PM census x 1020/1083 (RULES grep for
nss_two_body_orbit/bh_two_body_orbit/nss_multiple_orbits = 0/0/0, 00_audit novelty_audit.json);
gaia4nss deep fields, kepnss4 Kepler, gaiadr4bulgenss bulge, gaiadr4nsslmc LMC — disjoint.
This agent = NSS ORBITAL tables x 1020/1083, stationary hosts only (SSO/movers excluded).

## Result (scoped census entry drafted; coordinator decides publication, wave-12 rule)
- RULES.md frozen 2026-12-13 BEFORE any NSS box/cone count for 1020/1083 (sha d657d699... at freeze;
  053cce49... after A1). Amendments: A1 coverage-stem conformance (no NSS seen); A2 canary syntax
  conformance (fetch counts seen, no matching; first canary HTTP400 trailing =1, fixed to proven
  1=CONTAINS form; kepnss4 hit identical fault). Fig overplot + ctrl["shift"] attribute bugfixes
  disclosed here (DataFrame.shift method shadowed the column: fig/claim shifts read 0 in first
  draft, CSV always correct; fixed by bracket access, regenerated fig+entry, re-viewed).
- Coverage from disk indices (00_audit, coverage.csv): 1020 = 420 exposures, all assigned to the
  19 subfield boxes (28 exp p00-p08 [p04 double-visit 56], 14 exp p09-p18; F062-F213);
  1083_orion = 120 exp 2026-10-08 (F062/F106/F146/F158/F213); 1083_303 = 120 exp 2026-09-30/10-01
  (f106/f146/f158; r0108301 prefixes of l2_index_1083.csv only).
- Fetch (01): NSS2 1271 / NSS2S 16 / NSSM 7 / NSSMS 2 in-box rows, 0 unavailable strips;
  BH 126 + EXO 9586 reused read-only from muse_gaia4nss cache (sha in novelty_audit.json, controls PASS there).
  Canaries (02): 2-arcsec round-trips PASS x4 (NSS2/NSS2S/NSSM/NSSMS TOP-1 rows).
- Matching (03, propagated 2017.5 -> per-subfield Roman epoch, 1.0 arcsec to sibling quality samples):
  PLANTED 20/20 recovered (correct Roman row, <=1 arcsec). BH: 0 in any expanded box (verified locally
  on the reused 126). EXO: 3 in-box, 0 matched (nearest Roman sample 342/511/1212 arcsec — box gaps),
  1 Tier C. NSS2: 409 matched, median sep 0.0063 arcsec, 394 <=0.3 arcsec; shifts RA+60 20 / RA-60 26 /
  Dec+60 33 / Dec-60 37. NSS2S: 1 matched (sep 0.594 arcsec, sep_gt_03). NSSM: 2 matched (median 0.010).
  NSSMS: 0/2. OUTSIDE_BOX_PROPAGATED: 0 rows. Characterized 412 matched rows; point-like (ext_best<=0.5) 342.
  Mover exclusion vs gaiadr4sso tracklets (n=41): 0 excluded. gaiadr4ecliptic headline overlap: 12 NSS2 rows.
- Skydex (04, index 732db32d): 8 matched unique sources hit <=2 arcsec in 3 findings (incl.
  roman-wfi-t-dwarf-candidates) — flagged skydex_hit2, not claimed. Overlap vs gaia4nss/kepnss4
  matched source_ids: none ([]/[]).
- SIMBAD (04, fresh TAP cones 10 arcsec, Algol-field canary PASS n=3): 40 ranked finalists
  (tier1 BH none in-box; tier3 EXO x3 ranks 1-3; tier5 sep_gt_03; tier6 brightest fill).
  HIT <=2 arcsec: 24 rows (incl. EXO Gaia-ASOI-07280 NO_COUNTERPART_KNOWN_SIMBAD, nearest Roman 511 arcsec);
  NO_HIT: 16 rows. Remaining rows SIMBAD_NOT_CHECKED by frozen cap (stated, never empty-as-absent).
- Figs (05) VIEWED: fig_main (sky clusters by verdict / real-vs-shifted / separation histogram,
  median 0.006 arcsec) + fig_magperiod (Roman AB vs log period, 412 rows). Global-scale left panel
  shows per-field clusters only — stated in entry caption as all-RA projection.

## Draft
skydex/muse_eclipticnss/roman-gaia-dr4-nss-ecliptic-census/ (entry + tables.txt + 2 PNGs <=150KB);
stage skydex/muse_eclipticnss/stage_muse_eclipticnss.sh. batch_count 1299, short_description 100 chars.
Planted bad-path proof + offline validator: see validator_offline.log / stage log lines below.
Credit EXACT house wording in entry (discoverer/found_by/measured_by as briefed).

## Failures / not checked
- rvs_two_body_orbit NOT CHECKED (no coords; by-source_id overlap not run). nss_masses annotation not used.
- Pixel stamps NOT DONE (catalogue census; no claim rests on pixels). Latent INAPPLICABLE (multi-epoch masters).
- SIMBAD only cap-40 finalists; NED/VSX/TNS not queried. 1083_303 sample = sibling 12-of-120 subset.
- No Roman colour in sibling samples (best-filter only) — stated limit.
- Scripts: code/muse_eclipticnss/00..06 + run_all.sh + stage in skydex/muse_eclipticnss/. Outputs in work/muse_eclipticnss/.

## Staging + validator (final)
Planted bad-path proof: bad string planted in tables.txt -> stage exit 1 pre-sed (leftover-path
test, if-grep-then-exit form); plant removed -> clean stage exit 0: 14 files, 321163 bytes,
short_description 100 chars. NOTE: RULES.md/HANDOFF.md contained the literal project path and
failed the clean pre-sed test; relativised to "the project root" in those two files before the
clean stage (no science content changed). Scratch checkout (hardlink copy of skydex_repo) staged,
offline validator exit 0: dedup CLEAR (864 findings), viewer CLEAR, code CLEAR (13 files, 301 KB);
log work/muse_eclipticnss/validator_offline.log. Scratch deleted after validation.
