# Gaia DR4 wide comovers without a DR3 parallax — pipeline

Search for faint wide companions of nearby stars whose astrometry is new in Gaia DR4 (no Gaia DR3 parallax:
DR3 counterpart missing or 2-parameter). Used by the finding `gaia-dr4-hd34239-b`. The search also recovered the
companion of LSPM J1007+5617 (Gaia DR4 1045107934168312192), which Richard Atkinson reported independently in
`gaia-dr4-wide-ultracool-companions`, so it is not claimed here. Cuts are in `THRESHOLDS.txt`, written before any candidate list existed; the five
later amendments carry timestamps and say what had been seen when each was made.

Run order (all queries go to public archives; working directory = an empty scratch folder):

| step | script | what it does |
|---|---|---|
| 1 | `01_scan.py prim` / `01_scan.py pool` | Gaia DR4 TAP scan by source_id HEALPix ranges (level 3, split down to level 8 on timeouts). `pool` = DR4 sources with parallax ≥ 5 mas, parallax/error ≥ 3 and no DR3 probable-match counterpart with a parallax; `prim` = parallax > 10 mas, parallax/error > 10. Needs `pix_lat.csv` (per-pixel latitude and density, used only to choose start levels). |
| 2 | `02_match.py A 5`, `02_match.py B 5` | Pair tests a–d, sky masks, real vs 5 offset-control realisations. |
| 3 | `12_shortlist.py A 5`, `12_shortlist.py B 5` | Vetting subset, DR3 re-check and DR4 pair-table lookups (`08b_post_bulk.py`), shortlist; writes `funnel_<shell>.json`. |
| 4 | `06_simbad.py`, `09_wds.py` | SIMBAD (CfA TAP, along each object's motion track) and WDS (CfA VizieR) for the shortlist. |
| 5 | `05_chance.py`, `10_epochs.py`, `04_cutouts.py`, `11_assets.py`, `13_page_plot.py` | Per-candidate chance-alignment estimate, independent epochs (2MASS, Pan-STARRS1, VHS), images and the page plot. |

Result tables committed here: `funnel.json` (real vs control at each
step, both shells), `shortlist.csv` (all shortlisted pairs with their SIMBAD/WDS status and the vetting outcome),
`hd34239b_epochs.json` (independent positions for this finding) and `novelty.tsv` (literature-table matches for the
candidates and for the known companions used as controls).

Queries were run 2026-12-10 (EST) against the ESA Gaia archive (gaiadr4, gaiadr3), IRSA TAP (2MASS PSC,
CatWISE2020), MAST (Pan-STARRS1 DR2), the VSA TAP (VHS DR6), CDS hips2fits, SIMBAD and VizieR (CfA mirrors).
Produced with AI assistance (Claude Code).

Coverage: the companion-pool scan was stopped at 97.5% of the sky by area (local disk space); 15 HEALPix level-3
pixels in the Galactic plane and bulge were not scanned and 9 were partly scanned (`funnel.json` lists them). The
primary scan is complete. One level-8 cell (691636) timed out repeatedly.
