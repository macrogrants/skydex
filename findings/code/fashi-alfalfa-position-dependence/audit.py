"""Check cross-release positional independence using only public single-dish catalog tables."""
from analyze import *
from collections import Counter
import json
rng=np.random.default_rng(725234)
def ready(name):
    t=pd.read_csv(base/(name+'.csv'),skiprows=[1] if name=='fashi1' else [],low_memory=False)
    if name=='alfalfa':
        return t.rename(columns={'RAdeg_HI':'ra','DECdeg_HI':'dec','AGCNr':'AGC','Vhelio':'cz','SNR':'snr','HIflux':'flux'})
    t=t.rename(columns={'ID_FASHI':'fid','fashi_id':'fid','v_opt':'cz','SNR':'snr','W_50':'W50','radec_err':'err','ra-dec_err':'err'})
    t['flux']=t.S_sum/1000
    return t
def sep(ra,dec,ra2,dec2):
    return 7200*np.degrees(np.arcsin(np.linalg.norm(point(ra,dec)-point(ra2,dec2),axis=1)/2))
def table(x,a,i,j):
    v=x.iloc[i][['fid','ra','dec','cz','snr','err','W50','flux']].reset_index(drop=True)
    u=a.iloc[j][['AGC','ra','dec','cz','snr','W50','flux','HIcode','RAdeg_OC','DECdeg_OC']].reset_index(drop=True)
    h=pd.concat([v,u.add_prefix('A_')],axis=1)
    h['sep']=sep(v.ra,v.dec,u.ra,u.dec)
    h['dv']=v.cz-u.cz
    h['same']=(v.ra.round(5)==u.ra.round(5)) & (v.dec.round(5)==u.dec.round(5))
    h['err_arcsec']=v.err*3600
    h['offset_to_OC']=sep(v.ra,v.dec,u.RAdeg_OC,u.DECdeg_OC)
    h.loc[(u.RAdeg_OC==0)&(u.DECdeg_OC==0),'offset_to_OC']=np.nan
    return h
def stats(h):
    e=h[h.same]
    return dict(n=len(h),same=len(e),pt1=int(sum(h.sep<=.1)),replication=int((~e.A_AGC.isin([1579,110598,330916])).sum()),
    north_n=int((h.A_dec>=25).sum()),north=int((e.A_dec>=25).sum()),north_pt1=int(((h.A_dec>=25)&(h.sep<=.1)).sum()),
    exact_velocity=int((e.dv==0).sum()),matched_100=int((e.dv.abs()<=100).sum()),matched_10=int((e.dv.abs()<=10).sum()),
    exact_width=int((e.W50==e.A_W50).sum()),exact_flux=int((e.flux*1000).round().eq((e.A_flux*1000).round()).sum()),
    oc_defined=int(e.offset_to_OC.notna().sum()),oc_gt45=int((e.offset_to_OC>45).sum()),oc_gt90=int((e.offset_to_OC>90).sum()),
    oc_med=float(e.offset_to_OC.median()),oc_gt3err=int((e.offset_to_OC>3*e.err_arcsec).sum()),
    exact_OC=int((e.offset_to_OC<0.0001).sum()),absdv_med=float(e.dv.abs().median()),med_err=float(e.err_arcsec.median()),
    blank_OC=int(e.offset_to_OC.isna().sum()),blank_all=int(h.offset_to_OC.isna().sum()))
def run():
    a=ready('alfalfa')
    records={}; annuli=[];controls=[]
    for dr in ['fashi2','fashi1']:
        x=ready(dr)
        print(dr,len(x),flush=True)
        p=point(x.ra,x.dec)
        q=point(a.ra,a.dec)
        xtree=cKDTree(p)
        # Search all positions, before any velocity requirement.
        i,j,s=pairs(x,a,limit=180)
        v=table(x,a,i,j)
        exact=v[v.same].copy()
        exact.to_csv(dest/(dr+'_identical.csv'),index=False,float_format='%.9g')
        records[dr+'_ties']=stats(exact)
        # Apply radial and velocity gate first. Then require mutual nearest angular pair.
        w=v[v.dv.abs()<=100].sort_values(['sep','fid','A_AGC'])
        h=w[~w.fid.duplicated()&~w.A_AGC.duplicated()]
        for label,m in [('mutual',h),('all',w)]:
            records[dr+'_'+label]=stats(m)
        h.to_csv(dest/(dr+'_mutual.csv'),index=False,float_format='%.9g')
        w[~w.same].to_csv(dest/(dr+'_nonidentical.csv'),index=False,float_format='%.9g')
        for lo,hi in zip([0,.1,.2,.5,1,2,5,10,20,40,80,120],[.1,.2,.5,1,2,5,10,20,40,80,120,180]):
            x1=h[(h.sep>=lo)&(h.sep<hi)]
            annuli.append(dict(dr=dr,lo=lo,hi=hi,n=len(x1),exact=int(x1.same.sum()),density=len(x1)/(np.pi*(hi**2-lo**2))))
        # Identical-coordinate controls on neighboring 1e-5 degree cells.
        d1=np.rint((w.ra-w.A_ra)*1e5).astype(int)
        d2=np.rint((w.dec-w.A_dec)*1e5).astype(int)
        for dx in range(-1,2):
            for dy in range(-1,2):
                controls.append(dict(dr=dr,control='grid',x=dx,y=dy,n=int(((d1==dx)&(d2==dy)).sum())))
        for k,b in enumerate(shifts(a)):
            d,idx=xtree.query(b)
            diff=np.abs(x.cz.to_numpy()[idx]-a.cz.to_numpy())
            controls.append(dict(dr=dr,control='shift',x=k,y=0,n=int(((diff<=100)&(d<np.radians(.1/3600))).sum())))
        print(json.dumps(records[dr+'_mutual']),flush=True)
        if dr=='fashi2' and (base/'cross.csv').exists() and (base/'cross.csv').stat().st_size>1e6:
            tab=pd.read_csv(base/'cross.csv')
            print(tab.head().to_string(),flush=True)
            assert len(tab)==28352
            ix=pd.Index(x.fid).get_indexer(tab.iloc[:,0]);jx=pd.Index(a.AGC).get_indexer(tab.iloc[:,7])
            ok=(ix>=0)&(jx>=0)
            records['cross_n']=len(tab);records['cross_unresolved']=int((~ok).sum())
            o=table(x,a,ix[ok],jx[ok])
            assert ok.all() and tab.iloc[:,0].is_unique and tab.iloc[:,7].is_unique
            records['cross']=stats(o)
            records['cross_common']=len(o.merge(h,on=['fid','A_AGC'],validate='one_to_one'))
            records['cross_rounded_ties']=int(((tab.FASHI_RA==tab.ALFALFA_RA)&(tab.FASHI_DEC==tab.ALFALFA_DEC)).sum())
            o.to_csv(dest/'cross.csv',index=False,float_format='%.9g')
            print(records['cross'],flush=True)
    pd.DataFrame(annuli).to_csv(dest/'annuli.csv',index=False)
    pd.DataFrame(controls).to_csv(dest/'tie_controls.csv',index=False)
    (dest/'ties.json').write_text(json.dumps(records,indent=2)+'\n')
if __name__=='__main__':run()
