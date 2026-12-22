from photo import *
def cent(img,x,y,fw):
 n=10;m=int(np.round(x));o=int(np.round(y))
 if min(m,o,img.shape[0]-o,img.shape[1]-m)<=n:return [np.nan]*7
 p=img[o-n:o+n+1,m-n:m+n+1].astype(float)
 X,Y=np.meshgrid(np.arange(m-n,m+n+1)-x,np.arange(o-n,o+n+1)-y)
 p-=np.nanmedian(p);err=1.4826*np.nanmedian(abs(p))
 if not np.isfinite(p).all() or err==0:return [np.nan]*7
 width=fw/2.355
 init=[0.,0.,1.,np.max(p[np.hypot(X,Y)<3]),0.]
 def calc(z):
  dx,dy,rel,amp,level=z
  return (amp*np.exp(-.5*((X-dx)**2+(Y-dy)**2)/(width*rel)**2)+level-p).ravel()/err
 fit=least_squares(calc,init,bounds=([-4,-4,.55,-np.inf,-np.inf],[4,4,1.75,np.inf,np.inf]))
 dx,dy,rel,amp,bg=fit.x
 return [x+dx,y+dy,np.hypot(dx,dy),rel,amp/err,amp*np.sqrt(np.pi)*width*rel/err,np.std(fit.fun)]
def positions(d,ws,st):
 tt,r=setup(d)
 sk=np.array(angles(direction(st,tt,r))).T
 q=[]
 for i,row in d.iterrows():
  f=wd/(row.nm+'.fits');w=ws[i];x,y=w.all_world2pix(sk[i][None,:],0)[0]
  with fits.open(f) as h:
   arr=h[1].data
   xx,yy,dis,rel,pk,sn,scatter=cent(arr,x,y,row.fw)
  ra,de=w.all_pix2world([[xx,yy]],0)[0]
  q.append(dict(**dict(row),ra=ra,dec=de,x=x,y=y,cx=xx,cy=yy,dist=dis,rel=rel,pk=pk,sn=sn,scatter=scatter))
 return pd.DataFrame(q)
def printpos(p):
 print(p[['nm','x','y','dist','rel','pk','sn','scatter']].round(2).to_string(index=False))
def baseline():
 b=np.load('scores.npz')
 st=b['nominal']+b['delta']*b['peak']
 d,ws=frames(False);p=positions(d,ws,st)
 printpos(p);p.to_csv('p0.csv',index=False)
if __name__=='__main__':baseline()
