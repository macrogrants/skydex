"""Build muse_spiral census entry, example cutouts (webp<=150KB) and tables bundle.
usage: 07_make_entry.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ID="roman-commissioning-grand-design-spiral-census-limits"
OUT="skydex/muse_spiral/%s"%ID; os.makedirs(OUT,exist_ok=True)
D=pd.read_csv("work/muse_spiral/verdicts_all.csv"); F=pd.read_csv("work/muse_spiral/fractions.csv")
HALF=90
def make_webp(code,outname):
    z=np.load("work/muse_spiral/stamps/%s.npz"%code)
    fig,axes=plt.subplots(1,3,figsize=(12,4))
    fig.suptitle(code,fontsize=11)
    for ax,key in zip(axes[:2],["s_f158","s_f106" if "s_f106" in z else "s_f062"]):
        a=z[key]; sg=1.4826*np.nanmedian(np.abs(a-np.nanmedian(a)))
        ax.imshow(np.arcsinh(np.clip(a,-5*sg,None)/(3*sg)),origin="lower",cmap="gray_r",vmin=-0.7,vmax=2.6,interpolation="nearest")
        ax.set_title("%s %s"%(code,key[2:].upper()),fontsize=10); ax.set_xticks([]); ax.set_yticks([])
        ax.add_patch(plt.Circle((HALF,HALF),0.4/0.055,fill=False,color="tab:red",lw=1))
    a=z["s_f158"]; sg=1.4826*np.nanmedian(np.abs(a-np.nanmedian(a)))
    axes[2].imshow(a,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=10*sg,interpolation="nearest")
    axes[2].set_title("%s F158 linear"%code,fontsize=10); axes[2].set_xticks([]); axes[2].set_yticks([])
    tmp="work/muse_spiral/tmp_%s.png"%code
    fig.tight_layout(); fig.savefig(tmp,dpi=110); plt.close(fig)
    im=Image.open(tmp).convert("RGB"); im.thumbnail((1000,1000))
    dst="%s/%s.webp"%(OUT,outname); im.save(dst,"WEBP",quality=78)
    sz=os.path.getsize(dst); print(outname,sz); assert sz<=150000,sz
make_webp("SP-1049-09","sp-1049-09"); make_webp("SP-1049-30","sp-1049-30"); make_webp("SP-1049-35","sp-1049-35")
def fr(g):
    r=F[F.group==g].iloc[0]; return r
top,ctl,allr=fr("top_all"),fr("control_all"),fr("all_inspected")
tables=[]
cols=[c for c in ["code","prog","kind","ra","dec","m158","colour_mag","colour_filt","ellipticity","semimajor","r50","nn_distance","nvis158","nvis106","nvis062","A","S","m2pow","class","gd_confidence","bar_apparent","ring_apparent","notes"] if c in D.columns]
tables.append("### verdicts_all.csv (all 105 inspected, with pixstats)\n"+D[cols].to_csv(index=False))
tables.append("### fractions.csv\n"+F.to_csv(index=False))
tables.append("### summary.txt\n"+open("work/muse_spiral/summary.txt").read())
tables.append("### counts.json (step-zero frozen parent counts)\n"+open("work/muse_spiral/counts.json").read())
tables.append("### inject scored (blind classes recorded before truth opened)\n"+open("work/muse_spiral/inject/summary.txt").read()+"\n"+open("work/muse_spiral/inject/scored.csv").read())
tables.append("### simbad_matches.csv (GD cases; M51 control in checks_log)\n"+open("work/muse_spiral/simbad_matches.csv").read())
tables.append("### checks_log.txt\n"+open("work/muse_spiral/checks_log.txt").read())
open("%s/tables.txt"%OUT,"w").write("\n".join(tables))
sd="Grand-design clear in 3 of 60 top-ranked face-on galaxies, 0 of 45 matched controls; blind tests done"
assert len(sd)<=120, len(sd)
entry=f"""---
id: {ID}
name: 'Roman deep fields: grand-design spiral census and its limits'
short_description: '{sd}'
claim: 'A frozen pixel census of bright, extended, face-on-ish F158 sources in the Roman commissioning deep fields 1049 (COSMOS), 1062 (EDFS) and 1084 (PFAC) measures how many inspected galaxies show a clear two-arm grand-design spiral pattern. The parent sample (AB 18.0-23.0, S/N at least 20, extended, ellipticity at most 0.40, semimajor 0.80-3.0 arcsec, half-light radius at least 0.35 arcsec, nearest neighbour at least 3 arcsec; 170 + 710 + 1,679 sources) was ranked before any pixel was viewed by a detectability proxy (size, brightness, S/N, face-on-ness; no arm information), and every one of the top 20 per field (60 galaxies) plus 15 magnitude/size-matched controls per field from the same parent (45) was classified blind in multi-visit L3 F158 coadds and a second filter (F062 in 1049, F106 in 1062/1084). Clear grand-design two-arm systems: 3 of 60 top-ranked (5.0 percent, 95 percent Wilson interval 1.7-13.7 percent), all in program 1049, and 0 of 45 controls (0-7.9 percent); pooled inspected rate 3 of 105 (2.9 percent, 1.0-8.1 percent). Two further top-ranked systems are grand-design marginal, none is multi-arm in the final zoom-verified classes, and the remaining inspected galaxies are flocculent (23), smooth/disks without resolvable arms (65), or artefact/blend dominated (12). Blind synthetic injections in the same stamp format recover 6 of 6 strong two-arm models as clear with 0 of 6 smooth false positives, but 2 of 3 three-arm models are called grand-design, so the clear class can absorb multi-arm systems with one dominant pair. The fractions apply only to this bright (inspected m158 about 18.0-18.6), large, face-on-ish ranked subset, not to the full parent population or to faint or inclined galaxies.'
claim_type: measurement
status: candidate
kind: grand-design-spiral-census-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/sp-1049-09.webp
    label: 'SP-1049-09 (program 1049, frozen top-20, grand-design clear): S-shaped two-arm pattern around a central bar in F158 (left, right) and F062 (centre)'
  - src: findings/assets/{ID}/sp-1049-30.webp
    label: 'SP-1049-30 (program 1049, grand-design clear): NW and SE arms in F158 and F062, zoom-verified'
  - src: findings/assets/{ID}/sp-1049-35.webp
    label: 'SP-1049-35 (program 1049, grand-design clear): NW/SE two-arm both filters; independently graded spiral with long arm in the published lens search table'
  crosshair: false
  fov_arcsec: 9.96
  scale_label: '9.96 arcsec across (181 pixels at 0.055 arcsec); asinh F158 left, second filter centre, linear F158 right'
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
  value: '170 + 710 + 1,679 sources in programs 1049, 1062, 1084'
  dim: 'F158 AB 18.0-23.0, S/N at least 20, extended, ellipticity at most 0.40, semimajor 0.80-3.0 arcsec, r50 at least 0.35 arcsec, nn at least 3 arcsec, at least 3 rows over at least 2 visits; cuts, ranking and cap frozen 2026-12-12 before any ranked pixel was viewed (amendments A1-A2 are pre-pixel catalogue/reporting corrections)'
