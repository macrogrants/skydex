"""muse_kepflatpix 01_manifest: frozen 36-exposure sample (same frame as
muse_kepskyflat) from the metadata inventory copied read-only.
Outputs work/muse_kepflatpix/sample.csv + manifest_report.txt
(+ random-split assignment frozen in RULES.md)."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from astropy.time import Time
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
OUT="work/muse_kepflatpix"
INV="work/muse_kepskyflat/inventory1087.csv"
if not os.path.exists(INV):
    raise SystemExit(f"inventory missing (read-only source): {INV}")
inv=pd.read_csv(INV, dtype={"exp":str})
inv["date"]=inv["start"].str[:10]
inv["epoch"]=np.where(inv["date"].isin(["2026-10-09","2026-10-10"]),"A",np.where(inv["date"]=="2026-11-03","B","?"))
assert set(inv["epoch"])=={"A","B"}, set(inv["epoch"])
assert (inv["filt"]=="F146").all()
rows=[]
for ep,g in inv.sort_values("start").groupby("epoch", sort=True):
    g=g.reset_index(drop=True); N=len(g)
    for i in range(18):
        idx=int((i+0.5)*N/18); r=g.iloc[idx]
        rows.append(dict(prog=1087, filt="F146", date=r["date"], epoch=ep, exp=r["exp"],
                         start=r["start"], mjd_mid=float(Time(str(r["start"]),scale="utc").mjd),
                         exptime=float(r["exptime"]), roll_ref=np.nan, dither=r["dither"],
                         target_ra=float(r["target_ra"]), target_dec=float(r["target_dec"]),
                         stratum_index=i, epoch_n=N, source="new"))
man=pd.DataFrame(rows).sort_values(["start"]).reset_index(drop=True)
assert len(man)==36 and (man["epoch"]=="A").sum()==18 and (man["epoch"]=="B").sum()==18
assert man["exp"].is_unique
# frozen stratified random split (RULES.md): rng 20261214, per epoch permute 18, first 9 -> R1
rng=np.random.default_rng(20261214)
assign={}
for ep in ["A","B"]:
    idxs=man.index[man["epoch"]==ep].to_numpy()
    perm=rng.permutation(idxs)
    for k,ix in enumerate(perm):
        assign[int(ix)]="R1" if k<9 else "R2"
man["rhalf"]=[assign[i] for i in man.index]
assert (man["rhalf"]=="R1").sum()==18 and (man["rhalf"]=="R2").sum()==18
os.makedirs(OUT, exist_ok=True)
man.to_csv(f"{OUT}/sample.csv", index=False)
lines=[f"manifest {pd.Timestamp.utcnow().isoformat()}",
 f"population exposures: {len(inv)} (A={(inv.epoch=='A').sum()}, B={(inv.epoch=='B').sum()})",
 f"sample exposures: {len(man)} (A={(man.epoch=='A').sum()}, B={(man.epoch=='B').sum()}); det-exposures={len(man)*18}",
 "random halves: "+" ".join(f"{r.exp}:{r.epoch}{r.rhalf}" for r in man.itertuples()),
 "sample exps: "+", ".join(man.exp)]
open(f"{OUT}/manifest_report.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
