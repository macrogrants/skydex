import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys
sys.path.insert(0,"code")
import numpy as np, pandas as pd
# L3 sampled cross-check (RULES v1+A2): per field F158 shallowest/median/deepest valid scope cells.
# Gate: re-read 1-min load before EACH download; abort (exit 9) if >=27, partial rows saved.
T=pd.read_csv("work/muse_depthmaps/depth_table_scope.csv",dtype={"prog":str,"first_visit":str})
T["first_visit"]=T["visits"].astype(str).str.split(";").str[0]
sel=[]
for prog in ["1049","1062","1084"]:
    g=T[(T.prog==prog)&(T.filt=="f158")&(T.mag5_psf.notna())].sort_values("mag5_psf")
    med=float(g.mag5_psf.median())
    shallow=g.iloc[0]; deep=g.iloc[-1]; mid=g.iloc[(g.mag5_psf-med).abs().argsort().iloc[0]]
    for lab,r in [("shallowest",shallow),("median",mid),("deepest",deep)]:
        sel.append(dict(prog=prog,role=lab,cell=r.cell,visit=str(r.visits).split(";")[0],mag5_psf_landmark=float(r.mag5_psf),mag5_faintq=float(r.mag5_faintq) if pd.notna(r.mag5_faintq) else np.nan))
S=pd.DataFrame(sel); print(S.to_string(index=False),flush=True)
# verify keys exist in keys.tsv
want=set()
for r in S.itertuples():
    want.add(f"roman/public/{r.prog}/L3/r0{r.prog}_p_v{r.visit}_{r.cell}_f158_coadd.asdf")
found=set()
with open("data/index/keys.tsv") as fh:
    for line in fh:
        k=line.split("\t",1)[0]
        if k in want: found.add(k)
print("keys verified",len(found),"/",len(want),flush=True)
for w in sorted(want-found): print("MISSING KEY",w,flush=True)
from s3util import get
import asdf
os.makedirs("work/muse_depthmaps/tmp_l3",exist_ok=True)
outrows=[]
for r in S.itertuples():
    key=f"roman/public/{r.prog}/L3/r0{r.prog}_p_v{r.visit}_{r.cell}_f158_coadd.asdf"
    load=float(open("/proc/loadavg").read().split()[0])
    print("gate",r.prog,r.role,r.cell,"load",load,flush=True)
    if load>=27:
        print("GATE_BLOCK",flush=True); pd.DataFrame(outrows).to_csv("work/muse_depthmaps/l3_sample.csv",index=False); sys.exit(9)
    # catalogue visit sigma510 for this cell/filt/visit (cached parquet)
    d=pd.read_parquet(f"work/highz/cat/{r.prog}/{r.cell}.parquet",columns=["filt","visit","psf_flux","psf_flux_err"])
    d=d[(d.filt.astype(str).str.lower()=="f158")&(d.visit.astype(str)==str(r.visit))]
    snr=d.psf_flux/d.psf_flux_err; m=(snr>=5)&(snr<10)&np.isfinite(d.psf_flux_err)
    sigcat=float(d.loc[m,"psf_flux_err"].median()) if m.sum() else np.nan
    row=dict(prog=r.prog,role=r.role,cell=r.cell,visit=r.visit,key=key,mag5_psf=r.mag5_psf_landmark,mag5_faintq=r.mag5_faintq,
        cat_sig510_visit=sigcat,cat_n510_visit=int(m.sum()),cat_mag5_visit=float(31.4-2.5*np.log10(5*sigcat)) if np.isfinite(sigcat) else np.nan,
        key_in_keys=key in found,status="ok")
    if key not in found:
        row["status"]="key_not_in_keys_tsv_not_downloaded"; outrows.append(row)
        pd.DataFrame(outrows).to_csv("work/muse_depthmaps/l3_sample.csv",index=False); continue
    dest="work/muse_depthmaps/tmp_l3/coadd.asdf"
    try:
        get(key,dest)
        row["size_bytes"]=int(os.path.getsize(dest))
        with asdf.open(dest) as af:
            row["tree_keys"]=";".join([str(k) for k in af.tree.keys()])
            meta_info=[]
            try:
                meta_info.append(str(af.tree.get("meta",{}))[:2000])
            except Exception as e: meta_info.append(f"meta_err {e}")
            row["meta_snip"]=" ".join(meta_info).replace(chr(10)," ")
            sci=None; var=None
            for kk in ["sci","science","data"]:
                if kk in af.tree: sci=np.asarray(af.tree[kk]); break
            if sci is None:
                # first 2d array in tree data (?) record and fail cleanly
                row["status"]="no_sci_array_tree="+row["tree_keys"]
            else:
                row["sci_shape"]=str(sci.shape); row["sci_dtype"]=str(sci.dtype)
                fin=sci[np.isfinite(sci)]
                medp=float(np.median(fin)); mad=float(np.median(np.abs(fin-medp)))
                row["sci_median"]=medp; row["sci_mad_sigma"]=float(1.4826*mad); row["sci_nfinite"]=int(fin.size)
            for kk in ["var","variance","err","sci_var"]:
                if kk in af.tree:
                    vv=np.asarray(af.tree[kk],dtype=float); row["var_med_sqrt"]=float(np.sqrt(np.median(vv[np.isfinite(vv)]))) if np.isfinite(vv).any() else np.nan; row["var_keys"]=kk; break
    except Exception as e:
        row["status"]=f"FAIL {type(e).__name__}: {e}"[:500]
    finally:
        if os.path.exists(dest): os.remove(dest)
    outrows.append(row); pd.DataFrame(outrows).to_csv("work/muse_depthmaps/l3_sample.csv",index=False)
    print(row,flush=True)
print("done",flush=True)
