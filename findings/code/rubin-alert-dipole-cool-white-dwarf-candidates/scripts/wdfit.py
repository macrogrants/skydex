import pandas as pd, numpy as np, io, warnings
warnings.filterwarnings('ignore')
import os
W=os.environ.get('WD_WORK','work')  # working directory: candidates-v3.csv, raw/, models/ and outputs
cols="Teff logg Mbol BC U B V R I J2 H2 Ks2 Y J H K W1 W2 W3 W4 S36 S45 S58 S80 su sg sr si sz pg pr pi pz py G2 G2BP G2RP G3 G3BP G3RP FUV NUV mu mv mg mr mi mz Age".split()
def load(mass):
    tx=open(f'{W}/models/Table_Mass_{mass}').read().split('\n')
    out={}; cur=None; buf=[]
    for l in tx:
        if 'grid' in l:
            if cur: out[cur]=pd.read_csv(io.StringIO('\n'.join(buf)),sep=r'\s+',names=cols)
            cur='H' if 'hydrogen' in l else 'He'; buf=[]
        elif l.strip().startswith('Teff') or not l.strip(): continue
        else: buf.append(l)
    out[cur]=pd.read_csv(io.StringIO('\n'.join(buf)),sep=r'\s+',names=cols)
    return out
MOD={m:load(m) for m in ['0.50','0.60','0.80','1.00']}
def interp(mod,T):
    lt=np.log10(mod.Teff.values); o=np.argsort(lt)
    return {c:np.interp(np.log10(T),lt[o],mod[c].values[o]) for c in cols[2:]}
p=pd.read_csv(W+'/phot.csv').set_index('id'); o=pd.read_csv(W+'/tracks_summary.csv').set_index('id')
Tg=np.arange(3000,9001,25.)
def data(k):
    r=p.loc[k]; d=[]
    def add(col,mcol,floor,ecol=None,ncol=None,nmin=1):
        if col in r and pd.notna(r[col]):
            if ncol and (pd.isna(r.get(ncol)) or r[ncol]<nmin): return
            e=floor
            if ecol and pd.notna(r.get(ecol)): e=np.hypot(floor,r[ecol])
            if ncol and pd.notna(r.get(ncol)) : e=np.hypot(e,0.10/np.sqrt(r[ncol]))
            d.append((col,mcol,r[col],e))
    for b in 'griz': add('N_'+b,'p'+b,0.05,ncol='Nn_'+b)
    for b in 'griz': add('R_'+b,'p'+b,0.05,ncol='Rn_'+b)
    for b in 'griz': add('S_'+b,'s'+b,0.03,ecol='Se_'+b)
    if pd.notna(r.get('S_u')) and r['Se_u']<0.5: add('S_u','su',0.05,ecol='Se_u')
    for b in 'griz': add('P_'+b,'p'+b,0.06,ncol='Pn_'+b,nmin=5)
    return d
res=[]
for k in p.index:
    d=data(k); pm=o.loc[k,'j_pm']/1000
    row=dict(id=k,nb=len(d))
    for comp in ['H','He']:
        for mass in MOD:
            mod=MOD[mass][comp]; best=None
            for T in Tg:
                if T<mod.Teff.min() or T>mod.Teff.max(): continue
                m=interp(mod,T)
                dm=np.array([x[2]-m[x[1]] for x in d]); w=np.array([1/x[3]**2 for x in d])
                mu=np.sum(w*dm)/np.sum(w); chi=np.sum(w*(dm-mu)**2)
                if best is None or chi<best[0]: best=(chi,T,mu,m)
            chi,T,mu,m=best; dist=10**(mu/5+1)
            row[f'{comp}{mass}_T']=T; row[f'{comp}{mass}_d']=dist; row[f'{comp}{mass}_chi']=chi; row[f'{comp}{mass}_vt']=4.74*pm*dist
            if mass=='0.60':
                row[f'{comp}_Mr']=m['pr']; row[f'{comp}_JH_MKO']=m['J']-m['H']; row[f'{comp}_YJ']=m['Y']-m['J']; row[f'{comp}_J']=m['J']+mu; row[f'{comp}_H']=m['H']+mu;row[f'{comp}_Y']=m['Y']+mu; row[f'{comp}_W1']=m['W1']+mu; row[f'{comp}_G3']=m['G3']+mu; row[f'{comp}_age']=m['Age']/1e9
                # Teff 1-sigma range (delta chi2=1, scaled)
                chis=[]; 
                for T2 in Tg:
                    if T2<mod.Teff.min(): chis.append(np.inf); continue
                    m2=interp(mod,T2); dm=np.array([x[2]-m2[x[1]] for x in d]); w=np.array([1/x[3]**2 for x in d]); mu2=np.sum(w*dm)/np.sum(w); chis.append(np.sum(w*(dm-mu2)**2))
                chis=np.array(chis); sc=max(1,chi/max(len(d)-2,1)); ok=Tg[chis<chi+sc*1.0]
                row[f'{comp}_Tlo']=ok.min(); row[f'{comp}_Thi']=ok.max()
    res.append(row)
R=pd.DataFrame(res).set_index('id'); R.to_csv(W+'/wdfit.csv')
pd.set_option('display.width',300); pd.set_option('display.max_columns',80)
print(R[['nb','H0.60_T','H_Tlo','H_Thi','H0.60_chi','He0.60_T','He_Tlo','He_Thi','He0.60_chi','H_Mr','He_Mr','H0.50_d','H0.60_d','H0.80_d','H1.00_d','He0.50_d','He0.60_d','He0.80_d','H0.60_vt','He0.60_vt','H0.50_vt','He0.80_vt','H_age','He_age']].round(1).to_string())
print(R[['H_J','H_H','H_Y','H_JH_MKO','He_JH_MKO','H_W1','He_W1','H_G3','He_G3']].round(2).to_string())
