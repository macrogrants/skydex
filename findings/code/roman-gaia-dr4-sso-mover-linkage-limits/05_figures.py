import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
tr=pd.read_csv('work/muse_gaiadr4sso/tracklets.csv')
lk=pd.read_csv('work/muse_gaiadr4sso/linkage_by_tracklet.csv')
# Fig1 sky maps by program group (SSO obs in real cones, subsampled; tracklets starred)
groups={'1049 COSMOS':[1049],'1020 ecliptic stares':[1020],'1083 ecliptic stare':[1083]}
fig,axes=plt.subplots(1,3,figsize=(13,4.2))
for ax,(title,progs) in zip(axes,groups.items()):
    sub=tr[tr.prog.isin(progs)]
    for _,t in sub.iterrows():
        p=f'work/muse_gaiadr4sso/queries/cone_real_{t.id}.csv'
        try: d=pd.read_csv(p,usecols=['ra','dec'])
        except Exception: continue
        if len(d)>1200: d=d.sample(1200,random_state=1)
        ax.scatter(d.ra,d.dec,s=1,alpha=0.25,color='0.55')
    ax.scatter(sub.ra_deg,sub.dec_deg,marker='*',s=150,color='crimson',edgecolor='k',linewidth=0.4,zorder=5,label='Roman tracklet (mid pos)')
    for _,t in sub.iterrows():
        ax.annotate(t.id,(t.ra_deg,t.dec_deg),fontsize=5,xytext=(2,2),textcoords='offset points')
    ax.set_title(title,fontsize=10); ax.set_xlabel('RA deg'); ax.set_ylabel('Dec deg')
    ax.invert_xaxis(); ax.grid(alpha=0.25)
from matplotlib.lines import Line2D
axes[0].legend(handles=[Line2D([],[],marker='.',color='0.55',ls='',markersize=4,label='Gaia DR4 SSO obs (cone sample)'),
                        Line2D([],[],marker='*',color='crimson',ls='',markersize=10,label='Roman tracklet (mid pos)')],fontsize=7)
fig.suptitle('Gaia DR4 SSO observations (2014-2020) in 0.5-deg cones at Roman mover tracklets (2026)',fontsize=11)
fig.tight_layout(rect=[0,0,1,0.93])
fig.savefig('work/muse_gaiadr4sso/fig_skymap.png',dpi=85)
plt.close(fig)
# Fig2 counts real vs ctrl + epoch gap
fig,axes=plt.subplots(1,2,figsize=(13,4.4),gridspec_kw={'width_ratios':[1.5,1]})
x=np.arange(len(lk)); w=0.38
axes[0].bar(x-w/2,lk.real_n_src.fillna(0),w,label='real cone distinct SSO sources')
axes[0].bar(x+w/2,lk.ctrl_n_src.fillna(0),w,label='control (+1deg dec) distinct SSO sources')
axes[0].set_xticks(x); axes[0].set_xticklabels(lk.id,rotation=90,fontsize=6)
axes[0].set_ylabel('distinct DR4 SSO source_id in 0.5-deg cone'); axes[0].set_title('SSO census in tracklet cones: real vs shifted control'); axes[0].legend(fontsize=8); axes[0].grid(alpha=0.25,axis='y')
epochs=[]
for _,t in tr.iterrows():
    p=f'work/muse_gaiadr4sso/queries/cone_real_{t.id}.csv'
    try: d=pd.read_csv(p,usecols=['epoch_utc'])
    except Exception: continue
    if len(d)>3000: d=d.sample(3000,random_state=1)
    epochs.append(d.epoch_utc.values+55197.0)
e=np.concatenate(epochs) if epochs else np.array([])
axes[1].hist(e,bins=45,color='0.55')
axes[1].axvline(61298,color='crimson',lw=2,label='Roman tracklet epochs 2026-09..12 (no DR4 obs there)')
axes[1].axvline(61390,color='crimson',lw=2)
axes[1].set_xlabel('MJD (epoch_utc + 55197)'); axes[1].set_ylabel('SSO obs (cone sample)')
axes[1].set_title('Epoch gap: DR4 SSO obs end 2020-01-20'); axes[1].legend(fontsize=8); axes[1].grid(alpha=0.25,axis='y')
fig.tight_layout(); fig.savefig('work/muse_gaiadr4sso/fig_counts_epochs.png',dpi=90); plt.close(fig)
print('figs written')
for f in ('fig_skymap.png','fig_counts_epochs.png'):
    import os as o; print(f,o.path.getsize('work/muse_gaiadr4sso/'+f))
