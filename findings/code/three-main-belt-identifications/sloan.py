from pathlib import Path
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
import numpy as np,glob,csv
from PIL import Image
import matplotlib.pyplot as plt
def imagecheck():
 r=[row for row in csv.DictReader(open('wide.csv')) if row['band']=='r']
 pred=np.loadtxt('pixel_predictions.csv',delimiter=',')[[0,3],1:]
 coords=np.array([[float(x['peakra']),float(x['peakdec'])] for x in r])
 center=coords.mean(axis=0);scale=np.array([-np.cos(np.deg2rad(center[1])),-1])*3600
 Y,X=np.indices((512,512));sky=center+np.stack((X-255.5,Y-255.5),axis=-1)*82/512/scale
 sep=np.linalg.norm(np.diff(coords,axis=0)*scale)
 print('Measured and expected motion',sep,np.linalg.norm(np.diff(pred,axis=0)*scale))
 print('offsets',((coords-center)*scale/82+.5))
 fig,axes=plt.subplots(1,2,figsize=(10,5.9))
 for j,(row,ax) in enumerate(zip(r,axes)):
  f=glob.glob('frame-r-00'+row['run']+'*bz2')[0];d,h=fits.getdata(f,header=True);w=WCS(h)
  x,y=w.all_world2pix(sky[:,:,0],sky[:,:,1],0);cut=map_coordinates(d.astype(float),[y,x],order=1)
  sc=1.4826*np.median(abs(cut-np.median(cut)));z=np.clip((np.arcsinh((cut-np.median(cut))/(2.5*sc))+.65)/3.25,0,1)
  Image.fromarray(np.uint8(z*255)).save('epoch'+str(j+1)+'.webp',quality=86)
  ax.imshow(z,cmap='gray',vmin=0,vmax=1)
  u,v=(pred[j]-center)*scale*512/82+255.5
  ax.add_patch(plt.Circle((u,v),4*512/82,color='#fbbf57',fill=False,lw=1.6))
  ax.set_title(['07:07:44 UTC   /   Run 2583','08:20:08 UTC   /   Run 2585'][j],loc='left',fontsize=11)
  ax.set_axis_off()
 fig.suptitle('One moving source, 72 minutes apart',x=.026,y=.98,ha='left',fontsize=18,weight='bold')
 fig.text(.026,.898,'Sloan Digital Sky Survey   /   20 September 2001   /   r band   /   North up, east left   /   82 arcsec fields',fontsize=10)
 fig.text(.026,.034,'Gold circles show 4″ around positions predicted from 2026 TR176 alone. The two measured peaks are %.1f″ apart.'%sep,fontsize=10)
 fig.subplots_adjust(top=.85,bottom=.08,left=.026,right=.974,wspace=.035);fig.savefig('sloan.png',dpi=120)
if __name__=='__main__':imagecheck()
