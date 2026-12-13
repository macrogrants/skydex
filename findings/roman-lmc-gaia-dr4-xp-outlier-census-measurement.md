---
id: roman-lmc-gaia-dr4-xp-outlier-census-measurement
name: 'Gaia DR4 XP outliers in Roman LMC: unknown-objects verdicts and channel controls'
short_description: 'Gaia DR4 XP outliers in Roman LMC 1018/1006: 60 SIMBAD-checked unknowns among 6074 finalists'
claim: 'Gaia DR4 XP-present sources in the Roman LMC 1018 footprint hull were selected as spectral outliers under frozen dated gates (RULES.md frozen 2026-12-13T06:28Z before selection) using ap_xp ESP-ELS Halpha emission probability, ap_class OA neuron percentile, the Teff-(bp_rp) locus measured from the bulk cone sample, xp_summary chi-squared, very-red bp_rp and DSC nonstar probability. Of 216134 XP-present in-hull sources (215310 bulk locus sample), 6074 are finalists: 60 pass every gate including a fresh SIMBAD cone (unknown candidates), 1553 pass all gates except fresh SIMBAD (pending), 1092 match on-disk ext_all catalogues within 2 arcsec (known-match) and 3369 fail a frozen gate (control-consistent). Channel rates per 10k QXP sources are higher in the LMC hull than in the shifted control cone for LOCUS_TEFF (207 vs 64) and DSC_NONSTAR (20 vs 13), similar for EMIT, FIT_POOR and VERYRED, and OA_OUT yields zero. No spectral class and no new object is claimed beyond these XP plus Roman gates: channel labels are descriptive, TierS objects include the saturated bright end, and 1553 unknowns are explicitly SIMBAD pending.'
claim_type: measurement
status: candidate
kind: lmc-gaia-dr4-xp-outliers
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-lmc-gaia-dr4-xp-outlier-census-measurement/fig_locus.png
  figure_caption: 'Bulk XP locus medians per bp_rp bin with all 6074 finalists coloured by verdict. The OA_OUT channel yields zero objects in this sample.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1018 LMC mosaic plus 1006 colours via the read-only lmcrgb matched_all product
- Gaia DR4 gaiadr4.gaia_source plus ap_xp plus xp_summary plus ap_class via ESA TAP queried 2026-12-13
- On-disk ext_all OGLE3 OGLE4 EROS2 MACHO VSX VMC SIMBAD for prior-knowledge disposition
summary_rows:
- label: 'XP finalists in the LMC hull'
  value: '6074 of 215310 bulk locus sample'
  dim: '216134 XP-present in-hull sources retrieved (G<=21.5); channels EMIT 381 OA_OUT 0 LOCUS_TEFF 4461 FIT_POOR 370 VERYRED 686 DSC_NONSTAR 437'
- label: 'Unknown candidates passing all gates including fresh SIMBAD'
  value: '60'
  dim: 'Top-60 shortlist ranked by channels then tier then G; all 60 SIMBAD cones return no hit within 2 arcsec; 51 TierP 9 TierS'
- label: 'Unknown candidates SIMBAD pending'
  value: '1553'
  dim: 'Pass XP plus Roman plus ext_all gates but outside the fresh-SIMBAD top-60 (885 TierP 668 TierS)'
- label: 'Known-match and control-consistent finalists'
  value: '1092 known-match; 3369 control-consistent'
  dim: 'Known-match is an ext_all match within 2 arcsec at catalogue or propagated position; control-consistent lists the failing frozen gate per object'
- label: 'Controls'
  value: 'Main 282 vs control-cone 130 finalists per 10k QXP'
  dim: 'LOCUS_TEFF 207 vs 64 per 10k; Roman shifted matching 0.11 vs real 0.71 for finalists'
reproduce:
  command: sh findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/run_all.sh
  files:
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/tables.txt
    label: Summary counts and per-bin locus scatter from the bulk cone sample
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/tables_unknowns.txt
    label: All 1613 unknown candidates and SIMBAD-pending objects with channels Roman tier and saturation
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/tables_known.txt
    label: All 1092 known-match finalists with ext_all disposition
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/tables_control_a.txt
    label: Control-consistent finalists part a with failing gate reasons in the full CSV
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/tables_control_b.txt
    label: Control-consistent finalists part b
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/entry_tables.txt
    label: Summary counts header for the staged tables
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/query_caches.txt
    label: Bundled TAP queries and dated logs with IN-list chunks truncated and summarised as stated inside
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/run_all.sh
    label: Sequential gated chain step-zero inventory retrieval outliers SIMBAD figures entry
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/RULES.md
    label: Frozen dated rules 2026-12-13 with Amendments A1 retrieval and A2 bugfix
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/00_stepzero.py
    label: Roman footprint hull and saturation aggregates from read-only matched_all
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/01_tap_inventory.py
    label: DR4 TAP_SCHEMA inventory and must-return canaries
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/02_tap_cone.py
    label: Amendment A1 retrieval gaia_source G<=21.5 tiles plus IN-list XP fetches
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/02b_repair.py
    label: Repair of FAILED IN-list subchunks before selection and re-merge
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/03_outliers.py
    label: Bulk locus channels Roman matching tiers ext_all disposition and controls
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/04_simbad_verdicts.py
    label: Fresh SIMBAD cones for the top-60 shortlist and final verdicts
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/05_fig_tables.py
    label: Three figures and compact per-verdict tables
  - path: findings/code/roman-lmc-gaia-dr4-xp-outlier-census-measurement/06_make_entry.py
    label: This entry generator
  data_inputs: Roman lmcrgb matched_all read only; on-disk ext_all read only; Gaia DR4 and SIMBAD TAP queried 2026-12-13 with caches in query_caches.txt
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope programs 1018 and 1006 public commissioning release; ESA Gaia DR4 public release 2026-12-02'
reported_to: not yet
---

