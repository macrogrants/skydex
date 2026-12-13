import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero aggregates ONLY for F213-excess in M13 (1055). No survivor row is
# printed: percentiles/locus/saturation by mag and radial stratum only.
import json, numpy as np, pandas as pd
ROOT="the project root"; W=f"{ROOT}/work/muse_m13213excess"
out={}
# inventory from exposures index
ex=pd.read_csv(f"{ROOT}/data/index/exposures_1055.csv")
out["exposures_by_filt"]={k:int(v) for k,v in ex.filt.value_counts().sort_index().items()}
out["f213_exposures"]=[str(x) for x in ex[ex.filt=="F213"].exp.values]
out["f158_exposures"]=[str(x) for x in ex[ex.filt=="F158"].exp.values]
hk={l.split("/")[3] if False else None:0}
cnt={"L2":0,"L3":0,"L4":0,"L4cat":0}
for line in open(f"{ROOT}/data/index/keys.tsv"):
    if "roman/public/1055/" in line and "f213" in line.lower():
        p=line.split("\t")[0].split("/")
        lvl=p[3]
        if lvl in cnt: cnt[lvl]+=1
        if lvl=="L4" and "_cat.parquet" in line: cnt["L4cat"]+=1
out["keys_f213_by_level"]=cnt
print("inventory",out["exposures_by_filt"],cnt,flush=True)
st=pd.read_parquet(f"{ROOT}/work/m13/results/startable.parquet",
    columns=["ra","dec","mag","qual","date","nn","is_ext","sharp","sat_frac","det","r_arcmin",
             "m_f062","e_f062","m_f087","e_f087","m_f106","e_f106","m_f129","e_f129","m_f146","e_f146",
             "m_f158","e_f158","m_f184","e_f184","m_f213","e_f213","gaia_source_id","pm_member"])
d=st[(st.date==1)].copy()
out["startable_date1_rows"]=int(len(d)); out["date1_qual"]=int(d.qual.fillna(False).sum())
d=d[d.qual.fillna(False)]
for c in ["m_f158","m_f213","m_f106","m_f184","m_f129"]:
    d=d[np.isfinite(d[c])]
d["y"]=d.m_f158-d.m_f213; d["y2"]=d.m_f158-d.m_f184; d["x106"]=d.m_f106-d.m_f158; d["x129"]=d.m_f129-d.m_f158
d["ey"]=np.hypot(d.e_f158,d.e_f213)
out["date1_qual_finite158213"]=int(len(d))
def pct(s):
    q=[0.5,1,5,50,90,95,99,99.5,99.9,99.99]
    v=np.nanpercentile(s,q)
    lab=["p0.5","p1","p5","p50","p90","p95","p99","p99.5","p99.9","p99.99"]
    return {lab[i]:float(y) for i,y in enumerate(v)}
out["pct_all"]= {"y_F158_F213":pct(d.y),"y2_F158_F184":pct(d.y2),"x106":pct(d.x106),"x129":pct(d.x129),"m213":pct(d.m_f213)}
# by mag bin
mb=pd.cut(d.m_f213,[12,16,17,18,19,20,21,22,23,24,25,26,30])
g=d.groupby(mb,observed=True)
out["by_m213"]={}
for k,sub in g:
    out["by_m213"][str(k)]=dict(n=int(len(sub)),y=pct(sub.y),sat_frac_gt0=float((sub.sat_frac>0).mean()),
        is_ext_frac=float(sub.is_ext.mean()),med_e213=float(np.nanmedian(sub.e_f213)),med_e158=float(np.nanmedian(sub.e_f158)),
        med_nn=float(np.nanmedian(sub.nn)),frac_nn_lt1=float((sub.nn<1.0).mean()))
