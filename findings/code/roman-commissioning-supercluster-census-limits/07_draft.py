import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Draft the scoped census/limits entry + webp figures + tables bundle.
House three-name credit. usage: 07_draft.py"""
import json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from PIL import Image
ID="roman-commissioning-supercluster-census-limits"
SRC=f"skydex/muse_superclusters/{ID}"
os.makedirs(SRC,exist_ok=True)
S={}; C={}
for prog in ["1049","1062","1084"]:
    S[prog]=json.load(open(f"work/muse_superclusters/census_{prog}.json"))
    C[prog]=json.load(open(f"work/muse_superclusters/controls_{prog}.json"))
rows=[]; regs=[]
for prog in ["1049","1062","1084"]:
    s=S[prog]; c=C[prog]; f=s["full"]; b=s["brightlim"]
    rows.append(dict(prog=prog,n_parent=s["n_parent"],eligible=s["eligible"],total_centres=s["total_centres"],
        Nmed_full=f["Nmed"],Nmed_boot_sd=f["Nmed_boot_sd"],n_super_full=f["n_super"],super_frac_full=f["super_frac"],
        n_regions_full=len(f["regions"]),n_excessgal_full=f["mag"]["n"],
        Nmed_bright=b["Nmed"],n_super_bright=b["n_super"],super_frac_bright=b["super_frac"],
        n_regions_bright=len(b["regions"]),n_excessgal_bright=b["mag"]["n"],
        uniform_frac_mean=c["uniform"]["super_frac_mean"],uniform_frac_sd=c["uniform"]["super_frac_sd"],
        uniform_n_mean=c["uniform"]["n_super_mean"],uniform_n_sd=c["uniform"]["n_super_sd"],
        stratified_frac_mean=c["stratified"]["super_frac_mean"],stratified_frac_sd=c["stratified"]["super_frac_sd"],
        stratified_n_mean=c["stratified"]["n_super_mean"],stratified_n_sd=c["stratified"]["n_super_sd"],
        median_m_excess=f["mag"].get("median_m"),median_m_field=f["mag"].get("field_median_m")))
    for r in f["regions"]: regs.append(dict(prog=prog,limit="full",**r))
    for r in b["regions"]: regs.append(dict(prog=prog,limit="bright_mle22",**r))
CS=pd.DataFrame(rows); CS.to_csv("work/muse_superclusters/centres_summary.csv",index=False)
RG=pd.DataFrame(regs); RG.to_csv("work/muse_superclusters/regions_all.csv",index=False)
try: RI=pd.read_csv("work/muse_superclusters/region_inventory.csv")
except Exception: RI=pd.DataFrame()
try: INV=pd.read_csv("work/muse_superclusters/cluster_inventory.csv")
except Exception: INV=pd.DataFrame()
try: PL=pd.read_csv("work/muse_superclusters/planted_summary.csv")
except Exception: PL=pd.DataFrame()
def webp(png,out,maxkb=145):
    im=Image.open(png).convert("RGB")
    for q in (82,70,58,46,36):
        im.save(out,method=6,quality=q)
        if os.path.getsize(out)<=maxkb*1000: break
    print(out,os.path.getsize(out))
for prog in ["1049","1062","1084"]:
    webp(f"work/muse_superclusters/figs/density_{prog}.png",f"{SRC}/density_{prog}.webp")
webp("work/muse_superclusters/figs/controls_superfrac.png",f"{SRC}/controls_superfrac.webp")
def pct(x): return "%.1f%%"%(100*x)
def crow(p): return CS[CS.prog==p].iloc[0]
def region_rows():
    out=[]
    for r in regs:
        if r["limit"]!="full": continue
        out.append("| %s | %d | %.5f | %.5f | %d | %.2f | %.2f | %d |"%(r["prog"],r["region_id"],r["centre_ra"],r["centre_dec"],r["n_cells"],r["mean_ratio"],r["max_ratio"],r["n_gal_union"]))
    return "\n".join(out) if out else "| (none) | | | | | | | |"
def inventory_rows():
    out=[]
    if len(RI):
        for r in RI.itertuples(index=False):
            out.append("| %s | %d | %d | %s | %d | %s |"%(r.prog,r.region_id,r.n_verified_inside,r.verified_names if str(r.verified_names)!="nan" else "",r.n_unverified_inside,r.unverified_classes if str(r.unverified_classes)!="nan" else ""))
    inside=INV[INV.inside_reported_region==True] if len(INV) else INV
    for r in inside.itertuples(index=False):
        out.append("INSIDE %s %s ra=%.5f dec=%.5f status=%s dist_to_region=%.1f arcmin region=%s"%(r.prog,r.source,r.ra,r.dec,r.status,r.dist_to_nearest_region_cell_arcmin,r.region_id))
    return "\n".join(out) if out else "(no verified or unverified cluster centre inside any reported region)"
def planted_rows():
    if not len(PL): return "(not run)"
    return "\n".join("| %s | %.1f | %.2f |"%(r.prog,r.frac,r.recovery_frac) for r in PL.itertuples(index=False))

def sens_table():
    try:
        lines=["## Sensitivity scale R=10 arcmin (Amendment A1)","","The primary 20-arcmin census above is unchanged. Because the fields are only 66-102 arcmin wide, a 40-arcmin-diameter disc with >=90% coverage leaves very few eligible centres (81/73/13 in 1049/1062/1084 at R=20). The identical pipeline at R=10 arcmin (20 arcmin diameter; threshold, eligibility, controls x20, planted test and inventory unchanged) gives:","","| field | eligible | real super frac (cells) | uniform x20 | depth-stratified x20 | regions>=5 |","|---|---|---|---|---|---|"]
        for prog in ["1049","1062","1084"]:
            s=json.load(open(f"work/muse_superclusters/census_{prog}_R10.json")); c=json.load(open(f"work/muse_superclusters/controls_{prog}_R10.json")); f=s["full"]
            lines.append("| %s | %d | %s (%d) | %s +/-%s | %s +/-%s | %d |"%(prog,s["eligible"],pct(f["super_frac"]),f["n_super"],pct(c["uniform"]["super_frac_mean"]),pct(c["uniform"]["super_frac_sd"]),pct(c["stratified"]["super_frac_mean"]),pct(c["stratified"]["super_frac_sd"]),len(f["regions"])))
        try:
            ri=pd.read_csv("work/muse_superclusters/region_inventory_R10.csv")
            for r in ri.itertuples(index=False):
                lines.append("R10 region %s %s centre (%.5f,%.5f) cells=%d verified_inside=%d (%s) unverified_inside=%d (%s)"%(r.prog,r.region_id,r.centre_ra,r.centre_dec,r.n_cells,r.n_verified_inside,r.verified_names if str(r.verified_names)!="nan" else "",r.n_unverified_inside,r.unverified_classes if str(r.unverified_classes)!="nan" else ""))
        except Exception:
            pass
        try:
            pl=pd.read_csv("work/muse_superclusters/planted_summary_R10.csv")
            lines.append("R10 planted recovery: "+", ".join("%s x%.1f=%.2f"%(r.prog,r.frac,r.recovery_frac) for r in pl.itertuples(index=False)))
        except Exception:
            pass
        lines.append("")
        return "\n".join(lines)
    except Exception as e:
        return "## Sensitivity scale R=10 arcmin (Amendment A1)\n\n(not available: %s)\n"%(e,)

claim=("A frozen algorithmic census of degree-scale projected overdensities in Roman commissioning programs "
 "1049 (COSMOS), 1062 (EDFS) and 1084 (PFAC) finds 20-arcmin apertures at or above 140 percent of the field median "
 "projected galaxy density covering %s, %s and %s of eligible centres. Against depth-stratified shuffled-position "
 "controls (identical pipeline) the corresponding fractions are %s, %s and %s; against uniform shuffles %s, %s and %s. "
 "Most sources have no redshift, so these are 2D projected overdensities along the line of sight, NOT 3D superclusters, "
 "and no new supercluster is claimed from projected density alone. Any excess region is reported only with a read-only "
 "inventory of already-known or already-classified cluster centres inside it (reach-through), below.")%(
 pct(crow("1049").super_frac_full),pct(crow("1062").super_frac_full),pct(crow("1084").super_frac_full),
 pct(crow("1049").stratified_frac_mean),pct(crow("1062").stratified_frac_mean),pct(crow("1084").stratified_frac_mean),
 pct(crow("1049").uniform_frac_mean),pct(crow("1062").uniform_frac_mean),pct(crow("1084").uniform_frac_mean))
real_pts=",".join("[%d,%.4f]"%(i+1,CS.super_frac_full.iloc[i]) for i in range(3))
strat_pts=",".join("[%d,%.4f]"%(i+1,CS.stratified_frac_mean.iloc[i]) for i in range(3))
summary_rows=""
for p in ["1049","1062","1084"]:
    r=crow(p)
    summary_rows+="- label: \"%s super-threshold fraction, real vs controls\"\n  value: \"%s real vs %s depth-stratified shuffle\"\n  dim: \"R=20 arcmin, 1.40x median (Nmed=%.1f); %d of %d eligible centres; %d regions>=5 cells; %d excess-union galaxies\"\n"%(
        p,pct(r.super_frac_full),pct(r.stratified_frac_mean),r.Nmed_full,int(r.n_super_full),int(r.eligible),int(r.n_regions_full),int(r.n_excessgal_full))
txt=f"""---
id: {ID}
name: "Roman deep fields (1049, 1062, 1084): degree-scale projected-overdensity (supercluster-aperture) census and its limits"
short_description: "Degree-scale projected-overdensity census in three Roman fields vs shuffled controls; caveat central"
claim: "{claim}"
claim_type: null-result
status: candidate
kind: supercluster-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: null
  cutouts:
  - src: findings/assets/{ID}/density_1049.webp
    label: "1049 COSMOS projected density ratio in 20-arcmin apertures (left) and depth-qualified coverage (right); red contours mark super-threshold apertures (>=1.40x median); gold stars are verified (SIMBAD-matched) cluster centres and white x are unverified pixel-classified centres from the clusters search. 2D only."
  - src: findings/assets/{ID}/density_1062.webp
    label: "1062 EDFS same cuts and symbols as 1049."
  - src: findings/assets/{ID}/density_1084.webp
    label: "1084 PFAC same cuts and symbols as 1049."
  - src: findings/assets/{ID}/controls_superfrac.webp
    label: "Super-threshold fraction of eligible centres: real (blue) vs uniform-position shuffle and depth-stratified shuffle (20 each, error bars shuffle sd), identical pipeline."
  crosshair: false
  fov_arcsec: 600
  scale_label: "Density maps span the full field bounding boxes in tangent-plane arcmin"
  figure: findings/assets/{ID}/controls_superfrac.webp
  figure_caption: "Real vs shuffled super-threshold fractions. The depth-stratified shuffle preserves mosaic depth steps, so an excess over it is the conservative headline; an excess only over the uniform shuffle is not claimed as structure."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1049, 1062, 1084
