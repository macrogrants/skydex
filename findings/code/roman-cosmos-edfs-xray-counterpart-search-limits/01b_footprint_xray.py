import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import io, json, time, datetime, re
import numpy as np, pandas as pd, requests
UA={"User-Agent":"muse-xray/1.0 (public catalogue cross-match)"}
SIMBAD="https://simbad.harvard.edu/simbad/sim-tap/sync"
OUT="work/muse_xray"; os.makedirs(OUT,exist_ok=True)
log=open(f"{OUT}/01b_log.txt","w")
def say(*a):
    s=" ".join(str(x) for x in a); print(s,flush=True); log.write(s+"\n"); log.flush()
def tap(url,q,timeout=120):
    for attempt in range(3):
        try:
            r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="100000",QUERY=q),headers=UA,timeout=timeout)
            if r.status_code==200 and not r.text.lstrip().startswith("<"):
                return pd.read_csv(io.StringIO(r.text)), f"OK {r.status_code}"
            say("TAP bad",r.status_code,r.text[:200])
        except Exception as e:
            say("TAP err",repr(e)[:300]); time.sleep(5*(attempt+1))
    return None,"FAILED"
ctrl,st=tap(SIMBAD,"SELECT TOP 5 main_id, ra, dec, otype FROM basic WHERE main_id='M 31'")
say("SIMBAD control M31:",st, ctrl.to_dict("records") if ctrl is not None else None)
if ctrl is None or len(ctrl)==0: raise SystemExit("control failed")
for prog in ["1049","1062"]:
    meta=pd.read_csv(f"work/highz/cat/{prog}/meta_0.csv").drop_duplicates("cell")
    meta["proj"]=meta.cell.str[:6]
    meta["gx"]=meta.cell.str.extract(r'x(\d+)y')[0].astype(int); meta["gy"]=meta.cell.str.extract(r'y(\d+)')[0].astype(int)
    steps=[]
    for _,g in meta.groupby("proj"):
        for _,row in g.groupby("gy"):
            r=row.sort_values("gx"); steps += list(np.abs(np.diff(r.ra_c.values)))
        for _,row in g.groupby("gx"):
            r=row.sort_values("gy"); steps += list(np.abs(np.diff(r.dec_c.values)))
    side=float(np.median([s for s in steps if s>0.01]))
    say(f"\n=== {prog} cells={len(meta)} proj={meta.proj.value_counts().to_dict()} cell_side_deg={side:.5f}")
    ra_c=meta.ra_c.values; dec_c=meta.dec_c.values
    def in_cells(ra,dec):
        ra=np.asarray(ra,float); dec=np.asarray(dec,float); inside=np.zeros(len(ra),bool)
        # chunk over cells via broadcasting in blocks
        for i in range(0,len(ra),2000):
            d_ra=np.abs(ra[i:i+2000,None]-ra_c[None,:]); d_dec=np.abs(dec[i:i+2000,None]-dec_c[None,:])
            inside[i:i+2000]=((d_ra<=side/2)&(d_dec<=side/2)).any(axis=1)
        return inside
    ramin,ramax=ra_c.min()-0.2,ra_c.max()+0.2; decmin,decmax=dec_c.min()-0.2,dec_c.max()+0.2
    gx,gy=np.meshgrid(np.arange(ra_c.min()-side,ra_c.max()+side,0.005),np.arange(dec_c.min()-side,dec_c.max()+side,0.005))
    inside=in_cells(gx.ravel(),gy.ravel()).reshape(gx.shape)
    area=float(inside.sum()*(0.005**2)*np.cos(np.deg2rad(dec_c.mean())))
    say(f"cell-union area_deg2~{area:.3f} bbox ra[{ramin:.3f},{ramax:.3f}] dec[{decmin:.3f},{decmax:.3f}] (query box)")
    q=(f"SELECT main_id, ra, dec, otype FROM basic WHERE otype='X' AND ra BETWEEN {ramin:.5f} AND {ramax:.5f} "
       f"AND dec BETWEEN {decmin:.5f} AND {decmax:.5f}")
    df,st=tap(SIMBAD,q); say("SIMBAD X box:",st,"rows",0 if df is None else len(df))
    if df is None: continue
    df.to_csv(f"{OUT}/simbadX_box_{prog}.csv",index=False)
    df["in_footprint"]=in_cells(df.ra.values,df.dec.values)
    inf=df[df.in_footprint].copy(); inf.to_csv(f"{OUT}/xray_in_footprint_{prog}.csv",index=False)
    say(f"{prog}: box={len(df)} in_cell_footprint={len(inf)}")
    if len(inf):
        pref=inf.main_id.astype(str).str.extract(r'^([^ ]+)')[0].str[:12]
        say(pref.value_counts().head(15).to_dict())
    json.dump(dict(prog=prog,n_cells=len(meta),cell_side=side,area_deg2=area,query_bbox=[ramin,ramax,decmin,decmax],n_box=len(df),n_foot=len(inf)),open(f"{OUT}/footprint_{prog}.json","w"),indent=1)
say("done")
