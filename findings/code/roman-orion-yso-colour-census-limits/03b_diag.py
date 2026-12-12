import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, json, datetime
from scipy.spatial import cKDTree
OUT="./work/muse_orionyso"
print("DIAG date",datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),"post-freeze decomposition only; primary frozen result unchanged")
surv=pd.read_csv(os.path.join(OUT,"survivors.csv"))
print("survivors",len(surv))
for c in ["mag_f213","mag_f106","c106_213","c146_213","c158_213","c062_106","nearest_master_sep","onc_deg","excess_sig"]:
    if c in surv: print(c, np.nanpercentile(surv[c],[0,25,50,75,100]).round(3))
print("nearest<2arcsec frac", float((surv.nearest_master_sep<2).mean()), " <1 ", float((surv.nearest_master_sep<1).mean()))
print(surv[["cid","ra","dec","mag_f213","c106_213","c146_213","disposition","simbad_sep1","simbad_otype","nearest_master_sep"]].head(15).to_string())
# decompose strict/loose controls: for matched master rows, colour-box pass ignoring n/quality (flux>0 all NIR)
FILTS=["f062","f106","f146","f158","f213"]; NIR=["f106","f146","f158","f213"]
cols=["cid","ra","dec"]
for f in FILTS: cols+=[f"f_{f}",f"e_{f}",f"n_{f}",f"sat_{f}",f"pflag_{f}",f"ext_{f}"]
m=pd.read_parquet("./work/irvar/master/orion_master.parquet",columns=cols)
def ab(fx): return 31.4-2.5*np.log10(np.where(fx>0,fx,np.nan))
for f in FILTS: m[f"mag_{f}"]=ab(m[f"f_{f}"].values); m[f"snr_{f}"]=m[f"f_{f}"].values/np.where(m[f"e_{f}"].values>0,m[f"e_{f}"].values,np.nan)
m["c106_213"]=m.mag_f106-m.mag_f213; m["c146_213"]=m.mag_f146-m.mag_f213; m["c158_213"]=m.mag_f158-m.mag_f213
cosd=np.cos(np.radians(-5.37))
def XY(ra,dec): return np.c_[np.asarray(ra)*cosd*3600.0,np.asarray(dec)*3600.0]
mtree=cKDTree(XY(m.ra.values,m.dec.values))
sim=pd.read_csv(os.path.join(OUT,"simbad_cone17.csv"))
onc=np.hypot((sim.ra.values-83.81875)*np.cos(np.radians(-5.387224))*3600,(sim.dec.values+5.387224)*3600)/3600
res={}
for ot in ["Y*O","Y*?","TT*","Or*","*"]:
    sub=sim[(sim.otype==ot)&(onc<1.0)]
    if len(sub)==0: continue
    dd,ii=mtree.query(XY(sub.ra.values,sub.dec.values),k=1); sel=dd<=1.0
    sub2=m.iloc[ii[sel]]
    hascol=np.ones(len(sub2),bool)
    for f in NIR: hascol &= np.isfinite(sub2[f"f_{f}"].values)&(sub2[f"f_{f}"].values>0)
    box=hascol&(sub2.c106_213.values>=1.2)&(sub2.c146_213.values>=0.55)&(sub2.c158_213.values>=0.35)
    snr5=np.ones(len(sub2),bool); n1=np.ones(len(sub2),bool)
    for f in NIR: snr5 &= (sub2[f"snr_{f}"].values>=5); n1 &= (sub2[f"n_{f}"].values>=1)
    res[ot]={"n_cone1deg":int(len(sub)),"matched":int(sel.sum()),"has_allNIR_flux":int(hascol.sum()),"colourbox_ignore_quality":int(box.sum()),
             "colourbox_and_n>=1_and_snr>=5":int((box&n1&snr5).sum()),"median_c106_213_hascol":float(np.nanmedian(sub2.c106_213.values[hascol])) if hascol.any() else None,
             "median_mag213_hascol":float(np.nanmedian(sub2.mag_f213.values[hascol])) if hascol.any() else None}
    print(ot,res[ot],flush=True)
json.dump(res,open(os.path.join(OUT,"diag_control_decomp.json"),"w"),indent=1)
