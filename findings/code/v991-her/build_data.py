"""Raw archive files -> the small tables in this folder. Needs the downloads named in README.md under raw/. usage: build_data.py RAW_FOLDER OUT_FOLDER"""
import sys,re,os,csv,json,numpy as np,pandas as pd
R,O=sys.argv[1],sys.argv[2]; C=[89590,91225,89245,91236,91500,90168]
BAD=1<<6|1<<7|1<<8|1<<9|1<<16|1<<26; U=['magcal_magdep','magcal_local_rms','limiting_mag_local','aflags','date_jd','series','plate_number','solution_number','exposure_number']
def plates(name):
    if name.isdigit(): r=list(csv.reader(json.load(open(f'{R}/giants19/lc_{name}.json')))); d=pd.DataFrame(r[1:],columns=r[0])[U].copy(); d['date_jd']=d.date_jd.astype(float)
    else: d=pd.read_csv(f'{R}/dasch_{name}.csv',usecols=U,low_memory=False)
    for c in U[:4]: d[c]=pd.to_numeric(d[c],errors='coerce')
    d=d[d.magcal_magdep.between(5,20)&(d.magcal_local_rms<.35)&(d.limiting_mag_local-d.magcal_magdep>.5)&((d.aflags.fillna(0).astype('int64')&BAD)==0)]
    d.index=d.series+d.plate_number.astype(str)+'_'+d.solution_number.astype(str)+'_'+pd.to_numeric(d.exposure_number,errors='coerce').fillna(0).astype(int).astype(str)
    return d[~d.index.duplicated()]
S={'v991':plates('V991Her')}; S.update({f'hip{h}':plates(f'HIP{h}') for h in C}); G=pd.read_csv(f'{O}/giants19.csv',dtype=str); S.update({n:plates(i) for n,i in zip(G.star,G.gaia_dr4)})
M=pd.concat([d.magcal_magdep.rename(k) for k,d in S.items()],axis=1); A=pd.concat([d[['date_jd','series']] for d in S.values()]); A=A[~A.index.duplicated()]
M.insert(0,'series',A.series.reindex(M.index)); M.insert(0,'jd',A.date_jd.reindex(M.index).round(3)); M=M[M.v991.notna()&(M[[f'hip{h}' for h in C]].notna().sum(axis=1)>=3)].sort_values('jd')
M.round(3).to_csv(f'{O}/plates.csv',index=False); print('plates',len(M))
h=pd.read_parquet(f'{R}/hipepoch.parquet',filters=[('hip','=',90417)]); h=h[h.flag<=2]; pd.DataFrame(dict(jd=(h.t+2440000).round(5),hp=h.hp.round(4),err=h.e.round(4),flag=h.flag)).to_csv(f'{O}/hipparcos.csv',index=False); print('hipparcos',len(h))
E=pd.read_parquet(f'{R}/epoch_v991.parquet').sort_values('g_obs_time'); E=E[E.g_mag.notna()]; pd.DataFrame(dict(year=(2010+E.g_obs_time/365.25).round(5),day=E.g_obs_time.round(5),g=E.g_mag.round(4),bp=E.bp_mag.round(4),rp=E.rp_mag.round(4))).to_csv(f'{O}/gaia_brightness.csv',index=False); print('gaia G',len(E))
V=pd.read_parquet(f'{R}/v991_rv.parquet'); V=V[(V.source_id==4509748684813694720)&V.rv_validity_flag].dropna(subset=['radial_velocity']).sort_values('obs_time_rv'); pd.DataFrame(dict(day=V.obs_time_rv.astype(float).round(4),rv=V.radial_velocity.astype(float).round(3),err=V.radial_velocity_error.astype(float).round(3),broadening=V.vbroad.astype(float).round(2))).to_csv(f'{O}/gaia_velocities.csv',index=False); print('gaia RV',len(V))
# ASAS-3: grades A and B, third aperture; only yearly results are given here
T=[]
for l in open(f'{R}/asas3/90417.txt',errors='replace'):
    p=l.split()
    if l.startswith('#') or len(p)<12 or p[11] not in 'AB' or float(p[3])>20: continue
    T.append((float(p[0])+2450000,float(p[3])))
T=np.array(T); y=2000+(T[:,0]-2451545)/365.25; Y=[]
for a in range(2003,2010):
    k=np.floor(y)==a; t,m=T[k].T; B=np.c_[np.ones(k.sum()),np.cos(2*np.pi*t/20.18),np.sin(2*np.pi*t/20.18)]; c=np.linalg.lstsq(B,m,rcond=None)[0]; Y.append((a,k.sum(),np.median(m),c[0],2*np.hypot(c[1],c[2]),(m-B@c).std()))
pd.DataFrame(Y,columns=['year','n','v_median','v_mean_of_wave','wave_peak_to_peak','rms_after_fit']).round(3).to_csv(f'{O}/asas3_yearly.csv',index=False)
yy=np.floor(y); D=np.array([(yy==a)*1. for a in np.unique(yy)]).T; m0=T[:,1]-D@np.linalg.lstsq(D,T[:,1],rcond=None)[0]; f=np.arange(1/60,1/5,2e-5); P=[]
for q in f: B=np.c_[D,np.cos(2*np.pi*q*T[:,0]),np.sin(2*np.pi*q*T[:,0])]; r=T[:,1]-B@np.linalg.lstsq(B,T[:,1],rcond=None)[0]; P.append(1-(r**2).sum()/(m0**2).sum())
i=int(np.argmax(P)); print('ASAS-3 points',len(T),'best period %.3f d, explains %.2f'%(1/f[i],P[i]))
