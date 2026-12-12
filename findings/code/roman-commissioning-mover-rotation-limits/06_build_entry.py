import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import pandas as pd, numpy as np, shutil
from PIL import Image
ID="roman-commissioning-mover-rotation-limits"
D=f"skydex/muse_spin/{ID}"; os.makedirs(f"{D}/code",exist_ok=True)
R=pd.read_csv("work/muse_spin/period_results.csv"); L=pd.read_csv("work/muse_spin/amplitude_limits.csv")
S=pd.read_csv("work/muse_spin/visit_summary.csv"); LAT=pd.read_csv("work/muse_spin/latent_summary.csv")
NB=pd.read_csv("work/muse_spin/neighbour_summary.csv"); INJ=pd.read_csv("work/muse_spin/injections.csv")
CT=pd.read_csv("work/muse_spin/control_maxima.csv")
def a90s(vis):
    g=L[L.visit==vis]
    out=[]
    for r in g.itertuples():
        v=f"{r.A90:.2f}" if pd.notna(r.A90) else ">0.40"
        out.append(f"{r.ref} (P~{r.P_ref_used:g} h): A90={v}")
    return "; ".join(out) if out else "not searchable"
lines=[]
for r in R.itertuples():
    if r.status=="NOT_SEARCHABLE_singleton_filters":
        lines.append(f"- {r.visit}: NOT SEARCHABLE (1 exposure/filter, 0 within-filter dof; span {r.span_h:.2f} h, n={int(r.n)})")
    else:
        lines.append(f"- {r.visit}: n={int(r.n)}, span {r.span_h:.2f} h, best P={r.best_period_h:.3f} h, semi-amp {r.best_amp:.3f}+/-{r.sig_amp:.3f}, dChi2={r.best_dchi2:.1f} vs control max {r.ctrl_max:.1f} (p99 {r.ctrl_p99:.1f}), controls>=real {int(r.n_ctrl_ge_real)}/600. Limits: {a90s(r.visit)}")
per_visit="\n".join(lines)
lat_lines="\n".join(f"- {r.object}: {r.verdict} ({int(r.n_ok)} predecessor pairs ok, brightest within 6 px AB {r.brightest_ab_within6})" if pd.notna(r.brightest_ab_within6) else f"- {r.object}: {r.verdict} ({int(r.n_ok)} predecessor pairs ok, no source within 6 px)" for r in LAT.itertuples())
inj_tot=INJ.groupby(["P_inj","A_inj"])[["recovered","trials"]].sum().reset_index()
inj_lines="\n".join(f"- P={r.P_inj:g} h, A={r.A_inj:.2f}: {int(r.recovered)}/{int(r.trials)}" for r in inj_tot.itertuples())

