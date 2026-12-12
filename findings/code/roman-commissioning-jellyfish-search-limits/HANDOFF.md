# HANDOFF: muse_jellyfish (ram-pressure / jellyfish galaxies in known clusters)

Status: COMPLETE 2026-12-12. No clear jellyfish candidate. Scoped limits
draft staged and offline-validated; NOT published (coordinator decides).

## Rules
work/muse_jellyfish/RULES.md frozen 2026-12-12 11:35 UTC before any member
pixel morphology, amendments A1 (mirror/injection clarification), A2
(companion definition, catalogue-density rationale), A3 (injection targets
in measured field), A4 (centre-validity guard after debugging one 1062
passer stamp). Clusters: 19 (Abell 3128 primary, centre ACT-CL
J0330.9-5228 52.7347,-52.4720 via SIMBAD Harvard TAP control cone;
14 COSMOS 1049 + 1x1062 + 3x1084 distinct wave-1 matched names).

## Numbers
- Members (m158 19-23, radius cuts): 25,504 candidates; 16,540 measured
  (centre-valid stamps in chosen per-cell F158 visit). Field controls
  measured in member cells: 2,082.
- Statistic passers (frozen): members 800 away vs 818 rotated (mirror =
  rotated by construction); field 67 passers. Per prog/cluster in
  results/summary_counts.txt.
- Pixel inspection of ALL 867 passers (F158 sheets + centred/offset triage
  sheets, figs/inspect/): artefact 680, tidal 133, undisturbed 54,
  clear 0. Top-12 centred undisturbed members rechecked at large scale
  (05_recheck.py): 5 -> tidal, 1 -> artefact, 0 -> clear.
- Injections (15% flux exp. tails into field stamps): 3/121 pass (2.5%);
  median injected wedge frac ~0.04 < frozen 0.08 cut => only strong
  (~30% total flux) tails recoverable. Efficiency-corrected 95% limit
  ~0.7% of measured members for the injected tail form (in entry).
- SIMBAD (Harvard TAP, control cone 300 rows): shortlist-12 nearest
  galaxy-like objects are ordinary catalogue galaxies (AMA2011/WINGS/
  COSMOS2015 etc.), none a known jellyfish. Skydex index aa978173:
  shortlist matches only table rows in other entries.

## Draft
skydex/muse_jellyfish/roman-commissioning-jellyfish-search-limits/ +
stage_muse_jellyfish.sh. Scratch dry-run: 21 files, 280,383 bytes,
short_description 119 chars, images 83/76 KB. Planted-bad-file proof PASS
after fixing grep-before-sed order in the stage script (sed-first order
in the copied wave-1 pattern sanitised the planted path before the grep;
flagged for coordinator). Offline validator exit 0 (MATCH_FOUND advisory
= shared program identifiers only). Generator:
code/muse_jellyfish/06_make_entry.py. run_all.sh lists the pipeline.

## Failed / not checked
- Centre-validity losses are large (chosen-visit footprints): ~35% of
  member candidates unmeasured (6,753 centre-fail + coverage). Per-galaxy
  visit selection would recover some; not done.
- Mirrored pixel panels and second-filter cutouts: prepared in RULES for
  clear candidates only; none arose (sector-level mirror statistic run).
- Latent predecessor-exposure test: not applicable (L3 coadds, no
  single-visit claim); bright-star proximity handled via artefact class.
- SIMBAD cones only for shortlist-12, not all 867 passers. NED not queried.
- Offset-subset (peak>2") tidal/artefact split is visual at 40/sheet
  resolution; both classes are non-clear so the candidate conclusion does
  not depend on that split.

## Key files
work/muse_jellyfish/RULES.md, results/{clusters_frozen,samples_withcell,
measure_all,summary_counts,passers_rendered_all,classifications,
evidence_passers,recheck_shortlist,simbad_shortlist,skydex_shortlist}.csv,
figs/inspect/ (sheets, thumbs, recheck panels), batch1-7.csv.
code/muse_jellyfish/: 01,01b,02,03_summary,03_render,03b,04,05,06_checks,
06_make_entry, l3io.py (copied), run_all.sh.
