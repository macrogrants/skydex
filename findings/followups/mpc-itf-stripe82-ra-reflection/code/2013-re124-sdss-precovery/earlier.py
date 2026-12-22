from cfht import *
from pixels import phot
from register import register
import hashlib
def measure(y):
 results=[];sc={};items=[]
 for n,c,f,year in [(4894,6,50,2004),(5670,6,271,2005),(6484,5,276,2006)]:
  wd=Path('additional' if n==4894 else 'sdss');ref=gaia(year)
  with fits.open(wd/f'asTrans-{n:06d}.fit') as hdr:
   for b in 'rizg':
    fp=wd/stamp_name(n,b,c,f)
    if not fp.exists():
     fp=wd/stamp_name(n,b,c,f+1)
     if not fp.exists():continue
    fi=int(fp.name.split('-')[-1].split('.')[0])
    q=extract(hdr,n,c,b,fi)
    t=q['mjd']
    for k in range(2):
     a,d=predicted(y,[t],'705');x,z=inverse(q,a[0],d[0])
     t=q['mjd']+(z*.0264-27.-(32 if year<2006 else 33))/86400
    print(fp,fi,'x,y',x,z,flush=True)
    if not(12<x<2035 and 12<z<1478):continue
    key=fp.name
    im=fits.getdata(fp)
    rr=pd.Series(dict(run=n,band=b,t=t,x=x,y=z))
    row,S=register(rr,ref,im,q)
    xx,yy=x+row[1],z+row[2]
    score,_=phot(im,xx,yy);sc[key]=score
    results.append([key,n,b,fi,t,a[0],d[0],x,z,*row[:3],score[0],np.sum(score[1:]>=score[0])])
    if n!=4894 and b in 'zg':items.append([key,f'https://das.sdss.org/imaging/{n}/40/corr/{c}/{key}',hashlib.sha256(fp.read_bytes()).hexdigest()])
    print(n,b,row[:3],score[0],np.sum(score[1:]>=score[0]),flush=True)
 pd.DataFrame(results,columns='file run band field t ra dec x y nref dx dy score controls_ge'.split()).to_csv('early.csv',index=False,float_format='%.10f')
 pd.DataFrame(sc).to_csv('earlycontrols.csv',index=False,float_format='%.5f')
 pd.DataFrame(items,columns='file url sha256'.split()).to_csv('extra_sources.csv',index=False)
if __name__=='__main__':measure(np.load('cfstate.npy'))
