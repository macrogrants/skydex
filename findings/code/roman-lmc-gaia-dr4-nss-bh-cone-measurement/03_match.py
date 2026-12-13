import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Matching per FROZEN RULES.md + Amendment A1. Catalogue-level only.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from matplotlib.path import Path
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4nsslmc"); RAW=os.path.join(W,"raw"); RES=os.path.join(W,"results")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def chord(arcsec): return 2*np.sin(np.radians(arcsec/3600)/2)
RA0,DEC0,RAD=80.282573,-69.482153,0.65
EPOCH=2026.91
verts=np.load(os.path.join(RES,"footprint_hull_proj.npy"))
hullpath=Path(verts)
cosd0=float(np.cos(np.radians(DEC0)))
def in_hull(ra,dec):
    pts=np.c_[((np.asarray(ra,float)-RA0)*cosd0), np.asarray(dec,float)-DEC0]
    return hullpath.contains_points(pts)
def in_cone(ra,dec,ra0=RA0,dec0=DEC0):
    return np.hypot((np.asarray(ra,float)-ra0)*np.cos(np.radians(dec0)), np.asarray(dec,float)-dec0) < RAD
# Roman
rom=pd.read_parquet(os.path.join(ROOT,"work/muse_lmcrgb/matched_all.parquet"))
common=rom["common"].values.astype(bool)
valid=common&(rom.n1.values>=150)&(rom.n2.values>=450)
finite=np.isfinite(rom.m_f106.values)&np.isfinite(rom.m_f129.values)&np.isfinite(rom.m_f158.values)
sn10=(rom.sn_f106.values>=10)&(rom.sn_f129.values>=10)&(rom.sn_f158.values>=10)
sharpok=(rom.sharp.values>=0.35)&(rom.sharp.values<=1.10)
parentS=valid&finite&sn10&sharpok
satok=(rom.sat1.values<=0.2)&(rom.sat2.values<=0.2)
parentP=parentS&satok&(rom.m_f158.values>=18.0)&(rom.m_f158.values<=23.0)
p("roman common=%d valid=%d parentS=%d parentP=%d"%(int(common.sum()),int(valid.sum()),int(parentS.sum()),int(parentP.sum())))
trees={}
for lab,mask in [("any",np.ones(len(rom),bool)),("common",common),("valid",valid),("parentS",parentS),("parentP",parentP)]:
    idx=np.where(mask)[0]
    trees[lab]=(cKDTree(unit(rom.ra.values[idx],rom.dec.values[idx])),idx)
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
exttree=cKDTree(unit(ext.ra.values,ext.dec.values))
locus=pd.read_csv(os.path.join(RES,"colour_locus_by_magbin.csv"))
gs=pd.read_csv(os.path.join(RAW,"gaia_source_byid_all.csv")).drop_duplicates("source_id",keep="first")
gsm=gs.set_index("source_id") if len(gs) else None
def gsget(sid,col):
    try: return float(gsm.loc[sid,col]) if (gsm is not None and sid in gsm.index) else np.nan
    except Exception: return np.nan
try:
    masses=pd.read_csv(os.path.join(RAW,"masses_src_byid_all.csv")).drop_duplicates("source_id",keep="first").set_index("source_id")
except Exception:
    masses=None; p("masses file missing -> masses join UNAVAILABLE")
def massget(sid,col):
    try: return float(masses.loc[sid,col]) if (masses is not None and sid in masses.index) else np.nan
    except Exception: return np.nan
def load(name):
    f=os.path.join(RAW,name+".csv")
    if not os.path.exists(f): p("MISSING "+name); return None
    return pd.read_csv(f)
def propagate(ra,dec,pmra,pmdec,ref):
    dt=EPOCH-np.where(np.isfinite(ref),ref,2017.5)
    pmra=np.where(np.isfinite(pmra),pmra,0.0); pmdec=np.where(np.isfinite(pmdec),pmdec,0.0)
    return ra+pmra*dt/3.6e6/np.cos(np.radians(dec)), dec+pmdec*dt/3.6e6
