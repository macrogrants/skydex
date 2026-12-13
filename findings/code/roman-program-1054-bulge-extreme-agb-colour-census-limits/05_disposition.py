import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, subprocess, sys, collections
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_bulgeagb"
P=pd.read_parquet(f"{W}/passers_allcols.parquet") if os.path.exists(f"{W}/passers_allcols.parquet") else pd.DataFrame()
try: PX=pd.read_csv(f"{W}/pixel_checks.csv")
except Exception: PX=pd.DataFrame()
px={}; lat={}
if len(PX):
    for _,r in PX.iterrows(): px[(round(float(r.ra),6),round(float(r.dec),6))]=bool(r.pixel_pass); lat[(round(float(r.ra),6),round(float(r.dec),6))]=str(r.latent_pass)
def load_sim():
    try: s=pd.read_csv(f"{W}/simbad_box.csv"); return s
    except Exception: return pd.DataFrame()
sim=load_sim()
lpv=[]
bc=f"{ROOT}/work/muse_bulgecross"
for fn,keep,nm in [("matched_OGLE_OCVS.csv",("lpv","o3lpv"),"OGLE"),("matched_VSX.csv",("M","SR","SRS","SRA","SRB"),"VSX"),("matched_VIVACE.csv",("LPV",),"VIVACE")]:
    try:
        t=pd.read_csv(f"{bc}/{fn}",usecols=["cat_id","cls","ra","dec"],low_memory=False); t=t[t.cls.astype(str).isin(keep)&np.isfinite(t.ra)&np.isfinite(t.dec)]; t["source"]=nm; lpv.append(t)
    except Exception as e: print("lpv load fail",nm,e,flush=True)
LPV=pd.concat(lpv,ignore_index=True) if lpv else pd.DataFrame(columns=["cat_id","cls","ra","dec","source"])
CACHE={}
def nearest(cat,ra,dec,off=0.0,idcol="main_id"):
    if not len(cat): return ("","",np.nan)
    key=(idcol,len(cat))
    if key not in CACHE:
        xy=np.c_[cat.ra.to_numpy(float)*np.cos(np.radians(cat.dec.to_numpy(float))),cat.dec.to_numpy(float)]*3600
        CACHE[key]=cKDTree(xy)
    ddec=dec+off/3600.
    q=np.array([ra*np.cos(np.radians(ddec)),ddec])*3600; d,j=CACHE[key].query(q,k=1)
    ot=str(cat.otype.iloc[j]) if "otype" in cat.columns else str(cat.cls.iloc[j])+":"+str(cat.source.iloc[j])
    return (str(cat[idcol].iloc[j]) if idcol in cat.columns else str(cat.cat_id.iloc[j]),ot,float(d))
rows=[]
for _,r in P.iterrows():
    sid,ot,sep=nearest(sim,float(r.ra),float(r.dec)) if len(sim) else ("","",np.nan)
    lid,lot,lsep=nearest(LPV,float(r.ra),float(r.dec),idcol="cat_id") if len(LPV) else ("","",np.nan)
    known_s = np.isfinite(sep) and sep<2.0; known_l = np.isfinite(lsep) and lsep<2.0
    if known_s: oc=f"SIMBAD {ot}"
    elif known_l: oc=f"known LPV {lot}"
    else: oc="unmatched (SIMBAD box + on-disk LPV tables)"
    key=(round(float(r.ra),6),round(float(r.dec),6)); checked=key in px; pp=px.get(key,False)
    cn="c106_158" if r.subfield=="SC" else ("c_062_184" if r.subfield=="SA" else "c_087_213")
    c2=float(r.c129_158) if r.subfield=="SC" else np.nan
    nn=float(r.nn158) if r.subfield=="SC" else float(r.nn_ref); sharp=float(r.sharp158) if r.subfield=="SC" else float(r.sharp_ref); ext=bool(r.ext158) if r.subfield=="SC" else bool(r.ext_ref)
    if checked and not pp: disp="artefact (pixel fail)"
    elif checked and pp and oc!="unmatched (SIMBAD box + on-disk LPV tables)": disp=oc+" (pixel pass)"
    elif checked and pp: disp="unmatched pixel-pass (not promoted)"
    elif oc!="unmatched (SIMBAD box + on-disk LPV tables)": disp=oc+" (catalogue only; pixel not checked, cap 48)"
    else: disp="unmatched (catalogue only; pixel not checked)"
    rows.append(dict(subfield=r.subfield,ra=r.ra,dec=r.dec,m_ref=r.m_ref,c_primary=float(r[cn]),c_secondary=c2,sig=r.sig,nn_as=nn,sharp_ref=sharp,ext_ref=ext,simbad_id=sid if known_s else "",simbad_otype=ot if known_s else "",simbad_sep=sep,lpv_id=lid if known_l else "",lpv_cls=lot if known_l else "",lpv_sep=lsep,pixel_checked=checked,pixel_pass=(pp if checked else ""),latent_pass=(lat.get(key,"") if checked else ""),disposition=disp))
D=pd.DataFrame(rows); D.to_csv(f"{W}/disposition.csv",index=False)
print("dispositions:",collections.Counter(D.disposition).most_common() if len(D) else {},flush=True)
def n_match(cat,off,idcol):
    n=0
    for _,r in P.iterrows():
        _,_,sep=nearest(cat,float(r.ra),float(r.dec),off,idcol)
        if np.isfinite(sep) and sep<2: n+=1
    return n
srows=[]
if len(sim): srows+=[dict(control="simbad_lt2as_real",n=n_match(sim,0,"main_id")),dict(control="simbad_lt2as_decplus60as",n=n_match(sim,60,"main_id"))]
if len(LPV): srows+=[dict(control="lpv_lt2as_real",n=n_match(LPV,0,"cat_id")),dict(control="lpv_lt2as_decplus60as",n=n_match(LPV,60,"cat_id"))]
if len(PX):
    inp=PX[["ra","dec"]].copy(); inp["id"]=[f"pix{i}" for i in range(len(inp))]; inp.to_csv(f"{W}/skydex_input.csv",index=False)
    try:
        out=subprocess.run([sys.executable,f"{ROOT}/code/skydex/match.py","--csv",f"{W}/skydex_input.csv","ra","dec","id","10"],capture_output=True,text=True,timeout=600,cwd=ROOT)
        open(f"{W}/skydex_matches.txt","w").write(out.stdout+"\nSTDERR\n"+out.stderr); srows.append(dict(control="skydex_match_lines_lt10as_pixel_subset",n=int(out.stdout.count("roman-")))); print("skydex rc",out.returncode,flush=True)
    except Exception as ex: print("skydex fail",type(ex).__name__,ex,flush=True)
pd.DataFrame(srows).to_csv(f"{W}/known_checks.csv",index=False); print(srows,flush=True); print("done disposition",flush=True)
