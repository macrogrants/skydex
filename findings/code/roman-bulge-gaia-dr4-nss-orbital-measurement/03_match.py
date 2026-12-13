import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Matching per FROZEN RULES.md. Catalogue-level only. source_id handled as exact string throughout.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4bulgenss"); RAW=os.path.join(W,"raw"); RES=os.path.join(W,"results")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def chord(arcsec): return 2*np.sin(np.radians(arcsec/3600)/2)
EPOCH=2026.76
# footprint grid
z=np.load(os.path.join(ROOT,"work/bulge2/footprint_grid.npz"))
gra=z["ra"]; gdec=z["dec"]
union=np.zeros((len(gdec),len(gra)),dtype=bool)
for k in z.files:
    if k not in ("ra","dec"): union|=(z[k]>0)
def nearest_idx(arr,x):
    idx=np.searchsorted(arr,x); idx=np.clip(idx,1,len(arr)-1)
    left=arr[idx-1]; right=arr[idx]
    choose_right=(x-left)>(right-x)
    return np.where(choose_right,idx,idx-1)
def in_footprint(ra,dec):
    ra=np.asarray(ra,float); dec=np.asarray(dec,float)
    ok=np.isfinite(ra)&np.isfinite(dec)&(ra>=gra[0]-0.003)&(ra<=gra[-1]+0.003)&(dec>=gdec[0]-0.003)&(dec<=gdec[-1]+0.003)
    out=np.zeros(len(ra),dtype=bool)
    if ok.any():
        ii=nearest_idx(gdec,dec[ok]); jj=nearest_idx(gra,ra[ok])
        out[ok]=union[ii,jj]
    return out
# Roman tiles (sibling product, read-only)
rom=pd.read_parquet(os.path.join(ROOT,"work/muse_gaiadr4bulgepm/tables/roman_tiles_sample.parquet"),
    columns=["ra","dec","ref_F213","ref_F184","ref_F062","ref_F146","ref_F087","nn_d","crowd05","tile"])
p("roman rows=%d"%len(rom))
rtree=cKDTree(unit(rom.ra.values,rom.dec.values))
locus=pd.read_csv(os.path.join(RES,"colour_locus_by_magbin.csv"))
# gaia_source by-id map (string keys)
gs=pd.read_csv(os.path.join(RAW,"gaia_source_byid_all.csv"),dtype={"source_id":str}).drop_duplicates("source_id",keep="first") if os.path.exists(os.path.join(RAW,"gaia_source_byid_all.csv")) else pd.DataFrame(columns=["source_id"])
gsm=gs.set_index("source_id") if len(gs) else None
def gsget(sid,col):
    try: return float(gsm.loc[sid,col]) if (gsm is not None and str(sid) in gsm.index) else np.nan
    except Exception: return np.nan
def loadmasses(fn):
    pth=os.path.join(RAW,fn)
    if not os.path.exists(pth): p("masses missing "+fn); return None
    return pd.read_csv(pth,dtype={"source_id":str}).drop_duplicates("source_id",keep="first").set_index("source_id")
masses=loadmasses("masses_src_byid_all.csv"); masses_supp=loadmasses("masses_supp_src_byid_all.csv")
def mget(tab,sid,col):
    try: return float(tab.loc[sid,col]) if (tab is not None and str(sid) in tab.index) else np.nan
    except Exception: return np.nan
def propagate(ra,dec,pmra,pmdec,ref):
    dt=EPOCH-np.where(np.isfinite(ref),ref,2017.5)
    pmra=np.where(np.isfinite(pmra),pmra,0.0); pmdec=np.where(np.isfinite(pmdec),pmdec,0.0)
    return ra+pmra*dt/3.6e6/np.cos(np.radians(dec)), dec+pmdec*dt/3.6e6
def num(df,col):
    return pd.to_numeric(df[col],errors="coerce").values.astype(float) if col in df.columns else np.full(len(df),np.nan)
