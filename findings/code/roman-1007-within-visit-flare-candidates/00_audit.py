import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json
W="work/muse_1007flare"; os.makedirs(W+"/results",exist_ok=True)
en=pd.read_csv("work/diff1007/exposure_names_1007.csv")
out={}
out["n_exposures"]=len(en)
g=en.groupby("visit")
out["n_visits"]=int(en.visit.nunique())
out["repeats_per_visit"]=g.size().value_counts().to_dict()
out["exp_per_filter"]=en.groupby("filt").size().to_dict()
out["visits_per_filter"]=en.groupby("filt").visit.nunique().to_dict()
out["expnums"]=sorted(en.expnum.astype(str).unique().tolist())
# varnative stepzero (read-only)
sz=json.load(open("work/muse_1007varnative/results/stepzero.json"))
out["stepzero_span_d"]=sz.get("span_d")
out["stepzero_filter_blocks"]={k:(v["min"],v["max"],v["nvis"]) for k,v in sz.get("filter_blocks",{}).items()}
# sample one points part: expid->t/filt mapping + within-visit pixel match sanity (positions/times/counts ONLY)
p=pd.read_parquet("work/muse_1007varnative/points_parts/part00000.parquet")
out["sample_part_rows"]=len(p)
em=p.groupby("expid").agg(t=("t","median"),filt=("filt","first"),n=("mag","size")).reset_index()
em.to_csv(W+"/results/audit_exposure_times_sample.csv",index=False)
out["sample_exposures"]=em.to_dict("records")
# pixel match sanity: first visit (expid 0-3), det=1: match by rounded x,y to expid0
v0=p[(p.expid<=3)&(p.det==1)]
base=v0[v0.expid==0].copy(); base["ix"]=np.round(base.x).astype(int); base["iy"]=np.round(base.y).astype(int)
bd=dict(zip(zip(base.ix,base.iy), zip(base.x,base.y)))
stats={}
for e in (1,2,3):
    q=v0[v0.expid==e].copy(); q["ix"]=np.round(q.x).astype(int); q["iy"]=np.round(q.y).astype(int)
    dx=[]; dy=[]; nm=0
    for _,r in q.iterrows():
        k=(r.ix,r.iy)
        if k in bd:
            nm+=1; dx.append(r.x-bd[k][0]); dy.append(r.y-bd[k][1])
    stats[str(e)]=dict(matched=nm, nq=len(q), med_abs_dx=float(np.median(np.abs(dx))) if dx else None,
                       med_abs_dy=float(np.median(np.abs(dy))) if dy else None,
                       p90_abs_dx=float(np.percentile(np.abs(dx),90)) if dx else None)
out["pixel_match_visit0_det1"]=stats
out["mag_quantiles_sample"]=np.percentile(p.mag.values,[1,25,50,75,99]).tolist()
out["snr_median_sample"]=float(np.median(p.snr.values))
# times within first visits from em
tt=em.sort_values("expid").t.values
out["sample_time_gaps_min"]=[float((tt[i+1]-tt[i])*1440) for i in range(min(10,len(tt)-1))]
json.dump(out,open(W+"/results/audit.json","w"),indent=1,default=str)
print(json.dumps(out,indent=1,default=str))
