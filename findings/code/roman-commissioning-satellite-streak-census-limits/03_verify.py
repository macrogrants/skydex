import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import sys, subprocess
sys.path.insert(0,"code")
import numpy as np, pandas as pd
from s3util import get
W="work/muse_satstreak"; TMP=f"{W}/tmpcat"; os.makedirs(TMP,exist_ok=True)
C=pd.read_csv(f"{W}/candidates_stageA.csv") if os.path.exists(f"{W}/candidates_stageA.csv") else pd.DataFrame()
EXP=pd.read_csv(f"{W}/exposures_frozen.csv")
def cat_path(prog,exp,filt,det):
    fl=str(filt).lower(); key=f"roman/public/{prog}/L4/{exp}_wfi{int(det):02d}_{fl}_cat.parquet"; dest=f"{TMP}/cat_tmp.parquet"
    try:
        get(key,dest); d=pd.read_parquet(dest); os.remove(dest); return d
    except Exception as e:
        if os.path.exists(dest): os.remove(dest)
        return None
def seg_dist_pix(x,y,c):
    x1,y1,x2,y2=c["x1"],c["y1"],c["x2"],c["y2"]
    vx,vy=x2-x1,y2-y1; L2=vx*vx+vy*vy
    t=np.clip(((x-x1)*vx+(y-y1)*vy)/max(L2,1e-9),0,1)
    px=x1+t*vx; py=y1+t*vy
    return np.hypot(x-px,y-py),t
# mover predictions
movers=None
mf="work/movers/candidates/candidates_final.csv"
if os.path.exists(mf):
    try:
        movers=pd.read_csv(mf); movers["tmid"]=pd.to_datetime(movers["utc_mid"],errors="coerce")
    except Exception: movers=None
def mover_on_segment(c):
    if movers is None or not np.isfinite(c.get("ra_mid",np.nan)): return "",np.nan
    try: tmid=pd.to_datetime(c["start"])+pd.Timedelta(seconds=float(c["exptime"])/2)
    except Exception: return "",np.nan
    dt_h=((tmid-movers["tmid"]).dt.total_seconds()/3600).values
    sel=np.abs(dt_h)<24*90
    if not sel.any(): return "",np.nan
    m=movers[sel]; dth=dt_h[sel]
    ra_pred=m["ra"].values + (m["rateE"].values*dth/3600.0)/np.cos(np.radians(c["dec_mid"]))
    dec_pred=m["dec"].values + m["rateN"].values*dth/3600.0
    # planar coords arcsec relative segment midpoint
    def xy(ra,dec): return (ra-c["ra_mid"])*3600*np.cos(np.radians(c["dec_mid"])),(dec-c["dec_mid"])*3600
    ax,ay=xy(c["ra1"],c["dec1"]); bx,by=xy(c["ra2"],c["dec2"]); px,py=xy(ra_pred,dec_pred)
    vx,vy=bx-ax,by-ay; L2=vx*vx+vy*vy
    t=np.clip(((px-ax)*vx+(py-ay)*vy)/max(L2,1e-9),0,1); dist=np.hypot(px-(ax+t*vx),py-(ay+t*vy))
    j=int(np.argmin(dist))
    if dist[j]<2.0: return str(m["id"].values[j]),float(dist[j])
    return "",float(dist[j])
# paired-exposure catalogue cache for static check + prev exposure lookup
prog_exp={}
for prog in EXP.prog.unique():
    try:
        d=pd.read_csv(f"data/index/exposures_{prog}.csv"); d["t"]=pd.to_datetime(d.start); prog_exp[str(prog)]=d.sort_values("t").reset_index(drop=True)
    except Exception: prog_exp[str(prog)]=None
