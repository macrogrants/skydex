"""Refit Roman WFI09 PSFs from sources.csv. The ASDF reader works only on
these release-specific LZ4 ranges. Verify their SHA256 before decoding and
the extracted array hashes before fitting. See PIXELS.txt for usage."""
from pathlib import Path
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np, pandas as pd
from scipy.optimize import least_squares
import argparse
import csv, hashlib, io, re
from concurrent.futures import ThreadPoolExecutor


def records():
    with Path(__file__).with_name('sources.csv').open() as f:
        return list(csv.DictReader(f))


def check(buf, expected):
    if hashlib.sha256(buf).hexdigest() != expected:
        raise ValueError("Digest differs. Stop and check product version.")


def piece(url, start, stop=None):
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    if not url.startswith('https://stpubdata.s3.amazonaws.com/roman/public/1018/'):
        raise ValueError(url)
    value = str(start) if stop is None else f'{start}-{stop-1}'
    with requests.Session() as client:
        client.mount('https://', HTTPAdapter(max_retries=Retry(
            total=3, backoff_factor=1, status_forcelist=(429,500,502,503,504))))
        r = client.get(url, headers={'Range': 'bytes='+value}, timeout=90)
        if r.status_code != 206:
            raise IOError((url, r.status_code, 'Expected a range response'))
        size = int(r.headers['Content-Range'].split('/')[-1])
        if stop is None:
            start,stop = max(size+start,0), size
        if (r.headers['Content-Range'] != f'bytes {start}-{stop-1}/{size}'
                or len(r.content) != stop-start):
            raise IOError('Wrong byte interval')
        return r.content, size


def catalogue(row):
    import pyarrow.parquet as pq
    url = row['L4']
    tail,size = piece(url,-65536)
    length = int.from_bytes(tail[-8:-4],'little')+8
    if length > len(tail):
        tail,_ = piece(url,size-length,size)
    meta = pq.read_metadata(io.BytesIO(b'PAR1'+tail[-length:]))
    if meta.num_row_groups != 1:
        raise ValueError("Unexpected Parquet layout")
    group = meta.row_group(0)
    cols = {group.column(i).path_in_schema:group.column(i) for i in range(group.num_columns)}
    names = ['ra_psf','dec_psf','x_psf','y_psf','psf_flux','nn_distance']
    v = io.BytesIO()
    v.seek(size-1)
    v.write(b'\0')
    for batch in [names[:2],names[2:4],names[4:5],names[5:]]:
        ranges = [(cols[c].dictionary_page_offset or cols[c].data_page_offset,
                   cols[c].total_compressed_size) for c in batch]
        start = min(x for x,n in ranges)
        stop = max(x+n for x,n in ranges)
        v.seek(start)
        v.write(piece(url,start,stop)[0])
    table = pq.ParquetFile(v,metadata=meta).read(columns=names,use_threads=False)
    a = np.array([table[k].to_numpy() for k in names]).T
    distance = np.hypot((a[:,0]-80.181387)*np.cos(np.radians(-69.225504)),a[:,1]+69.225504)*3600
    return a[np.argsort(distance)[:220]].astype('<f8')


def science(tail, centre):
    import lz4.block
    # In visit A the slice ends at the science block boundary. In visit B
    # the two complete compressed chunks cover output chunks seven and eight.
    chunk = 4194304
    for match in re.finditer(chunk.to_bytes(4,'little'), tail):
        i = match.start()-4
        if i < 0:
            continue
        chunks = []
        try:
            while i < len(tail):
                size = int.from_bytes(tail[i:i+4],'big')
                if not 100000 < size <= 4300000:
                    break
                z = lz4.block.decompress(tail[i+4:i+4+size])
                chunks.append(z)
                i += size+4
                if centre and len(chunks)==2:
                    break
        except lz4.block.LZ4BlockError:
            continue
        if len(chunks)<2 or (not centre and i!=len(tail)):
            continue
        if centre and not all(len(z)==chunk for z in chunks):
            continue
        raw = b''.join(chunks)
        offset = 7*chunk if centre else 4088*4088*4-len(raw)
        skip = (-offset) % (4088*4)
        count = (len(raw)-skip)//(4088*4)
        return np.frombuffer(raw,'<f4',count*4088,skip).reshape(count,4088), (offset+skip)//(4088*4)
    raise ValueError('The expected LZ4 blocks are absent')


