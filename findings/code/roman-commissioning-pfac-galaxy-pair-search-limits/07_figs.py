import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
os.makedirs('work/muse_galaxypairs/figs',exist_ok=True)
def towebp(png,webp,q=85):
    im=Image.open(png).convert('RGB'); im.save(webp,quality=q,method=6)
# Fig1: theta vs dzU scatter coloured by rproj, primary box
df=pd.read_parquet('work/muse_galaxypairs/pairs_P21.parquet')
fig,ax=plt.subplots(figsize=(7,5))
sub=df[df.theta<40]
sc=ax.scatter(sub.theta,sub.dzU,c=sub.rproj_kpc,s=8,cmap='viridis',vmin=0,vmax=200)
ax.axhline(2,color='r',ls='--',label='primary dz<=2U'); ax.axvline(20,color='r',ls='--',label='primary theta<=20as'); ax.axvline(1.5,color='gray',ls=':')
ax.set_xlim(0,40); ax.set_ylim(0,4); ax.set_xlabel('theta (arcsec)'); ax.set_ylabel('|dz| / U,  U=0.086(1+zmean)')
ax.set_title('P21 pairs (N=2431): real pairs, primary box dashed'); ax.legend(fontsize=8); fig.colorbar(sc,label='r_proj kpc')
fig.tight_layout(); fig.savefig('work/muse_galaxypairs/figs/fig_theta_dz.png',dpi=150); plt.close(fig); towebp('work/muse_galaxypairs/figs/fig_theta_dz.png','work/muse_galaxypairs/figs/fig_theta_dz.webp')
# Fig2: real vs C1 by theta bin (dz<=2U, theta<40 plus primary)
res=json.load(open('work/muse_galaxypairs/pair_summary.json'))
G=pd.read_csv('work/muse_galaxypairs/grid_vs_C1.csv')
fig,axes=plt.subplots(1,2,figsize=(10,4))
p21=G[(G.tier=='P21')]
for ax,dzs,label in [(axes[0],['0-1U'],'dz 0-1U'),(axes[1],['0-1U','1-2U'],'dz<=2U')]:
    s=p21[p21.dz.isin(dzs)].groupby('theta',sort=False)[['real','C1_mean']].sum()
    # order by theta lower bound
    order=['1.5-3','3-5','5-10','10-20','20-40']; s=s.reindex(order)
    x=np.arange(len(order)); w=0.35
    ax.bar(x-w/2,s.real,w,label='real'); ax.bar(x+w/2,s.C1_mean,w,label='randomised-z mean')
    ax.set_xticks(x,order); ax.set_xlabel('theta bin (arcsec)'); ax.set_title(label); ax.legend(fontsize=8)
axes[0].set_ylabel('pairs (P21)')
fig.suptitle('Real vs randomised-z control (C1, 200 permutations) by separation')
fig.tight_layout(); fig.savefig('work/muse_galaxypairs/figs/fig_real_vs_C1.png',dpi=150); plt.close(fig); towebp('work/muse_galaxypairs/figs/fig_real_vs_C1.png','work/muse_galaxypairs/figs/fig_real_vs_C1.webp')
print('figs done')
for f in ['fig_theta_dz.webp','fig_real_vs_C1.webp']:
    print(f, os.path.getsize(f'work/muse_galaxypairs/figs/{f}'))
