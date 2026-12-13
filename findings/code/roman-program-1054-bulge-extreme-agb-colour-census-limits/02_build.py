import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
# Loose matched sets per frozen subfield (RULES sec.3). On-disk catalogues only.
# P1 Oct12 trio paired by (segment,detector); P2/P3 by index polys <2as same detector.
import glob, re, numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; CAT=f"{ROOT}/work/bulge/cat"; W=f"{ROOT}/work/muse_bulgeagb"; os.makedirs(W,exist_ok=True)
def load(p):
    z=np.load(p); return {k:z[k] for k in z.files}
def match_idx(ra_r,dec_r,ra,dec,rad=0.3):
    c0=np.cos(np.radians(np.median(dec_r)))
    tr=cKDTree(np.c_[ra*c0,dec]); d,j=tr.query(np.c_[ra_r*c0,dec_r],k=1)
    return (np.isfinite(d)&(d*3600<rad)), j, d*3600
def sn(f,e):
    with np.errstate(invalid="ignore",divide="ignore"): return np.where(e>0,f/e,np.nan)
# ---------- P1 ----------
def p1key(p):
    b=os.path.basename(p)[:-4]
    m=re.search(r"_(\d{4})_(wfi\d\d)_f\d+$",b); return (m.group(1),m.group(2)), b
maps={}
for f in ("f106","f129","f158"):
    dmap={}
    for pth in sorted(glob.glob(f"{CAT}/{f}/*.npz")):
        k,b=p1key(pth); dmap[k]=pth
    maps[f]=dmap
common=sorted(set(maps["f158"])&set(maps["f106"])&set(maps["f129"]))
print(f"P1 common (segment,det): {len(common)} {common}",flush=True)
rows1=[]
for k in common:
    za={f:load(maps[f][k]) for f in ("f106","f129","f158")}
    z=za["f158"]; ra=z["ra_psf"].astype(float); dec=z["dec_psf"].astype(float)
    # prefilters sn>=3 & flux>0 in anchor
    keepa=(z["psf_flux"]>0)&(sn(z["psf_flux"].astype(float),z["psf_flux_err"].astype(float))>=3)&np.isfinite(z["ra_psf"])&np.isfinite(z["dec_psf"])
    idxa=np.nonzero(keepa)[0]
    okd={}
    for f in ("f106","f129"):
        zz=za[f]; kb=(zz["psf_flux"]>0)&(sn(zz["psf_flux"].astype(float),zz["psf_flux_err"].astype(float))>=3)&np.isfinite(zz["ra_psf"])&np.isfinite(zz["dec_psf"])
        ok,j,s=match_idx(ra[idxa],dec[idxa],zz["ra_psf"][kb].astype(float),zz["dec_psf"][kb].astype(float))
        okd[f]=(ok,j,s,np.nonzero(kb)[0])
    ok=okd["f106"][0]&okd["f129"][0]; ii=idxa[ok]
    j1=okd["f106"][3][okd["f106"][1][ok]]; j2=okd["f129"][3][okd["f129"][1][ok]]
    r=pd.DataFrame(dict(subfield="SC",ra=ra[ii],dec=dec[ii],det=k[1],seg=k[0],
        f106=za["f106"]["psf_flux"][j1].astype(float),e106=za["f106"]["psf_flux_err"][j1].astype(float),
        f129=za["f129"]["psf_flux"][j2].astype(float),e129=za["f129"]["psf_flux_err"][j2].astype(float),
        f158=z["psf_flux"][ii].astype(float),e158=z["psf_flux_err"][ii].astype(float),
        sharp158=z["sharpness"][ii].astype(float),sharp106=za["f106"]["sharpness"][j1].astype(float),
        ext158=z["is_extended"][ii].astype(bool),nn158=z["nn_distance"][ii].astype(float),
        x158=z["x_psf"][ii].astype(float),y158=z["y_psf"][ii].astype(float),
        x106=za["f106"]["x_psf"][j1].astype(float),y106=za["f106"]["y_psf"][j1].astype(float),
        x129=za["f129"]["x_psf"][j2].astype(float),y129=za["f129"]["y_psf"][j2].astype(float),
        exp158=os.path.basename(maps["f158"][k])[:-4],exp106=os.path.basename(maps["f106"][k])[:-4],exp129=os.path.basename(maps["f129"][k])[:-4],
        sep106=okd["f106"][2][ok],sep129=okd["f129"][2][ok]))
    rows1.append(r); print(f" P1 {k}: loose matched {len(r)}",flush=True)
