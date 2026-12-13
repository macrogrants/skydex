import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json, shutil
import pandas as pd
ID="roman-gaia-foreground-star-census-measurement"
S=json.load(open("work/muse_fgstars/results/summary.json"))
diag=pd.read_csv("work/muse_fgstars/results/gaia_diag.csv",dtype={"prog":str}).set_index("prog")
def pct(x): return f"{100*x:.2f}%"
def fl(x): return f"{x:.4g}"
lines=[]
for p in ("1049","1062","1084"):
    s=S[p]; t=s["PLX5"]; t3=s["PLX3"]; r=s["R2G"]
    lines.append(f"Program {p}: box {s['box_area']:.3f} deg2 (Roman F158 {s['roman_area']:.4f} deg2, coverage {pct(s['coverage'])}); Gaia box rows {s['n_box']}, GQ21 {s['n_GQ21']}. "
      f"PLX5 in box {t['n_gaia']} ({fl(t['box_density'])} per deg2 of box), Roman-matched {t['n_match']} (box match fraction {pct(t['frac'])}, {fl(t['matched_density'])} per deg2 of Roman F158 area); "
      f"PLX3 in box {t3['n_gaia']}, Roman-matched {t3['n_match']}. Shifted (+-60 arcsec, 4 shifts) PLX5 G2R matches mean {t['shift_mean']:.1f} (range {t['shift_min']}-{t['shift_max']}). "
      f"Roman bright point-like sample {r['n']} rows: any-Gaia match {r['n_any']} ({pct(r['frac_any'])}), PLX3 {r['n_PLX3']}, PLX5 {r['n_PLX5']} ({pct(r['frac_PLX5'])}; shifted PLX5 mean {r['shift_PLX5_mean']:.1f}, range {r['shift_PLX5_min']}-{r['shift_PLX5_max']}). "
      f"Gaia diagnostics in GQ21: finite parallax {pct(float(diag.loc[p,'frac_plx_finite']))}, negative parallax {pct(float(diag.loc[p,'frac_plx_negative']))}, 5-parameter (params_solved=31) {pct(float(diag.loc[p,'frac_params31']))}, missing BP-RP {pct(float(diag.loc[p,'frac_bp_rp_missing']))}.")
