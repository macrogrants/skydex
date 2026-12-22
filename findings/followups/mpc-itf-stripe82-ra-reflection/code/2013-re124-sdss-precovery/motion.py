from cfht import *
def test():
 f=pd.read_csv('megacam.csv').query('year==2010 and nref>=10')
 g=pd.read_csv('megacontrols.csv')[f.image].dropna()
 print('valid',len(g))
 for k in [g.median(1),g.mean(1),g.min(1)]:print(k[0],k.iloc[1:].max(),(k.iloc[1:]>=k[0]).sum())
 idx=g.index[g.min(1)>5].values
 print('high',idx)
 rng=np.random.default_rng(11574)
 a=rng.uniform(0,np.pi*2,1023);rho=np.sqrt(rng.uniform(6**2,30**2,1023))
 shift=np.c_[np.r_[0,rho*np.cos(a)],np.r_[0,rho*np.sin(a)]]
 ref=rawgaia(2010)
 results=[]
 for r in f.itertuples():
  with fits.open('additional/'+r.image+'.fits') as h:
   z=h[int(r.HDU)];w=WCS(z.header);im=z.data
   x0,y0=w.all_world2pix([[r.ra,r.dec]],0)[0]
   dx,b,psf,nref,rms,lin=cal(r,ref,w,im,x0,y0)
   for j in idx:
    a,d=np.array([r.ra,r.dec])+shift[j]/3600/[np.cos(np.radians(r.dec)),1.]
    uv=w.all_world2pix([[a,d]],0)[0]
    off=dx+(uv-[x0,y0])@lin
    x,y=uv+off
    if min(x,y,im.shape[1]-x,im.shape[0]-y)<14:continue
    p=centroid(im,x,y,psf)
    ra,de=w.all_pix2world([np.linalg.solve(np.eye(2)+lin.T,p[:2])+uv],0)[0]
    dr,dd=(ra-a)*3600*np.cos(np.radians(d)),(de-d)*3600.
    results.append([j,r.image,*shift[j],dr,dd,np.hypot(dr,dd),p[2]/psf,p[3]])
 t=pd.DataFrame(results,columns='id image offsetE offsetN resE resN residual width_ratio peak'.split())
 t.to_csv('coherence.csv',float_format='%.6f',index=False)
 for j,x in t.groupby('id'):print(j,len(x),x.residual.max(),x.width_ratio.min(),x.width_ratio.max(),x.peak.min())
if __name__=='__main__':test()
