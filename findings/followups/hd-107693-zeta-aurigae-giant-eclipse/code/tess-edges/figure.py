"""Optional diagnostic plot. Outputs compressed WebP with Matplotlib and Pillow."""
import numpy as np
from edge_tables import light
from decor import t,tar,train,fit,q,c1,c2
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
import io
mpl.rcParams.update({'font.size':11,'text.color':'#163249','xtick.color':'#415464','ytick.color':'#415464','axes.spines.left':False,'axes.spines.right':False,'axes.spines.top':False,'axes.spines.bottom':False,'axes.labelcolor':'#415464'})
fig=plt.figure(figsize=(12,7.6))
gs=fig.add_gridspec(2,3,left=.085,right=.965,top=.775,bottom=.135,hspace=.72,wspace=.12)
fig.text(.065,.927,'HD 107693   /   TESS INSTRUMENT CHECKS',fontsize=11,weight='bold',color='#205B65')
fig.text(.065,.863,'A large control dip fades after correcting for motion',fontsize=21,weight='bold')
corrected,a=fit(q,train)
def decorate(ax):
 ax.set_axisbelow(True);ax.grid(axis='y',color='#D6DFE6');ax.tick_params(length=0,pad=5)
for k,c in enumerate((t.min()+.175,c1,c2)):
 ax=fig.add_subplot(gs[0,k]);decorate(ax)
 x=(t-c)*24;g=np.abs(x)<6
 b=(x< -2.4)&(x> -5.28) if k!=2 else (x>2.4)&(x<5.28)
 for j,(z,col,label) in enumerate([(tar,'#C4612C','Local aperture'),(corrected,'#006A72','Corrected with field star')]):
  y=100*(np.exp(z-np.median(z[b]))-1)
  ax.scatter(x[g],y[g],s=13,alpha=.8,edgecolor='none',color=col,label=label)
 ax.set_ylim(-4,1);ax.set_yticks([-4,-3,-2,-1,0,1])
 ax.set_xlim(-6,6);ax.set_xticks([-6,-4,-2,0,2,4,6])
 ax.set_title(['Control near sector start','2021 ingress','2021 egress'][k],fontsize=13,weight='bold',loc='left')
 if k==0:
  ax.set_ylabel('Flux change (%)')
  ax.legend(frameon=False,ncols=2,markerscale=1.5,loc='lower left',bbox_to_anchor=(-.06,-.51))
 else:ax.set_yticklabels([])
 if k==2:ax.set_xlabel('Hours from test center')
ax=fig.add_subplot(gs[1,:]);decorate(ax)
d=light(101); u=d['time']; sky=d['sky'];ap=d['a25']
for k,(l,h) in enumerate([(4100.,4101.3),(4112.,4113.6),(4113.65,4114.5),(4125.,4126.42)]):
 g=(u>l)&(u<h)&(sky>550)&(sky<1670)
 base=(u>l)&(u<h)&(sky>1450)&(sky<1650)
 a=100*(ap/np.median(ap[base])-1)
 col=['#006A72','#AAACB1','#CA6B36','#617694'][k]
 label=['2026 ingress','Rising sky 1','Falling sky','Rising sky 2'][k]
 ax.scatter(sky[g],a[g],s=12,alpha=.8,edgecolor='none',color=col,label=label)
ax.set_xlim(1700,520);ax.set_ylim(-3.3,1.0);ax.set_ylabel('Flux change (%)')
ax.set_title('At the same sky levels, the 2026 ingress stands out',loc='left',weight='bold',fontsize=13)
ax.set_xlabel('Local sky level (electrons per second per pixel)')
ax.legend(frameon=False,markerscale=1.5,loc='lower left',fontsize=10)
fig.text(.08,.032,'Sector 37 uses a common pointing proxy. Sector 101 compares high and low sky levels in four separate time intervals.',fontsize=10)
buf=io.BytesIO();fig.savefig(buf,dpi=135,format='png')
Image.open(buf).convert('RGB').save('controls.webp',quality=84)
