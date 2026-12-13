import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
# Candidate-led Roman dip characterisation for PRIMARY/CATALOGUE hosts (RULES s5).
# F146 night-2 LC matrices; prep/screen pattern copied from muse_bulgetransit
# (bls_lib.py in this folder; prep/block_spacing below adapted from its 01_bulge.py).
import json, sys, glob
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')); W=os.path.join(ROOT,'work/muse_gaiadr4exobulge')
sys.path.insert(0,os.path.join(ROOT,'code/muse_gaiadr4exobulge')); import bls_lib as B
WS=(1,2,3,5); BAD_PFLAG=(1<<1)|(1<<12)
def prep_unit(F,Fap):
    n,ne=F.shape; med=np.nanmedian(F,axis=1); nval=np.isfinite(F).sum(1)
    usable=(nval>=0.6*ne)&np.isfinite(med)&(med>0)
    r=(F/med[:,None]-1).astype('f4'); r[~usable]=np.nan
    cm=np.nanmedian(r,axis=0); r=(r-cm[None,:]).astype('f4'); r-=np.nanmedian(r,axis=1,keepdims=True)
    sig=1.4826*np.nanmedian(np.abs(r-np.nanmedian(r,axis=1,keepdims=True)),axis=1)
    with np.errstate(all='ignore'): z=r/sig[:,None]
    meda=np.nanmedian(Fap,axis=1)
    with np.errstate(all='ignore'): ra=(Fap/meda[:,None]-1).astype('f4')-cm[None,:]
    ra[~usable]=np.nan; ra-=np.nanmedian(np.where(np.isfinite(ra),ra,np.nan),axis=1,keepdims=True)
    siga=1.4826*np.nanmedian(np.abs(ra-np.nanmedian(ra,axis=1,keepdims=True)),axis=1)
    with np.errstate(all='ignore'): za=ra/siga[:,None]
    return dict(r=r,z=z.astype('f4'),rap=ra,zap=za.astype('f4'),med=med,sig=sig,usable=usable,cm=cm)
def prep_host(Fh,Fah,cm):
    # host-row prep with ensemble common-mode fixed from the real unit (bulgetransit s6 practice)
    med=np.nanmedian(Fh); r=Fh/med-1-cm; r=r-np.nanmedian(r)
    sig=1.4826*np.nanmedian(np.abs(r-np.nanmedian(r)))
    with np.errstate(all='ignore'): z=r/sig
    meda=np.nanmedian(Fah)
    with np.errstate(all='ignore'): ra=Fah/meda-1-cm
    ra=ra-np.nanmedian(ra)
    return r.astype('f4'), z.astype('f4'), ra.astype('f4'), float(sig)
def block_spacing(mjd):
    starts=[0]+[i+1 for i,x in enumerate(np.diff(mjd)*1440.0) if x>5.0]
    starts=starts[:6]
    if len(starts)<3: return np.nan
    return float(np.median(np.diff(mjd[starts])))
def block_ids(mjd):
    b=np.zeros(len(mjd),int); b[1:]=np.cumsum(np.diff(mjd)*1440.0>5.0); return b
def hav(ra1,dec1,ra2,dec2):
    r1,d1,r2,d2=[np.radians(np.asarray(x,float)) for x in (ra1,dec1,ra2,dec2)]
    h=np.sin((d2-d1)/2)**2+np.cos(d1)*np.cos(d2)*np.sin((r2-r1)/2)**2
    return np.degrees(2*np.arcsin(np.sqrt(np.clip(h,0,1))))*3600
