import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Generate Skydex draft entry + tables + webp figures for muse_voiddwarfs.
Candidate rule (RULES frozen 2026-12-13): Tier-1 + Tier-2 pixel PASS
(quantitative + visual S/G) + second-filter SNR>=3 + no dedupe flag +
no SIMBAD match <10as + no Skydex match <10as."""
import json, numpy as np, pandas as pd
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ID="roman-void-aperture-faint-extended-candidates"
OUT=f"skydex/muse_voiddwarfs/{ID}"; os.makedirs(OUT,exist_ok=True)
C=json.load(open("work/muse_voiddwarfs/counts.json"))
O=pd.read_csv("work/muse_voiddwarfs/checked.csv")
O["simbad_match"]=~O.simbad_10as.astype(str).str.startswith("no match")
O["dedupe_ok"]=O.dedupe_flag.astype(str).str.startswith("no match")
cand=O[(O.pixel_pass==True)&(~O.simbad_match)&O.dedupe_ok&(O.snr2_r05>=3)].copy()
cand=cand.sort_values(["prog","tid"]).reset_index(drop=True)
def jname(ra,dec):
    s=ra/15; h=int(s); m=int((s-h)*60); sec=((s-h)*60-m)*60
    dsign="+" if dec>=0 else "-"; ad=abs(dec); d=int(ad); dm=int((ad-d)*60); ds=((ad-d)*60-dm)*60
    return f"Roman J{h:02d}{m:02d}{sec:05.1f}{dsign}{d:02d}{dm:02d}{ds:04.1f}"
cand["rname"]=[jname(r.ra,r.dec) for r in cand.itertuples()]
cand.to_csv("work/muse_voiddwarfs/candidates.csv",index=False)
print("candidates",len(cand)); print(cand[["tid","prog","region_id","ra","dec","m158","rname"]].to_string(index=False))
# figures: rates chart
fig,ax=plt.subplots(figsize=(7,4))
progs=["1049","1062","1084"]; x=np.arange(3); w=0.35
rv=[C["per_field"][p]["rate_void_per_deg2"] for p in progs]; rc=[C["per_field"][p]["rate_ctrl_per_deg2"] for p in progs]
ev=[C["per_field"][p]["rate_void_err"] for p in progs]; ec=[C["per_field"][p]["rate_ctrl_err"] for p in progs]
ax.bar(x-w/2,rv,w,yerr=ev,label="in-void",capsize=3); ax.bar(x+w/2,rc,w,yerr=ec,label="control (outside voids)",capsize=3)
ax.set_xticks(x,progs); ax.set_ylabel("Tier-1 sources per deg$^2$"); ax.set_xlabel("Roman program")
ax.set_title("Faint extended (Tier-1) rate: void union vs control area (Poisson errors)")
ax.legend(); fig.tight_layout(); fig.savefig("work/muse_voiddwarfs/figs_rates.png",dpi=130); plt.close(fig)
def to_webp(src,dst,maxw=1500,q=72):
    im=Image.open(src).convert("RGB")
    if im.width>maxw: im=im.resize((maxw,int(im.height*maxw/im.width)))
    im.save(dst,"WEBP",quality=q)
    print(dst,os.path.getsize(dst))
to_webp("work/muse_voiddwarfs/figs_rates.png",f"{OUT}/rates_void_vs_control.webp",1000,80)
for p in ["1049","1062","1084"]:
    to_webp(f"work/muse_voiddwarfs/pixel_montage_{p}.png",f"{OUT}/pixel_montage_{p}.webp",1080,50)
# tables bundle
parts=[]
for name,path in [("summary.txt","work/muse_voiddwarfs/summary.txt"),("per_region.csv","work/muse_voiddwarfs/per_region.csv"),
                  ("areas.csv","work/muse_voiddwarfs/areas.csv"),("counts.json","work/muse_voiddwarfs/counts.json"),
                  ("candidates.csv","work/muse_voiddwarfs/candidates.csv"),("pixel_classifications.csv","work/muse_voiddwarfs/pixel_classifications.csv"),
                  ("catalogue_log.txt","work/muse_voiddwarfs/catalogue_log.txt")]:
    parts.append(f"### {name}\n"+open(path).read())
# condensed checked table for passers
sub=O[O.pixel_pass==True][["tid","prog","region_id","ra","dec","m158","snr_r05","ratio","visual_class","filt2","snr2_r05","dedupe_flag","skydex_10as"]]
parts.append("### pixel_passers_checked.csv (condensed; full simbad strings in checked.csv rebuilt by scripts)\n"+sub.to_csv(index=False))
open(f"{OUT}/tables.txt","w").write("\n".join(parts))
lead=cand.sort_values("m158").iloc[0]
rows=[]
for p in progs:
    c=C["per_field"][p]
    rows.append(f"| {p} | {c['n_tier1_void']} | {c['n_tier1_ctrl']} | {c['area_void_deg2']:.3f} | {c['area_ctrl_deg2']:.3f} | {c['rate_void_per_deg2']:.0f}±{c['rate_void_err']:.0f} | {c['rate_ctrl_per_deg2']:.0f}±{c['rate_ctrl_err']:.0f} | {c['rate_ratio']:.3f}±{c['rate_ratio_err']:.3f} | {c['frac_tier1_of_parent_void']:.3f} vs {c['frac_tier1_of_parent_ctrl']:.3f} |")
cand_rows=[]
for r in cand.itertuples():
    cand_rows.append(f"| {r.tid} | {r.prog} R{r.region_id} | {r.ra:.6f} | {r.dec:.6f} | {r.m158:.2f} | {r.visual_class} | {r.snr_r05:.1f} | {r.filt2} {r.snr2_r05:.1f} |")
identifiers="\n".join(f"- {n}" for n in cand.rname)
img_lines=[]
for p in ["1049","1062","1084"]:
    lab={ "1049":"1049 COSMOS Tier-2 stamps (21 targets, 3 per void region; red circle 0.5 arcsec). All 19 pixel passers here are known COSMOS catalogued galaxies and are NOT candidates.",
          "1062":"1062 EDFS Tier-2 stamps (21 targets). 11 pass every frozen candidate gate (see table); blends, halo wings and streak cases are rejected visually.",
          "1084":"1084 PFAC Tier-2 stamps (18 targets). 7 pass every frozen candidate gate; the R12 pair is one duplicated parent source on a diffraction spike (both fail)."}[p]
    img_lines.append(f"  - src: findings/assets/{ID}/pixel_montage_{p}.webp\n    label: \"{lab}\"")
img_block="\n".join(img_lines)
entry=f"""---
id: {ID}
name: "18 faint extended apparent dwarf-like candidates inside frozen 2D void apertures (1049/1062/1084), with no void rate excess"
batch_count: 18
short_description: "18 faint extended apparent dwarf-like candidates inside frozen 2D void apertures; no rate excess over field"
claim: "Inside the frozen wave-6 muse_voids 2D projected-underdensity apertures (R=4 arcmin circles, union 3.89 deg2) in Roman programs 1049/1062/1084, a frozen apparent Tier-1 selection (22.0<=m158<=24.0, 0.20<=r50<=1.00 arcsec, semimajor 0.20-1.50 arcsec, ellipticity<=0.75, nn>=2 arcsec, colour-matched sample2 C1 in [-0.5,2.5]) finds 10804 sources in-void against 89519 in an equal-method control area of 12.88 deg2 outside the voids: the in-void rate per deg2 is BELOW the field rate in every field (ratio 0.69+-0.02 in 1049, 0.73+-0.01 in 1062, 0.17+-0.003 in 1084; pooled 0.399+-0.004, Poisson only), while the Tier-1 fraction of parent galaxies is similar in and out of voids. Pixel-checking the frozen Tier-2 subset (3 most diffuse per region, 60 total) gives 38 quantitative+visual passers; all 19 in 1049 are known COSMOS galaxies in SIMBAD, one in 1062 is flagged against the clusters list, and 18 in 1062/1084 pass every frozen gate (second-filter detection, no SIMBAD/Skydex/dedupe match). These 18 are apparent candidates only: no distance, dwarf luminosity or 3D void membership is claimed, and the COSMOS result shows the class is mostly ordinary background galaxies."
claim_type: new discovery
status: candidate
kind: void-dwarf-candidates
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutouts:
{img_block}
  - src: findings/assets/{ID}/rates_void_vs_control.webp
    label: "Tier-1 rate per deg2 in-void (blue) vs control area outside voids (orange), same cuts, Poisson errors. The in-void rate is lower in all three fields."
  cutout_label: "L3 F158 Tier-2 stamps, 9.96 arcsec, red circle radius 0.5 arcsec"
  fov_arcsec: 600
  scale_label: "Stamps are 9.96 arcsec; rates figure spans the three fields"
  figure: findings/assets/{ID}/rates_void_vs_control.webp
  figure_caption: "Tier-1 (faint extended) source rate inside the frozen void union vs the control area outside it. No excess in voids; the deficit tracks the overall galaxy underdensity that defines the voids."