def quality(raw):
    import lz4.block
    if raw[:4]!=b'\xd3BLK' or raw[10:13]!=b'lz4':
        raise ValueError('Wrong ASDF block')
    i = 54
    chunks = []
    while i<len(raw):
        n = int.from_bytes(raw[i:i+4],'big')
        chunks.append(lz4.block.decompress(raw[i+4:i+4+n]))
        i += 4+n
    return np.frombuffer(b''.join(chunks),'<u4').reshape(4088,4088)


def verify(row, img, dq, cat):
    for name, a in [('image',img),('dq',dq),('catalog',cat)]:
        check(a.tobytes(),row[name+'_sha256'])
    return img,dq,cat


def download(row):
    def block(key):
        buf,_ = piece(row['L2'],int(row[key+'_start']),int(row[key+'_stop']))
        check(buf,row[key+'_sha256'])
        return buf
    x,y = int(row['x0']),int(row['y0'])
    grid,origin = science(block('pixel'),y<3000)
    img = grid[y-origin:y-origin+165,x:x+169].copy()
    dq = quality(block('flags'))[y:y+165,x:x+169].copy()
    del grid
    result = verify(row,img,dq,catalogue(row))
    print(row['tag'],'verified',flush=True)
    return result


def fetch(rows):
    with ThreadPoolExecutor(3) as pool:
        return dict(zip([r['tag'] for r in rows], pool.map(download,rows)))


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', default='regenerated', help='new directory for output CSV files')
dest = Path(parser.parse_args().output)
if dest.exists():
    parser.error("Choose a new output folder to avoid overwriting results.")
rows = records()
metadata = {row['tag']:row for row in rows}
arrays = fetch(rows)
np.set_printoptions(precision=4,suppress=True)


def coords(c):
    return (c[:,:2]-[80.181387,-69.225504])*[3600*np.cos(np.deg2rad(-69.225504)),3600]


def M(x):
    a,b=x.T
    return np.c_[np.ones(len(a)),a,b,a*a,b*b,a*b]


def inp(key):
    row=metadata[key]
    original,dq,c=arrays[key]
    img=original.astype(float)
    img[dq!=0]=np.nan
    xy=c[:,2:4]-[int(row['x0']),int(row['y0'])]
    return float(row['start_mjd_utc']),coords(c),xy,img,c[:,4],c[:,5]


tags=list(metadata)
assert len(tags)==16
# Use first bright November 17 exposure of A to define a single control roster. Row 0 forced at the specified sky position.
_,src,_,_,f0,nn0=inp(tags[0])
src[0]=0
chosen=(np.hypot(*src.T)<7.7)&(nn0>.50)&(f0>3500)
chosen[0]=True
src=src[chosen];F=f0[chosen];N=nn0[chosen]
n=len(src)

def frame(k):
    """Register against non-target catalog stars, then extract 11 by 11 stamps."""
    mjd,sky,xy,im,flux,ns=inp(k)
    mask=(np.hypot(*sky.T)>.25)&(flux>3500)&(ns>.40)
    for _ in range(3):
        tr=np.linalg.lstsq(M(sky[mask]),xy[mask],rcond=None)[0]
        mask&=(np.linalg.norm(M(sky)@tr-xy,axis=1)<.10)
    pos=M(src)@tr
    a,b=pos.T
    dx,dy=np.meshgrid(np.arange(-5,6),np.arange(-5,6))
    ix=np.rint(a[:,None]).astype(int)+dx.ravel()
    iy=np.rint(b[:,None]).astype(int)+dy.ravel()
    valid=(ix>=0)&(ix<im.shape[1])&(iy>=0)&(iy<im.shape[0])
    z=np.full(ix.shape,np.nan);z[valid]=im[iy[valid],ix[valid]]
    x=ix-a[:,None];y=iy-b[:,None]
    return (x,y,z),tr,mjd,pos