def process(df,table_label,ra_col="ra",dec_col="dec",pmra_col="pmra",pmdec_col="pmdec",is_shift=False):
    if df is None or len(df)==0:
        p("%s rows=0"%table_label); return pd.DataFrame()
    df=df.copy(); n=len(df)
    sids=df["source_id"].astype(str).values if "source_id" in df.columns else np.array([""]*n)
    ra0v=num(df,ra_col); dec0v=num(df,dec_col)
    pmra=num(df,pmra_col); pmdec=num(df,pmdec_col)
    ref=np.full(n,2017.5); phot_g=np.full(n,np.nan); bp_rp=np.full(n,np.nan); plx_gs=np.full(n,np.nan); ruwe=np.full(n,np.nan)
    gs_ra=np.full(n,np.nan); gs_dec=np.full(n,np.nan)
    for i,s in enumerate(sids):
        r=gsget(s,"ref_epoch")
        if np.isfinite(r): ref[i]=r
        if not np.isfinite(pmra[i]): pmra[i]=gsget(s,"pmra")
        if not np.isfinite(pmdec[i]): pmdec[i]=gsget(s,"pmdec")
        phot_g[i]=gsget(s,"phot_g_mean_mag"); bp_rp[i]=gsget(s,"bp_rp"); plx_gs[i]=gsget(s,"parallax"); ruwe[i]=gsget(s,"ruwe")
        gs_ra[i]=gsget(s,"ra"); gs_dec[i]=gsget(s,"dec")
    # Amendment A1: rvs rows carry no ra/dec in the by-id fetch; fill positions from gaia_source map
    ra0v=np.where(np.isfinite(ra0v),ra0v,gs_ra); dec0v=np.where(np.isfinite(dec0v),dec0v,gs_dec)
    if "phot_g_mean_mag" in df.columns:  # BH cached table carries its own G when gaia_source missing
        tg=num(df,"phot_g_mean_mag"); phot_g=np.where(np.isfinite(phot_g),phot_g,tg)
    if "phot_g" in df.columns:
        tg=num(df,"phot_g"); phot_g=np.where(np.isfinite(phot_g),phot_g,tg)
    if "bp_rp" in df.columns and table_label!="rvs_two_body_orbit":
        tb=num(df,"bp_rp"); bp_rp=np.where(np.isfinite(bp_rp),bp_rp,tb)
    has_pm=np.isfinite(pmra)&np.isfinite(pmdec)
    ra_p,dec_p=propagate(ra0v,dec0v,pmra,pmdec,ref)
    out=pd.DataFrame({"dr4_table":[table_label]*n,"source_id":sids})
    for c in ["period","period2","eccentricity","semi_major_axis","mass_function","significance","parallax"]:
        out[c]=num(df,c)
    if "solution_type" in df.columns: out["solution_type"]=df["solution_type"].astype(str).values
    else: out["solution_type"]=""
    if "subtype" in df.columns: out["subtype"]=df["subtype"].astype(str).values
    else: out["subtype"]=""
    out["ra_ref"]=ra0v; out["dec_ref"]=dec0v; out["ra_prop"]=ra_p; out["dec_prop"]=dec_p
    out["pmra_used"]=pmra; out["pmdec_used"]=pmdec; out["ref_epoch"]=ref; out["has_pm"]=has_pm
    out["phot_g"]=phot_g; out["bp_rp"]=bp_rp; out["gaia_parallax"]=np.where(np.isfinite(plx_gs),plx_gs,num(df,"parallax")); out["ruwe"]=ruwe
    out["m1_mass"]=np.array([mget(masses,s,"m1") for s in sids]); out["m2_mass"]=np.array([mget(masses,s,"m2") for s in sids])
    out["fluxratio_mass"]=np.array([mget(masses,s,"fluxratio") for s in sids])
    out["fluxratio_mass_supp"]=np.array([mget(masses_supp,s,"fluxratio") for s in sids])
    out["exo_hard_proba"]=np.array([mget(masses,s,"exoplanet_candidate_hrd_proba") for s in sids])
    out["fluxratio_tab"]=num(df,"fluxratio") if "fluxratio" in df.columns else np.nan
    out["g_luminosity_ratio"]=num(df,"g_luminosity_ratio")
    if "gaia_black_hole_candidate_id" in df.columns: out["bh_id"]=df["gaia_black_hole_candidate_id"].astype(str).values
    else: out["bh_id"]=""
    out["bh_confidence"]=df["confidence_level"].values if "confidence_level" in df.columns else ""
    out["bh_refute"]=df["refute_reason"].astype(str).values if "refute_reason" in df.columns else ""
    out["in_footprint"]=in_footprint(ra_p,dec_p) if not is_shift else np.zeros(n,dtype=bool)
    # roman nearest (to 60asec)
    d,j=rtree.query(unit(ra_p,dec_p),distance_upper_bound=chord(60.0))
    fin=np.isfinite(d); sep=np.where(fin,d*206265.0,np.nan); jj=np.where(fin,np.clip(np.asarray(j,dtype=int),0,len(rom)-1),-1)
    out["sep_roman_as"]=sep; out["roman_idx"]=jj
    prim=fin&(sep<=0.3)
    out["primary"]=prim
    for c in ["ref_F213","ref_F184","ref_F062","ref_F146","ref_F087","nn_d","crowd05"]:
        vals=np.full(n,np.nan); 
        if prim.any(): vals[prim]=rom[c].values[jj[prim]]
        out["roman_"+c]=vals
    out["roman_tile"]=""
    if prim.any(): out.loc[prim,"roman_tile"]=rom["tile"].values[jj[prim]]
    out["c062_213"]=out["roman_ref_F062"].values-out["roman_ref_F213"].values
    out["c184_213"]=out["roman_ref_F184"].values-out["roman_ref_F213"].values
    out["c146_213"]=out["roman_ref_F146"].values-out["roman_ref_F213"].values
    # both-ways within this table frame (main frames only meaningful; computed for all)
    bw=np.zeros(n,dtype=bool)
    if prim.any() and n>=2:
        gtree=cKDTree(unit(ra_p,dec_p))
        dd,jj2=gtree.query(unit(ra_p[prim],dec_p[prim]))
        bw[np.where(prim)[0]]=(jj2==np.where(prim)[0])
    elif prim.any():
        bw[prim]=True
    out["both_ways"]=bw
    p("%s rows=%d footprint=%d primary=%d"%(table_label,n,int(out.in_footprint.sum()),int(prim.sum())))
    return out
