from pixels import *
from analysis import center
def local():
 d=pd.read_csv('measure.csv')
 data=[]
 for r in d.itertuples():
  if not r.held or r.edge<60:continue
  fn=pathlib.Path('sdss')/stamp_name(r.run,r.band,r.cam,r.field)
  img=fits.getdata(fn)
  x,y=r.x,r.y
  xx,yy=np.meshgrid(np.arange(-9,10),np.arange(-9,10));R=(xx-(x-round(x)))**2+(yy-(y-round(y)))**2
  ox,oy=np.meshgrid(np.arange(-48,49,12),np.arange(-48,49,12))
  mask=R>6**2;psf=np.exp(-R/8)
  pw=psf-psf.sum()*mask/mask.sum()
  im=img[round(y)+oy.ravel()[:,None,None]+yy,round(x)+ox.ravel()[:,None,None]+xx]
  flux=(pw[None,:,:]*im).sum(axis=(1,2)); med=np.median(flux)
  data.append([r.run,r.band,*((flux-med)/(np.median(np.abs(flux-med))*1.4826))])
 p=pd.DataFrame(data)
 p.to_csv('local.csv',index=False)
 b=p.drop(columns=1).groupby(0).agg(['mean','size'])
 v=b.loc[b[(2,'size')]==2].values[:,::2]
 score=np.median(v,axis=0);print(len(v),score[40],np.delete(score,40).max())
if __name__=='__main__':local()
