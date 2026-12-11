"""Per-transit RVs of a star from Gaia DR4 epoch RVS spectra (datalink EPOCH_SPECTRUM_RVS + EPOCH_ASTROMETRY for times).
Cross-correlates each epoch spectrum with an iterated rest-frame median template. Output: days since J2010.0 (TCB), RV (km/s,
arbitrary zero point, positive = redshift). Usage: python rvreflex_xc.py <dir with e_EPOCH_ASTROMETRY and ex/*.csv> [test]
Validated on BD-17 5510 A: K1 of the 6.67 d SB1 = 37.4 km/s vs Gaia 37.1; synthetic +20 km/s shift recovered as 19.97."""
import glob,csv,sys,numpy as np
d=sys.argv[1]; c=299792.458
ast={}
for r in csv.DictReader(l for l in open(d+'/e_EPOCH_ASTROMETRY') if not l.startswith('#')):
    ast[int(r['transit_id'])]=int(r['obs_time_tcb'].strip('()"').split(',')[0])/1e9/86400
S=[]
for f in sorted(glob.glob(d+'/ex/*.csv')):
    rows=[l.split(',') for l in open(f) if l[0].isdigit()]
    w=np.array([float(r[3]) for r in rows]); fl=np.array([float(r[4] or 'nan') for r in rows])
    S.append((ast[int(rows[0][2])],w,fl))
S.sort(key=lambda s:s[0])
lw=np.log(S[0][1]); grid=np.linspace(lw[10],lw[-10],6000); dl=grid[1]-grid[0]
def ip(x,w,f):
    m=np.isfinite(f); return np.interp(x,np.log(w[m]),f[m])
def vel(g,tm):
    a=1-g; b=1-tm; a=a-a.mean(); b=b-b.mean()
    lags=np.arange(-80,81); cc=np.array([np.sum(a*np.roll(b,k)) for k in lags])
    i=np.argmax(cc); y0,y1,y2=cc[i-1:i+2]; p=0.5*(y0-y2)/(y0-2*y1+y2)
    return (lags[i]+p)*dl*c        # positive = redshift
F=[ip(grid,w,f) for _,w,f in S]
tm=np.median(F,0); v=np.array([vel(g,tm) for g in F])
for it in range(4):
    al=[ip(grid+vi/c,np.exp(grid),g) for g,vi in zip(F,v)]   # g evaluated at lambda*(1+v/c) -> rest frame
    tm=np.median(al,0); v=np.array([vel(g,tm) for g in F])
if len(sys.argv)>2:  # synthetic test: redshift template by +20 km/s
    syn=ip(grid-20/c,np.exp(grid),tm); print("synthetic +20 ->",round(vel(syn,tm),2)); sys.exit()
for (t,*_),vi in zip(S,v): print(f"{t:.4f} {vi:.3f}")