rows=[]
if len(C):
    C=C.reset_index(drop=True)
    C["cat_status"]=""; C["bright_on_axis"]=""; C["bright_nearest_arcsec"]=np.nan; C["cat_mid_dist_arcsec"]=np.nan
    C["static_other_exp"]=""; C["latent_prev_bright"]="not-checked"
    # group catalogue checks
    for (prog,exp,filt,det),g in C.groupby(["prog","exp","filt","det"]):
        cat=cat_path(prog,exp,filt,det)
        if cat is None:
            C.loc[g.index,"cat_status"]="not-checked-no-L4"; continue
        C.loc[g.index,"cat_status"]="ok"
        try:
            xs=cat["x_psf"].values.astype(float); ys=cat["y_psf"].values.astype(float)
            pf=cat["psf_flux"].values.astype(float); mag=np.where(pf>0,31.4-2.5*np.log10(np.where(pf>0,pf,np.nan)),np.nan)
        except Exception:
            C.loc[g.index,"cat_status"]="not-checked-schema"; continue
        for idx in g.index:
            c=C.loc[idx]
            dist,_=seg_dist_pix(xs,ys,c); dist_arc=dist*0.11
            selb=(mag<19)&np.isfinite(dist_arc)
            if selb.any():
                j=np.nanargmin(np.where(selb,dist_arc,np.inf))
                C.loc[idx,"bright_nearest_arcsec"]=float(dist_arc[j]); C.loc[idx,"bright_on_axis"]=bool(dist_arc[j]<10)
            dmid=np.hypot((xs-c["cx"])*0.11,(ys-c["cy"])*0.11)
            if np.isfinite(dmid).any(): C.loc[idx,"cat_mid_dist_arcsec"]=float(np.nanmin(dmid))
        # static check: paired other frozen exposure (same prog, cls first<->later nearest time) same det
        # find other frozen exp for group
        others=EXP[(EXP.prog==prog)&(EXP.exp!=exp)]
        if len(others):
            # nearest in time
            t0=pd.to_datetime(EXP[(EXP.exp==exp)]["start"].iloc[0]) if (EXP.exp==exp).any() else None
            if t0 is not None:
                others=others.assign(dt=(pd.to_datetime(others.start)-t0).abs()).sort_values("dt")
                o=others.iloc[0]; cat2=cat_path(prog,o.exp,o.filt,det)
                if cat2 is not None:
                    for idx in g.index:
                        c=C.loc[idx]
                        try:
                            # compare by sky position: cat2 rows near ra_mid/dec_mid
                            dra=(cat2["ra_psf"].values-c["ra_mid"])*3600*np.cos(np.radians(c["dec_mid"])); ddec=(cat2["dec_psf"].values-c["dec_mid"])*3600
                            dd=np.hypot(dra,ddec); C.loc[idx,"static_other_exp"]=bool(np.nanmin(dd)<0.6) if np.isfinite(dd).any() else "not-checked"
                        except Exception: C.loc[idx,"static_other_exp"]="not-checked"
        # latent adapted: previous exposure (any) on same detector from full index
        full=prog_exp.get(str(prog))
        if full is not None:
            pos=np.where(full.exp.values==exp)[0]
            if len(pos) and pos[0]>0:
                prev=full.iloc[pos[0]-1]
                catp=cat_path(prog,prev.exp,prev.filt,det)
                if catp is not None:
                    try:
                        xp=catp["x_psf"].values.astype(float); yp=catp["y_psf"].values.astype(float); pfp=catp["psf_flux"].values.astype(float)
                        magp=np.where(pfp>0,31.4-2.5*np.log10(np.where(pfp>0,pfp,np.nan)),np.nan)
                        for idx in g.index:
                            c=C.loc[idx]; dist,_=seg_dist_pix(xp,yp,c)
                            selp=(magp<17)&np.isfinite(dist)
                            C.loc[idx,"latent_prev_bright"]=bool(selp.any() and np.nanmin(np.where(selp,dist,np.inf))<2.0)
                    except Exception: pass
    # mover + skydex + disposition
    for idx,c in C.iterrows():
        mid,mdist=mover_on_segment(c); C.loc[idx,"mover_id"]=mid; C.loc[idx,"mover_dist_arcsec"]=mdist
        sky="not-checked"
        if bool(c.get("pix_pass",False)) and np.isfinite(c.get("ra_mid",np.nan)):
            try:
                r=subprocess.run([".venv/bin/python","code/skydex/match.py",str(c["ra_mid"]),str(c["dec_mid"]),"10"],capture_output=True,text=True,timeout=120)
                ls=r.stdout.strip().splitlines(); sky=(ls[1] if len(ls)>1 else (ls[0] if ls else "no-match"))[:200]
            except Exception as e: sky=f"failed: {e}"
        C.loc[idx,"skydex_match10"]=sky
        if c["cls"]=="poscontrol": disp="poscontrol-diagnostic"
        elif not bool(c["pix_pass"]):
            if float(c["sat_frac"]) > 0.05: disp="artefact-bleed"
            elif (not bool(c["width_ok"])) or float(c["rms_perp_pix"])>3: disp="artefact-cosmic-cluster"
            else: disp="unknown-fragmented"
        elif float(c["sat_frac"])>0.05: disp="artefact-bleed"
        elif min(abs(float(c["pa_pix"])%90),90-abs(float(c["pa_pix"])%90))<3 and float(c["sat_frac"])>0.01: disp="artefact-bleed"
        elif str(C.loc[idx,"bright_on_axis"])=="True": disp="artefact-spike"
        elif mid: disp="known-mover-trail"
        elif str(C.loc[idx,"static_other_exp"])=="True": disp="static-elongated"
        elif C.loc[idx,"cat_status"]!="ok": disp="unknown-catalogue-not-checked"
        elif bool(c["hough_agree"]): disp="satellite-like"
        else: disp="unknown-nohough"
        C.loc[idx,"disposition"]=disp
    rows=C
else:
    rows=pd.DataFrame(columns=["prog","exp","filt","cls","det","ra_mid","dec_mid","disposition"])
rows.to_csv(f"{W}/per_streak_table.csv",index=False)
print(rows[[c for c in rows.columns if c in ("prog","exp","cls","det","disposition","length_arcsec","pa_sky")]].to_string(index=False) if len(rows) else "no candidates")
print("dispositions:", rows.disposition.value_counts().to_dict() if len(rows) and "disposition" in rows else {})
