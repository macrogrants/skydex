---
id: roman-1007-bright-point-sources-gaia-orphans
name: 'Bright program 1007 Roman point sources with no Gaia DR3 or DR4 counterpart: 33 pixel-verified unknowns'
batch_count: 33
short_description: '33 pixel-verified bright 1007 Roman sources with no Gaia DR3/DR4 counterpart within 1 arcsec (propagated)'
claim: 'Of 26810 bright point-like Roman sources (F146<=20, at least 3 detections) in program 1007 (17-pointing mosaic, 68 F146 exposures on one night (F146 block MJD 61358.94 to 61359.01; the full 1007 night over all filters spans 0.568 d)), 3585 have no Gaia DR3 and no Gaia DR4 counterpart within 1.0 arcsec at PM-propagated positions (0/7539 (0.00%) at F146<=18, 22/7699 (0.29%), 589/5237 (11.25%), 2974/6335 (46.95%); the 20-21.5 control stratum gives 23024/25689 (89.63%), and +-30 arcsec shifted controls give about 99 percent orphans in every stratum, i.e. a roughly 1 percent chance-match rate). The 40 brightest gate-passing orphans were pixel-vetted in L2 F146 stamps at the best detection and at a first-exposure detection, checked with fresh SIMBAD and NED TAP cones, the Skydex index, position dedupe lists and a predecessor-exposure latent test; 0 rows pass every check as UNKNOWN (33 further rows pass every completed check with NED NOT CHECKED) and are tabled as UNKNOWN-OBJECTS with no physical class claimed (very red stars faint in G are the expected population).'
claim_type: candidate
status: candidate
kind: gaia-orphan-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1007 (17-pointing mosaic, F146), public products via STScI (L4 catalogues via the sibling 1007pmroman detection cache read-only, L2 cal stamps); Gaia DR4 (gaiadr4.gaia_source cone union, ESA TAP, cached by the Kepler DR4 search) and Gaia DR3 (pm cached cones), both PM-propagated to the Roman epoch; SIMBAD Harvard TAP mirror and NED TAP cones queried fresh with canaries; Skydex index via match.py'
reproduce:
  command: "sh findings/code/roman-1007-bright-point-sources-gaia-orphans/run_all.sh"
  files:
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/run_all.sh
      label: "Gated pipeline in order (load gate before every step, 1 worker)"
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/00_stepzero.py
      label: "Step-zero aggregates: inventory, cache sizes, cone coverage"
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/01_fetch.py
      label: "Parent detections: sibling cache reuse or public-catalogue fallback fetch"
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/02_build.py
      label: "Clustering of 1007 F146 detections into the parent sample"
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/03_match.py
      label: "PM-propagated DR3+DR4 matching, shifted controls, coverage guard, C3 planted test"
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/04_select.py
      label: "Frozen gates G1-G7, strata rates, cap-40 ranking"
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/05_latent.py
      label: "Predecessor-exposure latent test (F146 sequence)"
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/05b_allfilter_latent.py
      label: "All-filter predecessor-exposure latent test (Amendment A1)"
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/06_pixels.py
      label: "L2 pixel stamps at best and first-exposure detections"
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/07_cones.py
      label: "Fresh SIMBAD and NED TAP cones with canaries"
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/08_skydex_dedupe.py
      label: "Skydex cones and position dedupe lists"
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/09_figs.py
      label: "Figures"
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/10_verdicts.py
      label: "Verdicts and UNKNOWN table"
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/11_draft.py
      label: "This entry builder"
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/RULES.md
      label: "Frozen rules dated 2026-12-13 before any Gaia matching, with dated amendments"
    - path: findings/code/roman-1007-bright-point-sources-gaia-orphans/HANDOFF.md
      label: "Run log, provenance, faults and limitations"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/tables.txt
      label: "Rates real vs shifted per stratum, UNKNOWN-OBJECTS headline table, all-finalist verdicts, cone and Skydex logs, latent and dedupe tables, planted-test counts"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/fig_rates.png
      label: "Orphan fraction per F146 stratum, real vs shifted controls"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/fig_funnel.png
      label: "Frozen gate funnel counts"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid33138_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid50518_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid4260_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid410_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid18647_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid44611_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid25241_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid20078_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid11570_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid24365_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid50634_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid4374_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid46020_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid3070_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid22269_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid34646_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid44576_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid4395_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid26506_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid28123_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid49527_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid47221_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid7066_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid24858_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid49533_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid44875_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid19535_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid4429_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid20907_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid30920_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid18964_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid4379_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
    - path: findings/assets/roman-1007-bright-point-sources-gaia-orphans/rid40488_f146.png
      label: "L2 F146 stamp at best detection for one UNKNOWN row (12 arcsec, centre cross)"
  data_inputs: "Program 1007 L4 F146 catalogues (68 exposures, 1224 detector catalogues) via the sibling muse_1007pmroman detection cache read-only (fallback fetch in 01_fetch.py if absent); Gaia DR4 cone union and DR3 cache read-only, PM-propagated to the median Roman epoch; SIMBAD and NED TAP fresh cones (generic client name, canary-checked); Skydex index. Frozen RULES.md dated 2026-12-13."
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/roman-1007-bright-point-sources-gaia-orphans/fig_rates.png
  figure_caption: 'Gaia DR3+DR4 orphan fraction per F146 stratum for program 1007 (real vs +-30 arcsec shifted controls).'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1007 (17-pointing mosaic)
