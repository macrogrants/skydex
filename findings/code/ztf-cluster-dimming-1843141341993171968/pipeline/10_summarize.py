#!/usr/bin/env python3
"""One script for every number quoted: sample, coverage, member hits (dims and brightenings), field-star control
and injection completeness.  Two search paths feed it:
  API path     - members only; archive-statistic pre-filter, then light curves by object ID (out/10_members)
  parquet path - every g+r pair with 13<=median r<=18 in whole field/CCD/quadrant files, members and field stars
                 alike, same pre-filter computed from the light curve (out_parquet)
A member counts as searched if at least one of its (field, g+r) pairs went through either path.
Writes data/summary.json, data/member_events.csv, data/field_events.csv."""
import json, glob, os, pandas as pd, numpy as np
S={}
m=pd.read_csv("data/sample_members.csv"); S["sample"]=dict(n_members=len(m),n_clusters=int(m.ID.nunique()),G_min=float(m.Gmag.min()),G_max=float(m.Gmag.max()))
S["ztf_coverage"]=json.load(open("data/targets_members_summary.json"))
ap=pd.read_csv("data/targets_members_allpairs.csv"); tg=pd.read_csv("queue/10_members.csv")
# ---- API path
P=[];E=[]
for f in sorted(glob.glob("out/10_members/res_*.json")+glob.glob("out/05_members_dn/res_*.json")+glob.glob("out_snad/*members*/res_*.json")):
    for r in json.load(open(f)):
        P.append((r["sid"],r["field"],r["oid_r"]))
        for s in ("dn","up"):
            for e in (r[s] or []): E.append(dict(sid=r["sid"],field=r["field"],oid_r=r["oid_r"],oid_g=r["oid_g"],sign=s,path=("snad" if "out_snad" in f else "api"),**e))
P=pd.DataFrame(P,columns=["sid","field","oid_r"]); E=pd.DataFrame(E)
S["api_path"]=dict(prefiltered_pairs_fetched=int(P.oid_r.nunique()),prefiltered_pairs_total=len(tg))
# ---- parquet path
R=[];I=[];EV=[];nq=0
for f in sorted(glob.glob("out_parquet/*.json")):
    j=json.load(open(f)); nq+=1; R+=j["rows"]; I+=j["inj"]; EV+=[dict(tag=j["tag"],**e) for e in j["events"]]
R=pd.DataFrame(R,columns=j["cols"]); I=pd.DataFrame(I,columns=j["inj_cols"]); EV=pd.DataFrame(EV)
o2s=dict(zip(ap.oid_r,ap.sid))
Rm=R[R.member==1].copy(); Rm["sid"]=Rm.oid_r.map(o2s)
pm=EV[EV.member].copy() if len(EV) else EV; 
if len(pm): pm["sid"]=pm.oid_r.map(o2s); pm["field"]=pm.oid_r//10**12 % 10000; pm["path"]="parquet"
ME=pd.concat([E,pm.drop(columns=["tag","ra","dec","member"],errors="ignore")],ignore_index=True) if len(pm) else E
ME=ME.merge(m[["GaiaDR3","Name","ID","RA_ICRS","DE_ICRS","Gmag","BP-RP","Plx","Prob","logAge50","dist50"]],left_on="sid",right_on="GaiaDR3",how="left").drop(columns="GaiaDR3")
ME=ME.sort_values(["sign","sid","t0","path"]).drop_duplicates(["sid","oid_r","sign","t0"])
ME.to_csv("data/member_events.csv",index=False)
S["parquet_path"]=dict(quadrants=nq,member_pairs=len(Rm),members=int(Rm.sid.nunique()))
# ---- members searched.  The pre-filter is a necessary condition for an event, so a member none of whose pairs passes it
# is fully searched from the archive statistics alone; a member with pre-filtered pairs is searched once every such pair
# has had its light curve run through dipsearch (API path or parquet path).
tg["done"]=tg.oid_r.isin(set(R.oid_r))|tg.oid_r.isin(set(P.oid_r))
def acc(flag):
    t=tg[tg[flag]]; open_=set(t[~t.done].sid); allp=set(t.sid)
    return dict(members_with_gr_pair=S["ztf_coverage"]["n_with_gr_pair"],prefiltered_members=len(allp),prefiltered_members_done=len(allp-open_),
                prefiltered_members_pending=len(open_),members_fully_searched=S["ztf_coverage"]["n_with_gr_pair"]-len(open_))
