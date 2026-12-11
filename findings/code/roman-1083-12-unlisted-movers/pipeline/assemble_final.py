#!/usr/bin/env python3
"""Assemble products/final_objects.csv and final_comparison.md (numbers computed here, not typed)."""
import json, numpy as np, pandas as pd
P='/workspace/roman-s3/products'
M=pd.read_csv(f'{P}/objects_all_flags.csv').fillna({'known_match':'','pinho_match':''})
R=pd.read_csv(f'{P}/rank_all_rho_k2.csv'); C=pd.read_parquet('/workspace/roman-s3/ref/pinho_hf/data.parquet')
F=M.merge(R,on='obj_id',how='inner')
# confidence: per-chip null threshold + hot-zone (merge_all) ; downgrade confident-but-unmatched tracks on static streaks
def conf(r):
    if r.confidence!='confident': return 'low: n_det below chip null threshold or in null hot zone'
    if r.streak_ratio>3 and r.known_match=='': return 'low: on static streak (streak_ratio>3)'
    return 'confident'
F['confidence_flag']=F.apply(conf,axis=1)
CL={'P_inner':'NEA/Hungaria/MarsX_cand','P_mba':'MBA_cand','P_hilda':'Hilda/Trojan_cand','P_centaur':'Centaur/SDO_cand','P_tno':'TNO/KBO_cand'}
def cls(r):
    if not np.isfinite(r.r_50): return 'unranged'
    k=max(CL,key=lambda c:r[c]); return CL[k]   # most probable heliocentric-distance zone (r <1.8 / 1.8-3.6 / 3.6-6 / 6-30 / >30 AU)
F['class_est']=F.apply(cls,axis=1)
F['status']=np.where(F.known_match!='','known: '+F.known_match,'candidate (no JPL sb_ident match)')
# probable knowns: candidate within 30" of an sb_ident prediction AND rate within 0.3"/hr (orbit-prediction offset)
def hms(x,sc=15):
    x=str(x); sg=-1 if x.strip().startswith('-') else 1; q=[abs(float(v)) for v in x.replace("'",' ').replace('"',' ').replace(':',' ').split()]; return sg*(q[0]+q[1]/60+q[2]/3600)*sc
K=pd.read_csv(f'{P}/sbident_field_mid.csv'); tk=float(json.load(open(f'{P}/sbident_field_mid.json'))['result']['observer']['obs_date'].split('(')[1].split()[0])-2400000.5
K['ra']=K.iloc[:,1].map(hms); K['dec']=K.iloc[:,2].map(lambda v:hms(v,1)); K['vra']=K.iloc[:,7].astype(float); K['vde']=K.iloc[:,8].astype(float)
def probable(o):
    if o.known_match: return ''
    dt=(o.mjd_utc_ref-tk)*24; kra=K.ra+K.vra*dt/3600/np.cos(np.deg2rad(K.dec)); kde=K.dec+K.vde*dt/3600
    sep=np.hypot((kra-o.ra_ref)*np.cos(np.deg2rad(o.dec_ref)),kde-o.dec_ref)*3600; dv=np.hypot(K.vra-o.rate_ra_cosdec_ashr,K.vde-o.rate_dec_ashr)
    m=(sep<30)&(dv<0.3)
    if not m.any(): return ''
    j=sep[m].idxmin(); return f"probable known: {K.iloc[j,0]} (sep {sep[j]:.0f}\", drate {dv[j]:.2f}\"/hr)"
