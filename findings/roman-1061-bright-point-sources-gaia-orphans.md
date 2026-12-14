---
id: roman-1061-bright-point-sources-gaia-orphans
name: 'Bright program 1061 Roman point sources with no Gaia DR3 or DR4 counterpart: 38 pixel-verified unknowns (single visit)'
batch_count: 38
short_description: '38 pixel-verified bright 1061 Roman sources with no Gaia DR3/DR4 counterpart (single visit)'
claim: 'Of 1985 bright point-like Roman sources (EE-corrected F158<=20, S/N>=10, ext flag point-like) in the program 1061 Abell 3128 field (one visit per filter, 2026-10-26/27, span 0.282 d, so no Roman proper motion is measurable), 323 have no Gaia DR3 and no Gaia DR4 counterpart within 1.0 arcsec at PM-propagated positions (2/858 (0.23%) at <=18, 17/508 (3.35%), 78/283 (27.56%), 226/336 (67.26%); the 20-21.5 control stratum gives 1179/1361 (86.63%)). Shifted +-30 arcsec controls give no matches, i.e. a ~0% chance-match rate at 1 arcsec in this field. The frozen 40 brightest gate-passing orphans were pixel-vetted on L3 F158+F062 coadd stamps and checked with fresh SIMBAD/NED cones, the Skydex index, position dedupe and a catalogue-level latent check; 38 pass every completed check and are tabled as UNKNOWN-OBJECTS (single-visit qualified) with no physical class claimed.'
claim_type: candidate
status: candidate
kind: gaia-orphan-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1061 (Abell 3128 field, one visit per filter 2026-10-26/27), public products via STScI (L3 coadd stamps and deduped master catalogue from the compact-galaxy search cache); Gaia DR3 and Gaia DR4 cone caches from the 1061 F213-excess search (ESA TAP), both PM-propagated to the Roman epoch 2026.82; SIMBAD Harvard TAP mirror and NED TAP cones queried fresh with canaries; Skydex index via match.py'
reproduce:
  command: "sh findings/code/roman-1061-bright-point-sources-gaia-orphans/run_all.sh"
  files:
    - path: findings/code/roman-1061-bright-point-sources-gaia-orphans/run_all.sh
      label: "Gated pipeline in order (manual pixel-visual step between 05_figs.py and 06_verdicts.py)"
    - path: findings/code/roman-1061-bright-point-sources-gaia-orphans/RULES.md
      label: "Frozen rules with Amendments A1 (latent cache columns), A2 (SIMBAD canary criterion), A3 (chord-radius bug fix and rerun)"
    - path: findings/code/roman-1061-bright-point-sources-gaia-orphans/HANDOFF.md
      label: "Handover note: state, bug record, next steps"
    - path: findings/code/roman-1061-bright-point-sources-gaia-orphans/pixel_visual.csv
      label: "Manual visual adjudication of viewed pixel montages (PASS/UNCLEAR/FAIL per finalist)"
    - path: findings/code/roman-1061-bright-point-sources-gaia-orphans/00_stepzero.py
      label: "Step-zero parent aggregates (no Gaia matching)"
    - path: findings/code/roman-1061-bright-point-sources-gaia-orphans/01_match.py
      label: "PM-propagated DR3+DR4 matching, shifted controls (Amendment A3 chord fix)"
    - path: findings/code/roman-1061-bright-point-sources-gaia-orphans/02_select.py
      label: "Frozen gates G1-G6, cap-40 ranking, strata rates"
    - path: findings/code/roman-1061-bright-point-sources-gaia-orphans/03_latent.py
      label: "Catalogue-level predecessor-exposure latent check"
    - path: findings/code/roman-1061-bright-point-sources-gaia-orphans/04_pixels.py
      label: "L3 coadd F158+F062 pixel stamps and contact montages"
    - path: findings/code/roman-1061-bright-point-sources-gaia-orphans/03_cones.py
      label: "Fresh SIMBAD/NED TAP cones with canaries"
    - path: findings/code/roman-1061-bright-point-sources-gaia-orphans/03d_ned_retry.py
      label: "NED retry; honest NOT CHECKED if still unreachable"
    - path: findings/code/roman-1061-bright-point-sources-gaia-orphans/03b_skydex_dedupe.py
      label: "Skydex index cones and position dedupe"
    - path: findings/code/roman-1061-bright-point-sources-gaia-orphans/05_figs.py
      label: "Rates and funnel figures"
    - path: findings/code/roman-1061-bright-point-sources-gaia-orphans/06_verdicts.py
      label: "Verdict merge and UNKNOWN headline table"
    - path: findings/code/roman-1061-bright-point-sources-gaia-orphans/07_draft.py
      label: "This entry generator"
    - path: findings/assets/roman-1061-bright-point-sources-gaia-orphans/tables.txt
      label: "Rates real vs shifted per stratum, UNKNOWN headline table, all finalist verdicts, cone/Skydex logs, latent and pixel tables"
    - path: findings/assets/roman-1061-bright-point-sources-gaia-orphans/fig_rates.png
      label: "fig_rates.png"
    - path: findings/assets/roman-1061-bright-point-sources-gaia-orphans/fig_funnel.png
      label: "fig_funnel.png"
    - path: findings/assets/roman-1061-bright-point-sources-gaia-orphans/fig_pixel_contact_0.png
      label: "fig_pixel_contact_0.png"
    - path: findings/assets/roman-1061-bright-point-sources-gaia-orphans/fig_pixel_contact_1.png
      label: "fig_pixel_contact_1.png"
  data_inputs: "Program 1061 L3 coadds and compactgal deduped master (read-only sibling caches, provenance in RULES.md); Gaia DR3/DR4 1061 cone caches read-only (matching redone here with frozen radii); SIMBAD TAP and NED TAP fresh cones (generic client name, canary-checked, failures recorded as NOT CHECKED); Skydex index. Frozen RULES.md dated 2026-12-13 with Amendments A1 (latent cache column mapping), A2 (SIMBAD canary criterion), A3 (chord-radius bug fix and full rerun; buggy-run products discarded)."
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/roman-1061-bright-point-sources-gaia-orphans/fig_rates.png
  figure_caption: 'Gaia DR3+DR4 orphan fraction per F158 stratum (real vs +-30 arcsec shifted controls) in program 1061.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1061 (Abell 3128 field)
