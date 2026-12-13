import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import glob, re, numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); CAT=f"{ROOT}/work/bulge/cat"; OUT=f"{ROOT}/work/muse_wdbulge/results"
os.makedirs(OUT,exist_ok=True)
def load(p):
    z=np.load(p); return {k:z[k] for k in z.files}
def key_of(p):
    b=os.path.basename(p)[:-4]
    k=re.sub(r"_f\d+$","",b)
    k=re.sub(r"^(r0105404)\d\d\d", r"\1XXX", k)  # filter visit-segment digits differ per filter
    return k, b
def match_idx(ra_r,dec_r,ra,dec,rad_arcsec=0.3):
    c0=np.cos(np.radians(np.nanmedian(dec_r)))
    vm=np.isfinite(ra)&np.isfinite(dec); vi=np.nonzero(vm)[0]
    tr=cKDTree(np.c_[ra[vi]*c0,dec[vi]])
    vr=np.isfinite(ra_r)&np.isfinite(dec_r); ri=np.nonzero(vr)[0]
    d,j=tr.query(np.c_[ra_r[ri]*c0,dec_r[ri]],k=1)
    ok=np.zeros(len(ra_r),bool); jj=np.full(len(ra_r),-1); ss=np.full(len(ra_r),np.nan)
    hit=np.isfinite(d)&(d*3600<rad_arcsec)
    ok[ri[hit]]=True; jj[ri[hit]]=vi[j[hit]]; ss[ri[hit]]=d[hit]*3600
    return ok,jj,ss
def mag(f):
    with np.errstate(invalid="ignore",divide="ignore"): return 31.4-2.5*np.log10(np.where(f>0,f,np.nan))
# ---------- P1: Oct12 F106/F129/F158, anchor F158 ----------
p1keys={}
for f in ["f106","f129","f158"]:
    d={}
    for p in sorted(glob.glob(f"{CAT}/{f}/*.npz")):
        k,b=key_of(p); d[k]=p
    p1keys[f]=d
common=sorted(set(p1keys["f158"])&set(p1keys["f106"])&set(p1keys["f129"]))
print(f"P1 common detector pointings: {len(common)} {common}",flush=True)
seps=[]; rows=[]
for k in common:
    det=re.search(r"(wfi\d\d)$",k).group(1)
    z158=load(p1keys["f158"][k]); z106=load(p1keys["f106"][k]); z129=load(p1keys["f129"][k])
    ra=z158["ra_psf"].astype(float); dec=z158["dec_psf"].astype(float)
    ok106,j106,s106=match_idx(ra,dec,z106["ra_psf"].astype(float),z106["dec_psf"].astype(float))
    ok129,j129,s129=match_idx(ra,dec,z129["ra_psf"].astype(float),z129["dec_psf"].astype(float))
    ok=ok106&ok129; seps += [s106[ok106],s129[ok129]]
    ii=np.nonzero(ok)[0]; j1=j106[ii]; j2=j129[ii]
    r=pd.DataFrame(dict(
        ra=ra[ii],dec=dec[ii],det=det,key=k,
        f106=z106["psf_flux"][j1].astype(float),e106=z106["psf_flux_err"][j1].astype(float),
        f129=z129["psf_flux"][j2].astype(float),e129=z129["psf_flux_err"][j2].astype(float),
        f158=z158["psf_flux"][ii].astype(float),e158=z158["psf_flux_err"][ii].astype(float),
        ext106=z106["is_extended"][j1].astype(bool),ext129=z129["is_extended"][j2].astype(bool),ext158=z158["is_extended"][ii].astype(bool),
        nn158=z158["nn_distance"][ii].astype(float),img158=z158["image_flags"][ii].astype(int),
        x158=z158["x_psf"][ii].astype(float),y158=z158["y_psf"][ii].astype(float),
        x106=z106["x_psf"][j1].astype(float),y106=z106["y_psf"][j1].astype(float),
        x129=z129["x_psf"][j2].astype(float),y129=z129["y_psf"][j2].astype(float),
        sep106=s106[ii],sep129=s129[ii],
        exp158=os.path.basename(p1keys["f158"][k])[:-4],exp106=os.path.basename(p1keys["f106"][k])[:-4],exp129=os.path.basename(p1keys["f129"][k])[:-4]))
    rows.append(r); print(f" P1 {k}: ref {len(ra)} matched3 {len(r)}",flush=True)
