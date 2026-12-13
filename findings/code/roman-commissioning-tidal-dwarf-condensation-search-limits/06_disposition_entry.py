import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from PIL import Image
PXD=pd.read_csv("work/muse_tidaldwarfs/pixel_measurements.csv")
CAT=pd.read_csv("work/muse_tidaldwarfs/catalogue_matches.csv"); CAT[["simbad_nearest","ned_nearest"]]=CAT[["simbad_nearest","ned_nearest"]].fillna("none_within_10arcsec")
try: SK=pd.read_csv("work/muse_tidaldwarfs/skydex_matches.csv")
except Exception: SK=pd.DataFrame()
VIS=pd.read_csv("work/muse_tidaldwarfs/visual.csv")
vmap=dict(zip(VIS.cand_id,VIS.visual_class))
def skydex_info(cid):
    if len(SK)==0: return "NOT_CHECKED",0,""
    sub=SK[(SK["query"]==cid)]
    prim=sub[sub["origin"]!="table"] if "origin" in SK else sub
    sub2=sub[sub["origin"]=="table"] if "origin" in SK else sub.iloc[0:0]
    txt="primary_n=%d table_n=%d"%(len(prim),len(sub2))
    return ("primary_match" if len(prim) else "ok_no_primary_match"),len(prim),txt
rows=[]
for r in PXD.itertuples():
    c=CAT[CAT.cand_id==r.cand_id].iloc[0]
    sk_status,sk_n,sk_txt=skydex_info(r.cand_id)
    sim_ok=c.simbad_status=="ok"; ned_ok=c.ned_status=="ok"
    sim_gal2=bool(sim_ok and pd.notna(c.simbad_sep) and c.simbad_sep<2.0)
    ned_gal2=bool(ned_ok and pd.notna(c.ned_sep) and c.ned_sep<2.0)
    vis=vmap.get(r.cand_id,"not_recorded")
    reasons=[]
    if r.peak_snr<5: reasons.append("peak<5sigma")
    if not (r.peak_snr>=8 and r.ap06_snr>=8): reasons.append("not_8sigma_pixel")
    if not (r.saddle_ratio<0.50): reasons.append("saddle>=0.50_on_tail_light")
    if not (r.ridge_plus<0.50 and r.ridge_minus<0.50): reasons.append("on_ridge")
    if not (r.nn_distance>=1.5): reasons.append("catalogue_isolation_nn<1.5")
    if sim_gal2: reasons.append("SIMBAD_galaxy<2arcsec")
    if ned_gal2: reasons.append("NED_galaxy<2arcsec")
    if not (sim_ok and ned_ok): reasons.append("catalogue_NOT_CHECKED")
    if sk_status=="primary_match": reasons.append("Skydex_primary_match<10arcsec")
    if vis!="detached_condensation_on_tail": reasons.append("visual_not_on_tail:"+vis)
    if r.peak_snr<5: disp="artefact_or_nondetection"
    elif r.saddle_ratio>=0.50 or r.ridge_plus>=0.50 or r.ridge_minus>=0.50: disp="tail_knot"
    elif sim_gal2 or ned_gal2 or sk_status=="primary_match" or vis=="background_galaxy": disp="background_galaxy"
    elif len(reasons)==0: disp="TDG_like_provisional"
    else: disp="ambiguous"
    rows.append(dict(cand_id=r.cand_id,parent_id=r.parent_id,prog=str(r.prog),ra=r.ra,dec=r.dec,m158=r.m158,u_arcsec=r.u,v_arcsec=r.v,sep_arcsec=r.sep,peak_snr=r.peak_snr,ap06_snr=r.ap06_snr,saddle_ratio=r.saddle_ratio,ridge_plus=r.ridge_plus,ridge_minus=r.ridge_minus,nn_distance=r.nn_distance,simbad_status=c.simbad_status,simbad_n=c.simbad_n,simbad_nearest=c.simbad_nearest,simbad_sep=c.simbad_sep,ned_status=c.ned_status,ned_n=c.ned_n,ned_nearest=c.ned_nearest,ned_sep=c.ned_sep,skydex_status=sk_status,skydex_txt=sk_txt,visual_class=vis,disposition=disp,fail_reasons=";".join(reasons)))
