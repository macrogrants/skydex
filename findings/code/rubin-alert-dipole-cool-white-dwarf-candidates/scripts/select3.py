import pandas as pd, numpy as np
s=pd.read_csv('data/screen3.csv',dtype={'oid':str,'g3_id':str,'g4_id':str})
s['g3_known']=(s.g3_sep<2)&(s.g3_pm>40)&(s.g3_dpa<30)
s['g3_static']=(s.g3_sep<1)&(s.g3_pm<15)
s['g4_mov']=(s.g4_sep<2)&(s.g4_pm>40)&(s.g4_dpa<30)
s['nsc_mov']=(s.nsc_psep<1.5)&(s.nsc_pm>60)&(s.nsc_snr>3)&(s.nsc_dpa<35)
s['cw_mov']=(s.cw_sep<2.5)&(s.cw_pm>80)&(s.cw_snr>3)&(s.cw_dpa<30)
# best motion estimate
s['pm']=np.where(s.g4_mov,s.g4_pm,np.where(s.nsc_mov,s.nsc_pm,np.where(s.cw_mov,s.cw_pm,np.nan)))/1000
for a in ['ng','nr','ni','nz','ny']: s[a]=s[a].where(s[a]<50)
s['r']=s.nr.fillna(s.mr); s['g']=s.ng.fillna(s.mg); s['i']=s.ni.fillna(s.mi); s['z']=s.nz.fillna(s.mz)
s['gr']=s.g-s.r; s['ri']=s.r-s.i; s['iz']=s.i-s.z
s['Hr']=s.r+5*np.log10(s.pm)+5
s['rW1']=s.r-s.w1
print('screened',len(s),'NSC failed',s.get('nsc_fail',pd.Series(dtype=bool)).fillna(False).sum())
print('Gaia DR3 known movers',s.g3_known.sum(),'static Gaia star',s.g3_static.sum())
u=s[~s.g3_known & ~s.g3_static]
print('not Gaia DR3 movers',len(u),'| with independent motion: DR4',u.g4_mov.sum(),'NSC',u.nsc_mov.sum(),'CatWISE',u.cw_mov.sum(),'any',(u.g4_mov|u.nsc_mov|u.cw_mov).sum())
m=u[u.g4_mov|u.nsc_mov|u.cw_mov].copy()
m['wd_col']=(m.ri<0.9)&((m.gr<1.8)|m.gr.isna())&((m.rW1<3.5)|m.w1.isna())
m['wd_rpm']=m.Hr>20.5
m['wd']=m.wd_col&m.wd_rpm
pd.set_option('display.width',300); pd.set_option('display.max_rows',300)
cols=['oid','nights','ra','dec','len','ang','bands','pm','g4_mov','nsc_mov','cw_mov','g','r','i','z','gr','ri','iz','w1','rW1','Hr','g4_plx','g4_plxe','nsc_cls','wd_col','wd_rpm']
print(m.sort_values('Hr',ascending=False)[cols].round(3).to_string())
m.to_csv('data/movers3.csv',index=False)

# Final white-dwarf cuts (as used for the published list)
m['wd2']=(m.ri<0.65)&((m.gr<1.6)|m.gr.isna())&((m.iz<0.4)|m.iz.isna())&((m.rW1<4.5)|m.w1.isna())&(m.Hr>21)
m[m.wd2].to_csv('data/wdcands3.csv',index=False); print('WD candidates',m.wd2.sum())
