import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
# Footprint filter + PM propagation to 2026.76 + 1.0 arcsec both-ways match.
# Roman sample (47M rows) is streamed in parquet batches; only nearest
# candidate per host is retained. RULES s2-s4 frozen before this run.
import json
import numpy as np, pandas as pd
import pyarrow.parquet as pq
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')); W=os.path.join(ROOT,'work/muse_gaiadr4exobulge')
BOX=(264.3,269.6,-31.6,-26.8); ROMAN_EPOCH=2026.76
def hav_arcsec(ra1,dec1,ra2,dec2):
    r1,d1,r2,d2=[np.radians(np.asarray(x,dtype=float)) for x in (ra1,dec1,ra2,dec2)]
    h=np.sin((d2-d1)/2)**2+np.cos(d1)*np.cos(d2)*np.sin((r2-r1)/2)**2
    return np.degrees(2*np.arcsin(np.sqrt(np.clip(h,0,1))))*3600
fg=np.load(os.path.join(W,'tables/footprint_union.npz')); GRA,GDEC,UNION=fg['ra'],fg['dec'],fg['union']
def in_footprint(ra,dec):
    ix=np.clip(np.searchsorted(GRA,ra)-1,0,len(GRA)-2); iy=np.clip(np.searchsorted(GDEC,dec)-1,0,len(GDEC)-2)
    return UNION[iy,ix]
def prepare(d):
    d=d.copy()
    for c in ['ra','dec','pmra','pmdec','ref_epoch','parallax','parallax_error','phot_g_mean_mag','bp_rp','ruwe']:
        if c not in d: d[c]=np.nan
        d[c]=pd.to_numeric(d[c],errors='coerce')
    d['in_box_cat']=d.ra.between(BOX[0],BOX[1])&d.dec.between(BOX[2],BOX[3])
    ep=d.ref_epoch.fillna(2017.5); d['ref_epoch_used']=ep; dt=ROMAN_EPOCH-ep
    haspm=np.isfinite(d.pmra)&np.isfinite(d.pmdec)&np.isfinite(d.ra)&np.isfinite(d.dec)
    d['has_pm']=haspm; ra_p=d.ra.copy(); dec_p=d.dec.copy()
    ra_p[haspm]=d.ra[haspm]+d.pmra[haspm]*dt[haspm]/(3.6e6*np.cos(np.radians(d.dec[haspm])))
    dec_p[haspm]=d.dec[haspm]+d.pmdec[haspm]*dt[haspm]/3.6e6
    d['ra_prop']=ra_p; d['dec_prop']=dec_p; d['pm_tot']=np.hypot(d.pmra,d.pmdec)
    d['in_footprint']=False; m=np.isfinite(ra_p)&np.isfinite(dec_p)
    d.loc[m,'in_footprint']=in_footprint(ra_p[m].values,dec_p[m].values)
    return d
exo=prepare(pd.read_csv(os.path.join(ROOT,'work/muse_gaia4nss/raw/exo_joined_all.csv'),dtype={'source_id':str}))
var=prepare(pd.read_csv(os.path.join(W,'raw/vari_joined_all.csv'),dtype={'source_id':str}))
print('exo global',len(exo),'in_box_cat',int(exo.in_box_cat.sum()),'in_footprint',int(exo.in_footprint.sum()),flush=True)
print('vari global',len(var),'in_box_cat',int(var.in_box_cat.sum()),'in_footprint',int(var.in_footprint.sum()),flush=True)
PARQ=os.path.join(W,'tables/roman_tiles_sample.parquet')
def nearest_roman(ra_arr,dec_arr):
    # returns (best_idx global, best_sep, best_row dict per host)
    n=len(ra_arr); best_sep=np.full(n,np.inf); best_idx=np.full(n,-1,np.int64); best_row=[None]*n
    if n==0: return best_idx,best_sep,best_row
    pf=pq.ParquetFile(PARQ); off=0
    cols=['ra','dec','tile','ref_F213','ref_F184','ref_F062','ref_F146','ref_F087','nn_d','crowd05']
    for batch in pf.iter_batches(batch_size=500000,columns=cols):
        b=batch.to_pandas(); bra=b.ra.values; bdec=b.dec.values
        for i in range(n):
            # cheap tangent-plane prefilter at 5 arcsec
            dx=(bra-ra_arr[i])*np.cos(np.radians(dec_arr[i]))*3600; dy=(bdec-dec_arr[i])*3600
            cand=np.where((np.abs(dx)<5)&(np.abs(dy)<5))[0]
            if len(cand)==0: continue
            sep=hav_arcsec(ra_arr[i],dec_arr[i],bra[cand],bdec[cand])
            k=int(np.argmin(sep))
            if sep[k]<best_sep[i]:
                best_sep[i]=float(sep[k]); best_idx[i]=off+int(cand[k]); best_row[i]=b.iloc[int(cand[k])].to_dict()
        off+=len(b)
    return best_idx,best_sep,best_row
