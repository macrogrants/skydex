import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ID="roman-commissioning-ring-galaxy-search-limits"
OUT="skydex/muse_ringgal/%s"%ID; os.makedirs(OUT,exist_ok=True)
M=pd.read_csv("work/muse_ringgal/classifications.csv")
HALF=90
def make_webp(code,outname):
    z=np.load("work/muse_ringgal/stamps/%s.npz"%code)
    fig,axes=plt.subplots(1,3,figsize=(12,4))
    keys=["s_f158","s_f106" if "s_f106" in z else "s_f062"]
    for ax,key in zip(axes[:2],keys):
        a=z[key]; sg=1.4826*np.nanmedian(np.abs(a-np.nanmedian(a)))
        im=np.arcsinh(np.clip(a,-5*sg,None)/(3*sg))
        ax.imshow(im,origin="lower",cmap="gray_r",vmin=-0.7,vmax=2.6,interpolation="nearest")
        ax.set_title("%s %s"%(code,key[2:].upper()),fontsize=10); ax.set_xticks([]); ax.set_yticks([])
        ax.add_patch(plt.Circle((HALF,HALF),0.4/0.055,fill=False,color="tab:red",lw=1))
    a=z["s_f158"]; sg=1.4826*np.nanmedian(np.abs(a-np.nanmedian(a)))
    axes[2].imshow(a,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=10*sg,interpolation="nearest")
    axes[2].set_title("%s F158 linear"%code,fontsize=10); axes[2].set_xticks([]); axes[2].set_yticks([])
    tmp="work/muse_ringgal/tmp_%s.png"%code
    fig.tight_layout(); fig.savefig(tmp,dpi=110); plt.close(fig)
    im=Image.open(tmp).convert("RGB"); im.thumbnail((1000,1000))
    dst="%s/%s.webp"%(OUT,outname); im.save(dst,"WEBP",quality=78)
    sz=os.path.getsize(dst); print(outname,sz); assert sz<=150000,sz
