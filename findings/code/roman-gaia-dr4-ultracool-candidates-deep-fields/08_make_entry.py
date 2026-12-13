import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import json, shutil
import numpy as np, pandas as pd
ID="roman-gaia-dr4-ultracool-candidates-deep-fields"
S="skydex/muse_gaiadr4ucool/"+ID; os.makedirs(S,exist_ok=True)
v=pd.read_csv("work/muse_gaiadr4ucool/results/verdicts.csv")
ctrl=json.load(open("work/muse_gaiadr4ucool/results/controls.json"))
shuf={c["prog"]:c for c in json.load(open("work/muse_gaiadr4ucool/results/shuffle_broad.json"))}
head=v[v.verdict=="HEADLINE_UNKNOWN"].copy()
def realn(p): return [c["n_pass"] for c in ctrl if c["prog"]==p and c["kind"]=="real"][0]
def fmt(r):
    dist="%.0f pc inferred plxSN %.1f"%(1000.0/r.parallax, r.plx_snr) if r.plx_snr>=3 else "no distance"
    sbn=r.simbad_nearest if isinstance(r.simbad_nearest,str) and r.simbad_nearest not in ("nan","") else "none in 10arcsec cone"
    skx=r.skydex_min_sep if r.skydex_min_sep==r.skydex_min_sep else "none in 10arcsec"
    sbs=r.simbad_min_sep if r.simbad_min_sep==r.simbad_min_sep else "no row"
    return ("- %s rid %d (%.5f, %+.5f), Gaia DR4 %d: G %.2f, BP-RP %.2f sigma %.3f, PM %.1f mas/yr SN %.0f, "
            "parallax %.2f mas [%s], Roman F158 %.2f, F062-F158 %.2f, F087-F158 %.2f, sep %.3f arcsec, "
            "pixel offset %.1f px second %.2f, single_epoch=%s, skydex_min_sep=%s, SIMBAD nearest=%s sep=%s, NED NOT CHECKED"%(
            int(r.prog),int(r.rom_rid),r.romx_ra,r.romx_dec,int(r.source_id),r.phot_g_mean_mag,r.bp_rp,r.sigma_bprp,
            r.pm_tot,r.pm_snr,r.parallax,dist,r.rom_mag_f158,r.c_f062_f158,r.c_f087_f158,r.sep_arcsec,r.peak_off_px,
            r.second_ratio,bool(r.single_epoch),skx,sbn,sbs))
head_lines="\n".join(fmt(r) for r in head.itertuples()) if len(head) else "- none"
vc=str(v.groupby("verdict").size().to_dict())
sd="Gaia DR4 red BP-RP + PM/parallax x Roman red colours in 1049/1062/1084: 1 unknown ultracool candidate"
assert len(sd)<=120
claim=("Frozen 2026-12-13 21:42 UTC before selection: Gaia DR4 gaiadr4.gaia_source G<=21.5, BP-RP>=2.50, PM SN>=5, parallax>0 SN>=3, "
 "PM-propagated both-ways matched <=1 arcsec to point-like Roman F158<=21 SN>=10 with very red Roman colours (1049/1062 F062-F158>=3.00, "
 "1062 also F087-F158>=0.90; 1084 F106-F158>=0.90 and F129-F158>=0.60), headline-nearby tier PM>=20 mas/yr or parallax SN>=10, "
 "BP-RP error sigma<=0.20 mag (TAP, Barnard canary PASS), pixel vetting. Preliminary passers 9/10/3 in 1049/1062/1084; shifted +-60 arcsec "
 "controls 0 in all fields; broad colour-shuffle medians 2/2 and 2/2 (Roman-red/BP-RP) in 1049/1062 vs real 9/10, and 7/11 in 1084 vs real 3 "
 "(1084 downgraded tentative). After BP-RP-error, pixel, gaia4pm, Skydex and SIMBAD dedupe (two provisional passers are 2MASS stars at "
 "0.10 and 1.30 arcsec, PM-consistent), 1 object remains UNKNOWN: 1062 rid 174887. No spectral type beyond the gates is claimed.")
shutil.copy("work/muse_gaiadr4ucool/figs/fig_counts.png",S+"/fig_counts.png")
shutil.copy("work/muse_gaiadr4ucool/figs/fig_colour_plane.png",S+"/fig_colour_plane.png")
cutouts=""
for _,r in head.iterrows():
    src="work/muse_gaiadr4ucool/pixel/%d_%d_sid%s.png"%(int(r.prog),int(r.rom_rid),str(int(r.source_id))[-6:])
    dst=S+"/stamp-%d-%d.png"%(int(r.prog),int(r.rom_rid)); shutil.copy(src,dst)
    cutouts+="  - src: findings/assets/%s/stamp-%d-%d.png\n    caption: \"%d rid %d L3 F158 and F062 coadds, centred core at red cross, peak offset %.1f px; Gaia DR4 %d BP-RP %.2f PM %.1f mas/yr parallax %.2f mas\"\n"%(ID,int(r.prog),int(r.rom_rid),int(r.prog),int(r.rom_rid),r.peak_off_px,int(r.source_id),r.bp_rp,r.pm_tot,r.parallax)