coords:
  ra_deg: {float(lead.ra):.6f}
  dec_deg: {float(lead.dec):.6f}
  epoch_mjd: null
identifiers:
{identifiers}
summary_rows:
- label: "Tier-1 in-void vs control (pooled)"
  value: "10804 in-void (3.89 deg2) vs 89519 control (12.88 deg2); rate ratio 0.399+-0.004"
  dim: "Frozen cuts in RULES.md; Poisson errors only, depth/cosmic variance not folded in"
- label: "Tier-2 pixel stage"
  value: "60 checked (3/region x 20 regions); 48 quantitative pass, 38 visual+quantitative pass"
  dim: "F158 L3 stamps plus second filter; classes S=6 G=32 A=15 B=5 U=2"
- label: "Candidates passing all frozen gates"
  value: "18 (11 in 1062 EDFS, 7 in 1084 PFAC); 0 in 1049 (all known COSMOS galaxies)"
  dim: "No SIMBAD (<10as), Skydex (<10as) or smoothdwarfs/satclumps/clusters dedupe match; second-filter SNR>=3"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084 (L3 sky-cell catalogues and coadds)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Tier-1 rate ratio void/field: 0.69 (1049), 0.73 (1062), 0.17 (1084); 18 apparent candidates, no distance claimed"
  plot:
    mode: scatter
    x_label: Field (1049, 1062, 1084 as 1, 2, 3)
    y_label: Tier-1 rate ratio void/control per deg2
    series: [{{"label":"rate ratio","points":[[1,0.691],[2,0.726],[3,0.172]]}}]