def screen(t_d,r,z,rap,dx,dy,sigma,bsp,bands=None):
    t_h=(t_d-t_d.min())*24.0
    out=dict(stageA_pass=False,S_box=np.nan,W_trig=np.nan,depth_trig=np.nan,n_windows=0,pass_all=False,fail_stage='nostage',period=np.nan,duration=np.nan,t0=np.nan,snr=np.nan,depth=np.nan,n_in=np.nan)
    if sigma is None or not np.isfinite(sigma) or sigma<=0: out['fail_stage']='sigma'; return out
    Sb,Wb,Ib=B.best_box_ext(z[None,:],t_h,WS); S=float(Sb[0]); W=int(Wb[0]); i0=int(Ib[0])
    out.update(S_box=S,W_trig=W,istart=i0)
    if S<4.0: out['fail_stage']='trigger_S'; return out
    dep=B.depth_at(r,i0,W); out['depth_trig']=float(dep) if np.isfinite(dep) else np.nan
    if not (np.isfinite(dep) and 0.005<=dep<=0.060): out['fail_stage']='trigger_depth'; return out
    out['stageA_pass']=True
    wins=B.distinct_windows(z,t_h,WS,3.0); out['n_windows']=len(wins); out['windows_str']=';'.join('%d:%d:%.1f'%w for w in wins)
    if len(wins)<2: out['fail_stage']='A2_windows'; return out
    best=None
    for bb in B.bls_best(t_d,r,float(sigma),bands=bands) if bands else B.bls_best(t_d,r,float(sigma)):
        m=B.folded_metrics(t_d,r,z,rap,dx,dy,bb['period'],bb['transit_time'],bb['duration'],float(sigma))
        if best is None or (np.isfinite(m.get('snr',-np.inf)) and m['snr']>best[0].get('snr',-np.inf)): best=(m,bb)
    if best is None: out['fail_stage']='bls_none'; return out
    m,bb=best; ok,stage=B.passes_fold(m,P=bb['period'],block_spacing=bsp)
    out.update(pass_all=bool(ok),fail_stage=stage,period=bb['period'],duration=bb['duration'],t0=bb['transit_time'],
               snr=m.get('snr',np.nan),depth=m.get('depth',np.nan),n_in=m.get('n_in',np.nan),power=bb.get('power',np.nan))
    for k in ['depth_ap','snr_ap','ap_ratio','duty','med_z_in','n_events_z2','n_events_half','snr_dropbest','sine_frac','shoulder_frac']:
        out[k]=m.get(k,np.nan)
    return out
hosts=pd.read_csv(os.path.join(W,'tables/hosts_union.csv'),dtype={'source_id':str})
varp=pd.read_csv(os.path.join(W,'raw/vari_joined_all.csv'),dtype={'source_id':str})
vari_by_sid={str(s):g for s,g in varp.groupby('source_id')}
units=sorted(glob.glob(os.path.join(ROOT,'work/bulge/lc/f*_n2_*.npz')))
print('units',len(units),'hosts union',len(hosts),flush=True)
results=[]; inj_rows=[]
os.makedirs(os.path.join(W,'lc'),exist_ok=True)
prep_cache={}
def get_prep(unit_path):
    if unit_path in prep_cache: return prep_cache[unit_path]
    d=np.load(unit_path); F=np.array(d['psf_flux'],dtype='f4')
    bad=~np.isfinite(F)|(F<=0)|((np.asarray(d['psf_flags'])&BAD_PFLAG)!=0)|((np.asarray(d['image_flags'])&1)!=0); F= F.copy(); F[bad]=np.nan
    Fap=np.array(d['aper02_flux'],dtype='f4'); badap=~np.isfinite(Fap)|(Fap<=0)|((np.asarray(d['image_flags'])&1)!=0); Fap=Fap.copy(); Fap[badap]=np.nan
    P=prep_unit(F,Fap)
    ctx=dict(d=d,F=F,Fap=Fap,P=P,mjd=np.asarray(d['mjd'],'f8'))
    prep_cache[unit_path]=ctx; return ctx