md="""---
id: %s
name: "Gaia DR4 very-red BP-RP sources with PM/parallax support matched to very-red Roman point sources in COSMOS, EDFS and PFAC: ultracool candidates"
short_description: "%s"
claim: "%s"
claim_type: candidate
status: candidate
kind: gaia-dr4-ultracool-candidate
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC), public products via STScI; Gaia DR4 read-only via ESA TAP (gaiadr4.gaia_source), generic client name, sequential queries"
reproduce:
  command: "sh findings/code/%s/run_all.sh"
  files:
    - path: findings/code/%s/run_all.sh
      label: "Gated pipeline in order: 00 step-zero aggregates, 01 Roman parent, 02 selection plus shifted controls, 02b broad colour-shuffle, 03 BP-RP-error TAP fetch with Barnard canary, 03b finalist input, 04 SIMBAD/NED/Skydex checks, 04b SIMBAD separations, 05 pixel stamps, 06 assemble verdicts, 07 figures, 08 this entry; photlib.py is the copied L3 range-read library"
    - path: findings/code/%s/tables.txt
      label: "Frozen RULES with Amendments A1-A2, step-zero aggregates, selection log, shifted and shuffle controls, BP-RP TAP log, pixel log, Skydex and SIMBAD/NED matches with separations, and the full 22-object verdict table"
  data_inputs: "Cached Gaia DR4 gaiadr4.gaia_source field boxes (read-only reuse of gaia4pm cones, 20881/36492/51378 rows); Roman catalogues read-only (pm roman_master 1049/1062, highz sky-cell cats 1084) rebuilt to F158<=21 in step 01; ESA TAP for BP-RP flux-over-error of preliminary passers only; SIMBAD TAP cones for preliminary passers (NED control timed out, NED NOT CHECKED); Skydex index via code/skydex/match.py"
discovered_date: "2026-12-13"
viewer: figure
images:
  cutouts:
%s  figure: findings/assets/%s/fig_counts.png
  figure_caption: "Real vs mean shifted +-60 arcsec control (0 in all fields) and broad shuffle medians per field. 1049/1062 real exceeds shuffles; 1084 real 3 is below shuffle medians 7 and 11, so 1084 is tentative only. fig_colour_plane.png in the asset bundle shows BP-RP vs Roman red colour with passers circled."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049 (COSMOS), 1062 (EDFS), 1084 (PFAC)
- Gaia DR4 gaiadr4.gaia_source (ESA TAP), ref_epoch 2017.5 in cached boxes
- Distinct from muse_ydwarfpm (COSMOS/Kepler PM bulks, 0 new) and muse_gaia4pm (bright DR4 high-PM/anomaly, no colour cut); overlaps flagged known, never re-claimed
summary_rows:
- label: headline UNKNOWN ultracool candidate
  value: "1 object (1062 rid 174887) passing all frozen gates plus BP-RP-error and pixel, no gaia4pm, Skydex <2 arcsec or SIMBAD counterpart"
  dim: "No spectral type claimed beyond gates; distance only as 1000/parallax inferred at plx SN>=3"
- label: preliminary passers and controls
  value: "22 preliminary (9/10/3); shifted controls 0/0/0; broad shuffle medians 2/2/7 Roman-red and 2/2/11 BP-RP"
  dim: "1049/1062 excess over shuffles; 1084 shuffle-negative, downgraded tentative"
- label: verdict breakdown of 22
  value: "%s"
  dim: "7 fail BP-RP error after dedupe precedence, 1 pixel fail, 4 Tier-B no nearby support, 2 known gaia4pm, 2 known SIMBAD (2MASS), 4 known Skydex, 1 tentative 1084, 1 headline"
- label: parents searched
  value: "Gaia boxes 20881/36492/51378 rows, Gaia-cut 1672/3690/4332; Roman parents 4695/4069/21001 point-like F158<=21"
  dim: "gaiadr4.gaia_source only; all_source_astrometry-only sources are a stated limitation"
---

# Gaia DR4 ultracool candidates in the Roman deep fields: 1 unknown object

## Evidence

Rules frozen 2026-12-13 21:42 UTC before selection, after step-zero aggregates only (no candidate identity inspected). Novelty gate: muse_ydwarfpm (COSMOS/Kepler PM bulks, 0 new) and muse_gaia4pm (bright DR4 high-PM, no colour selection) do not cover this colour+astrometry selection; overlaps are flagged known. Amendment A1 discarded a first shuffle that was invariant by construction and replaced it with the broad-set shuffle (no thresholds changed). Amendment A2 records the SIMBAD dedupe below.

Counts (tables.txt selection_log): Gaia-cut both-ways matched pairs 267/336/1180; frozen Roman-red passers 9/10/3, all F158<=19, separations 0.001-0.043 arcsec. Shifted +-60 arcsec: 0 passers in 12 shifts. Shifted BP-RP box [2.0,2.5): 1/0/7 (diagnostic). Broad shuffles (200): Roman-red medians 2/2/7 p95 3/4/10; BP-RP medians 2/2/11 p95 4/4/16; real 9/10/3.

BP-RP errors by ESA TAP (Barnard canary PASS, PMtot 10395 mas/yr): 8/22 pass sigma<=0.20 mag. Pixel vetting on L3 coadds for all 22 (cap 30): centred stellar cores for 21 (one no-panel edge case, 1049 rid 829479, also BP-RP-error fail at sigma 5.31). Latent: passers are multi-exposure catalogue sources coincident <0.05 arcsec with Gaia PM-propagated positions over 9.3 yr, so a Roman persistence latent cannot explain Gaia coincidence; single-epoch flags are per-object in tables.txt and the predecessor-pixel test was not run (stated). Dedupe: gaia4pm lists by source_id (2 known), Skydex index 732db32 at 10 arcsec (4 known_skydex <2 arcsec, headline nearest hit is none <2 arcsec), SIMBAD fresh cones (Antennae control PASS): 1049 rid 156735 is 2MASS J10030710+0219470 (LM*) at 0.10 arcsec and rid 125310 is 2MASS J10002398+0221162 at 1.30 arcsec, consistent with 48 mas/yr PM since the 2MASS epoch; both flagged known_simbad. NED control timed out 2026-12-13T21:56:52Z, so NED is NOT CHECKED for every object.

## Measured

UNKNOWN-OBJECTS table (headline only):

%s

Tentative 1084 rid 6351 passes individual gates (BP-RP 3.05 sigma 0.157, pixel pass) but its field is shuffle-negative, so it is not a headline unknown. Known-flagged: gaia4pm 1049 rid 160135 and 1062 rid 33405; SIMBAD 2MASS stars above; Skydex-table objects in tables.txt. Full 22-object verdict table in tables.txt.

## Inferred

Only the 1062 headline object pairs a very red Gaia source (BP-RP 3.40 +/- 0.18) with a very red Roman point source (F062-F158 3.26) at 0.001 arcsec after PM propagation, with parallax 4.49 mas (223 pc inferred). A late-M or L dwarf is consistent; a spectral type is not claimed from photometry alone. The field-level shuffle excess in 1049/1062 supports that such pairings are enriched there, while the 1084 null shows the F106/F129 lever does not isolate the same pairing.

## Confidence

Moderate for rid 174887 as an unknown ultracool candidate (separation, PM/parallax SN, BP-RP error, centred pixel core, no SIMBAD/Skydex/gaia4pm counterpart); low for spectral type (none claimed) and for any 1084 population claim.

## Left out

- all_source_astrometry-only Gaia sources (not queried). BP-RP-error failures (reddest BP sources are essentially unconstrained in BP). NED (not checked, control timeout). Predecessor-pixel latent test (not run; Gaia-coincidence argument stated). Spectroscopy and any post-hoc box loosening (none).
"""%(ID,sd,claim,ID,ID,ID,cutouts,ID,vc,head_lines)
open(S+"/"+ID+".md","w").write(md)
parts=[]
def add(name,path):
    parts.append("\n### "+name+"\n")
    try: parts.append(open(path).read())
    except Exception as e: parts.append("(missing %s)\n"%path)