entry=f"""---
id: {ID}
name: 'Rotation spin limits for published Roman distant movers: catalogue light-curve search within visits'
batch_count: 10
short_description: 'No rotation period in 10 searchable visits of 11 published Roman distant movers; semi-amplitude limits 0.2 to >0.4'
claim: 'No rotation period is detected in the published per-exposure catalogue photometry of 11 published Roman distant movers (13 visits, 168 exposures). Of the 13 visits, 10 are searchable (3 visits of MOV-1020-B/C/D have one exposure per filter and zero within-filter degrees of freedom). In every searchable visit the best Lomb-Scargle-style peak lies inside its own scrambled/block-shuffled/constant control distribution (0 of 10 visits pass the frozen detection rule). The deliverable is per-visit fractional semi-amplitude upper limits from injections: at P~span/2, A90 is 0.20-0.40 for the five best-sampled visits and >0.40 (not reached on the injected grid) for the short-span visits. No mover is re-claimed here; this is a follow-up measurement on PR 406/515/534/591 objects.'
claim_type: null-result
status: candidate
kind: trans-neptunian-object-rotation-limits
moving: true
discoverer: '@pmcao, Anna Cao, Alex Cao'
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS) and 1020 (ecliptic stares), public products via STScI MAST; per-exposure L4 catalogue fluxes from the published mover tables of PR 406, 515, 534 and 591'
reproduce:
  command: 'sh findings/code/{ID}/run_all.sh'
  files:
    - path: findings/code/{ID}/run_all.sh
      label: 'Pipeline driver: assemble (01), period search + controls + injections (02), latent check (03), plots (04), neighbours (05), entry build (06)'
    - path: findings/assets/{ID}/tables_bundle.txt
      label: 'All result tables: tracklet assembly, per-visit search results, control maxima, injections, amplitude limits, latent and neighbour checks'
    - path: findings/assets/{ID}/lightcurves.webp
      label: 'Per-filter normalised catalogue light curves for the 10 searchable visits'
  data_inputs: 'Published per-exposure tables (skydex/ct1 astrometry, movers8 detections, movers_r141 detections) and, for SH-R1020-007, satellite predicted positions matched to local L4 catalogues; frozen dated rules written before the period search (RULES.md in the tables bundle header / project work folder).'
discovered_date: '2026-12-12'
viewer: figure
images:
  figure: findings/assets/{ID}/lightcurves.webp
  figure_caption: 'Fractional catalogue flux relative to each filter mean within each visit, for the 10 searchable visits. Titles give the best-peak period, semi-amplitude and dChi2 against the control maximum. MOV-1020-B/C/D are absent: one exposure per filter.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- CT1 (PR 406, roman-cosmos-distant-object-ct1)
- MOV-1049-A, MOV-1049-B, MOV-1020-A to MOV-1020-F (PR 515, roman-eight-distant-mover-candidates)
- MOV-1020-G (PR 534, roman-1020-two-visit-object-52au)
- SH-R1020-007 (PR 591 follow-up binary-candidate on roman-1020-kbo-candidates; blended binary total flux)
summary_rows:
- label: sample
  value: '11 objects, 13 visits, 168 exposures'
  dim: '10 visits searchable; median per-exposure fractional flux error 4-14% by visit'
- label: detections
  value: '0 rotation periods'
  dim: 'Real best peaks inside control distributions in all 10 searchable visits'
- label: not searchable
  value: 'MOV-1020-B/C/D'
  dim: '1 exposure per filter over 7.6 h: colour and variability degenerate, 0 dof'
- label: amplitude limits
  value: 'A90 0.20 to >0.40 (fractional semi-amplitude)'
  dim: 'Injection-based, per visit and period; see table in body'
- label: latent test
  value: 'PASS for all 11 objects'
  dim: '312 predecessor pairs, no AB<18 source within 6 px'
---

# No rotation period is detected within any visit of the published Roman distant movers; per-visit semi-amplitude limits are the result. This entry measures only the within-visit light curves of objects already published in PR 406 (CT1), PR 515 (eight movers), PR 534 (MOV-1020-G) and the PR 591 follow-up (SH-R1020-007). It does not claim any mover as new.

## Evidence

Frozen sample (rules dated and frozen before any period search): the 11 published tracklets above, 13 visits, 168 per-exposure L4 catalogue fluxes taken from the published tables (CT1 astrometry; movers8 detections; movers_r141 detections), plus SH-R1020-007 fluxes matched within 1.5 px of the satellite predicted positions (28/28 exposures matched). Units sanity: the known CT1 vs MOV-1049-A separation on 2026-12-08 is 0.1375 deg (no 57x error). Position residuals are <0.11 arcsec (~1 px) for all rows with published residuals. Per-exposure fractional flux precision is 4.3% (SH-R1020-007, brightest) to 13.7% (MOV-1049-B), median about 9%.

Method per visit: weighted least squares [cos, sin, per-filter offsets] on fractional flux, period grid 0.20 h to ~3x span (oversample 10), statistic dChi2 vs the constant-per-filter null. Periods are fit per visit only (no coherent fit across the 7.7 d / 26.1 d gaps). Controls per visit (600 each): within-filter flux/time scrambles, block-shuffles of 2, and constant synthetic draws, through identical code. Detection required beating every control maximum, P in [0.2 h, 2x span], semi-amplitude >=0.05 and >3 sigma, plus a pixel spot-check (none was triggered).

## Per-visit results (real vs controls, and injection limits)

{per_visit}

Notes: MOV-1020-F (constant-model chi2 49.9/17 dof) and SH-R1020-007 (68.3/21) show excess scatter over quoted errors; their scramble controls inherit that scatter, which is why their control maxima are high. For CT1 on 2026-11-12 (2 exposures per filter) the within-filter scrambles are nearly degenerate and only the constant controls vary. MOV-1020-A is sampled as filter blocks hours apart with 2 exposures per filter, so long periods are absorbed by the per-filter means and injection recovery at P>=1 h is near zero even at A=0.40: its limit is >0.40 at all reference periods despite the 7.65 h span.

## Injections (all searchable visits pooled)

{inj_lines}

Recovery is good only for P <= ~1 h in the well-sampled visits; at P=4-8 h it collapses because a slow sinusoid is absorbed by the per-filter offsets or is degenerate with a trend over a 0.2-2.4 h span. A90 values above are the smallest injected semi-amplitude reaching >=90% recovery (20 phases per cell); ">0.40" means not reached on the grid.

## Checks

- Latent (persistence) test per AGENTS_COMMON, same detector/pixel in the preceding 1-2 exposures, local L4 catalogues:
{lat_lines}
- Neighbours along track: nearest other catalogue source is >=0.61 arcsec from the mover in every exposure (medians 2.4-7.0 arcsec by object); no consistent close neighbour can drive a (non-)signal. No pixel spot-check was triggered because no period passed the frozen rule.
- Skydex index checked before drafting (match.py): the movers match only their parent entries PR 406/515/534/591.

## Measured vs inferred

Measured: per-exposure catalogue fluxes scatter around per-filter means at the quoted precision (except MOV-1020-F and SH-R1020-007, which scatter more); no periodic peak in any searchable visit exceeds its controls. Inferred, with the caveat that most visits span <2.5 h: these objects show no large-amplitude (semi-amplitude >=20-40%, visit-dependent) short-period modulation within the observed windows. Typical TNO rotation periods of 4-20 h are mostly outside the sensitive window (P <= span/2 to span), so this is a limits statement about fast/large modulation, not a measurement that the objects are slow or spherical.

## Left out / not checked

- MOV-1020-B/C/D: not searchable from catalogue fluxes (one exposure per filter); a colour-term model from the other movers could in principle be assumed, but that would be an added assumption, so no limit is quoted.
- Pixel forced photometry: not done (no detection to spot-check; catalogue fluxes are the published measurement).
- Cross-visit phase coherence and periods >2x span: not searched (cycle-count ambiguity over 7.7/26.1 d gaps; trend degeneracy).
- SH-R1020-007 is a 0.19 arcsec binary candidate (PR 591); its catalogue flux is the blended total, so the limit applies to the blended light.
"""
open(f"{D}/{ID}.md","w").write(entry)
# tables bundle
parts=["### RULES.md\n"+open("work/muse_spin/RULES.md").read()]
for name in ["visit_summary.csv","period_results.csv","control_maxima.csv","injections.csv","amplitude_limits.csv","latent_summary.csv","neighbour_summary.csv","tracklets.csv"]:
    parts.append(f"### {name}\n"+open(f"work/muse_spin/{name}").read())
