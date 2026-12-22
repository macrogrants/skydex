"""Reacquire the exact reduced LCO and ZTF frames by archive ID."""
from pathlib import Path
from urllib.parse import urlencode
import numpy as np,pandas as pd,requests,io,sys,hashlib,time
from astropy.io import fits
from astropy.wcs import WCS,FITSFixedWarning
from astropy.nddata import Cutout2D
from astropy.coordinates import SkyCoord
from astropy import units as u
import warnings
warnings.filterwarnings('ignore',category=FITSFixedWarning)
center=SkyCoord(23.294458,30.454083,unit='deg')
def checkhash(p):
    return hashlib.sha256(fits.getdata(p).astype('>f4').tobytes()).hexdigest()
def writefile(path,h,values):
    fits.writeto(path,values.astype(np.float32),header=h,overwrite=True,output_verify='silentfix')
def partial(url,x,y):
    r=requests.get(url,headers={'Range':f'bytes={x}-{y}'},timeout=70)
    if r.status_code!=206 or len(r.content)!=y-x+1:raise ValueError(f'Range unavailable, status {r.status_code}')
    return r.content
def getlco(url,path,method):
    link=requests.get(url,timeout=35).json()['url']
    if method=='full':
        r=requests.get(link,timeout=120);r.raise_for_status()
        with fits.open(io.BytesIO(r.content)) as hd:
            h=hd[1].header.copy();w=WCS(h)
            im=Cutout2D(hd[1].data,center,size=215*u.arcsec,wcs=w)
            h.update(im.wcs.to_header(relax=True));writefile(path,h,im.data)
        return
    # LCO tiled-compressed FITS uses one image row per tile.
    buf=partial(link,0,399999)
    stop=buf.index(b'END     '+b' '*72,2880)+80
    hdr=fits.Header.fromstring(buf[2880:stop].decode('ascii'))
    assert hdr['ZTILE2']==1 and hdr['ZTILE1']==hdr['ZNAXIS1']
    off=((stop+2879)//2880)*2880
    base=off+hdr['NAXIS2']*hdr['NAXIS1']
    assert base<=len(buf) and hdr['NAXIS2']==hdr['ZNAXIS2']
    ims=io.BytesIO(buf)
    ims.seek(((base+hdr["PCOUNT"]+2879)//2880)*2880-1)
    ims.write(b'\0');ims.seek(0)
    with fits.open(ims) as hd:
        h=hd[1].header.copy();w=WCS(h)
        x,y=w.world_to_pixel(center);ix,iy=int(np.rint(x)),int(np.rint(y))
        half=round(107.5/w.proj_plane_pixel_scales()[0].to_value(u.arcsec))
        x0,x1=max(0,ix-half),min(hdr['ZNAXIS1'],ix+half+1)
        y0,y1=max(0,iy-half),min(hdr['ZNAXIS2'],iy+half+1)
        desc=np.ndarray((hdr['NAXIS2'],4),dtype='>i4',buffer=buf,offset=off,strides=(hdr['NAXIS1'],4))
        xlo=base+int(desc[y0,1]);xhi=base+int(desc[y1-1,1])+int(desc[y1-1,0])
        dat=partial(link,xlo,xhi-1)
        ims.seek(xlo);ims.write(dat)
        sl=(slice(y0,y1),slice(x0,x1))
        im=hd[1].section[sl].copy()
        h.update(w[sl].to_header(relax=True))
        writefile(path,h,im)
def fetch():
    for r in pd.read_csv('manifest.csv',dtype={'id':str}).itertuples():
        p=Path('raw')/r.archive/(r.id+'.fits');p.parent.mkdir(parents=True,exist_ok=True)
        for attempt in range(3):
            try:
                if not p.exists():
                    if r.archive=='lco':getlco(r.url,p,r.method)
                    else:
                        rr=requests.get(r.url,timeout=50);rr.raise_for_status()
                        p.write_bytes(rr.content)
                assert checkhash(p)==r.pixel_sha256,(r.id,'changed pixels')
                break
            except Exception as e:
                print(r.id,type(e).__name__,flush=True)
                if attempt==2:raise RuntimeError(f'Check archive access and frame {r.id}') from None
                time.sleep(3)
if __name__=='__main__':fetch()
