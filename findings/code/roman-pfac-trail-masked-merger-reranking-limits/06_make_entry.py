"""Build the scoped limits Skydex draft (no new clear merger) + montage cutout + tables.
usage: 06_make_entry.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image

ID = "roman-pfac-trail-masked-merger-reranking-limits"
OUT = "skydex/muse_mergers2/%s" % ID
os.makedirs(OUT, exist_ok=True)
M = pd.read_csv("work/muse_mergers2/classifications.csv")
ms = json.load(open("work/muse_mergers2/mask_stats.json"))
v1 = json.load(open("work/muse_mergers2/mask_stats_v1superseded.json"))

# montage: all 20 F158 stamps, 5x4
fig, axes = plt.subplots(4, 5, figsize=(15, 12))
for ax, r in zip(axes.flat, M.itertuples()):
    z = np.load("work/muse_mergers2/stamps/%s.npz" % r.code); arr = z["s_f158"]
    sg = 1.4826 * np.nanmedian(np.abs(arr - np.nanmedian(arr)))
    ax.imshow(arr, origin="lower", cmap="gray_r", vmin=-2 * sg, vmax=10 * sg, interpolation="nearest")
    ax.add_patch(plt.Circle((90, 90), 0.4 / 0.055, fill=False, color="tab:red", lw=0.9))
    ax.set_title("%s (new rank %d)" % (r.code, int(r.new_rank)), fontsize=10); ax.set_xticks([]); ax.set_yticks([])
fig.suptitle("muse_mergers2 A1 trail-masked top-20, PFAC 1084: F158 stamps (9.96 arcsec, N up E left); all 20 are bright-star trails/spikes", fontsize=12)
fig.tight_layout(); fig.savefig("work/muse_mergers2/montage.png", dpi=90); plt.close(fig)
im = Image.open("work/muse_mergers2/montage.png").convert("RGB"); im.thumbnail((1100, 1100))
im.save("%s/montage.webp" % OUT, "WEBP", quality=60)
sz = os.path.getsize("%s/montage.webp" % OUT); print("montage webp", sz); assert sz <= 150000, sz

tables = []
cols = ["code", "new_rank", "rank", "ra", "dec", "m158", "semimajor", "ellipticity", "segment_area",
        "nn_distance", "growth", "nrows", "nvis", "nvis158", "nvis106", "A", "S", "bright_sep",
        "bright_m", "class", "comment"]
tables.append("### classifications.csv (A1-masked top-20, all inspected; zooms for 02,06,07,10,11,16,19,20)\n" + M[cols].to_csv(index=False))
tables.append("### pixstats.csv\n" + pd.read_csv("work/muse_mergers2/pixstats.csv").to_csv(index=False))
tables.append("### mask_stats.json (A1 primary)\n" + json.dumps(ms, indent=1, default=str))
tables.append("### mask_stats_v1superseded.json (frozen v1 mask, superseded by amendment A1)\n" + json.dumps(v1, indent=1, default=str))
tables.append("### overlap_wave4.csv\n" + open("work/muse_mergers2/overlap_wave4.csv").read())
tables.append("### skydex_matches_top20.csv (match.py 10 arcsec, index commit in file)\n" + open("work/muse_mergers2/skydex_matches_top20.csv").read())
tables.append("### summary.txt\n" + open("work/muse_mergers2/summary.txt").read())
open("%s/tables.txt" % OUT, "w").write("\n".join(tables))
print("tables bytes", os.path.getsize("%s/tables.txt" % OUT))

short = "Trail-masked re-ranking of PFAC 1084: no new clear merger; masked top-20 still all trail artefacts"
assert len(short) <= 120, len(short)
entry = """---
id: roman-pfac-trail-masked-merger-reranking-limits
name: 'PFAC trail-masked merger re-ranking (1084): no new clear merger in the masked top-20, scoped limits'
short_description: '%s'
claim: 'Re-running the wave-4 merger morphology ranking (PR 741, roman-commissioning-merging-galaxy-candidates) on program 1084 (PFAC) with a bright-star trail/spike mask applied BEFORE ranking finds no new clear merger. The parent sample (217,586 F158 extended sources, AB 18-24, at least 3 rows over at least 2 visits) and the frozen wave-4 score are unchanged; sources are removed only if they lie in the core circle or spike corridor of a bright (AB<19, point-like) catalogue source. The amended mask (cores 20/12/8 arcsec by brightness tier; corridors transverse distance at most 2 arcsec to axes every 30 deg, to 180 arcsec for AB<15 and 120 arcsec for AB 15-17) masks 134,655 of 217,586 parent sources (61.9%%). All 20 of the new masked top-20 were inspected in L3 F158 and F106 stamps: 20 artefact_blend (bright-star trails/spikes), 0 clear_merger, 0 disturbed, 0 undisturbed - against 19 artefact, 1 undisturbed, 0 clear, 0 disturbed in the unmasked wave-4 top-20. Five of the masked top-20 are the same positions as wave-4 top-20 artefacts (mask misses); the other fifteen are the next trail segments down the same rank list (wave-4 ranks 28-53). The previously published clear control case MM-1084-19 (PR 741) is not in the new top-20 (its nearest new-top-20 separation is 286 arcsec) and is not re-claimed. A first frozen mask version that masked 99.8%% of the parent was superseded by a dated amendment before any pixel was inspected (see rules amendment A1 in the attached code).'
claim_type: null-result
status: candidate
kind: merger-reranking-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/%s/montage.webp
    label: 'All 20 stamps of the A1 trail-masked top-20 in PFAC 1084 (F158, 9.96 arcsec each, north up east left, red circle catalogue centroid radius 0.4 arcsec): every centre lies on a bright-star diffraction trail/spike or has no visible source'
    fov_arcsec: 9.96
    scale_label: 'Each panel 9.96 arcsec across (181 pixels at 0.055 arcsec)'
  figure: findings/assets/%s/montage.webp
  figure_caption: 'Trail-masked top-20 montage (F158). Numbering is the blind MM2-1084 code with the new masked rank; see attached tables for wave-4 ranks and the five exact overlaps with PR 741 top-20 positions.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1084 (PFAC)