- label: Pixel-inspected
  value: '105 of 105 rendered and classified (60 frozen top-20 + 45 matched controls, seed 20261212)'
  dim: '181 px multi-visit L3 F158 coadds (mostly 2-3 visits) plus F062 (1049) or F106 (1062/1084) where covering; blind sheets, then centre zooms for all 12 grand-design/multi-arm prelims (zoom decision recorded)'
- label: Grand-design clear rates
  value: 'top-20 3/60 = 5.0% (95% CI 1.7-13.7%); controls 0/45 (0-7.9%); pooled 3/105 = 2.9% (1.0-8.1%)'
  dim: 'Wilson intervals. All 3 clear and both marginal cases are top-ranked; all clear cases are in 1049. Top-vs-control is a detectability contrast at matched magnitude/size, not a population excess claim'
- label: Class counts (all 105)
  value: 'grand-design clear 3, marginal 2, multi-arm 0, flocculent 23, smooth 65, artefact/blend 12'
  dim: 'per field top: 1049 clear 3 marginal 1 flocculent 6 smooth 8 artefact 2; 1062 clear 0 marginal 1 flocculent 2 smooth 14 artefact 3; 1084 clear 0 marginal 0 flocculent 6 smooth 12 artefact 2'
- label: Injection recovery (blind visual)
  value: 'synthetic two-arm 6/6 clear; smooth 0/6 called grand-design; multi-arm 2/3 called grand-design; flocculent 1/3 called flocculent (2/3 smooth)'
  dim: '18 synthetic stamps classified before the truth key was opened; strong synthetic arms only - weaker or patchier real arms are recovered less completely, and the clear class can absorb three-arm systems with one dominant pair'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Grand-design clear: 3/60 top-ranked, 0/45 matched controls'
  plot:
    mode: line
    x_label: Synthetic stamp class (0 = two-arm model, 1 = smooth model)
    y_label: Fraction called grand-design (clear for two-arm; any for smooth)
    y_ref: 0.5
    series:
    - label: "Blind visual injection trials (6 per class)"
      color: "#257de0"
      points:
      - [0, 1.0, 0.0]
      - [1, 0.0, 0.0]
