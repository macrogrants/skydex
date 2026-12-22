from trajectory import *
import json
def run():
 m=mpc(open('2025VN47.mpc'))
 p=pd.read_csv('red.csv')
 p=p[p.used].sort_values('mjd').reset_index(drop=True)
 df=pd.concat([m,p.reindex(columns=m.columns)],ignore_index=True)
 tt=Time(df.mjd.values,format='mjd')
 df['night']=[q[:10] for q in tt.utc.isot]
 counts=df.groupby('night').site.transform('size').values
 sig=np.where(df.site=='W84',.15,.08)*np.sqrt(counts)
 a0=start('2025VN47')
 seed=np.array(json.load(open('states.json'))['seed'])
 ref=np.array(json.load(open('states.json'))['reference'])
 old=p[p.mjd<58000]
 print('test of 2014/15 against later years',flush=True)
 rt=residuals(old,seed)
 print('arc days',np.ptp(df.mjd.to_numpy()),'epochs',len(df),'early median/max',np.median(norm(rt)),norm(rt).max(),'N',len(old))
 print('no correction median',np.median(norm(residuals(old,ref))))
 print('motion',((old.ra.values[7]-old.ra.values[0])*np.cos(np.deg2rad(old.dec.values[0]))*3600),(old.dec.values[7]-old.dec.values[0])*3600)
 delta=residuals(old,seed)
 print('predicted motion residual 2014',delta[7]-delta[0])
 nn=pd.read_csv('forced.csv')
 for yr in ['c4d_14','c4d_15','c4d_1']:
  Z=nn[[i for i in nn.columns if i.startswith(yr) and i[:6] in ('c4d_14','c4d_15')]].clip(-6,6)
  med=Z.median(axis=1)
  print(yr,'paths',Z.shape,med[0],med[1:].max(),(med[1:]>=med[0]).sum())
 day=df.mjd.to_numpy()
 stats={}
 for key,mask in [('combined',day>0),('rubin',df.site=='X05'),('decam',df.site=='W84'),('post2016',day>57800)]:
  mask=np.asarray(mask)
  st,cv=fit(df[mask],a0 if key=='rubin' else seed,sig=sig[mask])
  residual=residuals(df,st)
  els=elements(st);rng=np.random.default_rng(20261222)
  draws=np.array([elements(ss) for ss in rng.multivariate_normal(st,cv,2000)])
  print(key,np.round(els,6),np.std(draws,0).round(6),'per axis',np.sqrt(np.mean(residual[mask]**2)),flush=True)
  print('max radial',np.max(norm(residual[mask])), 'held-out median & max', (np.median(norm(residual[~mask])),np.max(norm(residual[~mask]))) if not mask.all() else None)
  stats[key]=dict(state=st.tolist(),elements=els.tolist(),uncertainty=np.std(draws,0).tolist(),rms=float(np.sqrt(np.mean(residual[mask]**2))))
  df[key+'_east']=residual[:,0];df[key+'_north']=residual[:,1]
 df['error']=sig
 df.to_csv('fit.csv',index=False,float_format='%.12g')
 Path('stats.json').write_text(json.dumps(stats,indent=2)+'\n')
if __name__=='__main__':run()
