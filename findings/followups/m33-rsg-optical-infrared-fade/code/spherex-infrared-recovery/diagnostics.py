import pandas as pd,numpy as np
from pathlib import Path
def run():
    d=pd.read_csv('changes.csv');s=pd.read_csv('stars.csv').set_index('star')
    d=d[d.d<=5].copy()
    ap=pd.read_csv('apertures.csv')
    ff=pd.read_csv('flux.csv').merge(ap)
    u=ff[(ff.flux>8*ff.stat)&(ff.star.map(s.r)>30)]
    u=u.groupby('file')[['east','north']].median().rename(columns={'east':'e0','north':'n0'})
    fg=ff.query('star==0').join(u,on='file')
    fg['e']=fg.east-fg.e0;fg['n']=fg.north-fg.n0
    fg['r']=np.hypot(fg.e,fg.n)
    print(fg.groupby('passid')[['east','north','e','n','r']].median())
    fg[['file','wave','passid','angle','east','north','e0','n0','e','n','r']].to_csv('positions.csv',index=False,float_format='%.7g')
    for i in (1,2):
        d=d.merge(ap[['star','file','ap']].rename(columns={'file':f'file{i}','ap':f'ap{i}'}),how='left')
    d['apchg']=-2.5*np.log10((d.ap2/d.ap1).where((d.ap1>0)&(d.ap2>0)))
    d['apdiff']=d.apchg-d.pair.map(d[d.ctrl].groupby('pair').apchg.median())
    d['bright']=d.star.map(s.k)<14.5
    d['color']=((d.star.map(s.j)-d.star.map(s.k))-1.174).abs()<.3
    d['bri']=d.raw-d.pair.map(d[d.ctrl&d.bright].groupby('pair').raw.median())
    d['col']=d.raw-d.pair.map(d[d.ctrl&d.color].groupby('pair').raw.median())
    d['phase']=np.hypot((d.dx1-d.dx2+.5)%1-.5,(d.dy1-d.dy2+.5)%1-.5)
    d['phase2']=np.hypot((d.dx1+d.dx2+.5)%1-.5,(d.dy1+d.dy2+.5)%1-.5)
    out=[]
    for (det,i,j),g in d.groupby(['d','i','j']):
        t=g[g.star==0].sort_values('wave')
        if t.empty:continue
        r=t[t.phase<.4] if (i,j)==(0,2) else t[t.phase2<.4]
        ctr=g[g.pair.isin(t.pair)&g.ctrl]
        a=g[g.pair.isin(t.pair)&(g.star==1)]
        v=ctr.groupby('pair').agg(b=('bright','sum'),c=('color','sum'))
        out.append(dict(d=det,i=i,j=j,n=len(t),ap=t.apdiff.median() if det==1 else np.nan,nap=t.apdiff.count(),phase=r['diff'].median(),nphase=len(r),bri=t.bri.median(),nb=v.b.median(),color=t.col.median(),ncolor=v.c.median(),neigh=a['diff'].median(),nnear=len(a),left=t['diff'].iloc[::2].median(),right=t['diff'].iloc[1::2].median(),day1=t.groupby('day1')['diff'].median().median(),day2=t.groupby('day2')['diff'].median().median()))
    out=pd.DataFrame(out);print(out.round(3).to_string(index=False))
    out.to_csv('sensitivity.csv',index=False,float_format='%.7g')
    q=d.query('star==0')
    q[['file1','file2','i','j','d','wave','delta','f1','f2','raw','diff','alt','nc','apdiff','bri','col','phase','phase2']].to_csv('target.csv',index=False,float_format='%.7g')
if __name__=='__main__':run()