summary_rows:
{summary_rows}- label: "Member inventory"
  value: "Verified/unverified cluster centres inside reported excess regions are listed in the text and tables; no new supercluster is claimed from projected density alone"
  dim: "Read-only reuse of muse_clusters centres (PR700); latent-image test not applicable (multi-visit coadd census, no single-date source)"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084 (L3 sky-cell L4 catalogues)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Degree-scale projected overdensity: real vs depth-stratified super fractions are {pct(crow("1049").super_frac_full)} vs {pct(crow("1049").stratified_frac_mean)} (1049), {pct(crow("1062").super_frac_full)} vs {pct(crow("1062").stratified_frac_mean)} (1062), {pct(crow("1084").super_frac_full)} vs {pct(crow("1084").stratified_frac_mean)} (1084)"
  plot:
    mode: scatter
    x_label: Field (1049, 1062, 1084 as 1, 2, 3)
    y_label: Super-threshold fraction of eligible centres
    series: [{{"label":"real","points":[{real_pts}]}},{{"label":"depth-stratified shuffle mean","points":[{strat_pts}]}}]
reproduce:
  command: "See attached scripts and run_all.sh in the attached code bundle; they rebuild every table from the cached L3 sky-cell metadata and the muse_mergers parent sample (read-only), plus the read-only muse_clusters centre lists for the inventory."
  files:
  - path: findings/code/{ID}/01_census.py
    label: attached file 01_census.py
  - path: findings/code/{ID}/02_controls.py
    label: attached file 02_controls.py
  - path: findings/code/{ID}/03_figs.py
    label: attached file 03_figs.py
  - path: findings/code/{ID}/04_planted.py
    label: attached file 04_planted.py
  - path: findings/code/{ID}/05_inventory.py
    label: attached file 05_inventory.py
  - path: findings/code/{ID}/06_summary.py
    label: attached file 06_summary.py
  - path: findings/code/{ID}/07_draft.py
    label: attached file 07_draft.py
  - path: findings/code/{ID}/sclib.py
    label: attached file sclib.py
  - path: findings/code/{ID}/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/{ID}/run_all_gated.sh
    label: attached file run_all_gated.sh
  - path: findings/code/{ID}/run_R10_gated.sh
    label: attached file run_R10_gated.sh
  - path: findings/code/{ID}/RULES.md
    label: attached file RULES.md
  - path: findings/code/{ID}/tables.txt
    label: attached file tables.txt
  - path: findings/code/{ID}/summary.txt
    label: attached file summary.txt
  - path: findings/code/{ID}/centres_summary.csv
    label: attached file centres_summary.csv
  - path: findings/code/{ID}/regions_all.csv
    label: attached file regions_all.csv
  - path: findings/code/{ID}/region_inventory.csv
    label: attached file region_inventory.csv
  - path: findings/code/{ID}/cluster_inventory.csv
    label: attached file cluster_inventory.csv
  - path: findings/code/{ID}/planted_summary.csv
    label: attached file planted_summary.csv