P1=pd.concat(rows1,ignore_index=True) if rows1 else pd.DataFrame()
P1.to_parquet(f"{W}/loose_sc.parquet",index=False); print(f"P1 loose total {len(P1)}",flush=True)
# ---------- generic pair builder ----------
def cen(poly): return np.array(str(poly).split(),float).reshape(4,2).mean(0)
def build_pair(fa,fb,sub,ref,blue):
    ia=pd.read_csv(f"{CAT}/index_{fa}.csv"); ib=pd.read_csv(f"{CAT}/index_{fb}.csv")
    ca=np.array([cen(x) for x in ia.poly]); cb=np.array([cen(x) for x in ib.poly])
    dd,jj=cKDTree(cb*np.array([0.87,1.0])).query(ca*np.array([0.87,1.0]))
    pairs=[(i,int(jj[i])) for i in range(len(ia)) if dd[i]*3600<2.0]
    print(f"{sub} {fa}-{fb}: paired {len(pairs)}/{len(ia)}",flush=True)
    rows=[]; ntot=0
    for n,(i,j) in enumerate(pairs):
        zb=load(str(ib.file.values[j])); za=load(str(ia.file.values[i]))
        # anchor = fb (ref), blue = fa
        fr=zb["psf_flux"].astype(float); er=zb["psf_flux_err"].astype(float)
        fb_=za["psf_flux"].astype(float); eb=za["psf_flux_err"].astype(float)
        ka=(fr>0)&(sn(fr,er)>=3)&np.isfinite(zb["ra_psf"])&np.isfinite(zb["dec_psf"]); kb=(fb_>0)&(sn(fb_,eb)>=3)&np.isfinite(za["ra_psf"])&np.isfinite(za["dec_psf"])
        ia_idx=np.nonzero(ka)[0]; ib_idx=np.nonzero(kb)[0]
        ok,jb,sb=match_idx(zb["ra_psf"][ia_idx].astype(float),zb["dec_psf"][ia_idx].astype(float),
                           za["ra_psf"][ib_idx].astype(float),za["dec_psf"][ib_idx].astype(float))
        ii=ia_idx[ok]; j1=ib_idx[jb[ok]]
        if len(ii)==0: continue
        rows.append(pd.DataFrame(dict(subfield=sub,
            ra=zb["ra_psf"][ii].astype(float),dec=zb["dec_psf"][ii].astype(float),
            det=str(ib.det.values[j]),mjd_ref=float(ib.mjd.values[j]),mjd_blue=float(ia.mjd.values[i]),
            exp_ref=str(ib.exp.values[j]),exp_blue=str(ia.exp.values[i]),
            f_ref=fr[ii],e_ref=er[ii],f_blue=fb_[j1],e_blue=eb[j1],
            sharp_ref=zb["sharpness"][ii].astype(float),sharp_blue=za["sharpness"][j1].astype(float),
            ext_ref=zb["is_extended"][ii].astype(bool),nn_ref=zb["nn_distance"][ii].astype(float),
            x_ref=zb["x_psf"][ii].astype(float),y_ref=zb["y_psf"][ii].astype(float),
            x_blue=za["x_psf"][j1].astype(float),y_blue=za["y_psf"][j1].astype(float),
            sep_blue=sb[ok])))
        ntot+=len(ii)
        if (n+1)%200==0: print(f" {sub} {n+1}/{len(pairs)} loose_so_far={ntot}",flush=True)
    P=pd.concat(rows,ignore_index=True) if rows else pd.DataFrame()
    P.to_parquet(f"{W}/loose_{sub.lower()}.parquet",index=False)
    print(f"{sub} loose total {len(P)}",flush=True); return P
P2=build_pair("f062","f184","SA","f184","f062")
P3=build_pair("f087","f213","SB","f213","f087")
print("DONE02",flush=True)
