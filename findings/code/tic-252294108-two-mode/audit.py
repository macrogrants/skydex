from predict import *
from scipy.optimize import least_squares
import json
# Fit six-term model in each band, with a second pair of mirror frequencies for simple amplitude modulation
def diagnostic(b):
 t,Y=readz(b)
 def solve(t,y):
  def fun(f):
   M=np.exp(2j*np.pi*np.outer(t,modes@f))
   D=np.column_stack([np.ones(len(t)),M.real,M.imag])
   return y-D@np.linalg.lstsq(D,y,rcond=None)[0]
  return least_squares(fun,[u,v],max_nfev=12).x
 f=solve(t,Y)
 # delete successive 180 day blocks, includes correlation and changing cadence
 block=np.floor((t-t.min())/180)
 jk=np.array([solve(t[block!=k],Y[block!=k]) for k in np.unique(block)])
 def values(a):return np.column_stack([1/a[:,0],1/a[:,1],a[:,0]/a[:,1]])
 print(b,'P and ratio',values(f[None,:]),'jackknife',values(jk).std(0)*np.sqrt(len(jk)-1))
 F=np.r_[modes@f,2*f[0]-f[1],2*f[1]-f[0],2*f[0]+f[1],2*f[1]+f[0]]
 M=np.exp(2j*np.pi*np.outer(t,F));D=np.column_stack([np.ones(len(t)),M.real,M.imag])
 c=np.linalg.lstsq(D,Y,rcond=None)[0];A=np.hypot(*c[1:].reshape(2,-1))
 print('amps long short harmonics sum diff mirrors high sums',A)
 # additive two-source null. keep both main signals and harmonics. fit independently in disjoint nights
 N=np.column_stack([np.ones(len(t)),M[:,:4].real,M[:,:4].imag])
 z=N@np.linalg.lstsq(N,Y,rcond=None)[0];r=Y-z
 # block sign flips destroy stable cross terms but preserve observed within-night scatter
 nights,idx=np.unique(np.floor(t),return_inverse=True)
 rng=np.random.default_rng(459);pinv=np.linalg.pinv(D)[[5,15]]
 mock=pinv@(z[:,None]+r[:,None]*rng.choice([-1.,1.],(len(nights),5000))[idx])
 a=np.linalg.norm(mock,axis=0)
 print(len(nights),'night blocks. observed sum, max mock, count >=',A[4],max(a),np.sum(a>=A[4]))
for b in ['zr','zg']:diagnostic(b)
g=pd.read_csv('many.csv')
assert len(g)==g.source_id.nunique()==pd.read_csv('number.csv').n.iloc[0]==8524
assert 273558531649424128 not in set(g.source_id)
g=g[g.best_classification=='RRd']
print('Gaia RRd',len(g),g.pf.min(),g.p1_o.min())
rows=[]
for p in sorted(Path('.').glob('*RRd.dat')):
 for l in p.read_text().splitlines():
  if not l.strip():continue
  x=l.split();long=float(x[11]);ratio=float(x[3])/long
  rows.append([x[0],long,ratio,'aRRd' if 'aRRd' in p.name else 'RRd',np.hypot((long-1/u)/.01,(ratio-u/v)/.001)])
o=pd.DataFrame(rows,columns='id long ratio label scaled_distance'.split()).sort_values('scaled_distance')
print(o.groupby('label').size());print(o.head(5).to_string(index=False));o.to_csv('analogues.csv',index=False)
fig,ax=plt.subplots(figsize=(8,4.6),layout='constrained')
ax.scatter(g.pf,g.p1_o/g.pf,c='#98a9bf',s=7,alpha=.5,label='Gaia DR4 RRd')
for k,c,lab in [('RRd','#12655c','OGLE RRd'),('aRRd','#b85a23','OGLE anomalous RRd')]:
 d=o[o.label==k];ax.scatter(d.long,d.ratio,s=17,color=c,alpha=.8,label=lab)
ax.scatter(1/u,u/v,s=210,c='#ffce52',marker='*',edgecolor='black',zorder=7)
ax.annotate('TIC 252294108',(1/u,u/v),(.337,.743),arrowprops=dict(arrowstyle='->'),weight='bold')
ax.set(xlim=(.33,.578),ylim=(.722,.754),xlabel='Longer period (days)',ylabel='Shorter / longer period')
ax.set_title('Two-period RR Lyrae stars   |   Galactic disk and bulge comparison',loc='left',pad=12)
ax.spines[['right','top']].set_visible(False);ax.legend(loc='lower right',frameon=True,framealpha=1)
fig.savefig('petersen.png',dpi=140)
for block in Path('zhang_all.tsv').read_text().split('#Table')[1:]:
 lines=[x for x in block.splitlines() if x.strip() and x.strip()[0].isdigit()]
 print(block.splitlines()[0],len(lines),[x for x in lines if '273558531649424128' in x])