def nearest(tree_idx,ra,dec,bound_as):
    tree,idx=tree_idx
    d,j=tree.query(unit(np.atleast_1d(ra),np.atleast_1d(dec)),distance_upper_bound=chord(bound_as))
    d=np.atleast_1d(d); j=np.atleast_1d(j)
    return d,j,idx
def process(df,table_label,ra_col="ra",dec_col="dec",pmra_col="pmra",pmdec_col="pmdec",is_shift=False):
    if df is None or len(df)==0:
        p("%s rows=0"%table_label); return pd.DataFrame()
    df=df.copy()
    df["dr4_table"]=table_label
    df["source_id"]=pd.to_numeric(df["source_id"],errors="coerce")
    ra0v=pd.to_numeric(df[ra_col],errors="coerce").values.astype(float)
    dec0v=pd.to_numeric(df[dec_col],errors="coerce").values.astype(float)
    pmra=pd.to_numeric(df[pmra_col],errors="coerce").values.astype(float) if pmra_col in df.columns else np.full(len(df),np.nan)
    pmdec=pd.to_numeric(df[pmdec_col],errors="coerce").values.astype(float) if pmdec_col in df.columns else np.full(len(df),np.nan)
    ref=np.array([gsget(s,"ref_epoch") if np.isfinite(gsget(s,"ref_epoch")) else 2017.5 for s in df.source_id.values])
    # fill pm from gaia_source where table pm missing
    for i,s in enumerate(df.source_id.values):
        if not np.isfinite(pmra[i]): pmra[i]=gsget(s,"pmra")
        if not np.isfinite(pmdec[i]): pmdec[i]=gsget(s,"pmdec")
    ra_p,dec_p=propagate(ra0v,dec0v,pmra,pmdec,ref)
    out=pd.DataFrame({"dr4_table":[table_label]*len(df),"source_id":df.source_id.values})
    for c in ["solution_type","subtype","period","period2","eccentricity","semi_major_axis","mass_function","significance","parallax"]:
        out[c]=pd.to_numeric(df[c],errors="coerce").values if c in df.columns else np.nan
    if "solution_type" in df.columns: out["solution_type"]=df["solution_type"].astype(str).values
    if "subtype" in df.columns: out["subtype"]=df["subtype"].astype(str).values
    out["ra_ref"]=ra0v; out["dec_ref"]=dec0v; out["ra_prop"]=ra_p; out["dec_prop"]=dec_p
    out["pmra_used"]=pmra; out["pmdec_used"]=pmdec; out["ref_epoch"]=ref
    out["phot_g"]=np.array([gsget(s,"phot_g_mean_mag") for s in df.source_id.values])
    out["bp_rp"]=np.array([gsget(s,"bp_rp") for s in df.source_id.values])
    out["gaia_parallax"]=np.array([gsget(s,"parallax") for s in df.source_id.values])
    out["ruwe"]=np.array([gsget(s,"ruwe") for s in df.source_id.values])
    # masses / fluxratio
    out["m1_mass"]=np.array([massget(s,"m1") for s in df.source_id.values])
    out["m2_mass"]=np.array([massget(s,"m2") for s in df.source_id.values])
    out["fluxratio_mass"]=np.array([massget(s,"fluxratio") for s in df.source_id.values])
    out["exo_hard_proba"]=np.array([massget(s,"exoplanet_candidate_hrd_proba") for s in df.source_id.values])
    if "fluxratio" in df.columns: out["fluxratio_tab"]=pd.to_numeric(df["fluxratio"],errors="coerce").values
    else: out["fluxratio_tab"]=np.nan
    if "g_luminosity_ratio" in df.columns: out["g_luminosity_ratio"]=pd.to_numeric(df["g_luminosity_ratio"],errors="coerce").values
    else: out["g_luminosity_ratio"]=np.nan
    if "gaia_black_hole_candidate_id" in df.columns: out["bh_id"]=df["gaia_black_hole_candidate_id"].astype(str).values
    else: out["bh_id"]=""
    if "confidence_level" in df.columns: out["bh_confidence"]=df["confidence_level"].values
    if "refute_reason" in df.columns: out["bh_refute"]=df["refute_reason"].astype(str).values
    # matching
    U=unit(ra_p,dec_p)
    res={}
    for lab in ["parentP","parentS","valid","any"]:
        tree,idx=trees[lab]
        d,j=tree.query(U,distance_upper_bound=chord(60.0))
        res[lab]=(d,j,idx)
    def sep_of(lab):
        d,j,idx=res[lab]; s=np.where(np.isfinite(d),d*206265.0,np.nan); jj=np.clip(np.asarray(j),0,max(len(idx)-1,0)); return s,np.where(np.isfinite(d),idx[jj],-1)
    sepP,iP=sep_of("parentP"); sepS,iS=sep_of("parentS"); sepV,iV=sep_of("valid"); sepA,iA=sep_of("any")
    out["sep_parentP_as"]=sepP; out["sep_parentS_as"]=sepS; out["sep_valid_as"]=sepV; out["sep_any_as"]=sepA
    tier=np.full(len(df),"N",dtype=object)
    tier=np.where(sepA<=0.3,"A",tier); tier=np.where(sepS<=0.3,"S",tier); tier=np.where(sepP<=0.3,"P",tier)
    out["tier"]=tier
    # chosen roman row: P if P else S if S else A if A else -1
    chosen=np.full(len(df),-1)
    chosen=np.where(sepA<=0.3,iA,chosen); chosen=np.where(sepS<=0.3,iS,chosen); chosen=np.where(sepP<=0.3,iP,chosen)
    out["roman_idx"]=chosen
    for c in ["m_f158","mean1018","c062_158","c106_158","c129_158","sat1","sat2","sharp","ext","nn"]:
        vals=np.full(len(df),np.nan)
        ok=chosen>=0
        if c in rom.columns and ok.any(): vals[ok]=rom[c].values[chosen[ok]]
        out["roman_"+c]=vals
    out["in_hull"]=in_hull(ra_p,dec_p) if not is_shift else False
    # ext disposition (propagated pos)
    d,j=exttree.query(U,distance_upper_bound=chord(2.0))
    out["sep_ext_as"]=np.where(np.isfinite(d),d*206265.0,np.nan)
    out["ext_cat"]=""; out["ext_vtype"]=""; out["ext_name"]=""
    ok=np.isfinite(d)
    if ok.any():
        jj=j[ok]
        out.loc[ok,"ext_cat"]=ext.cat.values[jj]; out.loc[ok,"ext_vtype"]=ext.vtype.values[jj]; out.loc[ok,"ext_name"]=ext["name"].values[jj]
    # anomaly gates
    a_col=np.zeros(len(df),bool); a_ep=np.zeros(len(df),bool); a_sh=np.zeros(len(df),bool); a_col_sat=np.zeros(len(df),bool); a_ep_sat=np.zeros(len(df),bool)
    for i in range(len(df)):
        if chosen[i]>=0 and np.isfinite(out["roman_sharp"].values[i]) and not (0.35<=out["roman_sharp"].values[i]<=1.10): a_sh[i]=True
        if tier[i]!="P": 
            # TierS epoch descriptive still computed below via flag col
            pass
        m158=out["roman_m_f158"].values[i]
        if np.isfinite(m158):
            lo=int(np.floor(m158)); lo=max(13,min(23,lo))
            sub=locus[(locus.tier=="P")&(locus.lo==lo)]
            if len(sub) and tier[i]=="P":
                r=sub.iloc[0]
                for col,med,q05,q95 in [("roman_c062_158","c062_med","c062_q05","c062_q95"),("roman_c106_158","c106_med","c106_q05","c106_q95")]:
                    v=out[col].values[i]
                    if np.isfinite(v) and (v< r[q05]-0.5 or v> r[q95]+0.5): a_col[i]=True
            if tier[i] in ("A","S") and np.isfinite(m158):
                subS=locus[(locus.tier=="S")&(locus.lo==lo)]
                if len(subS):
                    rS=subS.iloc[0]
                    for col,q05,q95 in [("roman_c062_158","c062_q05","c062_q95"),("roman_c106_158","c106_q05","c106_q95")]:
                        v=out[col].values[i]
                        if np.isfinite(v) and (v< rS[q05]-0.5 or v> rS[q95]+0.5): a_col_sat[i]=True
                    offS=out["roman_mean1018"].values[i]-m158
                    if np.isfinite(offS) and abs(offS-float(rS["epoch_off_med"]))>0.75: a_ep_sat[i]=True
            if tier[i] in ("P","S"):
                sub2=locus[(locus.tier==("P" if tier[i]=="P" else "S"))&(locus.lo==lo)]
                # for S rows above 18 use P locus epoch med as reference is in locus S too; use matching tier locus
                if len(sub2):
                    off=out["roman_mean1018"].values[i]-m158
                    if np.isfinite(off) and abs(off-float(sub2.iloc[0]["epoch_off_med"]))>0.75: a_ep[i]=True
    out["A_colour"]=a_col; out["A_epoch"]=a_ep; out["A_sharp"]=a_sh; out["A_colour_sat"]=a_col_sat; out["A_epoch_sat"]=a_ep_sat
    out["A_companionflux"]=(np.nan_to_num(out["fluxratio_mass"].values,nan=0)>0.5)|(np.nan_to_num(out["fluxratio_tab"].values,nan=0)>0.5)|(np.nan_to_num(out["g_luminosity_ratio"].values,nan=0)>0)
    p("%s rows=%d tiers=%s hull=%d"%(table_label,len(df),pd.Series(tier).value_counts().to_dict(),int(out.in_hull.sum())))
    return out
