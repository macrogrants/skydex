# HANDOFF muse_hvsdr4 (wave-11) — COMPLETE 2026-12-13
RULES.md frozen 2026-12-13 15:58 UTC before any vtan/tail counting (prior exposure disclosed §0; amendments A0 error-units fix, A1 pixel metric).
Novelty gate: PR698 (DR3 photometric, Kepler-weighted, 0 Gaia confirmations, DR4 left open) + gaia4pm draft (PM>100 mu-space listing/anomaly, no vtan tiers) read in full. Boundary stated in RULES §1 and entry: gaia4pm = anomaly/mover listing; this = velocity tail with distance tiers. NOT covered -> proceeded. Parallel gaiadr4lmcpm (1018) / gaiadr4bulgepm (1054) are different fields.
Cap: 1 worker, nice/ionice, threads=1, load checked (<35 brief; practiced <27).
Folders only: code/muse_hvsdr4, work/muse_hvsdr4, skydex/muse_hvsdr4. No git/PRs. Disk 7.6 MB work.

## Result — draft ready for coordinator review
Entry: skydex/muse_hvsdr4/roman-gaia-dr4-runaway-velocity-tail/ (16 staged files, 422,690 bytes, short_description 113 chars; fig + 3 stamps <150 KB each; offline validator exit 0 in scratch checkout; planted-bad-file stage test exit 1 pre-sed, plant removed, restaged clean). Credit: Muse Ember 1.1 wording.

- Canary: cached gaia4pm Barnard control re-verified locally (50 rows, max PMtot 10395 mas/yr, plx 547 mas) before matching. No new TAP query (cached, stated).
- Samples: parent 20,374 (3372/2902/14100). Primary PM both-ways matches: 2543/2388/11149 = 16,080. Tiers: A 918/1107/5045 = 7,070; B 341/298/1395 = 2,034; C 1284/983/4709 = 6,976.
- Tier A >=250: 17/18/28 = 63 (real) vs 0 in ALL 12 shifted (+-60") controls. >=400: 6. Tier B >=250: 53 (weak, not headline). Tier C: no velocity (1 PM>100 object, d_needed250=511 pc, in tables).
- PM scrambles (200/field, seed 20261213): >=250 means 61.2+-5.7 / 74.3+-6.2 / 263.1+-11.7 — ABOVE real (mu-distance anticorrelation); real tail = smooth halo tail (Tier A median vtan 53/55/45 km/s), no outlier population claimed.
- Headline prepixel 62 (1 ruwe-missing excluded). Pixel: 62/62 PASS (59 own stamps, 3 reused gaia4pm PASS). Dedupe: in_runaway698 0/62; in_gaia4pm 6 (3 claimed velocity updates: 1049/146843 v627+-85 hyper+robust, 1084/3328 v278+-2, 1084/12134 v269+-4 — flagged, not re-claimed); Skydex <=2" flagged 15.
- Claimed: 47 = 44 claimed-new (1049:12, 1062:9, 1084:23) + 3 gaia4pm updates. Robust (v-2sig>=250) claimed-new: 13. Hyper claimed-new: 1084/5379 (509+-45), 2587 (428+-29), 23581 (415+-54), 15389 (407+-32).
- Traceback: 0/62 tracks within 2 deg of GC in 0-100 Myr (tangent-linear); most 10-Myr offsets >10 deg (wraps) — no origin claim.
- Latent: 1049/1062 multi-epoch (inapplicable); 1084 single-visit claimed-new min pop_sky sep 2.32 arcsec (>1 arcsec screen) + DR4 coincidence <0.05 arcsec.
- Skydex: match.py index 732db32d (2026-12-13), 10 arcsec, 115 queries (headline+TierB>=250).

## Failures / not checked
- SIMBAD per-object not queried (Skydex index + pm lists used).
- gaiadr4.all_source_astrometry boxes not queried (inherited cached-cone limit).
- Bow-shock not measured (stated open question); radial velocities absent — heliocentric vtan only, class (WD/subdwarf) unmeasured, Lutz-Kelker bias at S/N 5-15 noted in entry.
- Process faults fixed before any candidate was used: A0 sigma_v unit bug (first error column discarded, rerun), traceback offset wrap (now spherical separations), 1084 sample 'nn' column absence.
Scripts: code/muse_hvsdr4/01..05 + photlib (copied from gaia4pm, own CHAIN_DIR) + run_all.sh. Tables: work/muse_hvsdr4/tables/.