- Gaia DR3 (pm cached cones) and Gaia DR4 gaiadr4.gaia_source (cached cone union)
- Skydex keporphanx Kepler-tile orphan table (dedupe, 2 arcsec)
summary_rows:
- label: headline result
  value: '33 UNKNOWN-family rows pass pixel vetting at two exposures, cones as completed, Skydex, dedupe and latent test'
  dim: 'No physical class claimed; very red Gaia-faint stars are the expected population.'
- label: orphan rates
  value: 'S1<=18: 0/7539 (0.00%); S2: 22/7699 (0.29%); S3: 589/5237 (11.25%); S4: 2974/6335 (46.95%); faint: 23024/25689 (89.63%)'
  dim: 'Shifted controls about 99 percent orphans in all strata (about 1 percent chance match at 1 arcsec).'
---
# Bright program 1007 Roman point sources with no Gaia DR3 or DR4 counterpart

## Evidence

Frozen rules (RULES.md, staged) were written on 2026-12-13 before any Gaia
matching in this search, after a novelty gate: muse_keporphanx covers the
program 1087 Kepler mega-tile only (its UNKNOWN rows are deduped by
position here, never re-claimed); muse_1007pmroman measures Roman-only
proper-motion slopes using other programs as epochs (its F146 detection
cache for 1007 is reused read-only here as the parent-detection input,
with a self-contained fallback fetch in 01_fetch.py);
muse_1007varnative searches within-night variables and
muse_1007brightflux does bright-flux accounting (different observables).
Baseline audit (frozen in RULES.md): program 1007 alone spans 0.568 d over all filters (the F146 block used here spans 0.065 d),
so no Roman-only proper-motion baseline exists inside 1007; this search
therefore uses catalogue positions matched to Gaia DR3 and DR4 positions
PM-propagated to the median Roman epoch (one epoch group; the sub-day
spread is negligible at the frozen 1.0 arcsec radius). The planted-source
test C3 (500 DR4 sources planted at propagated positions and offset by
3 arcsec) is reported in tables.txt and had to pass before counts were used.

## Measured

Orphan counts (no DR3 and no DR4 within 1.0 arcsec propagated): 0/7539 (0.00%) at
F146<=18; 22/7699 (0.29%) at 18-19; 589/5237 (11.25%) at 19-19.5; 2974/6335 (46.95%) at
19.5-20; and 23024/25689 (89.63%) in the faint control stratum. Four +-30 arcsec
shifted controls give about 99 percent orphans in every stratum (chance
matches about 1 percent at 1 arcsec), so the real matched fractions
measure catalogue completeness directly. Frozen gates (nearest propagated
Gaia >2 arcsec, no catalogue-position match <=1 arcsec, Roman neighbour
>=2 arcsec, at least 3 exposures including a first-exposure detection,
sharpness in range, inside DR4 cone coverage) leave 3288 eligible
orphans; the frozen cap-40 brightest were pixel-vetted. L2 F146 stamps at
the best detection and at a first-exposure detection were inspected
individually (both must pass): centred point source required, broad
latent footprints and spike or bleed morphology through the centre fail.
The predecessor-exposure latent test (same detector, previous F146
exposure, bright source within 2.5 px) is reported per row; NED TAP was unavailable from the run host (canary failures logged in tables.txt) so NED is NOT CHECKED per affected row and those rows carry the distinct verdict UNKNOWN-NED-NOT-CHECKED, never plain UNKNOWN.
Fresh SIMBAD (Harvard mirror) and NED TAP cones (30 arcsec query, 2 arcsec
identity radius, canaries), Skydex index cones (10 arcsec) and 2 arcsec
dedupe against the pm Kepler list, keppmroman passers, the keporphanx
UNKNOWN table and 1007pmroman passers if present are recorded per row in
tables.txt; 33 rows pass every completed check and form the
UNKNOWN-OBJECTS table. No physical class is claimed for any row: at
F146<=20 with no Gaia G counterpart, very red stars faint or absent in G
are the expected population, and this F146-only search carries no colour.

## Limits and not checked

Gaia completeness is colour-dependent, so orphanhood is a catalogue
statement, not a class. The parent is F146 only (no colour from this
search). Program 1007 is a single night: there is no second-epoch Roman
confirmation and no Roman proper motion for any row (by the frozen
baseline audit). Latent predecessor tests run both within the F146 sequence and against
the immediately preceding exposure on the same detector in any filter
(sibling all-filter 1007 cache, Amendment A1); both outcomes are tabled
per row and both must pass for a headline row. PS1/GPS1+/CatWISE counterpart status was not re-derived
(SIMBAD/NED cones only). Pixel vetting covers the frozen cap of the 40
brightest gate-passing orphans; 3248 further eligible orphans are
catalogue-level only. The parent detections and Gaia cone unions are
sibling caches reused read-only (provenance in tables.txt); a synthetic
injection through the Gaia catalogues is impossible and none is claimed
(the C3 planted test verifies the matching code, not catalogue completeness).
Rows failing the single-night repeat gate G5 are tabled in the work
products and never enter the headline table.
