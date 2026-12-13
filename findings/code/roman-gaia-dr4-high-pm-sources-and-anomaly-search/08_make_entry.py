import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, shutil
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

ID="roman-gaia-dr4-high-pm-sources-and-anomaly-search"
OUT=f"skydex/muse_gaia4pm/{ID}"; os.makedirs(OUT,exist_ok=True)
V=pd.read_csv("work/muse_gaia4pm/verdicts.csv")
NEW=V[V.claimed_new].copy()
ST=pd.read_csv("work/muse_gaia4pm/match_stats.csv")
real=ST[ST["shift"]=="real"].set_index("prog"); sh=ST[ST["shift"]!="real"].groupby("prog").mean(numeric_only=True)
real.index=real.index.astype(str); sh.index=sh.index.astype(str)

# --- figure: real vs shifted-mean counts ---
fig,axes=plt.subplots(1,2,figsize=(8.5,3.4))
progs=["1049","1062","1084"]
for ax,col,title in [(axes[0],"highpm","(a) high-PM >100 mas/yr, S/N>=5"),(axes[1],"long_anom","(b) LONG anomaly passers (frozen cuts)")]:
    x=np.arange(3); w=0.38
    ax.bar(x-w/2,[real.loc[p,col] for p in progs],w,label="real",color="#3377aa")
    ax.bar(x+w/2,[sh.loc[p,col] for p in progs],w,label="shifted +-60\" mean",color="#cc7744")
    ax.set_xticks(x,progs); ax.set_title(title,fontsize=9); ax.set_ylabel("count")
    for i,p in enumerate(progs):
        ax.text(i-w/2,real.loc[p,col]+max(real.loc[p,col],sh.loc[p,col])*0.03+0.3,f"{int(real.loc[p,col])}",ha="center",fontsize=8)
axes[0].legend(fontsize=8)
fig.tight_layout()
fig.savefig(f"{OUT}/fig_counts.png",dpi=110,bbox_inches="tight"); plt.close(fig)
print("fig size",os.path.getsize(f"{OUT}/fig_counts.png"))

def rowline(r):
    plxsnr=r.plx_snr
    dist=f"{1000/r.plx:.0f} pc (plx S/N {plxsnr:.0f})" if np.isfinite(plxsnr) and plxsnr>=3 and r.plx>0 else "plx S/N<3 or missing"
    rom=""
    if np.isfinite(r.pmx_roman):
        rom=f" Roman-epoch PM ({r.pmx_roman:.0f}+-{r.pmx_roman_err:.0f}, {r.pmy_roman:.0f}+-{r.pmy_roman_err:.0f}) mas/yr"
    return (f"- {int(r.prog)} rid {int(r.rid)} ({r.ra:.5f}, {r.dec:+.5f}), F158 {r.mag_f158:.2f}, "
            f"Gaia DR4 {int(r.g_id)}: PM ({r.pmra:.1f}, {r.pmdec:.1f}) = {r.pm_tot:.1f} mas/yr (S/N {r.pm_snr:.0f}), "
            f"parallax {r.plx:.2f}+-{r.plx_err:.2f} mas [{dist}], G {r.G:.2f}, matched at {r.d_prop:.3f} arcsec. Pixel PASS.{rom}")

lines_new=[]
for r in NEW.sort_values(["prog","rid"]).itertuples():
    if r.label=="long_new":
        lines_new.append(f"- 1084 rid 12816 (262.60012, +73.59108), F158 {r.mag_f158:.2f}, Gaia DR4 {int(r.g_id)}: catalogue match 0.19 arcsec but PM-propagated miss 1.13 arcsec ({r.resid_snr:.1f} sigma formal; DR4 PMtot {r.pm_tot:.1f} mas/yr at S/N {r.pm_snr:.0f}, parallax {r.plx:.2f}+-{r.plx_err:.2f} mas, S/N {r.plx_snr:.1f}, G {r.G:.2f}). Pixel PASS (clean stellar PSF at cross). LONG anomaly candidate: either the DR4 PM (faint-source astrometry, parallax error 8.3 mas) is spurious, or the source's motion changed / counterpart is mismatched. Single Roman visit; no Roman-epoch PM measurable. Not claimed as acceleration or binary.")
    else:
        lines_new.append(rowline(r))
body_new="\n".join(lines_new)

