import csv,sys,os,time,warnings,numpy as np
from concurrent.futures import ProcessPoolExecutor
warnings.filterwarnings('ignore')
S=(62,89)
def one(a):
    tic,ra,dec,s=a; f=f'lc/{tic}_{s}.npz'
    if os.path.exists(f): return 'have'
    from astroquery.mast import Tesscut; from astropy.coordinates import SkyCoord
    for k in range(3):
        try:
            h=Tesscut.get_cutouts(coordinates=SkyCoord(ra,dec,unit='deg'),size=9,sector=s)[0];d=h[1].data
            F=np.asarray(d['FLUX'],'f4');t=np.asarray(d['TIME'],'f8');q=np.asarray(d['QUALITY'])
            ok=(q==0)&np.isfinite(t)&np.isfinite(F).all((1,2));np.savez_compressed(f,t=t[ok],F=F[ok]);return 'ok'
        except Exception as e: err=repr(e)[:90];time.sleep(3)
    return err
if __name__=='__main__':
    os.makedirs('lc',exist_ok=True)
    J=[(r['tic'],float(r['ra']),float(r['dec']),s) for r in csv.DictReader(open('stars.csv')) if r['blend']=='0' for s in S]
    if len(sys.argv)>1: J=J[:int(sys.argv[1])]
    import collections; c=collections.Counter(); t0=time.time()
    with ProcessPoolExecutor(6) as p:
        for i,x in enumerate(p.map(one,J)):
            c[x]+=1
            if i%20==0: print(i,len(J),dict(c),round(time.time()-t0),flush=True)
    print('DONE',dict(c),flush=True)
