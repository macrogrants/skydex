# HANDOFF — muse_lmcebls

Updated: 2026-12-14 (COMPLETE on kurn; draft ready for coordinator review).

- Agent: muse_lmcebls (Muse Ember 1.1), 1 worker, load gate <40 / wait >=40 /
  never >=48 (run_all.sh rechecks before every launch; loads at starts
  13-18). Runs on kurn only (the kurn project root there); no Mac compute
  (Mac used for editing/viewing synced files and figures only).
- Folders: code/muse_lmcebls/, work/muse_lmcebls/, skydex/muse_lmcebls/.
  No git/PRs. Sibling caches read-only (lmcvar s1 detrended date-B r.npy,
  work/lmc/lc aperture matrices, lmcvar colours, p1006 key list).
- RULES.md frozen 2026-12-14 BEFORE any two-eclipse statistic/survivor.
  Amendments: (1) dedup correction — muse_lmcebsat/PLAN_BACKGROUND/
  progress-muse DO exist on kurn (absent from Mac sync); lmcebsat PR1346 =
  known-OGLE-EB two-epoch measurement, distinct; overlap flagged per
  candidate vs its matched OGLE-ECL table (exact det,sid or <=2arcsec);
  no muse_lmcvarnative folder exists (NOT CHECKED). (2) injection count
  arithmetic correction 18->36 cells / 1,800->3,600 (after run, gates
  unchanged). Mechanics fixes after first 06 run: f-string len() bug,
  absolute-path sanitisation of tables.txt, figure DPI/size reductions.
  No frozen gate was loosened at any point.
- Distinctness: TWO-eclipse template (primary+secondary at phase 0.5,
  separate depths, secondary gate E2) on LMC 1018 date B + 1006
  colours/F146 diagnostic — distinct from single-box ebls series
  (PR1405 = muse_1043ebls method) and lmcvar sine/dip. Overlap flagged per
  candidate vs lmcvar EA/EW/eclipse_events, lmc bycatch, lmcebsat OGLE-ECL.

## Result (2026-12-14, kurn run_all.log)
- Searched 1,462,535 (lmcvar searched date-B, 18 det x 648 exp, 0.884 d).
  SR2>=20 exact: 40,343. E1: 591. E1+E2+E3+E6: 365. +E4 split: 340.
  Epass (+E5 aperture): 298.
- F1 scrambles: 100 run (cap), 100 pass (all p_emp=1/201=0.004975);
  198 Epass rows NOT-FAP-CHECKED-CAP.
- Global control (2,016 scrambled searched): SR2>=20 42, E1 1, E1236 1,
  Epreaper 1, Epass 0. S1 (rate): real 2.04e-4 > control 0 = True.
- Pixel cap 8 (all Epass+F1 top by dchi2; all viewed by agent):
  7 FAIL (ref-frame catalogue neighbour 3.1-8.2 px in every case;
  wfi13 75201 also centroid 1.64 px), 1 PASS (wfi09:79629, ratio 1.30,
  centroids <0.3 px, neighbour 11.5 px, no artefact through centre;
  weak single-stamp detection noted). Latent check: no bright
  predecessor (AB<17.5) at the stamp pixel in the preceding two
  exposures for any stamp (stated per stamp in tables.txt).
  Verdict for 79629 = NOT-CHECKED-GAIA (see below), so UNKNOWN = 0.
- UNKNOWN table: EMPTY (0 rows). No EB claim beyond the gates anywhere.
- Positive control / overlap: all 8 vetted objects are lmcvar EA/EW
  catalogue variables at sep 0.00 arcsec (template periods agree with
  lmcvar P_h/24 within the alias family, e.g. 47707 P_best 0.4321 d vs
  RLMCV EA 10.472 h); top-20 diag set: 19 lmcvar EA/EW overlaps, 1 also
  OVERLAP-OGLE-ECL-LMCEBSAT (wfi08:40254 = OGLE-LMC-ECL-48609,
  P=0.439 d, exact det,sid). Full flags in overlaps.csv/tables.txt.
