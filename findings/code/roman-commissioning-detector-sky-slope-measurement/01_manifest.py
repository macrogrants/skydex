import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import pandas as pd
ALLDET=[f"wfi{i:02d}" for i in range(1,19)]
rows=[]
for prog in [1049,1062,1084]:
    d=pd.read_csv(f"data/index/exposures_{prog}.csv",dtype={"exp":str})
    filts=sorted(f for f in d["filt"].unique() if f!="PRISM")
    for filt in filts:
        fd=d[(d["filt"]==filt)&(d["quality"]=="OK")].sort_values("start")
        dates=sorted(fd["start"].str[:10].unique())
        dat=dates[0]
        day=fd[fd["start"].str[:10]==dat]
        r=day.iloc[1]  # SECOND OK exposure on earliest date (frozen)
        for det in ALLDET:
            rows.append(dict(prog=prog,filt=filt,tier="earliest_second",date=dat,exp=str(r["exp"]),
                start=r["start"],mjd_mid=float(r["mjd_mid"]),exptime=float(r["exptime"]),det=det,
                roll_ref=float(r["roll_ref"]) if "roll_ref" in r else float("nan"),
                dither=str(r.get("dither","")),ra_ref=float(r["ra_ref"]),dec_ref=float(r["dec_ref"])))
out=pd.DataFrame(rows)
os.makedirs("work/muse_skyslope",exist_ok=True)
out.to_csv("work/muse_skyslope/sample.csv",index=False)
print(out.groupby(["prog","filt","tier","exp"]).size().reset_index(name="ndet").to_string(index=False))
print("total detector-exposures",len(out),"exposures",out.drop_duplicates(["prog","exp"]).shape[0])
