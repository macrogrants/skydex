import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
RES="work/muse_bcglens/results"
RA0,DEC0=52.7352,-52.4706
BCG=(52.737216,-52.470283)
def sky_off(ra,dec,ra0=RA0,dec0=DEC0): return (ra-ra0)*np.cos(np.radians(dec0))*3600,(dec-dec0)*3600
be,bn=sky_off(*BCG)
pooled={}
for filt in ["f213","f062","f106","f158","f146"]:
    Es=[];Ns=[];Vs=[]
    files=[f"work/muse_bcglens/stamps/stamp_{filt}.npz"]+[f"work/muse_bcglens/stamps/stamp_{filt}_{c}.npz" for c in ["054m53x62y39","054m53x62y40","054m53x63y39"]]
    for fn in files:
        z=np.load(fn); st=z["stamp"]; J=z["J"]; x0=int(z["x0"]); y0=int(z["y0"]); cx=float(z["cx_pix"]); cy=float(z["cy_pix"])
        ny,nx=st.shape; yy,xx=np.mgrid[0:ny,0:nx]
        E=(J[0,0]*(xx+x0-cx)+J[0,1]*(yy+y0-cy)).ravel(); N=(J[1,0]*(xx+x0-cx)+J[1,1]*(yy+y0-cy)).ravel(); V=st.ravel()
        ok=np.isfinite(V)&(np.hypot(E,N)<75)
        Es.append(E[ok]); Ns.append(N[ok]); Vs.append(V[ok])
    pooled[filt]=dict(E=np.concatenate(Es),N=np.concatenate(Ns),V=np.concatenate(Vs))
FACTOR=71.1009
def aperture(filt,ce,cn,rap=0.6,r1=1.2,r2=2.0):
    s=pooled[filt]; d=np.hypot(s["E"]-ce,s["N"]-cn)
    ap=d<=rap; ann=(d>=r1)&(d<=r2)
    bg=np.median(s["V"][ann]); mad=1.4826*np.median(np.abs(s["V"][ann]-bg))
    flux=np.sum(s["V"][ap]-bg)*FACTOR
    sig=mad*np.sqrt(ap.sum()+ap.sum()**2/max(ann.sum(),1))*FACTOR
    return float(flux),float(sig)
def mag(fl): return 31.4-2.5*np.log10(fl) if fl>0 else np.nan
tr=pd.read_csv(f"{RES}/cleanridge_f158.csv")
pick_pa=[182.5,192.5,242.5,252.5,277.5,282.5]
apos=[]
for p in pick_pa:
    row=tr[np.isclose(tr.pa,p)]
    if len(row):
        r=float(row.r.iloc[0]); apos.append((p,r,be+r*np.sin(np.radians(p)),bn+r*np.cos(np.radians(p))))
print("aperture positions (PA,r,E,N rel RA0):",apos,flush=True)
rows=[]
for filt in ["f158","f062","f106","f146","f213"]:
    for (p,r,ce,cn) in apos:
        fl,sg=aperture(filt,ce,cn)
        flc,sgc=aperture(filt,2*be-ce,2*bn-cn)
        rows.append(dict(kind="strand",filter=filt,pa=p,r=r,flux=fl,sig=sg,mag=mag(fl),cflux=flc,csig=sgc,cmag=mag(flc)))
    fl,sg=aperture(filt,be,bn,rap=1.6,r1=2.4,r2=2.8); rows.append(dict(kind="BCG_r1.6",filter=filt,pa=np.nan,r=np.nan,flux=fl,sig=sg,mag=mag(fl),cflux=np.nan,csig=np.nan,cmag=np.nan))
    fl,sg=aperture(filt,be,bn); rows.append(dict(kind="BCG_r0.6",filter=filt,pa=np.nan,r=np.nan,flux=fl,sig=sg,mag=mag(fl),cflux=np.nan,csig=np.nan,cmag=np.nan))
    ee,nn=sky_off(52.739647,-52.470329); fl,sg=aperture(filt,ee,nn); rows.append(dict(kind="east_knot",filter=filt,pa=92.54,r=5.3,flux=fl,sig=sg,mag=mag(fl),cflux=np.nan,csig=np.nan,cmag=np.nan))
ap=pd.DataFrame(rows); ap.to_csv(f"{RES}/final_aperture_photometry.csv",index=False)
pd.set_option("display.width",250)
print(ap.to_string(),flush=True)
sums={}
for filt,g in ap[ap.kind=="strand"].groupby("filter"):
    F=g.flux.sum(); S=np.sqrt((g.sig**2).sum()); Fc=g.cflux.sum(); Sc=np.sqrt((g.csig**2).sum())
    sums[filt]=(F,S)
    print(f"{filt} strand(6ap) {F:.0f}±{S:.0f} nJy mag {mag(F):.3f} | counter {Fc:.0f}±{Sc:.0f}",flush=True)
for a,b in [("f062","f158"),("f106","f158"),("f146","f158"),("f213","f158")]:
    Fa,Sa=sums[a]; Fb,Sb=sums[b]
    col=mag(Fa)-mag(Fb); ecol=1.0857*np.sqrt((Sa/Fa)**2+(Sb/Fb)**2)
    ba=ap[(ap.kind=="BCG_r0.6")&(ap["filter"]==a)].iloc[0]; bb=ap[(ap.kind=="BCG_r0.6")&(ap["filter"]==b)].iloc[0]
    ea=ap[(ap.kind=="east_knot")&(ap["filter"]==a)].iloc[0]; eb=ap[(ap.kind=="east_knot")&(ap["filter"]==b)].iloc[0]
    print(f"colour {a}-{b}: strand {col:.3f}±{ecol:.3f} | BCG_r0.6 {ba.mag-bb.mag:.3f} | east_knot {ea.mag-eb.mag:.3f} | strand-BCG diff {col-(ba.mag-bb.mag):+.3f}",flush=True)
# per-aperture strand colour f062-f158 consistency
print("\nper-aperture f062-f158:")
for p in pick_pa:
    ga=ap[(ap.kind=="strand")&(ap["filter"]=="f062")&(ap.pa==p)].iloc[0]; gb=ap[(ap.kind=="strand")&(ap["filter"]=="f158")&(ap.pa==p)].iloc[0]
    print(f" PA{p}: strand {ga.mag-gb.mag:.3f} (flux158 {gb.flux:.0f}±{gb.sig:.0f}) counter158 {gb.cflux:.0f}±{gb.csig:.0f}",flush=True)
print("DONE")
