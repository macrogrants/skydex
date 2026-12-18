import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, json, io
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from classify_lib import verdict_of, novelty_pre
from taplib import cone
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4m13spec"); os.makedirs(W,exist_ok=True)
C_RA,C_DEC=250.4218,36.4599; R_CONE=0.75; ROMAN_YR=2026.85
def tan(ra,dec):
    return ((ra-C_RA)*np.cos(np.radians(C_DEC))*3600.0,(dec-C_DEC)*3600.0)
def rsep(ra,dec):
    x,y=tan(np.asarray(ra,float),np.asarray(dec,float)); return np.hypot(x,y)/3600.0
prov={}
q=pd.read_csv(os.path.join(ROOT,"work/muse_m13apclass/raw/qso_m13cone.csv"),low_memory=False,dtype={"source_id":str})
g=pd.read_csv(os.path.join(ROOT,"work/muse_m13apclass/raw/galcand_m13cone.csv"),low_memory=False,dtype={"source_id":str})
a=pd.read_csv(os.path.join(ROOT,"work/muse_m13apclass/raw/apclass_m13cone.csv"),low_memory=False,dtype={"source_id":str},usecols=["source_id","ap_classprob_dsc_combmod_star","ap_classprob_dsc_combmod_galaxy","ap_classprob_dsc_combmod_quasar"])
for nm,df in [("qso_candidates",q),("galaxy_candidates",g),("ap_class",a)]:
    prov[nm]="cache_m13apclass_20261213"
    print(nm,"raw rows",len(df),flush=True)
q=q[rsep(q.ra,q.dec)<=R_CONE].copy(); g=g[rsep(g.ra,g.dec)<=R_CONE].copy(); a=a[rsep(a.ra,a.dec)<=R_CONE].copy() if "ra" in a else a
# apclass cache has ra/dec? usecols dropped them; reload clipped via merge with q/g ids later. Just keep all ap rows for ids present.
# live gum/gravlens only if canary PASS
can=json.load(open(os.path.join(W,"canary.json"))) if os.path.exists(os.path.join(W,"canary.json")) else {}
live_ok = can.get("live_canary")=="PASS"
gumq=gumg=None; grav=None
if live_ok:
    for nm,tab,cols in [("gum_qso","gum_qso",["source_id","ra","dec","redshift_qsoc"]),
                        ("gum_galaxy","gum_galaxy",["source_id","ra","dec","redshift_ugc"])]:
        try:
            x,y=tan(C_RA,C_DEC)
            from taplib import tap_query, ESA
            qq=f"SELECT TOP 500000 {','.join(cols)} FROM gaiadr4.{tab} WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{C_RA},{C_DEC},{R_CONE}))"
            df=pd.read_csv(io.StringIO(tap_query(ESA,qq,tries=3)))
            df=df[rsep(df.ra,df.dec)<=R_CONE]
            prov[nm]="own_live_tap"
            if nm=="gum_qso": gumq=df
            else: gumg=df
            print(nm,len(df),flush=True)
        except Exception as e:
            prov[nm]=f"NOT_CHECKED ({str(e)[:120]})"; print(nm,"FAIL",e,flush=True)
    try:
        from taplib import tap_query, ESA
        qq=f"SELECT TOP 500000 source_id,ra,dec,redshift_ugc,redshift_qsoc FROM gaiadr4.grav_lens_redshift WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{C_RA},{C_DEC},{R_CONE}))"
        grav=pd.read_csv(io.StringIO(tap_query(ESA,qq,tries=3))); prov["grav_lens_redshift"]="own_live_tap"; print("grav",len(grav),flush=True)
    except Exception as e:
        prov["grav_lens_redshift"]=f"NOT_CHECKED ({str(e)[:120]})"; grav=None
else:
    for nm in ["gum_qso","gum_galaxy","grav_lens_redshift"]:
        prov[nm]="NOT_CHECKED (live canary FAIL / ESA outage; waiter reruns)"