# radial strata
rb=pd.cut(d.r_arcmin,[0,2,5,8,15,1e9],labels=["0-2","2-5","5-8","8-15","15+"])
out["by_radial"]={}
for k,sub in d.groupby(rb,observed=True):
    out["by_radial"][str(k)]=dict(n=int(len(sub)),y=pct(sub.y),y2=pct(sub.y2),
        sat_frac_gt0=float((sub.sat_frac>0).mean()),med_nn=float(np.nanmedian(sub.nn)),frac_nn_lt1=float((sub.nn<1.0).mean()))
# locus: median y in x106 bins, overall and per radial stratum (aggregate table)
rows=[]
for strat,sub in [("all",d)]+[(str(k),v) for k,v in d.groupby(rb,observed=True)]:
    xb=pd.cut(sub.x106,np.arange(-2,4.01,0.25))
    for k,s2 in sub.groupby(xb,observed=True):
        if len(s2)>=100:
            rows.append(dict(stratum=strat,x_lo=float(k.left),x_hi=float(k.right),n=int(len(s2)),
                             x_med=float(np.median(s2.x106)),y_med=float(np.median(s2.y)),y_p16=float(np.percentile(s2.y,16)),
                             y_p84=float(np.percentile(s2.y,84)),y_p99=float(np.percentile(s2.y,99))))
loc=pd.DataFrame(rows); loc.to_csv(f"{W}/stepzero_locus.csv",index=False)
out["locus_rows"]=int(len(loc))
# parent candidate (pre-freeze aggregate counts only, no gate): errors<0.15 all three
par=d[(d.e_f158<0.15)&(d.e_f213<0.15)&(d.e_f106<0.15)&(d.e_f184<0.15)]
out["parent_err015_n"]=int(len(par)); out["parent_err015_pct_y"]=pct(par.y); out["parent_err015_pct_y2"]=pct(par.y2)
for lo,hi in [(15,18),(18,20),(20,22),(22,24),(24,26)]:
    s=par[(par.m_f213>=lo)&(par.m_f213<hi)]
    out[f"parent_m213_{lo}_{hi}"]=dict(n=int(len(s)),sat0=float((s.sat_frac.fillna(0)==0).mean()),y=pct(s.y) if len(s) else {})
json.dump(out,open(f"{W}/stepzero_aggregates.json","w"),indent=1)
with open(f"{W}/stepzero_audit.txt","w") as f:
    f.write(f"exposures_by_filt {out[chr(101)+chr(120)+chr(112)+chr(111)+chr(115)+chr(117)+chr(114)+chr(101)+chr(115)+chr(95)+chr(98)+chr(121)+chr(95)+chr(102)+chr(105)+chr(108)+chr(116)]}\n")
    f.write(f"keys_f213 {cnt}\nstartable_date1 {out[chr(115)+chr(116)+chr(97)+chr(114)+chr(116)+chr(97)+chr(98)+chr(108)+chr(101)+chr(95)+chr(100)+chr(97)+chr(116)+chr(101)+chr(49)+chr(95)+chr(114)+chr(111)+chr(119)+chr(115)]}\n")
    f.write(f"date1_qual_finite {out[chr(100)+chr(97)+chr(116)+chr(101)+chr(49)+chr(95)+chr(113)+chr(117)+chr(97)+chr(108)+chr(95)+chr(102)+chr(105)+chr(110)+chr(105)+chr(116)+chr(101)+chr(49)+chr(53)+chr(56)+chr(50)+chr(49)+chr(51)]}\nparent_err015 {out[chr(112)+chr(97)+chr(114)+chr(101)+chr(110)+chr(116)+chr(95)+chr(101)+chr(114)+chr(114)+chr(48)+chr(49)+chr(53)+chr(95)+chr(110)]}\n")
    for k in ["pct_all","by_m213","by_radial"]:
        f.write(f"\n=={k}==\n{json.dumps(out[k],indent=1)}\n")
    f.write("\nparent mag bins\n")
    for k,v in out.items():
        if k.startswith("parent_m213"): f.write(f"{k} {v}\n")
print(open(f"{W}/stepzero_audit.txt").read())
print("STEPZERO_DONE locus_rows",len(loc))