# ---- main cone assemblies ----
frames_main=[]; frames_shift=[]
specs=[
 ("nss_two_body_orbit","cone_nss_two_body_orbit","shift_nss_two_body_orbit","ra","dec","pmra","pmdec"),
 ("nss_two_body_orbit_supp","cone_nss_two_body_orbit_supp","shift_nss_two_body_orbit_supp","ra","dec","pmra","pmdec"),
 ("nss_multiple_orbits","cone_nss_multiple_orbits","shift_nss_multiple_orbits","ra","dec","pmra","pmdec"),
 ("nss_multiple_orbits_supp","cone_nss_multiple_orbits_supp","shift_nss_multiple_orbits_supp","ra","dec","pmra","pmdec"),
 ("rvs_two_body_orbit","cone_rvs_two_body_orbit_join","shift_rvs_two_body_orbit_join","gaia_ra","gaia_dec","gaia_pmra","gaia_pmdec"),
]
for lab,mn,sn,rc,dc,pc,pc2 in specs:
    frames_main.append(process(load(mn),lab,rc,dc,pc,pc2))
    frames_shift.append(process(load(sn),lab+"_SHIFTED",rc,dc,pc,pc2,is_shift=True))
# locally filtered all-rows tables
def local_cone(df,ra_col,dec_col,centre_dec):
    if df is None or len(df)==0 or ra_col not in df.columns: return df
    m=in_cone(pd.to_numeric(df[ra_col],errors="coerce").values,pd.to_numeric(df[dec_col],errors="coerce").values,RA0,centre_dec)
    return df[m].copy()
