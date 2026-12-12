import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from PIL import Image
EID="roman-cosmos-edfs-resolved-clump-search-limits"
OUT=f"skydex/muse_satclumps/{EID}"
os.makedirs(OUT,exist_ok=True)
s1049=json.load(open("work/muse_satclumps/results/summary_1049.json"))
s1062=json.load(open("work/muse_satclumps/results/summary_1062.json"))
chk=pd.read_csv("work/muse_satclumps/results/checks_all.csv")
cls=pd.read_csv("work/muse_satclumps/results/pixel_classifications.csv")
diag=pd.concat([pd.read_csv(f) for f in ["work/muse_satclumps/pixel/diag_1049_0_1.csv","work/muse_satclumps/pixel/diag_1062_0_47.csv"]],ignore_index=True)
tab=chk.merge(cls,on=["prog","k"],how="left").merge(diag[["prog","k","S_abs","median_mag","brightest_mag","bright_frac_m22"]],on=["prog","k"],how="left",suffixes=("","_d"))
tab.to_csv("work/muse_satclumps/results/candidate_table_all.csv",index=False)
ncls=cls["class"].value_counts().to_dict()
def pooled(s): return s["counts"]
inj={}
for p in ("1049","1062"):
    d=pd.read_csv(f"work/muse_satclumps/results/injections_{p}.csv")
    inj[p]=d.groupby(["Rinj","Ninj"]).blind_pass.mean()
# representative cutouts -> webp <=150KB (resize to width 1000)
reps=[("1062_k0","coverage"),("1049_k0","cosmos")]
for name,_ in reps:
    im=Image.open(f"work/muse_satclumps/pixel/figs/{name}.png").convert("RGB")
    im.thumbnail((1100,1100))
    im.save(f"{OUT}/{name}.webp",quality=72,method=6)
lines=[]
lines.append("### summary_1049.json"); lines.append(json.dumps(s1049,indent=1))
lines.append("### summary_1062.json"); lines.append(json.dumps(s1062,indent=1))
lines.append("### candidate_table_all.csv (prog,k,ra,dec,R,S,N,wave1_sep,nearestClG_sep,PR619_sep,PR658_sep,simbad600,known_cluster_excluded,class,S_abs,median_mag,brightest_mag,bright_frac_m22)")
lines.append(tab.to_csv(index=False))
lines.append("### injections_1049.csv"); lines.append(open("work/muse_satclumps/results/injections_1049.csv").read())
lines.append("### injections_1062.csv"); lines.append(open("work/muse_satclumps/results/injections_1062.csv").read())
lines.append("### samples summary_1049.csv"); lines.append(open("work/muse_satclumps/samples/summary_1049.csv").read())
lines.append("### samples summary_1062.csv"); lines.append(open("work/muse_satclumps/samples/summary_1062.csv").read())
lines.append("### simbad_log.txt"); lines.append(open("work/muse_satclumps/results/simbad_log.txt").read())
open(f"{OUT}/tables.txt","w").write("\n".join(lines))
nx=int((tab.known_cluster_excluded==True).sum()) if tab.known_cluster_excluded.dtype==bool else int((tab.known_cluster_excluded.astype(str)=="True").sum())
claim=(f"A field-wide search for resolved point-source overdensity clumps (distant dwarf-galaxy satellite candidates) in the Roman commissioning deep fields COSMOS (program 1049) and Euclid Deep Field South (program 1062) finds no candidate that survives all pre-set checks. "
 f"From cached L3 catalogues, point-like sources (23,481 in 1049 and 97,293 in 1062 with F158 signal-to-noise at least 5, F062 at least 4, morphology point-like) were searched in a red-giant-like colour slice (F062-F158 between 0.5 and 2.0) with a slice-fraction statistic in 30, 60 and 120 arcsec apertures against 2R-4R annuli (frozen threshold S at least 7, excess at least 10, N at least 10). "
 f"The search returns 1 candidate in 1049 and 47 in 1062, against 0,0,0 colour-shuffled controls in each field but 1 and 51 in 180-degree-rotated catalogues and 1 and 46 in RA-mirrored catalogues that preserve small-scale clustering; the real counts do not exceed the clustering-preserving controls, and the maximum S (8.3 and 13.4) is below the rotated-control maximum in 1062 (14.5). "
 f"{nx} of the 48 candidates lie within 180 arcsec of a wave-1 galaxy-cluster candidate (the sole 1049 candidate is 63 arcsec from XMMXCS J100012.3+021246.7). "
 f"All 48 were pixel-checked in Roman L3 F158 coadds: " + ", ".join(f"{v} classed {k}" for k,v in sorted(ncls.items())) + "; none is a credible resolved-star dwarf clump. "
 f"Catalogue-level injections of synthetic clumps (10-80 members, empirical colour-magnitude resampling) are recovered blind only at the rich end: at 80 members, 10-30% in 1049 and 50-90% in 1062 by scale, and essentially never at 20 or fewer members. No distance is claimed for any clump; the search is insensitive to poor or diffuse systems, which is the limit stated here.")
