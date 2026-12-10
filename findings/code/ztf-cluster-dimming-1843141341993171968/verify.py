#!/usr/bin/env python3
"""Offline check of every number quoted for the lead candidate (Gaia DR3 1843141341993171968, Alessi 12).
Needs only numpy + pandas and the CSV files next to this script:
  ztf_dr24_lightcurve_1843141341993171968.csv   ZTF DR24 epochs, all object IDs at the position (IRSA light-curve API)
  ztf_dr24_neighbours_1843141341993171968.csv   nightly offsets of 12 neighbours on the same CCD quadrant + the 11.7 arcsec star
  neowise_single_exposures_1843141341993171968.csv, neowise_single_exposures_neighbour.csv   NEOWISE-R single exposures (IRSA)
Run: python3 verify.py"""
import os, json, numpy as np, pandas as pd
D=os.path.dirname(os.path.abspath(__file__)); SID="1843141341993171968"
def nightly(t,m):
    n=np.floor(t).astype(int); g=pd.DataFrame(dict(n=n,t=t,m=m)).groupby("n").agg(t=("t","mean"),m=("m","median"),k=("m","size")).reset_index(); return g
def robust(x): b=np.median(x); return b,1.4826*np.median(np.abs(x-b))
lc=pd.read_csv(f"{D}/ztf_dr24_lightcurve_{SID}.csv"); out={}
R_OID,G_OID=641201200009967,641101200007642
c=lc[lc.catflags==0]; r=nightly(*c[c.oid==R_OID][["mjd","mag"]].values.T); g=nightly(*c[c.oid==G_OID][["mjd","mag"]].values.T)
br,sr=robust(r.m); bg,sg=robust(g.m); r["d"]=r.m-br; g["d"]=g.m-bg
out["r"]=dict(nights=len(r),epochs=int((c.oid==R_OID).sum()),first_mjd=float(r.t.min()),last_mjd=float(r.t.max()),baseline=round(br,4),sigma=round(sr,4))
out["g"]=dict(nights=len(g),epochs=int((c.oid==G_OID).sum()),baseline=round(bg,4),sigma=round(sg,4))
# event = span around the r minimum where the nightly offset stays >= 0.10 mag (at most 2 consecutive nights below)
k=int(r.d.idxmax()); lo=hi=k
for step,lim in ((-1,0),(1,len(r)-1)):
    i=k; miss=0
    while i!=lim and miss<=2 and abs(r.t[i+step]-r.t[i])<=40:
        i+=step
        if r.d[i]>=0.10:
            miss=0
            if step<0: lo=i
            else: hi=i
        else: miss+=1
ev=r.iloc[lo:hi+1]; T0,T1=float(ev.t.iloc[0]),float(ev.t.iloc[-1]); ge=g[(g.t>=T0-0.5)&(g.t<=T1+0.5)]
out["event"]=dict(start_mjd=round(T0,2),end_mjd=round(T1,2),duration_d=round(T1-T0,1),min_mjd=round(float(r.t[k]),2),depth_r=round(float(r.d[k]),3),depth_g=round(float(ge.d.max()),3),
    ingress_d=round(float(r.t[k]-T0),1),egress_d=round(float(T1-r.t[k]),1),r_nights=len(ev),g_nights=len(ge),last_normal_before=round(float(r.t[lo-1]),2),first_normal_after=round(float(r.t[hi+1]),2),
    r_nights_ge_0p3=int((ev.d>=0.3).sum()),g_nights_ge_0p3=int((ge.d>=0.3).sum()))
