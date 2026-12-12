import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0,"code/highz"); import l3io
PX=0.055
cat=pd.read_parquet("work/highz/cat/1062/057m50x58y65.parquet"); cat["visit"]=cat.visit.astype(str)
m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in glob.glob("work/highz/cat/1062/meta_*.csv")],ignore_index=True).drop_duplicates(["cell","visit","filt"])
m["ckey"]=m.key.str.replace("/L4/","/L3/",regex=False).str.replace("_cat.parquet","_coadd.asdf",regex=False)
meta={(r.cell,r.visit,r.filt):r.ckey for r in m.itertuples()}
def apsum(a2,x,y,rr,sky):
    xi,yi=int(round(x)),int(round(y)); R=45
    sub=a2[yi-R:yi+R+1,xi-R:xi+R+1].astype("f8"); yy,xx=np.mgrid[0:sub.shape[0],0:sub.shape[1]]
    r=np.hypot(xx-R,yy-R)*PX; return float(np.nansum((sub-sky)[r<=rr]))
def measure(a2,x,y):
    xi,yi=int(round(x)),int(round(y)); R=45
    sub=a2[yi-R:yi+R+1,xi-R:xi+R+1].astype("f8"); yy,xx=np.mgrid[0:sub.shape[0],0:sub.shape[1]]
    r=np.hypot(xx-R,yy-R)*PX; sky=float(np.nanmedian(sub[(r>1.4)&(r<2.2)]))
    return sky, apsum(a2,x,y,0.2,sky), apsum(a2,x,y,0.4,sky)
x0,y0=4213.266,1737.7592
for filt in ["f062","f087","f106","f129","f158","f184"]:
    g=cat[(cat.filt==filt)&(np.hypot(cat.x_centroid-x0,cat.y_centroid-y0)<=4.5)].copy()
    g["sn"]=g.aper02_flux/g.aper02_flux_err; b=g.sort_values("sn",ascending=False).iloc[0]; visit=str(b.visit)
    key=meta[("057m50x58y65",visit,filt)]; arr=np.asarray(l3io.read_array(key,"data"))
    sky_o,f02_o,f04_o=measure(arr,x0,y0)
    sky_c,f02_c,f04_c=measure(arr,b.x_centroid,b.y_centroid)
    print(filt,visit,"catpos",round(float(b.x_centroid),1),round(float(b.y_centroid),1),
          "cat_aper02",round(float(b.aper02_flux),1),"cat_aper04",round(float(b.aper04_flux),1),
          "pix@stack f02x71",round(f02_o*71,1),"f04x71",round(f04_o*71,1),"sky",round(sky_o,3),
          "| pix@catpos f02x71",round(f02_c*71,1),"f04x71",round(f04_c*71,1),flush=True)
    # 5 brightest calibrators scatter
    gg=cat[(cat.visit==visit)&(cat.filt==filt)].copy(); gg["sn"]=gg.aper02_flux/gg.aper02_flux_err
    top=gg[gg.sn>=30].sort_values("aper02_flux",ascending=False).head(8)
    for _,s in top.iterrows():
        sk,ff,_=measure(arr,s.x_centroid,s.y_centroid)
        print("   star cat",round(float(s.aper02_flux),1),"pixx71",round(ff*71,1),"ratio",round(float(s.aper02_flux/(ff*71)) if ff else -1,3),"ext",s.is_extended,flush=True)
    del arr
