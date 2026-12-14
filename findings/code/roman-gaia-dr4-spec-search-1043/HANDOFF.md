# HANDOFF muse_gaiadr41043spec — Gaia DR4 spectroscopic search, 1043 cone

Agent muse_gaiadr41043spec (Muse Ember 1.1), kurn only, NO Mac compute
(scripts authored in synced tree, scp'd; every execution on kurn; figures
scp'd to the Mac only for viewing). Folders ONLY code/muse_gaiadr41043spec,
work/muse_gaiadr41043spec, skydex/muse_gaiadr41043spec. No git/PRs.
1 computing worker; gates wait while 1-min load >=40, never start >=48
(load 5-17 throughout, no gate waits needed); nice -n 19 ionice -c3;
thread vars=1 before numpy in every script.

House credit (exact): discoverer "@pmcao, Anna Cao, Alex Cao"; found_by
"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".

## STATUS COMPLETE 2026-12-14 (local draft only, no PR by agent)

RULES.md frozen 2026-12-14T14:05Z before any 1043-cone DR4 spec query (see
RULES for dedup CLEAR, disclosed parents, frozen criteria). Amendments:
A1 source_id string parsing (C4 float64 bug, mechanics); A2 Skydex
no-out-file = 0 matches (match.py writes --out only when matches>0,
mechanics). Bundle path sanitisation in 06 (staging hygiene).

Endpoint: ESA TAP sync returned HTTP200 HTML outage page for every query;
fell back to Gaia@AIP async TAP per frozen rule (eclipticxp A2 / 1061xp A4
pattern). Controls on AIP: C1 PASS (3C273 gaia_source cone n=5), C2 PASS
(qso_candidates 3C273 n=2), C3 PASS (galaxy_candidates M31 n=10), C4 PASS
(2arcsec roundtrip, exact string id). Intermittent AIP HTTP400/504 retries
logged in chain logs; every tile/query eventually OK or cached.

Search: box RA 293.60-295.05, Dec +45.80..+46.82. Tiled cones (12 tiles,
r=0.32deg) galaxy_candidates clipped n=74, qso_candidates n=134; gum boxes
gum_galaxy n=3319, gum_qso n=42. Union DR4 spec catalogue n=3566
(GALAXY 3393, z finite 3322; QSO 173, z finite 162; BOTH/AMBIG 0).
Roman parent: deepvar parent.csv n=60,266 (read-only).
Matches Roman->DR4 nearest <=1arcsec (ring 1-2 in counts.json):
GALAXY real 51 vs shifted Dec55 / RA51 (no excess; catalogue only);
QSO real 34 vs shifted Dec1 / RA3 (excess). DR4->Roman matched <=2arcsec
n=228 (<=1arcsec: GALAXY 50, QSO 34; bundle head-200 table).
Support joins for matched ids fetched OK: ap_class n=35, vari_agn n=11,
grav_lens_redshift n=15 (supporting only).
Planted test PASS: on-position 20/20 recovered same source_id <=1arcsec;
offset +30arcsec 0/20.

Novelty (frozen criteria 1-4): prefilter n=5, all 5 pass (Skydex 0 within
5arcsec for all 5, stdout in work log; prior_minsep 186-418arcsec).
Pixel vet (cap 5 brightest = all 5): 5/5 PASS (centroid off 0.01-0.02arcsec;
growth within 0.60-1.30x same-exposure star; L2 stamps deleted after use).
Claimed novelty cross-ids (Gaia DR4 source_id, z_qsoc, Roman sid, mag_f158):
- 2128109050530025088 z=0.868 [0.863-0.874] probQ~1.000 zsocprob0.67 sid11519 mag19.01 sep0.003as
- 2128126436563199104 z=0.393 [0.391-0.394] probQ~1.000 zsocprob0.69 sid43423 mag19.26 sep0.005as
- 2128166091989650560 z=1.606 [1.600-1.611] probQ~1.000 zsocprob0.67 sid47891 mag19.26 sep0.001as
- 2128124615491590144 z=1.723 [1.708-1.739] probQ~1.000 zsocprob0.68 sid33989 mag19.59 sep0.002as
- 2128175369121468800 z=1.163 [1.132-1.195] probQ~1.000 zsocprob0.72 sid48077 mag20.07 sep0.002as
(4/5 also in vari_agn; ap_class star prob ~1e-5 for all 5. DR4 redshifts are
catalogue facts; no new redshift measured. Positions RA/Dec in entry table.)

Dedupe inventory: deepvar unknown_objects (n=3) + verdicts (n=16) used;
muse_gaiadr4xp and muse_gaiadr41043xp classified parquets absent at match
time -> NOT CHECKED for criterion (4) against those lists (stated in entry).
gaiadr4.astrophysical_parameters absent (columns n=0) -> NOT CHECKED.
grav_lens_redshift not listed in AIP TAP_SCHEMA.tables but its columns
query returned n=21 and the matched-id fetch succeeded (n=15).

Draft: skydex/muse_gaiadr41043spec/roman-gaia-dr4-spec-search-1043.md +
fig_main.png + pixel_montage.png + attach/ (15 files). Figures VIEWED by
agent (scp to Mac): fig_main (GALAXY real≈controls, QSO 34 vs 1/3) and
pixel montage (5 centred sources at crosshair, all PASS).
Staging (scratch copy on kurn, deleted after): clean 18 files / 0.23 MB,
limits OK (<=95 files, <4MB, <=500KB/file, <=150KB/image);
planted-bad-file dry run rc=1 (trips as required); offline validator
scripts/check_finding.py --offline exit 0, dedup CLEAR vs 1003 findings.
Scripts: code/muse_gaiadr41043spec/{gate,taplib,00_audit,01_inventory,
02_tiles,03_match,04_planted,05_pixel,06_figs_entry,30_stage}.py +
run_all.sh + wait_esa_chain.sh (fallback rerun path if TAP down).
Raw TAP caches in work/muse_gaiadr41043spec/raw/ (resumable per query).

Not checked: see above (AP table absent; XP prior lists absent). Latent
single-date test inapplicable as frozen (multi-date parent; stated).
No submission anywhere; no git/PR by agent. Coordinator decides publish.
