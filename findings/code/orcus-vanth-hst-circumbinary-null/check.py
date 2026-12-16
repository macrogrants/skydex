from twist import *
# Compare near the edge of the innermost annulus and on blank sky.
for k in range(3):
 im=np.load('visit%d.npz'%k)['im'];im=np.nan_to_num(im);template=np.where(np.hypot(x,y)<=6,im,0);psf=filt(template)
 for dx,dy in [(30.2,-10.23),(-104.73,144.49)]:
  yq=C+dy+.29;xq=C+dx-.25;q=.0004
  a=filt(im+q*nd.shift(template,[dy,dx],order=3))-filt(im)
  measured=mc(a,[[yq],[xq]],order=1)[0]
  v,u=np.floor([yq,xq]);j=yq-v;i=xq-u
  val=sum(mc(psf,[[v+r-dy],[u+s-dx]],order=3)[0]*(j if r else 1-j)*(i if s else 1-i) for r in [0,1] for s in [0,1])*q
  print('test',k,dx,dy,measured,val);assert abs(measured-val)<1e-4
