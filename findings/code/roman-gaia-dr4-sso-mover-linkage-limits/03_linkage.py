import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import numpy as np, pandas as pd, glob, json
ZD='2010-01-01'  # epoch_utc zero point (RULES.md)
def epochutc_to_mjd(e):
    # days since 2010-01-01T00:00Z ; MJD of 2010-01-01 = 55197.0
    return np.asarray(e,dtype=float)+55197.0
def ang_sep_as(ra1,dc1,ra2,dc2):
    ra1,dc1,ra2,dc2=np.radians([ra1,dc1,ra2,dc2]) if np.ndim(ra1)==0 else (np.radians(ra1),np.radians(dc1),np.radians(ra2),np.radians(dc2))
    c=np.sin(dc1)*np.sin(dc2)+np.cos(dc1)*np.cos(dc2)*np.cos(ra1-ra2)
    return np.degrees(np.arccos(np.clip(c,-1,1)))*3600
def analyse(tr, obs):
    """obs: DataFrame ra,dec,epoch_utc,source_id(str),obs_rejected_by_fit. Returns per-tracklet dict."""
    out=dict(n_obs=len(obs), n_src=int(obs.source_id.nunique()) if len(obs) else 0,
             epoch_min=None, epoch_max=None, n_g1=0, g1_sources=[], n_corridor=0, corridor_sources=[])
    if len(obs)==0: return out
    t_obs=epochutc_to_mjd(obs.epoch_utc.values)
    out['epoch_min']=float(np.nanmin(t_obs)); out['epoch_max']=float(np.nanmax(t_obs))
    dt_h=(t_obs-tr.mjd_utc)*24.0
    dra=(obs.ra.values-tr.ra_deg)*3600*np.cos(np.radians(tr.dec_deg))
    dra=(dra+180*3600)%(360*3600)-180*3600
    ddec=(obs.dec.values-tr.dec_deg)*3600
    predE=tr.rateE_as_h*dt_h; predN=tr.rateN_as_h*dt_h
    res=np.hypot(dra-predE, ddec-predN)
    sig=np.sqrt(2.0**2+(tr.sig_rate_as_h*dt_h)**2)
    rej=pd.to_numeric(obs.get('obs_rejected_by_fit',pd.Series([False]*len(obs))),errors='coerce').fillna(False)
    rej=np.asarray(rej,dtype=object)
    rej=np.array([str(x).lower() in ('true','1','t') for x in rej])
    g1=(np.abs(t_obs-tr.mjd_utc)<=2.0)&(res<=60.0)&(~rej)
    out['n_g1']=int(g1.sum()); out['g1_sources']=sorted(set(obs.source_id.values[g1].tolist()))
    corr=(res<=np.maximum(60.0,5*sig))&(res<=7200.0)
    out['n_corridor']=int(corr.sum()); out['corridor_sources']=sorted(set(obs.source_id.values[corr].tolist()))
    out['min_resid_as']=float(np.min(res))
    # per-source counts (for Stage C eligibility, >=3 in cone)
    out['src_counts']=obs.source_id.value_counts().to_dict() if len(obs) else {}
    return out
def load_cone(path):
    try:
        d=pd.read_csv(path,dtype={'source_id':str,'transit_id':str})
    except Exception:
        return None
    return d
def main():
    tr=pd.read_csv('work/muse_gaiadr4sso/tracklets.csv')
    rows=[]; stagec=[]; stagec_ctrl=[]
    for _,t in tr.iterrows():
        r=dict(id=t.id, prog=int(t.prog), source=t.source, ra_deg=t.ra_deg, dec_deg=t.dec_deg,
               mjd_utc=t.mjd_utc, rateE_as_h=t.rateE_as_h, rateN_as_h=t.rateN_as_h, sig_rate_as_h=t.sig_rate_as_h)
        for kind,key in (('real','real'),('ctrl_p1dec','ctrl')):
            path=f"work/muse_gaiadr4sso/queries/cone_{kind}_{t.id}.csv"
            d=load_cone(path)
            if d is None:
                r[key+'_status']='FAILED/missing'; r[key+'_n_obs']=np.nan; continue
            a=analyse(t,d)
            r[key+'_status']='ok'; r[key+'_n_obs']=a['n_obs']; r[key+'_n_src']=a['n_src']
            r[key+'_n_g1']=a['n_g1']; r[key+'_g1_sources']=';'.join(a['g1_sources'])
            r[key+'_n_corr']=a['n_corridor']; r[key+'_min_resid_as']=a.get('min_resid_as',np.nan)
            if kind=='real':
                r['real_epoch_min_mjd']=a['epoch_min']; r['real_epoch_max_mjd']=a['epoch_max']
                r['corridor_sources']=';'.join(a['corridor_sources'])
                for sid,c in a['src_counts'].items():
                    if c>=3: stagec.append(dict(tracklet=t.id, source_id=sid, n_obs_in_cone=int(c)))
            if kind=='ctrl_p1dec':
                for sid,c in a['src_counts'].items():
                    if c>=3: stagec_ctrl.append(dict(tracklet=t.id, source_id=sid, n_obs_in_cone=int(c)))
        rows.append(r)
    df=pd.DataFrame(rows)
    df.to_csv('work/muse_gaiadr4sso/linkage_by_tracklet.csv',index=False)
    pd.DataFrame(stagec).to_csv('work/muse_gaiadr4sso/stagec_candidates.csv',index=False)
    pd.DataFrame(stagec_ctrl).to_csv('work/muse_gaiadr4sso/stagec_candidates_ctrl.csv',index=False)
    print(df[['id','prog','real_n_obs','real_n_src','real_n_g1','real_n_corr','ctrl_n_obs','ctrl_n_src','ctrl_n_g1','ctrl_n_corr']].to_string())
    print('stageC candidates (src>=3 obs):', len(stagec))
    # planted test through analyse()
    t=tr.iloc[4]
    base=dict(ra_deg=t.ra_deg,dec_deg=t.dec_deg,mjd_utc=t.mjd_utc,rateE_as_h=t.rateE_as_h,rateN_as_h=t.rateN_as_h,sig_rate_as_h=t.sig_rate_as_h)
    class T: pass
    tt=T(); tt.__dict__.update(base)
    def planted(offset_as):
        dt_h=1.0
        dra_as=t.rateE_as_h*dt_h+offset_as; ddec_as=t.rateN_as_h*dt_h
        ra=t.ra_deg+dra_as/3600/np.cos(np.radians(t.dec_deg)); dec=t.dec_deg+ddec_as/3600
        e_utc=(t.mjd_utc+dt_h/24.0)-55197.0
        return pd.DataFrame([dict(source_id='-9990000001',ra=ra,dec=dec,epoch_utc=e_utc,obs_rejected_by_fit=False)])
    a1=analyse(tt,planted(30.0)); a2=analyse(tt,planted(120.0))
    print('PLANTED +30as n_g1=',a1['n_g1'],' PLANTED +120as n_g1=',a2['n_g1'])
    assert a1['n_g1']==1 and a1['g1_sources']==['-9990000001'], 'planted 30as must LINK'
    assert a2['n_g1']==0, 'planted 120as must NOT link'
    open('work/muse_gaiadr4sso/planted_test.json','w').write(json.dumps(
        dict(planted_30as_n_g1=int(a1['n_g1']),planted_120as_n_g1=int(a2['n_g1']),
             tracklet=str(t.id), method='analyse() in 03_linkage.py, synthetic rows fed through same code path'),indent=1))
    print('PLANTED TEST PASS')
if __name__=='__main__': main()