make_webp("RG-1084-04","rg-1084-04")
make_webp("RG-1062-21","rg-1062-21")
make_webp("RG-1084-10","rg-1084-10")
tables=[]
cols=["code","prog","kind","rank","ra","dec","m158","semimajor","r50","ellipticity","nn_distance","nvis158","nvis106","nvis062","A","S","ringiness","ring_peak_r","class","comment"]
cols=[c for c in cols if c in M.columns]
tables.append("### classifications.csv (all 90 inspected)\n"+M[cols].to_csv(index=False))
tables.append("### pixstats.csv\n"+pd.read_csv("work/muse_ringgal/pixstats.csv").to_csv(index=False))
tables.append("### summary.txt\n"+open("work/muse_ringgal/summary.txt").read())
tables.append("### catalogue_matches.csv (SIMBAD+NED 10 arcsec cones on the 3 ring-like cases; controls in checks_log)\n"+open("work/muse_ringgal/catalogue_matches.csv").read())
tables.append("### checks_log.txt\n"+open("work/muse_ringgal/checks_log.txt").read())
tables.append("### skydex_matches90.csv (10 arcsec, all 90)\n"+open("work/muse_ringgal/skydex_matches90.csv").read())
tables.append("### inject_scored.csv (v1 FAILED design)\n"+open("work/muse_ringgal/inject_scored.csv").read())
tables.append("### inject2_scored.csv (v2)\n"+open("work/muse_ringgal/inject2_scored.csv").read())
tables.append("### counts_grid.csv (step-zero)\n"+open("work/muse_ringgal/counts_grid.csv").read())
tables.append("### build_summary.json\n"+open("work/muse_ringgal/build_summary.json").read())
open("%s/tables.txt"%OUT,"w").write("\n".join(tables))
sd='One clear outer-ring candidate in 45 ranked face-on galaxies (0/45 controls); census limits stated'
assert len(sd)<=120, len(sd)
entry=f"""---
id: {ID}
name: 'Roman deep fields: ring-galaxy census and its limits'
short_description: '{sd}'
claim: 'A frozen morphology-light pre-cut (F158 AB 18.0-23.0, S/N at least 15, extended, ellipticity at most 0.35, semimajor 0.70-3.0 arcsec, r50 at least 0.35 arcsec, nearest neighbour at least 2 arcsec; 407 + 1,557 + 3,675 parents in programs 1049, 1062 and 1084) ranked by size-for-magnitude residual, face-on window and brightness was pixel-inspected in multi-visit L3 coadds for every one of the top 15 per field (45 galaxies) plus an equal-size random control set from the same parents (45): 1 ring-clear (RG-1084-04, program 1084, a centred core inside a faint outer ring in F158 and F106), 2 resonance-ring, 0 collisional candidates in the ranked set against 0 ring-like in controls (1/45 vs 0/45 clear, 95 percent Wilson CI 0.0-8.9 and 0.0-8.0 percent; the 3-vs-0 ring-like split has a one-sided hypergeometric probability of about 0.12, so no population excess is claimed). The clear case has no SIMBAD object within 10 arcsec and no Skydex finding, and one NED/WISEA galaxy counterpart at the same position with no ring classification returned; it is reported as a ring-morphology candidate in a catalogued host, not as a newly discovered galaxy. Blind injections recover 6/6 strong synthetic rings (radii 1.2-1.8 arcsec) with 0/6 false positives in the second design version; the first design saturated and is retained as a failed design (0/6). This census is sensitive only to bright, large, face-on rings of the tested kind.'
claim_type: null-result
status: candidate
kind: ring-galaxy-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/rg-1084-04.webp
    label: 'RG-1084-04 (program 1084, frozen top-15): the sole ring-clear case - centred round core inside a faint diffuse outer ring with a gap, in F158 and F106'
  - src: findings/assets/{ID}/rg-1062-21.webp
    label: 'RG-1062-21 (program 1062): a resonance-ring case, elongated centre inside a faint outer pseudoring; not counted clear'
  - src: findings/assets/{ID}/rg-1084-10.webp
    label: 'RG-1084-10 (program 1084): a bright-star trail through the catalogue centre, representative of the artefact class (9 of 90 inspected stamps)'
  crosshair: false
  fov_arcsec: 9.96
  survey: auto
  blink_surveys: []
  scale_label: '9.96 arcsec across (181 pixels at 0.055 arcsec); asinh panels left/centre, linear F158 right'
  figure: null
  figure_caption: null
coords:
  ra_deg: 264.920845
  dec_deg: 73.023035
  epoch_mjd: null
identifiers:
- Roman J173941.0+730122.9
- WISEA J173941.01+730122.9
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Parent samples searched
  value: '407 + 1,557 + 3,675 sources in programs 1049, 1062, 1084'
  dim: 'F158 AB 18.0-23.0, S/N at least 15, extended, ellipticity at most 0.35, semimajor 0.70-3.0 arcsec, r50 at least 0.35 arcsec, nn at least 2 arcsec, at least 3 rows over at least 2 visits; pre-cut and ranking frozen before any cutout was viewed (rules file, amendment A1 count correction)'
- label: Pixel-inspected
  value: '90 of 90 rendered (45 frozen top-15 + 45 random controls, seed 20261212)'
  dim: 'multi-visit L3 F158 coadds (1-3 visits) plus F106 (1062, 1084) or F062 (1049) where covering; blind sheets plus zooms for every ring-like preliminary'
- label: Class counts, top-15 per field
  value: '1049: 0 clear, 1 resonance, 0 collisional, 14 spiral/disk, 0 artefact; 1062: 0, 1, 0, 13, 1; 1084: 1, 0, 0, 12, 2'
  dim: 'controls per field (clear, resonance, collisional, spiral/disk, artefact): 1049: 0, 0, 0, 14, 1; 1062: 0, 0, 0, 15, 0; 1084: 0, 0, 0, 10, 5'
- label: Clear-ring rates
  value: 'top-15 1/45 (95% CI 0.0-8.9%); controls 0/45 (0.0-8.0%); ring-like 3/45 vs 0/45 (hypergeometric p about 0.12)'
  dim: 'Wilson intervals; no population excess claimed at this size'
- label: Injection recovery (blind visual)
  value: 'v2 strong rings (radius 1.2-1.8 arcsec): 6/6 recovered, 0/6 smooth false positives; v1 (radius 0.6-1.1 arcsec, linear stretch): 0/6, failed design retained'
  dim: 'synthetic rings/disks in the same stamp format; sensitivity is to clear strong rings only'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP) and NED (IPAC TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'One clear outer ring in the ranked sample, none in controls; strong-ring sensitivity only'
  plot:
    mode: line
    x_label: Roman program (1049 COSMOS, 1062 EDFS/HLTDS, 1084 PFAC)
    y_label: Fraction ring-like (clear+resonance+collisional) among inspected stamps
    y_ref: 0.5
    series:
    - label: "Frozen top-15"
      color: "#257de0"
      points:
      - [1049, 0.067, 0.0]
      - [1062, 0.067, 0.0]
      - [1084, 0.067, 0.0]
    - label: "Random controls (15 per field)"
      color: "#f47230"
      points:
      - [1049, 0.0, 0.0]
      - [1062, 0.0, 0.0]
      - [1084, 0.0, 0.0]
reproduce:
  command: 'See attached code bundle and run_all.sh; 00_counts.py, 01_build.py, 02_stamps.py, 04_zoom.py, 05_summary.py, 07_inject.py, 07_inject_v2.py, 08_score_inject.py, 09_score_inject2.py and 03_checks.py rebuild the counts, ranking, stamps, zooms, classifications, injections and catalogue checks from the cached L3 catalogues and public L3 coadds.'
  data_inputs: 'Cached L3-cell L4 catalogues (read-only consolidated parents from the mergers search) and L3 coadd images by anonymous range requests; SIMBAD Harvard TAP and NED IPAC TAP cones; Skydex index via match.py (commit bc40040, no rebuild)'
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South / HLTDS) and 1084 (PFAC deep field), reusing read-only the consolidated F158 parent tables of the mergers search. The frozen pre-cut (rules file dated 2026-12-12, before ranking or any pixel inspection; step-zero catalogue counts preceded the freeze and no stamp had been viewed) is morphology-light by design: F158 AB 18.0-23.0, aperture S/N at least 15, pipeline-extended, ellipticity at most 0.35 (the face-on window a ring requires; the inverse of the edge-on dust-lane search), semimajor 0.70-3.0 arcsec, half-light radius at least 0.35 arcsec, nearest neighbour at least 2.0 arcsec, PSF-flag clean, at least 3 rows over at least 2 visits: 407 (1049), 1,557 (1062) and 3,675 (1084) parents. Ranking per field is 0.5 x percentile(size-for-magnitude residual of log semimajor in 0.5-mag bins) + 0.3 x percentile(-ellipticity) + 0.2 x percentile(-magnitude), greedy at 2 arcsec separation. The committed subset is the top 15 per field (45) plus an equal-size random control subset from the same parents (15 per field, seed 20261212, at least 2 arcsec from every top-15 source): 90 stamps, all rendered (181 px, 9.96 arcsec; up to 3 visit coadds per filter; F158 plus F106 in 1062/1084 and F062 in 1049 where covering). The size N was not expanded after seeing stamps.

This search is distinct from the dust-lane census (PR 823, edge-on systems), the mergers census (PR 741, disturbed/double-nucleus systems; no inspected position lies within 10 arcsec of a mergers clear position) and the size-outlier search (size-locus extremes with no ellipticity window). Ring galaxies are a known-object class, so catalogue checks below are part of the claim logic, not an afterthought.

## Visual classes and counts

Classes, frozen in the rules file: ring-clear (closed or near-closed annulus around a centred component, in F158 and not contradicted by a covering second filter), resonance-ring (annulus tied to a bar/spiral resonance pattern), collisional candidate (offset nucleus in an off-centre or spoke-bearing ring), spiral-or-disk (everything else that is a galaxy), and artefact/blend. Sheets were blind to rank and kind; every ring-like preliminary (21 cases) was re-inspected in zooms (asinh and faint-linear stretches, both filters) and the zoom decision is the recorded one.

Ranked top-15 counts: 1049 - 0 clear, 1 resonance, 0 collisional, 14 spiral/disk, 0 artefact; 1062 - 0, 1, 0, 13, 1; 1084 - 1, 0, 0, 12, 2. Controls: 1049 - 0, 0, 0, 14, 1; 1062 - 0, 0, 0, 15, 0; 1084 - 0, 0, 0, 10, 5. Totals: ranked 1 clear, 2 resonance, 0 collisional, 39 spiral/disk, 3 artefact; controls 0 ring-like of any class, 39 spiral/disk, 6 artefact. Clear rates are 1/45 ranked (95 percent Wilson CI 0.0-8.9 percent) and 0/45 controls (0.0-8.0 percent); the ring-like split (3/45 vs 0/45) has a one-sided hypergeometric probability of about 0.12 under the null of no ranked/control difference, so this census does not establish a population excess - it establishes one clear-ring case in the ranked sample and a measured zero in an equal-size blind control at this sensitivity. The radial ringiness statistic in the tables is bulge/core-dominated (its highest values fall on artefact stamps with an empty centre, and it is low for the clear case whose core is very bright), so it is reported as characterisation only; the visual class is the evidence. Artefacts are concentrated in 1084 controls (5/15) and include trail crossings, empty catalogue centres and one coverage edge; unlike the dust-lane ranking, the face-on window here does not select trail segments wholesale.

The sole clear case, RG-1084-04 (264.920845, +73.023035; F158 AB 18.01, semimajor 1.23 arcsec, ellipticity 0.041; 3 F158 and 3 F106 visit coadds), shows a centred round core inside a faint diffuse outer ring with a visible gap between core and ring in both filters at sheet and zoom stretches. Its ring radius is roughly 1.5-2 arcsec by eye from the stamp (zoom panels); no bar or spiral feeding pattern is resolved, which is why it is classed clear rather than resonance, but a resonance (outer-ring) origin cannot be excluded morphologically and the entry does not claim a collisional origin. The two resonance cases are RG-1049-17 (150.114568, +2.284850; diffuse outer annulus around a dark core in F158 and F062) and RG-1062-21 (59.320088, -49.571380; elongated centre inside a faint complete outer pseudoring in F158 and F106). No collisional candidate survives: the nearest interacting cases (a wrapping spiral arm in RG-1062-30 and a core-plus-companion pair in RG-1084-01) have no off-centre nucleus inside a ring.

## Controls, injections and sensitivity

Mirrored-stamp sanity: the 180-degree asymmetry statistic recomputed on left-right flipped F158 stamps agrees to at most 1.2e-07 (pass). The equal-size blind controls are the primary false-positive control: 0/45 ring-like calls, against 3/45 ranked. Blind synthetic injections in the same stamp format calibrate the eye: version 1 (ring radii 0.6-1.1 arcsec at the linear sheet stretch) saturated ring and smooth models alike to filled blobs and recovered 0/6 rings with 0/6 false positives - a failed design, retained and scored, not a sensitivity measurement (amendment A2). Version 2 (ring radii 1.2-1.8 arcsec, weaker centres, asinh display matching the zoom stretch) recovered 6/6 rings with 0/6 smooth-disk false positives, classified before the truth key was opened. The honest sensitivity statement is therefore narrow: this census would catch a clear, strong, large outer ring of the version-2 kind in a bright face-on parent, and it does not exclude small, faint, thin, or resonance rings at radii below about 1 arcsec, which the version-1 failure shows are lost at sheet stretch. Real rings (clumpy star-forming annuli, bars, inclination) are not the synthetic models; the injection numbers measure the classifier on this stamp format only.

## Known-object checks

Query paths were validated on a known ring galaxy first: SIMBAD (Harvard TAP) and NED (IPAC TAP) cones of 60 arcsec on NGC 4314 (185.632, +29.919) return rows through the same code paths (an earlier run used a wrong control right ascension and is recorded in the bundle as not checked by that control; the corrected control passes). At 10 arcsec on the three ring-like cases: RG-1084-04 returns no SIMBAD object and one NED object, WISEA J173941.01+730122.9, at the same position (offset under 0.1 arcsec; its NED physical-type field is blank); RG-1062-21 returns no SIMBAD object and three NED entries (WISEA J035716.71-493407.4, GALEXASC J035716.88-493411.6, WISEA J035716.82-493416.9); RG-1049-17 returns 25 SIMBAD catalogue galaxies (COSMOS2015/CANDELS/ZFOURGE-type entries, types G/EmG) and 14 NED catalogue entries, i.e. a catalogued host with no ring classification returned. No returned entry classifies any of the three as a ring galaxy. The Skydex index (match.py, 10 arcsec, all 90 positions) returns 19 table-level matches in 5 findings (bundled graded/catalogue tables of other entries) and no finding at any of the three ring-like positions. Dedupe against the mergers clear positions: 0 overlaps within 10 arcsec (nearest is over 20 arcmin away for the clear case). RG-1084-04 is therefore claimed only as a ring-morphology candidate in a host that is catalogued in NED/WISEA as a galaxy; if the coordinator requires a wholly uncatalogued host, the claim reduces to the census limits (1 clear in 45 ranked, 0 in 45 controls) with no candidate. Per-object checks queried 2026-12-12.

## Latent-image statement

Every stamp combines L3 coadds from 1-3 visits per filter (visit counts tabulated per stamp; the clear case uses 3 F158 and 3 F106 visit coadds). A morphology claim on multi-visit coadds does not rest on a single exposure, so the latent/persistence test for single-visit sources is inapplicable here; no candidate rests on one visit alone.

## What was not checked

- Sources outside the frozen parent: fainter than AB 23.0, semimajor below 0.70 or above 3.0 arcsec, ellipticity above 0.35 (inclined rings), sources with a neighbour inside 2 arcsec, and fields other than 1049/1062/1084. The other 5,639 - 90 parent sources were not pixel-inspected.
- Small or faint rings: injection version 1 shows rings at radii 0.6-1.1 arcsec are not recovered at the linear sheet stretch in this format; only strong version-2 rings (radii 1.2-1.8 arcsec) are demonstrated recovered. The zoom pass mitigates this for ring-like prelimaries but is not a completeness measurement.
- Resonance versus collisional origin for the clear case (no bar, spokes or offset nucleus is resolved; either origin is consistent with the stamps), and any ring that appears only in a filter not covering these cells.
- Redshifts (none in the catalogues used; the NED cone query returned no redshift for the clear case and a by-name NED type query timed out at the 60-second TAP sync limit - recorded here rather than as a pass), VizieR, and a rebuilt Skydex index (match.py only, at the commit recorded in the tables).

## Reproduce

The attached bundle has the step-zero counter, builder/ranker, stamp and zoom renderers, the classification summary, the check script, both injection versions with scored trials, the rules file with amendments A1-A2, and the output tables (all 90 classifications with pixel statistics, catalogue checks and injection scores). `run_all.sh` lists the commands in order.
"""
open("%s/%s.md"%(OUT,ID),"w").write(entry)
print("entry chars",len(entry),"short_description",len(sd))
