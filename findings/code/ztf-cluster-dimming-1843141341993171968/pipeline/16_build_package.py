#!/usr/bin/env python3
"""Assemble the small result tables that travel with the finding (each <= 500 KB, no compressed files).
Usage: 16_build_package.py <out_dir> <novelty_a.json> [<novelty_b.json>]"""
import sys, os, json, shutil, glob, numpy as np, pandas as pd
od=sys.argv[1]; os.makedirs(od,exist_ok=True); LEAD=1843141341993171968
E=pd.read_csv("data/member_events.csv"); dn=E[E.sign=="dn"]; cl=pd.read_csv("data/sample_clusters.csv").set_index("Name")
nov={}
for f in sys.argv[2:]:
    if os.path.exists(f): nov[os.path.basename(f)]=json.load(open(f))
dr4=json.load(open("data/gaia_vari_round2.json")); br=json.load(open("data/dr4_baserate.json"))
STATUS={253473271710973952:("dropped: known","Known eclipsing binary, P = 1.0034766 d (VSX WISE J043137.0+442321, type EA; Chen+ 2020; Gaia DR3/DR4 eclipsing binary). The flagged 17-28 d runs are eclipses caught on consecutive nights because the period is within 0.4% of one day."),
 3108637650283074560:("dropped: known variable","Gaia DR4 lists it in vari_yso and its classifier gives YSO at 0.87; SIMBAD type Y*? (2MASS J07014078-0310439). The 0.97 mag dimming of MJD 58803-58915, seen in two ZTF fields, is not itself reported anywhere that was checked."),
 1843141341993171968:("candidate (lead)","Quiet star with one asymmetric 60-day dimming and a simultaneous mid-infrared brightening in NEOWISE."),
 4280702545677588736:("dropped: known candidate YSO (SPICY), irregular repeated dimmings, low confidence","Listed in SIMBAD as a candidate young stellar object (SPICY, type Y*?). Red irregular variable with repeated reddening dimmings over 7 yr; very bright in the mid-infrared (W1 about 8.8), so a dusty giant is not excluded. Cluster age for this star is doubtful. Its dimmings are not themselves reported anywhere that was checked."),
 4280744911231881216:("dropped: listed variable","Listed in the ATLAS variable-star catalogue (Heinze+ 2018, ATO J283.8077+02.8300, class dubious). Also a SPICY candidate YSO (SIMBAD Y*?) with a Gaia companion at 1.17 arcsec, G = 18.55, inside the ZTF point-spread function. Its dimmings are not themselves reported anywhere that was checked.")}
rows=[]
for sid,g in dn.groupby("sid"):
    lab=f"m{sid}"; e=g.iloc[0]; ev=json.load(open(f"products/{lab}_event.json")); v=json.load(open(f"vet/{lab}_vet.json"))
    nb=pd.DataFrame(v["neighbours"]); nb=nb[nb.n_in>0]; ga=[x for x in v["gaia_5arcsec"] if int(x["source_id"])!=int(sid)]
    d4=dr4["sources"].get(str(sid),{}); c4=br.get("classifier",{}).get(str(sid),{})
    fields=sorted(set(int(p["field"]) for p in v["per_object"] if p.get("n_in",0)>0 and p.get("depth_max_in") is not None and p["depth_max_in"]==p["depth_max_in"] and p["depth_max_in"]>=0.3))
    rows.append(dict(gaia_dr3=sid,status=STATUS[sid][0],ra_deg=round(e.RA_ICRS,7),dec_deg=round(e.DE_ICRS,7),cluster=e.Name,hr23_member_prob=e.Prob,hr23_cluster_logage=e.logAge50,hr23_cluster_dist_pc=round(e.dist50,1),
        G=round(e.Gmag,3),bp_rp=round(e["BP-RP"],3),parallax_mas=round(e.Plx,3),ztf_oid_r=ev["oid_r"],ztf_oid_g=ev["oid_g"],n_flagged_events=len(g),
        flagged_t0_mjd=round(g.sort_values("depth_r_max").iloc[-1].t0,2),flagged_t1_mjd=round(g.sort_values("depth_r_max").iloc[-1].t1,2),
        event_start_mjd=round(ev["t_start"],2),event_end_mjd=round(ev["t_end"],2),event_duration_d=ev["duration_d"],t_min_mjd=round(ev["t_min"],2),depth_r_mag=ev["depth_r_max"],depth_g_mag=ev.get("depth_g_max"),
        dg_over_dr=ev.get("dg_over_dr"),dg_over_dr_err=ev.get("dg_over_dr_err"),baseline_r=ev["base_r"],sigma_r=ev["sigma_r"],nights_r=ev["nights_r"],other_r_nights_ge_0p3=ev["other_r_nights_ge_0p3"],
        ztf_fields_showing_event=" ".join(map(str,fields)),n_neighbours_same_quadrant=len(nb),neighbours_max_abs_median_offset=round(float(nb.depth_med_in.abs().max()),3) if len(nb) else None,
        gaia_nearest_other_source_arcsec=round(min(x["sep"] for x in ga),2) if ga else None,gaia_nearest_other_source_G=round(min(ga,key=lambda x:x["sep"])["phot_g_mean_mag"],2) if ga else None,
        gaia_dr3_phot_variable_flag=d4.get("gaiadr3_phot_variable_flag"),gaia_dr4_phot_variable_flag=d4.get("gaiadr4_phot_variable_flag"),gaia_dr4_vari_tables=" ".join(d4.get("dr4_tables",{}).keys()),
        gaia_dr4_classifier_best_class=c4.get("best"),gaia_dr4_classifier_top_scores="; ".join(f"{k[5:]}={p:.2f}" for k,p in c4.get("top",[])[:3]),lightcurve_source=v["lc_source"][:4],note=STATUS[sid][1]))
