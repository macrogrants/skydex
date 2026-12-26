"""Place of the nearest pair on six Palomar plates (Digitized Sky Survey, STScI). The plates do not split it; one star shape is fitted to it and to its Gaia neighbours at the same time.
Images: https://archive.stsci.edu/cgi-bin/dss_search?v=VERSION&r=296.6165&d=27.138&e=J2000&h=5&w=5&f=fits for the six versions below, saved as dss_VERSION.fits in the folder named on the command line.
plate_stars.csv: Gaia DR4 stars around it (place at 2017.5, motion, G). Run: uv run --with numpy,scipy,astropy python measure_plates.py FOLDER     (a minute)"""
import sys,csv,math,warnings,numpy as np; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; from scipy.optimize import least_squares
A=(296.6164883,27.1380491,112.66,199.32,17.47); B=(296.6165487,27.1380554,113.28,177.68,17.69)   # the two stars, Gaia DR4
def place(t):   # light centre of both stars at year t
    a,b=10**(-.4*A[4]),10**(-.4*B[4]); o=[(r+mr*(t-2017.5)/3.6e6/math.cos(math.radians(d)),d+md*(t-2017.5)/3.6e6) for r,d,mr,md,_ in(A,B)]; return [(a*o[0][k]+b*o[1][k])/(a+b) for k in(0,1)]
g=np.array([[float(r[k]) for k in('ra','dec','pmra','pmdec','g')] for r in csv.DictReader(open('plate_stars.csv'))])
for v in('poss1_red','poss1_blue','quickv','poss2ukstu_blue','poss2ukstu_ir','poss2ukstu_red'):
    h=fits.open(f'{sys.argv[1]}/dss_{v}.fits')[0]; w=WCS(h.header); d=h.data.astype(float); t=Time(h.header['DATE-OBS'][:10]).jyear; px=float(np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))*3600)
    X,Y=w.all_world2pix(g[:,0]+g[:,2]*(t-2017.5)/3.6e6/np.cos(np.radians(g[:,1])),g[:,1]+g[:,3]*(t-2017.5)/3.6e6,0); tx,ty=w.all_world2pix(*place(t),0); old=np.array(w.all_world2pix(*place(2017.5),0))
    R=22/px; yy,xx=np.mgrid[:d.shape[0],:d.shape[1]]; box=(abs(xx-tx)<R)&(abs(yy-ty)<R); u=np.hypot(X-tx,Y-ty)<R*1.35; X,Y,D,bx,by=X[u],Y[u],d[box],xx[box],yy[box]
    def model(p,full=False):
        dx,dy,sx,sy,th,bet,_,ox,oy=p; c,s=np.cos(th),np.sin(th)
        def star(x,y): a=((bx-x)*c+(by-y)*s)/sx; b=((by-y)*c-(bx-x)*s)/sy; return (1+a*a+b*b)**-bet
        M=np.array([star(a+dx,b+dy) for a,b in zip(X,Y)]+[star(tx+dx+ox,ty+dy+oy),np.ones(len(bx))]).T; amp=np.linalg.lstsq(M,D,rcond=None)[0]; return D-M@amp
    best=None
    for o in((0,0),(1.5/px,-1.5/px)):
        f=least_squares(model,[0,0,2.2/px,2.2/px,0,2.5,0,*o],max_nfev=60,loss='soft_l1',f_scale=np.std(D)*.2,bounds=([-3,-3,.5,.5,-4,1.1,-1,-9/px,-9/px],[3,3,9,9,4,12,1,9/px,9/px]))
        if best is None or f.cost<best.cost: best=f
    e=np.sqrt(np.diag(np.linalg.pinv(best.jac.T@best.jac)*2*best.cost/(len(D)-9)))[-2:]*px; r,q=w.all_pix2world(tx+best.x[-2],ty+best.x[-1],0); p=place(t); c=math.cos(math.radians(q))
    print(f"{v:16s}{t:.2f}  RA {float(r):.6f} Dec {float(q):.6f}  from Gaia's prediction ({(float(r)-p[0])*c*3600:+.2f}, {(float(q)-p[1])*3600:+.2f}) arcsec, fit error {e[0]:.2f}, {e[1]:.2f}; scatter of the fit {model(best.x).std():.0f}, with the star put at its 2017.5 place {model(np.r_[best.x[:7],old-[tx,ty]]).std():.0f}; that place is {math.hypot(*(old-[tx,ty]))*px:.1f} arcsec away")
