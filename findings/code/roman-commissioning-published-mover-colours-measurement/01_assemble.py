import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, json, math
OUT="work/muse_kbocolors"; os.makedirs(OUT, exist_ok=True)
rows=[]
def add(df,obj,tier,source,exp,filt,det,mjd,flux,ferr,x=None,y=None,ra=None,dec=None,visit=""):
    d=pd.DataFrame(dict(object=obj,tier=tier,source=source,
        exp_id=df[exp].astype(str) if exp else "",
        filt=df[filt].astype(str).str.lower() if filt else "",
        det=pd.to_numeric(df[det],errors="coerce") if det else np.nan,
        mjd=pd.to_numeric(df[mjd],errors="coerce") if mjd else np.nan,
        flux_pub=pd.to_numeric(df[flux],errors="coerce") if flux else np.nan,
        ferr_pub=pd.to_numeric(df[ferr],errors="coerce") if ferr else np.nan,
        x=pd.to_numeric(df[x],errors="coerce") if x and x in df else np.nan,
        y=pd.to_numeric(df[y],errors="coerce") if y and y in df else np.nan,
        ra=pd.to_numeric(df[ra],errors="coerce") if ra and ra in df else np.nan,
        dec=pd.to_numeric(df[dec],errors="coerce") if dec and dec in df else np.nan,
        visit_src=visit))
    rows.append(d)
ct=pd.read_csv("skydex/ct1/astrometry.csv")
add(ct,"CT1","A","skydex/ct1/astrometry.csv","exp","filt","det","mjd_tdb","psf_flux_nJy","psf_flux_err_nJy",ra="ra_deg",dec="dec_deg")
m8=pd.read_csv("skydex/movers8/detections.csv")
for oid,g in m8.groupby("id"):
    add(g,oid,"A","skydex/movers8/detections.csv","exp","filt","det","mjd_tdb","flux_nJy","flux_err",x="x_psf",y="y_psf",ra="ra",dec="dec")
r=pd.read_csv("skydex/movers_r141/detections.csv")
add(r,"MOV-1020-G","A","skydex/movers_r141/detections.csv","exp","filt","det","mjd_tdb","psf_flux_nJy","psf_flux_err_nJy",x="x_psf",y="y_psf",ra="ra_deg",dec="dec_deg")
tg=pd.read_csv("work/satellite/targets.csv"); sh=tg[tg.sid=="1020_1024_r156_S5_003"].sort_values("mjd")
shrows=[]
for t in sh.itertuples():
    f="work/movers/cat/1020/%s_%s.parquet"%(t.exp,t.filt)
    if not os.path.exists(f): continue
    c=pd.read_parquet(f,columns=["x_psf","y_psf","psf_flux","psf_flux_err"])
    m=np.isfinite(c.x_psf.values)&np.isfinite(c.y_psf.values); c=c[m]
    dxy=np.hypot(c.x_psf.values-t.x,c.y_psf.values-t.y); j=int(np.argmin(dxy))
    if dxy[j]>1.5: continue
    cr=c.iloc[j]; sn=cr.psf_flux/cr.psf_flux_err if cr.psf_flux_err>0 else 0
    if sn<5: continue
    shrows.append(dict(object="SH-R1020-007",tier="A",source="work/satellite/targets.csv+work/movers/cat/1020/",exp_id=str(t.exp),filt=str(t.filt).lower(),det=int(t.det),mjd=float(t.mjd),flux_pub=float(cr.psf_flux),ferr_pub=float(cr.psf_flux_err),x=float(cr.x_psf),y=float(cr.y_psf),ra=float(t.ra),dec=float(t.dec),visit_src=""))
if shrows: rows.append(pd.DataFrame(shrows))
A=pd.concat(rows,ignore_index=True)
od=pd.read_csv("skydex/movers_r141/other_single_visit_detections.csv")
add(od,od["id"],"B","skydex/movers_r141/other_single_visit_detections.csv","exp","filt","det","mjd_tdb","flux_nJy","flux_err",x="x_psf",y="y_psf",ra="ra",dec="dec")
bparts=[rows[-1].copy()]
cf=pd.read_csv("work/movers/candidates/candidates_final.csv")
add_ids=sorted([i for i in cf.id if str(i).startswith("ADD-")])
for oid in add_ids:
    f="work/movers/candidates/%s_astrometry.csv"%oid
    if not os.path.exists(f): continue
    g=pd.read_csv(f)
    add(g,oid,"B","work/movers/candidates/*_astrometry.csv","exp","filt","det","mjd_tdb","flux_nJy","flux_err",x="x_psf",y="y_psf",ra="ra",dec="dec")
    bparts.append(rows[-1])
B=pd.concat(bparts,ignore_index=True); nB_raw=len(B)
B=B.drop_duplicates(subset=["object","exp_id","filt"],keep="first").reset_index(drop=True); nB_dedup=len(B)
drop=np.zeros(len(B),bool); Akey={}
for i,a in A.iterrows():
    if np.isfinite(a.x): Akey.setdefault((a.exp_id,str(a.filt),int(a.det) if np.isfinite(a.det) else -1),[]).append((a.x,a.y))