# assemble per-source rows
base_cols=["source_id","ra","dec","ref_epoch","pmra","pmdec","phot_g_mean_mag","bp_rp","ruwe","parallax","parallax_error"]
def basis(df): return df[[c for c in base_cols if c in df.columns]].copy()
rows={}
for src,df,tag in [("qso",q,"q"),("gal",g,"g")]:
    b=basis(df)
    for _,r in b.iterrows():
        rows.setdefault(str(r.source_id),{c:r.get(c,np.nan) for c in base_cols})
if gumq is not None:
    for _,r in gumq.iterrows(): rows.setdefault(str(r.source_id),{c:r.get(c,np.nan) for c in base_cols})
if gumg is not None:
    for _,r in gumg.iterrows(): rows.setdefault(str(r.source_id),{c:r.get(c,np.nan) for c in base_cols})
qm=q.set_index("source_id"); gm=g.set_index("source_id"); am=a.set_index("source_id")
gqm=(gumq.set_index("source_id") if gumq is not None else None); ggm=(gumg.set_index("source_id") if gumg is not None else None)
out=[]
for sid,row in rows.items():
    sid_int=int(float(sid))
    d=dict(row); d["source_id"]=sid
    d["in_qso"]= sid in qm.index; d["in_gal"]= sid in gm.index
    d["in_gumq"]= gqm is not None and sid in gqm.index; d["in_gumg"]= ggm is not None and sid in ggm.index
    if d["in_qso"]:
        s=qm.loc[sid]; d["q_pQ"]=s.get("q_classprob_dsc_combmod_quasar"); d["q_pG"]=s.get("q_classprob_dsc_combmod_galaxy")
        d["z_qsoc"]=s.get("q_redshift_qsoc"); d["z_qsoc_prob"]=s.get("q_redshift_qsoc_prob"); d["z_qsoc_lo"]=s.get("q_redshift_qsoc_lower"); d["z_qsoc_hi"]=s.get("q_redshift_qsoc_upper")
    elif d["in_gumq"]:
        s=gqm.loc[sid]; d["q_pQ"]=1.0; d["q_pG"]=0.0; d["z_qsoc"]=s.get("redshift_qsoc"); d["z_qsoc_prob"]=np.nan
    if d["in_gal"]:
        s=gm.loc[sid]; d["g_pG"]=s.get("gc_classprob_dsc_combmod_galaxy"); d["g_pQ"]=s.get("gc_classprob_dsc_combmod_quasar"); d["z_gal_ugc"]=s.get("gc_redshift_ugc")
    elif d["in_gumg"]:
        s=ggm.loc[sid]; d["g_pG"]=1.0; d["g_pQ"]=0.0; d["z_gal_ugc"]=s.get("redshift_ugc")
    if sid in am.index:
        s=am.loc[sid]; d["ap_pS"]=s.get("ap_classprob_dsc_combmod_star"); d["ap_pG"]=s.get("ap_classprob_dsc_combmod_galaxy"); d["ap_pQ"]=s.get("ap_classprob_dsc_combmod_quasar")
    cls,z,zk=verdict_of(d); d["cls"]=cls; d["z"]=z; d["zkind"]=zk
    d["r_deg"]=float(rsep([d["ra"]],[d["dec"]])[0]) if np.isfinite(d.get("ra",np.nan)) else np.nan
    out.append(d)
