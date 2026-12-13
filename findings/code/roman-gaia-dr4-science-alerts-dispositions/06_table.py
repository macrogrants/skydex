import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import numpy as np,pandas as pd
W='work/muse_gaiadr4alert'
A=pd.read_csv(f'{W}/alerts_real.csv',dtype={'source_id':str}); S=pd.read_csv(f'{W}/alerts_shifted.csv',dtype={'source_id':str})
R=pd.read_csv(f'{W}/roman_rows.csv',dtype={'source_id':str}); K=pd.read_csv(f'{W}/known_dispositions.csv',dtype={'source_id':str})
try: G=pd.read_csv(f'{W}/queries/alerts_all_source_photometry.csv',dtype={'source_id':str})
except Exception: G=pd.DataFrame(columns=['source_id'])
try: Mx=pd.read_csv(f'{W}/queries/alerts_mixedin_lookup.csv',dtype={'alert_source_id':str,'mixed_in_source_id':str})
except Exception: Mx=pd.DataFrame(columns=['alert_source_id'])
Kmap={r['name']:r for _,r in K.iterrows()}; Gmap={str(r.source_id):r for _,r in G.iterrows()}
Mmap={}
if len(Mx):
    for _,r in Mx.iterrows(): Mmap.setdefault(str(r.alert_source_id),[]).append(str(r.mixed_in_source_id))
def clusters(cp):
    cp=cp.copy(); cp['cid']=-1; cid=0
    for i in cp.index:
        if cp.at[i,'cid']>=0: continue
        d=np.hypot((cp.ra_psf-cp.at[i,'ra_psf'])*np.cos(np.deg2rad(cp.at[i,'dec_psf'])),cp.dec_psf-cp.at[i,'dec_psf'])*3600
        cp.loc[d<0.5,'cid']=cid; cid+=1
    return cp
def epoch_var(g):
    out=[]
    for filt,gg in g.groupby('filt'):
        gg=gg.sort_values('mjd'); groups=[]; cur=[gg.iloc[0]]
        for i in range(1,len(gg)):
            if gg.mjd.iloc[i]-cur[-1].mjd>2: groups.append(cur); cur=[]
            cur.append(gg.iloc[i])
        groups.append(cur)
        meds=[float(np.median([x.mag for x in grp])) for grp in groups]; errs=[float(np.median([x.mag_err for x in grp])) for grp in groups]
        if len(meds)>=2:
            rng=max(meds)-min(meds); sig=rng/max(np.median(errs),1e-9)
            tag='VARIABLE-CANDIDATE' if (rng>0.30 and sig>5) else 'no Roman variability at gate'
            out.append(f'{filt}:{tag} range={rng:.2f}mag medians={[round(m,2) for m in meds]} sig={sig:.0f}')
        else: out.append(f'{filt}:1epochgroup(median={meds[0]:.2f},NOT-TESTED)')
    return '; '.join(out) if out else 'NOT-TESTED(no cluster rows)'
