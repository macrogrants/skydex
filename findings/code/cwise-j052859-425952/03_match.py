# Stage 1: common-proper-motion match of CatWISE2020 cone sources to primaries, plus the swapped-cone control.
# usage: 03_match.py <primaries.fits> <cone_dir[,cone_dir2,...]> <outprefix> [swap|same] [shift_deg]
#   swap (default): real match + swapped-cone control;  same: cones were queried at shifted positions.
# Stage 1 uses a provisional PM zero point (own cone, else pooled from cones within 2-5 deg) and carries an extra
# 25 mas/yr slack; stage 2 (05_refine.py) re-derives the zero point from a 0.12 deg field and applies the final cut.
import sys, glob, numpy as np
from astropy.table import Table
from astropy.coordinates import SkyCoord
import astropy.units as u
prim = Table.read(sys.argv[1]); cdir=sys.argv[2]; outp=sys.argv[3]; mode=sys.argv[4] if len(sys.argv)>4 else "swap"
shift = float(sys.argv[5]) if len(sys.argv)>5 else 0.0
files=sorted(sum([glob.glob(d+"/chunk_*.fits") for d in cdir.split(",")],[]))
# memory-lean load: only the needed columns, as plain numpy arrays (no table stacking)
from astropy.io import fits as _fits
NUM=["ra","dec","w1mpro_pm","w2mpro_pm","w1snr_pm","w2snr_pm","pmra","pmdec","sigpmra","sigpmdec","meanobsmjd"]
STR={"ab_flags":"U2","cc_flags":"U4","source_name":"U19"}
cols={k:[] for k in ["pid"]+NUM+list(STR)}
for f in files:
    try:
        with _fits.open(f, memmap=False) as h:
            d=h[1].data
            cols["pid"].append(np.asarray(d["pid"],dtype="int64"))
            for k in NUM:
                v=np.asarray(d[k],dtype="float64"); v[~np.isfinite(v)]=np.nan; cols[k].append(v)
            for k,dt in STR.items(): cols[k].append(np.char.strip(np.asarray(d[k]).astype(dt)))
    except Exception as e: print("skip",f,repr(e)[:100])
A={k:np.concatenate(v) for k,v in cols.items()}; del cols
print("cone rows",len(A["pid"]))
order=np.argsort(A["pid"],kind="stable")
for k in A: A[k]=A[k][order]
pids,start,count=np.unique(A["pid"],return_index=True,return_counts=True)
loc={int(p):(s,n) for p,s,n in zip(pids,start,count)}
P={k:np.array(prim[k]) for k in ["pid","ra","dec","plx","pmra","pmdec","rad_deg"]}
if shift:
    d=P["dec"]+shift; d=np.where(d>89.5,d-2*shift,d); d=np.where(d<-89.5,d-2*shift,d); P["dec"]=d
np_=len(prim)
def sep_arcsec(ra0,dec0,ra,dec):
    dra=(ra-ra0)*np.cos(np.radians(dec0))*3600; dde=(dec-dec0)*3600
    return np.hypot(dra,dde), dra, dde
SLACK=25.0; FLOOR=20.0   # FLOOR from 05b_calibrate.py; SLACK is the provisional zero-point allowance of stage 1
def _clipmed(x,y):
    for _ in range(3):
        mx,my=np.median(x),np.median(y); sx=1.4826*np.median(np.abs(x-mx))+1e-6; sy=1.4826*np.median(np.abs(y-my))+1e-6
        k=(np.abs(x-mx)<3*sx)&(np.abs(y-my)<3*sy)
        if k.sum()<8: break
        x,y=x[k],y[k]
    n=len(x)
    return np.median(x),np.median(y),1.253*np.std(x)/np.sqrt(n),1.253*np.std(y)/np.sqrt(n),n
def bright(j, lim):
    """bright, well-measured cone sources of primary j (self excluded): arrays of pmra, pmdec [mas/yr]"""
    s,n=loc[int(P["pid"][j])]; sl=slice(s,s+n)
    dt=(A["meanobsmjd"][sl]-57388.5)/365.25
    ra_c=P["ra"][j]+P["pmra"][j]/3.6e6*dt/np.cos(np.radians(P["dec"][j])); dec_c=P["dec"][j]+P["pmdec"][j]/3.6e6*dt
    sep,_,_=sep_arcsec(ra_c,dec_c,A["ra"][sl],A["dec"][sl])
    w1=A["w1mpro_pm"][sl]; sa=A["sigpmra"][sl]; sd=A["sigpmdec"][sl]; pr=A["pmra"][sl]*1000; pd=A["pmdec"][sl]*1000
    m=(sa<lim)&(sd<lim)&(w1>8)&(w1<14.5)&(sep>=6)&np.isfinite(pr)&np.isfinite(pd)&(np.abs(pr)<300)&(np.abs(pd)<300)
    return pr[m],pd[m]
