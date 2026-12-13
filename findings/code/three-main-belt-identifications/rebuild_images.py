from orbit import *
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter
import matplotlib.pyplot as plt,glob
# Positions derived solely from 2019-26 arc. Independent r-band times from SDSS catalog. Compare 1.5 arcsec, S/N > 5, two r frames, one additional band per run. 32 control locations 15 arcsec around.
def calc():
 rows=[]
 for run,jd in [(2583,2452172.797041),(2585,2452172.847313)]:
  for b,off in [('r',0),('i',71.68),('g',286.72)]:
   t=Time(jd+off/86400,format='jd',scale='utc').datetime
   l=records('2016GN44')[0];rows.append((run,b,l[:15]+f'2001 09 {20+(t-datetime.datetime(2001,9,20)).total_seconds()/86400:09.6f}'+l[32:]))
 T,O,_=prepare([l for _,_,l in rows]);X=np.load('A_late.npz')['state'];p=pred(X[None,:],T,O)[:,0]
 coords=np.degrees(np.column_stack((np.arctan2(p[:,1],p[:,0]),np.arcsin(p[:,2]))));coords[:,0]%=360
 np.savetxt('pixel_predictions.csv',np.column_stack((T,coords)),delimiter=',',header='TDB JD,RA,DEC')
 fig,axes=plt.subplots(2,3,figsize=(10,6.8))
 with open('wide.csv','w',newline='') as g:
  w=csv.writer(g);w.writerow('run band x y SNR dist_as controlhits peakra peakdec'.split())
  for (run,b,l),radec,ax in zip(rows,coords,axes.flat):
   f=glob.glob(f'frame-{b}-00{run}*bz2')[0]
   d,h=fits.getdata(f,header=True);wc=WCS(h);x,y=wc.all_world2pix([radec],0)[0];a,b0=round(x),round(y);img=d[b0-100:b0+101,a-100:a+101].astype(float)
   u,v=x-a+100,y-b0+100;sm=gaussian_filter(img,1.45);bg=np.median(sm);sig=1.4826*np.median(abs(sm-bg));z=(sm-bg)/sig
   yy,xx=np.indices(z.shape)
   def measure(m,n):
    iz=np.where(np.hypot(xx-m,yy-n)<4/.396,z,-1e10);j,i=np.unravel_index(np.argmax(iz),z.shape);return i,j,z[j,i]
   i,j,s=measure(u,v);hits=sum(measure(u+38*np.cos(t),v+38*np.sin(t))[2]>=5 for t in np.arange(32)*np.pi/16)
   sep=np.hypot(i-u,j-v)*.396
   w.writerow([run,b,x,y,round(s,2),round(sep,3),hits,*wc.all_pix2world([[i+a-100,j+b0-100]],0)[0]])
   ax.imshow(img,origin='lower',cmap='gray_r',vmin=bg-6*sig,vmax=bg+22*sig)
   ax.add_patch(plt.Circle((u,v),4/.396,fill=False,color='#c64a22',lw=1.3));ax.set_xlim(u-24,u+24);ax.set_ylim(v-24,v+24)
   ax.set_title(f'SDSS {run}   /   {b}     {sep:.2f}″ offset',fontsize=10)
   ax.set_xticks([]);ax.set_yticks([])
 fig.suptitle('2001 • Positions predicted from the 2019–2026 measurements alone',fontsize=14)
 fig.text(.5,.02,'Rings mark a 4 arcsec radius. Each panel spans 19 arcsec. Offsets use the brightest smoothed pixel in each ring.',ha='center',fontsize=9)
 fig.tight_layout(rect=[0,.04,1,.96]);fig.savefig('wide.png',dpi=125)
if __name__=='__main__':calc()