reproduce:
  command: 'See attached code bundle and run_all.sh; the manual blind classification step is documented in run_all.sh and the verdict table is bundled verbatim.'
  data_inputs: 'Cached L3-cell L4 catalogues (read-only consolidated parents from the mergers search) and L3 coadd images by anonymous range requests; SIMBAD Harvard TAP cones; Skydex index via match.py'
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South / HLTDS) and 1084 (PFAC), reusing read-only the consolidated F158 parent tables of the mergers search. The frozen parent cuts (rules file dated 2026-12-12, before ranking or any pixel inspection) are AB 18.0-23.0, aperture S/N at least 20, pipeline-extended, ellipticity at most 0.40 (face-on-ish; the edge-on domain is the dust-lane search, PR 823), semimajor 0.80-3.0 arcsec, half-light radius at least 0.35 arcsec, nearest neighbour at least 3 arcsec, PSF-flag clean, and at least 3 rows over at least 2 visits: 170 (1049), 710 (1062) and 1,679 (1084) parents. The ranking score per field is 0.35 x percentile(log semimajor) + 0.25 x percentile(-magnitude) + 0.25 x percentile(log S/N) + 0.15 x percentile(-ellipticity) - a detectability proxy containing no arm information, because the parent schema has no arm, position-angle or asymmetry column. The committed subset is the top 20 per field plus 15 controls per field matched greedily to the top 20 in magnitude and size from the same parent (seed 20261212): 105 stamps, all rendered (181 px, 9.96 arcsec; up to 3 visit coadds per filter; F158 plus F062 in 1049 and F106 in 1062/1084 where covering) and all classified blind (sheets carry only a code and field).

This is a census and per-object verdict table, not a discovery claim: the three clear grand-design systems are catalogued galaxies (SIMBAD COSMOS2015/COSMOS2020 counterparts in 1049; see checks below), reported as cases in the inspected sample. Boundaries: the dust-lane census (PR 823) is the ellipticity at least 0.60 edge-on complement; the ring-galaxy search (in progress) claims closed annuli - four of the five grand-design cases here are also ring-search targets and are reported there only if an annulus is judged, not for their arms; the bar-fraction search (in progress) claims central bars - bars are recorded here only as a secondary flag (present in SP-1049-09, SP-1049-30 and SP-1062-09). No inspected position lies within 10 arcsec of a mergers clear position.