---
## What was searched

This is a degree-scale projected-overdensity census in Roman commissioning programs 1049 (COSMOS), 1062 (EDFS/HLTDS demo) and 1084 (PFAC deep field). It is distinct in scale and sign from its neighbours: the wave-1 red-sequence cluster search (PR700) tested 90-arcsec apertures for single systems, and the wave-6 void census (PR851) tested 4-arcmin apertures for underdensities. Here the question is the inverse of the void census at ten times its diameter: where are the large sky areas with at least 40 percent more catalogued galaxies than the field median projected density at 20-arcmin radius, and do those areas survive controls for coverage and depth? No supercluster entry existed in the Skydex index checked before the rules were frozen (2026-12-12; index commit bc40040bc20dd6038abe8e65b5ea01042d4f53dc, 657 findings, not rebuilt).

## The projection caveat (central, not a footnote)

Most sources in these catalogues have NO redshift. A "supercluster" here is therefore defined purely algorithmically on the sky: a 20-arcmin aperture whose projected galaxy count is at least 1.40 times the field median. Such an aperture is a line-of-sight overdensity integrated over all redshifts. It is NOT a 3D supercluster, it has no distance, and it must not be read as one. A real large-scale complex, a chance stack of unrelated clusters and filaments along the line of sight, and a depth step in the mosaic can all produce the same 2D signature; the controls below separate the third of these from the first two only partly, and do not separate the first from the second at all. For that reason NO new supercluster is claimed anywhere in this entry, whatever the density maps show. Where an excess region contains already-known clusters, the wording is only that the projected excess region reaches those known systems; the galaxies and clusters in these apertures are catalogued objects in dense projected sky, not new objects. The measurement is the census itself (counts, areas and density ratios versus controls, plus the member inventory).

