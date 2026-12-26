# offset.py: does a position error hide the light? mean of the covered galaxies when all circles move together; picture of the average cut-outs
import sys; sys.path.insert(0,'WORK/blind/scripts')
from phot import *
names,gx,gy=gal(); q=np.load(B+'out/new.npz'); cov=q['cov']; Z=float(q['Z']); X0,Y0=G['x0'],G['y0']; px=.03; mask=np.load(B+'work/newmask.npy'); w=np.load(B+'work/final_wht.npy',mmap_mode='r'); ok=np.array(w>1000); im=np.load(B+'work/final.npy'); x,y=gx[cov]-X0,gy[cov]-Y0
print('mean flux (nJy) with all circles moved by (east, north) arcsec')
for r in (.3,.15):
    best=[]
    for de in np.arange(-.3,.31,.1):
        row=[]
        for da in np.arange(.3,-.31,-.1): o,_=measure(im,ok,mask,x-da/px,y+de/px,px,(r,)); row.append(float(njy(o[r][0],Z).mean()))
        print(f'r={r} north {de:+.1f}:',np.round(row,1),'(east +0.3 ... -0.3)'); best+=row
    print('  largest of 49:',round(max(best),2))
o,_=measure(im,ok,mask,x-(-.0724+.063)/px,y+(.2154-.262)/px,px); print('with the header (guide star) frame instead of the given offset:',{r:round(float(njy(o[r][0],Z).mean()),2) for r in o})
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.ndimage import map_coordinates,gaussian_filter
def stack(I,xs,ys,s=1.,H=40):
    yy,xx=np.mgrid[-H:H+1,-H:H+1]; return np.mean([map_coordinates(I,[yy/s+b,xx/s+a],order=1) for a,b in zip(xs,ys)],0)
P=np.load(B+'work/plant.npz'); i2=np.load(B+'work/finalinj.npy'); a=stack(im,x,y); rng=np.random.default_rng(5); k=rng.permutation(len(P['x'])); n=len(x); c=[stack(i2,P['x'][k[j*n:(j+1)*n]]-X0,P['y'][k[j*n:(j+1)*n]]-Y0) for j in range(3)]
f,ax=plt.subplots(1,4,figsize=(12,3.3)); sd=1.4826*np.median(abs(gaussian_filter(a,1.5)))
for A,I,t in zip(ax,[a]+c,[f'{n} galaxies']+[f'{n} planted 28.52 mag']*3): A.imshow(gaussian_filter(I,1.5),origin='lower',vmin=-4*sd,vmax=8*sd,cmap='gray',extent=[-1.2,1.2,-1.2,1.2]); A.set_title(t); A.add_patch(plt.Circle((0,0),.3,fill=False,ec='orange'))
plt.tight_layout(); plt.savefig(B+'out/stack.png',dpi=90)