- Parent entry PR 741: roman-commissioning-merging-galaxy-candidates
summary_rows:
- label: 'Parent sample (unchanged from wave 4)'
  value: '217,586 sources; bright AB<19 point-like mask catalogue 4,476 (268 AB<15, 1,238 AB 15-17, 2,970 AB 17-19)'
  dim: 'F158 consolidated sources, AB 18-24 extended/resolved, >=3 rows over >=2 visits; mask catalogue from identical cached catalogues'
- label: 'Mask coverage (amendment A1)'
  value: '134,655 of 217,586 masked (61.9%%: core 60,803, corridor-inclusive 131,055); 82,931 unmasked'
  dim: 'First frozen v1 geometry masked 99.8%% and was superseded by dated amendment A1 before pixel inspection; v1 stats in attached tables'
- label: 'Masked top-20 visual classes'
  value: '20 artefact_blend, 0 clear_merger, 0 disturbed, 0 undisturbed (20/20 inspected, F158+F106)'
  dim: 'Wave-4 unmasked 1084 top-20 was 19 artefact, 1 undisturbed, 0 clear, 0 disturbed; overlap 5/20 exact positions'
- label: 'New clear mergers beyond PR 741'
  value: '0'
  dim: 'MM-1084-19 (PR 741 control clear case) is not in the masked top-20 and is not re-claimed; no SIMBAD cone was needed because no new clear case exists'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Skydex index queried read-only via match.py.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084 (PFAC); wave-4 parent sample reused read-only
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'A1 trail mask removes 61.9%% of PFAC parents and 15/20 wave-4 artefacts, yet the masked top-20 is still 20/20 trails'
  plot:
    mode: line
    x_label: Ranking version (1 = wave-4 unmasked, 2 = A1 trail-masked)
    y_label: Artefact fraction of inspected top-20
    y_ref: 0.5
    series:
    - label: 'Artefact fraction'
      color: '#257de0'
      points:
      - [1, 0.95, 0.0]
      - [2, 1.0, 0.0]
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; 01_mask_rank.py builds the bright catalogue and the superseded v1 mask, 01b_mask_rank_a1.py applies amendment A1, 02_stamps.py renders stamps, 05_summary.py records classes, 06_make_entry.py builds this entry.'
  data_inputs: 'Public Roman bucket L3 sky-cell L4 catalogues (cached read-only) and L3 coadd images by anonymous range requests; wave-4 parent/top-20/control tables read-only; Skydex index via match.py (10 arcsec cones on all 20 masked positions, results attached)'
