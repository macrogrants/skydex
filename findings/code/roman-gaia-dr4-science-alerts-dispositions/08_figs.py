import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import numpy as np,pandas as pd,glob,ast
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
W='work/muse_gaiadr4alert'; os.makedirs(f'{W}/results',exist_ok=True)
A=pd.read_csv(f'{W}/alerts_real.csv'); S=pd.read_csv(f'{W}/alerts_shifted.csv')
tiles=pd.read_csv(f'{W}/cone_tiles.csv'); tiles=tiles[~((tiles.prog==1018)&(tiles.ra>100))]
U=pd.read_csv(f'{W}/unknown_objects_table.csv'); R=pd.read_csv(f'{W}/roman_rows.csv')
fig,ax=plt.subplots(figsize=(7,5))
tb=tiles[tiles.prog==1054]
for _,t in tb.iterrows(): ax.add_patch(plt.Circle((t.ra,t.dec),t.rad_deg,fill=False,ec='0.7',lw=0.6))
if len(A): ax.scatter(A.ra,A.dec,marker='*',s=180,c='red',edgecolors='k',linewidths=0.4,label='real DR4 alerts (n=%d, all 1054)'%len(A),zorder=5)
S1054=S[S.prog==1054] if len(S) else S
if len(S1054): ax.scatter(S1054.ra,S1054.dec,marker='x',s=45,c='0.35',label='shifted-control alerts in 1054 cones (n=%d; +1 in 1084 not shown)'%len(S1054),zorder=4)
ax.set_aspect('equal'); ax.set_xlim(269.3,264.4); ax.set_ylim(-31.6,-26.2)
ax.set_xlabel('RA (deg)'); ax.set_ylabel('Dec (deg)'); ax.set_title('Gaia DR4 science alerts in 1054 (bulge) cones\n0 alerts in 1049/1062/1084/1018 cones (real)')
ax.legend(fontsize=8); ax.invert_xaxis(); fig.tight_layout()
fig.savefig(f'{W}/results/fig_skymap.png',dpi=140); plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(8,4.2))
rr=[]
for _,r in U.iterrows():
    d=ast.literal_eval(r.roman_med_mag) if isinstance(r.roman_med_mag,str) else {}
    if d: rr.append((r['name'],r.G,max(d.values()),'SATURATION' in str(r.mag_flag)))
rr=pd.DataFrame(rr,columns=['name','G','roman','sat'])
axs[0].scatter(rr.G,rr.roman,c=np.where(rr.sat,'red','tab:blue'),s=55,edgecolors='k',linewidths=0.4)
for _,r in rr.iterrows(): axs[0].annotate(r['name'].replace('Gaia',''),(r.G,r.roman),fontsize=6)
xs=np.array([10,26]); axs[0].plot(xs,xs,'k:'); axs[0].plot(xs,xs+4,'k--')
axs[0].set_xlabel('Gaia DR4 G (mag)'); axs[0].set_ylabel('Roman cluster median mag (faintest filter)'); axs[0].set_title('Gaia G vs Roman mag (red=saturation-suspect)')
g=R[(R['name']=='Gaia19epj')&(R.covered==True)&(R.sep_as<2)]
axs[1].errorbar(g.mjd,g.mag,yerr=g.mag_err,fmt='o',ms=4,capsize=2)
axs[1].invert_yaxis(); axs[1].set_xlabel('Roman MJD'); axs[1].set_ylabel('F213 AB mag'); axs[1].set_title('Gaia19epj Roman F213 epochs')
fig.tight_layout(); fig.savefig(f'{W}/results/fig_roman.png',dpi=140); plt.close(fig)
with open(f'{W}/results/queries_index.txt','w') as fo:
    for f in sorted(glob.glob(f'{W}/queries/*.adql.txt')): fo.write('### '+f+chr(10)+open(f).read()+chr(10))
    for f in sorted(glob.glob(f'{W}/queries/*_FAILED.txt')): fo.write('### '+f+chr(10)+open(f).read()+chr(10))
with open(f'{W}/results/cone_responses.txt','w') as fo:
    for f in sorted(glob.glob(f'{W}/queries/cone_*.csv')): fo.write('### '+os.path.basename(f)+chr(10)+open(f).read()+chr(10))
print('figs done')
for f in ['fig_skymap.png','fig_roman.png','queries_index.txt','cone_responses.txt']: print(f,os.path.getsize(f'{W}/results/{f}'))
