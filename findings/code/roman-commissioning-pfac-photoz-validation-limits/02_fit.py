import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
COLS=["c087_106","c106_129","c129_158","c158_184"]; K=10; EPS=0.1
V=pd.read_csv("work/muse_photoz/validation.csv"); S=pd.read_parquet("work/muse_photoz/sample.parquet")
train=V[V.split=="train"].reset_index(drop=True); test=V[V.split=="test"].reset_index(drop=True)
print("train",len(train),"test",len(test))
scales={}
for c in COLS:
    v=train[c].dropna().to_numpy(float); mad=np.median(np.abs(v-np.median(v))); s=1.4826*mad
    scales[c]=max(float(s),0.02); print(c,"n",len(v),"median",float(np.median(v)),"scale",scales[c])
sc=np.array([scales[c] for c in COLS])
def distmat(Q,T):
    # Q (n,4) may nan, T (m,4) train; returns d (n,m) nan where ncommon<2, ncommon
    n,m=len(Q),len(T); D=np.full((n,m),np.nan); NC=np.zeros((n,m),int)
    Tn=T/sc; Qn=Q/sc
    for j in range(m):
        ok=np.isfinite(Qn)&np.isfinite(Tn[j]); nc=ok.sum(axis=1); NC[:,j]=nc
        diff=np.where(ok,Qn-Tn[j],0.0); ss=(diff**2).sum(axis=1)
        d=np.sqrt(np.where(nc>=2, ss/np.maximum(nc,1), np.nan)); D[:,j]=d
    return D,NC
def estimate(QC,TZ,TC):
    D,NC=distmat(QC,TC); out=[]
    for i in range(len(QC)):
        d=D[i]; ok=np.isfinite(d)
        if ok.sum()==0:
            out.append((np.nan,np.nan,np.nan,np.nan,np.nan,0)); continue
        idx=np.argsort(d[ok])[:K]; jj=np.where(ok)[0][idx]; dd=d[jj]; zz=TZ[jj]
        w=1.0/(dd**2+EPS**2); zp=float((w*zz).sum()/w.sum())
        width=float(np.sqrt((w*(zz-zp)**2).sum()/w.sum()))
        out.append((zp,width,float(dd.min()),float(dd.max()),float(NC[i,jj[0]]),len(dd)))
    return pd.DataFrame(out,columns=["z_phot","z_width_wstd","d1","d10","nc_nearest","nk"]), D
TC=train[COLS].to_numpy(float); TZ=train.z_spec.to_numpy(float)
for name,part in [("train",train),("test",test)]:
    est,_=estimate(part[COLS].to_numpy(float),TZ,TC)
    part2=pd.concat([part.reset_index(drop=True),est],axis=1); part2.to_csv(f"work/muse_photoz/validation_{name}_photoz.csv",index=False)
    print(name,"done",flush=True)
# LOO train d1 for D_out
Dtr,_=distmat(TC,TC); np.fill_diagonal(Dtr,np.nan); loo=np.nanmin(Dtr,axis=1)
Dout=3.0*float(np.median(loo)); print("train LOO d1 median",float(np.median(loo)),"D_out=3x",Dout, "LOO percentiles",np.percentile(loo,[50,90,95,99]))
# metrics
def metrics(df,label):
    dz=df.z_phot.values-df.z_spec.values; ok=np.isfinite(dz); dz=dz[ok]; z=df.z_spec.values[ok]
    if len(dz)==0: return dict(label=label,n=0)
    bias=float(np.median(dz)); nmad=float(1.4826*np.median(np.abs(dz-bias)))
    return dict(label=label,n=int(len(dz)),bias=bias,nmad=nmad,std=float(dz.std(ddof=1)) if len(dz)>1 else 0.0,
                rmse=float(np.sqrt((dz**2).mean())),catfrac=float((np.abs(dz)/(1+z)>0.15).mean()),
                frac_absdz_gt01=float((np.abs(dz)>0.1).mean()))
te=pd.read_csv("work/muse_photoz/validation_test_photoz.csv"); tr=pd.read_csv("work/muse_photoz/validation_train_photoz.csv")
rows=[metrics(te,"test_heldout"),metrics(tr,"train_apparent")]
rows.append(metrics(te[te.z_spec<0.25],"test_z_lt0.25")); rows.append(metrics(te[te.z_spec>=0.25],"test_z_ge0.25"))
rows.append(metrics(te[te.m_f158<=21],"test_m_le21")); rows.append(metrics(te[te.m_f158>21],"test_m_gt21"))
rows.append(metrics(tr[tr.z_spec<0.25],"train_z_lt0.25")); rows.append(metrics(tr[tr.z_spec>=0.25],"train_z_ge0.25"))
# permuted control on test
rng=np.random.RandomState(42); perm=te.copy(); perm["z_spec"]=rng.permutation(perm.z_spec.values); rows.append(metrics(perm,"test_permuted_z_control"))
M=pd.DataFrame(rows); M.to_csv("work/muse_photoz/metrics.csv",index=False); print(M.to_string(index=False))
# test false-outlier rate
fo=(te.d1>Dout); print("test d1>D_out",int(fo.sum()),"/",len(te), float(fo.mean()))
# apply to full sample in chunks
outs=[]; 
for s in range(0,len(S),10000):
    chunk=S.iloc[s:s+10000]; est,_=estimate(chunk[COLS].apply(pd.to_numeric,errors="coerce").to_numpy(float),TZ,TC)
    outs.append(pd.concat([chunk.reset_index(drop=True),est],axis=1)); print("sample chunk",s,flush=True)
A=pd.concat(outs,ignore_index=True)
A["is_outlier"]=(A.d1>Dout)&(A.ncol>=3)&np.isfinite(A.d1)
A["far_sparse"]=(A.d1>Dout)&(A.ncol<3)
A["train_mag_max"]=float(train.m_f158.max()); A["extrap_mag"]=(A.m_f158>float(train.m_f158.max()))
A.to_parquet("work/muse_photoz/sample_photoz.parquet",index=False)
A[A.is_outlier].sort_values("d1",ascending=False).to_csv("work/muse_photoz/outliers_all.csv",index=False)
print("sample with z",int(np.isfinite(A.z_phot).sum()),"outliers",int(A.is_outlier.sum()),"far_sparse",int(A.far_sparse.sum()))
print("z_phot describe\n",A.z_phot.describe().to_string())
print("outlier d1 quantiles", np.percentile(A.loc[A.is_outlier,"d1"],[0,50,90,100]) if A.is_outlier.sum() else None)
json.dump(dict(scales=scales,D_out=Dout,train_loo_median=float(np.median(loo)),train_n=len(train),test_n=len(test),
               train_z_max=float(train.z_spec.max()),train_z_min=float(train.z_spec.min()),train_m158_max=float(train.m_f158.max()),
               test_outlier_frac=float(fo.mean())), open("work/muse_photoz/fit_summary.json","w"), indent=1)