# Gaia DR4 XP spectral outliers in the Roman LMC footprint: unknown-objects verdicts

## Headline: unknown-objects verdicts

Frozen gates (RULES.md in the staged code bundle, frozen 2026-12-13T06:28Z before outlier selection) were applied to Gaia DR4 XP-present sources in the Roman 1018 hull. Of 6074 finalists, verdict counts are {'control-consistent': 3369, 'unknown candidate (SIMBAD pending)': 1553, 'known-match': 1092, 'unknown candidate': 60}: 60 plain unknown candidates (top-60 fresh SIMBAD checked, zero hits), 1553 SIMBAD-pending unknowns, 1092 known-match and 3369 control-consistent. Compact per-verdict tables in the staged code bundle name every finalist with channels, Roman tier mags colours saturation, ext_all disposition, fresh SIMBAD result where run, and verdict.

| rank | verdict | source_id | channels | Roman tier | G | bp_rp | Teff(XP) | Roman F158 |
|---|---|---|---|---|---|---|---|---|
| 1 | unknown candidate | 4658172240487849856 | EMIT+LOCUS_TEFF | TierP | 17.73 | 0.28 | 18607 | 18.94 |
| 2 | unknown candidate | 4658178317889557248 | EMIT+LOCUS_TEFF | TierS | 15.97 | 0.01 | 34042 | 17.13 |
| 3 | unknown candidate | 4658164990639790848 | EMIT+LOCUS_TEFF | TierS | 15.99 | 0.02 | 30114 | 17.20 |
| 4 | unknown candidate | 4657988519060071680 | EMIT+LOCUS_TEFF | TierS | 16.29 | 0.03 | 30177 | 17.59 |
| 5 | unknown candidate | 4658173889814232448 | LOCUS_TEFF+FIT_POOR | TierS | 16.44 | 0.86 | 25066 | 16.00 |
| 6 | unknown candidate | 4658175229789108352 | LOCUS_TEFF+FIT_POOR | TierS | 16.61 | 1.26 | 17742 | 15.78 |
| 7 | unknown candidate | 4658174267771356288 | LOCUS_TEFF+FIT_POOR | TierS | 16.73 | 0.81 | 23324 | 16.29 |
| 8 | unknown candidate | 4658173889760465024 | LOCUS_TEFF+FIT_POOR | TierS | 16.80 | 0.80 | 21967 | 16.55 |
| 9 | unknown candidate | 4658170724352599040 | EMIT+LOCUS_TEFF | TierS | 17.00 | 0.34 | 18563 | 17.71 |
| 10 | unknown candidate | 4658175676521799808 | LOCUS_TEFF+FIT_POOR | TierS | 17.27 | 1.07 | 18039 | 16.33 |
| 11 | unknown candidate | 4657984567689566592 | EMIT | TierP | 16.74 | 0.02 | 29770 | 18.91 |
| 12 | unknown candidate | 4658180899145092352 | LOCUS_TEFF | TierP | 16.89 | 0.31 | 16775 | 18.43 |
| 13 | unknown candidate | 4658175023685535744 | EMIT | TierP | 17.01 | -0.21 | 12764 | 18.75 |
| 14 | unknown candidate | 4658175500391063808 | LOCUS_TEFF | TierP | 17.07 | 0.18 | 35783 | 18.49 |
| 15 | unknown candidate | 4658145611737689984 | LOCUS_TEFF | TierP | 17.07 | 0.30 | 15809 | 18.51 |
| 16 | unknown candidate | 4658168078750756352 | EMIT | TierP | 17.08 | -0.02 | 18682 | 18.48 |
| 17 | unknown candidate | 4657985907719208320 | EMIT | TierP | 17.11 | 0.11 | 16443 | 18.94 |
| 18 | unknown candidate | 4658145538790500096 | LOCUS_TEFF | TierP | 17.13 | 0.36 | 16580 | 18.50 |
| 19 | unknown candidate | 4658168460917287680 | LOCUS_TEFF | TierP | 17.14 | 0.41 | 15779 | 18.62 |
| 20 | unknown candidate | 4658173889814243840 | FIT_POOR | TierP | 17.18 | -0.14 | 8055 | 18.54 |
| 21 | unknown candidate | 4657985220589716224 | EMIT | TierP | 17.19 | -0.01 | 10374 | 18.58 |
| 22 | unknown candidate | 4658175431637734528 | EMIT | TierP | 17.19 | -0.11 | 22724 | 18.46 |
| 23 | unknown candidate | 4658175401642278272 | EMIT | TierP | 17.20 | -0.02 | 11789 | 18.41 |
| 24 | unknown candidate | 4658089124411568512 | EMIT | TierP | 17.22 | -0.03 | 12764 | 18.67 |
| 25 | unknown candidate | 4657986354395576320 | LOCUS_TEFF | TierP | 17.24 | 0.02 | 33793 | 18.56 |