reproduce:
  command: "See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table from the muse_mergers parent sample and the read-only muse_voids centres (frozen void union), plus range-read L3 stamps."
  files:
  - path: findings/code/{ID}/01_catalogue.py
    label: attached file 01_catalogue.py
  - path: findings/code/{ID}/02_pixel.py
    label: attached file 02_pixel.py
  - path: findings/code/{ID}/03_checks.py
    label: attached file 03_checks.py
  - path: findings/code/{ID}/04_classify.py
    label: attached file 04_classify.py
  - path: findings/code/{ID}/04_summary.py
    label: attached file 04_summary.py
  - path: findings/code/{ID}/05_draft.py
    label: attached file 05_draft.py
  - path: findings/code/{ID}/photlib.py
    label: attached file photlib.py
  - path: findings/code/{ID}/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/{ID}/run_gated.sh
    label: attached file run_gated.sh
  - path: findings/code/{ID}/RULES.md
    label: attached file RULES.md
  - path: findings/code/{ID}/tables.txt
    label: attached file tables.txt
---

## What was searched

Small/faint extended apparent sources inside the frozen muse_voids projected-underdensity apertures in programs 1049 (COSMOS), 1062 (EDFS) and 1084 (PFAC), against an equal-method control area outside the voids under identical cuts. The void definition is read-only from that wave: eligible 1-arcmin grid centres (depth-qualified coverage >=0.90) with top-hat count in R=4 arcmin at or below 0.60x the field median; the union in this entry is the set of R=4 arcmin circles about those void centres (109/86/87 centres), covering all 20 reported regions (>=5 cells each). Rules were frozen in the attached RULES.md on 2026-12-13 before any in-void Tier-1 count was computed; two dated amendments record a SIMBAD query-formatting fix and a duplicated parent row.

## The projection caveat (central)

Most sources have no redshift. "Void" here is purely 2D projected: an underdensity along the line of sight, NOT a 3D void, with no distance. A candidate inside a void aperture is therefore only an apparent faint extended source in underdense sky. No dwarf luminosity, physical size, membership or distance is claimed for any object in this entry. In 1084 only, Tier-1 sources matched to the wave-3 photo-z table have median z_phot 0.229 in-void vs 0.239 in control (282 vs 3238 matched; descriptive only, wave-3 limits NMAD 0.086 valid z<0.5, slope 0.24 inherited); most Tier-1 sources (including most candidates) have no photo-z match, and 1049/1062 photo-z was not checked.

## Tier-1 definition and rates (the headline number)

Tier-1 (frozen, apparent only): parent-sample rows (muse_mergers, read-only) with 22.0<=m158<=24.0, 0.20<=r50<=1.00 arcsec, 0.20<=semimajor<=1.50 arcsec, ellipticity<=0.75, nn_distance>=2 arcsec, and a sample2 C1 colour match within 0.6 arcsec with -0.5<=C1<=2.5. Areas are the eligible-centre union area (0.25-arcmin grid), split into in-void and control parts the same way.