bh=load("bh_all_minimal")
frames_main.append(process(local_cone(bh,"ra","dec",DEC0),"bh_two_body_orbit"))
frames_shift.append(process(local_cone(bh,"ra","dec",DEC0+1.0),"bh_two_body_orbit_SHIFTED",is_shift=True))
rp=load("resolved_pair_orbit_all")
frames_main.append(process(local_cone(rp,"ra","dec",DEC0),"resolved_pair_orbit"))
frames_shift.append(process(local_cone(rp,"ra","dec",DEC0+1.0),"resolved_pair_orbit_SHIFTED",is_shift=True))
for lab,fn in [("rv_combined_orbital_solutions","rv_combined_all"),("rv_constrained_single_systems","rv_constrained_single_all"),("rv_constrained_multiple_systems","rv_constrained_multiple_all")]:
    d=load(fn)
    if d is not None and len(d):
        # attach gaia_source position by id, then cone-filter locally (main + shifted)
        gcols=gs.set_index("source_id")
        dd=d.copy()
        dd["ra"]=dd.source_id.map(gcols["ra"]) if "ra" in gcols.columns else np.nan
        dd["dec"]=dd.source_id.map(gcols["dec"]) if "dec" in gcols.columns else np.nan
        dd["pmra_gs"]=dd.source_id.map(gcols["pmra"]); dd["pmdec_gs"]=dd.source_id.map(gcols["pmdec"])
        frames_main.append(process(local_cone(dd,"ra","dec",DEC0),lab,"ra","dec","pmra_gs","pmdec_gs"))
        frames_shift.append(process(local_cone(dd,"ra","dec",DEC0+1.0),lab+"_SHIFTED","ra","dec","pmra_gs","pmdec_gs",is_shift=True))
    else:
        p(lab+" missing/empty")