vs,tr,t,positions=zip(*[frame(k) for k in tags])
X,Y,Z=np.moveaxis(np.array(vs),1,0)
tr=np.array(tr);positions=np.array(positions);t=np.array(t)
R=np.hypot(X,Y)

def cardinal(u):
    a=np.maximum(2-abs(u),0)**3-4*np.maximum(1-abs(u),0)**3
    return a/6
# cubic tensor interpolant, no assumption of circular symmetry

def basis(x,y,step=.45,w=9):
    b=np.arange(-w,w+1);gx=cardinal(x[:,None]/step-b);gy=cardinal(y[:,None]/step-b)
    return (gx[:,:,None]*gy[:,None,:]).reshape(len(x),-1)

def learn(fr,sel,robust=True):
    """Alternate between a noncircular PSF and one amplitude + sky plane per stamp."""
    x,y,z=[v[fr][:,sel].reshape(-1,X.shape[-1]) for v in (X,Y,Z)];r=np.hypot(x,y)
    used=(np.sum((r<3)&np.isfinite(z),axis=1)>23)&(np.sum((r<1.5)&(~np.isfinite(z)),axis=1)==0)
    x,y,z,r=[v[used] for v in (x,y,z,r)]
    sky=np.nanmedian(np.where((r>3.5)&(r<4.7),z,np.nan),axis=1)
    amp=np.nansum(np.where(r<2.8,z-sky[:,None],np.nan),axis=1)
    # Avoid catastrophic normalization of crowded PSF training stamps with a nearly zero reference integral.
    # The floor and weight use only the images of the comparison stars.
    if robust:
        limit=.4*np.nanmedian(amp)
        use=(amp>=limit);x,y,z,r,sky,amp=[v[use] for v in (x,y,z,r,sky,amp)]
    ok=(r<3.65)&np.isfinite(z)
    index=np.nonzero(ok)[0]
    B=basis(x[ok],y[ok]);S=np.stack([np.ones_like(z),x,y],axis=2)
    tilt=np.c_[sky,sky*0,sky*0];WT=1
    good=np.where(ok,z,0)
    for loop in range(4):
        f=((z-(S*tilt[:,None,:]).sum(2))/amp[:,None])[ok]
        T=B.T*WT
        b=np.linalg.solve(T@B+np.eye(B.shape[1])*.04,T@f)
        psf=np.zeros_like(z);psf[ok]=B@b
        d=np.concatenate((psf[:,:,None],S),axis=2)
        v=(f-B@b)
        WT=1/np.sqrt(1+(v/.003)**2)
        wt=np.zeros_like(z);wt[ok]=WT
        T=d.transpose(0,2,1)*wt[:,None,:]
        q=np.linalg.solve(T@d,(T@good[:,:,None]))[:,:,0]
        amp=q[:,0];tilt=q[:,1:]
        if robust:amp=np.maximum(limit,amp)
    return b

def getflux(x,y,z,b,radius,tilt=True):
    use=np.isfinite(z)&(np.hypot(x,y)<radius)
    if sum(use)<9 or np.any(~np.isfinite(z)&(np.hypot(x,y)<1.5)):return np.nan
    x=x[use];y=y[use];z=z[use]
    m=np.c_[basis(x,y)@b,np.ones_like(x),x,y]
    if not tilt:m=m[:,:2]
    return np.linalg.lstsq(m,z,rcond=None)[0][0]