C=pd.DataFrame(rows); C["o"]=C.status.map(lambda s:0 if "lead" in s else 1 if s.startswith("cand") else 2); C=C.sort_values(["o","gaia_dr3"]).drop(columns="o"); C.to_csv(f"{od}/catalog.csv",index=False)
print(C[["gaia_dr3","status","cluster","event_duration_d","depth_r_mag","dg_over_dr","ztf_fields_showing_event","neighbours_max_abs_median_offset","gaia_nearest_other_source_arcsec"]].to_string())
for sid in [LEAD]:   # per-object files for the lead only; the dropped stars keep their rows in catalog.csv
    shutil.copy(f"products/m{sid}_nightly.csv",f"{od}/ztf_dr24_nightly_{sid}.csv"); shutil.copy(f"products/m{sid}_event.json",f"{od}/event_{sid}.json"); shutil.copy(f"vet/m{sid}_vet.json",f"{od}/vetting_{sid}.json")
    if os.path.exists(f"vet/m{sid}_neowise_visits.csv"): shutil.copy(f"vet/m{sid}_neowise_visits.csv",f"{od}/neowise_visits_{sid}.csv")
# lead: epoch-level files used by verify.py
lc=pd.read_csv(f"vet/m{LEAD}_lc.csv")[["oid","expid","mjd","mag","magerr","catflags","filtercode","chi","sharp","filefracday","field","ccdid","qid","limitmag","airmass"]]
for c in ("mag","magerr","chi","sharp","limitmag","airmass"): lc[c]=lc[c].round(4)
lc.to_csv(f"{od}/ztf_dr24_lightcurve_{LEAD}.csv",index=False)
pd.DataFrame(json.load(open(f"vet/m{LEAD}_vet.json"))["neighbours"]).round(4).to_csv(f"{od}/ztf_dr24_neighbours_{LEAD}.csv",index=False)
shutil.copy(f"vet/m{LEAD}_neowise_raw.csv",f"{od}/neowise_single_exposures_{LEAD}.csv"); shutil.copy("vet/nb1843141410712649728_neowise_raw.csv",f"{od}/neowise_single_exposures_neighbour.csv")
ct=pd.read_csv(f"vet/m{LEAD}_cutouts.csv"); _ev=json.load(open(f"products/m{LEAD}_event.json")); ct["where"]=np.where((ct.mjd>=_ev["t_start"])&(ct.mjd<=_ev["t_end"]),"inside event","outside event"); ct.round(4).to_csv(f"{od}/ztf_cutout_photometry_{LEAD}.csv",index=False); shutil.copy(f"vet/m{LEAD}_gaia25.csv",f"{od}/gaia_dr3_within_25arcsec_{LEAD}.csv")
shutil.copy("stage/verify.py",f"{od}/verify.py")
for a,b in (("data/summary.json","search_summary.json"),("data/member_events.csv","member_events.csv"),("data/field_events.csv","field_star_events.csv"),("data/known_recovery.csv","known_object_recovery.csv"),
            ("data/lit_recovery.csv","published_dipper_list_recovery.csv"),("data/sample_clusters.csv","sample_clusters.csv"),("data/gaia_vari_round2.json","gaia_dr3_dr4_variability.json"),("data/dr4_baserate.json","gaia_dr4_variability_base_rate.json"),
            ("data/targets_members_summary.json","ztf_coverage_summary.json")):
    if os.path.exists(a): shutil.copy(a,f"{od}/{b}")
os.makedirs(f"{od}/pipeline",exist_ok=True)
for f in glob.glob("scripts/*.py"): shutil.copy(f,f"{od}/pipeline/")
for f in glob.glob("data/lit/*.csv"): shutil.copy(f,f"{od}/pipeline/")
big=[(os.path.getsize(os.path.join(r,f)),os.path.join(r,f)) for r,_,fs in os.walk(od) for f in fs]; print("files",len(big),"total KB",sum(b for b,_ in big)//1024,"max",max(big))
