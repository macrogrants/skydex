import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v]="1"
import numpy as np, pandas as pd
root="."; W=f"{root}/work/muse_eclipticpm"
slug="roman-1020-r141-roman-only-pm-candidates"
outdir=f"{root}/skydex/muse_eclipticpm/{slug}"; os.makedirs(outdir,exist_ok=True)
pm=pd.read_parquet(f"{W}/pm_p04.parquet")
V=pd.read_csv(f"{W}/gaia_verdicts.csv"); vet=pd.read_csv(f"{W}/passer_vet_p04.csv").set_index("id")
D=pd.read_csv(f"{W}/disposition_absent.csv"); PX=pd.read_csv(f"{W}/pixel_verdicts.csv")
head=D[D.headline].merge(pm.set_index("id"),left_on="id",right_index=True,suffixes=("","_pm"))
vc=V.verdict.value_counts().to_dict()
ngate=int(pm.gate.sum()); nsm=int(((pm.S>=6)&(pm.mu>=250)).sum())
rows=[]
for _,r in head.sort_values("S",ascending=False).iterrows():
    cid=int(r.id); vv=vet.loc[cid]
    pix=PX[PX.id==cid].pixel.tolist()
    rows.append(f"| {cid} | {r.ra:.5f} | {r.dec:+.5f} | {r.ab_use:.2f} | {int(r.n0)}/{int(r.n1)} | {r.pmE:.0f} | {r.pmN:.0f} | {r.mu:.0f} | {r.S:.1f} | {vv.split_diff_sig:.2f} | {'PASS' if all(str(p).startswith('PASS') for p in pix) else 'check'} | no SIMBAD <10as; Skydex 0 <10as; Gaia DR4+DR3 ABSENT |")
table="\n".join(rows)
rej=D[~D.headline]
rejlines=[]
for _,r in rej.iterrows():
    cid=int(r.id); sd=vet.loc[cid].split_diff_sig if cid in vet.index else np.nan
    rejlines.append(f"- id {cid}: split_diff_sig {sd if np.isfinite(sd) else 'not computable'} (A3)")
