# stack.py <single|median|crmask|final> <tag> <align.json> [i n]: tag '' or 'inj'; excluded exposures in work/exclude.txt
import sys; sys.path.insert(0,'WORK/blind/scripts')
from lib import *
from drizzle.resample import Drizzle
from scipy.ndimage import binary_dilation,maximum_filter,minimum_filter,map_coordinates
step,tag,al=sys.argv[1:4]; al=json.load(open(al)); i,n=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (0,1)
bad=set(open(B+'work/exclude.txt').read().split()) if os.path.exists(B+'work/exclude.txt') else set()
use=[e for e in EXPS if e in al and e not in bad]; X0,Y0,NX,NY=G['x0'],G['y0'],G['nx'],G['ny']; T={e:json.load(open(B+f'work/{e}.json')) for e in use}
def pmap(e,c):
    q=apply_tr(np.load(B+f'work/{e}_{c}_pm.npy'),al[e]); q[...,0]-=X0; q[...,1]-=Y0; return q
if step=='single':   # one image per exposure, bad pixels and the pipeline's cosmic rays left out
    for e in use[i::n]:
        f=B+f'work/{e}_single{tag}.npy'
        if os.path.exists(f): continue
        D=Drizzle(kernel='turbo',out_shape=(NY,NX),fillval='0',disable_ctx=True)
        for c in (2,1): D.add_image(np.load(B+f'work/{e}_{c}_d{tag}.npy'),1.,pmap(e,c),weight_map=(np.load(B+f'work/{e}_{c}_m.npy')==0).astype(np.float32),pixfrac=1.0,in_units='cps',iscale=RATIO**2,pixel_scale_ratio=RATIO)
        o=D.out_img; o[D.out_wht<.3]=np.nan; np.save(f,o); print(e,flush=True)
if step=='median':
    S=[np.load(B+f'work/{e}_single{tag}.npy',mmap_mode='r') for e in use]; o=np.empty((NY,NX),np.float32)
    for y in range(0,NY,100):
        a=np.stack([s[y:y+100] for s in S]); k=np.isfinite(a).sum(0); m=np.nanmedian(a,0); m[k<4]=np.nan; o[y:y+100]=m
    np.save(B+f'work/median{tag}.npy',o); print('median of',len(use))
if step=='crmask':
    med=np.nan_to_num(np.load(B+f'work/median{tag}.npy'),nan=0.)/RATIO**2; der=maximum_filter(med,3)-minimum_filter(med,3)
    for e in use[i::n]:
        for c in (2,1):
            q=pmap(e,c); t=T[e]['EXPTIME']; d=np.load(B+f'work/{e}_{c}_d{tag}.npy'); m=np.load(B+f'work/{e}_{c}_m.npy')
            bl=np.empty_like(d); dv=np.empty_like(d)
            for y in range(0,d.shape[0],256):
                P=[q[y:y+256,:,1],q[y:y+256,:,0]]; bl[y:y+256]=map_coordinates(med,P,order=1,mode='constant'); dv[y:y+256]=map_coordinates(der,P,order=1,mode='constant')
            r=(d-bl)*t; s=np.sqrt(T[e][f'noise{c}']**2+np.maximum(bl,0)*t); f=np.abs(r)>4*s+.7*np.abs(dv)*t
            core=f&(r>5*s); g=f|binary_dilation(core,np.ones((3,3)))    # neighbours of a strong hit go whatever their value
            np.save(B+f'work/{e}_{c}_ok{tag}.npy',((m&1)==0)&~g)
        print(e,'masked',round(float(g.mean()),4),'positive/negative hits',int((f&(r>0)&((m&1)==0)).sum()),int((f&(r<0)&((m&1)==0)).sum()),flush=True)
if step=='final':
    pf=0.8; D=Drizzle(kernel='square',out_shape=(NY,NX),fillval='0',disable_ctx=True)
    for e in use:
        for c in (2,1): D.add_image(np.load(B+f'work/{e}_{c}_d{tag}.npy'),1.,pmap(e,c),weight_map=np.load(B+f'work/{e}_{c}_ok{tag}.npy').astype(np.float32)*T[e]['EXPTIME'],pixfrac=pf,in_units='cps',iscale=RATIO**2,pixel_scale_ratio=RATIO)
    # weight -> seconds: a full-coverage input pixel gives overlap area 1/RATIO^2*pf^2 input... calibrated by the median of the deep area below
    np.save(B+f'work/final{tag}.npy',D.out_img); np.save(B+f'work/final{tag}_wht.npy',D.out_wht); w=D.out_wht; print('exposures',len(use),'time',sum(T[e]['EXPTIME'] for e in use),'weight max/median',w.max(),np.median(w[w>0.5*w.max()]))
