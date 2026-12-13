---
id: roman-gaia-foreground-star-census-measurement
name: 'Gaia-selected foreground Galactic star census in the Roman deep fields 1049, 1062 and 1084: counts by magnitude, colour and distance with Roman match fractions'
short_description: 'Gaia PLX5 foreground stars in Roman 1049/1062/1084: 6785 Roman-matched of 33632 in boxes; by mag/colour/distance'
claim: 'Measurement only, no new star claimed. Gaia DR3 rows in the three deep-field boxes were tiered by frozen parallax-significance cuts (PLX3, PLX5, PLX5 with RUWE<1.4, near<1kpc, and a separate PM>=20 mas/yr candidate tier), counted by Gaia G, BP-RP and naive 1/parallax distance bins, and matched after proper-motion propagation to 2026.8 within 1.0 arcsec to the Roman faintcounts dedup catalogues, against four +-60 arcsec shifted controls. The headline PLX5 tier gives 6785 Roman-matched foreground stars of 33632 PLX5 rows in the combined boxes (8892 PLX3 matches). In the footprint-clean reverse direction, 5707 of 20374 bright point-like Roman rows have a PLX5 Gaia counterpart. Because the Gaia boxes are far larger than the Roman F158 footprints, the box match fraction mixes footprint coverage with Roman detection and is reported with the coverage factor alongside, never as a pure completeness. The census counts the Gaia-detectable foreground subset only: Gaia 5-parameter astrometry and BP/RP photometry fade by G~20-21, so most Roman stars in these fields have no parallax tier at all, however Galactic they are.'
claim_type: measurement
status: candidate
kind: gaia-foreground-star-census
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
  figure: findings/assets/roman-gaia-foreground-star-census-measurement/plx5_box_counts.png
  figure_caption: 'PLX5 Gaia rows in each oversized box versus Gaia G (left) and naive 1/parallax distance (right). Box counts are context; Roman-matched counts use the much smaller F158 footprints and are tabulated, not plotted here.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049 COSMOS, 1062 EDFS, 1084 PFAC (public commissioning release); Roman positions/photometry from the muse_faintcounts dedup catalogues (read only)
- Gaia DR3 gaia_source box tables cached by muse_gaiaorphans (2026-12-12; boxes RA 149.0-151.5 Dec 1.2-3.2, RA 56.5-61.0 Dec -50.8--48.0, RA 259.5-266.5 Dec 71.5-74.5), validated 2026-12-13 by fresh TAP canaries
summary_rows:
- label: 'PLX5 foreground stars, Roman-matched (all fields)'
  value: '6785 of 33632 in boxes'
  dim: 'PLX5_CLEAN and PLX3 rows in tables; shifted controls per field in tables'
- label: 'Roman bright point-like rows with PLX5 Gaia counterpart'
  value: '5707 of 20374'
  dim: 'Amended bright sample: gaiaorphans samples (mag_f158<=20, sn>=10, point-like); see Amendment A1'
- label: cuts frozen
  value: '2026-12-13 02:41 UTC'
  dim: 'before any fg counting; radii, tiers, bins and shifts as frozen in the rules (scripts in code)'
reproduce:
  command: sh findings/code/roman-gaia-foreground-star-census-measurement/run_all.sh
  files:
  - path: findings/code/roman-gaia-foreground-star-census-measurement/tables.txt
    label: 'Concatenated result tables: field audit, Gaia diagnostics, tier bins, G2R and R2G matches with shifted controls, matched PLX5 bins'
  - path: findings/code/roman-gaia-foreground-star-census-measurement/run_all.sh
    label: 'Gated chain (1 worker, load<27, nothing at >=32): canaries, audit, Gaia census, matching, tables/figures, this entry'
  - path: findings/code/roman-gaia-foreground-star-census-measurement/00_canary.py
    label: 'Fresh ESA TAP canaries (generic client, sequential), required to pass before counting'
  - path: findings/code/roman-gaia-foreground-star-census-measurement/01_audit.py
    label: 'Field/box/Roman-area audit on the cached Gaia boxes and dedup catalogues'
  - path: findings/code/roman-gaia-foreground-star-census-measurement/02_gaia_census.py
    label: 'Gaia foreground tiers (PLX3/PLX5/PLX5_CLEAN/NEAR1K/PM20) and mag/colour/distance/PM bins'
  - path: findings/code/roman-gaia-foreground-star-census-measurement/03_match.py
    label: 'Arcsec unit test, PM propagation to 2026.8, 1.0 arcsec G2R matching (03) and amended R2G matching on the gaiaorphans bright samples (03b), four +-60 arcsec shifted controls'
  - path: findings/code/roman-gaia-foreground-star-census-measurement/03b_r2g.py
    label: 'Amended R2G matching on the gaiaorphans bright samples (Amendment A1), same radius/epoch/shifts'
  - path: findings/code/roman-gaia-foreground-star-census-measurement/AMENDMENT_A1.md
    label: 'Dated amendment: void R_BRIGHT denominator replaced by gaiaorphans bright samples (evidence and scope)'
  - path: findings/code/roman-gaia-foreground-star-census-measurement/04_tables_figs.py
    label: 'Summary numbers, tables.txt bundle and the two figures'
  - path: findings/code/roman-gaia-foreground-star-census-measurement/05_entry.py
    label: 'This entry generator (numbers read from summary.json, not hand-copied)'
  data_inputs: Gaia DR3 gaia_source boxes cached in work/muse_gaiaorphans/gaia (read only, queried 2026-12-12), Roman dedup catalogues work/muse_faintcounts/cat (read only), F158 areas from muse_faintcounts/muse_starcounts tables (read only)
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, programs 1049, 1062 and 1084 (public commissioning release); ESA Gaia DR3'
reported_to: not yet
---

