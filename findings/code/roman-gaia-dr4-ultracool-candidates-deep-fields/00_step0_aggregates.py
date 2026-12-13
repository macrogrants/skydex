import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json
out=[]
def pct(x, qs=[50,90,95,99,99.5,99.9]):
    x=np.asarray(x); x=x[np.isfinite(x)]
    return {str(q): float(np.percentile(x,q)) if len(x) else None for q in qs} | {"n": int(len(x))}
for prog in ["1049","1062","1084"]:
    g=pd.read_csv(f"work/muse_gaia4pm/gaia/gaia4_{prog}.csv")
    g["bp_rp"]=g.phot_bp_mean_mag-g.phot_rp_mean_mag
    g["pm"]=np.hypot(g.pmra,g.pmdec)
    g["pm_snr"]=np.sqrt((g.pmra/g.pmra_error)**2+(g.pmdec/g.pmdec_error)**2)
    g["plx_snr"]=g.parallax/g.parallax_error
    for name,sub in [("all",g),("G<=21.5",g[g.phot_g_mean_mag<=21.5]),("G<=20.5",g[g.phot_g_mean_mag<=20.5])]:
        out.append({"prog":prog,"dr4":name,"n":len(sub),"bp_rp":pct(sub.bp_rp),"pm":pct(sub.pm),"pm_snr":pct(sub.pm_snr),"plx_snr":pct(sub.plx_snr),
                    "n_bp_rp_ge2": int((sub.bp_rp>=2).sum()),"n_bp_rp_ge2p5": int((sub.bp_rp>=2.5).sum()),"n_bp_rp_ge3": int((sub.bp_rp>=3).sum()),
                    "n_pmsnr_ge5": int((sub.pm_snr>=5).sum()),"n_plxsnr_ge3": int((sub.plx_snr>=3).sum())})
    # Roman bright sample colours (aggregate only)
    s=pd.read_parquet(f"work/muse_gaiaorphans/sample_{prog}.parquet")
    rec={"prog":prog,"roman_bright_n":len(s)}
    # colour definitions per prog
    cols=[]
    if "mag_f062" in s and "mag_f158" in s: cols.append(("f062-f158", s.mag_f062-s.mag_f158))
    if "mag_f129" in s: cols.append(("f129-f158", s.mag_f129-s.mag_f158))
    if "mag_f106" in s: cols.append(("f106-f158", s.mag_f106-s.mag_f158))
    if "mag_f184" in s: cols.append(("f158-f184", s.mag_f158-s.mag_f184))
    if "mag_f087" in s and "mag_f158" in s: cols.append(("f087-f158", s.mag_f087-s.mag_f158))
    for nm,c in cols: rec[nm]=pct(c)
    out.append(rec)
    print(prog, "done", flush=True)
os.makedirs("work/muse_gaiadr4ucool/results",exist_ok=True)
with open("work/muse_gaiadr4ucool/results/step0_aggregates.json","w") as f: json.dump(out,f,indent=1)
print(json.dumps(out,indent=1))
