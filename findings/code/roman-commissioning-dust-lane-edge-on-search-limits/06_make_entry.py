"""Build muse_dustlane limits entry, example cutouts (webp<=150KB) and tables bundle.
usage: 06_make_entry.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ID="roman-commissioning-dust-lane-edge-on-search-limits"
OUT="skydex/muse_dustlane/%s"%ID; os.makedirs(OUT,exist_ok=True)
M=pd.read_csv("work/muse_dustlane/classifications.csv")
HALF=90
def make_webp(code,outname):
    z=np.load("work/muse_dustlane/stamps/%s.npz"%code)
    fig,axes=plt.subplots(1,3,figsize=(12,4))
    for ax,key in zip(axes,["s_f158", "s_f106" if "s_f106" in z else "s_f062"]):
        a=z[key]; sg=1.4826*np.nanmedian(np.abs(a-np.nanmedian(a)))
        im=np.arcsinh(np.clip(a,-5*sg,None)/(3*sg))
        ax.imshow(im,origin="lower",cmap="gray_r",vmin=-0.7,vmax=2.6,interpolation="nearest")
        ax.set_title("%s %s"%(code,key[2:].upper()),fontsize=10); ax.set_xticks([]); ax.set_yticks([])
        circ=plt.Circle((HALF,HALF),0.4/0.055,fill=False,color="tab:red",lw=1); ax.add_patch(circ)
    axes[2].imshow(np.load("work/muse_dustlane/stamps/%s.npz"%code)["s_f158"],origin="lower",cmap="gray_r",vmin=-2*1.4826*np.nanmedian(np.abs(z["s_f158"]-np.nanmedian(z["s_f158"]))),vmax=10*1.4826*np.nanmedian(np.abs(z["s_f158"]-np.nanmedian(z["s_f158"]))),interpolation="nearest")
    axes[2].set_title("%s F158 linear"%code,fontsize=10); axes[2].set_xticks([]); axes[2].set_yticks([])
    tmp="work/muse_dustlane/tmp_%s.png"%code
    fig.tight_layout(); fig.savefig(tmp,dpi=110); plt.close(fig)
    im=Image.open(tmp).convert("RGB"); im.thumbnail((1000,1000))
    dst="%s/%s.webp"%(OUT,outname); im.save(dst,"WEBP",quality=78)
    sz=os.path.getsize(dst); print(outname,sz); assert sz<=150000,sz
make_webp("DL-1049-07","dl-1049-07")
make_webp("DL-1062-20","dl-1062-20")
make_webp("DL-1084-01","dl-1084-01")
tables=[]
cols=["code","prog","kind","rank","ra","dec","m158","semimajor","ellipticity","nn_distance","nvis158","nvis106","nvis062","A","S","lane_depth","lane_pa_stamp","class","comment"]
cols=[c for c in cols if c in M.columns]
tables.append("### classifications.csv (all 90 inspected)\n"+M[cols].to_csv(index=False))
tables.append("### pixstats.csv\n"+pd.read_csv("work/muse_dustlane/pixstats.csv").to_csv(index=False))
tables.append("### summary.txt\n"+open("work/muse_dustlane/summary.txt").read())
tables.append("### simbad_matches.csv (8 largest edgeon_nolane; control NGC 4631 in checks_log)\n"+open("work/muse_dustlane/simbad_matches.csv").read())
tables.append("### checks_log.txt\n"+open("work/muse_dustlane/checks_log.txt").read())
tables.append("### skydex_matches90.csv (10 arcsec, all 90)\n"+open("work/muse_dustlane/skydex_matches90.csv").read())
for v in ["v1","v2","v3"]:
    tables.append("### inject_%s_scored.csv\n"%v+open("work/muse_dustlane/inject_%s_scored.csv"%v).read())
open("%s/tables.txt"%OUT,"w").write("\n".join(tables))
def cnt(prog,kind,cls): return int(((M.prog.astype(str)==prog)&(M.kind==kind)&(M["class"]==cls)).sum())
entry="""---
id: roman-commissioning-dust-lane-edge-on-search-limits
name: 'Roman deep fields: edge-on dust-lane search and its limits'
short_description: 'No clear dust lane in 60 top-ranked edge-on candidates or 30 controls; shallow lanes are missed in tests'
claim: 'An ellipticity-ranked pixel census of bright extended F158 sources in the Roman commissioning deep fields 1062, 1084 and 1049 finds no galaxy with a clear dust lane splitting its disk. The frozen parent sample (AB 18.0-23.5, S/N at least 15, extended, ellipticity at least 0.60, semimajor 0.35-3.0 arcsec, nearest neighbour at least 2 arcsec; 2,178 + 3,300 + 28,261 sources) was ranked by ellipticity, size and brightness, and every one of the top 20 per field (60 galaxies) plus 10 random controls per field (30) was inspected in multi-visit L3 F158 coadds and a second filter (F106 in 1062/1084, F062 in 1049) at sheet and zoom stretches: 0 dust-lane-clear in either sample (95 percent Wilson upper limits 6.1 and 11.6 percent). Blind synthetic injections in the same stamp format are recovered only when the lane suppresses 77-90 percent of the mid-plane light on a thick disk (6/6, no false positives); lanes suppressing at most 65 percent were missed in 12 of 12 trials, so this census excludes clear split lanes in the ranked sample, not shallow lanes. The 1084 ranking is trail-dominated: all 30 inspected 1084 stamps are bright-star trail/spike artefacts, so 1084 contributes no edge-on test beyond that failure.'
claim_type: null-result
status: candidate
kind: dust-lane-edge-on-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-dust-lane-edge-on-search-limits/dl-1049-07.webp
    label: 'DL-1049-07 (program 1049, frozen top-20): a large smooth edge-on disk in F158 and F062 with no dark lane splitting it at either stretch'
  - src: findings/assets/roman-commissioning-dust-lane-edge-on-search-limits/dl-1062-20.webp
    label: 'DL-1062-20 (program 1062): a thick horizontal edge-on disk in F158 and F106, no split lane'
  - src: findings/assets/roman-commissioning-dust-lane-edge-on-search-limits/dl-1084-01.webp
    label: 'DL-1084-01 (program 1084): a bright-star trail through the catalogue centre, representative of all 30 inspected 1084 stamps'
  crosshair: false
  fov_arcsec: 9.96
  survey: auto
  blink_surveys: []
  scale_label: '9.96 arcsec across (181 pixels at 0.055 arcsec); asinh panels left/centre, linear F158 right'
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Parent samples searched
  value: '2,178 + 3,300 + 28,261 sources in programs 1049, 1062, 1084'
  dim: 'F158 AB 18.0-23.5, S/N at least 15, extended, ellipticity at least 0.60, semimajor 0.35-3.0 arcsec (amendment A1), nn at least 2 arcsec, at least 3 rows over at least 2 visits; ranking frozen before any cutout was viewed'
