"""Single-band selections yield many more comparison positions than the joint cut."""
from phot import *
def single(t,b):
    j=int(b)-1
    v='w'+b+'mpro'
    t=t[(t.qual_frame>0)&(t.cc_flags.str[j]=='0')&(t.ph_qual.str[j].isin(['A','B']))&(t['w'+b+'sigmpro']<=.15)]
    xy=t[['x','y']].to_numpy();tree=cKDTree(xy)
    den=tree.query_ball_point(xy,1,return_length=True)
    coords=[np.zeros(2)]
    for k in np.argsort(-den,kind='stable'):
        if den[k]<30:break
        pt=xy[k]
        if np.linalg.norm(np.array(coords)-pt,axis=1).min()<6: continue
        p=np.median(xy[tree.query_ball_point(pt,2)],axis=0)
        if np.linalg.norm(np.array(coords)-p,axis=1).min()>=6: coords.append(p)
    rows=[]
    for i,p in enumerate(coords):
        src=t.iloc[tree.query_ball_point(p,2)]
        a=src.groupby('season')[v].agg(['size','median']).reindex(range(22)); x=a['median'].where(a['size']>=4)
        first=x.loc[8:13];late=x.loc[18:21];summer=x.loc[[9,11,13]]
        if first.count()>=4 and late.count()>=3 and pd.notna(x[21]) and summer.count()>=2:
            rows.append([b,i,*p,first.median(),late.median()-first.median(),x[21]-summer.median(),*x])
    df=pd.DataFrame(rows,columns=['band','id','x','y','base','change','summer']+list('p%d'%k for k in range(22)))
    for c in [df.iloc[1:],df.iloc[1:][abs(df.iloc[1:].base-df.iloc[0].base)<=1]]:
        print(b,len(c),df.iloc[0,4:7].to_list(),c[['change','summer']].median().to_list(),(c.change>=df.change[0]).sum(),(c.summer>=df.summer[0]).sum())
    return df
if __name__=='__main__':
    t=readir('field-m33')
    t['x']=(t.ra-23.29445833)*3600*np.cos(np.deg2rad(30.45408333)); t['y']=(t.dec-30.45408333)*3600
    pd.concat([single(t,k) for k in '12']).to_csv('results/band_controls.csv',index=False,float_format='%.5f')
