# Pipeline

Search for long dimming events among open-cluster members in ZTF DR24. Run on 2026-12-09. Python 3 with numpy, pandas, astropy, pyarrow, fsspec, aiohttp, requests, matplotlib. The scripts expect to be run from a working directory that has `scripts/` (these files), `data/`, `queue_snad/`, `out_snad/`, `out_parquet/`, `vet/` and `products/` next to each other.

## Sample (fixed before any light curve was read)

Hunt & Reffert (2023), VizieR `J/A+A/673/A114`, tables `clusters` and `members`.

- Cluster: `Type == "o"`, `7.477 <= logAge50 <= 8.477` (30-300 Myr), `CST >= 5`.
- Member: `Prob >= 0.7`, `13 <= Gmag <= 18`, `DE_ICRS > -28`.
- Result: 112,985 members of 1,882 clusters (`sample_clusters.csv` one level up lists the clusters and the number selected in each).

The CDS VizieR service was down on the day. The clusters table came from the China-VO mirror and the members table from the CfA mirror, both with `asu-tsv` and the constraints above.

## Detection rule (`dipsearch.py`)

Clean epoch: `catflags == 0`. Nightly point: median of the clean epochs of one object ID on one night. Baseline: median of the nightly points. Scatter: 1.4826 × MAD. A night is dim if it is fainter than baseline by at least max(0.30 mag, 4 × scatter). An event is a run of ≥ 3 consecutive dim r nights (gaps ≤ 40 d) spanning ≥ 10 d, in which g has ≥ 2 nights and ≥ 66% of them are dim. Light curves need ≥ 30 r nights and ≥ 15 g nights. The brightening control is the same rule on the mirrored light curve.

Pre-filter, from the archive's per-object statistics (a necessary condition for an event): `maxmag − medianmag >= max(0.30, 3 × 1.4826 × medianabsdev)` in both the g and the r object of one field. Members that fail it are counted as searched with no event.

## Order

| Script | Purpose |
|---|---|
| `01_select_sample.py` | Apply the selection above |
| `02_ztf_objects_xmatch.py` | 1.5″ match to IRSA `ztf_objects_dr24` (TAP upload) |
| `03_build_targets.py` | Pre-filter; list of g+r object pairs to fetch |
| `04b_snad_search.py` | Batch job: fetch light curves by object ID (SNAD DR24 mirror) and run `dipsearch` |
| `04_api_search.py` | Same through the IRSA light-curve API (used first; abandoned when the service began timing out) |
| `05_collect.py` | Flatten results |
| `07_parquet_quadrants.py` | Field-star control and injection test on whole IRSA bulk light-curve files |
| `10_summarize.py` | Every count quoted (`search_summary.json`) |
| `08_vet.py`, `vet_all.py` | Per-candidate: all ZTF objects at the position, neighbours on the same CCD quadrant, Gaia within 5″ |
| `11_cutouts.py` | ZTF science-image cutouts and aperture sums |
| `12_neowise.py` | NEOWISE single exposures per visit |
| `14_candidate_products.py` | Nightly tables and measured event span |
| `09_novelty.py`, `13_gaia_dr4_vari.py`, `15_dr4_baserate.py`, `17_novelty_log.py` | Prior-report lookups with positive controls |
| `resolve_controls.py` | Positions of the known objects used for the blind-recovery test |
| `16_build_package.py` | Assemble these tables |
| `build_finding.py`, `build_notes.py` | Write the finding file and the staging notes from the tables, so that numbers are read from files and not typed |
| `06_nonmember_sample.py` | Abandoned route to a comparison sample through the Gaia archive (upload joins were truncated); kept for the record, not used |

`tzanidakis2025_partial.csv` holds the 29 of 81 rows of the Tzanidakis et al. (2025, arXiv:2508.03964) dipper table that could be read from the paper's HTML; `johantgen2025_asassn.csv` holds the 31 objects of JoHantgen et al. (2025, arXiv:2507.19594).