- Gaia DR3 and Gaia DR4 1061 cone caches (read-only reuse)
- Abell 3128 cluster field (inner-600-arcsec split in tables)
summary_rows:
- label: headline result
  value: '38 UNKNOWN rows pass pixel vetting, cones, Skydex, dedupe and latent check (single-visit qualified; see tables.txt for NOT CHECKED services)'
  dim: 'No physical class claimed.'
- label: orphan rates
  value: 'S1<=18: 2/858 (0.23%); S2 18-19: 17/508 (3.35%); S3: 78/283 (27.56%); S4: 226/336 (67.26%); faint 20-21.5: 1179/1361 (86.63%)'
  dim: 'Shifted controls: no matches at 1 arcsec in any stratum.'
---
# Bright program 1061 Roman point sources with no Gaia DR3 or DR4 counterpart

## Evidence

Frozen rules (RULES.md, staged) were written on 2026-12-13 before any Gaia
matching in this search, after step-zero aggregates only and a novelty gate:
muse_romanredorphan is the faint/red deep-field+LMC remainder (different
tier and fields); muse_gaiaorphans (PR825) covers deep fields 1049/1062/1084
bright sources against DR3 only; muse_keporphanx (PR1372) is the Kepler tile;
muse_1061varnative (PR1373) is a native-variable search in this field;
muse_roman213excess 1061 pivot is an F213-excess colour census (deduped by
position here, never re-claimed). The parent sample is 1,985 point-like
sources (EE-corrected F158<=20, S/N>=10) from the deduped-mosaic master of
program 1061 (single visit per filter on 2026-10-26/27). Program 1061 has one
visit per filter (span 0.282 d), so **no Roman proper motion is measured or
possible**; Gaia DR3 (9,813 cached cone rows, epoch 2016.0) and DR4 (10,309
rows, epoch 2017.5) were propagated to the single Roman epoch 2026.82 and
matched at a frozen 1.0 arcsec primary radius (0.5/2.0 arcsec sensitivities
and catalogue-position distances in tables.txt).

## Measured

Orphan counts (no DR3 and no DR4 within 1.0 arcsec propagated):
2/858 (0.23%) at F158<=18; 17/508 (3.35%); 78/283 (27.56%);
226/336 (67.26%); and 1179/1361 (86.63%) in the faint control stratum.
Four +-30 arcsec shifted controls give zero matches at 1 arcsec in every
stratum, so the real matched fractions measure catalogue completeness in
this cluster field directly (bright cluster members are expected in Gaia;
64 of the bright orphans lie within 600 arcsec of
Abell 3128 centre against 357 bright parents there).
Frozen gates (nearest propagated Gaia >2 arcsec, no catalogue-position
match <=1 arcsec, neighbour >=2 arcsec, cell-edge interior, coverage)
leave 192 eligible orphans (gate counts in tables.txt are
marginal); the frozen cap of the 40 brightest were pixel-vetted on L3
F158+F062 coadd stamps viewed individually (contact sheets staged).
Per-row SIMBAD/NED cones (30 arcsec query, 2 arcsec identity radius,
canaries), Skydex index cones (10 arcsec), 2-arcsec position dedupe and
the catalogue-level latent check are recorded in tables.txt; 38 rows
pass every completed check and form the UNKNOWN-OBJECTS table. Every
headline row carries the SINGLEVISIT qualifier: program 1061 has one
visit per filter, the full L2 predecessor-pixel latent test was not run
(catalogue-level attempt only), and no class, distance or redshift is
claimed for any row.

## Limits and not checked

Single visit per filter: no Roman PM and no latent exclusion (see above).
Gaia completeness is colour- and crowding-dependent (Abell 3128 cluster
field), so orphanhood is a catalogue statement, not a class; very red
sources faint in G are an expected population. Pixel vetting covers the
frozen cap of 40 brightest eligible orphans; the remaining eligible
orphans are catalogue-level only. The parent catalogue and Gaia cones are
sibling caches reused read-only (provenance in tables.txt); a
synthetic-source injection through Gaia catalogues is impossible and none
is claimed. SIMBAD/NED status per row is in tables.txt: any service that
was unreachable is recorded as NOT CHECKED for that row (with attempts
logged), never inferred from an empty result.