def match_positions(G,ra_p,dec_p):
    ra_p=np.asarray(ra_p,float); dec_p=np.asarray(dec_p,float)
    idx,sep,row=nearest_roman(ra_p,dec_p)
    tiers=['NONE']*len(G)
    for i in range(len(G)):
        if idx[i]<0 or not np.isfinite(sep[i]) or sep[i]>1.0: continue
        rr=row[i]
        # reverse nearest: separations from this roman row to all gaia hosts
        s_all=hav_arcsec(rr['ra'],rr['dec'],ra_p,dec_p)
        if int(np.nanargmin(s_all))==i:
            tiers[i]='PRIMARY' if bool(G.has_pm.values[i]) else 'CATALOGUE'
    return idx,sep,row,tiers
stats={}
all_hosts={}
for label,d in [('exo',exo),('vari',var)]:
    G=d[d.in_footprint.values].reset_index(drop=True); all_hosts[label]=G
    idx,sep,row,tiers=match_positions(G,G.ra_prop.values,G.dec_prop.values)
    G=G.copy(); G['roman_idx']=idx; G['sep_arcsec']=sep; G['tier']=tiers
    for c in ['roman_tile','ref_F213','ref_F184','ref_F062','ref_F146','ref_F087','nn_d','crowd05','roman_ra','roman_dec']:
        G[c]=[ (r.get(c[:-10] if c.startswith('roman_') and c not in ('roman_ra','roman_dec') else c) if r else np.nan) for r in row] if False else np.nan
    for i,r in enumerate(row):
        if r is None: continue
        G.loc[i,'roman_tile']=r.get('tile'); G.loc[i,'roman_ra']=r.get('ra'); G.loc[i,'roman_dec']=r.get('dec')
        for c in ['ref_F213','ref_F184','ref_F062','ref_F146','ref_F087','nn_d','crowd05']: G.loc[i,c]=r.get(c)
    G.to_csv(os.path.join(W,f'tables/hosts_{label}.csv'),index=False)
    matched=[s for s,t in zip(sep,tiers) if t in ('PRIMARY','CATALOGUE')]
    st={'n_in_footprint':int(len(G)),'n_primary_or_cat':int(len(matched)),
        'median_sep_matched_arcsec':float(np.median(matched)) if matched else None,
        'n_global':int(len(d)),'n_in_box_cat':int(d.in_box_cat.sum())}
    for sname,(dra,ddec) in {'RA+60':(60,0),'RA-60':(-60,0),'Dec+60':(0,60),'Dec-60':(0,-60)}.items():
        if len(G)==0: st[sname]=0; continue
        ra_s=G.ra_prop.values+dra/(3600*np.cos(np.radians(G.dec_prop.values))); dec_s=G.dec_prop.values+ddec/3600
        _,_,_,tt=match_positions(G,ra_s,dec_s); st[sname]=int(sum(1 for t in tt if t in ('PRIMARY','CATALOGUE')))
    stats[label]=st; print(label,st,flush=True)
    print(G[['source_id','ra_prop','dec_prop','sep_arcsec','tier','phot_g_mean_mag','ref_F213']].to_string() if len(G) else 'no hosts',flush=True)
