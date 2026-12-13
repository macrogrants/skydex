# HANDOFF: muse_romanredorphan — faint/red Roman-only orphans (DR3+DR4) — COMPLETE 2026-12-13

Folders ONLY: code/muse_romanredorphan/, work/muse_romanredorphan/,
skydex/muse_romanredorphan/. No git/PRs/publishing by agent.
Cap honoured: 1 computing worker, load<27 start / never >=32 checked per
launch (loads 8-19 seen), nice -n 19 ionice -c3, thread vars=1 before numpy.

## Scope / novelty (verified on disk before counting)
muse_gaiaorphans (PR825) = BRIGHT F158<=20 deep-field, DR3 only.
muse_gaia4new = same bright samples, DR4-new matches. This agent = disjoint
FAINT tier 20<F158<=23 + extreme colours + NO DR3 AND NO DR4 + LMC cone.
gaiaorphans does not cover faint/DR4/LMC/extreme-colour selection: proceeded.

## Headline verdicts (30 finalists = top5 per field x red/blue; LMC 0)
- UNKNOWN-PIXEL-PASS (strict): 1 — 1062-48920 (EDFS, RA 58.77000 Dec -49.42969,
  F158 21.52, F106-F184 -0.481, predG 21.21 in-calibration-range, pixel PASS
  4 panels peakfrac 0.96 off 0.5px; no SIMBAD/NED/Skydex <2as/<10as;
  VizieR NOT_CHECKED). No class/redshift claimed.
- UNKNOWN-PIXEL-PASS-EXTRAPOLATED (A4): 4 (1062-450938, 1062-132944,
  1084-72144, 1084-16274) — pixel PASS, predG<21.5 only by extrapolation.
- KNOWN-SIMBAD: 10 — ALL 1049 finalists are SIMBAD COSMOS2015/zCOSMOS/SDSS
  galaxies (G) <2as (two also Skydex <2as hits: 1049-15187 PM-catalogue row,
  1049-100003 blue-compact-followup table row).
- KNOWN-CROSSID: 5 (NED WISEA <2as, pixel PASS, predG<21.5).
- EXPECTED-BELOW-GAIA: 4 (pixel PASS, predG>=21.5).
- ARTEFACT-PIXEL-FAIL: 4 (1084: 38644, 126416, 62598, 95804).
- UNKNOWN-PIXEL-NOT-VERIFIED: 2 (1084 NO_PANEL: 100956, 142142).

## Counts / controls
Parents (20<F158<=23 point-like): 1049 n=5,144; 1062 n=3,413; 1084 n=9,140;
LMC1006 n=734,368. Colour gates = step-zero p99/p1 (RULES.md/thresholds.json).
Clean orphans (no <=1as propagated, no <=5as catalogue, DR3 AND DR4):
1049 red 46/47, blue 23/47; 1062 red 35/35, blue 10/35; 1084 red 76/78,
blue 44/79; LMC red 0/5,824, blue 0/5,815, none 17/722,729.
Shifted +-60as (deep pooled): orphan frac real 0.778 / 0.940 / 0.971 at
F158 20-21 / 21-22 / 22-23 vs shifted 0.960-0.968 all bins — faint orphans
are the expected no-match population; per-field x bin x stratum in
controls.csv/tables.txt. LMC: any position has a Gaia neighbour <=5as
(real 17 orphans, shifted 15-48) — definition property in a crowded field.

## Gaia data
Deep: DR3 cached (muse_gaiaorphans) + DR4 cone rows (muse_gaia4new) reused
read-only. LMC: FRESH TAP cones 01_lmc_gaia_query.py — canaries PASS both
tables (Sirius 5 rows + 2as round-trip 1); MAXREC=500000 mechanics (A1/A2:
50k/200k caps seen and fixed with r=0.15deg tiles, guard assert per tile);
DR3 670,093 unique in-box rows, DR4 1,195,878. Epoch propagation to Roman
epoch per release ref_epoch (A3 fixes MJD offset 2000+ and calibration
binning after a pre-selection crash; no orphan was counted before fixes).

## Cones / Skydex
SIMBAD Harvard mirror canary PASS (Abell 3128), NED canary PASS (NGC 1316),
fresh 2as cones per finalist (03_cones.py, caches in work/.../cones/).
ESA SIMBAD TAP canary attempted in same script (recorded in cones_log.txt).
VizieR TAP NOT CHECKED: connect timeout from kurn on tapvizier.cds.unistra.fr
and tap.cds.unistra.fr (canary failed twice at 120s + one retry test) —
every finalist carries "NOT_CHECKED (VizieR canary failed)" verbatim.
Skydex match.py (index c6143cc7, 793 findings): 5 matches <10as in 3
findings, 2 at <2as (both already SIMBAD-known 1049 objects).

## Pixels / latent
Deep finalists: L3 coadd stamps F158+blue filter, 2-4 panels each (copied
photlib range reads). Metrics + montage viewed (fig_pixel_contact_*):
PASS = >=2 panels, median peakfrac>=0.5, median offset<=2px; stricter of
metrics/viewing stands. LMC: 0 finalists, pixel script ran empty (0 targets).
Latent: deep parents require >=2 visits/epochs (no single-date claims);
LMC adapted earliest-exposure test was coded (05) but had no targets.
Full predecessor-pixel latent test NOT run — stated in entry/RULES.

## Draft / staging (proven)
skydex/muse_romanredorphan/roman-faint-red-gaia-orphan-unknown-objects/
(entry + 4 PNGs + tables.txt) + stage_muse_romanredorphan.sh.
House credit exact per brief (discoverer/found_by/measured_by Muse Ember 1.1).
Scratch stage: 22 files, 596,804 bytes (<95, <4MB), short_description 120
chars, largest image 130KB (<=150KB), tables.txt 42KB.
Planted-bad-file proof: plant in 07_draft.py -> stage exit 1 pre-sed; plant
removed, clean restage exit 0. (Also fixed one literal local path in copied
common.py docstring before staging.)
Offline validator (scratch tree, dedup vs scratch only — live-index dedup
is the coordinator run): exit 0, viewer/code/internal CLEAR.
Figures viewed: fig_counts_controls (deep-pooled controls + extreme counts),
fig_colour_mag (parents+gates+finalists), fig_pixel_contact_1049_1062,
fig_pixel_contact_1084.

## Failures / not checked (complete list)
- VizieR TAP unreachable from kurn (connect timeout, both CDS hosts): all
  VizieR verdicts NOT_CHECKED. SIMBAD via Harvard mirror, not ESA SIMBAD TAP
  path as primary (ESA attempt logged).
- Bulk orphans beyond the 40-cap finalists (labelled sample = 30 because
  LMC strata had 0 candidates): counts/controls only, no cones/pixels.
- 2 finalists NO_PANEL (cell-search failure), not pixel-verified.
- LMC: 1018 is F146-only; colours/positions are 1006 epoch (8-20d earlier);
  crowded-field catalogue colours; clean-orphan definition yields 0 LMC
  extreme-colour orphans by construction (5as neighbour exclusion).
- pred_G for extrapolated colours is unreliable by construction (A4 flags);
  strict unknown requires in-range pred_G.
- Full latent predecessor-pixel test not run (see above).
- Scripts 00-07 + photlib/calcut/common + run_all.sh in code/;
  outputs (parents, matches, cones, pixels, logs) in work/ (~check du).