for i,b in B.iterrows():
    if not np.isfinite(b.x): continue
    k=(b.exp_id,str(b.filt),int(b.det) if np.isfinite(b.det) else -1)
    for (x,y) in Akey.get(k,[]):
        if np.hypot(b.x-x,b.y-y)<=2.0: drop[i]=True; break
B=B[~drop].reset_index(drop=True)
S=pd.concat([A,B],ignore_index=True)
def rate_fit(g):
    g=g[np.isfinite(g.ra)&np.isfinite(g.dec)&np.isfinite(g.mjd)]
    if len(g)<2 or g.mjd.max()-g.mjd.min()<1e-6: return (np.nan,np.nan)
    E=(g.ra.values-np.median(g.ra.values))*np.cos(np.radians(np.median(g.dec.values)))*3600.0
    N=(g.dec.values-np.median(g.dec.values))*3600.0; t=(g.mjd.values-np.median(g.mjd.values))*24.0
    if np.ptp(t)<=0: return (np.nan,np.nan)
    return (float(np.polyfit(t,E,1)[0]),float(np.polyfit(t,N,1)[0]))
rates={}
for oid,g in S.groupby("object"):
    gg=g.sort_values("mjd"); re_,rn_=rate_fit(gg); rates[oid]=(re_,rn_)
    if len(gg)>1:
        seg=[]; cur=[gg.iloc[0]]
        for i in range(1,len(gg)):
            if gg.iloc[i].mjd-gg.iloc[i-1].mjd>2.0: seg.append(cur); cur=[]
            cur.append(gg.iloc[i])
        seg.append(cur); best=max(seg,key=lambda s: len(s))
        if len(best)>=3:
            re2,rn2=rate_fit(pd.DataFrame(best))
            if np.isfinite(re2): rates[oid]=(re2,rn2)
S["rateE_arcsec_h"]=S.object.map(lambda o: rates[o][0]); S["rateN_arcsec_h"]=S.object.map(lambda o: rates[o][1])
S["rate_arcsec_h"]=np.hypot(S.rateE_arcsec_h,S.rateN_arcsec_h)
# visit id: split at >2d gaps, label with UTC date of first row (approx from mjd median)
def visit_ids(g):
    g=g.sort_values("mjd"); out={}; n=0; prev=None
    for idx,row in g.iterrows():
        if prev is not None and row.mjd-prev>2.0: n+=1
        out[idx]=n; prev=row.mjd
    return out
S["visit_idx"]=0
for oid,g in S.groupby("object"):
    vid=visit_ids(g)
    for idx,v in vid.items(): S.loc[idx,"visit_idx"]=v
S["visit"]=S.object+"#v"+S.visit_idx.astype(int).astype(str)
# source-table class labels (quoted, no refit)
lab={}
for _,row in cf.iterrows():
    lab[str(row.id)]=dict(grade_cf=str(row.get("grade","")),tno_au=str(row.get("tno_au","")),mainbelt_au=str(row.get("mainbelt_au","")),centaur_au=str(row.get("centaur_au","")),bound_au=str(row.get("bound_au","")))
def class_label(o):
    if o=="CT1": return "published distant-object candidate (PR406)"
    if o=="MOV-1020-G": return "published two-visit object, source label about 52 au (PR534)"
    if o=="SH-R1020-007": return "KBO candidate parent entry; PR591 binary follow-up (blended total)"
    d=lab.get(o)
    if d is None: return "no candidates_final row"
    if d["mainbelt_au"]=="none" and d["tno_au"] not in ("none","nan",""): return "source table: TNO range present, main-belt none"
    if d["mainbelt_au"]=="none" and d["tno_au"]=="none": return "source table: TNO none, main-belt none (centaur range "+d["centaur_au"]+")"
    if d["tno_au"]=="nan": return "no orbit range in candidates_final (see movers_r141 link note)"
    return "source table: tno="+d["tno_au"]+" mainbelt="+d["mainbelt_au"]
S["class_label"]=S.object.map(class_label)
for k in ("grade_cf","tno_au","mainbelt_au","centaur_au"):
    S[k]=S.object.map(lambda o: lab.get(o,{}).get(k,""))
S=S.sort_values(["tier","object","mjd","exp_id"]).reset_index(drop=True)
S.to_csv(OUT+"/sample.csv",index=False)
summary=dict(n_rows=int(len(S)),n_objects=int(S.object.nunique()),objects=sorted(S.object.unique().tolist()),
 tierA_objects=sorted(S[S.tier=="A"].object.unique().tolist()),tierB_objects=sorted(S[S.tier=="B"].object.unique().tolist()),
 n_tierA_rows=int((S.tier=="A").sum()),n_tierB_raw=int(nB_raw),n_tierB_after_iddedup=int(nB_dedup),n_tierB_after_posdedup=int(len(B)),n_posdedup_dropped=int(drop.sum()),
 n_unique_exposures=int(S.exp_id.nunique()),programs=sorted(set(S.exp_id.str[1:6].tolist())),
 n_visits=int(S.visit.nunique()),visits=sorted(S.visit.unique().tolist()),
 classes={o:class_label(o) for o in sorted(S.object.unique())},
 rates={k:[round(v[0],3),round(v[1],3)] for k,v in rates.items()})
json.dump(summary,open(OUT+"/assemble_summary.json","w"),indent=1)
print(json.dumps(summary,indent=1)[:5000])