- label: Pixel-inspected
  value: '90 of 90 rendered (60 frozen top-20 + 30 random controls, seed 20261212)'
  dim: 'multi-visit L3 F158 coadds (1-3 visits) plus F106 (1062, 1084) or F062 (1049); sheet plus zoom inspection of every edge-on case'
- label: Class counts, top-20 per field
  value: '1049: 0 clear, 17 edge-on no lane, 1 not edge-on, 2 artefact; 1062: 0, 6, 4, 10; 1084: 0, 0, 0, 20 artefact'
  dim: 'controls per field: 1049: 0, 7, 0, 3; 1062: 0, 5, 4, 1; 1084: 0, 0, 0, 10 artefact'
- label: Clear-lane rates
  value: 'top-20 0/60 (95% CI 0-6.1%); controls 0/30 (0-11.6%)'
  dim: 'Wilson intervals; no evidence for or against a bulk lane population at these rates'
- label: Injection recovery (blind visual)
  value: 'deep lanes (77-90% mid-plane suppression): 6/6 recovered, 0/6 false positives; shallow lanes (at most 65%): 0/12'
  dim: 'synthetic edge-on disks in the same stamp format, three design versions (amendments A2-A3); sensitivity is to clear split lanes only'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'No clear dust lane in the ranked edge-on sample; tests recover only deep split lanes'
  plot:
    mode: line
    x_label: Injected mid-plane lane suppression depth
    y_label: Fraction of lane injections called dust-lane-clear
    y_ref: 0.5
    series:
    - label: "Blind visual recovery (6 trials per version)"
      color: "#257de0"
      points:
      - [0.55, 0.0, 0.0]
      - [0.82, 1.0, 0.0]
reproduce:
  command: 'See attached code bundle and run_all.sh; 01_build.py, 02_stamps.py, 04_zoom.py, 05_summary.py and 03_checks.py rebuild the ranking, stamps, zooms, classifications and catalogue checks from the cached L3 catalogues and public L3 coadds.'
  data_inputs: 'Cached L3-cell L4 catalogues (read-only consolidated parents from the mergers search) and L3 coadd images by anonymous range requests; SIMBAD Harvard TAP cones; Skydex index via match.py'
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South / HLTDS) and 1084 (PFAC deep field), reusing read-only the consolidated F158 parent tables of the mergers search. The frozen parent cuts (rules file dated 2026-12-12, before ranking or any pixel inspection) are AB 18.0-23.5, aperture S/N at least 15, pipeline-extended, ellipticity at least 0.60, semimajor 0.35-3.0 arcsec (upper bound added by amendment A1 before pixels, after 6-21 arcsec trail segments dominated the first 1084 ranking), half-light radius at least 0.20 arcsec, nearest neighbour at least 2.0 arcsec, PSF-flag clean, and at least 3 rows over at least 2 visits: 2,178 (1049), 3,300 (1062) and 28,261 (1084) parents. Ranking score per field is 0.5 x percentile(ellipticity) + 0.3 x percentile(log semimajor) + 0.2 x percentile(-magnitude), taken greedily at 2 arcsec separation. The committed subset — top 20 per field, all inspected — plus 10 random controls per field (seed 20261212) makes 90 stamps, all rendered (181 px, 9.96 arcsec; up to 3 visit coadds per filter; F158 plus F106 in 1062/1084 and F062 in 1049).