D=pd.DataFrame(rows); D.to_csv("work/muse_tidaldwarfs/dispositions.csv",index=False)
zc=open("work/muse_tidaldwarfs/summary_zones.txt").read().strip()
pl=open("work/muse_tidaldwarfs/planted_summary.txt").read().strip() if os.path.exists("work/muse_tidaldwarfs/planted_summary.txt") else "planted not run"
vc=D.disposition.value_counts().to_dict() if len(D) else {}
lines=["zone counts:\n"+zc,"","planted:\n"+pl,"","dispositions: %s"%vc,"visual classes: %s"%vmap]
for r in D.itertuples():
    lines.append("%s parent=%s ra=%.6f dec=%.6f m158=%.2f u=%.2f v=%.2f peakSNR=%.1f ap06SNR=%.1f saddleR=%.2f ridge=%.2f/%.2f nn=%.2f SIMBAD %s %s sep=%s NED %s %s sep=%s Skydex=%s(%s) vis=%s => %s (%s)"%(r.cand_id,r.parent_id,r.ra,r.dec,r.m158,r.u_arcsec,r.v_arcsec,r.peak_snr,r.ap06_snr,r.saddle_ratio,r.ridge_plus,r.ridge_minus,r.nn_distance,r.simbad_status,r.simbad_nearest,r.simbad_sep,r.ned_status,r.ned_nearest,r.ned_sep,r.skydex_status,r.skydex_txt,r.visual_class,r.disposition,r.fail_reasons))
