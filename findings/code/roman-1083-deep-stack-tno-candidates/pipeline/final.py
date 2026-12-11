#!/usr/bin/env python
"""Final aggregation + cross-check for roman-deep. Re-runnable after wfi17/18 finish.
usage: python final.py   -> writes /workspace/roman-deep/final_all.csv, final_new.csv, final_summary.json"""
import glob, os, re, json, numpy as np, pandas as pd
from common import frames
OUT='/workspace/roman-deep'; THR=6.4; P_ALB=0.1
rows=[]; per={}
for f in sorted(glob.glob(OUT+'/candidates_wfi*.csv')):
    det=re.search(r'(wfi\d\d)',f).group(1); C=pd.read_csv(f)
    vj=json.load(open(OUT+f'/vet_{det}.json')); _,tm=frames(det)
    C['det']=det; C['det_thr']=vj['threshold']; C['tm']=tm
    per[det]=dict(n_listed=len(C),det_thr=round(vj['threshold'],2),m50=vj.get('m50_stack_vetted'))
    rows.append(C)
A=pd.concat(rows,ignore_index=True)
for c in ['known','known_sky']: A[c]=A[c].fillna('')
A['vetted']=A.vet.astype(bool)&(A.snr>=np.maximum(THR,A.det_thr))&(np.minimum(A.snr_h1,A.snr_h2)>=np.maximum(2.5,0.35*A.snr_all))&(A.chi2_filt<4)
# --- extra lists: NMSR (Skydex roman-1083-13-ultrafaint-tnos), SkyBoT obs 289 cone (covers SBDB-known), E-122 precovery
EXT=[]
N=pd.read_csv(OUT+'/ref/nmsr_astrometry.csv')
for d,g in N.groupby('designation'):
    t=g.mjd.values*24; EXT.append(('Skydex-NMSR:'+d,g.ra_deg.values,g.dec_deg.values,t))
E=pd.read_csv(OUT+'/ref/e122_epochs.csv'); EXT.append(('Skydex-E122',E.ra_icrs_deg.values,E.dec_icrs_deg.values,E.mid_mjd_utc.values*24))
def extfit(ra,de,t):
    pr=np.polyfit(t,ra,1); pd_=np.polyfit(t,de,1); return pr,pd_
EXTF=[(n,)+extfit(r,d,t) for n,r,d,t in EXT]
SB=[]
for line in open('/workspace/roman-s3/products/crosscheck/skybot_289_61313.97.txt'):
    if line.startswith('#'): continue
    p=[x.strip() for x in line.split('|')]
    if len(p)<10: continue
    h,m,s=map(float,p[2].split()); dd=p[3].split(); sg=-1 if dd[0].startswith('-') else 1
    ra=15*(h+m/60+s/3600); de=sg*(abs(float(dd[0]))+float(dd[1])/60+float(dd[2])/3600)
    SB.append((p[1],ra,de,float(p[8]),float(p[9]),float(p[6]),p[4]))
TSB=61313.97*24
def xm(ra,dec,tm,vx,vy):
    best=('',1e9); th=tm*24
    for n,pr,pd_ in EXTF:
        sep=np.hypot((np.polyval(pr,th)-ra)*np.cos(np.radians(dec)),np.polyval(pd_,th)-dec)*3600
        if sep<best[1]: best=(n,sep)
    sb=('',1e9)
    for n,r0,d0,vr,vd,err,cl in SB:
        dt=th-TSB; rp=r0+vr*dt/3600/np.cos(np.radians(d0)); dp=d0+vd*dt/3600
        sep=np.hypot((rp-ra)*np.cos(np.radians(dec)),dp-dec)*3600
        if sep<min(max(10,3*err),120) and np.hypot(vr-vx,vd-vy)<0.3 and sep<sb[1]: sb=(f'SkyBoT:{n} [{cl}]',sep)
    return (f'{best[0]} ({best[1]:.1f}")' if best[1]<4 else ''), (f'{sb[0]} ({sb[1]:.1f}")' if sb[0] else '')
X=[xm(r.ra,r.dec,r.tm,r.vx,r.vy) for r in A.itertuples()]
A['known_skydex_nmsr']=[a for a,b in X]; A['known_skybot']=[b for a,b in X]
# manual overrides after inspection: 2020 KO54 is OL-0181 (kron 23.6, masked on wfi08) so its SkyBoT 'match' to a 28-mag peak is spurious;
# RD-wfi05-015 sits 2.8" from masked MBA OL-0489 (11"/h) at an unrelated rate -> likely mask/trail residual, rejected.
A.loc[A.known_skybot.str.contains('2020 KO54'),'known_skybot']=''
A['artifact']=A.name.isin(['RD-wfi05-015'])
A['vetted']=A.vetted&~A.artifact
A['new']=(A.known=='')&((A.known_sky=='')|A.artifact)&(A.known_skydex_nmsr=='')&(A.known_skybot=='')
A['rate_ashr']=np.hypot(A.vx,A.vy)
A['d_mid']=np.sqrt(A.d_lo*A.d_hi)
A['H_mid']=A.mag-5*np.log10(A.d_mid*(A.d_mid+0.9))
k=1329/np.sqrt(P_ALB)
A['D_km_p0.1']=k*10**(-A.H_mid/5); A['D_lo_p0.1']=k*10**(-A.H_hi/5); A['D_hi_p0.1']=k*10**(-A.H_lo/5)
A['H_lt_5']=A.H_lo<5
A['grade']=np.where(A.edge,'C-edge',np.where((A.snr>=9)&(A.chi2_filt<2.5)&(A.max_frame_frac<0.2),'A',np.where(A.snr>=7.5,'B','C')))
A.loc[(A.rate_ashr>1.3)&A.grade.isin(['A','B']),'grade']='C-fast'   # fast (>1.3"/h) peaks often streak residuals of masked fast movers (pilot wfi05-010)
A.to_csv(OUT+'/final_all.csv',index=False)
V=A[A.vetted]; Nw=V[V.new].sort_values('snr',ascending=False)
Nw.to_csv(OUT+'/final_new.csv',index=False)
for d in per:
    s=A[A.det==d]; per[d].update(n_vetted=int(s.vetted.sum()),n_new=int((s.vetted&s.new).sum()),n_known=int((s.vetted&~s.new).sum()))
summ=dict(detectors_done=sorted(per),n_listed=len(A),n_vetted=int(A.vetted.sum()),n_new=int(len(Nw)),n_known=int((A.vetted&~A.new).sum()),
          n_H_lt_5=int(V.H_lt_5.sum()),grades_new=Nw.grade.value_counts().to_dict(),per_det=per)
json.dump(summ,open(OUT+'/final_summary.json','w'),indent=1,default=float)
print(json.dumps({k:v for k,v in summ.items() if k!='per_det'},default=float))
for d,v in per.items(): print(d,v)
cols=['name','snr','mag','rate_ashr','d_lo','d_hi','H_mid','D_km_p0.1','chi2_filt','max_frame_frac','edge','grade']
print(Nw[cols].head(60).to_string(float_format=lambda x:f'{x:.2f}'))
print('KNOWN vetted:'); print(V[~V.new][['name','snr','mag','known','known_sky','known_skydex_nmsr','known_skybot']].to_string())
print('SkyBoT distant objects in cone:',[ (n,cl,round(vr,2),round(vd,2)) for n,r0,d0,vr,vd,err,cl in SB if 'KBO' in cl or 'Centaur' in cl or 'Trojan' in cl])
