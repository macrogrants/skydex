import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, re, json, time, csv
import numpy as np, pandas as pd
sys.path.insert(0, "code")
from s3util import get
ROOT=os.getcwd(); OUT=os.path.join(ROOT,"work/muse_1061varnative"); TMP=os.path.join(OUT,"tmpcat"); os.makedirs(TMP,exist_ok=True); os.makedirs(os.path.join(OUT,"results"),exist_ok=True)
t0=time.time()
# exposures
exp=[]
for r in csv.DictReader(open("data/index/exposures_1061.csv")):
    if r["filt"] in ("F062","F158","F213"): exp.append(r)
exp.sort(key=lambda r: float(r["mjd_mid"]))
t_ref=float(exp[0]["mjd_mid"]); print("exposures",len(exp),"filters",{f:sum(1 for e in exp if e['filt']==f) for f in set(e['filt'] for e in exp)},"t_ref",t_ref,flush=True)
# keys per exposure/filter
keys={}
for line in open("data/index/keys.tsv"):
    p=line.split("\t")
    if len(p)<3: continue
    k=p[0]; m=re.match(r"roman/public/1061/L4/(r010610100100100[346]001_\d+)_(wfi\d+)_(f062|f158|f213)_cat\.parquet$",k)
    if m: keys.setdefault(m.group(1),[]).append((k,m.group(2),m.group(3)))
print("cat files total",sum(len(v) for v in keys.values()),"exposures with cats",len(keys),flush=True)
# seeds from master
M=pd.read_parquet("work/muse_compactgal/master/1061_0.parquet")
def snr(f): return M[f"f2_{f}"]/M[f"e2_{f}"]
mag158=31.4-2.5*np.log10(M["f2_f158"].where(M["f2_f158"]>0))
sel=(M.ext_f158==False)&(M.fwhm_f158<=0.6)&(snr("f062")>=15)&(snr("f158")>=15)&(snr("f213")>=15)&(mag158>=18)&(mag158<=25)
S=M[sel].copy().reset_index(drop=True)
S["idx"]=np.arange(len(S)); S["mag158"]=mag158[sel].values
for f in ("f062","f158","f213"): S[f"stackmag_{f}"]=31.4-2.5*np.log10(S[f"f2_{f}"].where(S[f"f2_{f}"]>0))
S[["idx","ra","dec","mag158","stackmag_f062","stackmag_f158","stackmag_f213","fwhm_f158"]].to_csv(os.path.join(OUT,"results/seeds.csv"),index=False)
print("seeds",len(S),flush=True)
from scipy.spatial import cKDTree
cosd=np.cos(np.radians(S.dec.values))
seed_xyz=np.c_[S.ra.values*cosd, S.dec.values*cosd, S.dec.values]  # scaled approx; use deg*3600/cosd handling below via sky coords
# Proper unit vectors
ra_r=np.radians(S.ra.values); dec_r=np.radians(S.dec.values)
seed_u=np.c_[np.cos(dec_r)*np.cos(ra_r), np.cos(dec_r)*np.sin(ra_r), np.sin(dec_r)]
tree=cKDTree(seed_u)
tol_rad=np.radians(0.5/3600.0); tol_chord=2*np.sin(tol_rad/2)
cols=["ra_psf","dec_psf","psf_flux","psf_flux_err","x_psf","y_psf","sharpness","nn_distance","is_extended"]
emeta={e["exp"]:e for e in exp}
rows=[]; nfiles=0
for e in exp:
    eid=e["exp"]; flist=sorted(keys.get(eid,[]))
    if not flist: print("NO CATS",eid,flush=True); continue
    for key,detname,filt in flist:
        dest=os.path.join(TMP,os.path.basename(key))
        try: get(key,dest)
        except Exception as ex: print("GET FAIL",key,repr(ex)[:200],flush=True); continue
        try: T=pd.read_parquet(dest,columns=cols)
        except Exception as ex: print("READ FAIL",key,repr(ex)[:200],flush=True); os.remove(dest); continue
        os.remove(dest); nfiles+=1
        fin=np.isfinite(T.ra_psf.values)&np.isfinite(T.dec_psf.values)
        T=T[fin].reset_index(drop=True)
        rr=np.radians(T.ra_psf.values); dd=np.radians(T.dec_psf.values)
        U=np.c_[np.cos(dd)*np.cos(rr),np.cos(dd)*np.sin(rr),np.sin(dd)]
        dist,ii=tree.query(U,k=1)
        m=dist<=tol_chord
        if m.sum()==0: continue
        d=T[m].copy()
        d["idx"]=ii[m]; d["exp"]=eid; d["filt"]=e["filt"]; d["det"]=int(detname[3:]); d["t"]=(float(e["mjd_mid"])-t_ref)
        rows.append(d)
    print("exp",eid,e["filt"],"elapsed",round(time.time()-t0,1),"files",nfiles,"rows_sofar",sum(len(r) for r in rows),flush=True)
P=pd.concat(rows,ignore_index=True)
P["mag"]=31.4-2.5*np.log10(P.psf_flux.where(P.psf_flux>0))
P["snr"]=P.psf_flux/P.psf_flux_err
# ensemble offsets per exposure vs stacked mag same filter
sm={"F062":"stackmag_f062","F158":"stackmag_f158","F213":"stackmag_f213"}
sd=dict(zip(S.idx,S.ra))
P["stackmag"]=[S[sm[f]].values[i] for f,i in zip(P.filt,P.idx)]
off=P.groupby("exp").apply(lambda g: float(np.nanmedian(g.mag-g.stackmag)),include_groups=False)
P["offset"]=P.exp.map(off); P["mag_corr"]=P.mag-P.offset
P["sigma"]=np.sqrt((1.0857/P.snr)**2+0.03**2)
good=P[(P.psf_flux>0)&(P.snr>=5)&np.isfinite(P.mag_corr)&((P.sharpness>=0.3)&(P.sharpness<=1.3)|P.sharpness.isna())].copy()
good.to_parquet(os.path.join(OUT,"results/lightcurves.parquet"),index=False)
offdf=pd.DataFrame({"exp":off.index,"offset":off.values}); offdf.to_csv(os.path.join(OUT,"results/exposure_offsets.csv"),index=False)
cov=good.groupby(["idx","filt"]).size().unstack(fill_value=0)
for c in ("F062","F158","F213"):
    if c not in cov: cov[c]=0
cov["n"]=cov.sum(axis=1); cov.to_csv(os.path.join(OUT,"results/coverage.csv"))
searched=cov[(cov.n>=12)&(cov.F062>=4)&(cov.F158>=3)&(cov.F213>=3)]
info=dict(n_seeds=int(len(S)),n_points_good=int(len(good)),n_files_read=nfiles,n_searched=int(len(searched)),
  coverage=dict(n_ge12=int((cov.n>=12).sum()),filt_counts={c:int((cov[c]>0).sum()) for c in ("F062","F158","F213")}),
  span_d=float(good.t.max()-good.t.min()),elapsed_s=float(time.time()-t0),t_ref_mjd=t_ref)
json.dump(info,open(os.path.join(OUT,"results/step0_counts.json"),"w"),indent=1)
print(json.dumps(info,indent=1),flush=True)
print("00 DONE",round(time.time()-t0,1),flush=True)