# Gaia-selected foreground Galactic star census in Roman deep fields 1049, 1062 and 1084

## What was counted
This is a census of known Gaia foreground stars in three Roman deep fields, not a search for new objects. The Gaia side is the cached DR3 gaia_source box tables built for the Gaia-orphan search (boxes listed in the identifiers; the boxes are deliberately larger than the Roman mosaics). The Roman side is the pooled, de-duplicated faintcounts catalogue for each field (median multi-visit F158-referenced sources), read only. Fields 1049 and 1062 also have work/pm proper-motion products on disk; 1084 does not. No pm product is needed here because Roman positions come from the dedup catalogues uniformly, and that provenance difference from the pm-based searches is deliberate and stated.

Distinctness, checked before counting against the Skydex index and all progress files: the Gaia-orphan entry (PR 825) is the inverse direction (bright Roman sources with no Gaia counterpart); the Roman-Gaia PM-anomaly census (PR 906) measures Gaia-minus-Roman proper-motion differences in 1049/1062, not parallax-selected counts; the Roman star-count measurement in progress counts Roman-selected point sources with no Gaia selection and no distance bins. This entry counts the intersection: Gaia parallax/PM-selected foreground subsets, binned, and their Roman match fractions.

## Frozen rules
Rules were frozen 2026-12-13T02:41Z, before any foreground counting, tier fraction or matched count in this task, after the novelty and field audits above. Gaia base GQ21 requires finite position and G<=21. Tiers: PLX3 (parallax>0 at >=3 sigma), PLX5 (>=5 sigma, headline), PLX5_CLEAN (PLX5 and RUWE<1.4), NEAR1K (PLX3 and parallax>1 mas), and PM20 (total proper motion >=20 mas/yr, reported separately and never folded into the headline census). Distance is the naive 1000/parallax in pc with no prior correction. Bins: G at 1-mag edges to 21 (plus a >21 context row), BP-RP at 0.5-mag edges with a missing bin, distance at 250/500/1000/2000/5000/20000 pc edges, pm_tot at 5/10/20/50/100 mas/yr edges. Roman reverse denominator was amended (Amendment A1, dated in the working folder before any corrected fraction was computed): the originally frozen dedup morphology cuts select single-exposure spikes at m158 17-21 (0 of 856 G2R PLX5 Roman counterparts pass them; median fwhm158 of real counterparts is 0.904 arcsec), so the reverse sample is the proven gaiaorphans bright point-like samples (mag_f158<=20, sn_f158>=10, point-like; 3372/2902/14100 rows). The G2R census tiers, radius, epoch and shifts are unchanged. Matching: Gaia positions propagated with pmra/pmdec to a nominal Roman epoch 2026.8, nearest neighbour within 1.0 arcsec, after a synthetic 10-arcsec pair unit test at Dec +2, -49 and +73 (must recover 10.0+-0.05 arcsec). Controls: the same matches with Gaia positions shifted by +-60 arcsec in RA and Dec (four shifts), reported per shift.

