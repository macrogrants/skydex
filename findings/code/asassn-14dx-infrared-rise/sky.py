from motion import *
from matplotlib import pyplot as plt
fig,axes=plt.subplots(2,1,figsize=(9,6),sharex=True)
for i,ax in enumerate(axes):
 Y=m[:,i]-(X@np.linalg.lstsq(X[train],(m-u*mu)[train],rcond=None)[0])[:,i]
 x=2016+u[:,0]
 ax.plot(x,mu[i]*u[:,0],c='#172d48',lw=1.8,label='Gaia motion')
 ax.scatter(x[train],Y[train],s=26,color='#007069',label='NEOWISE reference visits',zorder=3)
 ax.scatter(x[~train],Y[~train],s=40,color='#be4b14',label='Five bright visits',zorder=4)
 ax.grid(axis='y',alpha=.23);ax.set_ylabel(['East offset (arcsec)','North offset (arcsec)'][i])
 ax.spines[['top','right','left']].set_visible(False);ax.tick_params(length=0,pad=6)
 ax.axvspan(2014.4,2016.75,color='#eee5d9',alpha=.42)
 if not i:ax.legend(loc='upper left',fontsize=9,frameon=False)
axes[-1].set_xlabel('Year')
fig.suptitle('The infrared source follows ASASSN-14dx across the sky',x=.09,y=.97,ha='left',weight='bold',fontsize=15)
fig.text(.09,.894,'Gaia DR3 predicts the slope. The infrared measurements set the zero point and seasonal correction.',fontsize=10)
fig.text(.09,.03,'Offsets refer to epoch 2016.0. Shaded visits were excluded from the fit after inspection. A close blend remains possible.',fontsize=9)
fig.tight_layout(rect=[0,.06,1,.91]);fig.savefig('motion.png',dpi=135)
