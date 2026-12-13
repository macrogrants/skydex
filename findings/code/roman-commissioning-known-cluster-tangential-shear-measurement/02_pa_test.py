import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, urllib.request, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
prog="1062"; exp="r0106202002001005001_0002"
d=pd.read_parquet(f"work/muse_clustershear/audit_raw/{prog}_{exp}_f158_slim.parquet")
# bright elongated extended
flux=np.where(d.kron_flux.values>0,d.kron_flux.values,d.psf_flux.values)
mag=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan)); d["mag"]=mag
sel=d[(d.mag>20)&(d.mag<23)&(d.is_extended==True)&(d.ellipticity>0.35)].copy()
print("sel",len(sel),flush=True)
sel=sel.sort_values("mag").head(200)
# download wcs for needed dets
import asdf
BASE="https://stpubdata.s3.amazonaws.com/roman/public"
wcs={}
for det in sorted(sel.det.unique()):
    key=f"{BASE}/{prog}/L2/{exp}_wfi{int(det):02d}_f158_wcs.asdf"
    try:
        with urllib.request.urlopen(urllib.request.Request(key,headers={"User-Agent":"muse-clustershear-patest/1.0"}),timeout=120) as r: raw=r.read()
        af=asdf.open(io.BytesIO(raw)); w=af.tree["roman"].wcs_l2; wcs[int(det)]=w
        print("wcs det",det,len(raw),type(w),flush=True)
    except Exception as e: print("wcs fail",det,e,flush=True)
rows=[]
for det,g in sel.groupby("det"):
    if int(det) not in wcs: continue
    w=wcs[int(det)]
    for _,r in g.head(30).iterrows():
        x=float(r.x_psf); y=float(r.y_psf)
        try:
            ra0,dec0=w.pixel_to_world_values(x,y)
            # direction hypotheses in pixel coords: orientation_pix as math angle from +x pix axis, +y pix (row up = decreasing row in array? gwcs y is pixel y)
            pa_pix=np.deg2rad(float(r.orientation_pix))
            # offset +10 pix along (cos,sin) in (x,y) pixel coords
            ra1,dec1=w.pixel_to_world_values(x+10*np.cos(pa_pix), y+10*np.sin(pa_pix))
            # also -sin variant
            ra2,dec2=w.pixel_to_world_values(x+10*np.cos(pa_pix), y-10*np.sin(pa_pix))
        except Exception as e:
            print("ptw fail",e); continue
        def angs(ra1,dec1):
            dx=(float(ra1)-float(ra0))*np.cos(np.deg2rad(float(dec0))); dy=float(dec1)-float(dec0)
            astro=np.rad2deg(np.arctan2(dx,dy))%180.0  # from N through E
            math=np.rad2deg(np.arctan2(dy,dx))%180.0   # from E through N
            return astro,math
        a1,m1=angs(ra1,dec1); a2,m2=angs(ra2,dec2)
        rows.append(dict(det=int(det),ra=float(r.ra),dec=float(r.dec),mag=float(r.mag),ell=float(r.ellipticity),
            pa_sky=float(r.orientation_sky),pa_pix=float(r.orientation_pix),astro_plus=a1,math_plus=m1,astro_minus=a2,math_minus=m2))
R=pd.DataFrame(rows); R.to_csv("work/muse_clustershear/results/pa_test.csv",index=False)
def adiff(a,b): return float(np.median(np.abs((np.asarray(a)-np.asarray(b)+90)%180-90)))
for col in ["astro_plus","math_plus","astro_minus","math_minus"]:
    print(col,"median|pa_sky-col|",adiff(R.pa_sky,R[col]),"median|pa_pix-col|",adiff(R.pa_pix,R[col]))
print(R.head(20).to_string())
