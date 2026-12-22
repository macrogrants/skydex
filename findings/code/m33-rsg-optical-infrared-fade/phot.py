from ircheck import *
def delta(g):
    h=g.set_index('season')
    v=h[['W1','W2','color','east','north']]
    def med(iv):return v.reindex(iv).median()
    base=med(range(8,14));late=med(range(18,22))
    return pd.concat([base.add_prefix('base_'),(late-base).add_prefix('late_'),(med([21])-med([9,11,13])).add_prefix('last_'),(med([21])-base).add_prefix('end_')])
def clean(t):
    return t[(t.ph_qual.str[:2]=='AA') & (t.cc_flags.str[:2]=='00') & (t.qual_frame>0) & (t.w1sigmpro<=.15) & (t.w2sigmpro<=.15)].copy()
def summarize(b):
    b=b.copy();b['c']=b.w1mpro-b.w2mpro
    return b.groupby('season').agg(n=('mjd','size'),mjd=('mjd','median'),W1=('w1mpro','median'),W2=('w2mpro','median'),color=('c','median'),east=('x','median'),north=('y','median'),chi1=('w1rchi2','median'),chi2=('w2rchi2','median')).reset_index()
def ir():
    t=readir('field-m33')
    t['x']=(t.ra-23.29445833)*3600*np.cos(np.deg2rad(30.45408333)); t['y']=(t.dec-30.45408333)*3600
    f=clean(t)
    xy=f[['x','y']].to_numpy();tree=cKDTree(xy)
    den=tree.query_ball_point(xy,1,return_length=True)
    coords=[np.zeros(2)]
    for j in np.argsort(-den,kind='stable'):
        if den[j]<30:break
        pt=xy[j]
        if np.linalg.norm(np.array(coords)-pt,axis=1).min()<6: continue
        p=np.median(xy[tree.query_ball_point(pt,2)],axis=0)
        if np.linalg.norm(np.array(coords)-p,axis=1).min()>=6: coords.append(p)
    tables=[];changes=[]
    for j,p in enumerate(coords):
        src=f.iloc[tree.query_ball_point(p,2)].sort_values('mjd').copy()
        src.x-=p[0];src.y-=p[1]
        if j==0:
            src.to_csv('results/clean_m33.csv',index=False)
            for key,test in dict(normal=src,inner=src[src.dist<1],moon=src[(src.moon_masked.str[:2]=='00')&(src.qual_frame==10)],loose=t[t.dist<=2]).items():
                a=summarize(test);print(key,len(test),delta(a).round(4).to_dict())
                if key=='normal':print(a.round(3).to_string(index=False))
        a=summarize(src);a['id']=j;a['x']=p[0];a['y']=p[1]
        tables.append(a)
        b=a[a.n>=4]
        if b.season.between(8,13).sum()>=4 and b.season.between(18,21).sum()>=3 and (b.season==21).any() and b.season.isin([9,11,13]).sum()>=2:
            changes.append(dict(id=j,x=p[0],y=p[1],**delta(b)))
    pd.concat(tables).to_csv('results/infrared.csv',index=False,float_format='%.6f')
    v=pd.DataFrame(changes);v.to_csv('results/changes.csv',index=False,float_format='%.6f')
    print(len(coords),len(v)); main=v.iloc[0]
    for comp in (v[1:],v.iloc[1:][abs(v.iloc[1:].base_W1-main.base_W1)<1]):
        print('comp',len(comp))
        for k in ['late','last','end']:
            cols=[k+'_'+b for b in ['W1','W2','color']]
            print(k,comp[cols].median().round(4).to_list(),(comp[cols]>=main[cols]).sum().to_list(),(comp[cols[:2]]>=main[cols[:2]]).all(axis=1).sum())
    ps=pd.read_csv('input/m33-psdet.csv')
    ps=ps[(ps.objID==144540232944595482)&(ps.psfFlux>0)&(ps.psfQfPerfect>.9)].copy()
    ps['mag']=8.90-2.5*np.log10(ps.psfFlux)
    print(ps.groupby('filterID').agg({'obsTime':['min','max'],'mag':['min','median','max','size']}).round(3))
    ps.to_csv('results/ps1.csv',index=False)
if __name__=='__main__':ir()