def center(x,y,z,b,r=3):
    """Independent centroid diagnostic only. All recorded amplitudes are forced."""
    use=np.isfinite(z)&(np.hypot(x,y)<r)
    x,y,z=x[use],y[use],z[use]
    def loss(a):
        m=np.c_[basis(x-a[0],y-a[1])@b,np.ones_like(x),x,y]
        c=np.linalg.lstsq(m,z,rcond=None)[0]
        return m@c-z
    return least_squares(loss,[0.,0.],bounds=(-.6,.6),loss='soft_l1',f_scale=.5).x

def compare(g,meth,sel,b,r,tilt,show=False):
    """Held-out star calibration and, for the nominal fit only, blend tests."""
    cut=np.arange(g*8,(g+1)*8)
    raw=np.array([[getflux(X[i,j],Y[i,j],Z[i,j],b,r,tilt) for j in range(n)] for i in cut])
    keep=np.all((raw>0)&np.isfinite(raw),axis=0)&~sel
    assert keep[0]
    keep[0]=False
    fref=raw[4 if g else 0]
    scale=np.nanmedian(raw[:,keep]/fref[keep],axis=1)
    series=raw/scale[:,None]
    rr,ff=(series[:4],series[4:]) if not g else (series[4:],series[:4])
    loss=1.-np.median(ff,axis=0)/np.median(rr,axis=0)
    ratios=1.-ff/rr

    if show:
        for ii,i in enumerate(cut):
            for j in np.flatnonzero(keep | (np.arange(n)==0)):
                shift=center(X[i,j],Y[i,j],Z[i,j],b,r)
                sky=shift@np.linalg.inv(tr[i,1:3])*1000
                fitted.append([tags[i],j,*src[j],F[j],raw[ii,j],*shift,*sky])
        # Add the missing amplitude to each actual dim stamp at fixed trial distances
        # from its fitted dim location, at eight angles on the detector.
        refidx,dimidx=(cut[:4],cut[4:]) if g==0 else (cut[4:],cut[:4])
        for i,j in zip(refidx,dimidx):
            x,y,z=X[j,0],Y[j,0],Z[j,0]
            p=center(x,y,z,b)
            missing=(series[i-cut[0],0]-series[j-cut[0],0])*scale[j-cut[0]]
            for k in (0.,.10,.30,.60):
                for angle in np.arange(8)*np.pi/4:
                    offset=p+k*np.array([np.cos(angle),np.sin(angle)])
                    synthetic=z+missing*(basis(x-offset[0],y-offset[1])@b)
                    shift=np.linalg.norm(center(x,y,synthetic,b)-p)
                    injections.append([tags[j],k,int(round(np.rad2deg(angle))),shift])
    return [g,meth,r,int(tilt),sel.sum(),keep.sum(),max(loss[keep]),loss[0],min(ratios[:,0]),max(ratios[:,0])]

fitted=[];injections=[];out=[]
if __name__=='__main__':
    print('Field sources including target',n)
    print('nominal sky position and nearest references arcsec',src[:4])
    for name,choose in [('untrimmed-even',(np.arange(n)%2==0)),('untrimmed-bright',(F>7000)&(N>.65)),('bright',(F>7000)&(N>.65)),('even',np.arange(n)%2==0),('odd',np.arange(n)%2==1)]:
        choose[0]=False
        for g in range(2):
            b=learn(slice(8*g,8*g+8),choose,not name.startswith('untrimmed-'))
            for r,tilt in ([(3.,True)] if name.startswith('untrimmed-') else [(3.,True),(2.3,True),(3.5,True),(3.,False)]):
                out.append(compare(g,name,choose,b,r,tilt,name=='bright' and r==3 and tilt))

    dest.mkdir(parents=True)
    for fn,table,cols in [
            ('amplitudes',fitted,'tag star east_arcsec north_arcsec first_flux_nJy amplitude dx_px dy_px east_mas north_mas'),
            ('sensitivity',out,'group training radius plane train_n control_n largest_control_loss loss min_pair max_pair'),
            ('injections',injections,'tag injected_px degrees response_px')]:
        pd.DataFrame(table,columns=cols.split()).to_csv(dest/(fn+'.csv'),index=False)
    print('Run python replay.py',dest)