| Prog | Tier-1 void | Tier-1 ctrl | Area void deg2 | Area ctrl deg2 | Rate void /deg2 | Rate ctrl /deg2 | Ratio | Tier-1 frac of parent void vs ctrl |
|---|---|---|---|---|---|---|---|---|
{chr(10).join(rows)}

Pooled ratio 0.399+-0.004 (Poisson only). The per-area deficit is expected: the voids are defined by an overall galaxy underdensity, and Tier-1 sources follow it. The fairer population comparison is the last column: Tier-1 sources make up a similar share of parent galaxies in and out of the voids (1049: 0.178 vs 0.202; 1062: 0.365 vs 0.340; 1084: 0.289 vs 0.259), so there is no excess of faint extended sources in voids per galaxy either. The very low 1084 per-area ratio reflects its depth-heterogeneous control area (deep cells outside the shallow void strata, the same effect documented by muse_voids); it is stated, not corrected away. Errors are Poisson only; cosmic variance and depth systematics are caveats, not folded in. No pixel injection was run; sensitivity is bounded by the parent cuts (m158<=24, aper08 S/N>=8, nvis>=2).

## Tier-2 pixel verification (frozen subset, stated truncation)

Pixel-checking all 10804 in-void Tier-1 sources is not feasible, so a subset was frozen before the Tier-1 list was inspected: up to 3 per region ranked by most diffuse mean surface brightness within r50 (mu_r50 = m158 + 2.5log10(pi r50^2)), requiring nn>=3 arcsec and no m158<20 parent source within 20 arcsec. That gives 60 targets (3 x 20 regions; one duplicated parent pair counts as two stamps of one source). Quantitative PASS on L3 F158 stamps (finite>=0.80, r=0.5 arcsec SNR>=5 vs empty apertures, flux(r<=0.11)/flux(r<=0.5)<0.70): 48/60. Visual classes on the montages: S smooth extended 6, G compact-galaxy-like 32, A artefact 15 (spikes, streaks, halo wings, coverage edges), B blend 5, U unclear 2. Pixel PASS = quantitative + S/G: 38/60 (19/21 in 1049, 12/21 in 1062, 7/18 in 1084). The latent-image test is not applicable (multi-visit L3 coadds, parent nvis>=2; no single-date source is claimed), stated here as required.

## Catalogue checks and the 18 candidates

For the 38 pixel passers: Skydex index (match.py, 10 arcsec) 0 matches; dedupe against muse_smoothdwarfs survivors (10 arcsec), muse_satclumps candidates and muse_clusters candidates (60 arcsec) flags one object (VD-1062-R01-2, 27.8 arcsec from a clusters candidate) which is excluded; SIMBAD Harvard TAP cones (10 arcsec, control NGC 6543 verified through the same path, queried 2026-12-13) match all 19 COSMOS passers to catalogued COSMOS2015/COSMOS2020 galaxies (several at <1 arcsec), so no 1049 object is a candidate. The remaining 18 (11 in 1062, 7 in 1084) have no SIMBAD match within 10 arcsec, no dedupe flag, and a second-filter detection (F062 in 1062, F106/F087-class visits in 1084) at SNR>=3 in r=0.5 arcsec. NED was not checked; DESI was not checked for finalists.

| ID | Field/region | RA | Dec | m158 | Class | SNR r0.5 | 2nd filter SNR |
|---|---|---|---|---|---|---|---|
{chr(10).join(cand_rows)}

Reading: these are apparent faint extended sources with no external catalogue counterpart in the shallower EDFS/PFAC reference catalogues. The 1049 control is the warning label: the same frozen selection there recovers known ordinary galaxies, so most or all of the 18 are expected to be background galaxies rather than nearby dwarfs. No distance claim is made for any of them.

## Limitations

2D projection only (no 3D voids, no distances beyond the descriptive 1084 photo-z median comparison); eligible-centre union is a footprint proxy with inherited <=10% aperture coverage holes; Tier-1 requires a sample2 colour match (completeness cost stated in counts); Tier-2 is a frozen ranked subset (60 of 10804 in-void Tier-1), so candidate completeness is by construction limited to the most diffuse isolated sources per region; visual classification is single-reviewer; no injection test was run (sensitivity is the parent catalogue limit); NED and DESI finalist checks not done; per-area rates carry depth/cosmic-variance systematics beyond Poisson errors (1084 especially).
"""
open(f"{OUT}/{ID}.md","w").write(entry)
print("wrote",f"{OUT}/{ID}.md", "short_description chars:", len("18 faint extended apparent dwarf-like candidates inside frozen 2D void apertures; no rate excess over field"))