## Headline result
- Program 1049: box 4.996 deg2 (Roman F158 0.7938 deg2, coverage 15.89%); Gaia box rows 19421, GQ21 18561. PLX5 in box 5410 (1083 per deg2 of box), Roman-matched 856 (box match fraction 15.82%, 1078 per deg2 of Roman F158 area); PLX3 in box 7193, Roman-matched 1115. Shifted (+-60 arcsec, 4 shifts) PLX5 G2R matches mean 64.8 (range 57-72). Roman bright point-like sample 3372 rows: any-Gaia match 2515 (74.58%), PLX3 947, PLX5 682 (20.23%; shifted PLX5 mean 1.5, range 0-4). Gaia diagnostics in GQ21: finite parallax 83.13%, negative parallax 10.43%, 5-parameter (params_solved=31) 52.90%, missing BP-RP 1.11%.
- Program 1062: box 8.199 deg2 (Roman F158 0.7301 deg2, coverage 8.90%); Gaia box rows 31059, GQ21 28216. PLX5 in box 11214 (1368 per deg2 of box), Roman-matched 1097 (box match fraction 9.78%, 1503 per deg2 of Roman F158 area); PLX3 in box 14321, Roman-matched 1416. Shifted (+-60 arcsec, 4 shifts) PLX5 G2R matches mean 221.0 (range 211-231). Roman bright point-like sample 2902 rows: any-Gaia match 2416 (83.25%), PLX3 1263, PLX5 949 (32.70%; shifted PLX5 mean 2.0, range 0-3). Gaia diagnostics in GQ21: finite parallax 93.49%, negative parallax 9.69%, 5-parameter (params_solved=31) 53.09%, missing BP-RP 1.11%.
- Program 1084: box 6.139 deg2 (Roman F158 2.0688 deg2, coverage 33.70%); Gaia box rows 48861, GQ21 46074. PLX5 in box 17008 (2770 per deg2 of box), Roman-matched 4832 (box match fraction 28.41%, 2336 per deg2 of Roman F158 area); PLX3 in box 22283, Roman-matched 6361. Shifted (+-60 arcsec, 4 shifts) PLX5 G2R matches mean 900.0 (range 868-925). Roman bright point-like sample 14100 rows: any-Gaia match 11256 (79.83%), PLX3 5487, PLX5 4076 (28.91%; shifted PLX5 mean 9.0, range 6-13). Gaia diagnostics in GQ21: finite parallax 92.54%, negative parallax 9.45%, 5-parameter (params_solved=31) 52.61%, missing BP-RP 1.18%.

Combined PLX5: 6785 Roman-matched of 33632 box rows; PLX3 matches 8892. The box match fraction is small because the Roman F158 footprint is only 15.89%, 8.90% and 33.70% (1049/1062/1084) of the corresponding oversized Gaia box; dividing the matched counts by the Roman areas instead gives the Gaia-limited foreground surface densities in the footprints, tabulated per field above and in tables.txt. Those densities are a subset of the Roman star population by construction (Gaia G<=21, 5-parameter astrometry, parallax significance), so they must not be read as the total foreground star density in these fields; the Roman-selected star counts are the complementary measurement.

## By magnitude, colour and distance
Tables.txt gives, per field and tier, counts by G bin, BP-RP bin, naive-distance bin and pm_tot bin for the box census, and the same bins for the Roman-matched PLX5 rows. The patterns to read there are frozen-bin descriptions, not fitted models: PLX5 rows concentrate at bright G (parallax error grows steeply toward G=20-21), the missing-BP-RP fraction rises to the faint/red corner, and the naive-distance distribution of a >=5-sigma sample is truncated by significance (a 10 kpc star needs sigma_parallax <=0.02 mas to enter PLX5, so far bins are bright-star-only and their counts are lower limits on any halo population behind them). PM20 rows without a PLX tier are tabulated separately: a large proper motion alone does not fix a distance, and no PM20-only row is counted as a confirmed foreground star here.

## Roman match fractions and controls
The footprint-clean fraction is the reverse direction: of the bright point-like Roman sample as amended (mag_f158<=20; Roman is essentially complete there, with saturation affecting the brightest bin), the fraction with any Gaia counterpart, with a PLX3 counterpart and with a PLX5 counterpart, overall and by m158 and Roman-colour bins (tables.txt; figures show the m158 trend). The complement (Roman bright stars with no Gaia PLX tier) is expected and is not a claim of extragalactic nature: it mixes G>21 stars, very red stars without usable astrometry, two-parameter Gaia solutions, and genuinely distant stars. Shifted controls (+-60 arcsec) give the chance-match level for both directions; real counts are compared with the four-shift mean and range in every table, and the entry makes no excess claim beyond that comparison. Median and 90th-percentile PLX5 match separations are tabulated as an astrometry sanity check (they must sit well inside the 1.0 arcsec radius; if they did not, the match counts would not be trusted).

## What failed or was not checked
No pixel or Level-2 check was run: no individual source is claimed, every row rests on catalogue positions from Gaia and Roman, and the latent-image test therefore does not apply (stated plainly rather than marked passed). SIMBAD classifications of matched rows were not queried. Gaia DR4 was not used. Distances are naive 1/parallax only; no Bayesian distance catalogue was applied, so low-significance far bins are descriptive. Roman epoch is a nominal 2026.8 for all fields (per-exposure epochs would move even a 200 mas/yr star by <0.06 arcsec over the plausible epoch error, negligible at 1.0 arcsec except for the most extreme PM rows). The brightest Gaia foreground stars (G<15) are under-represented in the reverse sample because the Roman sample starts at m158=17 to avoid saturation. Fresh TAP use was limited to the two canary queries on 2026-12-13 (TOP-5 cone and by-id round trip, generic client, sequential); the box tables themselves are the 2026-12-12 cached query, reused read-only and canary-validated at reuse.

## Figures
findings/assets/roman-gaia-foreground-star-census-measurement/plx5_box_counts.png: PLX5 box counts versus Gaia G and versus naive distance, per field. findings/assets/roman-gaia-foreground-star-census-measurement/r2g_plx5_fraction.png: fraction of the Roman bright point-like sample with a PLX5 Gaia counterpart versus Roman F158 bin, per field.