## Sample and frozen definition

Galaxies are the consolidated extended-source parent sample of muse_mergers (read-only reuse, exactly the void-census sample): F158 magnitude 18.0 to 24.0, median aperture S/N at least 8, median extended fraction above 0.5, semimajor and half-light radius at least 0.12 arcsec, psf_flags equal to 0, at least 3 catalogue rows in at least 2 visits. Counts per field: {int(crow("1049").n_parent)}, {int(crow("1062").n_parent)} and {int(crow("1084").n_parent)}. The rules were frozen in the attached RULES.md before any density map was computed (R=20 arcmin top-hat on a 1-arcmin grid, threshold 1.40x median, coverage and bright-star rules below).

On a 1-arcmin tangent-plane grid, each galaxy is assigned to its nearest grid cell and the density estimator is the top-hat count in a circle of radius 20 arcmin (area 1256.6 arcmin2; 40 arcmin = 0.67 deg diameter), evaluated by convolution with the identical binning for every control. A centre is eligible only if at least 90 percent of its aperture cells are covered by depth-qualified sky cells (within 2.5 arcmin of a cell centre with at least 2 distinct F158 visits, matching the parent nvis requirement) and it lies more than 2 arcmin from any m158<18.5 source (bright-star exclusion, the void-census rule verbatim; at this radius it is a conservative local cut, recorded per centre in the tables). Eligible centres: {int(crow("1049").eligible)} of {int(crow("1049").total_centres)} grid centres in 1049, {int(crow("1062").eligible)} of {int(crow("1062").total_centres)} in 1062, {int(crow("1084").eligible)} of {int(crow("1084").total_centres)} in 1084. A super-threshold aperture is an eligible centre with count at least 1.40 times the field median count ({crow("1049").Nmed_full:.1f}, {crow("1062").Nmed_full:.1f} and {crow("1084").Nmed_full:.1f} respectively). Contiguous super-threshold apertures (8-connectivity) with at least 5 cells form a reported region; 1 cell = 1 arcmin2. Excess galaxies are parent sources in the union of super-threshold apertures. The identical procedure on the m158<=22 subset is the bright-limit sensitivity test (super fractions {pct(crow("1049").super_frac_bright)}, {pct(crow("1062").super_frac_bright)} and {pct(crow("1084").super_frac_bright)}, {int(crow("1049").n_regions_bright)}, {int(crow("1062").n_regions_bright)} and {int(crow("1084").n_regions_bright)} regions).

