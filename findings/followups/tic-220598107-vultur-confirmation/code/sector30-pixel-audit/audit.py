"""Run with Python 3, numpy, scipy, astropy and matplotlib. Outputs in cwd."""
import io, zipfile, csv, hashlib, urllib.request
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from astropy.io import fits
from astropy.wcs import WCS

url = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=58.813865&dec=-44.223788&x=15&y=15&units=px&sector=30"
path = Path("s30.zip")
if not path.exists():
    path.write_bytes(urllib.request.urlopen(url,timeout=120).read())
z = zipfile.ZipFile(path)
raw = z.read(z.namelist()[0])
print(z.namelist()[0],hashlib.sha256(raw).hexdigest())
f = fits.open(io.BytesIO(raw))
d = f[1].data
# Gaia DR3 I/355/gaiadr3 within 65 arcsec, via VizieR. Missing PM set to zero.
stars = np.array([
[58.81386461190,-44.22378813255,11.939,3.823],
[58.82068983060,-44.22143355041,32.438,39.060],
[58.83267472722,-44.21865556356,0,0],
[58.80452823663,-44.22913934540,5.875,-.956],
[58.80780372629,-44.22900991947,6.053,13.124],
[58.80746920726,-44.21700828823,6.857,-1.966],
[58.81761040391,-44.20620218216,31.317,7.624]])
sky = stars[:,:2] + 4.79*stars[:,2:]/3.6e6
sky[:,0] = stars[:,0]+(sky[:,0]-stars[:,0])/np.cos(np.deg2rad(stars[:,1]))
pos = WCS(f[2].header).all_world2pix(sky,0)
a,b = pos[:2]
print("positions",pos)
ok = (d["QUALITY"]==0)&np.isfinite(d["FLUX"]).all((1,2))&np.isfinite(d["TIME"])
t = d["TIME"][ok]
cube = d["FLUX"][ok].astype(float)
Y,X = np.mgrid[:15,:15]
cube -= np.median(cube[:,(X<2)|(X>12)|(Y<2)|(Y>12)],axis=1)[:,None,None]
mask = (abs(X-7)<=2)&(abs(Y-8)<=2)
x,y = X[mask],Y[mask]
pixels = cube[:,mask]
center = 2138.199
def kernel(p):
    return np.exp(-((x-p[0])**2+(y-p[1])**2)/(2*.78**2))
def locate(im):
    def residual(p):
        return p[2]*kernel(p)+p[3]-im
    return least_squares(residual,[6.7,7.5,np.ptp(im),np.min(im)],
                         bounds=([5,6,0,-np.inf],[9,10,np.inf,np.inf])).x
def measure(epoch,inject=False,half=0):
    u = t-epoch
    idx = abs(u)<.5
    h = u[idx]
    if any(np.sum((h*s>0)&(h*s<.1355))<16 or np.sum(h*s>.16)<40 for s in (-1,1)):
        return
    flux = pixels[idx].copy()
    profile = np.clip((.1355-abs(h))/.106,0,1)
    if inject:
        flux -= .012*profile[:,None]*np.median(flux,axis=0)
    use = (abs(h)>.15)|(h*half>=0)
    design = np.column_stack([np.ones(len(h)),h,-profile])[use]
    inv = np.linalg.pinv(design)
    beta = inv@flux[use]
    return beta,flux[use]-design@beta,inv[2],h,flux,profile
beta,res,w,h,flux,profile = measure(center)
p = locate(beta[2])
print("valid, local, event",len(t),len(h),sum(profile>0))
print("baseline",locate(beta[0]),"event",p,"distances",np.linalg.norm(pos-p[:2],axis=1))
print(beta[2].reshape(5,5).round(2))
for half in (-1,1):
    print("split",half,locate(measure(center,half=half)[0][2]))
rng = np.random.default_rng(107)
def boot():
    ids = (rng.integers(len(res),size=(len(res)//6+1,1))+np.arange(6)).ravel()[:len(res)]%len(res)
    return locate(beta[2]+w@res[ids])[:2]
samples = np.array([boot() for _ in range(1000)])
print("bootstrap",np.percentile(samples,[2.5,97.5],axis=0))
def score(im):
    k = kernel(a)
    k -= k.mean()
    return im@k/(k@k)
rows = []
for i in range(-22,6):
    for kind in (["event"] if i==0 else ["placebo","injection"]):
        v = measure(center+i,kind=="injection")
        if v is None:
            continue
        im = v[0][2]
        target = locate(im)
        rows.append([kind,center+i,len(v[3]),score(im),*target[:2],*np.linalg.norm(pos[:2]-target[:2],axis=1)])
with open("controls.csv","w",newline="") as out:
    writer = csv.writer(out)
    writer.writerow(["type","BTJD","N","faint_amplitude_e_per_s","x","y","distance_faint_px","distance_bright_px"])
    writer.writerows(rows)
print("event score",score(beta[2]))
for kind in ["placebo","injection"]:
    r = np.array([row[1:] for row in rows if row[0]==kind])
    print(kind,len(r),r[:,2].min(),r[:,2].max(),sum(r[:,-1]<r[:,-2]),np.median(r[:,3:5],axis=0))
# Stress-test subpixel and shape bias with a shifted empirical blend.
from scipy.ndimage import shift
from scipy.optimize import minimize_scalar
stamp = np.median(cube[abs(t-center)<.5],axis=0)
def shifted(delta,order):
    return shift(stamp,delta[::-1],order=order)[mask]
for order in (1,3,5):
    model = shifted(a-b,order)
    print("shift order",order,"recovered",locate(model)[:2])
    def loss(q):
        m = shifted((a-b)*q,order)
        design = np.stack([m,np.ones_like(m)],axis=1)
        return np.sum((beta[2]-design@np.linalg.lstsq(design,beta[2],rcond=None)[0])**2)
    result = minimize_scalar(loss,bounds=(-.25,1.5),method="bounded")
    print("fraction from bright to faint",result.x,"SSE bright, faint, best",loss(0),loss(1),result.fun)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig,axes = plt.subplots(1,2,figsize=(9,4.65))
fig.subplots_adjust(left=.07,right=.97,bottom=.21,top=.82,wspace=.21)
for ax,im,title in zip(axes,[beta[0],beta[2]],["Baseline light","Light lost during the dip"]):
    ax.imshow(im.reshape(5,5),origin="lower",extent=(4.5,9.5,5.5,10.5),cmap="magma",interpolation="nearest")
    ax.scatter(*b,s=165,marker="s",facecolors="none",edgecolors="#49e3ff",lw=2,label="Bright TIC 220598108")
    ax.scatter(*a,s=200,facecolors="none",edgecolors="#48ffc0",lw=2,label="Faint TIC 220598107")
    ax.scatter(*locate(im)[:2],marker="+",s=130,c="#10152b",lw=2.5,label="Fitted center")
    ax.set_title(title,fontsize=13)
    ax.set_xlabel("Pixel column")
axes[0].set_ylabel("Pixel row")
fig.suptitle("TESS Sector 30   /   BTJD 2138.199",fontsize=16,weight="bold")
fig.legend(*axes[0].get_legend_handles_labels(),loc="lower center",ncol=3,frameon=False)
fig.savefig("pixels.png",dpi=135)
