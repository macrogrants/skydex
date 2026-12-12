import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import pandas as pd
W="work/muse_satstreak"; os.makedirs(W,exist_ok=True)
rows=[]; log=[]
def blocks(prog):
    d=pd.read_csv(f"data/index/exposures_{prog}.csv")
    d=d[d.quality=="OK"].copy(); d["t"]=pd.to_datetime(d.start); d=d.sort_values("t").reset_index(drop=True)
    d["gap_h"]=d.t.diff().dt.total_seconds()/3600.0
    return d
def take(prog, n_want, date_min=None, date_max=None, tag="main"):
    d=blocks(prog); got=0
    first_idx=[i for i,r in d.iterrows() if (pd.isna(r.gap_h) or r.gap_h>6)]
    for i in first_idx:
        if got>=n_want: break
        r=d.iloc[i]; date=str(r.start)[:10]
        if date_min and date<date_min: log.append(f"{prog} skip first {r.exp} {date} (before {date_min})"); continue
        if date_max and date>date_max: continue
        if i+3>=len(d): log.append(f"{prog} skip first {r.exp} {date} (no +3 control)"); continue
        c=d.iloc[i+3]
        if c.filt!=r.filt: log.append(f"{prog} skip first {r.exp} {date} (+3 filter {c.filt} != {r.filt})"); continue
        # later control must be within same 6h block chain (gaps between consecutive <6h up to +3)
        gaps=[d.gap_h.iloc[j] for j in range(i+1,i+4)]
        if any((not pd.isna(g)) and g>6 for g in gaps): log.append(f"{prog} skip first {r.exp} {date} (gap>6h inside block)"); continue
        for cls,rr in (("first",r),("later",c)):
            rows.append(dict(prog=prog,exp=rr.exp,filt=rr.filt,cls=cls,start=rr.start,exptime=float(rr.exptime),target_ra=float(rr.target_ra),target_dec=float(rr.target_dec)))
        log.append(f"{prog} block first={r.exp} {date} {r.filt} later={c.exp}"); got+=1
    return got
n1035=take("1035",4); n1062=take("1062",2); n1054=take("1054",2,date_min="2026-09-20")
log.append(f"main blocks: 1035={n1035} 1062={n1062} 1054={n1054}")
# positive control: first OK 1054 exposure on 2026-09-15 and on 2026-09-16
d=blocks("1054")
for date in ("2026-09-15","2026-09-16"):
    sel=d[d.start.astype(str).str[:10]==date]
    if len(sel)==0: log.append(f"POSCONTROL {date}: none found"); continue
    r=sel.iloc[0]; rows.append(dict(prog="1054",exp=r.exp,filt=r.filt,cls="poscontrol",start=r.start,exptime=float(r.exptime),target_ra=float(r.target_ra),target_dec=float(r.target_dec)))
    log.append(f"POSCONTROL {date}: {r.exp} {r.filt} {r.start}")
df=pd.DataFrame(rows); df.to_csv(f"{W}/exposures_frozen.csv",index=False)
with open(f"{W}/inventory_log.txt","w") as f: f.write("\n".join(log)+"\n")
main=df[df.cls!="poscontrol"]
print(df.to_string(index=False))
print("main exposures",len(main),"exposure-hours",main.exptime.sum()/3600,"det-frames main",len(main)*18)
print("poscontrol rows",int((df.cls=='poscontrol').sum()))
assert n1035==4 and n1062==2 and n1054==2, "block counts differ from RULES expectation"
