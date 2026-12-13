import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, glob, json
out=[]
def p(s=""): print(s); out.append(str(s))
st=pd.read_parquet("work/m13/results/startable.parquet")
p(f"startable rows={len(st)} cols={list(st.columns)}")
for c in ["date","qual"]:
    p(f"{c}: {st[c].value_counts(dropna=False).to_dict()}")
p(f"ra range {st.ra.min():.5f} {st.ra.max():.5f} dec {st.dec.min():.5f} {st.dec.max():.5f}")
p(f"r_arcmin quantiles {np.nanquantile(st.r_arcmin,[0,.5,.9,.95,.99,1])}")
p(f"mag quantiles {np.nanquantile(st.mag,[0,.01,.5,.99,1])}")
p(f"gaia_source_id nonnull frac {st.gaia_source_id.notna().mean():.4f} by date {st.groupby(chr(100)+chr(97)+chr(116)+chr(101)).gaia_source_id.apply(lambda s: s.notna().mean()).to_dict()}")
bins=[0,2,5,8,15,30,60,1e9]
for i in range(len(bins)-1):
    m=(st.r_arcmin>=bins[i])&(st.r_arcmin<bins[i+1])
    sub=st[m]
    p(f"r {bins[i]}-{bins[i+1]} n={len(sub)} gaia_frac={sub.gaia_source_id.notna().mean():.4f} pm_member={sub.pm_member.value_counts(dropna=False).to_dict() if chr(112)+chr(109) in str(sub.pm_member.dtype) else sub.pm_member.value_counts(dropna=False).head(5).to_dict()}")
    for mm in [(sub.mag<19),(sub.mag>=19)&(sub.mag<21),(sub.mag>=21)]:
        ss=sub[mm]; p(f"  magbin n={len(ss)} gaia_frac={ss.gaia_source_id.notna().mean() if len(ss) else float(chr(110)+chr(97)+chr(110)):.4f}")
for path in sorted(glob.glob("work/m13/ext/*.csv"))+["work/m13/results/periodic_catalogue.csv","work/m13/results/candidates_final.csv","work/m13/results/new_variable_candidates.csv","work/m13/results/known_recovery.csv","skydex/m13var/objects.csv","work/muse_m13wd/results/passers_ab.csv"]:
    try:
        d=pd.read_csv(path, nrows=3)
        n=sum(1 for _ in open(path))-1
        p(f"{path} rows~{n} cols={list(d.columns)[:14]}")
    except Exception as e: p(f"{path} ERR {e}")
for path in ["work/m13/ext/gaia_dr3_field.csv","work/m13/ext/simbad_field_0p75deg.csv"]:
    try:
        d=pd.read_csv(path); p(f"{path} FULL rows={len(d)} cols={list(d.columns)}")
        if "ra" in d.columns and "dec" in d.columns: p(f"  ra {d.ra.min()} {d.ra.max()} dec {d.dec.min()} {d.dec.max()}")
    except Exception as e: p(f"{path} ERR {e}")
open("work/muse_gaiadr4m13/results/audit.txt","w").write("\n".join(out)+"\n")