S["members_searched"]=dict(dims=acc("dn"),brightenings=acc("up"))
pend=set(tg[tg.dn&~tg.done].sid); allpair=set(ap.sid); ms=m[m.GaiaDR3.isin(allpair-pend)]
S["members_searched"]["dims"]["by_G"]={str(k):int(v) for k,v in ms.groupby(pd.cut(ms.Gmag,[13,14,15,16,17,18]),observed=False).size().items()}
S["members_searched"]["dims"]["clusters"]=int(ms.ID.nunique())
dn=ME[ME.sign=="dn"]; up=ME[ME.sign=="up"]
S["member_hits"]=dict(stars_with_dim_event=int(dn.sid.nunique()),dim_events=len(dn),stars_with_brightening_event=int(up.sid.nunique()),brightening_events=len(up))
# ---- field-star control (parquet path only, same quadrants as members)
R["mb"]=pd.cut(R.med_r,[13,14,15,16,17,18],include_lowest=True).astype(str)
def cnt(x): return dict(n=len(x),pre_dn=int(x.pre_dn.sum()),pre_up=int(x.pre_up.sum()),stars_dim=int((x.n_ev_dn>0).sum()),stars_bright=int((x.n_ev_up>0).sum()))
F=R[R.member==0]; M=R[R.member==1]
S["field_control"]=dict(quadrants=nq,non_members=cnt(F),members_same_quadrants=cnt(M),
    non_members_by_rmag={k:cnt(v) for k,v in F.groupby("mb")},members_by_rmag={k:cnt(v) for k,v in M.groupby("mb")})
fr=F.groupby("mb").apply(lambda x:pd.Series(dict(d=(x.n_ev_dn>0).mean(),u=(x.n_ev_up>0).mean()))); mm=M.groupby("mb").size()
S["field_control"]["member_dims_expected_at_field_rate"]=round(float((fr.d*mm).sum()),3); S["field_control"]["member_brightenings_expected_at_field_rate"]=round(float((fr.u*mm).sum()),3)
if len(EV): EV[~EV.member].to_csv("data/field_events.csv",index=False)
# ---- injections
I["db"]=pd.cut(I.depth_r,[0.2,0.3,0.5,1.0,2.0]).astype(str); I["fb"]=pd.cut(I.fwhm,[5,10,20,50,100,300]).astype(str); I["mb"]=pd.cut(I.med_r,[13,15,16,17,18]).astype(str)
S["injection"]=dict(n=len(I),note="Gaussian dips, r depth log-uniform 0.2-2 mag, g depth 1.35x, FWHM log-uniform 5-300 d, random epoch inside the r time span, injected before the pre-filter",
    grid={f"depth {a} mag | FWHM {b} d":dict(n=len(v),prefilter=round(float(v.pre_dn.mean()),3),recovered=round(float(v.recovered.mean()),3)) for (a,b),v in I.groupby(["db","fb"])},
    depth_ge_0p5_fwhm_ge_20_by_rmag={k:dict(n=len(v),recovered=round(float(v.recovered.mean()),3)) for k,v in I[(I.depth_r>=0.5)&(I.fwhm>=20)].groupby("mb")},
    depth_ge_0p5_fwhm_ge_50_all=round(float(I[(I.depth_r>=0.5)&(I.fwhm>=50)].recovered.mean()),3),
    depth_ge_1_fwhm_ge_50_all=round(float(I[(I.depth_r>=1)&(I.fwhm>=50)].recovered.mean()),3))
json.dump(S,open("data/summary.json","w"),indent=1); print(json.dumps({k:v for k,v in S.items() if k not in("injection","field_control")},indent=1))
print(json.dumps({k:v for k,v in S["field_control"].items() if "by_rmag" not in k},indent=1))
print({k:S["injection"][k] for k in ("n","depth_ge_0p5_fwhm_ge_20_by_rmag","depth_ge_0p5_fwhm_ge_50_all","depth_ge_1_fwhm_ge_50_all")})