P1=pd.concat(rows,ignore_index=True) if rows else pd.DataFrame()
P1.to_parquet(f"{OUT}/matched_p1.parquet",index=False)
sa=np.concatenate(seps) if seps else np.array([])
print(f"P1 total matched {len(P1)} sep median {np.median(sa):.3f}as p95 {np.percentile(sa,95):.3f}as",flush=True)
# ---------- P2: F062/F184 pairs, anchor F184 ----------
ia=pd.read_csv(f"{CAT}/index_f062.csv"); ib=pd.read_csv(f"{CAT}/index_f184.csv")
def cen(p):
    v=np.array(str(p).split(),float).reshape(4,2); return v.mean(0)
ca=np.array([cen(p) for p in ia.poly]); cb=np.array([cen(p) for p in ib.poly])
dd,jj=cKDTree(cb*np.array([0.87,1.0])).query(ca*np.array([0.87,1.0]))
pairs=[(i,int(jj[i])) for i in range(len(ia)) if dd[i]*3600<2.0]
print(f"P2 paired detector pointings: {len(pairs)}/{len(ia)}",flush=True)
rows=[]; ntot=0
for n,(i,j) in enumerate(pairs):
    za=load(ia.file.values[i]); zb=load(ib.file.values[j])
    ra=zb["ra_psf"].astype(float); dec=zb["dec_psf"].astype(float)
    ok,j62,s62=match_idx(ra,dec,za["ra_psf"].astype(float),za["dec_psf"].astype(float))
    f184=zb["psf_flux"].astype(float); e184=zb["psf_flux_err"].astype(float)
    f62=za["psf_flux"].astype(float); e62=za["psf_flux_err"].astype(float)
    with np.errstate(invalid="ignore",divide="ignore"):
        sn184=f184/e184
    ii=np.nonzero(ok)[0]; j1=j62[ii]
    sn184_i=sn184[ii]; sn62_i=f62[j1]/e62[j1]
    keep=(sn184_i>=8)&(sn62_i>=8)
    ii=ii[keep]; j1=j1[keep]; ntot+=len(ii)
    if len(ii)==0: continue
    rows.append(pd.DataFrame(dict(
        ra=ra[ii],dec=dec[ii],det=str(ib.det.values[j]),mjd184=float(ib.mjd.values[j]),
        exp184=str(ib.exp.values[j]),exp062=str(ia.exp.values[i]),
        f062=f62[j1],e062=e62[j1],f184=f184[ii],e184=e184[ii],
        ext062=za["is_extended"][j1].astype(bool),ext184=zb["is_extended"][ii].astype(bool),
        nn184=zb["nn_distance"][ii].astype(float),img184=zb["image_flags"][ii].astype(int),
        x184=zb["x_psf"][ii].astype(float),y184=zb["y_psf"][ii].astype(float),
        x062=za["x_psf"][j1].astype(float),y062=za["y_psf"][j1].astype(float),sep062=s62[ii])))
    if (n+1)%150==0: print(f" P2 {n+1}/{len(pairs)} kept_rows_so_far={ntot}",flush=True)
P2=pd.concat(rows,ignore_index=True) if rows else pd.DataFrame()
P2.to_parquet(f"{OUT}/matched_p2.parquet",index=False)
print(f"P2 total kept(sn184>=8,sn062>=8) {len(P2)} pointings_used {P2.exp184.nunique() if len(P2) else 0} exp x dets {P2.groupby([chr(101)+chr(120)+chr(112)+chr(49)+chr(56)+chr(52),chr(100)+chr(101)+chr(116)]).ngroups if len(P2) else 0}",flush=True)
print("DONE02")
