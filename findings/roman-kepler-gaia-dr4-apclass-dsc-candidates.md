---
id: roman-kepler-gaia-dr4-apclass-dsc-candidates
name: 'Gaia DR4 ap_class/DSC classifications in the Kepler tile x Roman (program 1087)'
short_description: 'Gaia DR4 ap_class/DSC x Roman Kepler 1087: 0 classified-but-uncatalogued associations pass frozen gates'
claim: 'Frozen rules were dated 2026-12-14T14:39Z before any ap_class tier count by this search. Own by-id TAP fetch (endpoint esa; identical-row mirror gate NA-ESA) of gaiadr4.ap_class (primary), gaiadr4.qso_candidates and gaiadr4.galaxy_candidates (cross-checks) for the 28698 unique Gaia DR4 sources matched within 1arcsec (propagated) to the frozen bright Roman program-1087 sample (F146 at most 20, at least 3 detections; read-only muse_kepgaia4new match, disclosed). Frozen HIGH tiers: HIGH-QSO 7, HIGH-GALAXY 0. After PM-XGAL, foreground, RUWE, Roman nearest-neighbour, prior-selection dedupe, L2 pixel vetting (cap 15 per family) and fresh SIMBAD/NED/Skydex disposition, 0 classified-but-uncatalogued associations remain. These are DR4 DSC-classified associations with a pixel-verified Roman counterpart, not confirmed quasars or galaxies and not new AGN: no class claim is made beyond the DR4 DSC tier labels and the frozen gates. Shifted (+/-60arcsec) controls: headline-gate mean 0.00 (0-0) per shift against 7 real (pre-dedupe). Rows checked clean only in one of SIMBAD/NED are labelled NOT CHECKED for the other service and never enter the headline table.'
claim_type: candidate
status: candidate
kind: kepler-gaia-dr4-apclass-dsc-classifications
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-kepler-gaia-dr4-apclass-dsc-candidates/fig_sky.png
    label: 'Sky map of ap_class HIGH tiers and headline rows over the Kepler tile matched sample'
  - src: findings/assets/roman-kepler-gaia-dr4-apclass-dsc-candidates/fig_pm.png
    label: 'Proper-motion plane coloured by PM tier at the zero-motion reference; HIGH rows marked'
  - src: findings/assets/roman-kepler-gaia-dr4-apclass-dsc-candidates/fig_tiers.png
    label: 'HIGH-tier counts per Roman nn stratum (shifted means in tables)'
  - src: findings/assets/roman-kepler-gaia-dr4-apclass-dsc-candidates/pixel_contact.png
    label: 'Pixel contact sheet of vetted finalist L2 F146 stamps (red cross at catalogue position)'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-kepler-gaia-dr4-apclass-dsc-candidates/fig_tiers.png
  figure_caption: 'HIGH-tier counts per Roman nn stratum; see tables for per-stratum denominators and shifted-control means.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1087 (Kepler tile)
- Gaia DR4 gaiadr4.ap_class (primary), gaiadr4.qso_candidates, gaiadr4.galaxy_candidates by-id for matched sources
summary_rows:
- label: 'Cone inventory (matched bright sample)'
  value: 'unique matched Gaia sources 28698; ap_class present 28027'
  dim: 'HIGH-QSO 7, HIGH-GALAXY 0; DQ90 7, GAL90 0 (cross-check tiers only).'
- label: 'Headline-family pool (pre-disposition)'
  value: 'H1-H6 gate 7; after prior-selection dedupe and Skydex 1'
  dim: 'Pixel cap 15 per family; fresh SIMBAD/NED cones only for pixel-PASS rows; UNKNOWN requires both services checked clean.'
- label: 'UNKNOWN-OBJECTS headline'
  value: '0 classified-but-uncatalogued associations pass all frozen gates'
  dim: 'Shifted (+/-60arcsec) headline-gate mean per shift: 0.00 (0-0). Planted recovery 20/20 at 0.15arcsec.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087; Gaia DR4 via ESA TAP with AIP partner async mirror fallback logged per run. Parent bright sample and DR4 match are read-only muse_kepgaia4new products; SIMBAD and NED were queried read-only with must-return canaries.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: 'Roman Space Telescope WFI commissioning data, program 1087; Gaia DR4'
  release: 'First public commissioning release (bucket listing of 2026-12-09); Gaia DR4 released 2026-12-02'