def loadraw(fn):
    pth=os.path.join(RAW,fn)
    if not os.path.exists(pth): p("MISSING "+fn); return None
    return pd.read_csv(pth,dtype={"source_id":str,"solution_id":str})
frames_main=[]; frames_shift=[]
specs=[
 ("nss_two_body_orbit","cone_nss_two_body_orbit_main.csv","shift_nss_two_body_orbit_shift.csv","ra","dec","pmra","pmdec"),
 ("nss_two_body_orbit_supp","cone_nss_two_body_orbit_supp_main.csv","shift_nss_two_body_orbit_supp_shift.csv","ra","dec","pmra","pmdec"),
 ("nss_multiple_orbits","cone_nss_multiple_orbits_main.csv","shift_nss_multiple_orbits_shift.csv","ra","dec","pmra","pmdec"),
 ("nss_multiple_orbits_supp","cone_nss_multiple_orbits_supp_main.csv","shift_nss_multiple_orbits_supp_shift.csv","ra","dec","pmra","pmdec"),
 ("rvs_two_body_orbit","cone_rvs_two_body_orbit_join_main.csv","shift_rvs_two_body_orbit_join_shift.csv","gaia_ra","gaia_dec","gaia_pmra","gaia_pmdec"),
]
for lab,mn,sn,rc,dc,pc,pc2 in specs:
    frames_main.append(process(loadraw(mn),lab,rc,dc,pc,pc2))
    frames_shift.append(process(loadraw(sn),lab+"_SHIFTED",rc,dc,pc,pc2,is_shift=True))
# BH from cache, local box filter (main + shifted)
bh=pd.read_csv(os.path.join(ROOT,"work/muse_gaia4nss/raw/bh_all.csv"),dtype={"source_id":str})
def inbox(df,dec1,dec2): return df[(df.ra>=264.20)&(df.ra<=269.70)&(df.dec>=dec1)&(df.dec<=dec2)].copy()
frames_main.append(process(inbox(bh,-31.70,-26.70),"bh_two_body_orbit"))
frames_shift.append(process(inbox(bh,-26.70,-21.70),"bh_two_body_orbit_SHIFTED",is_shift=True))
main=pd.concat([f for f in frames_main if f is not None and len(f)],ignore_index=True) if any(len(f) for f in frames_main) else pd.DataFrame()
shift=pd.concat([f for f in frames_shift if f is not None and len(f)],ignore_index=True) if any(len(f) for f in frames_shift) else pd.DataFrame()
p("MAIN rows=%d unique=%d SHIFT rows=%d unique=%d"%(len(main),main.source_id.nunique() if len(main) else 0,len(shift),shift.source_id.nunique() if len(shift) else 0))
# offset0 (frozen formula) over main PRIMARY both finite
off0=np.nan
if len(main):
    m=main.primary.values&np.isfinite(main.phot_g.values)&np.isfinite(main.roman_ref_F213.values)
    if m.sum()>=5: off0=float(np.median(main.phot_g.values[m]-main.roman_ref_F213.values[m]))
    p("offset0=%s n=%d"%(off0,int(m.sum())))
