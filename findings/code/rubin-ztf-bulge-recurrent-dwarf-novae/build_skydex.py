"""Build the Skydex batch catalog + photometry tables for the six strong recurrent dwarf-nova candidates.
usage: build_skydex.py LC_PARQUET SHEET_CSV OUTDIR"""
import sys,os,json,pandas as pd,numpy as np
lc,sheet,out=sys.argv[1:4]; os.makedirs(out,exist_ok=True)
SIX=['170446371099248912','170631089703881308','170631071203329089','170525481610774177','170450755437724456','170631064603067118']
s=pd.read_csv(sheet,dtype={'diaObjectId':str}).set_index('diaObjectId').loc[SIX].reset_index()
d=pd.read_parquet(lc); d['diaObjectId']=d.diaObjectId.astype(str); d=d[d.diaObjectId.isin(SIX)].copy()
d['mjd']=d.mjd.round(5)
ph=[]
for r in d.itertuples():
    nm=s.loc[s.diaObjectId==r.diaObjectId,'coord_name'].iloc[0]
    if r.kind=='ztf_upper_limit': ph.append((nm,r.diaObjectId,'ZTF','alert-history 5-sigma limit',r.mjd,r.band,np.nan,np.nan,round(r.maglim,3)))
    elif r.kind=='ztf_candidate': ph.append((nm,r.diaObjectId,'ZTF','alert detection (difference image, magpsf)',r.mjd,r.band,round(r.magpsf if pd.notna(r.magpsf) else r.mag,3),round(r.magerr,3) if pd.notna(r.magerr) else np.nan,np.nan))
    else: ph.append((nm,r.diaObjectId,'Rubin LSST','alert diaSource (difference image)',r.mjd,r.band,round(r.mag,3),round(r.magerr,4),np.nan))
P=pd.DataFrame(ph,columns=['name','rubin_diaObjectId','survey','measurement','mjd','band','mag','mag_err','limit_mag']).sort_values(['name','mjd'])
P.to_csv(f'{out}/photometry.csv',index=False)
cat=s[['coord_name','diaObjectId','ra','dec','l','b','ztf_ids','rubin_peak','ztf_peak','rubin_template','ztf_outburst_groups','ztf_years','rubin_first','rubin_last']].copy()
seasons=P[(P.survey=='ZTF')&P.mag.notna()].assign(yr=lambda x:np.floor((x.mjd-51544.5)/365.25+2000).astype(int)).groupby('name').yr.apply(lambda y:' '.join(map(str,sorted(set(y)))))
cat['ztf_outburst_seasons']=cat.coord_name.map(seasons)
cat['n_ztf_detections']=cat.coord_name.map(P[(P.survey=='ZTF')&P.mag.notna()].groupby('name').size())
cat['n_rubin_detections']=cat.coord_name.map(P[P.survey=='Rubin LSST'].groupby('name').size())
cat['gaia_dr3']=['4079415673575926912 (G=20.428, BP-RP=0.843, sep 0.05")','','','','','']
cat['tns']='none'; cat['vsx']='none within 60"'; cat['simbad']='none within 15"'
cat=cat.rename(columns={'coord_name':'name','diaObjectId':'rubin_diaObjectId','ra':'ra_deg','dec':'dec_deg','l':'gal_l','b':'gal_b','ztf_ids':'ztf_object_ids','rubin_template':'rubin_template_mag'})
cat.to_csv(f'{out}/catalog.csv',index=False)
lead=P[P.name==cat.name.iloc[0]]
ser=[]
for lab,sel,col in [('ZTF g (alert detections)',(lead.survey=='ZTF')&(lead.band=='g')&lead.mag.notna(),'mag'),('ZTF r (alert detections)',(lead.survey=='ZTF')&(lead.band=='R')&lead.mag.notna(),'mag'),('Rubin r (alert detections)',(lead.survey=='Rubin LSST'),'mag'),('ZTF 5-sigma limits (no detection)',lead.limit_mag.notna(),'limit_mag')]:
    q=lead[sel]; pts=[[float(a),float(b)]+([float(e)] if col=='mag' and pd.notna(e) else []) for a,b,e in zip(q.mjd,q[col],q.mag_err)]
    ser.append({'label':lab,'points':pts})
json.dump(ser,open(f'{out}/lead_series.json','w'))
print(cat.to_string()); print(len(P),'photometry rows'); print([ (x['label'],len(x['points'])) for x in ser])