An unknown candidate here means only: passes the frozen XP channel(s), has a TierP/TierS Roman counterpart within 0.3 arcsec, is not DSC galaxy/quasar-dominated, has no ext_all match within 2 arcsec and (for the plain 60) no fresh SIMBAD hit within 2 arcsec. Channel names are descriptive XP-gate labels; no spectral class is claimed from these gates alone. The OA_OUT channel yielded zero objects. DR4 TAP carries no per-source XP spectrum or coefficient table (verified in own inventory), so no coefficient-space spectrum is shown.

## Counts and controls

Bulk locus sample Bxp (in-hull XP-present, finite Teff/logg/bp_rp/G, at least 3 BP and 3 RP transits): 215310 of 216134 retrieved. Per-bin locus scatter and channel counts are in the staged tables. Channels: EMIT 381, OA_OUT 0, LOCUS_TEFF 4461, FIT_POOR 370, VERYRED 686, DSC_NONSTAR 437 (QXP hull counts, overlaps kept).

Controls: shifted-cone (+1.30 deg Dec) finalist rate 130 per 10k QXP vs main 282 per 10k; LOCUS_TEFF 64 vs 207 per 10k; EMIT 20 vs 18; FIT_POOR 14 vs 17; VERYRED 30 vs 32; DSC_NONSTAR 13 vs 20 per 10k. Roman +10 arcsec shifted matching fractions are 0.11 (both shifts) vs real 0.71 for finalists and 0.11 vs 0.74 for all QXP. The LOCUS_TEFF excess in the hull is therefore real against the shifted cone but is dominated by hot GSP-Phot Teff fits at bp_rp 0 to 1.5 (see locus figure) and is not by itself a discovery claim.

Saturation: TierP is the unsaturated parentP counterpart (both-epoch sat<=0.2, F158 18-23); TierS is a parentS counterpart outside TierP and includes the saturated bright end. Per-object saturation values are in the staged tables; TierS is never called unsaturated.

Retrieval note: the 4-table JOIN cone timed out server-side (HTTP 408) in canaries. Amendment A1 (dated, retrieval only) used gaia_source G<=21.5 tiles plus IN-list ap_xp/xp_summary/ap_class fetches; 02b repaired HTTP 503 subchunks before selection (main ap_xp 5 subchunks, control xp_summary 10 subchunks, all recovered). XP-present therefore means XP-present within that magnitude-limited retrieval.

## Not checked / failures

- Per-source XP spectra/coefficients: not in gaiadr4 TAP (own inventory); recorded as not checked. ap_xp_epoch presence noted but not used.
- Pixel/L2 verification: not done. Verdicts rest on Gaia XP plus multi-epoch Roman catalogue medians (latent-test inapplicable to TierP/S, stated).
- Fresh SIMBAD: top-60 shortlist only (canary-gated, 0 hits); all other unknowns are labelled SIMBAD pending.
- No injection run: catalogue-level XP cross-correlation with shifted-cone and shifted-match controls (stated limitation).
- OA neuron percentile field: maximum below 99 in this sample, so OA_OUT is an empty channel as frozen (threshold not moved).

## Figures

findings/assets/roman-lmc-gaia-dr4-xp-outlier-census-measurement/fig_locus.png : bulk locus medians with finalists by verdict.

findings/assets/roman-lmc-gaia-dr4-xp-outlier-census-measurement/fig_channel_rates.png : channel rates main hull vs shifted control cone.

findings/assets/roman-lmc-gaia-dr4-xp-outlier-census-measurement/fig_roman_cmd.png : finalists with Roman counterparts in Roman colour-mag space.

![XP locus](findings/assets/roman-lmc-gaia-dr4-xp-outlier-census-measurement/fig_locus.png)

![channel rates](findings/assets/roman-lmc-gaia-dr4-xp-outlier-census-measurement/fig_channel_rates.png)

![Roman colour-mag](findings/assets/roman-lmc-gaia-dr4-xp-outlier-census-measurement/fig_roman_cmd.png)