add("RULES.md","work/muse_gaiadr4ucool/RULES.md")
add("selection_log.txt","work/muse_gaiadr4ucool/results/selection_log.txt")
add("controls.json","work/muse_gaiadr4ucool/results/controls.json")
add("shuffle_broad.json","work/muse_gaiadr4ucool/results/shuffle_broad.json")
add("step0_aggregates.json","work/muse_gaiadr4ucool/results/step0_aggregates.json")
add("bprp_errors.csv","work/muse_gaiadr4ucool/results/bprp_errors.csv")
add("bprp_tap_log.txt","work/muse_gaiadr4ucool/results/bprp_tap_log.txt")
add("pixel_log.csv","work/muse_gaiadr4ucool/pixel_log.csv")
add("skydex_matches.csv","work/muse_gaiadr4ucool/results/skydex_matches.csv")
add("simbad_ned_matches.csv","work/muse_gaiadr4ucool/results/simbad_ned_matches.csv")
add("simbad_separations_headline.csv","work/muse_gaiadr4ucool/results/simbad_separations_headline.csv")
add("checks_log.txt","work/muse_gaiadr4ucool/results/checks_log.txt")
parts.append("\n### verdicts.csv\n")
cols=["prog","verdict","source_id","rom_rid","romx_ra","romx_dec","phot_g_mean_mag","bp_rp","sigma_bprp","pm_tot","pm_snr","parallax","plx_snr","rom_mag_f158","c_f062_f158","c_f087_f158","c_f106_f158","c_f129_f158","sep_arcsec","peak_off_px","second_ratio","known_gaia4pm","single_epoch","skydex_min_sep","skydex_finding","simbad_min_sep","simbad_nearest","simbad_ned"]
parts.append(v[[c for c in cols if c in v.columns]].to_csv(index=False))
open(S+"/tables.txt","w").write("".join(parts))
print("entry written headline",len(head))