perfield="\n".join("- "+x for x in lines)
short=f"Gaia PLX5 foreground stars in Roman 1049/1062/1084: {S['totals']['PLX5_match']} Roman-matched of {S['totals']['PLX5_box']} in boxes; by mag/colour/distance"
assert len(short)<=120, len(short)
entry=f"""---
id: {ID}
name: 'Gaia-selected foreground Galactic star census in the Roman deep fields 1049, 1062 and 1084: counts by magnitude, colour and distance with Roman match fractions'
short_description: '{short}'
claim: 'Measurement only, no new star claimed. Gaia DR3 rows in the three deep-field boxes were tiered by frozen parallax-significance cuts (PLX3, PLX5, PLX5 with RUWE<1.4, near<1kpc, and a separate PM>=20 mas/yr candidate tier), counted by Gaia G, BP-RP and naive 1/parallax distance bins, and matched after proper-motion propagation to 2026.8 within 1.0 arcsec to the Roman faintcounts dedup catalogues, against four +-60 arcsec shifted controls. The headline PLX5 tier gives {S["totals"]["PLX5_match"]} Roman-matched foreground stars of {S["totals"]["PLX5_box"]} PLX5 rows in the combined boxes ({S["totals"]["PLX3_match"]} PLX3 matches). In the footprint-clean reverse direction, {S["totals"]["R2G_PLX5"]} of {S["totals"]["RBRIGHT"]} bright point-like Roman rows have a PLX5 Gaia counterpart. Because the Gaia boxes are far larger than the Roman F158 footprints, the box match fraction mixes footprint coverage with Roman detection and is reported with the coverage factor alongside, never as a pure completeness. The census counts the Gaia-detectable foreground subset only: Gaia 5-parameter astrometry and BP/RP photometry fade by G~20-21, so most Roman stars in these fields have no parallax tier at all, however Galactic they are.'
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
  figure: findings/assets/{ID}/plx5_box_counts.png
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
  value: '{S["totals"]["PLX5_match"]} of {S["totals"]["PLX5_box"]} in boxes'
  dim: 'PLX5_CLEAN and PLX3 rows in tables; shifted controls per field in tables'
- label: 'Roman bright point-like rows with PLX5 Gaia counterpart'
  value: '{S["totals"]["R2G_PLX5"]} of {S["totals"]["RBRIGHT"]}'
  dim: 'Amended bright sample: gaiaorphans samples (mag_f158<=20, sn>=10, point-like); see Amendment A1'
- label: cuts frozen
  value: '2026-12-13 02:41 UTC'
  dim: 'before any fg counting; radii, tiers, bins and shifts as frozen in the rules (scripts in code)'
reproduce:
  command: sh findings/code/{ID}/run_all.sh
  files:
  - path: findings/code/{ID}/tables.txt
    label: 'Concatenated result tables: field audit, Gaia diagnostics, tier bins, G2R and R2G matches with shifted controls, matched PLX5 bins'
  - path: findings/code/{ID}/run_all.sh
    label: 'Gated chain (1 worker, load<27, nothing at >=32): canaries, audit, Gaia census, matching, tables/figures, this entry'
  - path: findings/code/{ID}/00_canary.py
    label: 'Fresh ESA TAP canaries (generic client, sequential), required to pass before counting'
  - path: findings/code/{ID}/01_audit.py
    label: 'Field/box/Roman-area audit on the cached Gaia boxes and dedup catalogues'
  - path: findings/code/{ID}/02_gaia_census.py
    label: 'Gaia foreground tiers (PLX3/PLX5/PLX5_CLEAN/NEAR1K/PM20) and mag/colour/distance/PM bins'
  - path: findings/code/{ID}/03_match.py
    label: 'Arcsec unit test, PM propagation to 2026.8, 1.0 arcsec G2R matching (03) and amended R2G matching on the gaiaorphans bright samples (03b), four +-60 arcsec shifted controls'
  - path: findings/code/{ID}/03b_r2g.py
    label: 'Amended R2G matching on the gaiaorphans bright samples (Amendment A1), same radius/epoch/shifts'
  - path: findings/code/{ID}/AMENDMENT_A1.md
    label: 'Dated amendment: void R_BRIGHT denominator replaced by gaiaorphans bright samples (evidence and scope)'
  - path: findings/code/{ID}/04_tables_figs.py
    label: 'Summary numbers, tables.txt bundle and the two figures'
  - path: findings/code/{ID}/05_entry.py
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
{perfield}

Combined PLX5: {S["totals"]["PLX5_match"]} Roman-matched of {S["totals"]["PLX5_box"]} box rows; PLX3 matches {S["totals"]["PLX3_match"]}. The box match fraction is small because the Roman F158 footprint is only {pct(S["1049"]["coverage"])}, {pct(S["1062"]["coverage"])} and {pct(S["1084"]["coverage"])} (1049/1062/1084) of the corresponding oversized Gaia box; dividing the matched counts by the Roman areas instead gives the Gaia-limited foreground surface densities in the footprints, tabulated per field above and in tables.txt. Those densities are a subset of the Roman star population by construction (Gaia G<=21, 5-parameter astrometry, parallax significance), so they must not be read as the total foreground star density in these fields; the Roman-selected star counts are the complementary measurement.

## By magnitude, colour and distance
Tables.txt gives, per field and tier, counts by G bin, BP-RP bin, naive-distance bin and pm_tot bin for the box census, and the same bins for the Roman-matched PLX5 rows. The patterns to read there are frozen-bin descriptions, not fitted models: PLX5 rows concentrate at bright G (parallax error grows steeply toward G=20-21), the missing-BP-RP fraction rises to the faint/red corner, and the naive-distance distribution of a >=5-sigma sample is truncated by significance (a 10 kpc star needs sigma_parallax <=0.02 mas to enter PLX5, so far bins are bright-star-only and their counts are lower limits on any halo population behind them). PM20 rows without a PLX tier are tabulated separately: a large proper motion alone does not fix a distance, and no PM20-only row is counted as a confirmed foreground star here.

## Roman match fractions and controls
The footprint-clean fraction is the reverse direction: of the bright point-like Roman sample as amended (mag_f158<=20; Roman is essentially complete there, with saturation affecting the brightest bin), the fraction with any Gaia counterpart, with a PLX3 counterpart and with a PLX5 counterpart, overall and by m158 and Roman-colour bins (tables.txt; figures show the m158 trend). The complement (Roman bright stars with no Gaia PLX tier) is expected and is not a claim of extragalactic nature: it mixes G>21 stars, very red stars without usable astrometry, two-parameter Gaia solutions, and genuinely distant stars. Shifted controls (+-60 arcsec) give the chance-match level for both directions; real counts are compared with the four-shift mean and range in every table, and the entry makes no excess claim beyond that comparison. Median and 90th-percentile PLX5 match separations are tabulated as an astrometry sanity check (they must sit well inside the 1.0 arcsec radius; if they did not, the match counts would not be trusted).

## What failed or was not checked
No pixel or Level-2 check was run: no individual source is claimed, every row rests on catalogue positions from Gaia and Roman, and the latent-image test therefore does not apply (stated plainly rather than marked passed). SIMBAD classifications of matched rows were not queried. Gaia DR4 was not used. Distances are naive 1/parallax only; no Bayesian distance catalogue was applied, so low-significance far bins are descriptive. Roman epoch is a nominal 2026.8 for all fields (per-exposure epochs would move even a 200 mas/yr star by <0.06 arcsec over the plausible epoch error, negligible at 1.0 arcsec except for the most extreme PM rows). The brightest Gaia foreground stars (G<15) are under-represented in the reverse sample because the Roman sample starts at m158=17 to avoid saturation. Fresh TAP use was limited to the two canary queries on 2026-12-13 (TOP-5 cone and by-id round trip, generic client, sequential); the box tables themselves are the 2026-12-12 cached query, reused read-only and canary-validated at reuse.

## Figures
findings/assets/{ID}/plx5_box_counts.png: PLX5 box counts versus Gaia G and versus naive distance, per field. findings/assets/{ID}/r2g_plx5_fraction.png: fraction of the Roman bright point-like sample with a PLX5 Gaia counterpart versus Roman F158 bin, per field.
"""
base=f"skydex/muse_fgstars/{ID}"
os.makedirs(f"{base}/assets",exist_ok=True); os.makedirs(f"{base}/code",exist_ok=True)
open(f"{base}/{ID}.md","w").write(entry)
for fig in ("plx5_box_counts.png","r2g_plx5_fraction.png"):
    shutil.copy(f"work/muse_fgstars/figs/{fig}",f"{base}/assets/{fig}")
for f in ("00_canary.py","01_audit.py","02_gaia_census.py","03_match.py","03b_r2g.py","04_tables_figs.py","05_entry.py","run_all.sh","AMENDMENT_A1.md"):
    shutil.copy(f"code/muse_fgstars/{f}",f"{base}/code/{f}")
shutil.copy("work/muse_fgstars/results/tables.txt",f"{base}/code/tables.txt")
print("ENTRY DONE", len(entry), "short_description", len(short))