# outside the event: how quiet is the star?
o=r[(r.t<T0)|(r.t>T1)]; og=g[(g.t<T0-0.5)|(g.t>T1+0.5)]
out["outside_event"]=dict(r_nights=len(o),r_max_offset=round(float(o.d.max()),3),r_nights_ge_0p15=int((o.d>=0.15).sum()),g_nights=len(og),g_max_offset=round(float(og.d.max()),3),g_nights_ge_0p3=int((og.d>=0.3).sum()))
# colour: same-night g and r offsets inside the event
mm=pd.merge(ev,ge,on="n",suffixes=("_r","_g")); sl=float(np.sum(mm.d_r*mm.d_g)/np.sum(mm.d_r**2)); res=mm.d_g-sl*mm.d_r
out["colour"]=dict(same_night_pairs=len(mm),dg_over_dr=round(sl,3),err=round(float(np.sqrt(np.sum(res**2)/(len(mm)-1)/np.sum(mm.d_r**2))),3),note="1.0 = grey; ~1.3-1.4 expected for interstellar-like dust in ZTF g,r")
# split half: odd and even exposure IDs, r band, inside the event
e=c[(c.oid==R_OID)&(c.mjd>=T0)&(c.mjd<=T1)]
out["split_half_r"]={h:dict(epochs=int(len(x)),median_offset=round(float(np.median(x.mag-br)),3),max_offset=round(float((x.mag-br).max()),3)) for h,x in (("odd_expid",e[e.expid%2==1]),("even_expid",e[e.expid%2==0]))}
# photometric quality inside vs outside (r)
a=c[c.oid==R_OID]; i_=a[(a.mjd>=T0)&(a.mjd<=T1)]; o_=a[(a.mjd<T0)|(a.mjd>T1)]
out["quality_r"]={k_:dict(inside=round(float(i_[k_].median()),3),outside=round(float(o_[k_].median()),3)) for k_ in ("chi","sharp","limitmag","airmass")}
allr=lc[(lc.oid==R_OID)&(lc.mjd>=T0)&(lc.mjd<=T1)]; out["quality_r"]["flagged_epochs_inside"]=int((allr.catflags!=0).sum()); out["quality_r"]["epochs_inside"]=int(len(allr))
# neighbours on the same CCD quadrant
nb=pd.read_csv(f"{D}/ztf_dr24_neighbours_{SID}.csv"); nb=nb[nb.n_in>0]   # neighbours with data in the flagged window (same field, CCD and quadrant as the event)
out["neighbours_r"]=dict(n=len(nb),max_abs_median_offset_in_event=round(float(nb.depth_med_in.abs().max()),3),max_offset_in_event=round(float(nb.depth_max_in.max()),3))
# NEOWISE
def visits(f):
    d=pd.read_csv(f); d=d[(d.qual_frame>0)&d.w1mpro.notna()&d.w1sigmpro.notna()].sort_values("mjd"); d["v"]=(d.mjd.diff().fillna(0)>30).cumsum()
    v=d.groupby("v").agg(mjd=("mjd","mean"),t0=("mjd","min"),t1=("mjd","max"),n=("w1mpro","size"),w1=("w1mpro","median"),w1sd=("w1mpro","std"),w2=("w2mpro","median"),w2sd=("w2mpro","std")).reset_index()
    v["inev"]=(v.t1>=T0)&(v.t0<=T1); return v,d
for nm,f in (("neowise_target",f"{D}/neowise_single_exposures_{SID}.csv"),("neowise_neighbour_11p7as",f"{D}/neowise_single_exposures_neighbour.csv")):
    v,raw=visits(f); q=v[~v.inev]; x=v[v.inev]
    out[nm]=dict(visits=len(v),visits_in_event=len(x),quiet_w1=round(float(q.w1.median()),3),quiet_w2=round(float(q.w2.median()),3),quiet_visit_scatter_w1=round(float(q.w1.std()),3),quiet_visit_scatter_w2=round(float(q.w2.std()),3),
        in_event=[dict(mjd_first=round(float(a.t0),2),mjd_last=round(float(a.t1),2),n_exp=int(a.n),dW1=round(float(a.w1-q.w1.median()),3),dW2=round(float(a.w2-q.w2.median()),3),
                       dW1_in_quiet_scatter=round(float((a.w1-q.w1.median())/q.w1.std()),1),dW2_in_quiet_scatter=round(float((a.w2-q.w2.median())/q.w2.std()),1),
                       W1_minus_W2=round(float(a.w1-a.w2),3),
                       n_exp_brighter_than_quiet_w1=int((raw[raw.v==a.v].w1mpro<q.w1.median()).sum()),n_exp_brighter_than_quiet_w2=int((raw[raw.v==a.v].w2mpro<q.w2.median()).sum()),
                       n_exp_clean_cc_flags=int((raw[raw.v==a.v].cc_flags.astype(str).str.zfill(4)=="0000").sum())) for a in x.itertuples()],quiet_W1_minus_W2=round(float((q.w1-q.w2).median()),3))
print(json.dumps(out,indent=1)); json.dump(out,open(f"{D}/verify_output.json","w"),indent=1)
