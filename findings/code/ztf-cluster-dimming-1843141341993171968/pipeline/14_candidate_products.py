#!/usr/bin/env python3
"""Per-candidate products from the vetting light curve (<vet>/<label>_lc.csv): nightly g/r table and measured event
parameters.  The search flags only runs of consecutive nights >= 0.3 mag down; here the whole excursion around the
deepest flagged run is measured: the span of nights around minimum where the r-band offset stays >= EDGE (0.10 mag)
allowing at most 2 consecutive nights below that.
Usage: 14_candidate_products.py <label> <t0> <t1> [vet_dir=vet] [out_dir=products]"""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import dipsearch as D
lab,t0,t1=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); vd=sys.argv[4] if len(sys.argv)>4 else "vet"; od=sys.argv[5] if len(sys.argv)>5 else "products"
os.makedirs(od,exist_ok=True); EDGE=0.10
lc=pd.read_csv(f"{vd}/{lab}_lc.csv"); lc=lc[lc.catflags==0]
rows=[]; base={}
for oid,d in lc.groupby("oid"):
    if len(d)<10: continue
    t,m=D.nightly(d.mjd.values,d.mag.values); b,s=D.robust(m); band=d.filtercode.iloc[0]; base[int(oid)]=(band,b,s,len(t))
    n=d.groupby(np.floor(d.mjd).astype(int)).size().values
    for a,c,k in zip(t,m,n): rows.append(dict(oid=int(oid),band=band,mjd=round(float(a),4),mag=round(float(c),4),dmag=round(float(c-b),4),n_epochs=int(k)))
N=pd.DataFrame(rows).sort_values(["band","mjd"]); N.to_csv(f"{od}/{lab}_nightly.csv",index=False)
# main object pair = the r and g objects with most nights inside the flagged window
inw=N[(N.mjd>=t0)&(N.mjd<=t1)]
ro=inw[inw.band=="zr"].oid.value_counts().index[0]; r=N[N.oid==ro].reset_index(drop=True)
go=inw[inw.band=="zg"].oid.value_counts().index[0] if (inw.band=="zg").any() else None
k=int(r[(r.mjd>=t0)&(r.mjd<=t1)].dmag.idxmax()); lo=hi=k
miss=0; i=k
while i>0 and miss<=2 and r.mjd[i]-r.mjd[i-1]<=D.MAXGAP:
    i-=1
    if r.dmag[i]>=EDGE: lo=i; miss=0
    else: miss+=1
miss=0; i=k
while i<len(r)-1 and miss<=2 and r.mjd[i+1]-r.mjd[i]<=D.MAXGAP:
    i+=1
    if r.dmag[i]>=EDGE: hi=i; miss=0
    else: miss+=1
ev=r.iloc[lo:hi+1]; out=dict(label=lab,oid_r=int(ro),oid_g=int(go) if go else None,base_r=round(base[ro][1],4),sigma_r=round(base[ro][2],4),nights_r=base[ro][3],
    t_start=float(ev.mjd.iloc[0]),t_end=float(ev.mjd.iloc[-1]),duration_d=round(float(ev.mjd.iloc[-1]-ev.mjd.iloc[0]),1),t_min=float(r.mjd[k]),depth_r_max=round(float(r.dmag[k]),3),
    ingress_d=round(float(r.mjd[k]-ev.mjd.iloc[0]),1),egress_d=round(float(ev.mjd.iloc[-1]-r.mjd[k]),1),nights_in_event_r=int(len(ev)),
    last_normal_before=float(r.mjd[lo-1]) if lo>0 else None,first_normal_after=float(r.mjd[hi+1]) if hi<len(r)-1 else None)
if go:
    g=N[N.oid==go].reset_index(drop=True); ge=g[(g.mjd>=out["t_start"]-0.5)&(g.mjd<=out["t_end"]+0.5)]
    out.update(base_g=round(base[go][1],4),sigma_g=round(base[go][2],4),nights_g=base[go][3],nights_in_event_g=int(len(ge)),depth_g_max=round(float(ge.dmag.max()),3) if len(ge) else None)
    # reddening: same-night g and r offsets inside the event
    mm=pd.merge(ev.assign(n=np.floor(ev.mjd)),ge.assign(n=np.floor(ge.mjd)),on="n",suffixes=("_r","_g"))
    if len(mm)>=4:
        sl=float(np.sum(mm.dmag_r*mm.dmag_g)/np.sum(mm.dmag_r**2)); res=mm.dmag_g-sl*mm.dmag_r
        out.update(same_night_pairs=int(len(mm)),dg_over_dr=round(sl,3),dg_over_dr_err=round(float(np.sqrt(np.sum(res**2)/(len(mm)-1)/np.sum(mm.dmag_r**2))),3))
# other events: count nights >=0.3 mag down outside the measured event
oth=r[(r.dmag>=D.DEPTH)&((r.mjd<out["t_start"])|(r.mjd>out["t_end"]))]; out["other_r_nights_ge_0p3"]=int(len(oth))
json.dump(out,open(f"{od}/{lab}_event.json","w"),indent=1); print(json.dumps(out))
