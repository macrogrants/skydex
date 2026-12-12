import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import glob, json
import pandas as pd, pyarrow.parquet as pq
ROOT="the project root"; OUT=ROOT+"/work/muse_astrompm"
fields={
 "1049":dict(name="cosmos", master="work/pm/cosmos/roman_master.parquet", pm="work/pm/cosmos/pm_all.parquet", gaia="work/pm/ext/gaia_cosmos.csv"),
 "1062":dict(name="edfs1062", master="work/pm/edfs1062/roman_master.parquet", pm="work/pm/edfs1062/pm_all.parquet", gaia="work/pm/ext/gaia_edfs1062.csv"),
 "1084":dict(name="pfac1084", master=None, pm=None, gaia=None),
 "1061":dict(name="abell3128_1061", master=None, pm=None, gaia=None),
 "1089":dict(name="pfac1089", master=None, pm=None, gaia=None),
 "1020":dict(name="kbo1020", master=None, pm=None, gaia=None),
}
# also search work/pm for any folder naming the missing programs (read-only)
extra={}
for prog in ("1084","1061","1089","1020"):
    hits=sorted(glob.glob(ROOT+"/work/pm/*"+prog+"*"))+sorted(glob.glob(ROOT+"/work/pm/*/*"+prog+"*"))
    extra[prog]=hits[:10]
rows=[]
for prog,cfg in fields.items():
    r=dict(program=prog, pm_name=cfg["name"], extra_hits=";".join(extra.get(prog,[])))
    for key in ("master","pm","gaia"):
        p=cfg[key]
        if p is None:
            # generic search under work/pm for a roman_master mentioning prog name fragments
            r[key+"_path"]=""; r[key+"_exists"]=False; r[key+"_rows"]=""
        else:
            full=ROOT+"/"+p; r[key+"_path"]=p; r[key+"_exists"]=os.path.exists(full)
            if r[key+"_exists"] and p.endswith(".parquet"):
                r[key+"_rows"]=pq.ParquetFile(full).metadata.num_rows
            elif r[key+"_exists"]:
                r[key+"_rows"]=sum(1 for _ in open(full))-1
    r["in_scope"]=bool(r["master_exists"] and r["pm_exists"] and r["gaia_exists"])
    rows.append(r)
df=pd.DataFrame(rows); df.to_csv(OUT+"/audit_fields.csv",index=False)
print(df.to_string(index=False))
print("FINAL SCOPE:", ",".join(df.loc[df.in_scope,"program"]))