def locus_gate(row):
    laf=False
    f213=row.roman_ref_F213
    if not np.isfinite(f213): return False
    lo=int(np.clip(np.floor(f213),12,22))
    sub=locus[(locus.lo==lo)]
    if not len(sub): return False
    r=sub.iloc[0]
    for col,qcol05,qcol95,ncol in [("c062_213","c062_213_q05","c062_213_q95","c062_213_n"),("c184_213","c184_213_q05","c184_213_q95","c184_213_n")]:
        v=row[col] if col in row else np.nan
        if ncol in r and np.isfinite(r[ncol]) and r[ncol]>=1000 and np.isfinite(v) and np.isfinite(r[qcol05]) and (v<r[qcol05]-0.5 or v>r[qcol95]+0.5): laf=True
    return laf
def annotate(df):
    if not len(df): return df
    df=df.copy()
    df["A_flux"]=False; df["A_colour"]=False; df["A_crowd"]=False; df["anomaly_n"]=0
    if np.isfinite(off0):
        df["A_flux"]=df.primary.values&np.isfinite(df.phot_g.values)&np.isfinite(df.roman_ref_F213.values)&(np.abs(df.phot_g.values-df.roman_ref_F213.values-off0)>2.5)
    ac=np.array([locus_gate(r) if prim else False for r,prim in zip(df.itertuples(),df.primary.values)])
    df["A_colour"]=ac
    df["A_crowd"]=df.primary.values&np.isfinite(df.roman_nn_d.values)&(df.roman_nn_d.values<0.4)
    df["anomaly_n"]=df["A_flux"].astype(int)+df["A_colour"].astype(int)
    df["saturation_risk_bright"]=False
    if np.isfinite(off0):
        implied=df.phot_g.values-off0
        df["saturation_risk_bright"]=np.isfinite(df.phot_g.values)&(implied<15.0)
    df["bright_matched"]=df.primary.values&np.isfinite(df.roman_ref_F213.values)&(df.roman_ref_F213.values<15.5)
    df["A_companionflux"]=(np.nan_to_num(df.fluxratio_mass.values,nan=0)>0.5)|(np.nan_to_num(df.fluxratio_mass_supp.values,nan=0)>0.5)|(np.nan_to_num(df.fluxratio_tab.values,nan=0)>0.5)|(np.nan_to_num(df.g_luminosity_ratio.values,nan=0)>0)
    return df
main=annotate(main); shift=annotate(shift)
def verdict(r):
    if r.dr4_table=="bh_two_body_orbit" and r.in_footprint: return "BH_IN_FOOTPRINT"
    if not r.in_footprint: return "OUTSIDE_FOOTPRINT"
    if r.primary:
        if r.anomaly_n>0:
            if r.both_ways and np.isfinite(r.roman_nn_d) and r.roman_nn_d>=0.4 and np.isfinite(r.roman_ref_F213) and r.roman_ref_F213>=15.5: return "ANOMALY_CANDIDATE"
            return "ANOMALY_CANDIDATE_CROWDED"
        return "MATCHED_UNREMARKABLE"
    if np.isfinite(r.sep_roman_as) and r.sep_roman_as<=1.0: return "NEARMISS_1AS"
    return "UNMATCHED_IN_FOOTPRINT"
if len(main):
    main["verdict_pre_simbad"]=[verdict(r) for r in main.itertuples()]
    p(main.verdict_pre_simbad.value_counts().to_dict())
    p(main.groupby(["dr4_table","verdict_pre_simbad"]).size().to_string())
    seps=main.loc[main.primary,"sep_roman_as"]
    p("primary sep median=%.4f as n=%d"%(float(seps.median()) if len(seps) else np.nan,len(seps)))