reproduce:
  command: 'sh findings/code/roman-kepler-gaia-dr4-apclass-dsc-candidates/run_all.sh'
  files:
  - path: findings/code/roman-kepler-gaia-dr4-apclass-dsc-candidates/tables.txt
    label: 'Concatenated result tables (audit, TAP log summary, tier/PM funnels, strata, shifted controls, planted test, dedupe, pixel verdicts, cone disposition, verdicts, UNKNOWN-OBJECTS table)'
  - path: findings/code/roman-kepler-gaia-dr4-apclass-dsc-candidates/query_caches.txt
    label: 'Manifest of cached TAP/SIMBAD/NED query texts and logs in the work raw and cones folders (rebuilt by the scripts)'
  - path: findings/code/roman-kepler-gaia-dr4-apclass-dsc-candidates/run_all.sh
    label: 'Full chain in order (1 worker, load gates per dated rules)'
  - path: findings/code/roman-kepler-gaia-dr4-apclass-dsc-candidates/RULES.md
    label: 'Dated frozen rules; amendments recorded there'
  - path: findings/code/roman-kepler-gaia-dr4-apclass-dsc-candidates/common.py
    label: 'Shared helpers (thread limits, paths, arcsec unit sanity)'
  - path: findings/code/roman-kepler-gaia-dr4-apclass-dsc-candidates/taplib.py
    label: 'ESA TAP sync with one-way switch to the AIP partner async mirror (eclipticxp precedent)'
  - path: findings/code/roman-kepler-gaia-dr4-apclass-dsc-candidates/00_audit.py
    label: 'Step-zero aggregates on read-only sibling caches; arcsec unit sanity'
  - path: findings/code/roman-kepler-gaia-dr4-apclass-dsc-candidates/01_tap.py
    label: 'TAP_SCHEMA inventory, 3C273/Barnard canaries, identical-row mirror gate, by-id DSC fetch, cached'
  - path: findings/code/roman-kepler-gaia-dr4-apclass-dsc-candidates/02_match.py
    label: 'DSC tiers, PM/parallax gates, shifted controls, planted test, radial nn strata'
  - path: findings/code/roman-kepler-gaia-dr4-apclass-dsc-candidates/03_dedupe.py
    label: 'Prior-selection dedupe lists and Skydex 5arcsec gate on the H1-H6 pool'
  - path: findings/code/roman-kepler-gaia-dr4-apclass-dsc-candidates/04_pixel.py
    label: 'L2 F146 pixel vetting (growth, centroid, neighbour, wedge) for ranked finalists'
  - path: findings/code/roman-kepler-gaia-dr4-apclass-dsc-candidates/05_cones.py
    label: 'Fresh SIMBAD and NED cones with canaries and honesty labels; final verdicts'
  - path: findings/code/roman-kepler-gaia-dr4-apclass-dsc-candidates/06_figs_tables.py
    label: 'Figures (viewed) and tables/query-cache bundles'
  - path: findings/code/roman-kepler-gaia-dr4-apclass-dsc-candidates/07_entry.py
    label: 'This entry generator'
  - path: findings/assets/roman-kepler-gaia-dr4-apclass-dsc-candidates/fig_sky.png
    label: 'Sky map of ap_class HIGH tiers and headline rows over the Kepler tile matched sample'
  - path: findings/assets/roman-kepler-gaia-dr4-apclass-dsc-candidates/fig_pm.png
    label: 'Proper-motion plane coloured by PM tier at the zero-motion reference; HIGH rows marked'
  - path: findings/assets/roman-kepler-gaia-dr4-apclass-dsc-candidates/fig_tiers.png
    label: 'HIGH-tier counts per Roman nn stratum (shifted means in tables)'
  - path: findings/assets/roman-kepler-gaia-dr4-apclass-dsc-candidates/pixel_contact.png
    label: 'Pixel contact sheet of vetted finalist L2 F146 stamps (red cross at catalogue position)'
---
## Evidence

Frozen rules are dated 2026-12-14T14:39Z in the attached RULES.md, written after the novelty gate recorded there and before any ap_class tier count by this search: muse_gaiadr4kepqso is a qso_candidates-primary Kepler-tile search (its first run sent zero tile queries during the ESA outage and claimed no DSC counts; its rerun uses the same AIP mirror precedent); muse_kepxp4 fetched ap_class by id only as a supporting column for XP classes x the same bright sample, with no DSC tier census (its cache is used here only as the identical-row cross-check); muse_kepleragn is vari_agn-primary; muse_m13apclass (PR1371) and muse_bulgeapclass (PR1374) are the DSC tier precedents in the M13 and bulge footprints. Gaia retrieval: ESA TAP sync first, switching once per run to the AIP partner async mirror on failure (endpoint and identical-row gate outcome are in the tables); if both endpoints fail the frozen canaries after a spaced waiter, the search takes the NOT CHECKED path and no DSC count is reported. The Roman parent is the frozen bright program-1087 sample (F146 at most 20, at least 3 detections) with the read-only muse_kepgaia4new DR4 match (PM-propagated, within 1arcsec); DSC statements apply only to that bright matched subset.

## Measured

