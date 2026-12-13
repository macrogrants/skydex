#!/usr/bin/env python
import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="."; S1=f"{ROOT}/work/lmcvar/s1"; SEL=f"{ROOT}/work/lmcvar/sel"; W=f"{ROOT}/work/muse_lmcdipperiods"
def unit(ra,dec):
 ra,dec=np.radians(ra),np.radians(dec); return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
D=pd.read_parquet(f"{SEL}/catalogue_dips.parquet"); A=pd.read_parquet(f"{SEL}/dips_dateA_only_unvetted.parquet")
cand=pd.read_parquet(f"{SEL}/cand_dips.parquet")
# dateA dip rows for both_dates B stars: cand date0 rows keyed by star column if present else B_det/B_sid
print("cand cols has star:", "star" in cand.columns, cand.shape)
DETS=[f"wfi{i:02d}" for i in range(1,19)]
# load s1 stars per date (sid,ra,dec,sig) + row position maps; cache r mmap and rap per det lazily
stars={}; rowmaps={}; metas={}; rapdata={}
for date in (0,1):
 parts=[]
 for det in DETS:
  st=pd.read_parquet(f"{S1}/{det}_d{date}_stars.parquet",columns=["sid","ra","dec","sig"])
  st["det"]=det; st["pos"]=np.arange(len(st)); parts.append(st)
  rowmaps[(det,date)]={int(s):i for i,s in enumerate(st.sid.values)}
  metas[(det,date)]=dict(np.load(f"{S1}/{det}_d{date}_meta.npz"))
 stars[date]=pd.concat(parts,ignore_index=True)
 print("date",date,"stars",len(stars[date]))
TREES={}
def find_counterpart(date,ra,dec):
 if date not in TREES:
  st=stars[date]; TREES[date]=(cKDTree(unit(st.ra.values,st.dec.values)),st)
 tr,st=TREES[date]
 d,j=tr.query(unit(np.array([ra]),np.array([dec]))[0],distance_upper_bound=2*np.sin(np.radians(0.3/3600)/2))
 if not np.isfinite(d): return None
 r=st.iloc[j]; return (r.det,int(r.sid))
# cand dateA ev lookup by (B_det,B_sid) if columns exist
evA={}
if "B_det" in cand.columns:
 ca=cand[(cand.date==0)]
 for e in ca.itertuples(): evA[(e.B_det,int(e.B_sid))]=str(e.ev_mjd)
rows=[]; lc_t=[]; lc_y=[]; lc_yap=[]; lc_dt=[]; lc_dy=[]; ns=[]
rmaps={}
def get_r(det,date):
 k=(det,date)
 if k not in rmaps: rmaps[k]=np.load(f"{S1}/{det}_d{date}_r.npy",mmap_mode="r")
 return rmaps[k]
def get_rap(det,date):
 k=(det,date)
 if k not in rapdata:
  z=np.load(f"{S1}/{det}_d{date}_rap.npz"); rapdata[k]=(z["sid"],z["rap"])
 return rapdata[k]
def sig_of(det,date,sid):
 st=stars[date]; m=rowmaps[(det,date)].get(int(sid))
 return float(st.sig.values[m]) if m is not None else np.nan
def lc_piece(det,date,sid):
 if det is None or sid is None or int(sid)<0: return None
 pos=rowmaps[(det,date)].get(int(sid))
 if pos is None: return None
 meta=metas[(det,date)]; good=meta["good"]; mjd=meta["mjd"]
 y=np.array(get_r(det,date)[pos],"f8")[good]
 yap=None
 sids,rap=get_rap(det,date); mm=np.where(sids==int(sid))[0]
 if len(mm): yap=np.array(rap[mm[0]],"f8")[good]
 return mjd[good],y,yap
entries=[]
for e in D.itertuples():
 entries.append(dict(name=e.name,ra=e.ra,dec=e.dec,mag=e.mag,depth_cat=float(e.depth),dur_h=float(e.dur_h),t_anchor=float(e.t_mid),n_events_cat=int(e.n_events),source="B",
  detB=e.B_det,sidB=int(e.B_sid),detA_src=e.det,sidA_src=int(e.sid),ev_mjd=str(e.ev_mjd),both_dates=bool(e.both_dates),sigB=float(e.sig)))