## Real against controls (the headline result)

| field | real super frac (cells) | uniform shuffle x20 | depth-stratified shuffle x20 |
|---|---|---|---|
| 1049 | {pct(crow("1049").super_frac_full)} ({int(crow("1049").n_super_full)}) | {pct(crow("1049").uniform_frac_mean)} +- {pct(crow("1049").uniform_frac_sd)} ({crow("1049").uniform_n_mean:.1f} cells) | {pct(crow("1049").stratified_frac_mean)} +- {pct(crow("1049").stratified_frac_sd)} ({crow("1049").stratified_n_mean:.1f} cells) |
| 1062 | {pct(crow("1062").super_frac_full)} ({int(crow("1062").n_super_full)}) | {pct(crow("1062").uniform_frac_mean)} +- {pct(crow("1062").uniform_frac_sd)} ({crow("1062").uniform_n_mean:.1f} cells) | {pct(crow("1062").stratified_frac_mean)} +- {pct(crow("1062").stratified_frac_sd)} ({crow("1062").stratified_n_mean:.1f} cells) |
| 1084 | {pct(crow("1084").super_frac_full)} ({int(crow("1084").n_super_full)}) | {pct(crow("1084").uniform_frac_mean)} +- {pct(crow("1084").uniform_frac_sd)} ({crow("1084").uniform_n_mean:.1f} cells) | {pct(crow("1084").stratified_frac_mean)} +- {pct(crow("1084").stratified_frac_sd)} ({crow("1084").stratified_n_mean:.1f} cells) |

Areas equal the cell counts in arcmin2 (1x1 arcmin cells); region counts are in the tables. The uniform shuffle (positions redrawn over the covered footprint) destroys all clustering including depth steps; the depth-stratified shuffle redraws within strata of the nearest sky cell visit count, preserving coverage/depth steps. Only an excess over the stratified control is beyond depth steps, and even then it is a projected excess, not a 3D supercluster (see caveat). Errors are shuffle/bootstrap/Poisson only; cosmic variance is not folded in.

Reported regions (full sample, >=5 cells):

| field | region | centre ra | centre dec | cells=area arcmin2 | mean ratio | max ratio | union galaxies |
|---|---|---|---|---|---|---|---|
{region_rows()}

## Planted-signal test (catalogue level)

