import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, pyarrow.parquet as pq, pathlib
OUT=pathlib.Path("work/muse_gaia4xp"); OUT.mkdir(exist_ok=True, parents=True)
rows=[]
for prog in [1049,1062,1084]:
    f=f"work/muse_bluecompact/sample_{prog}.parquet"
    pf=pq.ParquetFile(f)
    names=pf.schema.names
    cols=[c for c in names if c in ("prog","cell","ra","dec","nn_arcsec","brightdist_arcsec") or c.startswith(("f_f","e_f","ext_","sn_","m_","ndet_","t0_","r50_","fwhm_","sharp_","nsn5_","ndates_")) or c in ("x","y")]
    # ensure f/e/ext for all filters present
    t=pq.read_table(f, columns=cols).to_pandas()
    # mag from flux nJy AB=31.4-2.5log10
    for filt in ["f062","f087","f106","f129","f158","f184"]:
        fc=f"f_{filt}"
        if fc in t:
            t[f"m_{filt}"]=31.4-2.5*np.log10(t[fc].clip(lower=1e-9))
            t[f"sn_{filt}"]=t[fc]/t[f"e_{filt}"] if f"e_{filt}" in t else np.nan
    if "m_f158" not in t: print(prog,"no f158"); continue
    sub=t[(t.ext_f158<0.2)&(t.sn_f158>=20)&(t.m_f158>=15)&(t.m_f158<=22)&(t.nn_arcsec>=2.0)].copy()
    # colour columns if both present
    for a,b in [("f062","f158"),("f087","f158"),("f106","f158"),("f184","f158"),("f158","f184")]:
        if f"m_{a}" in sub and f"m_{b}" in sub: sub[f"c_{a}_{b}"]=sub[f"m_{a}"]-sub[f"m_{b}"]
    keep=[c for c in sub.columns if c in ("prog","cell","ra","dec","nn_arcsec","brightdist_arcsec","x","y") or c.startswith(("m_","sn_","ext_","c_","t0_","ndet_","r50_","fwhm_","sharp_"))]
    sub=sub[keep]
    sub.to_parquet(OUT/f"roman_bright_{prog}.parquet", index=False)
    print(prog, "parent", len(t), "brightpoint", len(sub), "ra", (sub.ra.min(),sub.ra.max()) if len(sub) else None, "dec",(sub.dec.min(),sub.dec.max()) if len(sub) else None, "m158 med", sub.m_f158.median() if len(sub) else None)
    # magnitude histogram
    if len(sub):
        hist,_=np.histogram(sub.m_f158,bins=[15,17,18,19,20,21,22])
        print(" hist15-22:", hist.tolist())
    rows.append(dict(prog=prog,parent=len(t),bright=len(sub)))
pd.DataFrame(rows).to_csv(OUT/"roman_sample_counts.csv",index=False)
print("done")