## Visual classes and fractions

Classes, frozen in the rules file: grand_design_2arm (exactly two dominant continuous arms, roughly opposite; a clear/marginal confidence flag is recorded and only clear counts in the headline numerator), multi_arm (three or more continuous arms), flocculent (patchy fragmented segments, no dominant continuous pattern), smooth (no resolvable arm pattern), artefact_blend (spikes, trails, coverage edges, or pair superpositions dominating the morphology). Twelve prelim grand-design/multi-arm cases were re-judged in centre zooms (bright and faint stretches, both filters); the zoom decision is the recorded one, and it downgraded seven prelims (to flocculent or smooth).

Final counts over all 105 inspected: grand-design clear 3, marginal 2, multi-arm 0, flocculent 23, smooth 65, artefact/blend 12. Headline rates (Wilson 95 percent intervals): top-20 pooled 3/60 = 5.0 percent (1.7-13.7); matched controls 0/45 (0-7.9); all inspected 3/105 = 2.9 percent (1.0-8.1). Including the 2 marginal cases, the top-20 grand-design (any confidence) rate is 5/60 = 8.3 percent. Per field (top-20): 1049 clear 3/20 (5-36 percent), marginal 1; 1062 clear 0/20 (0-16 percent), marginal 1; 1084 clear 0/20 (0-16 percent), marginal 0. Controls have no grand-design case in any field (0/15 each, upper limit about 20 percent per field). The control contrast is consistent with a detectability effect (the ranking selects larger, brighter, higher-S/N, more face-on disks at matched magnitude/size in controls) and with small-number statistics; it is not evidence for an arm-pattern excess in the ranked sample, and no fraction is extrapolated to the full parent population.

Versus magnitude (inspected tertiles of m158, edges 18.093 and 18.184 - the ranked sample is concentrated at AB 18.0-18.6, an explicit narrow lever arm): clear fractions are 1/35, 2/35 and 0/35 in the bright, middle and faint tertiles respectively (any-confidence grand-design 1/35, 3/35, 1/35); all intervals overlap broadly, so no magnitude trend is established within this bright range. Versus colour (aperture-consistent catalogue colour, second filter F062 in 1049 / F106 elsewhere; tertiles computed within each field and pooled by membership; 99 of 105 have a colour): clear fractions are 0/33 (blue tertile), 2/33 (middle) and 1/33 (red), any-confidence 1/33, 3/33, 1/33 - again no established trend, and the colour lever mixes filters by field. Versus ellipticity (inclination caveat): clear fractions are 2/44 at ellipticity at most 0.20 and 1/61 at 0.20-0.40 (any-confidence 3/44 and 2/61); arm completeness is expected to fall toward the ellipticity limit, and nothing here measures spirals at higher inclination.

The field pattern deserves its stated caveat: all three clear cases are in 1049, the only field whose second filter is F062 (0.62 micron), where young-star arm contrast is stronger than in F106 (1.06 micron) used in 1062/1084. F158 (primary, all fields) shows the same arms in the three clear cases, so the F062 advantage is one of detectability at the margin, not creation of the pattern; nevertheless the per-field rates are not directly comparable at the few-percent level, and 1084's zero clear rate (upper limit 16 percent in its top-20) does not exclude a 1049-like rate there.

## Controls, injections and sensitivity

Mirrored-stamp sanity: the 180-degree asymmetry statistic recomputed on left-right flipped F158 stamps agrees to at most 1.8e-07 (pass; required below 1e-6). The matched controls (above) measure the bulk grand-design rate at matched magnitude/size: 0/45 clear and 0/45 of any confidence. Blind synthetic injections (18 stamps, same format, classified before the truth key was opened) calibrate the eye: strong two-arm logarithmic-spiral models 6/6 called grand-design clear; smooth exponential disks 0/6 called grand-design (the classifier false-positive rate on smooth disks in this format); three-arm models only 1/3 called multi-arm, with 2/3 called grand-design (one clear, one marginal) - so some real multi-arm systems with one dominant pair will enter the clear class, and the clear fraction is an upper envelope for strict two-arm systems at that contamination level; flocculent blob models 1/3 called flocculent and 2/3 smooth (their clumps fall below the visible threshold at these amplitudes on smooth disks). Sensitivity is therefore to clear, coherent, fairly strong arm patterns in bright large face-on disks; faint, patchy or low-contrast arms - exactly the flocculent population counted here (23 cases) - are classified by their visible fragments and their true incidence is not measured.

