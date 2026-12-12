"""Build frozen muse_spiral parent, ranking, top-20 and matched controls per field.
Rules: work/muse_spiral/RULES.md (frozen 2026-12-12, before ranking/pixels).
Ranking: 0.35*pct(log semi)+0.25*pct(-m158)+0.25*pct(log sn08)+0.15*pct(-ell), greedy >=3arcsec.
Controls: 15/field greedy nearest-neighbour matches to top-20 in (m158/0.3, log semi/0.15),
same parent, >=3arcsec from top-20 and each other, seeded tie-break 20261212.
Colour: median aper08 within 0.5arcsec in rep/found cell L4 rows, f106 preferred else f062.
usage: 01_build.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings, json, glob; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
os.makedirs("work/muse_spiral", exist_ok=True)
def sep(ra1,dec1,ra2,dec2):
    return 3600*np.hypot((np.asarray(ra1,float)-np.asarray(ra2,float))*np.cos(np.radians(np.asarray(dec1,float))), np.asarray(dec1,float)-np.asarray(dec2,float))
# ---- cell lookup (copied logic from muse_dustlane stamps, for colour fallback only) ----
PS=0.055/3600.0
def load_cells(prog):
    m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob("work/highz/cat/%s/meta_*.csv"%prog))],ignore_index=True)
    m=m.drop_duplicates("cell").set_index("cell")[["ra_ref","dec_ref","x_ref","y_ref","ra_c","dec_c"]].astype(float)
    a0,d0=np.radians(m.ra_ref),np.radians(m.dec_ref); a,d=np.radians(m.ra_c),np.radians(m.dec_c)
    cosc=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0)
    xi=np.degrees(np.cos(d)*np.sin(a-a0)/cosc)/PS
    fam=np.where(abs(m.x_ref.values-xi.values-2499.5)<3,"L",np.where(abs(m.x_ref.values+xi.values-2499.5)<3,"R","?"))
    m["family"]=fam
    return m[m.family=="L"]
def sky2pix(C,cell,ra,dec):
    c=C.loc[cell]; a0,d0=np.radians(c.ra_ref),np.radians(c.dec_ref)
    a,d=np.radians(np.asarray(ra,float)),np.radians(np.asarray(dec,float))
    cosc=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0)
    xi=np.cos(d)*np.sin(a-a0)/cosc; eta=(np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(a-a0))/cosc
    return float(c.x_ref-np.degrees(xi)/PS), float(c.y_ref+np.degrees(eta)/PS)
def find_cell(C,ra,dec):
    d2=((C.ra_c-ra)*np.cos(np.radians(dec)))**2+(C.dec_c-dec)**2
    for cell in d2.nsmallest(6).index:
        x,y=sky2pix(C,cell,ra,dec)
        if 100<=x<4900 and 100<=y<4900: return cell,x,y
    return None
def add_colour(df,prog,C):
    colours=[]; cfilt=[]; cn=[]; ccell=[]
    for r in df.itertuples():
        cell,x,y=None,None,None
        if isinstance(r.rep_cell,str) and r.rep_cell not in ("nan","") and np.isfinite(r.rep_x):
            cell,x,y=r.rep_cell,float(r.rep_x),float(r.rep_y)
        else:
            fc=find_cell(C,float(r.ra),float(r.dec))
            if fc: cell,x,y=fc
        val=np.nan; filt_used=""; nused=0
        if cell is not None:
            try:
                d=pd.read_parquet("work/highz/cat/%s/%s.parquet"%(prog,cell),columns=["x_centroid","y_centroid","aper08_flux","filt"])
                d["filt"]=d.filt.astype(str).str.lower()
                dist=np.hypot(d.x_centroid.values-x,d.y_centroid.values-y)
                mm158=(d.filt.values=="f158")&(dist<=9.09)&(d.aper08_flux.values>0)
                f158flux=float(np.median(d.aper08_flux.values[mm158])) if mm158.sum()>=1 else np.nan
                for f in ("f106","f062"):
                    mm=(d.filt.values==f)&(dist<=9.09)&(d.aper08_flux.values>0)
                    if mm.sum()>=1 and np.isfinite(f158flux) and f158flux>0:
                        fl=float(np.median(d.aper08_flux.values[mm])); val=-2.5*np.log10(fl/f158flux); filt_used=f; nused=int(mm.sum()); break
            except Exception as e:
                print("colour fail",prog,cell,repr(e)[:80],flush=True)
        colours.append(val); cfilt.append(filt_used); cn.append(nused); ccell.append(cell if cell else "")
    df=df.copy(); df["colour_mag"]=colours; df["colour_filt"]=cfilt; df["colour_nrows"]=cn; df["colour_cell"]=ccell
    return df

clear=pd.read_csv("work/muse_mergers/clear.csv")
summ=[]
for prog in ["1049","1062","1084"]:
    G=pd.read_parquet("work/muse_mergers/parent_%s.parquet"%prog)
    parent=G[(G.m158>=18.0)&(G.m158<=23.0)&(G.sn08>=20)&(G.extf>0.5)&(G.ellipticity<=0.40)&
             (G.semimajor>=0.80)&(G.semimajor<=3.0)&(G.r50>=0.35)&(G.nn_distance>=3.0)&(G.psf_flags==0)&
             (G.nrows>=3)&(G.nvis>=2)].copy()
    def pct(x): return pd.Series(x).rank(pct=True,method="average").values
    parent["spiral_score"]=0.35*pct(np.log10(np.clip(parent.semimajor.values,1e-3,None)))+0.25*pct(-parent.m158.values)+0.25*pct(np.log10(np.clip(parent.sn08.values,1e-3,None)))+0.15*pct(-parent.ellipticity.values)
    parent=parent.sort_values(["spiral_score","ra","dec"],ascending=[False,True,True]).reset_index(drop=True)
    parent["spiral_rank"]=np.arange(1,len(parent)+1); parent["prog"]=prog
    idx=[]; sra=[]; sdec=[]
    for i in range(len(parent)):
        r=parent.iloc[i]
        if all(sep(r.ra,r.dec,a,b)>3.0 for a,b in zip(sra,sdec)):
            idx.append(i); sra.append(r.ra); sdec.append(r.dec)
        if len(idx)>=20: break
    top=parent.iloc[idx].copy()
    # matched controls
    cand=parent.drop(index=top.index).copy().reset_index(drop=True)
    mask=np.ones(len(cand),bool)
    for a,b in zip(sra,sdec): mask &= sep(cand.ra.values,cand.dec.values,a,b)>3.0
    cand=cand[mask].reset_index(drop=True)
    rng=np.random.default_rng(20261212)
    cand["tie"]=rng.random(len(cand))
    cand["_used"]=False
    picked=[]; cra=[]; cdec=[]
    for _,t in top.head(15).iterrows():
        avail=~cand["_used"].values
        dd=((cand.m158.values-float(t.m158))/0.3)**2+((np.log10(cand.semimajor.values)-np.log10(float(t.semimajor)))/0.15)**2
        for a,b in zip(cra,cdec): dd=np.where(sep(cand.ra.values,cand.dec.values,a,b)>3.0,dd,np.inf)
        dd=np.where(avail,dd,np.inf)
        # seeded tie-break: sort by (dd rounded to 1e-9, tie)
        order=np.lexsort((cand["tie"].values,np.round(dd,9)))
        j=int(order[0]); cand.loc[j,"_used"]=True
        picked.append(j); cra.append(float(cand.ra.iloc[j])); cdec.append(float(cand.dec.iloc[j]))
    controls=cand.iloc[picked].copy()
    for df in (top,controls):
        dmin=np.full(len(df),1e9)
        for r in clear.itertuples(): dmin=np.minimum(dmin,sep(df.ra.values,df.dec.values,r.ra,r.dec))
        df["mergers_overlap_arcsec"]=dmin; df["is_mergers_overlap"]=dmin<=10.0
    C=load_cells(prog)
    top=add_colour(top,prog,C); controls=add_colour(controls,prog,C)
    parent.to_parquet("work/muse_spiral/parent_%s.parquet"%prog,index=False)
    top.to_csv("work/muse_spiral/top20_%s.csv"%prog,index=False)
    controls.to_csv("work/muse_spiral/controls15_%s.csv"%prog,index=False)
    s=dict(prog=prog,mergers_parent=int(len(G)),spiral_parent=int(len(parent)),top_n=int(len(top)),controls_n=int(len(controls)),
           top_colour_valid=int(np.isfinite(top.colour_mag).sum()),ctl_colour_valid=int(np.isfinite(controls.colour_mag).sum()),
           top_merger_overlap=int(top.is_mergers_overlap.sum()),ctl_merger_overlap=int(controls.is_mergers_overlap.sum()),
           top_ranks=top["spiral_rank"].astype(int).tolist())
    summ.append(s); print(json.dumps(s)[:500],flush=True)
    print(top[["ra","dec","m158","spiral_score","ellipticity","semimajor","r50","colour_mag","colour_filt"]].to_string(index=False),flush=True)
    print(controls[["ra","dec","m158","spiral_score","ellipticity","semimajor","r50","colour_mag","colour_filt"]].to_string(index=False),flush=True)
open("work/muse_spiral/build_summary.json","w").write(json.dumps(summ,indent=1))
print("done")
