from views import *
from twist import *
h=np.load('map1_200.npz');zz=h['z'];print(np.argwhere(zz>=6));i,j=np.unravel_index(zz.argmax(),zz.shape);l,dr,nr,nt=grid(bins[-1]);rad=l+(i+.5)*dr;phase=j*2*np.pi/nt
fig,aa=plt.subplots(2,6,figsize=(13.2,4.7),layout='constrained')
for k in range(6):
 X,Y=loc(k,rad,phase,1);print(k,X,Y,'arcsec from Orcus',X*step/scale[k]/1000,Y*step/scale[k]/1000)
 g=np.load('visit%d.npz'%k); im=g['im'];f,psf,_,_,_=prep(k)
 px,py=np.round([C+X,C+Y]).astype(int);print('n',g['n'][py-2:py+3,px-2:px+3],'peak',im[py-2:py+3,px-2:px+3].max());
 for row,src in enumerate([im,f]):
  ax=aa[row,k];a=src[py-20:py+21,px-20:px+21];lim=[4,1.5][row];ax.imshow(a,cmap='magma',origin='lower',vmin=-lim*.6,vmax=lim*2);ax.invert_xaxis();ax.set_axis_off();ax.add_patch(plt.Circle((20+X+C-px,20+Y+C-py),3.7,color='#81fffe',fill=False,lw=1.1));
  if row==0:ax.set_title(dates[k])
fig.savefig('feature.png',dpi=120,bbox_inches='tight')
