"""Rebuild the small derived time-series tables from public archive ZIPs."""
from pathlib import Path
from urllib.request import urlopen
import io, csv, zipfile, sys
from astropy.io import fits
from astropy.time import Time
import numpy as np
import pandas as pd

def data(name,url):
    local = Path(sys.argv[1] if len(sys.argv)>1 else ".")/name
    if local.exists():
        return local.read_bytes()
    return urlopen(url,timeout=120).read()

def tess():
    from astropy.coordinates import SkyCoord,get_body_barycentric
    from astropy.constants import c
    from astropy import units as u
    star=SkyCoord(212.3868152,50.0489647,unit="deg")
    y,x=np.indices((7,7)).reshape(2,-1)-3
    d=np.c_[np.ones(49),x,y]
    plane=np.eye(49)-d@np.linalg.pinv(d)
    with open("tess.csv","w",newline="") as file:
        out=csv.writer(file,lineterminator="\n")
        out.writerow(["sector","cycle","secondary","btjd","proj","box","correction_s"])
        for s in [22,23,49,50,76,77]:
            url="https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=212.3868152&dec=50.0489647&y=7&x=7&units=px&sector="+str(s)
            with zipfile.ZipFile(io.BytesIO(data(f"s{s}.zip",url))) as z:
                name=next(n for n in z.namelist() if n.endswith(".fits"))
                with fits.open(io.BytesIO(z.read(name))) as h:
                    a=h[1].data
                    t=a["TIME"].astype(float)
                    f=a["FLUX"].astype(float).reshape(-1,49)
                    ok=(a["QUALITY"]==0)&np.isfinite(t)&np.isfinite(f).all(1)
                    t,f=t[ok],f[ok]
                    corr=a["TIMECORR"][ok].astype(float)
                    times=Time(2457000,t-corr,format="jd",scale="tdb")
                    delta=(get_body_barycentric("earth",times).dot(star.cartesian)/c).to_value(u.s)-corr*86400
            scene=np.median(f,axis=0)@plane
            proj=(f@scene)/(scene@scene)
            border=np.maximum(abs(x),abs(y))==3
            box=np.maximum(abs(x-x[scene.argmax()]),abs(y-y[scene.argmax()]))<=1
            flux=f[:,box].sum(1)-box.sum()*np.median(f[:,border],axis=1)
            flux/=np.median(flux)
            for sec in [0,1]:
                cycles=(t-3385.8993)/5.98383-sec*.482
                for i in np.where(abs(cycles-cycles.round())*5.98383*24<7)[0]:
                    out.writerow([s,round(cycles[i]),sec,f"{t[i]:.8f}",f"{proj[i]:.6f}",f"{flux[i]:.6f}",f"{delta[i]:.1f}"])

def gaia():
    tables=[]
    for id,suffix in [(1511212525458984320,"B"),(1511212525458984448,"")]:
        url=f"https://gea.esac.esa.int/data-server/data?VALID_DATA=false&ID={id}&RELEASE=Gaia+DR4&DATA_STRUCTURE=DATAMODEL_STANDARD&FORMAT=csv&RETRIEVAL_TYPE=EPOCH_PHOTOMETRY&USE_ZIP_ALWAYS=true"
        g=pd.read_csv(io.BytesIO(data(f"10747609{suffix}.zip",url)),compression="zip")
        g=g.dropna(subset=["g_flux","g_obs_time"]).copy()
        g["btjd"]=Time(g.g_obs_time.to_numpy(),2455197.5,format="jd",scale="tcb").tdb.jd-2457000
        ccdurl=url.replace("EPOCH_PHOTOMETRY","EPOCH_PHOTOMETRY_CCD")
        ccd=pd.read_csv(io.BytesIO(data(str(id)+".zip",ccdurl)),compression="zip")
        g=g.merge(ccd[["transit_id","af_flux","sm_flux"]],on="transit_id",how="left",validate="1:1")
        tables.append(g[["source_id","transit_id","g_n_obs","btjd","g_flux","g_flux_error","transit_acq_flags","transit_proc_flags","phot_ccd_proc_flags","af_flux","sm_flux"]])
    pd.concat(tables).to_csv("gaia.csv",index=False,float_format="%.9f")

def ztf():
    from astropy.coordinates import SkyCoord,get_body_barycentric
    from astropy.constants import c
    from astropy import units as u
    url="https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE+212.3868152+50.0489647+0.004&FORMAT=CSV"
    d=pd.read_csv(io.BytesIO(data("ztf_raw.csv",url)))
    d=d[(d.catflags==0)&(d.magerr<.05)&(d.field==758)].copy()
    x=Time(d.mjd.to_numpy(),format="mjd",scale="utc")
    star=SkyCoord(212.3868152,50.0489647,unit="deg")
    t=Time(d.hjd.to_numpy(),format="jd",scale="utc").tdb.jd+(get_body_barycentric("sun",x).dot(star.cartesian)/c).to_value(u.day)-2457000
    d["btjd"]=t
    d["night"]=np.floor(d.mjd-.5).astype(int)
    d[["oid","btjd","night","mag","chi"]].to_csv("ztf.csv",index=False,float_format="%.8f")

if __name__=="__main__":
    tess()
    gaia()
    ztf()
