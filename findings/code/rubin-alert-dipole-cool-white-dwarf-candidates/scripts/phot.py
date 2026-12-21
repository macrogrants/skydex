import pandas as pd, numpy as np, os, warnings
warnings.filterwarnings('ignore')
import os
W=os.environ.get('WD_WORK','work')  # working directory: candidates-v3.csv, raw/, models/ and outputs
o=pd.read_csv(W+'/tracks_summary.csv'); M=pd.read_csv(W+'/tracks_members.csv')
c=pd.read_csv(W+'/candidates-v3.csv',dtype={'oid':str}).set_index('id')
al=pd.read_csv(W+'/raw/alerce.csv',dtype={'oid':str})
ids={k:c.loc[k,'oid'] for k in c.index}; ids['C']='313756649425731619'; ids['D']='170446339036938459'
bn={1:'g',2:'r',3:'i',4:'z',5:'y',6:'u'}
sd=pd.read_csv(W+'/sdss_all.csv') if os.path.exists(W+'/sdss_all.csv') else None
rows=[]
def wmean(m,e):
    f=10**(-0.4*np.asarray(m)); w=1/np.maximum(np.asarray(e),0.03)**2/f**2  # flux-space weights
    fm=np.sum(w*f)/np.sum(w); return -2.5*np.log10(fm)
for k,oid in ids.items():
    r=dict(id=k)
    a=al[al.oid==oid]
    for b in [1,2,3,4,5]:
        s=a[(a.band==b)&(a.scienceflux>0)]
        if len(s):
            m=-2.5*np.log10(s.scienceflux)+31.4
            r['R_'+bn[b]]=np.median(m); r['Rn_'+bn[b]]=len(s); r['Rsd_'+bn[b]]=1.4826*np.median(abs(m-np.median(m))) if len(s)>2 else np.nan
            t=s[s.templateflux>0]
            if len(t): r['T_'+bn[b]]=np.median(-2.5*np.log10(t.templateflux)+31.4)
    m=M[M.id==k]
    for b in 'grizY':
        s=m[(m.src=='nsc')&(m.band==b)&(m.mag<30)]
        if len(s): r['N_'+b.lower()]=np.median(s.mag); r['Nn_'+b.lower()]=len(s); r['Nsd_'+b.lower()]=1.4826*np.median(abs(s.mag-np.median(s.mag)))
    for b in 'grizy':
        s=m[(m.src=='ps1')&(m.band==b)]
        if len(s):
            f=10**(-0.4*s.mag); r['P_'+b]=-2.5*np.log10(f.mean()); r['Pn_'+b]=len(s)
    if sd is not None:
        s=sd[(sd.id==k)&(sd.sep<0.4)&(sd.psfMag_r>0)]
        if len(s):
            for b in 'ugriz':
                mm=s['psfMag_'+b]; ee=s['psfMagErr_'+b]
                f=10**(-0.4*mm); w=1/(f*np.maximum(ee,0.03))**2
                r['S_'+b]=-2.5*np.log10(np.sum(w*f)/np.sum(w)); r['Se_'+b]=np.sqrt(1/np.sum(w))/ (np.sum(w*f)/np.sum(w))*1.086
            r['Sn']=len(s)
    rows.append(r)
p=pd.DataFrame(rows).set_index('id'); p.to_csv(W+'/phot.csv')
pd.set_option('display.width',300); pd.set_option('display.max_columns',80)
def show(pre,bands):
    cols=[pre+'_'+b for b in bands if pre+'_'+b in p.columns]
    return p[cols].round(2)
print('candidate table'); print(c[['g','r','i','z']].round(2).T.to_string())
print('Rubin science'); print(show('R','grizy').T.to_string()); print(show('Rn','grizy').T.to_string())
print('Rubin template'); print(show('T','grizy').T.to_string())
print('NSC meas'); print(show('N','grizy').T.to_string()); print(show('Nn','grizy').T.to_string())
print('PS1 det'); print(show('P','grizy').T.to_string()); print(show('Pn','grizy').T.to_string())
print('SDSS'); print(show('S','ugriz').T.to_string()); print(show('Se','ugriz').T.to_string())