Extra points uniform in a 20-arcmin disc (0.2, 0.4, 0.8 times the real field median count) were injected into uniform-shuffle catalogues at 5 eligible centres per field per level; recovery means the injected centre is super-threshold under the identical pipeline and lies in a >=5-cell region. This bounds finder sensitivity on catalogue synthetics only, not pixel completeness. At the primary R=20 arcmin scale this test is degenerate by construction in these fields: the 13-81 eligible centres are clustered in the well-covered interior of fields only 66-102 arcmin wide, so a 20-arcmin injected disc covers essentially all of them and raises the planted catalogue own median together with the centre count (centre ratios 1.02-1.25 even at the 0.8x injection level; see planted.csv in the tables). The R=10 arcmin planted test in the sensitivity section is the non-degenerate sensitivity measure (recovery 0.0 at 0.2x, 0.8 at 0.4x, 0.8-1.0 at 0.8x). Primary-scale sensitivity is therefore stated as the observed maximum eligible density ratio (1.04, 1.02 and 1.09 in 1049, 1062, 1084 at R=20; 1.20, 1.11, 1.33 at R=10) against the frozen 1.40 threshold, not as the degenerate primary planted recovery.

| field | injected excess (x median) | recovery fraction (of 5) |
|---|---|---|
{planted_rows()}

## Member-cluster inventory (reach-through, read-only)

Centres are taken read-only from the clusters search (PR700): verified centres are its candidates matched to a SIMBAD galaxy cluster within 180 arcsec (22 of 130); unverified centres are its 73 unmatched unique positions, pixel-classified there as coverage-edge, bright-star or projection (0 credible). A centre counts as inside a reported region here if it lies within 20 arcmin of any super-threshold cell of a >=5-cell region in the same field. Unverified centres inside a region are artefact/projection neighbours, NOT member clusters.

{inventory_rows()}

{sens_table()}

## Verification, limitations and what was not checked

Second-way verification is the density maps in the figures (verified gold stars and unverified white crosses overplotted on the ratio and coverage panels) plus this catalogue inventory; no individual source is claimed, so the latent-image test is not applicable (the parent sample requires at least 2 visits on multi-visit L3 coadds, and nothing here rests on a single date). Shot-noise/binning note: galaxies are binned to the nearest 1-arcmin cell before counting (shift <0.71 arcmin, negligible at R=20 arcmin; identical for controls). Limitations: eligible centres are a minority of grid centres (coverage>=0.90 at 20 arcmin is a strict interior cut, so the census covers only well-covered interiors); the depth proxy is the nearest sky-cell visit count, a coarse step model; with the 20-arcmin smoothing neighbouring apertures are strongly correlated, so cell counts overstate independent trials (region counts and the shuffle distributions are the honest comparisons); no redshift information is used anywhere. Not checked: NED cluster catalogues and any spectroscopic confirmation (reach-through names are the clusters search SIMBAD results, reused read-only, not a new query); fields other than 1049/1062/1084; the photo-z slice used in the void entry (no wave-3 table is inherited here). A 3D supercluster claim would need redshifts for the member systems and is explicitly not made.
"""
open(f"{SRC}/{ID}.md","w").write(txt)
parts=[]
for name,path in [("summary.txt","work/muse_superclusters/summary.txt"),("centres_summary.csv","work/muse_superclusters/centres_summary.csv"),("regions_all.csv","work/muse_superclusters/regions_all.csv"),("region_inventory.csv","work/muse_superclusters/region_inventory.csv"),("cluster_inventory.csv","work/muse_superclusters/cluster_inventory.csv"),("planted_summary.csv","work/muse_superclusters/planted_summary.csv"),("planted.csv","work/muse_superclusters/planted.csv"),("inventory_summary.txt","work/muse_superclusters/inventory_summary.txt"),("centres_summary_R10.csv","work/muse_superclusters/centres_summary_R10.csv"),("regions_all_R10.csv","work/muse_superclusters/regions_all_R10.csv"),("region_inventory_R10.csv","work/muse_superclusters/region_inventory_R10.csv"),("cluster_inventory_R10.csv","work/muse_superclusters/cluster_inventory_R10.csv"),("planted_summary_R10.csv","work/muse_superclusters/planted_summary_R10.csv"),("inventory_summary_R10.txt","work/muse_superclusters/inventory_summary_R10.txt")]:
    try: body=open(path).read()
    except Exception: body="(missing)"
    parts.append("### "+name+"\n"+body)
open(f"{SRC}/tables.txt","w").write("\n".join(parts))
print("wrote",f"{SRC}/{ID}.md",len(txt))
