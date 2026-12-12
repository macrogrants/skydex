import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, glob, json, math
OUT="work/muse_activeast"; os.makedirs(OUT,exist_ok=True)
rows=[]
def add(df,obj,tier,source,exp,filt,det,mjd,flux,ferr,x=None,y=None,ra=None,dec=None,visit=""):
    d=pd.DataFrame(dict(object=obj,tier=tier,source=source,exp_id=df[exp].astype(str) if exp else "",
        filt=df[filt].astype(str).str.lower() if filt else "", det=pd.to_numeric(df[det],errors="coerce") if det else np.nan,
        mjd=pd.to_numeric(df[mjd],errors="coerce") if mjd else np.nan,
        flux=pd.to_numeric(df[flux],errors="coerce") if flux else np.nan,
        ferr=pd.to_numeric(df[ferr],errors="coerce") if ferr else np.nan,
        x=pd.to_numeric(df[x],errors="coerce") if x and x in df else np.nan,
        y=pd.to_numeric(df[y],errors="coerce") if y and y in df else np.nan,
        ra=pd.to_numeric(df[ra],errors="coerce") if ra and ra in df else np.nan,
        dec=pd.to_numeric(df[dec],errors="coerce") if dec and dec in df else np.nan,
        visit=visit))
    rows.append(d)
# A1 CT1 (ra/dec only)
ct=pd.read_csv("skydex/ct1/astrometry.csv")
add(ct,"CT1","A","skydex/ct1/astrometry.csv","exp","filt","det","mjd_tdb","psf_flux_nJy","psf_flux_err_nJy",ra="ra_deg",dec="dec_deg")
# A2 movers8
m8=pd.read_csv("skydex/movers8/detections.csv")
for oid,g in m8.groupby("id"):
    add(g,oid,"A","skydex/movers8/detections.csv","exp","filt","det","mjd_tdb","flux_nJy","flux_err",x="x_psf",y="y_psf",ra="ra",dec="dec")
# A3 MOV-1020-G
r=pd.read_csv("skydex/movers_r141/detections.csv")
add(r,"MOV-1020-G","A","skydex/movers_r141/detections.csv","exp","filt","det","mjd_tdb","psf_flux_nJy","psf_flux_err_nJy",x="x_psf",y="y_psf",ra="ra_deg",dec="dec_deg")
# A4 SH-R1020-007 via satellite targets matched to 1020 cats (spin logic)
tg=pd.read_csv("work/satellite/targets.csv"); sh=tg[tg.sid=="1020_1024_r156_S5_003"].sort_values("mjd")
shrows=[]
for t in sh.itertuples():
    f=f"work/movers/cat/1020/{t.exp}_{t.filt}.parquet"
    if not os.path.exists(f): continue
    c=pd.read_parquet(f,columns=["x_psf","y_psf","psf_flux","psf_flux_err"])
    m=np.isfinite(c.x_psf.values)&np.isfinite(c.y_psf.values)
    c=c[m]; dxy=np.hypot(c.x_psf.values-t.x,c.y_psf.values-t.y); j=int(np.argmin(dxy))
    if dxy[j]>1.5: continue
    cr=c.iloc[j]; sn=cr.psf_flux/cr.psf_flux_err if cr.psf_flux_err>0 else 0
    if sn<5: continue
    shrows.append(dict(object="SH-R1020-007",tier="A",source="work/satellite/targets.csv+work/movers/cat/1020/",exp_id=str(t.exp),filt=str(t.filt).lower(),det=int(t.det),mjd=float(t.mjd),flux=float(cr.psf_flux),ferr=float(cr.psf_flux_err),x=float(cr.x_psf),y=float(cr.y_psf),ra=float(t.ra),dec=float(t.dec),visit=""))
if shrows: rows.append(pd.DataFrame(shrows))
A=pd.concat(rows,ignore_index=True)
# Tier B
brows=[]
od=pd.read_csv("skydex/movers_r141/other_single_visit_detections.csv")
add(od,od["id"],"B","skydex/movers_r141/other_single_visit_detections.csv","exp","filt","det","mjd_tdb","flux_nJy","flux_err",x="x_psf",y="y_psf",ra="ra",dec="dec")
# fix add() object handling for grouped tiers: add() used whole df object col as series? object=od["id"] series works via DataFrame dict alignment. For A parts above scalar aligned.
B1=rows[-1].copy()
bparts=[B1]
cf=pd.read_csv("work/movers/candidates/candidates_final.csv")
add_ids=sorted([i for i in cf.id if str(i).startswith("ADD-")])
for oid in add_ids:
    f=f"work/movers/candidates/{oid}_astrometry.csv"
    if not os.path.exists(f): continue
    g=pd.read_csv(f)
    add(g,oid,"B","work/movers/candidates/*_astrometry.csv","exp","filt","det","mjd_tdb","flux_nJy","flux_err",x="x_psf",y="y_psf",ra="ra",dec="dec")
    bparts.append(rows[-1])
