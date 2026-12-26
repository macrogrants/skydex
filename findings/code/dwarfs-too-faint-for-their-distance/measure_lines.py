"""Measures the CN, sodium and iron lines of every star in its LAMOST spectrum, as in faint_stars.csv and comparison_stars.csv,
and makes the ratio spectrum of the figure. Needs the spectra (about 58 KB each), saved as FOLDER/<lamost_obsid>.fits.gz from
http://www.lamost.org/dr10/v2.0/spectrum/fits/<lamost_obsid>  (one at a time, a few seconds apart).
uv run --with numpy,scipy,astropy python measure_lines.py FOLDER"""
import csv,os,sys,numpy as np
from astropy.io import fits; from scipy.ndimage import median_filter,gaussian_filter1d
D=sys.argv[1]; T=lambda n:list(csv.DictReader(open(n)))
# line window, blue and red comparison windows (angstroms in air, at rest)
W={'cn':((4142,4177),(4080,4118),(4244,4284)),'na':((5877,5909),(5860,5876),(5922,5948))}
def spectrum(o):
    with fits.open(f'{D}/{o}.fits.gz') as h: d=h[1].data; w=np.ravel(d['WAVELENGTH']).astype(float); f=np.ravel(d['FLUX']).astype(float); z=h[0].header.get('Z',0)
    z=0 if abs(z)>.01 else z; s=(1e4/w)**2; return w/(1+0.0000834254+0.02406147/(130-s)+0.00015998/(38.9-s))/(1+z),f
def width(w,f,line,blue,red):   # width of the absorption in angstroms, against a straight line through the two comparison windows
    m=lambda q:(w>q[0])&(w<q[1]); b,r=np.nanmean(f[m(blue)]),np.nanmean(f[m(red)]); x0,x1=np.mean(blue),np.mean(red); k=m(line); return np.trapezoid(1-f[k]/(b+(r-b)*(w[k]-x0)/(x1-x0)),w[k])
def terms(t,f): u=(t-5000)/500; return np.column_stack([np.ones(len(t)),u,u**2,u**3,f,f*u])
ref=T('reference_stars.csv'); stars=T('faint_stars.csv')+T('comparison_stars.csv'); col=lambda L,k:np.array([float(r[k] or 'nan') for r in L])
for k,win in W.items():
    y=np.array([width(*spectrum(r['lamost_obsid']),*win) for r in ref]); X=terms(col(ref,'teff'),col(ref,'feh')); ok=np.isfinite(y)
    for _ in range(4): p=np.linalg.lstsq(X[ok],y[ok],rcond=None)[0]; r=y-X@p; s=1.4826*np.median(abs(r[ok])); ok=np.isfinite(y)&(abs(r)<3.5*s)
    have=[r for r in stars if os.path.exists(f"{D}/{r['lamost_obsid']}.fits.gz")]; v=(np.array([width(*spectrum(r['lamost_obsid']),*win) for r in have])-terms(col(have,'teff'),col(have,'feh'))@p)/s
    print(f'{k}: ordinary scatter {s:.2f} angstroms; {len(have)} of {len(stars)} stars measured; largest difference from the tables {abs(v-col(have,k)).max():.3f}')
# iron content from four iron lines, minus the pipeline's: a pipeline misled by strong CN and sodium would show up as a negative number
IRON=((5246,5286),(5233,5248),(5286,5318)),((5312,5352),(5304,5317),(5353,5363)),((5387.5,5415),(5376.3,5387.5),(5415,5425)),((6489,6500),(6470,6485),(6504,6515))
def total(o): q=spectrum(o); return sum(width(*q,*win) for win in IRON)
def iron_terms(t,f): return np.column_stack([terms(t,f),f**2])
comp=T('comparison_stars.csv')
if all(os.path.exists(f"{D}/{r['lamost_obsid']}.fits.gz") for r in ref+stars):
    y,v=np.array([total(r['lamost_obsid']) for r in ref+comp]),np.array([total(r['lamost_obsid']) for r in stars]); X=iron_terms(col(ref+comp,'teff'),col(ref+comp,'feh')); ok=np.isfinite(y)
    for _ in range(5): p=np.linalg.lstsq(X[ok],y[ok],rcond=None)[0]; r=y-X@p; s=1.4826*np.median(abs(r[ok])); ok=np.isfinite(y)&(abs(r)<3.5*s)
    t,f=col(stars,'teff'),col(stars,'feh'); d=(v-iron_terms(t,f)@p)/(p[4]+p[5]*(t-5000)/500+2*p[6]*f); print(f'iron: ordinary scatter {s:.2f} angstroms; largest difference from the tables {np.nanmax(abs(d-col(stars,"iron_lines"))):.3f} dex')
# ratio: the CN and sodium stars that have two twins in the tables, over the mean of their twins; control: twin over twin
g=np.exp(np.arange(np.log(3800),np.log(8950),2.3e-4)); tw={}
for r in T('comparison_stars.csv'):
    if r['twin_of']!='0': tw.setdefault(r['twin_of'],[]).append(r['lamost_obsid'])
def level(o): y=np.interp(g,*spectrum(o)); y[y<=0]=np.nan; return y/np.nanmedian(y)
def ratio(a,b): r=a/b; r=np.where(np.isfinite(r),r,1); return r/median_filter(r,901,mode='nearest')
R,Q=[],[]
for r in T('faint_stars.csv'):
    if float(r['cn'])>4 and float(r['na'])>4 and len(tw.get(r['gaia_dr4'],[]))==2: a,b=[level(o) for o in tw[r['gaia_dr4']]]; R.append(ratio(level(r['lamost_obsid']),(a+b)/2)); Q.append(ratio(a,b))
f=lambda A:gaussian_filter1d(np.median(A,0),2.5)[::4]; print('stars in the ratio',len(R))
with open('ratio_spectrum.csv','w') as o:
    o.write('angstrom_air,cn_na_over_twins,twin_over_twin\n'); [o.write(f'{a:.1f},{b:.4f},{c:.4f}\n') for a,b,c in zip(g[::4],f(R),f(Q))]