- **Tiers (unique matched Gaia sources, n=28698).** ap_class-present 28027; HIGH-QSO 7, HIGH-GALAXY 0, MID-QSO 0, MID-GALAXY 0, HIGH-STAR 28018, AP-MISSING 671. Cross-check tiers (never headline gates): DQ90 7, DQ50 7, GAL90 0, GAL50 0. Counts per Roman nn stratum (nn<2, nn2-5, nn>=5 arcsec) are in the tables; headline requires nn>=2 arcsec.
- **Controls.** Shifted matching (+/-60arcsec in RA and Dec, four shifts, identical tiers and gates): headline-gate mean 0.00 (0-0) per shift (HIGH-QSO 0.00 (0-0), HIGH-GALAXY 0.00 (0-0)) against 7 real pre-dedupe. Planted test: 20/20 recovered at 0.15arcsec offset within 1arcsec; 0/20 recovered after a +60arcsec shift (guide at most 5/20).
- **Pixel vetting.** Ranked finalists (cap 15 per family, tier probability desc, separation asc, source_id asc) received L2 F146 aperture-growth/centroid/bright-neighbour/wedge vetting against a same-exposure unsaturated reference star (kepxp4 method). The numeric predecessor-pixel latent test was NOT RUN; headline rows rest on the at-least-3-detection multi-exposure sample (n_det/n_dates per row in the tables), not a single visit. A pixel pass verifies a Roman point-like counterpart; it does not confirm a quasar or galaxy class.
- **Disposition.** Fresh SIMBAD and NED 10arcsec cones (2arcsec identity) were run only for pixel-PASS rows (canaries: SIMBAD Sirius pass=True, NED ULAS pass=False). UNKNOWN-OBJECTS requires BOTH services checked clean; a row clean in one service and NOT CHECKED in the other is labelled as such and never called uncatalogued. Skydex 5arcsec and the prior-selection lists in RULES.md (kepleragn unknowns, kepxp4 claimed-unusual, kepgaia4new new candidates, and a runtime scan of kepqso headline/pool id files) were applied before the pixel stage; hits per list are in the tables.

## UNKNOWN-OBJECTS table (classified-but-uncatalogued associations)

None. No row passes all frozen gates. Per-row failing gates for every HIGH-tier row are in the tables bundle (verdicts_all.csv).

## Inferred

A headline row is an association between a Gaia DR4 ap_class HIGH-QSO or HIGH-GALAXY DSC classification, a pixel-verified Roman program-1087 counterpart within 1arcsec, zero-consistent proper motion, no significant positive parallax, no RUWE flag, Roman nn at least 2arcsec, no prior-selection or Skydex hit, and clean fresh SIMBAD and NED cones. That combination is the frozen operational definition of a classified-but-uncatalogued association; it is not a confirmed quasar, galaxy or AGN, and no redshift is claimed.

## Confidence

Confidence in the tier counts is conditional on the TAP endpoint actually used (logged per run, with the identical-row mirror gate when AIP was used) and on the read-only sibling DR4 match. The shifted controls bound the chance-match floor for the bright sample only. Confidence that any individual headline row is extragalactic is low-to-moderate by construction and is not claimed: spectroscopy or space-based morphology beyond the Roman pixel stamps would be needed.

## Left out

- Sources fainter than the frozen bright sample (F146 at most 20, at least 3 detections) and Roman tile sources with no DR4 counterpart: not searched; DSC statements do not extend to them.
- HIGH rows beyond the pixel cap (15 per family) and pixel-PASS rows are cone-checked; every other HIGH row carries its frozen verdict (NOT-PIXEL-VETTED-CAP, PIXEL-FAIL, KNOWN-*, or a SIMBAD/NED NOT CHECKED label) in the tables. A NOT CHECKED service is never read as a clean result, and no row is called uncatalogued unless both SIMBAD and NED were checked clean.
- The numeric L2 predecessor-pixel latent test was not run (multi-detection sample; stated per RULES.md). DSC probability variants beyond the frozen combmod tiers were cached where fetched but no tier or gate uses them.

## Open questions

- Do the headline associations show extended Roman morphology or quasar-like point profiles at higher signal-to-noise (deeper stacks)? The pixel vetting here is single-exposure F146.
- Would a cone-based (rather than matched-sample by-id) DSC census of the full tile find HIGH rows whose Roman counterparts are below the bright-sample cut? Out of scope here.

## Reproduce

The attached code bundle contains the dated frozen rules, the step-zero audit, the controlled TAP inventory/canaries/by-id fetch with cached query texts, the tier/PM/control/planted pipeline, prior-selection dedupe and Skydex gate, L2 pixel vetting, fresh SIMBAD/NED disposition with honesty labels, and the figure/table/entry generators. run_all.sh lists the commands in order (1 worker, load gates). Parent catalogues (bright sample, DR4 match, prior-selection lists) are read-only project products; every number in the entry is in the attached tables bundle.
