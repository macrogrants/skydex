"""Public DESI DR1 spectra of three pairs without a spectral type in SIMBAD, and of one known DA white dwarf as a control. Fetches them from SPARCL (NOIRLab), measures the strength of a few lines
(equivalent width in angstrom, positive = absorption) and writes desi_lines.csv. Each spectrum holds the light of both stars. Run: uv run --python 3.13 --with sparclclient,numpy python desi_lines.py   (a minute)"""
import csv,numpy as np; from sparcl.client import SparclClient
T={39632946205821241:'1478714225920112640',39627732635615829:'5764051414963993856',39627732635615833:'5764051414963993856',39633049859655530:'1343370151335463936',39633419646272006:'1631147528693005184 (control: DA in SIMBAD)'}
L={'h_alpha':(6564.6,25,80),'h_beta':(4862.7,25,80),'mg_b_5177':(5177,20,80),'na_d_5894':(5894,10,50),'ca_ii_8544':(8544,8,40)}   # vacuum wavelength, half width of the line window, half width with the continuum
def width(w,y,iv,c,h,H):
    k=(abs(w-c)<H)&(iv>0); u=k&(abs(w-c)<h); C=k&~u; m=np.polyval(np.polyfit(w[C]-c,y[C],1,w=np.sqrt(iv[C])),w-c); d=np.gradient(w); r=(y-m)/m
    return ((-r[u])*d[u]).sum(),np.hypot(np.sqrt(((d[u]/m[u])**2/iv[u]).sum())*max(1,np.sqrt(((y[C]-m[C])**2*iv[C]).mean())),2*h*r[C].std()/np.sqrt(C.sum()))
c=SparclClient(); f=c.find(outfields=['sparcl_id','targetid','specprimary'],constraints={'targetid':list(T),'data_release':['DESI-DR1']},limit=50)
q=c.retrieve(uuid_list=[x['sparcl_id'] for x in f.records if x['specprimary']],include=['targetid','wavelength','flux','ivar'],dataset_list=['DESI-DR1'])
R=[]; R.append(['star_1','desi_targetid','signal_to_noise_per_angstrom']+[x for l in L for x in(l,l+'_error')])
for x in sorted(q.records,key=lambda x:list(T).index(x['targetid'])):
    w,y,iv=(np.array(x[k],float) for k in('wavelength','flux','ivar')); v=[f'{z:.2f}' for l in L.values() for z in width(w,y,iv,*l)]
    R.append([T[x['targetid']],x['targetid'],f"{np.median(y*np.sqrt(iv))/np.sqrt(.8):.0f}"]+v)
with open('desi_lines.csv','w') as g: csv.writer(g,lineterminator='\n').writerows(R)
for r in R: print(*r,sep=',')