---

## What was searched

Program 1084 (PFAC deep field) only — the field where the wave-4 frozen catalogue ranker failed (PR 741: 19 of the top 20 were bright-star trail/spike artefacts, 0 clear). The parent sample is the identical wave-4 file (217,586 consolidated F158 sources: AB 18.0-24.0, median aper08 S/N at least 8, extended fraction above 0.5, resolved, PSF-flag clean, at least 3 rows over at least 2 visits). The ranking score is the identical wave-4 equal-weight percentile sum (ellipticity, log semimajor, log segment area, log aperture growth, inverse nearest-neighbour distance), reused as stored; no percentile was recomputed. The only change is the pre-ranking bright-star mask, frozen in a dated rules file before the new ranking was computed (work RULES.md, 2026-12-13), with one dated amendment (A1) recorded below.

## The mask, and amendment A1

The bright-star mask catalogue is consolidated from the same cached F158 catalogues: point-like sources (median is_extended at most 0.5) with AB<19, S/N at least 8, at least 3 rows over at least 2 visits — 4,476 sources (268 with AB<15, 1,238 AB 15-17, 2,970 AB 17-19) in the ~2 deg2 PFAC footprint, a median distance of only ~21 arcsec from a random parent source to its nearest such source.

The first frozen geometry (core circles 60/40/25 arcsec by tier, plus +/-10 deg wedges around axes every 30 deg out to 180/120/75 arcsec) was applied exactly as written and masked 217,097 of 217,586 parents (99.8%%), leaving 489 sources in bright-star-poor pockets (wave-4 ranks 4,730-46,497). No stamp of that list was viewed. Amendment A1 (dated, before any pixel inspection of the new sample) replaced the angular wedges with constant-width spike corridors: core circles 20/12/8 arcsec (AB<15 / 15-17 / 17-19), and a corridor mask where the transverse distance to the nearest axis line through the bright source (axes at PA 0, 30, 60, 90, 120, 150 deg modulo 180) is at most 2.0 arcsec, out to 180 arcsec (AB<15) or 120 arcsec (AB 15-17); AB 17-19 sources get only the 8 arcsec core. Parameters were calibrated only on the already-inspected wave-4 labelled positions and on parent coverage: AB<17 corridors at transverse at most 2 arcsec mask 14 of the 19 wave-4 top-20 artefacts; adding AB 17-19 corridors masked no additional wave-4 artefact while raising coverage from ~60%% to ~81%%. Under A1, 134,655 parents (61.9%%) are masked (core 60,803; corridor-inclusive 131,055), 82,931 remain, and 15 of the 20 wave-4 top-20 artefacts are masked. The superseded v1 inputs and outputs are kept and tabulated.

## Result: the masked top-20 is still all trails

