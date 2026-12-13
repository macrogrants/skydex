import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys; sys.path.insert(0,"code")
import numpy as np, pandas as pd
from s3util import get
import asdf
# Corrected L3 access (05 first pass missed nested roman datamodel arrays; frames deleted, no numbers taken from it).
# Selection/roles/catalogue sigmas are read back from l3_sample.csv (05 output).
S=pd.read_csv("work/muse_depthmaps/l3_sample.csv",dtype={"prog":str,"visit":str})
print(S[["prog","role","cell","visit"]].to_string(index=False),flush=True)
rows=[]
for r in S.itertuples():
    load=float(open("/proc/loadavg").read().split()[0])
    print("gate",r.prog,r.role,r.cell,"load",load,flush=True)
    if load>=27:
        print("GATE_BLOCK",flush=True); pd.DataFrame(rows).to_csv("work/muse_depthmaps/l3_sample_v2.csv",index=False); sys.exit(9)
    dest="work/muse_depthmaps/tmp_l3/coadd.asdf"
    row=dict(prog=r.prog,role=r.role,cell=r.cell,visit=r.visit,mag5_psf=r.mag5_psf,mag5_faintq=r.mag5_faintq,
             cat_sig510_visit=r.cat_sig510_visit,cat_mag5_visit=r.cat_mag5_visit,status="ok")
    try:
        get(r.key,dest); row["size_bytes"]=int(os.path.getsize(dest))
        with asdf.open(dest) as af:
            dm=af.tree["roman"]
            for name,key in [("data","data"),("err","err"),("weight","weight")]:
                if hasattr(dm,key):
                    v=np.asarray(getattr(dm,key)); row[f"{name}_shape"]=str(v.shape)
                    fin=v[np.isfinite(v)]
                    if fin.size:
                        med=float(np.median(fin)); row[f"{name}_median"]=med
                        row[f"{name}_mad_sigma"]=float(1.4826*np.median(np.abs(fin-med)))
            if hasattr(dm,"var_poisson") and hasattr(dm,"var_rnoise"):
                vp=np.asarray(dm.var_poisson,dtype=np.float64); vr=np.asarray(dm.var_rnoise,dtype=np.float64)
                tv=vp+vr; fin=tv[np.isfinite(tv)]
                row["vartot_med_sqrt"]=float(np.sqrt(np.median(fin)))
                row["varp_med"]=float(np.median(vp[np.isfinite(vp)])); row["varr_med"]=float(np.median(vr[np.isfinite(vr)]))
            for lab,getter in [("coadd_info",lambda: str(dm.meta.coadd_info.to_dictionary())[:800] if hasattr(dm.meta.coadd_info,"to_dictionary") else str(dm.meta.coadd_info)[:800]),
                               ("statistics",lambda: str(dm.meta.statistics.to_dictionary())[:800] if hasattr(dm.meta.statistics,"to_dictionary") else str(dm.meta.statistics)[:800])]:
                try: row[lab]=getter().replace(chr(10)," ")
                except Exception as e: row[lab]=f"ERR {e}"[:200]
            del dm
    except Exception as e:
        row["status"]=f"FAIL {type(e).__name__}: {e}"[:500]
    finally:
        if os.path.exists(dest): os.remove(dest)
    rows.append(row); pd.DataFrame(rows).to_csv("work/muse_depthmaps/l3_sample_v2.csv",index=False)
    print({k:row.get(k) for k in ["prog","role","cell","status","data_median","data_mad_sigma","err_median","vartot_med_sqrt","size_bytes"]},flush=True)
print("done",flush=True)
