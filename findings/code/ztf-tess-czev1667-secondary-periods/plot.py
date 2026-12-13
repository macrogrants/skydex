from modes import *
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from PIL import Image
from scipy.stats import binned_statistic
f=10.235967370625051;g=10.182142407476512
print(1/f,1/g,86400/g-86400/f,1/(f-g))
z=pd.read_csv(next(Path('ds').glob('*040137*csv')))
fig,axs=plt.subplots(2,3,figsize=(10,6.2),dpi=125)
ink='#122c41';teal='#08796d';copper='#ad4825'
def draw(ax,t,y,color,label,units):
 ph=(t*g)%1;xi=(np.arange(16)+.5)/16
 b=lambda method:binned_statistic(ph,y,statistic=method,bins=16,range=(0,1))[0]
 yy=b('mean');err=b('std')/np.sqrt(b('count'))
 x=np.linspace(0,1,151)
 wave=np.column_stack([np.sin(2*np.pi*ph),np.cos(2*np.pi*ph)])
 fit=np.linalg.lstsq(wave,y,rcond=None)[0]
 ax.errorbar(xi,yy,yerr=err,fmt='o',ms=4,color=color,capsize=1)
 ax.plot(x,np.sin(2*np.pi*x)*fit[0]+np.cos(2*np.pi*x)*fit[1],color=color,lw=1.4)
 ax.axhline(0,color=ink,lw=.6,alpha=.3)
 ax.set(title=label,xlim=(0,1),xticks=[0,.5,1],ylabel=units)
 ax.yaxis.set_major_locator(MaxNLocator(5))
for ax,band,c in zip(axs[0],['zr','zg'],[copper,teal]):
 t,y=data(z,band);t+=1000.0008;X=design(t,f,g);b=np.linalg.lstsq(X,-y,rcond=None)[0];b[[5,10]]=0
 draw(ax,t,(-y-X@b)*1000,c,'ZTF  '+band[1]+'    /    '+str(len(t)),'−Δmag  (mmag)')
for ax,path in zip(axs[1],sorted(Path('ds').glob('00*.zip.npz'))):
 a=np.load(path);draw(ax,a['t'],a['partial'],ink,'TESS  '+str(int(path.name[:4]))+'    /    '+str(len(a['t'])),'Δflux  (e⁻/s)')
 ax.set_xlabel('Secondary phase')
ax=axs[0,2];ax.axis('off')
ax.text(.04,.88,'2 h 21 min 25 s',fontsize=16,weight='bold',color=ink,transform=ax.transAxes)
ax.text(.04,.72,'Secondary period',color=ink,transform=ax.transAxes)
ax.text(.04,.54,'The two cycles drift back into\nstep every 18.58 days.\n\nPoints show bin means ± SEM.\nLines fit each series at the\nsame fixed frequency.',va='top',fontsize=9.5,linespacing=1.33,transform=ax.transAxes,color=ink)
for ax in axs.flat:
 ax.spines[['top','right']].set_visible(False);ax.tick_params(labelsize=8)
fig.subplots_adjust(left=.08,right=.98,top=.79,bottom=.105,hspace=.56,wspace=.4)
fig.text(.08,.923,'A second rhythm in ZTF J040137.25+582822.7',fontsize=19,weight='bold',color=ink)
fig.text(.08,.86,'Primary oscillation and harmonics removed   /   10.182142 cycles per day   /   Counts are retained samples',fontsize=10,color=teal)
fig.savefig('signal.png')
Image.open('signal.png').convert('RGB').save('signal.webp',quality=88)
Image.open('signal.png').resize((750,465)).save('thumb.png')
fig,axes=plt.subplots(2,3,figsize=(7,5))
for j,path in enumerate(sorted(Path('ds').glob('00*.zip.npz'))):
 a=np.load(path);B=a['B']
 for k in [0,1]:
  ax=axes[k,j];ax.imshow(abs(B[-k,:49]).reshape(7,7),origin='lower',cmap='inferno',interpolation='nearest')
  ax.set_title(('Primary' if not k else 'Secondary')+'   '+path.name[:4]);ax.set_xticks([]);ax.set_yticks([])
fig.tight_layout();fig.savefig('maps.png')