known=V[V.is_known]
known_hp=known[known.label=="highpm_new"]
known_txt="; ".join([f"{int(r.prog)} rid {int(r.rid)} ({r.skydex_known.split(' - ')[0]})" for r in known_hp.itertuples()])
known_txt+=f" (plus LONG rid 6919 in the grism entry, dispositioned below as a mismatch)"
longfail=V[(V.label=="long_new")&(V.pixel_verdict!="PASS")]
long_txt="\n".join([f"- {int(r.prog)} rid {int(r.rid)}: {r.pixel_note}" for r in longfail.itertuples()])

short_desc="DR4 high-PM Roman sources: 22 matched >100 mas/yr (13 new to pm lists), 1 long-baseline anomaly survives pixels"
assert len(short_desc)<=120, len(short_desc)
entry=f"""---
id: {ID}
name: 'Gaia DR4 high-proper-motion Roman sources in COSMOS, EDFS and PFAC, and a long-baseline PM-anomaly search'
batch_count: 14
short_description: '{short_desc}'
claim: 'Of 20,374 bright point-like Roman sources (F158 AB <= 20) in programs 1049, 1062 and 1084, Gaia DR4 (gaiadr4.gaia_source, ref_epoch 2017.5) matches 16,649 within 1 arcsec at PM-propagated 2026 positions (frame offsets <0.01 arcsec). 22 carry DR4 proper motions >100 mas/yr at S/N>=5 (real vs 0 in all shifted controls): 9 are already listed in Skydex entries PR 532/564 or PFAC candidate tables and are flagged, leaving 13 high-PM Roman sources not in any Roman pm list, all pixel-verified as centred stellar PSFs with parallax S/N>=3 except one. Seven further sources pass frozen long-baseline PM-anomaly cuts (Roman position 1-5 arcsec from the DR4 PM-propagated position at >5 sigma with flux and uniqueness cuts); pixel inspection confirms six are mismatched neighbours or faint orphans with no counterpart at the Roman position, leaving one candidate (1084 rid 12816: catalogue match 0.19 arcsec, propagated miss 1.13 arcsec) whose cause - spurious faint-source DR4 PM, changed motion, or mismatch - is undetermined. Roman-epoch (short-baseline) PM anomalies: none in 1049/1062; in 1084 the per-visit positions show 0.1-0.25 arcsec visit-group frame jumps that dominate any real motion, so no short-baseline anomaly is claimed there. Halo of claims: the 13 high-PM objects are Gaia-known movers; novelty is their first listing as Roman sources with DR4 PMs outside the pm-search lists, not discovery of their motion.'
claim_type: measurement
status: candidate
kind: gaia-dr4-proper-motion
moving: true
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC), public products via STScI; Gaia DR4 read-only via ESA TAP (gaiadr4.gaia_source); pm mover lists PR 532, 533, 564 and the preliminary Kepler list read-only for flagging'
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
    - path: findings/code/{ID}/run_all.sh
      label: "Gated pipeline: TAP inventory with Barnard high-PM must-return control (01, 01b), DR4 cone queries (02b), propagated matching with +-60 arcsec controls (03), Roman-epoch PMs (04), pixel stamps (05), summary/verdicts/entry (06-08)"
    - path: findings/assets/{ID}/tables.txt
      label: "Match statistics real vs shifted, DR4 rows per box, TAP control log excerpt, all 29 frozen-cut candidates with pixel verdicts, Skydex dedupe flags, latent screen, SHORT-baseline disposition, frozen rules with amendments A1-A5"
  data_inputs: "Cached Roman catalogues read-only: gaiaorphans bright point-like samples (F158<=20; 1049/1062 pm roman_master epoch means, 1084 L3 per-visit means with MJD mapped from exposures_1084); Gaia DR4 from ESA TAP (gea.esac.esa.int), generic client name sky-gaia4pm/1.0, sequential queries. Rules frozen 2026-12-13 before matching (RULES.md in code bundle), with dated amendments for box-query timeouts (cones), an epoch-conversion bug fix (first run discarded), and empirical SHORT recalibration after canary failure."
discovered_date: '2026-12-13'
viewer: figure
images:
  cutouts:
    - src: findings/assets/{ID}/stamp-1049-108323.png
      caption: 'COSMOS rid 108323 (F158 13.76, saturated) in F158 L3 coadds of two visits. Saturated core centred on the catalogue cross (red). DR4 PM 111 mas/yr, parallax 11.22 mas (S/N 328).'
    - src: findings/assets/{ID}/stamp-1084-8227.png
      caption: 'PFAC rid 8227 (F158 14.24, single visit) in its F158 visit coadd: centred saturated stellar PSF. DR4 PM 187 mas/yr, parallax 16.29 mas (S/N 496). The source is 28.9 arcsec from the nearest known latent-image sky position.'
    - src: findings/assets/{ID}/stamp-1084-12816.png
      caption: 'PFAC rid 12816, the surviving long-baseline anomaly candidate (F158 19.59), in its single F158 visit coadd: clean stellar PSF at the cross. Its Gaia DR4 catalogue position is 0.19 arcsec away but the PM-propagated position misses by 1.13 arcsec.'
  figure: findings/assets/{ID}/fig_counts.png
  figure_caption: 'Real (blue) vs mean shifted-control (orange) counts per field for (a) high-PM matches and (b) long-baseline anomaly passers under the frozen cuts. High-PM is a clean real excess (22 vs 0); long-baseline passers show no excess (7 real vs ~35-290 shifted, the shifted pool being dominated by chance neighbours) - hence per-object pixel disposition below.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049 (COSMOS), 1062 (EDFS), 1084 (PFAC)
- Gaia DR4 gaia_source (ESA TAP), ref_epoch 2017.5
- Distinct from PR 825 (DR3 orphans, no counterpart), PR 906 (DR3 anomaly-rate census, 1049/1062), and the parallel DR4-vs-DR3 new-match search; pm lists PR 532/533/564 used only for flagging
- Skydex index c6143cc7 (2026-12-13) checked for every candidate at 10 arcsec via match.py
summary_rows:
- label: headline result
  value: '13 new-to-pm-lists high-PM Roman sources (DR4 PM>100 mas/yr) + 1 long-baseline anomaly candidate, all pixel-verified'
  dim: '22 high-PM matches total; 9 already in PR 532/564/PFAC Skydex tables and flagged known. No orbital/binary claim.'
- label: samples and matches
  value: '20,374 sources; 16,649 DR4 primary matches (1049: 2643, 1062: 2475, 1084: 11531)'
  dim: 'Per-field frame offsets -0.000/+0.001, +0.001/-0.001, +0.002/-0.009 arcsec.'
- label: controls
  value: 'Shifted +-60 arcsec: primary matches 3-41 per shift vs 2475-11531 real; high-PM (>100 mas/yr) 0 per shift vs 22 real'
  dim: 'LONG-anomaly shifted passers exceed real counts (chance neighbours), so LONG candidates are claimed only per-object after pixels.'
---

# Gaia DR4 high-proper-motion Roman sources in COSMOS, EDFS and PFAC: 13 not in the pm lists, plus one long-baseline anomaly candidate

## Evidence

Gaia DR4 was inventoried first via ESA TAP (TAP_SCHEMA): `gaiadr4.gaia_source` and `gaiadr4.all_source_astrometry` are listed; the barnard-star high-PM must-return control (0.02-deg cone, PMtot>1000 mas/yr row) passes on gaiadr4.gaia_source (Barnard row: PMtot 10395 mas/yr, parallax 547 mas, ref_epoch 2017.5) with a 2-arcsec round-trip returning 1 row, before any box query. DR4 rows cached in the three frozen field boxes by overlapping 0.9-deg cones (box BETWEEN queries time out at ESA): 1049: 20,881; 1062: 36,492; 1084: 51,378 in-box rows, no failed tiles. Matching replicates the gaiaorphans PR 825 recipe at DR4: propagate per-source ref_epoch (2017.5) to the field-median Roman epoch (2026.87/2026.76/2026.78), primary radius 1.0 arcsec, extended pool 1-5 arcsec, +-60 arcsec shifted controls (full recipe, cuts and amendments A1-A5 in tables.txt). An epoch-conversion bug in the first matching run (roman year 2042.9) was caught from its high-PM=0 artefact signature, discarded, and rerun (Amendment A3).

Per-object list of the 14 claimed objects (13 high-PM not in pm lists/Skydex tables + 1 LONG anomaly):

{body_new}

Known high-PM matches flagged and NOT re-claimed (9): {known_txt}. All five 1062 high-PM matches are in the PR 564 gaia_recovery table under their Gaia source_ids.

Long-baseline (LONG) anomaly passers that fail pixel/counterpart disposition (6 of 7):

{long_txt}

Roman-epoch short-baseline PMs were measured from the actual catalogue epochs (1049: 3 epochs over 44.7 d; 1062: 2 epochs over 12.6 d; 1084: per-visit positions mapped to MJD via exposures_1084 prefixes, 49 visits over 61 d) and compared with DR4 PMs under formal plus empirically recalibrated (median/MAD over primary matches) significance (Amendment A5, after canary failure showed visit-frame systematics). Result: 0 SHORT anomalies in 1049 and 1062. In 1084, 42 sources pass the recalibrated cuts, but their per-visit positions jump 0.1-0.25 arcsec between mosaic visit-groups while stable within a group (verified directly on the four largest cases), i.e. the L3 per-visit frame offsets, not stellar motion, drive them; 24% of all measured 1084 sources show diffs >500 mas/yr. No short-baseline anomaly is claimed in 1084, and no acceleration is claimed anywhere.

Latent-image statement: the 1049/1062 claimed sources rest on >=14 exposures in >=2 epochs, so the single-visit latent test is inapplicable. The 1084 claimed sources with a single visit (9 of 11) are >=3.6 arcsec from every position in the program-1084 latent sky catalogue (pop_sky screen, adapted from the transients2 predecessor test at catalogue level) and coincide with DR4 propagated positions to <0.05 arcsec (high-PM subset) or a 0.19 arcsec catalogue position (rid 12816); a detector-fixed latent would not satisfy the Gaia coincidence. Pixel stamps for all 29 frozen-cut candidates were inspected (tables.txt); the three attached are representative.

## What is not claimed
The DR4 proper motions of the 13 high-PM objects are Gaia's published measurements; the novelty is confined to their identification as Roman sources absent from the Roman pm-search lists and Skydex tables. Parallax distances are 1000/parallax arithmetic for S/N>=3 rows (Lutz-Kelker caveat applies). Rid 12816 is listed as a long-baseline inconsistency candidate only: spurious faint-source DR4 astrometry is at least as plausible as changed motion, and only a second Roman epoch or epoch astrometry can separate them. Sources present only in gaiadr4.all_source_astrometry (not queried for boxes; Barnard is absent from its top-50 cone return) are not covered. Not checked: SIMBAD per-object (Skydex index + pm lists used), gaia4new parallel DR4-vs-DR3 results (in progress; overlap to be flagged by the coordinator).
"""
open(f"{OUT}/{ID}.md","w").write(entry)
print("entry written, short_desc len",len(short_desc))
# stamps
for src,dst in [("work/muse_gaia4pm/pixel/1049_108323_highpm_new.png","stamp-1049-108323.png"),
                ("work/muse_gaia4pm/pixel/1084_8227_highpm_new.png","stamp-1084-8227.png"),
                ("work/muse_gaia4pm/pixel/1084_12816_long_new.png","stamp-1084-12816.png")]:
    shutil.copy(src,f"{OUT}/{dst}")
