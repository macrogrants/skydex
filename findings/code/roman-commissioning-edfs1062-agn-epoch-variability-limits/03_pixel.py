import os, sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
ROOT="."; W=ROOT+"/work/muse_agnexpoch"; TMP=W+"/tmp_l3"; os.makedirs(TMP,exist_ok=True)
sys.path.insert(0,ROOT+"/code")
import s3util, asdf
# aperture photometry on an L3 coadd asdf: returns (aper_flux_njy_equiv, ok, note)
# L3 science units are counts/sec/pixel-ish; only RATIOS between epochs are used, with the same aperture.
def open_image(path):
    with asdf.open(path) as af:
        tree=af.tree
        print("ASDFKEYS",path,sorted(tree.keys()),flush=True)
        if "data" in tree:
            arr=np.asarray(tree["data"].data if hasattr(tree["data"],"data") else tree["data"],dtype=float)
        else:
            raise RuntimeError("no data key")
        wcs=None
        # roman L3: meta.wcs (gwcs) or top-level wcs
        for cand in [tree.get("meta",{}).get("wcs") if isinstance(tree.get("meta"),dict) else None, tree.get("wcs")]:
            if cand is not None: wcs=cand; break
        return arr,wcs
def sky_to_pix(wcs,ra,dec):
    # gwcs: wcs.skycoord_to_pixel_values or (ra,dec)->(x,y)
    try:
        from astropy.coordinates import SkyCoord
        import astropy.units as u
        sc=SkyCoord(ra*u.deg,dec*u.deg,frame="icrs")
        x,y=wcs.world_to_pixel(sc)
        return float(x),float(y)
    except Exception as e:
        x,y=wcs(ra,dec)
        return float(x),float(y)
def aperture(path,ra,dec):
    arr,wcs=open_image(path)
    if wcs is None: return np.nan,"no wcs"
    x,y=sky_to_pix(wcs,ra,dec)
    pixscale=0.11
    r_ap=0.4/pixscale; r_in=0.8/pixscale; r_out=1.2/pixscale
    yy,xx=np.mgrid[0:arr.shape[0],0:arr.shape[1]]
    # restrict to box for speed
    x0,x1=int(max(0,x-20)),int(min(arr.shape[1],x+21)); y0,y1=int(max(0,y-20)),int(min(arr.shape[0],y+21))
    sub=arr[y0:y1,x0:x1]; yy,xx=np.mgrid[y0:y1,x0:x1]
    d=np.sqrt((xx-x)**2+(yy-y)**2)
    m=np.isfinite(sub)
    bg=np.median(sub[m&(d>=r_in)&(d<=r_out)]) if (m&(d>=r_in)&(d<=r_out)).sum()>10 else 0.0
    flux=float(np.nansum(sub[m&(d<=r_ap)]-bg))
    # neighbour flux in aperture-adjacent ring note: peak offset
    return flux,"ok x=%.1f y=%.1f bg=%.3g npix_ap=%d"%(x,y,bg,int((m&(d<=r_ap)).sum()))
def main():
    agn=pd.read_csv(W+"/agn_targets_infield.csv")
    ft=pd.read_csv(W+"/filter_tests.csv")
    meta=pd.read_csv(ROOT+"/work/highz/cat/1062/meta_0.csv",usecols=["cell","filt","ra_c","dec_c"],dtype={"cell":str})
    cells=meta.drop_duplicates("cell")
    out=[]
    for tid in [345,929,376,787]:
        a=agn.iloc[tid]; ra=float(a.ra_roman); dec=float(a.dec_roman)
        d2=(cells.ra_c.values-ra)**2*np.cos(np.radians(dec))**2+(cells.dec_c.values-dec)**2
        cell=str(cells.iloc[int(np.argmin(d2))].cell)
        passes=ft[(ft["sample"]=="agn")&(ft.tid==tid)&(ft.pass_screen==True)]
        for _,pf in passes.iterrows():
            filt=str(pf.filt); res={}
            for ep,v in [(0,"01001001001001"),(1,"02001001001001")]:
                key="roman/public/1062/L3/r01062_p_v%s_%s_%s_coadd.asdf"%(v,cell,filt)
                dest=TMP+"/%s_%s_%s.asdf"%(cell,filt,v)
                try:
                    s3util.get(key,dest)
                    val,note=aperture(dest,ra,dec); res[ep]=val
                    print(tid,filt,ep,v,val,note,flush=True)
                except Exception as e:
                    print("PIXFAIL",tid,filt,ep,v,repr(e)[:300],flush=True)
                    res[ep]=np.nan
                finally:
                    if os.path.exists(dest): os.remove(dest)
            f0=res.get(0,np.nan); f1=res.get(1,np.nan)
            frac_pix=(f1-f0)/f0 if (np.isfinite(f0) and np.isfinite(f1) and f0!=0) else np.nan
            out.append((tid,ra,dec,cell,filt,float(pf.frac),float(pf.z),f0,f1,frac_pix))
            print("PIXRESULT",out[-1],flush=True)
    O=pd.DataFrame(out,columns=["tid","ra","dec","cell","filt","frac_cat","z_cat","pix_f0","pix_f1","frac_pix"])
    O.to_csv(W+"/pixel_verify.csv",index=False)
    print("DONE03",len(O))
if __name__=="__main__": main()