## Known-object checks

SIMBAD (Harvard TAP) control cone first: a 60 arcsec cone on M51 (NGC 5194) returns rows through the same code path (quantity recorded in the bundled log), so the cones below are checked, not assumed. Ten-arcsec cones on the five grand-design cases (clear and marginal): the four 1049 cases return COSMOS2015/COSMOS2020 galaxy counterparts (types G; no morphological spiral classification in the returned rows), and SP-1062-09 returns no SIMBAD object within 10 arcsec. None of the five is claimed as a discovery; all are reported as previously catalogued galaxies where a counterpart exists. The Skydex index (match.py, 10 arcsec, commit noted in the bundled log) returns only table-level rows for these positions: galaxy control-sample tables of the close-quasar-pair search and, for SP-1049-35, a row of the published lens search graded table - independently graded there as spiral with long arm (not a lens), which corroborates the arm classification for that case. NED and VizieR were not queried. Four of the five grand-design cases coincide exactly with targets of the in-progress ring-galaxy search (same face-on parent pool); zero coincide within 10 arcsec with bar-fraction-search top-30 targets or with mergers clear positions.

## Latent-image statement

Every stamp combines L3 coadds from 1-3 visits (visit counts per stamp are tabulated; the grand-design cases rest on 2-3 F158 visits). A morphology verdict on a multi-visit coadd does not rest on a single exposure, so the latent/persistence test for single-visit sources is inapplicable here; no grand-design clear case rests on one visit alone.

## What was not checked

- Sources below the frozen top-20 per field (other than the matched controls), fainter than the inspected AB 18.0-18.6 range, smaller than 0.80 arcsec semimajor, with ellipticity above 0.40 (inclined disks, the dust-lane domain), and fields other than 1049/1062/1084. No fraction is claimed for the full parent populations (170/710/1,679), which are dominated by fainter and smaller galaxies than the inspected subset.
- Weak, patchy or low-contrast arms: injection flocculent trials show most synthetic clump patterns at these amplitudes are called smooth, so the flocculent count (23) is a visible-fragment count, not a true flocculent incidence.
- Multi-arm systems with one dominant pair: 2 of 3 synthetic three-arm models entered the grand-design class, so strict two-arm purity is limited at that level.
- Redshifts (none in the catalogues used), NED, VizieR, and any arm pattern visible only in a filter not covering these cells (F062 is available only in 1049, F106 only in 1062/1084 for this sample). Per-field clear rates are therefore not directly comparable at the few-percent level.
- The seven prelim grand-design/multi-arm cases downgraded at zoom were mostly large galaxies whose faint outer arms lie outside the +-2.31 arcsec zoom crop; their downgrade rests on the absence of a dominant pair at both scales and is recorded case by case in the bundled verdict table.

## Reproduce

The attached bundle has the step-zero counter, builder/ranker with matched controls and catalogue colours, stamp and zoom renderers, the blind injection generator and scored trials, the summary/fraction script, the catalogue-check script, the dated rules file with amendments A1-A2, and the output tables (all 105 verdicts with pixel statistics per object, fractions by field/magnitude/colour/ellipticity, catalogue checks and injection scores). run_all.sh lists the commands in order, including the manual blind-classification step, which is documented rather than regenerated.
"""
open("%s/%s.md"%(OUT,ID),"w").write(entry)
print("entry written, short_description chars",len(sd))