main=pd.concat([f for f in frames_main if f is not None and len(f)],ignore_index=True) if any(len(f) for f in frames_main) else pd.DataFrame()
shift=pd.concat([f for f in frames_shift if f is not None and len(f)],ignore_index=True) if any(len(f) for f in frames_shift) else pd.DataFrame()
p("MAIN union rows=%d unique_sources=%d"%(len(main),main.source_id.nunique() if len(main) else 0))
p("SHIFTED union rows=%d unique_sources=%d"%(len(shift) if len(shift) else 0,shift.source_id.nunique() if len(shift) else 0))
# verdicts pre-SIMBAD
def verdict(r):
    if not r.in_hull: return "OUTSIDE_HULL"
    if np.isfinite(r.sep_ext_as) and r.sep_ext_as<1.0: return "KNOWN-EXT"
    if r.dr4_table=="bh_two_body_orbit": return "BH_IN_HULL"
    if r.tier=="P" and (r.A_colour or r.A_epoch): return "ANOMALY_CANDIDATE"
    if r.tier in ("P","S"): return "MATCHED_UNREMARKABLE"
    if r.tier=="A" and (getattr(r,"A_colour_sat",False) or getattr(r,"A_epoch_sat",False)): return "ANOMALY_CANDIDATE_SAT"
    if r.tier=="A": return "MATCHED_ANYONLY"
    if np.isfinite(r.sep_any_as) and r.sep_any_as<=1.0: return "UNMATCHED_IN_HULL_NEARMISS1AS"
    if r.A_companionflux: return "UNMATCHED_IN_HULL_COMPANIONFLUX"
    return "UNMATCHED_IN_HULL"
if len(main):
    main["verdict_pre_simbad"]=[verdict(r) for r in main.itertuples()]
    p(main.verdict_pre_simbad.value_counts().to_dict())
    p(main.groupby(["dr4_table","tier"]).size().to_string())
main.to_csv(os.path.join(RES,"master_unknowns_pre_simbad.csv"),index=False)
shift.to_csv(os.path.join(RES,"shifted_controls.csv"),index=False)
# counts by table (direct cone rows incl outside hull)
rows=[]
for lab,mn,sn,rc,dc,pc,pc2 in specs:
    d=load(mn); s=load(sn)
    rows.append(dict(table=lab,cone_rows=0 if d is None else len(d),shift_rows=0 if s is None else len(s)))