# union table
rows=[]
for label,G in all_hosts.items():
    H=pd.read_csv(os.path.join(W,f'tables/hosts_{label}.csv'),dtype={'source_id':str})
    for _,r in H.iterrows():
        base=dict(source_id=r.source_id,parent_table=label,tier=r.tier,sep_arcsec=r.sep_arcsec,ra_prop=r.ra_prop,dec_prop=r.dec_prop,
                  ra_cat=r.ra,dec_cat=r.dec,phot_g_mean_mag=r.phot_g_mean_mag,bp_rp=r.bp_rp,parallax=r.parallax,parallax_error=r.parallax_error,
                  pmra=r.pmra,pmdec=r.pmdec,pm_tot=r.pm_tot,has_pm=r.has_pm,ref_epoch_used=r.ref_epoch_used,ruwe=r.ruwe,
                  roman_tile=r.get('roman_tile'),ref_F213=r.get('ref_F213'),ref_F184=r.get('ref_F184'),ref_F062=r.get('ref_F062'),
                  ref_F146=r.get('ref_F146'),ref_F087=r.get('ref_F087'),nn_d=r.get('nn_d'),crowd05=r.get('crowd05'),roman_ra=r.get('roman_ra'),roman_dec=r.get('roman_dec'))
        if label=='exo': base.update(gaia_candidate_id=r.get('gaia_candidate_id'),gaia_confirmed_id=r.get('gaia_confirmed_id'),known_system=r.get('known_system'),origin=r.get('origin'),solution_type=r.get('solution_type'),comments=r.get('comments'))
        else: base.update(solution_id=r.get('solution_id'),transit_period=r.get('transit_period'),transit_depth=r.get('transit_depth'),transit_duration=r.get('transit_duration'),transit_reference_time=r.get('transit_reference_time'),num_in_transit=r.get('num_in_transit'))
        rows.append(base)
uni=pd.DataFrame(rows)
mm=uni[uni.tier.isin(['PRIMARY','CATALOGUE'])&np.isfinite(uni.ref_F213)&np.isfinite(uni.phot_g_mean_mag)] if len(uni) else uni
off0=float(np.median(mm.phot_g_mean_mag-mm.ref_F213)) if len(mm) else np.nan
stats['flux_offset0_G_minus_F213']=off0; stats['n_flux_offset_used']=int(len(mm))
uni['flux_flag']='' 
if len(uni) and np.isfinite(off0):
    sel=uni.tier.isin(['PRIMARY','CATALOGUE'])
    uni.loc[sel,'flux_flag']=['IMPLAUSIBLE' if (np.isfinite(g-f) and abs(g-f-off0)>2.5) else '' for g,f in zip(uni.loc[sel,'phot_g_mean_mag'],uni.loc[sel,'ref_F213'])]
uni.to_csv(os.path.join(W,'tables/hosts_union.csv'),index=False)
cross=os.path.join(W,'raw/exo_box_bulge_crosscheck.csv'); stats['exo_box_crosscheck_exists']=bool(os.path.exists(cross))
if stats['exo_box_crosscheck_exists']:
    cb=pd.read_csv(cross,dtype={'source_id':str}); stats['exo_box_crosscheck_n']=int(len(cb))
    stats['exo_box_crosscheck_ids']=sorted(cb.source_id.astype(str).tolist())
    stats['exo_cache_inbox_ids']=sorted(exo.loc[exo.in_box_cat,'source_id'].astype(str).tolist())
    stats['exo_cache_inbox_eq_crosscheck']=bool(set(stats['exo_box_crosscheck_ids'])==set(stats['exo_cache_inbox_ids']))
json.dump(stats,open(os.path.join(W,'tables/match_stats.json'),'w'),indent=1)
print(json.dumps(stats,indent=1),flush=True); print('DONE 03 union rows',len(uni),flush=True)
