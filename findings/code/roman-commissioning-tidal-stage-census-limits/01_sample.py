"""Build tidalstage sample: frozen mergers ranked 60 + control 60 (30 legacy + 30 new, seed 20261213).
Parents and mergers files read-only. Writes work/muse_tidalstage/sample.csv and new_targets.csv.
usage: 01_sample.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
PROGS=["1049","1062","1084"]
EXPECT={"1049":64073,"1062":90041,"1084":217586}
COLS=["gx","gy","ra","dec","nrows","nvis","semimajor","semiminor","ellipticity","segment_area","nn_distance","r50","growth","m158","score","rank","rep_cell","rep_x","rep_y","rep_visit"]
def sep_arcsec(ra1,dec1,ra2,dec2):
    return np.hypot((np.asarray(ra1,float)-np.asarray(ra2,float))*np.cos(np.radians(dec1)), np.asarray(dec1,float)-np.asarray(dec2,float))*3600.0
rows=[]
new_rows=[]
for prog in PROGS:
    par=pd.read_parquet(f"work/muse_mergers/parent_{prog}.parquet", columns=COLS)
    assert len(par)==EXPECT[prog], (prog,len(par))
    cls=pd.read_csv("work/muse_mergers/classifications.csv")
    leg=cls[cls.prog.astype(str)==prog].copy()
    assert (leg.kind=="top").sum()==20 and (leg.kind=="control").sum()==10
    for r in leg.to_dict("records"):
        rows.append(dict(prog=prog, kind=("ranked" if r["kind"]=="top" else "control"), origin="legacy",
            legacy_code=r["code"], ra=float(r["ra"]), dec=float(r["dec"]), rank_parent=int(r["rank"]),
            semimajor=float(r["semimajor"]), ellipticity=float(r["ellipticity"]), segment_area=float(r["segment_area"]),
            nn_distance=float(r["nn_distance"]), growth=float(r["growth"]), m158=float(r["m158"]),
            visual_class=str(r["class"]), comment=str(r.get("comment","")),
            nvis158_legacy=int(r["nvis158"]), nvis106_legacy=int(r["nvis106"]), stamp_path=f"work/muse_mergers/stamps/{r[chr(99)+chr(111)+chr(100)+chr(101)]}.npz"))
    # exclusion sets: top20 positions + legacy control positions (2 arcsec)
    top_leg=leg[leg.kind=="top"]; ctl_leg=leg[leg.kind=="control"]
    excl_ra=np.concatenate([top_leg.ra.values, ctl_leg.ra.values]); excl_dec=np.concatenate([top_leg.dec.values, ctl_leg.dec.values])
    rng=np.random.default_rng(20261213)
    order=rng.permutation(len(par))
    drawn=[]
    d_ra=[]; d_dec=[]
    for idx in order:
        if len(drawn)>=10: break
        r=par.iloc[idx]
        if sep_arcsec(r.ra,r.dec,excl_ra,excl_dec).min() < 2.0: continue
        if d_ra and sep_arcsec(r.ra,r.dec,np.array(d_ra),np.array(d_dec)).min() < 2.0: continue
        drawn.append(idx); d_ra.append(r.ra); d_dec.append(r.dec)
    assert len(drawn)==10, prog
    for j,idx in enumerate(drawn):
        r=par.iloc[idx]
        rec=dict(prog=prog, kind="control", origin="new", legacy_code="",
            ra=float(r.ra), dec=float(r.dec), rank_parent=int(r["rank"]),
            semimajor=float(r.semimajor), ellipticity=float(r.ellipticity), segment_area=float(r.segment_area),
            nn_distance=float(r.nn_distance), growth=float(r.growth), m158=float(r.m158),
            visual_class="", comment="", nvis158_legacy=-1, nvis106_legacy=-1, stamp_path="")
        rows.append(rec)
        nr=rec.copy(); nr.update(dict(new_seq=j+1, rep_cell=(r.rep_cell if isinstance(r.rep_cell,str) else ""),
            rep_x=(float(r.rep_x) if pd.notna(r.rep_x) else np.nan), rep_y=(float(r.rep_y) if pd.notna(r.rep_y) else np.nan)))
        new_rows.append(nr)
    print(prog, "parent", len(par), "legacy top/ctl", len(top_leg), len(ctl_leg), "new drawn", len(drawn), flush=True)
S=pd.DataFrame(rows)
# shuffled TS codes, seed 20261214 (mapping held here; classifiers do not use kind)
rng=np.random.default_rng(20261214)
S=S.iloc[rng.permutation(len(S))].reset_index(drop=True)
S["ts_code"]=[f"TS-{r.prog}-{i+1:02d}" for i,r in enumerate(S.itertuples())]
# per-field sequential codes would collide across kinds; make unique sequential per field in shuffled order - already unique by i? fix: use global i in code suffix per prog counter
counters={}
codes=[]
for r in S.itertuples():
    counters[r.prog]=counters.get(r.prog,0)+1
    codes.append(f"TS-{r.prog}-{counters[r.prog]:02d}")
S["ts_code"]=codes
# stamp paths for new controls
NT=pd.DataFrame(new_rows)
mp=dict(zip(zip(NT.prog,NT.ra,NT.dec), S[S.origin=="new"].ts_code))
# match by ra/dec exact float
snew=S[S.origin=="new"]
key2code={(round(r.ra,10),round(r.dec,10)):r.ts_code for r in snew.itertuples()}
def stamp_for(r):
    if r.origin=="legacy": return f"work/muse_mergers/stamps/{r.legacy_code}.npz"
    return f"work/muse_tidalstage/stamps/{key2code[(round(r.ra,10),round(r.dec,10))]}.npz"
S["stamp_path"]=[stamp_for(r) for r in S.itertuples()]
NT["ts_code"]=[key2code[(round(r.ra,10),round(r.dec,10))] for r in NT.itertuples()]
NT["stamp_path"]=[f"work/muse_tidalstage/stamps/{c}.npz" for c in NT.ts_code]
os.makedirs("work/muse_tidalstage/stamps",exist_ok=True)
S.to_csv("work/muse_tidalstage/sample.csv",index=False)
NT.to_csv("work/muse_tidalstage/new_targets.csv",index=False)
print(S.groupby(["prog","kind","origin"]).size().to_string())
print("new targets", len(NT))