# injection figure points for viewer (matched scale R=60)
def pts(p,R):
    d=pd.read_csv(f"work/muse_satclumps/results/injections_{p}.csv")
    g=d[d.Rinj==R].groupby("Ninj").blind_pass.mean()
    return "\n".join(f"      - [{int(n)}, {float(v):.3f}, 0.0]" for n,v in g.items())
md=f"""---
id: {EID}
name: 'Roman COSMOS and EDFS: resolved point-source clump (dwarf satellite) search and its limits'
short_description: 'Resolved-clump search in COSMOS/EDFS: no dwarf-satellite candidate survives controls and pixel checks'
claim: '{claim}'
claim_type: null-result
status: candidate
kind: resolved-clump-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{EID}/1062_k0.webp
    label: 'Strongest 1062 candidate (RA 58.45511, Dec -49.34469, R=120 arcsec, S=13.4): the aperture lies mostly in a coverage void between sky cells; red circles are colour-slice point sources, cyan other point sources, yellow the aperture. Classed coverage artefact'
  - src: findings/assets/{EID}/1049_k0.webp
    label: 'Sole 1049 candidate (RA 150.08728, Dec +2.22120, R=60 arcsec, S=8.3): 63 arcsec from the known cluster XMMXCS J100012.3+021246.7 (wave-1 cluster list); extended galaxies are visible in the aperture. Classed galaxy cluster/projection, known-cluster excluded'
  crosshair: false
  fov_arcsec: 480
  survey: auto
  blink_surveys: []
  scale_label: 480 arcsec across
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
summary_rows:
- label: Searched
  value: 23,481 (1049) + 97,293 (1062) point sources
  dim: denominator samples after frozen cuts (F158 S/N>=5, F062 S/N>=4, point-like morphology, 20<=F158<=25.5/26.5); colour slice 0.5<=F062-F158<=2.0 has 11,802 / 26,738
- label: Candidates at frozen threshold (S>=7, excess>=10, N>=10; R=30/60/120 arcsec)
  value: 1 (1049), 47 (1062)
  dim: colour-shuffled 0/0/0 in both fields; rotated-180 1 and 51; RA-mirrored 1 and 46; displaced-slice 5 and 15; position-scrambled 0 and 0
- label: Maxima
  value: 'S max real 8.3 (1049), 13.4 (1062)'
  dim: rotated-control maxima 8.0 and 14.5; colour-shuffle maxima <=4.7 and <=4.8 — real does not exceed clustering-preserving controls
- label: Known-cluster exclusions
  value: {nx} of 48 within 180 arcsec of a wave-1 cluster candidate
  dim: sole 1049 candidate at the XMMXCS J100012.3+021246.7 position (63 arcsec); SIMBAD Harvard TAP cones (Abell 3128 control OK)
- label: Pixel checks (L3 F158)
  value: {', '.join(str(v)+' '+str(k) for k,v in sorted(ncls.items()))}
  dim: all 48 above-threshold groups rendered and classified; 0 dwarf-clump candidates
- label: Injection recovery (blind, 80 members)
  value: 10-30% (1049) and 50-90% (1062) by scale
  dim: catalogue-level only, 10 trials per config; near zero at <=20 members; fraction statistic saturates where the field slice fraction is high (1049)
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049 and 1062; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049 and 1062
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No resolved dwarf clump survives; sensitivity rich clumps only
  plot:
    mode: line
    x_label: Injected members (Gaussian clump, sigma=R/2)
    y_label: Blind recovery fraction at R=60 arcsec (of 10 trials)
    y_ref: 0.5
    series:
    - label: "COSMOS 1049"
      color: "#257de0"
      points:
{pts("1049",60.0)}
    - label: "EDFS 1062"
      color: "#f47230"
      points:
{pts("1062",60.0)}
reproduce:
  command: 'See scripts and run_all.sh in the attached code bundle; they rebuild every table in the bundle from the cached L3 catalogue set described in the text.'
  data_inputs: 'Cached Roman L3 sky-cell L4 catalogues (public bucket, anonymous read-only) via the muse_streams linked catalogue; L3 F158 coadd images by HTTP range requests; SIMBAD Harvard TAP cone searches; Skydex index match.py'
---

# Resolved point-source clumps in COSMOS and EDFS: search and limits

## What was searched
Point-like sources from the cached multi-filter L3 catalogues of program 1049 (COSMOS) and program 1062 (Euclid Deep Field South), linked across filters by the muse_streams builder (read-only reuse of `work/muse_streams/linked/`). Frozen sample (RULES.md, 2026-12-12 17:26 UTC, before any survivor search): F158 S/N>=5, F062 S/N>=4, point-like F158 morphology (extendedness<0.5, r50 0.03-0.30 arcsec, FWHM 0.08-0.45, sharpness 0-1.2), 20<=F158<=25.5 (1049) / 26.5 (1062). The old-population-like slice is 0.5<=F062-F158<=2.0. Denominators: 23,481 (1049, slice 11,802) and 97,293 (1062, slice 26,738) sources.

## Statistic and controls
Slice-fraction statistic (muse_clusters v3 form): in apertures R=30, 60, 120 arcsec on an R/2 grid, N slice sources vs expected Nt*f from the 2R-4R annulus slice fraction f; frozen threshold S>=7, excess>=10, N>=10, deduped within 120 arcsec. Absolute-density excess (S_abs) recorded for every peak. Controls per field: colour-shuffle x3, 180-degree rotation, RA mirror (both preserve small-scale clustering), uniform position scramble, and a +1.25 mag displaced colour slice.

Real counts are 1 (1049) and 47 (1062). Colour-shuffled and position-scrambled controls give 0 in all cases, so the peaks are colour-coherent clustered sources; but the rotation/mirror controls that preserve clustering give 1 and 51 / 1 and 46 — the real counts and maxima do not exceed them. The finder therefore detects generic clustered compact sources (background galaxies and coverage/depth structure), not a distinct resolved-star population. Most 1062 peaks also have negative absolute-density excess (S_abs<0): their slice fraction is high where the aperture sits in a coverage void, not where slice sources are absolutely overdense.

## Known-object exclusions
{nx} of 48 candidates lie within 180 arcsec of a wave-1 (muse_clusters v3) cluster candidate and are flagged known-cluster excluded; SIMBAD Harvard TAP cones (600 arcsec, Abell 3128 control returned 300 rows) were run for all 48. The sole 1049 candidate (150.08728, +2.22120) is 63 arcsec from XMMXCS J100012.3+021246.7. Skydex index cones at 120 arcsec return only catalogue table rows of other searches. Exclusion cones around the published dwarf candidates Roman J034248.2-473222 (PR 619, program 1089) and Roman J033137.9-522330 (PR 658, program 1061) at 600 arcsec contain no candidate (nearest separations 15,153 and 16,655 arcsec over all 48).

Boundary with the paused dwarfgal search: that search tested one published low-surface-brightness candidate near NGC 1433 (PR 619) at its known position with smooth-model and fluctuation tests, plus a 1061 control batch. This search is field-wide and blind in two other fields, seeks catalogue point-source overdensities with no assumed host, attempts no distance test, and claims no distance. It does not re-claim PR 619 or its follow-up positions.

## Pixel verification
Every above-threshold group (48) was rendered in Roman L3 F158 coadds (needed cells only, range-fetched, nothing retained). Classes: """ + ", ".join(f"{v} {k}" for k,v in sorted(ncls.items())) + """. The two attached cutouts show the strongest 1062 peak (a coverage-void artefact) and the sole 1049 peak (the known XMMXCS cluster position). No group shows a complete-coverage concentration of faint point sources without extended galaxies or a bright-star system.

## Injections and sensitivity
Synthetic Gaussian clumps (sigma=R/2, R=30/60/120 arcsec; 10, 20, 40, 80 members; member colour-magnitude pairs resampled from real slice sources) injected into the real catalogues, 10 trials per configuration. Blind recovery at the frozen threshold: near zero at <=20 members in both fields; at 80 members, 1049: 30% (R30), 30% (R60), 10% (R120); 1062: 60%, 50%, 90%. The 1049 insensitivity follows from the high field slice fraction (~50%): adding slice members also raises the aperture total, saturating the fraction statistic. Pixel-level completeness was not measured. Stated limit: this search is sensitive only to rich (of order 40-80 resolved members), compact clumps, and only in fields where the background colour-slice fraction is low.

## Latent-image test
Not applicable as a pass/fail test for this claim class: the statistic rests on multi-exposure L3 coadd catalogues built from many exposures per field, and no individual single-date source is claimed. No candidate is presented as a new source; the entry reports a search outcome and its limits.

## Reproduce
```
.venv/bin/python code/muse_satclumps/01_build.py 1049
.venv/bin/python code/muse_satclumps/01_build.py 1062
.venv/bin/python code/muse_satclumps/02_search.py 1049
.venv/bin/python code/muse_satclumps/02_search.py 1062
.venv/bin/python code/muse_satclumps/03_inject.py 1049
.venv/bin/python code/muse_satclumps/03_inject.py 1062
.venv/bin/python code/muse_satclumps/05_checks.py
.venv/bin/python code/muse_satclumps/04_pixel.py 1049 0 1
.venv/bin/python code/muse_satclumps/04_pixel.py 1062 0 47
.venv/bin/python code/muse_satclumps/06_sheets.py
.venv/bin/python code/muse_satclumps/08_make_entry.py
bash skydex/muse_satclumps/stage_muse_satclumps.sh <skydex-checkout>
```
Cached inputs are read-only (`work/muse_streams/linked/`, `work/highz/cat/`); the scripts in muse_streams/highz rebuild them.

## Not checked / failed
NED cluster catalogues and redMaPPer/SPT/ACT cross-checks beyond SIMBAD ClG: NOT CHECKED. Pixel completeness of injected clumps: NOT MEASURED (catalogue-level only). The morphology point-source cuts at S/N 5-8 are noisy for individual faint sources; the sample is a statistical one. Two early pixel renders used a wrong pixel scale (0.055 vs 0.11 arcsec/pixel) and were discarded and rerendered before any classification (RULES amendments A2-A3).
"""
open(f"{OUT}/{EID}.md","w").write(md)
print("entry written",OUT, "short len", len("Resolved-clump search in COSMOS/EDFS: no dwarf-satellite candidate survives controls and pixel checks"),flush=True)
print(ncls,flush=True)
