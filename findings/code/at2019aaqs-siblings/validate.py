from local import *
from astropy.table import Table
import itertools
def fake(a):
 # Median of individually centred field-star profiles, add 100 microJy equivalent
 ps=[]
 for f,pos,img in a['stars']:
    im=img*(R<4)
    dx=(im*X).sum()/im.sum();dy=(im*Y).sum()/im.sum()
    ps.append(map_coordinates(im/im.sum(),[Y+17+dy,X+17+dx]))
 star=np.median(ps,axis=0)
 zp=fits.getheader(root/'data'/f"{a['pid']}.fits")['MAGZP']
 return dict(a,host=a['host']+100*10**(.4*(zp-23.9))*star/star.sum())
frames=[prep(p) for p in sorted((root/'data').glob('*.fits'))]
quiet=[a for a in frames if not a['event']]
out=[]
for a in quiet:
 fixed=fake(a)
 for b in quiet:
    if a['pid']==b['pid'] or a['field']!=b['field'] or a['filter']!=b['filter']:continue
    row=match(fixed,b)
    if row:out.append(row)
sim=pd.DataFrame(out)
sim.to_csv(root/'sim.csv',index=False)
df=pd.read_csv(root/'pairs.csv')
for name,tab in [('actual',df.query('event>0')),('fake',sim)]:
 w=tab[tab.stars>=4].groupby(['field','band','event','night','pid'])[['x','y','flux','rms']].median().reset_index()
 w.to_csv(root/(name+'.csv'),index=False)
 avg=w.groupby(['field','band','event','night'])[['x','y']].median().groupby(['field','band','event']).mean()
 print(name,len(w),avg.round(3))
 if name=='actual':
    change=avg.xs(2,level=2)-avg.xs(1,level=2)
    print('shift',change,change.mean(),np.linalg.norm(change.mean()))
 else:
    print('quiet scatter',w[['x','y']].std())
    dist=[]
    for _,part in w.groupby(['field','band']):
        for a,b in itertools.combinations(part[['x','y']].values,2):dist.append(np.linalg.norm(a-b))
    print('pair control',len(dist),np.quantile(dist,[.5,.9,1]))
