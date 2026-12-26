"""Weighs and dates the white dwarfs of sample_1.csv again: python weigh.py FOLDER_WITH_Table_Mass_FILES
(from https://www.astro.umontreal.ca/~bergeron/CoolingModels/, AllTables.tar.gz, not attached). Needs numpy.
Two unknowns (mass and cooling age of the white dwarf) from two measurements (size of the light-centre orbit, far-UV brightness);
the white dwarf's own visible light shrinks the orbit of the light centre, so both are solved together."""
import csv,glob,os,sys,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); TAB={}
for f in sorted(glob.glob(os.path.join(sys.argv[1],'Table_Mass_*'))):       # the hydrogen grid comes first in each file; age is the last column
    L=open(f).read().split('\n'); n=int(L[0].split()[0]); h=L[1].split(); a=np.array([[float(x) for x in l.split()] for l in L[2:2+n] if len(l.split())>10]); col=lambda k:a[:,h.index(k)-len(h)]
    q=a[:,-1]>0; o=np.argsort(a[q][:,-1]); TAB[float(f.split('_')[-1])]=(np.log10(a[q][:,-1][o]),np.maximum.accumulate(col('FUV')[q][o])+np.arange(q.sum())*1e-9,col('G3')[q][o])
M=np.array(sorted(TAB))
def at(m,F):                                # log age and absolute G of a white dwarf of mass m with absolute far-UV magnitude F
    m=np.clip(m,M[0],M[-1]); k=int(np.clip(np.searchsorted(M,m)-1,0,len(M)-2)); w=(m-M[k])/(M[k+1]-M[k]); v=[(np.interp(F,TAB[x][1],TAB[x][0]),np.interp(F,TAB[x][1],TAB[x][2])) for x in (M[k],M[k+1])]; return (1-w)*np.array(v[0])+w*np.array(v[1])
def excess(m,host,G,F,gamma):
    f=10**(-.4*(at(m,F)[1]-G)); S=f/(1-f) if f<.95 else np.nan; q=m/host; return q/(1+q)**(2/3)*(1-S*(1+q)/(q*(1+S)))-gamma/host**(1/3)
def weigh(*a):
    x=np.linspace(.2,1.35,60); y=np.array([excess(m,*a) for m in x]); s=np.where(np.isfinite(y[:-1])&np.isfinite(y[1:])&(np.sign(y[:-1])!=np.sign(y[1:])))[0]
    if not len(s): return np.nan,np.nan
    lo,hi=x[s[-1]],x[s[-1]+1]
    for _ in range(40): c=(lo+hi)/2; lo,hi=(c,hi) if np.sign(excess(c,*a))==np.sign(excess(lo,*a)) else (lo,c)
    return lo,10**at(lo,a[2])[0]/1e6
r=[{k:float(v or 'nan') for k,v in x.items() if k!='gaia_dr4'} for x in csv.DictReader(open(os.path.join(D,'sample_1.csv')))]; o=np.array([weigh(x['host_mass'],x['abs_G'],x['abs_FUV'],x['gamma']) for x in r])
m,t=np.array([x['wd_mass'] for x in r]),np.array([x['age_myr'] for x in r]); print(f'{len(r)} stars, solved {np.isfinite(o[:,0]).sum()}; mass difference: median {np.nanmedian(o[:,0]-m):+.3f}, largest {np.nanmax(abs(o[:,0]-m)):.3f} Suns; age ratio: median {np.nanmedian(o[:,1]/t):.3f}, range {np.nanmin(o[:,1]/t):.3f} to {np.nanmax(o[:,1]/t):.3f}')
