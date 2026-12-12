# Gaia DR4 wide comovers without a DR3 parallax, primaries at 100–200 pc — pipeline (D15)

Extends the search behind `gaia-dr4-hd34239-b` (primaries within 100 pc) to a new distance shell: primaries with Gaia DR4
parallax 5–10 mas. Companions are faint DR4 sources with a DR4 parallax and no Gaia DR3 parallax (DR3 counterpart
missing or 2-parameter). Cuts are in `THRESHOLDS.txt`, written before any candidate list existed. Its two later
amendments carry timestamps and say what had been seen when each was made: (1) sky coverage, made before the
match; (2) a staging-scope rule, made post hoc.

Run order (public archives only; working directory = an empty scratch folder):

| step | script | what it does |
|---|---|---|
| 1 | `01_scan.py prim` / `01_scan.py pool sparse` | Gaia DR4 TAP scan by source_id HEALPix ranges (level 3, split to level 8 on timeouts; `pix_lat.csv` only sets start levels). `prim` = 5 < parallax ≤ 10 mas, parallax/error > 10, `unreliable_astrometry` not true; `pool` = 3.5 ≤ parallax ≤ 14 mas, parallax/error ≥ 3, no DR3 probable-match counterpart with a parallax. |
| 2 | `coverage.py chunks cov_final.json` | Which level-3 pixels each scan covered (the match uses only pixels fully covered by both). |
| 3 | `02_match.py C 5` | Pair tests a–d, sky masks, coverage mask, real vs 5 offset-control realisations. |
| 4 | `12_shortlist.py C 5` | Q subset, DR3 re-check and DR4 pair tables (`08b_post_bulk.py`), shortlist; funnel. |
| 5 | `vet_gaia.py`, `epochs.py`, `04_cutouts.py`, `05_chance.py`, `novelty.py` | Primary-system check (30″ DR4 cone, brightest co-distant star = host, NSS tables), independent epochs and photometry (2MASS, CatWISE2020, PS1 DR2, SkyMapper), images, chance alignment, novelty lookups with positive controls. |
| controls | `pc_elbadry.py`, `pc_ucs.py` | Positive controls: El-Badry et al. (2021) WD+MS pairs at 100–200 pc through the pair tests; UltracoolSheet companions at 95–210 pc. |

Result tables: `funnel.json` holds coverage, real vs control at each step, the in-scope class counts and the
positive controls. `vetting_outcomes.csv` gives the outcome for each of the 44 in-scope shortlisted pair rows.
`wd_epochs.json` is the independent-epoch table for this finding, and `novelty.json` the lookups with their
controls.

Search summary (2026-12-11 EST). Coverage was 486 of 768 HEALPix level-3 pixels (63%), because the dense
Galactic-plane pixels could not be fetched under the archive's 60 s query limit at 4 parallel queries. This left
1,061,993 primaries and 917,503 pool sources.

| step | real | control (mean per realisation) |
|---|---|---|
| all four pair tests | 2,983 | 290.4 |
| companion T1 | 434 | 1.2 |
| Q subset | 1,579 | 15.6 |
| + DR3 re-check passed | 985 | 3.6 |
| + not in DR4 pair tables | 324 | 3.2 |
| shortlist | 297 | 1.4 |
| shortlist, white-dwarf class | 31 | 0.0 |
| shortlist, ultracool class (incl. UCD?) | 12 | 0.8 |

Queries went to the ESA Gaia archive (gaiadr4, gaiadr3), IRSA TAP (2MASS PSC, CatWISE2020), MAST (Pan-STARRS1
DR2), the SkyMapper TAP, CDS hips2fits, and the CfA mirrors of SIMBAD and VizieR. The User-Agent was
"skydex-client". The pipeline is adapted from the D14 scripts in `findings/code/gaia-dr4-hd34239-b/`. Produced with
AI assistance (Claude Code).
