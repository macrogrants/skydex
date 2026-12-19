import io,numpy as np,pandas as pd
import requests,pathlib
F=pathlib.Path(__file__).resolve().parent/'similar_hot_stars_rvs.csv'
def q(s): return requests.post('https://gea.esac.esa.int/tap-server/tap/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=s),timeout=180).text
s=q("select top 3000 source_id,rv_nb_transits,rv_uwe,rv_uwe_robust,rv_std_dev,rv_mad,rv_amplitude,rv_mean_of_errors,rv_chisq_pvalue,rv_median,rv_min,rv_max from gaiadr4.all_source_rvs where grvs_mag between 11.5 and 12.0 and rv_template_teff between 8500 and 9500 and rv_nb_transits between 7 and 15 and radial_velocity_single_is_valid='true'")
d=pd.read_csv(io.StringIO(s)); d.to_csv(F,index=False,float_format='%.4g') if len(d)>5 else None; print(len(d),'similar hot stars')
if len(d)<5: print(s[:800]); raise SystemExit
print(d.describe(percentiles=[.1,.5,.75,.9,.95]).T.iloc[1:].round(2).to_string())
t=dict(rv_uwe=3.824,rv_std_dev=51.89,rv_mad=18.86,rv_amplitude=172.6)
for k,v in t.items(): print(f'{k}: ours {v}; fraction of similar stars at least this high {np.mean(d[k]>=v):.3f}')
far=np.maximum(d.rv_max-d.rv_median,d.rv_median-d.rv_min); print('fraction with a point >150 km/s off median: %.3f'%np.mean(far>150),' >100: %.3f'%np.mean(far>100))