# tables.txt
tab=[]
tab.append("# muse_gaia4pm tables (generated by 08_make_entry.py)")
tab.append("\n### match_stats.csv (real vs +-60 arcsec shifts)\n"+ST.to_string(index=False))
tab.append("\n### verdicts.csv (all 29 frozen-cut candidates)\n"+V.to_csv(index=False))
tab.append("\n### TAP inventory/control log excerpt")
for f in ("work/muse_gaia4pm/tap_inventory_log.txt","work/muse_gaia4pm/dr4_query_log.txt"):
    ls=open(f).read().splitlines()
    keep=[l for l in ls if any(k in l for k in ("CONTROL","TOTAL","Barnard","Proxima","ref_epoch","columns used"))]
    tab.append(f"--- {os.path.basename(f)}\n"+"\n".join(keep[-60:]))
tab.append("\n### 04 romanpm log (SHORT baselines, canaries, A5 calibration)\n"+open("work/muse_gaia4pm/04_log.txt").read())
tab.append("\n### skydex_matches.csv\n"+open("work/muse_gaia4pm/skydex_matches.csv").read())
tab.append("\n### RULES.md (frozen 2026-12-13, amendments A1-A5)\n"+open("work/muse_gaia4pm/RULES.md").read())
open(f"{OUT}/tables.txt","w").write("\n".join(tab))
print("tables bytes",os.path.getsize(f"{OUT}/tables.txt"))
for f in sorted(os.listdir(OUT)): print(f,os.path.getsize(f"{OUT}/{f}"))