open(f"{D}/tables_bundle.txt","w").write("\n".join(parts))
# code copies
for f in ["01_assemble.py","02_search.py","03_latent.py","04_plots.py","05_neighbours.py"]:
    shutil.copy(f"code/muse_spin/{f}",f"{D}/code/{f}")
shutil.copy("code/muse_spin/05_build_entry.py",f"{D}/code/06_build_entry.py")
open(f"{D}/code/run_all.sh","w").write("#!/bin/sh\n# run from project root, load<26 gate checked by operator; each step nice/ionice single-threaded\nset -e\nnice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_spin/01_assemble.py\nnice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_spin/02_search.py\nnice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_spin/03_latent.py\nnice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_spin/04_plots.py\nnice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_spin/05_neighbours.py\nnice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_spin/05_build_entry.py\n")
# webp figure <150KB
im=Image.open("work/muse_spin/lightcurves.png").convert("RGB")
for w in (1100,900,750):
    h=int(im.height*w/im.width); im.resize((w,h)).save(f"{D}/lightcurves.webp",quality=72,method=4)
    if os.path.getsize(f"{D}/lightcurves.webp")<140000: break
print("entry bytes",os.path.getsize(f"{D}/{ID}.md"),"bundle",os.path.getsize(f"{D}/tables_bundle.txt"),"webp",os.path.getsize(f"{D}/lightcurves.webp"))
print(entry[:400])
