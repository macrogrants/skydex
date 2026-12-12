import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import pandas as pd

DEEP = [1049, 1062, 1084]
SUBSET = ["wfi01","wfi04","wfi07","wfi10","wfi13","wfi16"]
ALLDET = [f"wfi{i:02d}" for i in range(1,19)]

def first_ok(d):
    d = d[d["quality"]=="OK"].sort_values("start")
    return d.iloc[0] if len(d) else None

def last_ok(d):
    d = d[d["quality"]=="OK"].sort_values("start")
    return d.iloc[-1] if len(d) else None

rows = []
notes = []
for prog in DEEP:
    d = pd.read_csv(f"data/index/exposures_{prog}.csv")
    filts = sorted(f for f in d["filt"].unique() if f != "PRISM")
    for filt in filts:
        fd = d[d["filt"]==filt]
        dates = sorted(fd["start"].str[:10].unique())
        for tier, dat in (("earliest", dates[0]), ("latest", dates[-1])):
            r = first_ok(fd[fd["start"].str[:10]==dat])
            if r is None:
                notes.append(f"{prog} {filt} {tier} {dat}: no OK exposure"); continue
            dets = ALLDET if tier=="earliest" else SUBSET
            for det in dets:
                rows.append(dict(prog=prog, filt=filt, tier=tier, date=dat, exp=r["exp"],
                                 start=r["start"], mjd_mid=float(r["mjd_mid"]), exptime=float(r["exptime"]),
                                 det=det))

prog = 1018
d = pd.read_csv(f"data/index/exposures_{prog}.csv")
d = d[d["quality"]=="OK"].sort_values("start")
dates = sorted(d["start"].str[:10].unique())
for tier, dat, pick in (("earliest", dates[0], "first"), ("earliest", dates[0], "last"),
                        ("latest", dates[-1], "first"), ("latest", dates[-1], "last")):
    fd = d[d["start"].str[:10]==dat]
    r = fd.iloc[0] if pick=="first" else fd.iloc[-1]
    dets = ALLDET if tier=="earliest" else SUBSET
    for det in dets:
        rows.append(dict(prog=prog, filt=str(r["filt"]), tier=tier, date=dat, exp=r["exp"],
                         start=r["start"], mjd_mid=float(r["mjd_mid"]), exptime=float(r["exptime"]), det=det))

out = pd.DataFrame(rows)
os.makedirs("work/muse_skybg", exist_ok=True)
out.to_csv("work/muse_skybg/sample.csv", index=False)
print(out.groupby(["prog","filt","tier","exp"]).size().reset_index(name="ndet").to_string(index=False))
print("total detector-exposures", len(out), "exposures", out.drop_duplicates(["prog","exp"]).shape[0])
for n in notes: print("NOTE", n)