cat=pd.DataFrame(out)
print("cone spec catalogue rows",len(cat),cat.cls.value_counts().to_dict(),flush=True)
# Roman parent
S=pd.read_parquet(os.path.join(ROOT,"work/m13/results/startable.parquet"))
S=S[S.date==1].copy()
print("roman date1",len(S),flush=True)
sx,sy=tan(S.ra.values,S.dec.values); tree=cKDTree(np.column_stack([sx,sy]))
def propagate(catdf):
    ra=np.asarray(catdf.ra,float); dec=np.asarray(catdf.dec,float)
    pmra=np.where(np.isfinite(catdf.pmra.values),catdf.pmra.values,0.0); pmdec=np.where(np.isfinite(catdf.pmdec.values),catdf.pmdec.values,0.0)
    ref=np.where(np.isfinite(catdf.ref_epoch.values),catdf.ref_epoch.values,2017.5); dt=ROMAN_YR-ref
    big=(np.abs(pmra)>10)|(np.abs(pmdec)>10)
    ra2=ra.copy(); dec2=dec.copy()
    ra2[big]=ra[big]+pmra[big]*dt[big]/3.6e6/np.cos(np.radians(dec[big])); dec2[big]=dec[big]+pmdec[big]*dt[big]/3.6e6
    return ra2,dec2,big
def match_roman(catdf,shift_ra_as=0.0,shift_dec_as=0.0):
    ra,dec,big=propagate(catdf)
    x,y=tan(ra+shift_ra_as/3600.0/np.cos(np.radians(C_DEC)),dec+shift_dec_as/3600.0)
    dist,idx=tree.query(np.column_stack([x,y]),k=1)
    return dist,idx,big
for label,sra,sdec in [("real",0,0),("shiftRA60",60,0),("shiftDec60",0,60)]:
    dist,idx,big=match_roman(cat,sra,sdec)
    cat[f"roman_sep_{label}"]=dist
    if label=="real":
        cat["propagated"]=big
        cat["roman_sid"]=S.sid.values[idx]; cat["roman_det"]=S.det.values[idx]
        cat["roman_mag_f146"]=S.m_f146.values[idx]; cat["roman_mag_f062"]=S.m_f062.values[idx]
        cat["roman_nn"]=S.nn.values[idx]; cat["roman_r_arcmin"]=S.r_arcmin.values[idx]; cat["roman_is_ext"]=S.is_ext.values[idx]
        cat["roman_ra"]=S.ra.values[idx]; cat["roman_dec"]=S.dec.values[idx]
cat["novelty_pre"]=[novelty_pre(r, r.roman_sep_real, r.roman_mag_f146) for _,r in cat.iterrows()]
for label in ["shiftRA60","shiftDec60"]:
    cat[f"novelty_pre_{label}"]=[novelty_pre(r, getattr(r,f"roman_sep_{label}"), r.roman_mag_f146) for _,r in cat.iterrows()]
# sanity pair: known separation check (unit) - C to M13 centre offset 1 deg dec = 3600as
assert abs(float(rsep([C_RA],[C_DEC+1])[0])*3600-3600)<1e-6
cat.to_csv(os.path.join(W,"cone_catalogue.csv"),index=False)
summ={
 "provenance":prov,
 "n_qso_candidates_clipped":int(len(q)),"n_galaxy_candidates_clipped":int(len(g)),
 "n_cone_catalogue":int(len(cat)),
 "cls_counts":{k:int(v) for k,v in cat.cls.value_counts().items()},
 "roman_match_le1as":int((cat.roman_sep_real<=1.0).sum()),"roman_match_1_2as":int(((cat.roman_sep_real>1.0)&(cat.roman_sep_real<=2.0)).sum()),
 "novelty_pre_real":int(cat.novelty_pre.sum()),"novelty_pre_shiftRA60":int(cat.novelty_pre_shiftRA60.sum()),"novelty_pre_shiftDec60":int(cat.novelty_pre_shiftDec60.sum()),
 "galaxy_finite_z_roman_le1":int(((cat.cls=="GALAXY")&np.isfinite(cat.z)&(cat.roman_sep_real<=1.0)).sum()),
 "qso_finite_zprob":int(((cat.cls=="QSO")&np.isfinite(cat.z_qsoc)&np.isfinite(cat.z_qsoc_prob)&(cat.z_qsoc_prob>=0.5)).sum()) if "z_qsoc_prob" in cat else None,
}
json.dump(summ,open(os.path.join(W,"build_summary.json"),"w"),indent=1,default=str)
print(json.dumps(summ,indent=1,default=str),flush=True)