for _,h in hosts.iterrows():
    sid=str(h.source_id); rec=dict(source_id=sid,parent_table=h.parent_table,tier=h.tier,ra_prop=h.ra_prop,dec_prop=h.dec_prop)
    if h.tier not in ('PRIMARY','CATALOGUE'):
        rec.update(lc_verdict='NOT-MATCHED (no Roman counterpart; no dip test)'); results.append(rec); print(rec,flush=True); continue
    # find LC entries <=0.5 arcsec in any night-2 unit
    hits=[]
    for up in units:
        d=np.load(up); ra=d['ra']; dec=d['dec']
        dx=(ra-h.ra_prop)*np.cos(np.radians(h.dec_prop))*3600; dy=(dec-h.dec_prop)*3600
        cand=np.where((np.abs(dx)<2)&(np.abs(dy)<2))[0]
        if len(cand)==0: continue
        sep=hav(h.ra_prop,h.dec_prop,ra[cand],dec[cand])
        for c,s in zip(cand,sep):
            if s<=0.5: hits.append((float(s),os.path.basename(up)[:-4],int(c)))
    hits.sort(); rec['lc_hits']=';'.join('%s#%d@%.3f'%(u,i,s) for s,u,i in hits)
    print(sid,'LC hits',hits,flush=True)
    ambiguous=False
    if hits:
        # ambiguous within primary unit: two entries <=0.5 in same unit and nearest >0.5*second
        u0=hits[0][1]; same=[x for x in hits if x[1]==u0]
        if len(same)>=2 and same[0][0]>0.5*same[1][0]: ambiguous=True
    if not hits:
        rec.update(lc_verdict='INSUFFICIENT-LC',lc_reason='no LC entry within 0.5 arcsec in any F146 night-2 unit'); results.append(rec); continue
    if ambiguous:
        rec.update(lc_verdict='INSUFFICIENT-LC',lc_reason='ambiguous LC entry (two within 0.5 arcsec in primary unit)'); results.append(rec); continue
    sep0,unit,idx=hits[0]; ctx=get_prep(os.path.join(ROOT,'work/bulge/lc',unit+'.npz'))
    P=ctx['P']; d=ctx['d']; mjd=ctx['mjd']
    r=P['r'][idx]; z=P['z'][idx]; rap=P['rap'][idx]; dxm=np.asarray(d['dx'],dtype='f4')[idx]; dym=np.asarray(d['dy'],dtype='f4')[idx]
    sigma=float(P['sig'][idx]); nvalid=int(np.isfinite(r).sum()); ne=len(r)
    mag=float(31.4-2.5*np.log10(P['med'][idx])) if P['med'][idx]>0 else np.nan
    bsp=block_spacing(mjd); bids=block_ids(mjd)
    rec.update(lc_unit=unit,lc_idx=idx,lc_sep_arcsec=sep0,lc_mag_psf=mag,sigma_frac=sigma,n_valid=nvalid,n_exp=ne,block_spacing_d=bsp,
               lc_ra=float(d['ra'][idx]),lc_dec=float(d['dec'][idx]),nn_dist_lc=float(d['nn_distance'][idx]) if 'nn_distance' in d else np.nan)
    np.savez(os.path.join(W,'lc',sid+'.npz'),mjd=mjd,r=r,z=z,rap=rap,dx=dxm,dy=dym,valid=np.isfinite(r),block=bids,sigma_frac=sigma)
    if nvalid<0.6*ne or not np.isfinite(sigma) or sigma>0.025:
        rec.update(lc_verdict='INSUFFICIENT-LC',lc_reason='nvalid=%d/%d sigma_frac=%.4f'%(nvalid,ne,sigma)); results.append(rec); print(rec,flush=True); continue
    # T1 real
    t1=screen(mjd,r,z,rap,dxm,dym,sigma,bsp)
    for k,v in t1.items(): rec['T1_'+k]=v
    # T3 single event W in {3,5}
    t_h=(mjd-mjd.min())*24.0; Sb,Wb,Ib=B.best_box_ext(z[None,:],t_h,(3,5)); S3=float(Sb[0]); W3=int(Wb[0]); i3=int(Ib[0])
    dep3=B.depth_at(r,i3,W3); blk=len(set(bids[i3:i3+W3][np.isfinite(r[i3:i3+W3])].tolist())) if W3>0 else 0
    rec.update(T3_S=S3,T3_W=W3,T3_istart=i3,T3_depth=float(dep3) if np.isfinite(dep3) else np.nan,T3_nblocks=int(blk),
               T3_single_dip=bool(S3>=5.0 and np.isfinite(dep3) and dep3>=0.010 and int(np.isfinite(r[i3:i3+W3]).sum())>=3 and blk>=2),
               depth_ul_3pt=float(5*sigma/np.sqrt(3)))
    # T2 period-consistent if in vari table
    rec['T2_run']='NOT-RUN (source not in vari_planetary_transit)'
    if sid in vari_by_sid:
        prow=vari_by_sid[sid].iloc[0]; Pdr4=float(prow.transit_period); rec['vari_transit_period_catalogue']=Pdr4
        if 0.035<=Pdr4<=0.20:
            t2=screen(mjd,r,z,rap,dxm,dym,sigma,bsp,bands=[(0.98*Pdr4,1.02*Pdr4,[0.002,0.004,0.008,0.012])])
            for k,v in t2.items(): rec['T2_'+k]=v
            rec['T2_run']='RUN band +-2pct'
        else: rec['T2_run']='NOT-RUN-BAND (catalogue period outside 0.035-0.20 d)'
    # controls: 20 scrambles + inverted through T1
    nscr=0; scr=[]
    for s_ in range(7000,7020):
        rng=np.random.default_rng(s_); perm=rng.permutation(ne)
        sc=screen(mjd,r[perm],z[perm],rap[perm],dxm[perm],dym[perm],sigma,bsp)
        scr.append(bool(sc['pass_all'])); nscr+=int(sc['pass_all'])
    inv=screen(mjd,-r,-z,-rap,dxm,dym,sigma,bsp)
    rec.update(n_scramble_pass=nscr,n_scramble=20,inverted_pass=bool(inv['pass_all']),inverted_fail_stage=inv.get('fail_stage'))
    dip_cons=bool((t1['pass_all'] or rec.get('T2_pass_all',False)) and nscr==0 and not inv['pass_all'])
    if dip_cons: verdict='DIP-CONSISTENT-CATALOGUE'
    elif rec['T3_single_dip']: verdict='SINGLE-DIP-SEEN'
    else: verdict='NO-DIP-SEEN'
    rec['lc_verdict']=verdict
    # injections into raw host fluxes, fixed ensemble cm, identical screen (only if sufficient)
    Fh=ctx['F'][idx].copy(); Fah=ctx['Fap'][idx].copy(); cm=P['cm']
    grid=[]
    seed=7100
    for P_ in (0.05,0.10,0.18):
        for dep_ in (0.005,0.010,0.020,0.050):
            for dur_ in (0.004,0.008):
                recov=0; nrep=20
                for rep in range(nrep):
                    rng=np.random.default_rng(seed); seed+=1
                    t0_=mjd.min()+rng.uniform(0,P_)
                    phase=((mjd-t0_)/P_+0.5)%1.0-0.5; intr=np.abs(phase)<dur_/(2*P_)
                    Fi=Fh.copy(); Fai=Fah.copy(); Fi[intr]*=(1-dep_); Fai[intr]*=(1-dep_)
                    ri,zi,rapi,sigi=prep_host(Fi,Fai,cm)
                    if not np.isfinite(sigi) or sigi<=0: continue
                    sc=screen(mjd,ri,zi,rapi,dxm,dym,sigi,bsp)
                    if sc['pass_all'] and np.isfinite(sc['period']) and abs(sc['period']-P_)/P_<=0.03: recov+=1
                grid.append(dict(source_id=sid,period=P_,depth=dep_,duration=dur_,n_rep=nrep,n_recovered=recov))
                inj_rows.append(grid[-1]); print('inj',grid[-1],flush=True)
    results.append(rec); print(sid,verdict,'T1pass',t1['pass_all'],'T3S',S3,'scr',nscr,'inv',inv['pass_all'],flush=True)
res=pd.DataFrame(results); res.to_csv(os.path.join(W,'tables/lc_verdicts.csv'),index=False)
pd.DataFrame(inj_rows).to_csv(os.path.join(W,'tables/injections.csv'),index=False)
json.dump({'n_hosts':int(len(res)),'verdicts':res.lc_verdict.value_counts(dropna=False).to_dict() if len(res) else {},
           'n_injections':int(len(inj_rows)),'n_recovered':int(sum(r['n_recovered'] for r in inj_rows)) if inj_rows else 0},
          open(os.path.join(W,'tables/lc_summary.json'),'w'),indent=1)
print(res.to_string() if len(res) else 'no hosts',flush=True); print('DONE 04',flush=True)
