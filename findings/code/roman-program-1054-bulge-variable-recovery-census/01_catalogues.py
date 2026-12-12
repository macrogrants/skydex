import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Build on-disk catalogues (VSX primary, VIVACE + OGLE-OCVS secondary),
astrometry check on known pairs, footprint assignment, and matches to the
existing Roman products (bulge varindex night-2 and twoepoch E1->E2).
Implements work/muse_bulgecross/RULES.md frozen 2026-12-12T20:34Z.
Usage: 01_catalogues.py   (run from project root, .venv/bin/python)
"""
import glob, json, numpy as np, pandas as pd
from scipy.spatial import cKDTree

ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK = os.path.join(ROOT, "work/muse_bulgecross")
EXTB = os.path.join(ROOT, "work/bulge/ext")          # read-only
EXT2 = os.path.join(ROOT, "work/bulge2/ext")          # read-only
C0 = np.cos(np.radians(-29.4))
ARCSEC = 3600.0

def load_vsx():
    dd=[]
    for f in sorted(glob.glob(os.path.join(EXTB,"vsx_f?.tsv"))):
        d=pd.read_csv(f,sep="\t",comment="#",header=None,dtype=str,
            names=["OID","Name","V","Type","ra","dec","max","n_max","min","n_min","Period"])
        d=d[pd.to_numeric(d.ra,errors="coerce").notna()]; dd.append(d)
    d=pd.concat(dd).drop_duplicates("OID").reset_index(drop=True)
    for c in ("ra","dec","max","min","Period"):
        d[c]=pd.to_numeric(d[c],errors="coerce")
    for c in ("Name","Type","n_max","n_min"):
        d[c]=d[c].fillna("").str.strip()
    d["amp"]=np.where(d["min"]<d["max"], d["min"], d["min"]-d["max"])
    d["cls"]=d.Type.str.replace(r"[:|/].*","",regex=True).replace("","(blank)")
    d["catalogue"]="VSX"
    d["cat_id"]=d.OID.astype(str); d["cat_mag"]=d["max"]; d["cat_mag_band"]=d.n_max
    return d

def load_vivace():
    dd=[]
    for f in sorted(glob.glob(os.path.join(EXTB,"vivace_f?.tsv"))):
        d=pd.read_csv(f,sep="\t",comment="#",header=None,dtype=str,
            names=["VIVACE","Class","Prob","Period","ra","dec"])
        d=d[pd.to_numeric(d.ra,errors="coerce").notna()]; dd.append(d)
    d=pd.concat(dd).drop_duplicates("VIVACE").reset_index(drop=True)
    d["VIVACE"]=d.VIVACE.str.strip(); d["Class"]=d.Class.fillna("").str.strip()
    for c in ("ra","dec","Period","Prob"): d[c]=pd.to_numeric(d[c],errors="coerce")
    d["cls"]=d.Class.replace("","(blank)"); d["amp"]=np.nan; d["cat_mag"]=np.nan; d["cat_mag_band"]=""
    d["catalogue"]="VIVACE"; d["cat_id"]="VIVACE "+d.VIVACE.astype(str)
    d["Name"]=d.cat_id; d["Type"]=d.Class
    return d

def load_ocvs():
    d=pd.read_csv(os.path.join(ROOT,"work/bulge2/known_variables.csv"),low_memory=False)
    d=d[d.src=="OGLE-OCVS"].copy().reset_index(drop=True)
    d["cls"]=d.cls.astype(str); d["Period"]=np.nan; d["amp"]=np.nan; d["cat_mag"]=np.nan; d["cat_mag_band"]=""
    d["catalogue"]="OGLE-OCVS"; d["cat_id"]=d.name.astype(str); d["Type"]=d.cls; d["Name"]=d.name.astype(str)
    return d[["catalogue","cat_id","Name","Type","cls","ra","dec","Period","amp","cat_mag","cat_mag_band"]]

def tree(ra,dec): return cKDTree(np.c_[ra*C0,dec]*ARCSEC)
def match(ra,dec,T,r_arcsec):
    d,j=T.query(np.c_[ra*C0,dec]*ARCSEC,distance_upper_bound=r_arcsec)
    return np.isfinite(d), j, d

def footprint_flags(ra,dec):
    G=np.load(os.path.join(ROOT,"work/bulge2/footprint_grid.npz"))
    rag,decg=G["ra"],G["dec"]
    ix=np.clip(np.round((ra-rag[0])/(rag[1]-rag[0])).astype(int),0,len(rag)-1)
    iy=np.clip(np.round((dec-decg[0])/(decg[1]-decg[0])).astype(int),0,len(decg)-1)
    inb=(ra>rag[0])&(ra<rag[-1])&(dec>decg[0])&(dec<decg[-1])
    out={}
    for k in ("F146_E1","F146_E2"):
        out[k]=np.where(inb,G[k][iy,ix],0)
    out["in_foot"]= (out["F146_E1"]>0)|(out["F146_E2"]>0)
    out["nF146_E1"]=out["F146_E1"]; out["nF146_E2"]=out["F146_E2"]
    return out

def main():
    os.makedirs(WORK,exist_ok=True)
    log=[]
    def P(s): print(s,flush=True); log.append(str(s))
    # exposures (state both nights)
    ex=pd.read_csv(os.path.join(ROOT,"data/index/exposures_1054.csv"))
    e1=int(((ex.filt=="F146")&(ex.mjd_mid<61305)).sum()); e2=int(((ex.filt=="F146")&(ex.mjd_mid>=61305)).sum())
    P(f"F146 exposures in exposures_1054.csv: E1(2026-09-15/16, MJD<61305)={e1}  E2(2026-09-29/30)={e2}  total F146={int((ex.filt==chr(70)+chr(49)+chr(52)+chr(54)).sum())}  all-filter exposures={len(ex)}")
    open(os.path.join(WORK,"exposures.txt"),"w").write("\n".join(log)+"\n")
    # Roman products
    usecols=["unit","star","in_sample","ra","dec","mag","sig","vchi2","vrange","sin_dchi","sin_P","sin_amp"]
    S=pd.concat([pd.read_csv(f,usecols=usecols) for f in sorted(glob.glob(os.path.join(ROOT,"work/bulge/varindex/f?_n2_wfi??.csv")))],ignore_index=True)
    S=S[np.isfinite(S.ra)&np.isfinite(S.dec)].reset_index(drop=True)
    P(f"varindex (E2) stars with finite ra/dec: {len(S)}")
    tcols=["ra","dec","dm_aper04","dm_aper02","dm_aper08","z","sel","sig_dm","m2_aper04","field","det2","i2","det1","i1","x1","y1","x2","y2","n1exp"]
    T=pd.read_parquet(os.path.join(ROOT,"work/bulge/twoepoch/selected_all.parquet"),columns=tcols)
    P(f"twoepoch (E1->E2) stars: {len(T)}")
    tS=tree(S.ra.values,S.dec.values); tT=tree(T.ra.values,T.dec.values)
    cats={"VSX":load_vsx(),"VIVACE":load_vivace(),"OGLE-OCVS":load_ocvs()}
    offsets={}
    # astrometry known-pair controls (before main match; offsets from preliminary 0.3in matches per catalogue)
    ctrl_lines=[]
    results={}
    for name,d in cats.items():
        m0,j0,d0=match(d.ra.values,d.dec.values,tS,0.3)
        if m0.sum()>=5:
            ora=float(np.median(S.ra.values[j0[m0]]-d.ra.values[m0])); ode=float(np.median(S.dec.values[j0[m0]]-d.dec.values[m0]))
        else:
            ora,ode=0.0,0.0
        offsets[name]=dict(ora_deg=ora,ode_deg=ode,ora_arcsec=ora*C0*ARCSEC,ode_arcsec=ode*ARCSEC,n_prelim=int(m0.sum()))
        ra_c=d.ra.values+ora; dec_c=d.dec.values+ode
        mv,jv,dv=match(ra_c,dec_c,tS,0.2)
        mt,jt,dt=match(d.ra.values,T.ra.values if False else d.dec.values,tT,0.25) if False else match(ra_c,dec_c,tT,0.25)
        fp=footprint_flags(d.ra.values,d.dec.values)
        d=d.copy()
        d["in_foot"]=fp["in_foot"]; d["nF146_E1"]=fp["nF146_E1"]; d["nF146_E2"]=fp["nF146_E2"]
        d["match_varindex"]=mv; d["sep_varindex_arcsec"]=np.where(mv,dv,np.nan)
        d["unit"]=np.where(mv,S.unit.values[np.clip(jv,0,len(S)-1)],""); d["star"]=np.where(mv,S.star.values[np.clip(jv,0,len(S)-1)],np.nan)
        for c in ("vchi2","vrange","sin_dchi","sin_P","sin_amp","mag","sig","in_sample"):
            d["roman_"+c]=np.where(mv,S[c].values[np.clip(jv,0,len(S)-1)],np.nan)
        d["match_twoepoch"]=mt; d["sep_twoepoch_arcsec"]=np.where(mt,dt,np.nan)
        for c in tcols[2:]:
            d["te_"+c]=np.where(mt,T[c].values[np.clip(jt,0,len(T)-1)],np.nan)
        d["match_either"]=mv|mt
        results[name]=d
        P(f"{name}: rows={len(d)} in_foot={int(d.in_foot.sum())} match_varindex={int(mv.sum())} match_twoepoch={int(mt.sum())} match_either={int(d.match_either.sum())} offset=({ora*C0*3600:+.3f}in,{ode*3600:+.3f}in) prelim_n={int(m0.sum())}")
        d.to_csv(os.path.join(WORK,f"matched_{name.replace(chr(45),chr(95))}.csv"),index=False)
    # known-pair controls
    for lab,catname,ra0,dec0 in [("OGLE-BLG-LPV-253773","VSX",268.51908,-28.69929),
                                  ("VIVACE 375590","VIVACE",268.03723669,-29.44982603)]:
        d=results[catname]
        sep=np.hypot((d.ra.values-ra0)*C0,d.dec.values-dec0)*3600
        i=int(np.argmin(sep))
        row=d.iloc[i]
        ctrl_lines.append(f"{lab} in {catname}: nearest catalogue row {row.cat_id} at {sep[i]:.2f} arcsec, match_varindex={bool(row.match_varindex)} sep_varindex={row.sep_varindex_arcsec} unit={row.unit} star={row.star}")
        P(ctrl_lines[-1])
    # also VSX row named LPV-253773 search by name substring
    d=results["VSX"]; sel=d[d.Name.astype(str).str.contains("253773",na=False)]
    P(f"VSX rows with Name containing 253773: {len(sel)}")
    for _,r in sel.iterrows(): P(f"  {r.Name} ra={r.ra} dec={r.dec} match_varindex={bool(r.match_varindex)} sep={r.sep_varindex_arcsec}")
    json.dump(offsets,open(os.path.join(WORK,"match_offsets.json"),"w"),indent=1)
    open(os.path.join(WORK,"astrometry.txt"),"w").write("\n".join(log+ctrl_lines)+"\n")
    # all-star baselines for later steps
    json.dump(dict(n_varindex=int(len(S)),n_twoepoch=int(len(T)),
                   thr99=float(np.nanpercentile(S.vchi2,99)),thr999=float(np.nanpercentile(S.vchi2,99.9)),
                   frac_te_E1=float(((T.dm_aper04.abs()>=0.25)&(T.z.abs()>=5)).mean()),
                   frac_te_sel=float(T.sel.mean())),open(os.path.join(WORK,"baselines.json"),"w"),indent=1)
    P("baselines: "+open(os.path.join(WORK,"baselines.json")).read().replace(chr(10)," "))

if __name__=="__main__":
    main()
