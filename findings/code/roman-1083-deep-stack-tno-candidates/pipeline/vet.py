#!/usr/bin/env python
"""Stage 5: apply identical consistency vetting to real and control peaks; threshold from vetted controls;
fake completeness after vetting; cluster duplicates; known-object match; final candidate list.
Vetting (a real constant-brightness mover spreads S/N over the whole 13.8 h):
  min(S/N first half, second half) >= max(2.5, 0.35*S/N) ; >=2 of 3 filter blocks S/N>=2 ;
  no single frame > 40% of total S/N ; filter-flux chi2/dof < 4 (20% colour systematics allowed).
usage: vet.py wfi05"""
import sys
from common import *
det=sys.argv[1]; W=wdir(det); F,tm=frames(det); n=len(F); t=F.t_h.values; filt=F['filter'].values
G=json.load(open(W+'/geom.json')); J=np.array(G['J']); curv=np.load(W+'/curv.npy')
A=np.load(W+'/A.npy',mmap_mode='r'); B=np.load(W+'/B.npy',mmap_mode='r')
FK=pd.read_csv(W+'/fakes_recovery.csv') if os.path.exists(W+'/fakes_recovery.csv') else pd.read_csv(W+'/fakes.csv')
def stats(x,y,vx,vy,tt=t,cc=curv):
    a=np.zeros(n); b=np.zeros(n)
    for i in range(n):
        o=np.rint(J@(np.array([vx,vy])*tt[i]+cc[i])).astype(int); xi=int(x)+o[0]; yi=int(y)+o[1]
        if 0<=xi<NB and 0<=yi<NB: a[i]=A[i,yi,xi]; b[i]=B[i,yi,xi]
    def s(m): return float(a[m].sum()/np.sqrt(max(b[m].sum(),1e-30)))
    tot=s(np.ones(n,bool))
    fl=[];er=[];sn={}
    for f in ['F146','F106','F158']:
        m=filt==f; sn[f]=s(m)
        if b[m].sum()>0: fl.append(a[m].sum()/b[m].sum()); er.append(1/np.sqrt(b[m].sum()))
    fl=np.array(fl); er=np.array(er); w=1/er**2; mu=(fl*w).sum()/w.sum()
    chi=float((((fl-mu)**2)/(er**2+(0.2*mu)**2)).sum()/max(len(fl)-1,1))
    h1=s(t<0); h2=s(t>=0)
    mfc=float(np.max(a/np.sqrt(max(b.sum(),1e-30))))
    return dict(snr_all=tot,snr_h1=h1,snr_h2=h2,snr_F146=sn['F146'],snr_F106=sn['F106'],snr_F158=sn['F158'],chi2_filt=chi,max_frame_frac=mfc/max(tot,1e-9))
def vet(d):
    return (np.minimum(d.snr_h1,d.snr_h2)>=np.maximum(2.5,0.35*d.snr_all)) & ((d[['snr_F146','snr_F106','snr_F158']]>=2).sum(1)>=2) & (d.max_frame_frac<0.4) & (d.chi2_filt<4)
out={}
res={}
for mode in ['real','shuffle','reverse']:
    p=W+f'/{mode}_peaks.csv'
    if not os.path.exists(p): continue
    P=pd.read_csv(p); P=P[P.snr>=5.5].reset_index(drop=True)
    tt,cc=t,curv
    if mode=='shuffle':
        pp=np.random.default_rng(7).permutation(n); tt=t[pp]; cc=curv[pp]
    S=pd.DataFrame([stats(r.x,r.y,r.vx,r.vy,tt,cc) for r in P.itertuples()])
    if mode=='shuffle':  # halves/filters are defined on the permuted time axis for the control
        pass
    P=pd.concat([P,S],axis=1); P['vet']=vet(P) if len(P) else []
    P.to_csv(W+f'/{mode}_peaks_vetted.csv',index=False); res[mode]=P
    out[mode]=dict(n_peaks_ge5p5=int(len(P)),n_vetted=int(P.vet.sum()),max_vetted=float(P.snr[P.vet].max()) if P.vet.any() else None,
                   n_vetted_ge=[(l,int((P.snr[P.vet]>=l).sum())) for l in [5.5,6,6.5,7,7.5,8,9,10]])
cm=[out[m]['max_vetted'] or 5.5 for m in ['shuffle','reverse'] if m in out]
thr=max(cm)+0.5; out['threshold']=thr
R=res['real']
d=np.hypot(R.x.values[:,None]-FK.x.values[None],R.y.values[:,None]-FK.y.values[None]); dv=np.hypot(R.vx.values[:,None]-FK.vx.values[None],R.vy.values[:,None]-FK.vy.values[None])
R['fake']=(d<4).any(1)
rec=((d<=2.5)&(dv<=0.12)&(R.vet.values[:,None])&(R.snr.values[:,None]>=thr)).any(0)
FK['rec_vetted']=rec
g=FK.groupby('mag').agg(stack_completeness_vetted=('rec_vetted','mean'),stack_raw=('rec','mean') if 'rec' in FK else ('rec_vetted','mean'),single_frame_det_frac=('single_frac','mean') if 'single_frac' in FK else ('rec_vetted','mean')).reset_index()
out['fake_table']=g.to_dict('records')
x=g.mag.values; y=g.stack_completeness_vetted.values
m50=None
for k in range(len(x)-1):
    if y[k]>=0.5>y[k+1]: m50=float(x[k]+(y[k]-0.5)/(y[k]-y[k+1])*(x[k+1]-x[k]))
out['m50_stack_vetted']=m50
C=R[(R.snr>=thr)&R.vet&~R.fake].sort_values('snr',ascending=False).reset_index(drop=True)
# cluster duplicates: same object at nearby position (any rate) -> keep strongest
keep=[]
for i,r in C.iterrows():
    if all(np.hypot(r.x-C.x[j],r.y-C.y[j])>8 for j in keep): keep.append(i)
