# relative light curve per image from forced fluxes; zero point = median over quiet field stars; error check = scatter of field stars of like brightness
import pandas as pd,numpy as np,glob,sys
from astropy.time import Time
s,b=sys.argv[1:3]; SID={'A':5339891817928969728,'B':5333664562011214208}[s]
d=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(f'out/phot_{s}_{b}_*.pkl'))]); d=d.drop_duplicates(['img','source_id']); d['m']=-2.5*np.log10(d.flux.where(d.flux>0))
F=d.pivot(index='source_id',columns='img',values='flux'); E=d.pivot(index='source_id',columns='img',values='err'); C=d.pivot(index='source_id',columns='img',values='chi2'); rp=d.groupby('source_id').rp.first(); r=d.groupby('source_id').r.first(); pk=d.pivot(index='source_id',columns='img',values='peak')
M=-2.5*np.log10(F.where(F>0)); cal=(rp.between(16.0,18.6))&(M.notna().mean(axis=1)>0.85)&(pk.max(axis=1)<36000)&(M.index!=SID)
zp=M[cal].sub(M[cal].iloc[:,3 if M.shape[1]>3 else 0],axis=0).median()
for it in range(8):
    N=M-zp; mu=N[cal].median(axis=1); sd=1.48*(N[cal].sub(mu,axis=0)).abs().median(axis=1); q=mu.index[(sd<0.02)]; dz=(N.loc[q].sub(mu[q],axis=0)).median(); zp=zp+dz
loc=[i for i in q if r[i]<130]; zp=zp+(M-zp).loc[loc].sub((M-zp).loc[loc].median(axis=1),axis=0).median(); zp=zp-zp.iloc[0]
N=M-zp; ncal=N.loc[loc].notna().sum(); mu=N.median(axis=1); res=N.sub(mu,axis=0)
# scale to AB-like magnitude with the header-free offset: median(RP) of calibrators
off=np.nanmedian(rp[q]-mu[q]); f0=F.div(10**(-0.4*zp),axis=1)
pre=[c for c in F.columns if c[4:6]=='16']; base=(f0.loc[SID,pre]/(E.loc[SID,pre]*10**(0.4*zp[pre]))**2).sum()/(1/(E.loc[SID,pre]*10**(0.4*zp[pre]))**2).sum()
print(s,b,'calibrators',len(q),'per image min',ncal.min(),'2016 level mag(RP scale)',round(-2.5*np.log10(base)+off,3)); rows=[]
t=d[d.source_id==SID].set_index('img')
for c in F.columns:
    ft,et=f0.loc[SID,c],E.loc[SID,c]*10**(0.4*zp[c]); m=-2.5*np.log10(ft)+off if ft>0 else np.nan
    like=res.index[(abs(mu+off-(m if np.isfinite(m) else 22))<0.7)&(res.index!=SID)&(r<130)]; sc=1.48*np.nanmedian(abs(res.loc[like,c]-np.nanmedian(res.loc[like,c]))) if len(like)>10 else np.nan
    # flux error for the faint state: field scatter of forced flux at positions of Gaia stars is limited to brighter stars, so quote fit error too
    rows.append((c[4:17],Time(t.mjd[c],format='mjd').iso[:16],ncal[c],round(zp[c],3),round(m,3),round(1.0857*et/ft,3) if ft>0 else None,len(like),round(sc,3) if np.isfinite(sc) else None,round(-2.5*np.log10(ft/base),3) if ft>0 else None,round(ft/et,1)))
o=pd.DataFrame(rows,columns='img date ncal zp mag fit_err nlike like_scatter dmag_vs_2016 snr'.split()); print(o.to_string()); o.to_csv(f'out/lc_{s}_{b}.csv',index=False)
# rank of the change among field stars
rng=(N.max(axis=1)-N.min(axis=1))[(rp.between(rp[SID]-1,rp[SID]+1))&(r<130)&(M.notna().mean(axis=1)>0.85)]; print('field stars within 1 mag:',len(rng)-1,'range pct 50/90/99/max others',np.round(np.nanpercentile(rng.drop(SID,errors='ignore'),[50,90,99,100]),3),'target',round(float(N.loc[SID].max()-N.loc[SID].min()),3))
if len(sys.argv)>3:
    print(res.groupby(pd.cut((mu+off).loc[res.index],[15,15.5,16,16.5,17,17.5,18,18.5,19,19.5])).median().round(3).T.to_string()); print((res.abs().groupby(pd.cut(r,[0,60,120,180,255])).median()).round(3).T.to_string())
    print(pk.groupby(pd.cut((mu+off),[15,15.5,16,16.5,17,17.5,18])).median().T.round(0).to_string())
top=rng.drop(SID,errors='ignore').sort_values(ascending=False).head(6)
for i in top.index: print('  outlier',i,'RP',round(rp[i],2),'r',round(r[i]),'range',round(top[i],2),'dm per image',(N.loc[i]-N.loc[i].median()).round(2).tolist(),'peak',pk.loc[i].round(0).tolist())