This search is the undisturbed complement of the mergers search in the same fields: its parent population is smooth edge-on disks, and no inspected position lies within 10 arcsec of a mergers clear position (checked against its clear table; Skydex table-level row matches in the index are bundled classification tables, not findings at these positions).

## Visual classes and counts

Classes, frozen in the rules file: dustlane_clear (a dark linear lane along the major axis splitting the bright disk, in F158 and not contradicted by the second filter), edgeon_nolane, not_edgeon, artefact_blend. Sheets were blind to rank; every edge-on case was re-inspected in zooms (asinh and faint-linear stretches, both filters).

Top-20 counts: 1049 — 0 clear, 17 edge-on no lane, 1 not edge-on, 2 artefact; 1062 — 0, 6, 4, 10; 1084 — 0, 0, 0, 20 artefact. Controls: 1049 — 0, 7, 0, 3; 1062 — 0, 5, 4, 1; 1084 — 0, 0, 0, 10 artefact. Clear rates are 0/60 in the top-20s (95 percent Wilson CI 0-6.1 percent) and 0/30 in controls (0-11.6 percent). The 1084 catalogue ranking and its random controls alike land on bright-star trail segments (no galaxy at the catalogue centre in either filter in most cases), so the effective edge-on test is the 1049 + 1062 sample: 35 edge-on disks inspected, none with a clear split lane. No position angle or lane length is recorded, because there is no clear case; per-object stamp-frame PA and lane-profile depth from the pixel table characterise the no-lane cases only (the profile statistic is bulge-dominated and is not used as evidence).

## Controls, injections and sensitivity

Mirrored-stamp sanity: the 180-degree asymmetry statistic recomputed on left-right flipped F158 stamps agrees to at most 6.0e-07 (pass). Blind synthetic injections (12 per version, shuffled, classified before the truth was opened) calibrate the eye in this stamp format: version 1 (thin disk, 52-65 percent lane suppression) 0/6 recovered; version 2 (thicker disk, 47-62 percent) 0/6; version 3 (thick disk, 77-84 percent suppression, a lane that visibly splits the disk) 6/6 recovered with 0/6 no-lane false positives. The honest sensitivity statement is therefore narrow: this census would have caught a clear, deep, split lane of the tested kind in the ranked sample, and it cannot exclude shallow lanes (at most about 65 percent mid-plane suppression at F158), which are exactly the lanes expected to weaken toward 1.6 microns. Versions 1-2 are retained in the bundle as failed designs (amendments A2-A3 in the rules file), not hidden.

## Known-object checks

There is no clear case to check. As a query-path control, a SIMBAD (Harvard TAP) cone on the known edge-on NGC 4631 returns 27 rows. Cones of 10 arcsec on the eight largest edge-on-no-lane cases return COSMOS2015/COSMOS2020 galaxy counterparts in 1049 and no rows in 1062; none is classified there as an edge-on/dust-lane system, and none is claimed here. The Skydex index (match.py, 10 arcsec, all 90 positions) returns table-level matches only (bundled control/merger tables in other entries), no finding at any inspected position. NED and VizieR were not queried.

## Latent-image statement

Every stamp combines L3 coadds from 1-3 visits (visit counts per stamp are tabulated; most are 3 in F158). A morphology claim on a multi-visit coadd does not rest on a single exposure, so the latent/persistence test for single-visit sources is inapplicable here; no candidate is claimed, and no stamp rests on one visit alone for a lane judgement (the second filter is an independent coadd set where present).

## What was not checked

- Sources below the frozen top-20 per field (other than controls), fainter than AB 23.5, with ellipticity below 0.60 or semimajor above 3.0 arcsec, and fields other than 1049/1062/1084.
- Shallow dust lanes: injection versions 1-2 show lanes with at most 65 percent mid-plane suppression are not recovered by eye in this format, so their absence here is not measured.
- Program 1084 edge-on disks: the trail-dominated catalogue segments prevented a clean ranked test there (30/30 artefacts); a trail-masked re-ranking would be a different, unfrozen search.
- Redshifts (none in the catalogues used), NED, VizieR, and any lane that appears only in a filter not covering these cells.

## Reproduce

The attached bundle has the builder/ranker, stamp and zoom renderers, the classification summary, the check script, the injection generator and scored trials, the rules file with amendments A1-A3, and the output tables (all 90 classifications with pixel statistics, catalogue checks and injection scores). `run_all.sh` lists the commands in order.
"""
open("%s/%s.md"%(OUT,ID),"w").write(entry)
print("short len", len("No clear dust lane in 60 top-ranked edge-on candidates or 30 controls; shallow lanes are missed in tests"))
print("written",OUT)
