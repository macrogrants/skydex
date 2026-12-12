import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
OUT="the project root/work/muse_astrompm"
rows=[]; cand=[]
for field in ("1049_cosmos","1062_edfs"):
    d=pd.read_parquet(OUT+"/matched_"+field+".parquet")
    prim="f158" if "cosmos" in field else "f106"
    other="f062" if "cosmos" in field else "f158"
    head=d[(d.S_A>=5)&(d.Aabs>=2)].copy().sort_values("S_A",ascending=False)
    for _,r in head.iterrows():
        # filters with n>=2
        nfilt=0
        for c in d.columns:
            if c.startswith("n_f") and np.isfinite(r.get(c,np.nan)) and r.get(c)>=2: nfilt+=1
        # Method B contradiction: finite B, S_B>=3, and |B-A| > 3 sigma_B on either axis
        contra=False; bagree=""
        if np.isfinite(r.get("Bx",np.nan)):
            sxb=r.get("sigx_B",np.nan); syb=r.get("sigy_B",np.nan)
            if np.isfinite(r.S_B) and r.S_B>=3 and np.isfinite(sxb):
                contra = (abs(r.Bx-r.Ax)>3*sxb) or (abs(r.By-r.Ay)>3*syb)
                bagree="contradicts" if contra else "agrees_or_uninformative"
            else: bagree="uninformative"
        else: bagree="no_B_clean_match"
        mult_ok = bool(r.clean) and nfilt>=2 and not contra
        rows.append(dict(field=field,source_id=int(r.source_id),rid=int(r.rid),clean=bool(r.clean),G=r.G,roman_mag=r.roman_mag,Ax=r.Ax,Ay=r.Ay,Aabs=r.Aabs,S_A=r.S_A,S_formal=r.S_formal,gaia_nn25=int(r.gaia_nn25),roman_nn=r.roman_nn,ruwe=r.ruwe,parallax=r.parallax,match_dist=r.match_dist,nfilt_ge2=nfilt,Bx=r.get("Bx",np.nan),By=r.get("By",np.nan),S_B=r.get("S_B",np.nan),B_verdict=bagree,multiplicity_ok=mult_ok,ra_r=r.ra_r,dec_r=r.dec_r))
    rows_df=pd.DataFrame(rows)
    sel=rows_df[(rows_df.field==field)&(rows_df.multiplicity_ok)].head(6)
    cand.append(sel)
alltab=pd.DataFrame(rows); alltab.to_csv(OUT+"/tail_inspect.csv",index=False)
cand=pd.concat(cand) if cand else pd.DataFrame()
cand.to_csv(OUT+"/candidates_pixel.csv",index=False)
print(alltab.to_string(index=False))
print("--- candidates for pixel (<=6/field, multiplicity_ok) ---")
print(cand.to_string(index=False) if len(cand) else "NONE")