main.to_csv(os.path.join(RES,"master_unknowns_pre_simbad.csv"),index=False)
shift.to_csv(os.path.join(RES,"shifted_controls.csv"),index=False)
# counts by table (box rows main vs shifted)
rows=[]
for lab,mn,sn,rc,dc,pc,pc2 in specs:
    d=loadraw(mn); s=loadraw(sn)
    rows.append(dict(table=lab,main_rows=0 if d is None else len(d),shift_rows=0 if s is None else len(s)))
rows.append(dict(table="bh_two_body_orbit",main_rows=len(inbox(bh,-31.70,-26.70)),shift_rows=len(inbox(bh,-26.70,-21.70))))
ct=pd.DataFrame(rows); ct.to_csv(os.path.join(RES,"counts_by_table.csv"),index=False); p(ct.to_string())
# controls: +-60as shifts + CONTROL30 on main in-footprint positions
ctrl=[]
if len(main) and int(main.in_footprint.sum()):
    sub=main[main.in_footprint]
    cosd=np.cos(np.radians(sub.dec_prop.values))
    for name,dra,ddec in [("shift_RA+60as",60/3600/cosd,0),("shift_RA-60as",-60/3600/cosd,0),("shift_Dec+60as",0,60/3600),("shift_Dec-60as",0,-60/3600),("CONTROL30_Dec+30as",0,30/3600)]:
        dra_v=dra
        xs=sub.ra_prop.values+dra_v; ys=sub.dec_prop.values+ddec
        d,j=rtree.query(unit(xs,ys),distance_upper_bound=chord(0.3))
        ctrl.append(dict(control=name,n_infootprint=int(len(sub)),match_0p3as=int(np.isfinite(d).sum())))
    ctrl.append(dict(control="REAL_primary",n_infootprint=int(len(sub)),match_0p3as=int(sub.primary.sum())))
# matched counts in shifted frames
if len(shift):
    ctrl.append(dict(control="shifted_box_primary_total",n_infootprint=int(len(shift)),match_0p3as=int(shift.primary.sum())))
# planted synthetic
idxP=int(np.where(np.isfinite(rom.ref_F213.values))[0][5000])
pmra_s,pmdec_s=10.0,-5.0; dt=EPOCH-2017.5
ra_r=float(rom.ra.values[idxP]); dec_r=float(rom.dec.values[idxP])
ra_s=ra_r-pmra_s*dt/3.6e6/np.cos(np.radians(dec_r)); dec_s=dec_r-pmdec_s*dt/3.6e6
ra_pp,dec_pp=propagate(np.array([ra_s]),np.array([dec_s]),np.array([pmra_s]),np.array([pmdec_s]),np.array([2017.5]))
d,j=rtree.query(unit(ra_pp,dec_pp),distance_upper_bound=chord(60.0))
plant_sep=float(d[0]*206265) if np.isfinite(d[0]) else np.nan
plant_pass=bool(np.isfinite(plant_sep) and plant_sep<0.3 and int(j[0])==idxP)
ctrl.append(dict(control="planted_synthetic",n_infootprint=1,match_0p3as=int(plant_pass),sep_as=plant_sep,roman_idx=idxP))
ctrl_df=pd.DataFrame(ctrl); ctrl_df.to_csv(os.path.join(RES,"controls.csv"),index=False); p(ctrl_df.to_string())
# coverage fractions
cov={"offset0_GminusF213":off0,"main_rows":int(len(main))}
if len(main):
    cov["in_footprint_rows"]=int(main.in_footprint.sum()); cov["in_footprint_frac"]=float(main.in_footprint.mean())
    cov["unique_sources"]=int(main.source_id.nunique())
    cov["in_footprint_unique"]=int(main.loc[main.in_footprint,"source_id"].nunique())
    cov["primary_rows"]=int(main.primary.sum())
    cov["primary_infp"]=int((main.primary&main.in_footprint).sum())
import json as _json
_json.dump(cov,open(os.path.join(RES,"match_summary.json"),"w"),indent=1,default=str)
p("coverage %s"%cov)
open(os.path.join(W,"03_match.log.txt"),"w").write("\n".join(L)+"\n")
print("DONE03")
