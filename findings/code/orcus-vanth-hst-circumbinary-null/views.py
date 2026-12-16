from twist import *
import matplotlib.pyplot as plt
from matplotlib.colors import AsinhNorm
import matplotlib as mpl
mpl.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#30445b','text.color':'#162f44','axes.titleweight':'bold'})
dates=['31 Oct','04 Nov','12 Nov','16 Nov','26 Nov','10 Dec']
def binary(n):
 fig,aa=plt.subplots(1,n,figsize=(2.2*n,2.5),layout='constrained')
 for k,ax in enumerate(aa):
  im=np.load('visit%d.npz'%k)['im'];w=18
  ax.imshow(im[C-w:C+w+1,C-w:C+w+1],origin='lower',norm=AsinhNorm(linear_width=6,vmin=-3,vmax=7500),cmap='magma',extent=[w+.5,-w-.5,-w-.5,w+.5]);ax.set_axis_off();ax.set_title(dates[k],fontsize=11)
  a,b=xy[:,k];ax.add_patch(plt.Circle((-a,b),3.3,color='#85ffef',fill=False,lw=1.1));ax.plot(-a*bc,b*bc,'+',color='#85ffef',ms=7)
  if k==0:ax.plot([16,16-100/(step/scale[0])],[-15,-15],color='white');ax.text(16,-13,'0.1″',color='white',fontsize=9)
 fig.savefig('visits%d.png'%n,dpi=130,bbox_inches='tight');plt.close(fig)
if __name__=='__main__':binary(int(sys.argv[1]))
