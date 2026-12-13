from test import *
import pandas as pd,matplotlib.pyplot as plt
from PIL import Image
ink='#182f49';green='#006e63';orange='#ac4525'
fig,ax=plt.subplots(1,2,figsize=(10,4.6),dpi=145)
for a,k,name,c in zip(ax,['czev','close'],['CzeV1667','ZTF J040137.25+582822.7'],[green,orange]):
 j=json.loads((root/(k+'.dr4')).read_text());sid,f,g,p=targets[k]
 d=pd.DataFrame(j['columns']);d=d[(d.q_g&63==0)&(d.g_n_obs>=5)&np.isfinite(d.g_mag)]
 prev=pd.read_csv(root/(k+'.tsv'),comment='#',sep='\t',dtype=str).iloc[2:]
 older=d.transit_id.isin(prev.TransitID.str.strip())
 t=d.bjd_tdb_g.values-2457000;y=-1000*d.g_mag.values
 w=t[:,None]*np.array([f,2*f,3*f,g])*2*np.pi;X=np.column_stack([np.ones(len(t)),np.sin(w),np.cos(w)])
 b=np.linalg.lstsq(X,y,rcond=None)[0];B=b[4]+1j*b[8];b[[4,8]]=0
 v=y-X@b;x=(t*g+p)%1
 u=np.linspace(0,1,201)
 a.axhline(0,color='#c1cad2',lw=.8);a.plot(u,abs(B)*np.sin(2*np.pi*(u-p)+np.angle(B)),color=c,lw=2)
 for mask,color,lab in [(older,'#b7c3cb','Also in DR3'),(~older,c,'Additional DR4 visits')]:
  a.scatter(x[mask],v[mask],s=22,c=color,zorder=3,edgecolors='white',linewidths=.4,label=lab)
 a.set(xlim=(0,1),xticks=[0,.25,.5,.75,1],xlabel='Phase predicted from ZTF r')
 a.set_title(name+'   /   '+str(len(t))+' visits',color=c,fontsize=11,loc='left',weight='bold')
 a.spines[['right','top']].set_visible(False);a.tick_params(labelsize=8)
ax[0].set_ylabel('Brightness residual  (−Δmag, mmag)')
fig.subplots_adjust(left=.085,bottom=.24,right=.975,top=.735,wspace=.22)
fig.text(.085,.907,'Gaia sees both candidate cycles at the predicted frequencies',color=ink,fontsize=16,weight='bold')
fig.text(.085,.833,'Each curve fits Gaia G after subtracting the primary and its harmonics. Vertical scales differ.',color=ink,fontsize=10)
fig.text(.085,.045,'Grey points also appear in DR3. Colored points are additional DR4 visits. Each visit counts once.',fontsize=9,color=ink)
fig.savefig(root/'gaia.png');Image.open(root/'gaia.png').resize((800,368)).save(root/'preview.png')