rows=[]
for _,a in A.iterrows():
    g=R[(R['name']==a['name'])&(R.covered==True)]
    cp=g[(g.sep_as<2)&(g.snr>=5)].copy()
    prim=pd.DataFrame(); ncl=0; prim_sep=np.nan
    if len(cp):
        cp=clusters(cp); sizes=cp.groupby('cid').size(); medsep=cp.groupby('cid').sep_as.median()
        # primary cluster: most rows, tie-break smallest median sep
        cand=sorted(sizes.index,key=lambda c:(-sizes[c],medsep[c])); pc=cand[0]; ncl=len(sizes)
        prim=cp[cp.cid==pc]; prim_sep=float(prim.sep_as.median())
    best=float(g.sep_as.min()) if len(g) and g.sep_as.notna().any() else np.nan
    if len(prim): disp='COUNTERPART'
    elif len(g)==0: disp='NO-COVERAGE-CACHED'
    elif best<5: disp='AMBIGUOUS-NEAR'
    else: disp='NO-COUNTERPART-COVERED'
    medfilt=prim.groupby('filt').mag.median().to_dict() if len(prim) else {}
    cols=''
    for x,y in [('f062','f213'),('f087','f213'),('f106','f213'),('f129','f213'),('f184','f213'),('f146','f213'),('f062','f184')]:
        if x in medfilt and y in medfilt: cols+=f'{x}-{y}={medfilt[x]-medfilt[y]:.2f} '
    grow=Gmap.get(str(a.source_id)); gamp=''
    if grow is not None and pd.notna(grow.get('phot_g_flux_min')) and float(grow.phot_g_flux_min)>0: gamp=f"{2.5*np.log10(float(grow.phot_g_flux_max)/float(grow.phot_g_flux_min)):.2f}"
    k=Kmap.get(a['name'])
    def kv(c): return str(k[c]) if k is not None and c in k and pd.notna(k[c]) else 'NOT CHECKED (no row)'
    simbad=kv('simbad'); ned=kv('ned')
    tag=''.join(ch if ch.isalnum() else '_' for ch in str(a['name'])); tpath=f'{W}/known/{tag}_tns.txt'; tns='NOT CHECKED (no file)'
    if os.path.exists(tpath):
        txt=open(tpath).read(); lines=[ln.strip() for ln in txt.splitlines() if 'within 10 arcsec' in ln]; det=[ln.strip() for ln in txt.splitlines() if ln.strip().startswith(('AT ','SN '))]
        tns=(lines[0] if lines else 'no-cone-line')+(' | '+det[0] if det else '')
    magflag=''
    if len(prim) and pd.notna(a.phot_g_mean_mag) and float(a.phot_g_mean_mag)+4<float(prim.mag.median()): magflag=f"SATURATION-SUSPECT (Gaia G={float(a.phot_g_mean_mag):.1f} vs Roman cluster median {float(prim.mag.median()):.1f}; Roman mags unreliable)"
    tns0=(' 0 within 10 arcsec' in tns)
    if disp=='COUNTERPART' and simbad.startswith('no match') and ned.startswith('no match') and tns0: verdict='UNKNOWN-NOVEL (frozen gates)'
    elif 'NOT CHECKED' in simbad or 'NOT CHECKED' in ned or 'NOT CHECKED' in tns: verdict='DISPOSITIONED-GAIA-ALERT (some catalogue checks NOT CHECKED - see columns)'
    else: verdict='DISPOSITIONED-KNOWN (Gaia alert; catalogue/TNS names in columns)'
    rows.append(dict(name=a['name'],source_id=str(a.source_id),prog=int(a.prog),ra=float(a.ra),dec=float(a.dec),G=float(a.phot_g_mean_mag) if pd.notna(a.phot_g_mean_mag) else np.nan,pmra=a.pmra,pmdec=a.pmdec,parallax=a.parallax,mixedin=';'.join(Mmap.get(str(a.source_id),[])),n_covered=len(g),n_cluster_rows=len(prim),n_position_clusters=ncl,cluster_median_sep_as=prim_sep,roman_disp=disp,roman_med_mag={k:round(float(v),2) for k,v in medfilt.items()},colours=cols.strip(),roman_variability=epoch_var(prim) if len(prim) else 'NOT-TESTED',gaia_flux_range_mag=gamp,mag_flag=magflag,simbad=simbad,ned=ned,tns_mirror=tns,verdict=verdict,dates_covered=str(sorted(g.start.astype(str).str[:10].unique())) if len(g) else '[]'))
U=pd.DataFrame(rows); U.to_csv(f'{W}/unknown_objects_table.csv',index=False)
print(U[['name','roman_disp','n_cluster_rows','n_position_clusters','verdict']].to_string())
for _,r in U.iterrows(): print(r['name'],'|',r.roman_med_mag,'|',r.colours,'|',r.roman_variability,'|',r.mag_flag)
summ=['counts: real_distinct=%d shifted_distinct=%d real_by_prog=%s shifted_by_prog=%s'%(len(A),len(S),A.groupby('prog').size().to_dict() if len(A) else {},S.groupby('prog').size().to_dict() if len(S) else {})]
for f in ['queries/cone_log_b.txt','queries/sso_cone_log.txt','known_log.txt','queries/gaia_stats_log.txt','checks_log.txt']:
    if os.path.exists(f'{W}/{f}'): summ.append('== '+f); summ.append(open(f'{W}/{f}').read())
open(f'{W}/tables.txt','w').write(chr(10).join(summ)+chr(10)+chr(10)+'UNKNOWN-OBJECTS TABLE:'+chr(10)+U.to_string())
