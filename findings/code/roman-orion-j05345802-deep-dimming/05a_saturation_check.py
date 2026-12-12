import sys, os
sys.path.insert(0,'code/irvar')
from common import *
import cmp, arch, pandas as pd, json
F=cmp.Field('orion'); M=F.M
for survey in ('vision','tmass'):
    A=arch.load('orion',survey); rb=arch.RBEAM[survey]
    A['epoch']=1858.879+np.nanmedian(np.c_[[A['mjd_'+b].values for b in 'JHK']],axis=0)/365.25
    ra,dec,gi,pm=F.predict(A,A.epoch.values)
    bm=F.beams(ra,dec,rb)
    cal=json.load(open('work/irvar/calib/orion_vision_calib.json'))
    for b,f0,f2 in (('J','f106','f158'),('H','f158','f213'),('K','f213','f158')):
        m=A['m_'+b].values; ok=A['ok_'+b].values&~A.ext.values
        if survey=='tmass': ok=A['ok_'+b].values
        pc=cal['bands'][b]['pairs']['0']
        C=np.clip((bm['mab_'+f0]-bm['mab_'+f2]).values,pc['cmin'],pc['cmax'])
        d=bm['mab_'+f0].values+np.polyval(pc['coef'],C)-m       # all beams regardless of flags
        d1=bm['mab_'+f0].values+cal['bands'][b]['one']['a0']-m
        pi=bm['prim_'+f0].values; has=pi>=0
        satfrac=np.where(has,np.nan_to_num(M['sat_'+f0].values[np.where(has,pi,0)]),np.nan)
        iso=bm['iso_'+f0].values
        gof=np.where(has,M['gof_'+f0].values[np.where(has,pi,0)],np.nan)
        pflag=np.where(has,M['pflag_'+f0].values[np.where(has,pi,0)],np.nan)
        ifl=np.where(has,np.nan_to_num(M['iflag_'+f0].values[np.where(has,pi,0)]),0).astype(np.int64)
        dnu=(ifl&1)>0
        print('==',survey,b,f0)
        print(' mag   N  N_has  med(d pair)  sig   med(d 1filt) sig   frac_sat  frac_DNU frac|d1|>0.5  [iso beams with a source]')
        for lo in np.arange(6,19,0.5):
            s=ok&(m>=lo)&(m<lo+0.5)&has&iso
            n0=(ok&(m>=lo)&(m<lo+0.5)).sum()
            if s.sum()<8: continue
            print(' %4.1f %5d %5d  %+.2f %.2f   %+.2f %.2f   %.2f  %.2f  %.2f'%(lo,n0,s.sum(),np.nanmedian(d[s]),cmp.robust_sigma(d[s]),np.nanmedian(d1[s]),cmp.robust_sigma(d1[s]),(satfrac[s]>0).mean(),dnu[s].mean(),(np.abs(d1[s])>0.5).mean()))