for e in A.itertuples():
 entries.append(dict(name=e.name,ra=e.ra,dec=e.dec,mag=e.mag,depth_cat=float(e.depth),dur_h=float(e.dur_h),t_anchor=float(e.t_mid),n_events_cat=int(e.n_events),source="Aonly",
  detB=(e.B_det if isinstance(e.B_det,str) and e.B_det else None),sidB=int(e.B_sid),detA_src=e.det,sidA_src=int(e.sid),ev_mjd=str(e.ev_mjd),both_dates=False,sigB=np.nan))
for i,en in enumerate(entries):
 # dateA counterpart
 if en["source"]=="B":
  cp=find_counterpart(0,en["ra"],en["dec"]); en["detA"],en["sidA"]=(cp if cp else (None,-1))
  en["detB"]=en["detB"] if isinstance(en["detB"],str) and en["detB"] else en["detA_src"]; en["sidB"]=int(en["sidB"]) if en["sidB"]>=0 else int(en["sidA_src"])
 else:
  en["detA"]=en["detA_src"]; en["sidA"]=int(en["sidA_src"])
  if en["sidB"] is None or en["sidB"]<0: en["detB"]=None; en["sidB"]=-1
 en["sigA"]=sig_of(en["detA"],0,en["sidA"]) if en["detA"] else np.nan
 if en["source"]=="B" and not np.isfinite(en["sigB"]): en["sigB"]=sig_of(en["detB"],1,en["sidB"])
 en["evA_cand"]=evA.get((en["detB"],en["sidB"]),"") if en["source"]=="B" else ""
 if en["both_dates"] and not en["evA_cand"]: print("both_dates but no candA ev",en["name"])
 ts=[];ys=[];yaps=[];dts=[];dys=[]
 for date,det,sid,sig in [(0,en["detA"],en["sidA"],en["sigA"]),(1,en["detB"],en["sidB"],en["sigB"])]:
  p=lc_piece(det,date,sid)
  if p is None: continue
  t,y,yap=p; ts.append(t); ys.append(y); dts.append(np.full(len(t),date)); dys.append(np.full(len(t),sig if np.isfinite(sig) and sig>0 else np.nanmedian(np.abs(y-np.nanmedian(y)))*1.4826))
  yaps.append(yap if yap is not None else np.full(len(t),np.nan))
 t=np.concatenate(ts); o=np.argsort(t)
 lc_t.append(t[o]); lc_y.append(np.concatenate(ys)[o]); lc_yap.append(np.concatenate(yaps)[o]); lc_dt.append(np.concatenate(dts)[o]); lc_dy.append(np.concatenate(dys)[o]); ns.append(len(t))
 if i%500==0: print(i,en["name"],"n=",len(t),"detA",en["detA"],en["sidA"],"detB",en["detB"],en["sidB"],flush=True)
U=pd.DataFrame(entries)
print(U.groupby("source").size()); print("with A LC",int((U.sidA>=0).sum()),"with B LC",int((U.sidB>=0).sum()),"both",int(((U.sidA>=0)&(U.sidB>=0)).sum()),"Aonly no B",int(((U.source=="Aonly")&(U.sidB<0)).sum()))
print("n points min/med/max",np.min(ns),np.median(ns),np.max(ns))
U.to_csv(f"{W}/stars_unified.csv",index=False)
maxn=max(ns)
def pad(arrs,fill=np.nan):
 out=np.full((len(arrs),maxn),fill,dtype="f8")
 for i,a in enumerate(arrs): out[i,:len(a)]=a
 return out
np.savez_compressed(f"{W}/lc_cache.npz",t=pad(lc_t),y=pad(lc_y),yap=pad(lc_yap),date=np.array(pad(lc_dt,0),"i1"),dy=pad(lc_dy),n=np.array(ns),names=U.name.values)
print("saved lc_cache",maxn,U.shape)