_zpcache={}
def zeropoint(j):
    if j in _zpcache: return _zpcache[j]
    out=None
    for lim in (0.015,0.030):
        x,y=bright(j,lim)
        if len(x)>=8: out=_clipmed(x,y)+("own",); break
    if out is None:
        for r in (2.0,3.0,5.0):
            nb=TREE.query_ball_point(XYZ[j],2*np.sin(np.radians(r)/2))
            xs=[];ys=[]
            for b in nb:
                x,y=bright(int(IDX_HAVE[b]),0.030); xs.append(x); ys.append(y)
            x=np.concatenate(xs) if xs else np.array([]); y=np.concatenate(ys) if ys else np.array([])
            if len(x)>=8: out=_clipmed(x,y)+(f"pool{r:.0f}",); break
    if out is None:   # last resort (sparse test samples): all cone sources with sigpm < 60 mas/yr
        s_,n_=loc[int(P["pid"][j])]; sl_=slice(s_,s_+n_); x=A["pmra"][sl_]*1000; y=A["pmdec"][sl_]*1000
        k=np.isfinite(x)&np.isfinite(y)&(np.abs(x)<300)&(np.abs(y)<300)
        if k.sum()>=8: out=_clipmed(x[k],y[k])+("own-all",)
    _zpcache[j]=out
    return out
def match(i, j, weight_mode):
    """test primary i (PM, plx, radius) against the cone of primary j (i==j: real)."""
    pj=int(P["pid"][j])
    if pj not in loc: return [], None, "nocone"
    s,n=loc[pj]; sl=slice(s,s+n)
    # position of cone centre object at CatWISE epoch (Gaia DR3 epoch 2016.0 = MJD 57388.5)
    dt=(A["meanobsmjd"][sl]-57388.5)/365.25
    ra_c=P["ra"][j]+P["pmra"][j]/3.6e6*dt/np.cos(np.radians(P["dec"][j])); dec_c=P["dec"][j]+P["pmdec"][j]/3.6e6*dt
    sep,_,_=sep_arcsec(ra_c,dec_c,A["ra"][sl],A["dec"][sl])
    selfmask = sep < 6.0
    zp=zeropoint(j)
    if zp is None: return [], None, "nozp"
    zx,zy,ex,ey,nz,zsrc=zp
    mu=np.hypot(P["pmra"][i],P["pmdec"][i])
    rad=min(P["rad_deg"][i],P["rad_deg"][j])*3600; w=(P["rad_deg"][i]*3600/rad)**2
    cx=A["pmra"][sl]*1000-zx; cy=A["pmdec"][sl]*1000-zy
    fx=np.sqrt((1.5*A["sigpmra"][sl]*1000)**2+FLOOR**2); fy=np.sqrt((1.5*A["sigpmdec"][sl]*1000)**2+FLOOR**2)   # final-model errors
    sx=np.sqrt(fx**2+ex**2+SLACK**2); sy=np.sqrt(fy**2+ey**2+SLACK**2)
    dx=cx-P["pmra"][i]; dy=cy-P["pmdec"][i]
    selfrow=None
    if i==j and selfmask.any():
        k=np.where(selfmask)[0][np.argmin(sep[selfmask])]
        selfrow=(int(P["pid"][i]),A["w1mpro_pm"][sl][k],dx[k],dy[k],sx[k],sy[k],A["sigpmra"][sl][k]*1000,A["sigpmdec"][sl][k]*1000,nz,zx,zy,P["ra"][i],P["dec"][i])
    m=(sep>=6.0)&(sep<=rad)
    m&=(np.abs(dx)<=2.5*sx)&(np.abs(dy)<=2.5*sy)&((fx+fy)/2<=mu/4)&(np.hypot(dx,dy)<=0.35*mu+SLACK)
    m&=(A["w2snr_pm"][sl]>=5)&(A["ab_flags"][sl]=="00")
    cc=A["cc_flags"][sl]; ccok=np.array([(len(c.strip())<2) or (c.strip()[:2]=="00") for c in cc]); m&=ccok
    w1=A["w1mpro_pm"][sl]; w2=A["w2mpro_pm"][sl]; MW2=w2+5*np.log10(P["plx"][i]/100.0)
    w1det=(A["w1snr_pm"][sl]>=3)&np.isfinite(w1); col=w1-w2
    ph=np.where(w1det, (col>=0.17)&(((col<0.8)&(MW2>=9.6)&(MW2<=12.8))|((col>=0.8)&(MW2>=11.5)&(MW2<=15.5))), (MW2>=11.5)&(MW2<=15.5))
    m&=ph
    rows=[]
    for k in np.where(m)[0]:
        g=s+k
        rows.append(dict(pid=int(P["pid"][i]), cone_pid=pj, weight=w, source_name=A["source_name"][g], ra=A["ra"][g], dec=A["dec"][g],
            sep_arcsec=sep[k], sep_au=sep[k]*1000/P["plx"][i], w1=w1[k], w2=w2[k], w1snr=A["w1snr_pm"][g], w2snr=A["w2snr_pm"][g],
            w1w2=col[k], M_W2=MW2[k], pmra_cw=A["pmra"][g]*1000, pmdec_cw=A["pmdec"][g]*1000, sigpmra_cw=A["sigpmra"][g]*1000, sigpmdec_cw=A["sigpmdec"][g]*1000,
            pmra_prim=P["pmra"][i], pmdec_prim=P["pmdec"][i], plx=P["plx"][i], zp1_ra=zx, zp1_dec=zy, zp1_n=nz, zp1_src=zsrc, cone_plx=P["plx"][j], cone_pmra=P["pmra"][j], cone_pmdec=P["pmdec"][j],
            cc_flags=cc[k], meanobsmjd=A["meanobsmjd"][g], prim_ra=P["ra"][j], prim_dec=P["dec"][j]))
    return rows, selfrow, "ok"
