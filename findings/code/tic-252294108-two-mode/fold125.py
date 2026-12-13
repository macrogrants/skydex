from mix125 import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json
f=[2.61314638,3.56055533];u,v=f
freq=[u,v,2*u,2*v,u+v,v-u]
rows=list(csv.DictReader(open('125.csv')))
fig,axes=plt.subplots(1,3,figsize=(12,4),layout='constrained')
points=[]
for b in ['zr','zg','zi']:
 a={r['expid']:(float(r['hjd'])-2459000,float(r['mag'])) for r in rows if r['filtercode']==b and int(r['catflags'])==0 and float(r['magerr'])<.08}
 t,y=np.array(list(a.values())).T
 flux=10**(-.4*(y-np.median(y)))
 E,A=regression(t,flux,freq)
 print(b,len(t),'flux amps',A,'resid',E.std(),'one only',*[regression(t,flux,[s,2*s])[0].std() for s in f])
 if b!='zr':continue
 for ax,j,col,lab in zip(axes,[0,1,4],['#176459','#31558d','#ad4825'],['Longer cycle','Shorter cycle','Sum frequency']):
  phase=t*freq[j]%1
  sig=regression(t,flux,[w for w in freq if w!=freq[j]])[0]
  ax.scatter(phase,sig,s=5,alpha=.19,color=col)
  ps=[]
  for k in range(24):
   a=sig[(phase*24).astype(int)==k]
   ps.append([(k+.5)/24,float(np.mean(a)),float(np.std(a)/len(a)**.5)])
  points.append(ps)
  ax.errorbar(*np.array(ps).T,fmt='o',ms=4,color=col,ecolor='k')
  ax.set_title(lab+'   %.5f d'%(1/freq[j]),fontsize=11);ax.set_xlabel('Phase');ax.spines[['right','top']].set_visible(False)
  ax.axhline(0,lw=.6,color='grey');ax.set_xlim(0,1)
axes[0].set_ylabel('Residual flux / median flux')
fig.suptitle('ZTF J045502.72+550802.2    |    955 r-band measurements',fontsize=14)
fig.savefig('cycles.png',dpi=135)
Path('fold125.json').write_text(json.dumps(points))