for lab,fn in [("bh_two_body_orbit","bh_all_minimal"),("resolved_pair_orbit","resolved_pair_orbit_all")]:
    d=load(fn)
    mc=local_cone(d,"ra","dec",DEC0); sc=local_cone(d,"ra","dec",DEC0+1.0)
    rows.append(dict(table=lab,cone_rows=0 if mc is None else len(mc),shift_rows=0 if sc is None else len(sc)))
for lab,fn in [("rv_combined_orbital_solutions","rv_combined_all"),("rv_constrained_single_systems","rv_constrained_single_all"),("rv_constrained_multiple_systems","rv_constrained_multiple_all")]:
    d=load(fn)
    if d is not None and len(d):
        gcols=gs.set_index("source_id"); dd=d.copy(); dd["ra"]=dd.source_id.map(gcols["ra"]); dd["dec"]=dd.source_id.map(gcols["dec"])
        mc=local_cone(dd,"ra","dec",DEC0); sc=local_cone(dd,"ra","dec",DEC0+1.0)
        rows.append(dict(table=lab,cone_rows=len(mc),shift_rows=len(sc)))
    else: rows.append(dict(table=lab,cone_rows=np.nan,shift_rows=np.nan))
ct=pd.DataFrame(rows); ct.to_csv(os.path.join(RES,"counts_by_table.csv"),index=False); p(ct.to_string())
# planted synthetic control: first parentP roman row, pm=(10,-5), ref 2017.5 -> propagated must land on roman pos
idxP=np.where(parentP)[0][0]
pmra_s,pmdec_s=10.0,-5.0; dt=EPOCH-2017.5
ra_r=float(rom.ra.values[idxP]); dec_r=float(rom.dec.values[idxP])
ra_s=ra_r-pmra_s*dt/3.6e6/np.cos(np.radians(dec_r)); dec_s=dec_r-pmdec_s*dt/3.6e6
ra_pp,dec_pp=propagate(np.array([ra_s]),np.array([dec_s]),np.array([pmra_s]),np.array([pmdec_s]),np.array([2017.5]))
tree,idxs=trees["parentP"]
d,j=tree.query(unit(ra_pp,dec_pp),distance_upper_bound=chord(1.0))
plant_sep=float(d[0]*206265) if np.isfinite(d[0]) else np.nan
plant_pass=bool(np.isfinite(plant_sep) and plant_sep<0.3 and idxs[int(j[0])]==idxP)
p("PLANTED synthetic: roman_idx=%d sep_as=%.4f pass=%s"%(idxP,plant_sep,plant_pass))
# CONTROL30: offset in-hull main positions +30as dec, match to parentS/P
ctrl_counts=dict(table="CONTROL30_dec+30as",n_inhull=int(main.in_hull.sum()) if len(main) else 0)
if len(main) and int(main.in_hull.sum()):
    sub=main[main.in_hull]
    for lab in ["parentP","parentS"]:
        tree,idxs=trees[lab]
        d,j=tree.query(unit(sub.ra_prop.values,sub.dec_prop.values+30/3600),distance_upper_bound=chord(0.3))
        ctrl_counts["match_"+lab]=int(np.isfinite(d).sum())
rows_c=[dict(control="shifted_cone",table=str(r["table"]),cone_rows=r.cone_rows,shift_rows=r.shift_rows) for _,r in ct.iterrows()]
rows_c.append(ctrl_counts)
rows_c.append(dict(control="planted_synthetic",table="SYNTH",sep_as=plant_sep,pass_=plant_pass,roman_idx=int(idxP)))
pd.DataFrame(rows_c).to_csv(os.path.join(RES,"controls.csv"),index=False)
open(os.path.join(W,"03_match.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE03")