B=pd.concat(bparts,ignore_index=True)
nB_raw=len(B)
# dedup TierB (id,exp): keep first (other_detections part first)
B=B.drop_duplicates(subset=["object","exp_id","filt"],keep="first").reset_index(drop=True)
nB_dedup=len(B)
# position dedup vs TierA: same exp_id+filt+det within 2px (x/y) -> drop B row
drop=np.zeros(len(B),bool)
Akey={}
for i,a in A.iterrows():
    if np.isfinite(a.x): Akey.setdefault((a.exp_id,str(a.filt),int(a.det) if np.isfinite(a.det) else -1),[]).append((a.x,a.y,a.object))
for i,b in B.iterrows():
    if not np.isfinite(b.x): continue
    k=(b.exp_id,str(b.filt),int(b.det) if np.isfinite(b.det) else -1)
    for (x,y,o) in Akey.get(k,[]):
        if np.hypot(b.x-x,b.y-y)<=2.0: drop[i]=True; break
B=B[~drop].reset_index(drop=True)
S=pd.concat([A,B],ignore_index=True)
# per-object rate (arcsec/h) from ra/dec vs mjd, global; and per-visit if >=3 in 1d span use that for trail
def rate_fit(g):
    g=g[np.isfinite(g.ra)&np.isfinite(g.dec)&np.isfinite(g.mjd)]
    if len(g)<2 or g.mjd.max()-g.mjd.min()<1e-6: return (np.nan,np.nan)
    dec0=np.radians(np.median(g.dec.values))
    E=(g.ra.values-np.median(g.ra.values))*np.cos(dec0)*3600.0; N=(g.dec.values-np.median(g.dec.values))*3600.0
    t=(g.mjd.values-np.median(g.mjd.values))*24.0
    if np.ptp(t)<=0: return (np.nan,np.nan)
    return (float(np.polyfit(t,E,1)[0]), float(np.polyfit(t,N,1)[0]))
rates={}
for oid,g in S.groupby("object"):
    # within-visit: split by gaps >2d
    gg=g.sort_values("mjd"); re_,rn_=rate_fit(gg)
    rates[oid]=(re_,rn_)
    # if multi-visit global fit is parallax-contaminated, prefer longest single-visit segment
    if len(gg)>1:
        seg=[]; cur=[gg.iloc[0]]
        for i in range(1,len(gg)):
            if gg.iloc[i].mjd-gg.iloc[i-1].mjd>2.0: seg.append(cur); cur=[]
            cur.append(gg.iloc[i])
        seg.append(cur)
        best=max(seg,key=lambda s: len(s))
        if len(best)>=3:
            re2,rn2=rate_fit(pd.DataFrame(best))
            if np.isfinite(re2): rates[oid]=(re2,rn2)
S["rateE_arcsec_h"]=S.object.map(lambda o: rates[o][0]); S["rateN_arcsec_h"]=S.object.map(lambda o: rates[o][1])
S["rate_arcsec_h"]=np.hypot(S.rateE_arcsec_h,S.rateN_arcsec_h)
S=S.sort_values(["object","mjd","exp_id"]).reset_index(drop=True)
S.to_csv(f"{OUT}/sample.csv",index=False)
# comets overlap check
cm=pd.read_csv("work/muse_comets/measurements.csv",usecols=["exp","desig"])
exp_overlap=sorted(set(S.exp_id)&set(cm.exp.astype(str)))
summary=dict(n_rows=len(S),n_objects=int(S.object.nunique()),objects=sorted(S.object.unique().tolist()),
  tierA_objects=sorted(S[S.tier=="A"].object.unique().tolist()),tierB_objects=sorted(S[S.tier=="B"].object.unique().tolist()),
  n_tierA_rows=int((S.tier=="A").sum()),n_tierB_raw=nB_raw,n_tierB_after_iddedup=nB_dedup,n_tierB_after_posdedup=int((~drop).sum()) if len(drop)==len(S) else len(B),
  n_posdedup_dropped=int(drop.sum()),n_unique_exposures=int(S.exp_id.nunique()),n_unique_exp_filt_det=int(S.groupby(["exp_id","filt","det"]).ngroups),
  programs=sorted(set(S.exp_id.str[1:6].tolist())),comets_exp_overlap=exp_overlap,
  rates={k:[round(v[0],3),round(v[1],3)] for k,v in rates.items()})
json.dump(summary,open(f"{OUT}/assemble_summary.json","w"),indent=1)
print(json.dumps(summary,indent=1)[:4000])
