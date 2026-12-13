import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
ROOT="the project root"; OUT=ROOT+"/work/muse_astromdistort"
# Diagnostic supplement (2026-12-13, after frozen tables): repetition counts and
# signal-power estimate from the frozen split-half bin differences. No thresholds changed.
df=pd.read_parquet(OUT+"/detections.parquet"); u=df[df.use].copy()
per=pd.read_csv(OUT+"/per_detector.csv"); pf=pd.read_csv(OUT+"/per_detector_filter.csv")
rows=[]; lines=[]
for field,sub in u.groupby("field"):
    nstar=sub.source_id.nunique(); perstar=sub.groupby("source_id").size()
    lines.append(f"{field} unique_stars={nstar} detections_use={len(sub)} det_per_star median={perstar.median():.1f} mean={perstar.mean():.2f} max={perstar.max()}")
    sub2=sub.copy(); sub2["bx"]=np.clip((sub2.x_psf.values//1024).astype(int),0,3); sub2["by"]=np.clip((sub2.y_psf.values//1024).astype(int),0,3)
    ustar=sub2.groupby(["det","bx","by"]).source_id.nunique()
    lines.append(f"{field} unique_stars_per_4x4bin median={ustar.median():.1f} range={ustar.min()}-{ustar.max()}")
    for det,ss in sub2.groupby("det"):
        halves={}
        for par in (0,1):
            s=ss[ss.half.values==par]
            halves[par]=s.groupby(["bx","by"]).agg(meddx=("dxr","median"),meddy=("dyr","median"),N=("dxr","size"))
            halves[par]=halves[par][halves[par].N>=5]
        common=halves[0].index.intersection(halves[1].index)
        if len(common)<4: continue
        d2=(halves[0].loc[common,"meddx"].values-halves[1].loc[common,"meddx"].values)**2+(halves[0].loc[common,"meddy"].values-halves[1].loc[common,"meddy"].values)**2
        ed2=float(np.mean(d2))
        A=float(per[(per.field==field)&(per.det==det)].A_mas.iloc[0])
        sig_pow=A*A-ed2/2.0
        rows.append(dict(field=field,det=int(det),nbins_common=int(len(common)),mean_sq_diff_mas2=ed2,A_mas=A,A_signal_est_mas=float(np.sqrt(sig_pow)) if sig_pow>0 else 0.0,signal_pow_mas2=sig_pow))
diag=pd.DataFrame(rows); diag.to_csv(OUT+"/diag_signal.csv",index=False)
for field,ss in diag.groupby("field"):
    lines.append(f"{field} A_signal_est median={ss.A_signal_est_mas.median():.2f} range={ss.A_signal_est_mas.min():.2f}-{ss.A_signal_est_mas.max():.2f} dets_signal_gt0={int((ss.signal_pow_mas2>0).sum())}/{len(ss)}")
for (field,filt),ss in pf.groupby(["field","filt"]):
    lines.append(f"{field} {filt} A_mas median_over_det={ss.A_mas.median():.2f} range={ss.A_mas.min():.2f}-{ss.A_mas.max():.2f} ndets={len(ss)}")
open(OUT+"/diag.txt","w").write("\n".join(lines)+"\n"); print("\n".join(lines)); print(diag.to_string(index=False))