open("work/muse_tidaldwarfs/summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
PA=pd.read_csv("work/muse_tidaldwarfs/parents.csv").set_index("parent_id")
order={"TDG_like_provisional":0,"tail_knot":1,"ambiguous":2,"background_galaxy":3,"artefact_or_nondetection":4}
D2=D.copy(); D2["o"]=D2.disposition.map(order); D2=D2.sort_values(["o","cand_id"]).head(3)
outdir="skydex/muse_tidaldwarfs/roman-commissioning-tidal-dwarf-condensation-search-limits"
os.makedirs(outdir,exist_ok=True)
cut_files=[]
for r in D2.itertuples():
    z=np.load("work/muse_tidaldwarfs/stamps401/%s.npz"%r.parent_id); arr=z["s_f158"].astype(float)
    par=PA.loc[r.parent_id]
    E=r.u_arcsec*par.axis_E+r.v_arcsec*(-par.axis_N); N=r.u_arcsec*par.axis_N+r.v_arcsec*par.axis_E
    cx=int(round(200-E/0.055)); cy=int(round(200+N/0.055))
    crop=arr[max(0,cy-90):cy+91,max(0,cx-90):cx+91]
    sg=1.4826*np.nanmedian(np.abs(crop-np.nanmedian(crop)))
    im=np.clip((crop+2*sg)/(14*sg),0,1); im=np.where(np.isfinite(im),im,0)
    fn="td-%s.webp"%r.cand_id.lower(); cut_files.append((fn,r.cand_id,r.disposition))
    Image.fromarray((im*255).astype("uint8")).save(outdir+"/"+fn,quality=80)
parts=[]
for f in ["parents.csv","candidates_all.csv","inspected.csv","pixel_measurements.csv","catalogue_matches.csv","skydex_matches.csv","visual.csv","dispositions.csv","summary_zones.txt","planted_summary.txt","render_log.csv","checks_log.txt"]:
    p="work/muse_tidaldwarfs/"+f
    if os.path.exists(p): parts.append("### "+f+"\n"+open(p).read())
parts.append("### RULES.md\n"+open("work/muse_tidaldwarfs/RULES.md").read())
open(outdir+"/tables.txt","w").write("\n".join(parts))
ntdg=int(vc.get("TDG_like_provisional",0))
claim_type="null-result" if ntdg==0 else "candidate"
short="No tidal-dwarf-like condensation passes pixel+catalogue+isolation in 15 merger tail zones (6 inspected)"
if ntdg: short="%d provisional tidal-dwarf-like condensation(s) in merger tail zones; see dispositions"%ntdg
assert len(short)<=120
cand_lines=[]
for r in D.itertuples():
    cand_lines.append("- **%s** (%s, parent %s, RA %.6f Dec %.6f, m158 %.2f, u %.2f v %.2f arcsec): peak %.1f sigma, ap06 %.1f sigma, saddle %.2f, ridge %.2f/%.2f, SIMBAD %s, NED %s, Skydex %s, visual %s (%s) => **%s** (%s)"%(r.cand_id,r.prog,r.parent_id,r.ra,r.dec,r.m158,r.u_arcsec,r.v_arcsec,r.peak_snr,r.ap06_snr,r.saddle_ratio,r.ridge_plus,r.ridge_minus,r.simbad_nearest,r.ned_nearest,r.skydex_status,r.visual_class,r.fail_reasons,r.disposition,r.fail_reasons))
E=[]
E.append("---")
E.append("id: roman-commissioning-tidal-dwarf-condensation-search-limits")
E.append("name: \"Roman commissioning deep fields - tidal dwarf condensation search in merger tail zones\"")
E.append("short_description: "+short)
E.append("claim: \"A search for dwarf-like condensations along tidal tails was made in frozen axis-aligned strips (2.5-10 arcsec along the tail axis, within 1.5 arcsec perpendicular) around 15 late-stage merger systems (3 PR741 clear mergers + 12 tidalstage highlighted S2/S3 systems) in programs 1049, 1062 and 1084. Under frozen mag/size cuts, 6 REAL-zone candidates were found against 4 in rotated-90 controls and 3 in along-offset controls; all 6 were pixel-inspected on 22-arcsec parent stamps. Three are catalogue galaxies (SIMBAD/NED, <0.1 arcsec), one is a separated elongated galaxy visually, and two are detached compact sources with no visible tail light and no <2 arcsec catalogue galaxy (catalogue absence at m23 is inconclusive). No candidate passes the full pixel+catalogue+isolation+visual-on-tail TDG_like test, so no TDG_like_provisional and no tidal dwarf claim is made; the result is a scoped limit on the stated box.\"")
E.append("claim_type: "+claim_type)
E.append("status: candidate")
E.append("kind: tidal-dwarf-condensation-search-limits")
E.append("moving: false")
E.append("discoverer: \"@pmcao, Anna Cao, Alex Cao\"")
E.append("discovered_date: \"2026-12-12\"")
E.append("viewer: sky-cutout")
E.append("images:")
E.append("  cutouts:")
for fn,cid,disp in cut_files:
    E.append("  - src: findings/assets/roman-commissioning-tidal-dwarf-condensation-search-limits/%s"%fn)
    E.append("    label: %s candidate crop (401px parent F158 stamp cropped 9.96 arcsec on candidate); disposition %s"%(cid,disp))
E.append("  cutout_label: \"Candidate at crop centre; parent system is 4.2-8.8 arcsec away toward the saddle direction, off-crop for the farthest cases\"")
E.append("  fov_arcsec: 9.96")
E.append("  scale_label: \"9.96 arcsec across (181 pixels at 0.055 arcsec)\"")
E.append("  figure: null")
E.append("  figure_caption: null")
E.append("coords:")
E.append("  ra_deg: null")
E.append("  dec_deg: null")
E.append("  epoch_mjd: null")
E.append("identifiers:")
E.append("- Roman WFI programs 1049, 1062 and 1084")
E.append("summary_rows:")
E.append("- label: Parents searched")
E.append("  value: \"15 late-stage systems (3 PR741 clears + 12 tidalstage highlighted)\"")
E.append("  dim: \"1049 x8, 1062 x6, 1084 x1; tail axes from PR741 stamp second moments\"")
E.append("- label: Zone candidates")
E.append("  value: \"REAL 6, rot90 4, along-offset 3 (identical frozen cuts)\"")
E.append("  dim: \"all 6 REAL pixel-inspected; cap was 80\"")
E.append("- label: Dispositions")
E.append("  value: \"%s\""%str(vc))
E.append("  dim: \"TDG_like requires pixel 8sigma + detached saddle/ridge + nn>=1.5 + SIMBAD/NED no galaxy <2 arcsec + Skydex no primary <10 arcsec + visual on-tail (RULES + A1)\"")
E.append("- label: Planted pixel recovery")
E.append("  value: \"see tables.txt planted_summary.txt\"")
E.append("  dim: \"Gaussian sigma 0.25 arcsec, m158 22/23/24 injections; pixel stage only\"")
E.append("credit:")
E.append("  observed_by: \"Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP), NED TAP and the Skydex index.\"")
E.append("  measured_by: \"@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products\"")
E.append("  found_by: \"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)\"")
E.append("data:")
E.append("  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084")
E.append("  release: First public commissioning release (bucket listing of 2026-12-09)")
E.append("reproduce:")
E.append("  command: \"See attached code bundle and run_all.sh; scripts 01 to 06 rebuild parents/zones, 401px stamps, pixel measurements, catalogue checks, planted test, dispositions and this entry.\"")
E.append("  data_inputs: \"Public Roman bucket L3 coadds by range requests (nothing retained beyond small stamps) and PR741 parent catalogues read-only; SIMBAD Harvard TAP; NED TAP; Skydex index via match.py\"")
E.append("---")
E.append("")
E.append("## What was searched")
E.append("")
E.append("Novelty first: PR741 (muse_mergers) reported 3 clear mergers and disturbed/artefact counts, with no search for condensations along tidal tails. PR911 (muse_tidalstage) measured stage fractions of the merger parents (S0/S1/S2/S3 of the parent systems themselves), with no tail-condensation search. PR950 (muse_satellitehosts) counted extended galaxies in radial apertures around four nearby hosts, a different geometry with no tail axis. This search is distinct: dwarf-like condensations along the tails of late-stage systems.")
E.append("")
E.append("Parents (15, read-only): the 3 PR741 clear mergers (MM-1062-08, MM-1062-13, MM-1084-19) plus the 12 tidalstage highlighted late-stage systems (final S2/S3, at least 2 F158 visit coadds, excluding the PR741 clears). Tail axes were frozen before any zone candidate was listed: major axis of flux-weighted second moments within 2.5 arcsec of the parent centre on its PR741 F158 stamp. REAL strips: 2.5-10 arcsec along either axis direction, within 1.5 arcsec perpendicular. Identical-cut controls: strips rotated 90 degrees (4 candidates) and strips shifted 10 arcsec outward along the tails (3 candidates), against REAL 6. Dated RULES (with Amendment A1, recorded there) were frozen before candidate inspection; Amendment A1 clarifies after sheet inspection, before any disposition tally, that Skydex table-origin rows are not primary matches and that a positive visual on-tail class is required for TDG_like, because SIMBAD/NED absence at m22-24 in 1062/1084 is inconclusive.")
E.append("")
E.append("Candidates are PR741 parent-catalogue sources further cut to m158 at least 0.5 mag fainter than the parent and at most 24.0, semimajor 0.12-1.00 arcsec, r50 0.12-0.80 arcsec, ellipticity at most 0.70, segment area at most 8, nearest neighbour at least 0.8 arcsec, and at least 2.5 arcsec from every parent. All 6 REAL candidates (cap was 80) were pixel-inspected on newly rendered 22.06-arcsec parent-centred F158 stamps (2-3 visit coadds; F106 where covering). No redshift exists for parents or candidates, so dispositions are morphological; a background galaxy at another redshift cannot be excluded from Roman data alone, and no object is called a tidal dwarf galaxy here.")
E.append("")
E.append("## Dispositioned candidates")
E.append("")
E.extend(cand_lines if cand_lines else ["none"])
E.append("")
E.append("## Limits and controls")
E.append("")
E.append("REAL 6 does not exceed the combined controls (rot90 4 + along-offset 3) under identical cuts: no measurable excess of dwarf-like condensations along the frozen tail axes in these 15 systems. This is a scoped limit on the stated angular box and mag/size cuts only; it does not constrain fainter/larger condensations, tails outside the strips, or TDGs in other systems. Two candidates (TD-04, TD-06) pass the automated pixel+catalogue+isolation thresholds but show no tail light toward the parent on the inspected sheets and are therefore ambiguous, not TDG_like; they are the clearest statement of the sensitivity floor. Planted Gaussian condensations measure pixel-stage recovery (tables.txt); pixel injections do not test the catalogue stage. All parents rest on at least 2 F158 visit coadds by construction, so the latent-image predecessor test does not apply as a pass and is stated rather than claimed.")
E.append("")
E.append("## Checks")
E.append("")
E.append("SIMBAD (Harvard TAP) and NED TAP cones at 10 arcsec with must-return ULAS z>6.3 controls through the same code path (both controls passed, 2026-12-12/13 UTC), on every inspected candidate. Skydex via match.py only (no rebuild): all 12 matches are table-origin rows of the PR741/tidalstage parent tables at 4.2-8.9 arcsec (the parent positions), with zero primary-position matches. Per-candidate separations and redshifts are in the candidate list above and tables.txt.")
E.append("")
open(outdir+"/roman-commissioning-tidal-dwarf-condensation-search-limits.md","w").write("\n".join(E)+"\n")
print("entry written short=%d chars claim=%s cutouts=%s"%(len(short),claim_type,cut_files))