C=C.loc[keep].reset_index(drop=True)
w=load_wcs(det,F.iloc[(F.t_h.abs()).idxmin()].file)
C['ra'],C['dec']=w.pixel_to_world_values(2*C.x.values+0.5,2*C.y.values+0.5)
KN=pd.read_csv(W+'/known_on_chip.csv')
def kmatch(r):
    dd=np.hypot(KN.x-r.x,KN.y-r.y); j=dd.idxmin()
    return f"{KN.src[j]}:{KN.name[j]} ({dd[j]*0.22:.1f}\")" if dd[j]<12 else ''
C['known']=[kmatch(r) for r in C.itertuples()]
# sky-based match against ALL Orbit Lab objects (any chip) and all Pinho tracks, propagated to tm
O=pd.read_csv('/workspace/roman-s3/products/objects_all.csv'); Pn=pd.read_parquet('/workspace/roman-s3/ref/pinho_hf/data.parquet')
EXT=[]
try:
    from astropy.time import Time
    L=pd.read_csv('/workspace/roman-verify/ref/lbillings_catalog.csv')
    for r in L.itertuples():
        t1=Time(r.utc_first).mjd; t2=Time(r.utc_last).mjd
        if t2-t1<1e-3: continue
        vra=(r.ra_last-r.ra_first)*np.cos(np.radians(r.dec_first))*3600/((t2-t1)*24); vde=(r.dec_last-r.dec_first)*3600/((t2-t1)*24)
        EXT.append(('lbillings:'+r.oid,r.ra_first,r.dec_first,t1,vra,vde))
    for f in glob.glob('/workspace/roman-verify/ref/PBR*_ades.psv'):
        rows=[l for l in open(f) if not l.startswith(('!','#'))]
        hdr=[h.strip() for h in rows[0].split('|')]; D2=pd.DataFrame([[x.strip() for x in l.split('|')] for l in rows[1:]],columns=hdr)
        tt=Time([x.rstrip('Z') for x in D2.obsTime]).mjd; ra_=D2.ra.astype(float).values; de_=D2.dec.astype(float).values
        vra=np.polyfit(tt*24,ra_,1)[0]*np.cos(np.radians(de_[0]))*3600; vde=np.polyfit(tt*24,de_,1)[0]*3600
        EXT.append(('Barbaste:'+os.path.basename(f)[:6],ra_[0],de_[0],tt[0],vra,vde))
except Exception as ex: print('ext lists failed',ex)
def skym(ra,dec):
    best=('',1e9)
    for nm,r0,d0,t0,vra,vde in list(zip(O.obj_id,O.ra_ref,O.dec_ref,O.mjd_utc_ref,O.rate_ra_cosdec_ashr,O.rate_dec_ashr))+list(zip(Pn.roman_obj_id,Pn.ra_mid,Pn.dec_mid,Pn.mjd_mid,Pn.vx_ashr,Pn.vy_ashr))+EXT:
        dt=(tm-t0)*24; rp=r0+vra*dt/3600/np.cos(np.radians(d0)); dp=d0+vde*dt/3600
        sep=np.hypot((ra-rp)*np.cos(np.radians(dec)),dec-dp)*3600
        if sep<best[1]: best=(nm,sep)
    return f"{best[0]} ({best[1]:.1f}\")" if best[1]<4 else ''
C['known_sky']=[skym(a,b) for a,b in zip(C.ra,C.dec)]
C['edge']=(C.x<60)|(C.y<60)|(C.x>NB-60)|(C.y>NB-60)
sim=np.load(f'{ROOT}/sim_i60.npy')
def drange(vx,vy):
    m=np.hypot(sim[:,0]-vx,sim[:,1]-vy)<0.035
    return (float(np.percentile(sim[m,2],2.5)),float(np.percentile(sim[m,2],97.5))) if m.sum()>20 else (np.nan,np.nan)
C['mag']=23.9-2.5*np.log10(np.maximum(C.flux,1e-6))
dr=[drange(r.vx,r.vy) for r in C.itertuples()]; C['d_lo']=[a for a,b in dr]; C['d_hi']=[b for a,b in dr]
C['H_lo']=C.mag-5*np.log10(C.d_hi*(C.d_hi+0.9)); C['H_hi']=C.mag-5*np.log10(C.d_lo*(C.d_lo+0.9))
for p in (0.04,0.15):
    C[f'D_km_p{p}']=[f"{1329/np.sqrt(p)*10**(-hh/5):.0f}-{1329/np.sqrt(p)*10**(-hl/5):.0f}" for hl,hh in zip(C.H_lo,C.H_hi)]
C['dwarf_H_lt_5']=C.H_lo<5
C['name']=[f'RD-{det}-{i+1:03d}' for i in range(len(C))]
C.to_csv(W+'/candidates_vetted.csv',index=False); C.to_csv(f'/workspace/roman-deep/candidates_{det}.csv',index=False)
out['n_candidates']=int(len(C)); out['n_unknown']=int(((C.known=='')&(C.known_sky=='')).sum())
json.dump(out,open(W+'/vet.json','w'),indent=1,default=float); json.dump(out,open(f'/workspace/roman-deep/vet_{det}.json','w'),indent=1,default=float)
print(json.dumps(out,indent=1,default=float))
cols=['name','x','y','snr','vx','vy','mag','snr_h1','snr_h2','snr_F146','snr_F106','snr_F158','chi2_filt','known','known_sky','edge','d_lo','d_hi','H_lo','H_hi','D_km_p0.04','D_km_p0.15','ra','dec']
print(C[cols].to_string())