F['probable_known']=F.apply(probable,axis=1)
F['status']=np.where(F.probable_known!='',F.probable_known,F.status)
F['r_prior_dominated']=(F.r_84-F.r_16)/F.r_50>0.6
F['e_note']='e prior-dominated (14 h arc; known-asteroid coverage 15%)'
pc=C.set_index('roman_obj_id')
F['pinho_status']=F.pinho_match.map(lambda p: pc.catalog_status.get(p,'') if p else ''); F['pinho_class']=F.pinho_match.map(lambda p: pc.dyn_class.get(p,'') if p else '')
F['pinho_r_outer_au']=F.pinho_match.map(lambda p: pc.r_outer_au.get(p,np.nan) if p else np.nan); F['pinho_r_est_au']=F.pinho_match.map(lambda p: pc.r_est_au.get(p,np.nan) if p else np.nan)
cols=['obj_id','pinho_match','pinho_status','pinho_class','status','class_est','confidence_flag','n_det','n_f146','n_f106','n_f158','detectors','span_h',
 'mjd_utc_ref','ra_ref','dec_ref','rate_ra_cosdec_ashr','rate_dec_ashr','speed_ashr','pa_deg','rms_mas','med_kron_abmag',
 'P_inner','P_mba','P_hilda','P_centaur','P_tno','r_16','r_50','r_84','r_prior_dominated','delta_16','delta_50','delta_84','a_16','a_50','a_84','e_16','e_50','e_84','e_note','i_16','i_50','i_84','branches','n_branches',
 'chi2_min','dof','sig_mas','streak_ratio','pixel_snr_med','n_l2','nearest_null_as','chip_thr','pinho_r_est_au','pinho_r_outer_au']
F=F[cols].sort_values(['confidence_flag','class_est','obj_id']); F.to_csv(f'{P}/final_objects.csv',index=False)
cf=F[F.confidence_flag=='confident']
# de-duplicate counts by pinho id / known name (fragments that did not merge)
def uniq(df):
    k=np.where(df.known_match_key!='',df.known_match_key,np.where(df.pinho_match!='',df.pinho_match,df.obj_id)); return len(set(k))
cf=cf.assign(known_match_key=np.where(cf.status.str.contains('known'),cf.status.str.replace('probable known: ','',regex=False).str.replace('known: ','',regex=False).str.split(' \\(sep').str[0],''))
cand=cf[cf.known_match_key=='']
n_cand=uniq(cand); n_known=cf.known_match_key[cf.known_match_key!=''].nunique()
tno=cand[cand.class_est=='TNO/KBO_cand']; tno_u=uniq(tno)
cal=pd.read_csv(f'{P}/ranging_calibration.csv'); thr=json.load(open(f'{P}/null_thresholds.json'))
found=set(F.pinho_match[F.pinho_match!=''])
Cs=C.assign(found=C.roman_obj_id.isin(found))
S=dict(confident_rows=len(cf),confident_unique=uniq(cf),known_unique=n_known,cand_unique=n_cand,tno_cand_unique=tno_u,
   tno_r50_max=float(tno.r_50.max()) if len(tno) else None,
   pinho_found=int(Cs.found.sum()),pinho_total=len(C),pinho_uncat_found=int(Cs[Cs.catalog_status=='uncataloged_roman_discovery'].found.sum()),
   pinho_tno_found=int(Cs[(Cs.dyn_class=='TNO/KBO_cand')].found.sum()),
   ours_not_pinho=uniq(cand[cand.pinho_match=='']))
json.dump(S,open(f'{P}/final_summary.json','w'),indent=1); print(json.dumps(S,indent=1))
print(cand.groupby('class_est').size())
S['cand_by_class']=cand.assign(k=np.where(cand.pinho_match!='',cand.pinho_match,cand.obj_id)).drop_duplicates('k').groupby('class_est').size().to_dict()
S['known_class_mba_frac']=float((cf[cf.known_match_key!=''].class_est=='MBA_cand').mean())
S['tno_cand_P_tno_gt_0.9']=int((tno.P_tno>0.9).sum())
json.dump(S,open(f'{P}/final_summary.json','w'),indent=1)
print(tno[['obj_id','pinho_match','n_det','span_h','speed_ashr','med_kron_abmag','r_16','r_50','r_84','a_50','i_16','i_50','i_84','branches','pinho_r_outer_au']].sort_values('r_50').to_string())