from scipy.spatial import cKDTree
SC=SkyCoord(P["ra"]*u.deg,P["dec"]*u.deg); XYZ=np.array(SC.cartesian.xyz.value).T
HAVE=np.array([int(p) in loc for p in P["pid"]]); IDX_HAVE=np.where(HAVE)[0]; TREE=cKDTree(XYZ[IDX_HAVE])
real=[]; selfs=[]; stat={"ok":0,"nocone":0,"nozp":0}
for i in range(np_):
    r,sr,st=match(i,i,None); stat[st]+=1; real+=r
    if sr: selfs.append(sr)
print("real: primaries",np_,stat,"matches",len(real))
Table(rows=real).write(outp+"_cand.csv",overwrite=True) if real else open(outp+"_cand.csv","w").write("")
if selfs:
    S=np.array(selfs,dtype=float); Table(S,names=["pid","w1","dx","dy","sx","sy","sigra_cw","sigdec_cw","nz","zx","zy","ra","dec"],dtype=["i8"]+["f8"]*12).write(outp+"_self.csv",overwrite=True)
    good=np.isfinite(S[:,2])&(S[:,1]>8.5)
    for lo,hi in [(8.5,11),(11,13),(13,15),(15,19)]:
        g=good&(S[:,1]>=lo)&(S[:,1]<hi)
        if g.sum()>5:
            px=S[g,2]/S[g,4]; py=S[g,3]/S[g,5]
            print(f"self-match pulls W1 {lo}-{hi}: n={g.sum()} robust-sigma pull ra {1.4826*np.median(np.abs(px-np.median(px))):.2f} dec {1.4826*np.median(np.abs(py-np.median(py))):.2f} median ra {np.median(px):.2f} dec {np.median(py):.2f} frac within 2.5sig both {np.mean((np.abs(px)<2.5)&(np.abs(py)<2.5)):.3f}")
if mode=="swap":
    rng=np.random.default_rng(20261209)
    rmax=2*np.sin(np.radians(8)/2); rmin=2*np.sin(np.radians(1)/2)
    ctrl=[]; ntest=0; wtest=0.0
    for i in np.where(HAVE)[0]:
        nb=np.array(TREE.query_ball_point(XYZ[i],rmax),dtype=int)
        if len(nb)==0: continue
        d=np.linalg.norm(XYZ[IDX_HAVE[nb]]-XYZ[i],axis=1); nb=nb[d>rmin]
        if len(nb)==0: continue
        for b in rng.choice(nb,size=min(3,len(nb)),replace=False):
            r,_,st=match(int(i),int(IDX_HAVE[b]),None); ntest+=(st=="ok"); ctrl+=r
    wsum=sum(r["weight"] for r in ctrl)
    nok=stat["ok"]
    print(f"swapped-cone control: tests {ntest} (per primary {ntest/max(nok,1):.2f}), raw matches {len(ctrl)}, area-weighted {wsum:.1f}, expected false per real run {wsum/max(ntest,1)*nok:.2f}")
    open(outp+"_ctrl_norm.txt","w").write(f"{ntest} {nok}\n")
    if ctrl: Table(rows=ctrl).write(outp+"_ctrl.csv",overwrite=True)