- Injections (catalogue level, PSF+aperture planted): 3,600 (100 quiet
  hosts x 36 cells), gates+alias recovered 1,772/3,600. By D1: 0.15 mag
  0/1,200; 0.30 mag 784/1,200; 0.60 mag 988/1,200. Zero cells include
  all D1=0.15 cells, q=0.05 at P=0.06 (ratio 0.3), and D1>=0.30 at
  P=0.35/q=0.12/ratio 0.3 (recovered window swaps depth into D2:
  D1_rec~0.14, D2_rec~0.46 — measured, stated in tables). D1=0.60,
  D2/D1=0.7: 100% in all 6 (P,q) cells. Full table in efficiency.csv.
  Pixel-level injection NOT claimed.
- 1006 diagnostic (20 Epass finalists): colours measured for all 20;
  F146 epoch test: CONFIRMS 2, CONTRADICTS 1, INCONCLUSIVE 17
  (mostly <8 matched epochs; n=1 in-eclipse points in the CONFIRMS
  cases — weak, stated). Date-A diagnostic: ok 7, matched-not-searched
  2, NO-MATCH 11. Both diagnostics only, never gates (stated).

## Known-object checks (per vetted finalist, canary-first)
- Gaia DR4: NOT CHECKED for all 8 (canary failed): ESA TAP returned
  "Gaia ESA Archive — Temporarily unavailable" HTML and the AIP fallback
  its landing page, on 2026-12-14 (retried manually with GET/POST curl,
  same). Recorded honestly, never as no-match. known_queries.log has
  the dated canary failure.
- SIMBAD: canary Vega OK (Harvard mirror); 8/8 cones queried, 0 objects
  within 2 arcsec with a variable type; all 30-arcsec hits verbatim in
  tables.txt (nearest EB* hits 10.9-24 arcsec, none within 2 arcsec).
- Skydex: match.py cones (10 arcsec) run for all 8 vetted objects;
  output verbatim in skydex_checks.txt/tables.txt.

## Draft / staging / validator
- Draft: skydex/muse_lmcebls/roman-lmc-two-eclipse-template-search/
  (md + fig_funnel/fig_sr_period/fig_folded/fig_planted PNGs +
  fig_pixel_contact.jpg + tables.txt). All figures viewed by the agent
  (folded curves show broad EW-like minima at the template windows;
  pixel stamps: targets faint, neighbours dominate 7/8).
  claim_type null-result (UNKNOWN=0). House credit EXACTLY as briefed.
  short_description 102 chars. claim:/reproduce:/images complete.
- Stage: skydex/muse_lmcebls/stage_muse_lmcebls.sh. Clean run rc=0:
  20 files, 832,405 bytes (<=95 files, <4 MB, all images <=150 KB,
  all files <=500 KB). Planted proof: bad-path line appended to
  source tables.txt -> stage rc=1 (only planted line matched);
  restored -> rc=0. Scratch in work/muse_lmcebls/stage_test/ (+stage_bad/).
- Offline validator rc=0, all CLEAR (internal dedup trivial in scratch
  — 0 existing findings; coordinator runs the live validator).
  Log/summary in stage_test/validator.log.
- NOTE (wave-12 publishing rule in PLAN_BACKGROUND.md): this is a
  limits/null-result draft (UNKNOWN=0) — coordinator decision whether
  to publish or keep local; agent opens no PR.

## Failures / not checked (stated in entry too)
Gaia DR4 NOT CHECKED (archive unavailable, above). Row-level dedup vs
any LMC varnative list NOT CHECKED (no such folder on kurn). Periods
outside (0.040,0.450) d, q outside {0.05,0.10,0.15}, eccentric secondaries
off phase 0.5: outside frozen sensitivity. Headline is date B alone
(0.884 d, >=2 cycles of each eclipse required). Latent predecessors
outside the 1018 lc cache not checked. No spectroscopy.

## To resume / reproduce
sh code/muse_lmcebls/run_all.sh on kurn (gated, 1 worker):
00 audit -> 01 BLS -> 02 scramble/aperture/control -> 03 inject ->
04 pixel -> 05 known -> 05b diag -> view figs + pixel_verdicts.csv ->
06 figs/entry. Inputs: sibling lmcvar/lmc caches (read-only; their
scripts are the rebuild path), public L2/L4/TAP products.