The committed top-20 of the A1 masked ranking (wave-4 ranks 4, 9, 15, 21, 24, 28, 30, 31, 34, 35, 37, 38, 39, 40, 41, 42, 43, 45, 47, 53) was rendered in full (20/20 stamps; F158 up to 3 visit coadds, F106 where covering; amendment-A2 fallback as in wave 4) and inspected on blind sheets, with bright/faint zooms for the eight centred-knot cases. Every one is an artefact_blend: a diffraction trail or spike through the catalogue centre, a knot on such a trail, spikes radiating from a saturated star just outside the stamp, or (one case) no visible source at the centre. Counts: 20 artefact_blend, 0 clear_merger, 0 disturbed, 0 undisturbed — no improvement in artefact fraction over the unmasked wave-4 top-20 (19 artefact, 1 undisturbed). Five masked-top-20 positions are exact repeats of wave-4 top-20 artefacts (wave-4 ranks 4, 9, 15, 21, 24; the A1 corridors miss those five spikes); the other fifteen are simply the next trail segments down the same ranked list. In other words, at PFAC bright-star density a sky-frame corridor mask built from catalogue positions either masks most of the field (v1: 99.8%%) or leaves the same trail population in charge of the top of the rank list (A1: 61.9%% masked, top-20 still 20/20 trails). A mask that follows the actual per-visit spike directions (roll-dependent, as measured in the transients2 programme) would be needed to do better; that is beyond this catalogue-level rerun and is stated as the limit.

The wave-4 clear control case MM-1084-19 (RA 263.624168, Dec +73.132090, published in PR 741) is not masked by A1 and does not appear in the masked top-20 (nearest masked-top-20 separation 286 arcsec); it is not re-claimed here. No new clear or disturbed case exists to catalogue-check: SIMBAD cones were therefore not run for this rerun (recorded as not applicable, not as a pass). Skydex index cones (match.py, 10 arcsec, index commit fc25b1f) on all 20 masked positions return only incidental table rows: the five exact PR 741 overlaps, further rows of the PR 741 and tidal-stage-census tables at the same positions, one high-redshift-dropout table row 9.9 arcsec away, and two grism-candidate table rows 2-3 arcsec from one artefact position (attached).

## Controls and sanity checks

Mirrored-stamp asymmetry sanity: maximum change 3.6e-07 (pass, identical procedure to wave 4). Stamp visits: 16 targets from 3 F158 coadds, 1 from 2, 3 from 1 (all three single-visit cases are artefacts and no claim rests on them, so the latent-image test does not arise). Wave-4 calibration set under A1: 15/20 top-20 positions masked, including the single undisturbed wave-4 top-20 case; the 5 unmasked are exactly the five overlaps in the new top-20 above (per-position list in attached mask_stats.json), 7/10 controls masked, MM-1084-19 unmasked. No bulk-control sample was inspected in this rerun: the committed set is the masked top-20 only, and the wave-4 controls serve as the labelled calibration reference.

## What was not checked

- No per-visit (roll-dependent) spike modelling; corridors are sky-frame supersets, which is why the mask is blunt at this bright-star density.
- Programs 1049 and 1062 were not re-ranked (the documented ranker failure is 1084-specific; 1062 produced the two PR 741 clear cases unmasked).
- No SIMBAD/VizieR cones (no new clear case; stated, not passed), no redshifts, no colours-based distances. A merger below the masked top-20 cut, or masked out because it lies near a bright star, is not excluded by this entry.
- The v1 masked list (489 unmasked pockets) was not pixel-inspected; it is reported only as the superseded-mask diagnostic. Its top-20 catalogue positions are in the attached v1 files.

## Reproduce

Attached: frozen rules with amendment A1, bright-catalogue builder, v1 and A1 mask/ranking scripts, stamp renderer (range-request L3 coadds, nothing retained), zoom and summary scripts (visual classes recorded from the blind sheets), this entry generator, and tables (all 20 classifications with pixel statistics and nearest-bright-star distances, both mask versions with per-source coverage counts, wave-4 overlap, Skydex cones). run_all.sh lists the commands in order.
""" % (short, ID, ID)
open("%s/%s.md" % (OUT, ID), "w").write(entry)
print("entry bytes", len(entry), "short_desc len", len(short))
print("written", OUT)