rejtxt="\n".join(rejlines)
entry=f"""---
id: {slug}
name: "Roman-only proper motions in the ecliptic r141 repeat field (1020 s1020_p04): 4 Gaia-absent candidates, systematic-dominated passer population"
batch_count: 4
short_description: "7.70 d Roman-only PMs in s1020_p04: 27 gated passers, 0 agree with Gaia where matched; 4 Gaia-absent candidates"
claim: "Candidate list with a quantified systematic caveat, not a confirmed new-object list. From repeat Roman visits on disk in program 1020 field s1020_p04 (r141 pointings 2026-10-24 and 2026-11-01, dt 7.70 d, 7 filters), Roman-only proper motions were measured for 1872 stationary point-source clusters (Gaia-blind selection; movers excluded by stationary linkage and a tracklet exclusion list). Frozen gates (S>=6, mu>=250 mas/yr, isolation, mover exclusion) pass 27 clusters. Of the 43 clusters passing S/mu alone, Gaia DR4 verdicts are 0 CONSISTENT, {vc.get('INCONSISTENT',0)} INCONSISTENT, {vc.get('ABSENT',0)} ABSENT, {vc.get('AMBIGUOUS',0)} AMBIGUOUS, {vc.get('NOPM',0)} NOPM: every Gaia-matched passer disagrees with Gaia (Gaia PMs 1-29 mas/yr vs Roman 300-800 mas/yr), so the passer population is dominated by an epoch-to-epoch centroid systematic at the 5-20 mas level, also seen as 6.0 epoch-shuffle passers per shuffle (real 27) and a Roman-Gaia PM-difference MAD of 57/72 mas/yr vs median formal errors 40/63 mas/yr on 1108 matched clusters. After a removal-only amendment requiring split-half (odd/even exposure) consistency, 4 Gaia-absent candidates survive (table below): pixel PASS in both epochs, no SIMBAD object within 10 arcsec, no Skydex match within 10 arcsec. They are faint (F158 AB 19.7-20.9, below the Gaia limit) high-PM candidates, labelled candidates because the same systematic that produces the 21 Gaia-inconsistent passers could also produce Gaia-absent ones at a rate of a few per field. Program 1083 contributes no PM sample: the Orion mosaic is single-night (2026-10-08) and the 303-stare on-disk subset is filter-time confounded (withdrawn, stated); the other 19 program-1020 stares are single-night (2.5-7.7 h) with no repeat baseline."
claim_type: candidate
status: candidate
kind: proper-motion-candidates
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1020 (ecliptic stares), public products via STScI MAST; Gaia DR4/DR3 cone caches built by muse_gaiadr4ecliptic (read-only reuse); SIMBAD TAP fresh cones 2026-12-13"
reproduce:
  command: "sh findings/code/{slug}/run_all.sh"
  files:
    - path: findings/code/{slug}/run_all.sh
      label: "Gated pipeline (load<40 start, never >=48, 1 worker, nice/ionice, threads=1): audit, build, PM fit, controls, Gaia verdicts, diagnostic, disposition (SIMBAD/Skydex/pixel), figures, entry"
    - path: findings/assets/{slug}/tables_bundle.txt
      label: "All tables: frozen RULES incl. amendments A1-A3, audit, PM-fit sigma bins, passers with Gaia verdicts, controls (shuffle/injections/split-half), Roman-Gaia diagnostic, SIMBAD/Skydex/pixel dispositions for the 10 Gaia-absent gated passers"
  data_inputs: "Read-only on-disk products: work/ucd/s1020_p04 (det/master/exposures), work/muse_gaiadr4ecliptic (det303/master303 subset + Gaia DR4/DR3 cones for s1020_p04 and 1083_303stare), work/muse_gaiadr4sso/tracklets.csv and work/movers/candidates_final.csv (mover exclusion); Roman L2 cal pixel stamps via the public bucket (range requests, no retained cal); SIMBAD TAP sync read-only. Rules frozen 2026-12-13T21:48Z before any PM fit (bundle)."
discovered_date: "2026-12-13"
viewer: figure
images:
  cutouts:
    - findings/assets/{slug}/fig_sigma.png
    - findings/assets/{slug}/fig_gaia_diff.png
    - findings/assets/{slug}/id33548_ep0.png
    - findings/assets/{slug}/id33548_ep1.png
    - findings/assets/{slug}/id12828_ep0.png
    - findings/assets/{slug}/id12828_ep1.png
    - findings/assets/{slug}/id12851_ep0.png
    - findings/assets/{slug}/id12851_ep1.png
    - findings/assets/{slug}/id58209_ep0.png
    - findings/assets/{slug}/id58209_ep1.png
  figure: findings/assets/{slug}/fig_pm_diagram.png
  figure_caption: "Roman-only PMs (7.70 d, s1020_p04) for 1872 eligible stationary clusters; passers coloured by Gaia DR4 verdict. Green stars = 4 headline UNKNOWN candidates. Note the 21 Gaia-INCONSISTENT passers: the systematic floor of this measurement."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1020 field s1020_p04 (r141 repeat: 2026-10-24 + 2026-11-01)
- Distinct from muse_keppmroman (1087 Kepler, Roman-only PMs), muse_deeppmroman (1049/1062/1084), muse_bulgepmroman (1054), muse_gaiadr4ecliptic (Gaia-DR4-selected ecliptic categories; its cone caches are reused here read-only for verdicts), code/pm external-epoch batches (COSMOS/EDFS/Kepler), and the published 1020/1083 mover searches (exclusion list here, not re-searched)
summary_rows:
- label: "eligible stationary clusters (primary)"
  value: "1872 (s1020_p04, dt 7.70 d)"
  dim: "sn>=10, point-like, >=2 dets/epoch, median F158 AB<=21.0; 67,348 detections used."
- label: "frozen-gate passers (S>=6, mu>=250, isolation, mover-clean)"
  value: "27"
  dim: "43 pass S/mu alone before isolation/mover cuts; epoch-shuffle control mean 6.0/shuffle (range 4-8)."
- label: "Gaia verdicts on S/mu passers"
  value: "0 CONSISTENT / 21 INCONSISTENT / 19 ABSENT / 2 AMBIGUOUS / 1 NOPM"
  dim: "DR4 primary (DR3 secondary), propagated to Roman epoch 2026.82, 1 arcsec."
- label: "headline UNKNOWN candidates"
  value: "4"
  dim: "Gate passers + Gaia ABSENT (DR4+DR3) + split-half consistent (A3) + pixel PASS x2 epochs + SIMBAD none <10as + Skydex 0 <10as."
- label: "error model"
  value: "sigma_pos 2.3 mas (E) / 3.7 mas (N), flat AB 16-21"
  dim: "Repeat scatter in 0.5-mag bins; median sigma_pm 40/63 mas/yr at dt=7.70 d; Roman-Gaia matched diff MAD 57/72 mas/yr (formal errors low by ~1.3x, 7.7% |z|>3)."
- label: "program 1083 PM sample"
  value: "none (stated)"
  dim: "Orion mosaic single-night 2026-10-08; 303-stare subset filter-time confounded (A1 withdrawn); no repeat baseline >=5 d on disk."
---

# Roman-only proper motions in the ecliptic: 1020 r141 repeat field (s1020_p04)

Candidates, with a quantified systematic caveat. Gaia played no part in selection.

## HEADLINE UNKNOWN-OBJECTS table (4 candidates)

| Roman id (ucd lab) | RA deg | Dec deg | F158 AB med | n ep0/ep1 | pmE | pmN | mu | S | split_diff_sig | pixel | disposition |
|---|---|---|---|---|---|---|---|---|---|---|---|
{table}

Columns: pmE/pmN/mu in mas/yr (Roman-only, dt 7.70 d, per-(exposure,detector) frame-corrected epoch means); S = 2-D significance from the repeat-scatter error model; split_diff_sig = odd/even-exposure PM difference in sigma (A3 requires <3). All four: Gaia DR4 and DR3 ABSENT (nearest DR4 source 17-70 arcsec away), no SIMBAD object within 10 arcsec (fresh TAP cones 2026-12-13, Sirius canary PASS), Skydex 0 matches within 10 arcsec (existing index, commit 732db32d60d003694e5d988e3ccd8bb70e2dcbb2, 2026-12-13T15:44:33Z), mover-exclusion separation >250 arcsec, pixel PASS (centred compact peak, F158 L2 stamps, both epochs). Stamps cannot show the claimed motion (7.70 d x 400 mas/yr = 3 mas): pixel PASS means a real point source in both epochs, not motion-proven. Latent/persistence test: inapplicable as stated in RULES (multi-date catalogue sources, two dates 7.7 d apart); stamps show compact stellar footprints.

## What was searched (and what has no baseline)

Baseline audit first (00_audit.py -> audit.txt; RULES frozen 2026-12-13T21:48Z before any PM fit): program 1020 has 20 stares (420 exposures); 19 are single-night (2.5-7.7 h). The only same-pointing repeat on disk is r141 = s1020_p04 (2026-10-24 + 2026-11-01, dt 7.70 d, 56 exposures, 7 filters x 4 x 2 epochs, no F146). Program 1083: Orion mosaic is a single date (2026-10-08, 24 exp/filter over ~11 h) — no PM fit run; the 303 stare (2026-09-30/10-01) on-disk subset (12 chosen exposures) is time-ordered by filter, so its early/late split is confounded with filter (median spurious PM +5369,-1974 mas/yr) and was withdrawn by amendment A1 as a systematics diagnostic only. Intra-stare (hours) slopes are the published movers' observable (work/movers, 1083 stare searches) and are excluded here by design; known tracklets (muse_gaiadr4sso tracklets.csv + movers candidates_final) are vetoed within 2 arcsec after propagation.

## Measurement and error model

Per-detection cuts sn>=10, point-like, 0.3<=sharpness<=1.3, no image_flags cut. Stationary clusters are the ucd FoF labs (0.15 arcsec linkage over both epochs: mu >~7100 mas/yr would split and is out of sample — stated limit). Per-(exposure,detector) frame corrections (median residuals over bright reference clusters, two iterations; median correction ~0.4 mas) remove WCS shifts using Roman detections only. PM = (epoch1 mean - epoch0 mean)/7.70 d per axis. Error model from repeat scatter: sigma_pos per 0.5-mag bin from residuals about epoch-group means = 2.3 mas (E) / 3.7 mas (N), essentially flat AB 16-21 (fig_sigma); median sigma_pm = 40 (E) / 63 (N) mas/yr. Median frame PM over 1872 clusters is (+4.7,-2.6) mas/yr. Roman-Gaia comparison on 1108 matched clusters (Gaia SNR>=5): PM-difference MAD 57/72 mas/yr, i.e. formal errors are low by factors 1.35/1.18 (MAD z), with 7.7% of |z|>3 (Gaussian 0.3%) — a heavy systematic tail at the few-mas epoch-offset level (fig_gaia_diff).

## Controls: real vs control, injections, positive control

- Epoch-shuffle (20 permutations, seed 20261213, real dt): mean 6.0 gated passers/shuffle (range 4-8) vs 27 real. The excess is real in the data but the shuffle level (~6) is the demonstrated false-passer floor of this estimator on this field; a first buggy shuffle run (dt recomputed from shuffled labels) is disclosed in amendment A2 and discarded.
- Catalogue-level injections through the same estimator+gates (300 draws/amplitude, static parents): recovery 0.00 at 150 mas/yr (by the mu>=250 design), 0.50 at 300, 0.97 at 600, 1.00 at 1200 and 2400 mas/yr. This tests the estimator, not pixels or detector systematics.
- Positive control: EMPTY for this field — the DR4 cone cache contains exactly one mu>=300 mas/yr, SNR>=5 source, and it lies 758 arcsec from the nearest master source (outside the detector footprint). No in-footprint Gaia high-PM star exists to recover; stated, not substituted.
- Planted matching test: 20 synthetic Gaia rows injected at cluster positions with known PMs recovered 20/20 at 1 arcsec (max sep 0.0 arcsec) in the verdict matcher.
- Gaia agreement verdicts (43 S/mu passers): 0 CONSISTENT, 21 INCONSISTENT, 19 ABSENT, 2 AMBIGUOUS, 1 NOPM. Every Gaia-matched passer disagrees: matched Gaia PMs are 1-29 mas/yr while Roman claims 300-800 mas/yr. This is the central caveat: the 7.7-d Roman-only estimator on this field produces 5-20 mas epoch-offset systematics for ~2% of clusters, and the shuffle floor (~6) plus this matched-passer failure rate imply a few false candidates are expected even among Gaia-absent passers.

## Rejected gated passers (never deleted)

10 gated passers are Gaia-ABSENT but 6 were removed from headline by amendment A3 (split-half requirement, adopted after the vet table was seen; removal-only):
{rejtxt}
The remaining 17 gated passers are Gaia-INCONSISTENT (known Gaia stars whose Roman PM is not corroborated; tabled in the bundle, not claimed) or AMBIGUOUS/NOPM. Two gate passers fail isolation and are flagged BLEND-NEIGHBOUR in the bundle tables.

## Limits and not checked

- Sensitivity: median sigma_pm 40/63 mas/yr (E/N) at 7.70 d; mu=300 mas/yr recovered 50%, mu=600 at 97% (catalogue-level). In the other 19 program-1020 stares and in program 1083 (Orion single-night; 303 ~0.6 d filter-confounded subset), no Roman-only PM at these amplitudes is measurable from products on disk — quantified non-coverage, not a null detection.
- Filters are pooled (identical filter mix both epochs; per-filter PMs recorded for passers in the bundle). Colour-dependent centroids between epochs (same mix) and distortion residuals that change with detector position between epochs are the suspected systematic; per-(exposure,detector) translation corrections do not remove within-detector gradients.
- mu >~7100 mas/yr splits the ucd FoF linkage and is out of sample; saturated stars (F158 AB <~17) are in sample positionally but their PMs carry the bright-bin scatter (sigma_pos E rises to ~5 mas at AB 14-15).
- SIMBAD checked 2026-12-13 (TAP, Sirius canary PASS): no object within 10 arcsec of any of the 10 Gaia-absent gated passers. Skydex checked on the existing index (commit above; not rebuilt by this agent): 0 matches <10 arcsec for the 4 headline candidates. TNS: NOT CHECKED (5-day-baseline stationary candidates are not transients; no TNS query run). VSX: NOT CHECKED.
- Known-object recovery: quantified via Gaia verdicts above (0/21 matched passers CONSISTENT) — reported as a measurement failure mode, not hidden.

## Dedup statement

keppmroman = Roman-only PMs in Kepler 1087; deeppmroman = deep fields 1049/1062/1084; bulgepmroman = bulge 1054 (folders empty at check). None covers 1020/1083. muse_gaiadr4ecliptic covers Gaia-DR4-selected categories in these same fields (its caches are reused here read-only for verdicts; no Roman-only PM was measured there). Ecliptic movers were searched and published by others (work/movers; 1083 stare/Orion tracklet searches) and are this entry's exclusion list, not its subject.
"""
open(f"{outdir}/{slug}.md","w").write(entry)
print("wrote",f"{outdir}/{slug}.md",len(entry))
