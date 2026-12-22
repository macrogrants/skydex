"""Offline replay of the Kwon follow-up. See README.md for units, cuts and inputs."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import binomtest
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter
from matplotlib.lines import Line2D
from PIL import Image
import io

root=Path(__file__).resolve().parent
out=root.parents[1]/'assets'/root.name
out.mkdir(exist_ok=True,parents=True)
tab=pd.read_csv(root/'audit_sample.csv',dtype={'desi_targetid':str,'desi_strict_id':str})
assert len(tab)==486 and tab.agc.is_unique
x=tab[tab.Q==0].sort_values('pair').reset_index(drop=True)
c=tab[tab.Q==-1].sort_values('pair').reset_index(drop=True)
assert len(x)==len(c)==142 and x.agc.eq(c.pair).all() and x.maxdiff.eq(c.maxdiff).all()
assert (x.fid.fillna(0)==x.t3.fillna(0)).all()
assert x.other_ctl.is_unique and x.other_ctl_hit.isin([0,1]).all()
for t in (x,c):
 assert ((t.DR2_ra==t.ra)&(t.DR2_dec==t.dec)).equals(t.sep==0)
 assert (t.dv.dropna().abs()<=100).all() and (t.sep.dropna()<=180).all()
 assert (t.local>=0).all()
assert x.loc[x.agc==322753,'DR1_relaxed'].notna().all() and x.loc[x.agc==322753,'fid'].notna().all()
assert len(x[x.DR2_relaxed.notna() & x.DR2_relaxed.duplicated()])==1
assert tab[tab.Q>=0].shape[0]==344
# Compute matching balance from source columns, separately from the construction costs.
def angle(a,b):
 dx=np.radians(a.ra-b.ra)/2
 dy=np.radians(a.dec-b.dec)/2
 return np.degrees(2*np.arcsin(np.sqrt(np.sin(dy)**2+np.cos(np.radians(a.dec))*np.cos(np.radians(b.dec))*np.sin(dx)**2)))
terms=[angle(x,c)/5,(x.cz-c.cz).abs()/1500]
for key,ratio in [('snr',1.2),('width',1.4),('flux',1.4)]:terms.append(abs(np.log(x[key]/c[key]))/np.log(ratio))
assert np.allclose(np.max(terms,axis=0),x.maxdiff)
print('Median absolute pair differences, sky deg and cz km/s',angle(x,c).median(),(x.cz-c.cz).abs().median())
for k in ['snr','cz','width','flux','local','near_rms']:
 print(k,'candidate and control medians',x[k].median(),c[k].median())
for survey in ['desi','sdss']:
 for j in ['strict_id','targetid']: print(survey,j,'matches',x[survey+'_'+j].count(),c[survey+'_'+j].count())
print('Q counts, reciprocal and exact position matches')
print(tab.groupby('Q').agg(n=('Q','size'),matches=('fid','count'),ties=('sep',lambda a:(a==0).sum())))
print('Shifted hits',x.filter(regex='^shift').sum().sum(),c.filter(regex='^shift').sum().sum(),'of',8*len(x))
print('Distinct DR2 IDs under 300 km/s',x.DR2_relaxed.nunique(),c.DR2_relaxed.nunique())
rows=[]
u=x.fid.notna()
v=c.fid.notna()
def report(label,choose=x.Q.eq(0),a=u,b=v):
 a=a[choose];b=b[choose]
 both=int((a&b).sum());nx=int((a&~b).sum());nc=int((~a&b).sum())
 r=dict(test=label,pairs=len(a),candidate=int(a.sum()),control=int(b.sum()),both=both,candidate_only=nx,control_only=nc,gap_pp=round(100*(nc-nx)/len(a),2))
 rows.append(r)
report('Primary')
report('Tighter matching',x.maxdiff<=1)
report('Published Table 3',a=x.t3.notna(),b=c.t3.notna())
report('Any DR2 within 3 arcmin and 300 km/s',a=x.DR2_relaxed.notna(),b=c.DR2_relaxed.notna())
report('Any DR1 within 3 arcmin and 300 km/s',a=x.DR1_relaxed.notna(),b=c.DR1_relaxed.notna())
report('At least one local DR2 source',(x.local>0)&(c.local>0))
report('At least five local DR2 sources',(x.local>=5)&(c.local>=5))
report('Neighbor within 500 km/s',(x.local_v>0)&(c.local_v>0))
report('Outside 22–23 h',~(x.ra.between(330,345)|c.ra.between(330,345)))
report('Six arcmin box each side',a=x.box6.eq(1),b=c.box6.eq(1))
report('No spectrum within 3 arcmin and 300 km/s',c.desi_targetid.isna()&c.sdss_targetid.isna())
report('Rematch without spectroscopy',b=x.other_ctl_hit.eq(1))
report('Tight rematch without spectroscopy',x.other_costmax<=1,b=x.other_ctl_hit.eq(1))
report('Distinct positions only',a=x.sep.gt(0),b=c.sep.gt(0))
report('Both S/N below 8',(x.snr<8)&(c.snr<8))
report('Both S/N at least 10',(x.snr>=10)&(c.snr>=10))
results=pd.DataFrame(rows)
print(results.to_string(index=False))
results.to_csv(root/'counts.csv',index=False)
print('Exact two-sided discordance test, assuming exchangeability',binomtest(rows[0]['candidate_only'],rows[0]['candidate_only']+rows[0]['control_only']).pvalue)
# Cluster on the candidate's fixed 15-degree RA bin. Paired rates use a ratio of totals.
delta=v.astype(int)-u.astype(int)
g=delta.groupby((x.ra//15).astype(int)).agg(['sum','size']).values
ix=np.random.default_rng(20261222).integers(len(g),size=(20000,len(g)))
bt=g[ix].sum(axis=1)
print('RA bins and 95% block interval for gap in points',len(g),np.percentile(100*bt[:,0]/bt[:,1],[2.5,97.5]))
leave=100*(delta.sum()-g[:,0])/(len(delta)-g[:,1])
print('Omit each RA bin in turn',min(leave),max(leave))
# Five starless-halo candidates in the 2026 Skydex ALFALFA/Legacy catalog, by AGC identifier.
five=x[x.agc.isin([198513,208312,219134,228065,219809])]
assert len(five)==5
print(five[['agc','cz','snr','width','local','fid','sep','dv','f_W_50','box6']].to_string(index=False))
print('Two Apertif checks',x[x.agc.isin([311353,311323])][['agc','fid','sep','dv','box6']].to_string(index=False))
print('Candidate median absolute velocity difference km/s',x.dv.abs().median())
# Plot the paired selection alongside four checks, using common within-row denominators.
fig=plt.figure(figsize=(10.7,6.45),dpi=165,facecolor='white')
ink='#162c44';teal='#006965';orange='#a34914';muted='#456177'
ax=fig.add_axes([.34,.16,.585,.61])
fig.text(.039,.91,'Fewer dark galaxy candidates appear in FASHI DR2',weight='bold',size=19,color=ink)
fig.text(.04,.852,'Fraction of ALFALFA sources with a reciprocal radio match within 3 arcmin and 100 km/s',size=12,color=muted)
labels=['Full matched sample','Tighter control matching','Local radio coverage¹','Rematched controls²','Both sources below S/N 8','Both sources at S/N 10 or above']
sub=results.iloc[[0,1,6,11,14,15]]
for i,(label,r) in enumerate(zip(labels,sub.itertuples())):
 y=5-i
 x1,x2=r.candidate/r.pairs,r.control/r.pairs
 ax.plot([x1,x2],[y,y],color='#b7c9d6',lw=3,zorder=1)
 for val,col,mkr in [(x1,teal,'o'),(x2,orange,'s')]:ax.scatter(val,y,s=84,c=col,marker=mkr,zorder=3,edgecolor='white',lw=1)
 ax.text(x1-.025,y,f'{r.candidate}/{r.pairs}',va='center',ha='right',color=teal,weight='bold',fontsize=10.7)
 ax.text(x2+.025,y,f'{r.control}/{r.pairs}',va='center',ha='left',color=orange,weight='bold',fontsize=10.7)
 ax.text(-.04,y,label,ha='right',va='center',color=ink,fontsize=11.3,weight='bold' if i==0 else 'normal')
ax.set_xlim(0,1.1);ax.set_ylim(-.52,5.52);ax.set_yticks([]);ax.set_xticks([0,.2,.4,.6,.8,1]);ax.xaxis.set_major_formatter(PercentFormatter(1));ax.grid(axis='x',color='#dfe7ed');ax.tick_params(length=0,colors=muted,pad=7)
for spine in ax.spines.values():spine.set_visible(False)
ax.legend(handles=[Line2D([0],[0],color=c,marker=m,linestyle='',label=l,markersize=9) for c,m,l in [(teal,'o','Kwon et al. candidates'),(orange,'s','Controls with optical positions')]],ncols=2,loc='lower center',bbox_to_anchor=(.46,.99),frameon=False,fontsize=11,labelcolor=ink)
fig.text(.04,.055,'¹ At least five other FASHI entries 6–30 arcmin from each source.   ² No nearby, velocity-matched SDSS or DESI spectrum.',color=muted,size=9.7)
b=io.BytesIO();fig.savefig(b,format='png');plt.close(fig);b.seek(0)
Image.open(b).convert('RGB').quantize(colors=160).save(out/'recovery.png',optimize=True)
