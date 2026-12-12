import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
RES="work/muse_bcglens/results"
RA0,DEC0=52.7352,-52.4706
BCG=(52.737216,-52.470283)
def sky_off(ra,dec,ra0=RA0,dec0=DEC0): return (ra-ra0)*np.cos(np.radians(dec0))*3600,(dec-dec0)*3600
def off2sky(e,n): return RA0+e/(3600*np.cos(np.radians(DEC0))),DEC0+n/3600
be,bn=sky_off(*BCG)
pd.set_option("display.width",260); pd.set_option("display.max_columns",50)

# fitted centre from 08 (f158 main): E=-3.66,N=+0.92 rel BCG
fc_e,fc_n=be-3.66,bn+0.92
ra_fc,dec_fc=off2sky(fc_e,fc_n)
print("fitted circle centre sky:",ra_fc,dec_fc,flush=True)
s2=pd.read_csv(f"{RES}/sample2_within150as.csv")
for name,(ra,dec) in [("fitted_centre",(ra_fc,dec_fc)),("BCG_simbad",BCG)]:
    e,n=sky_off(s2.ra.values,s2.dec.values); er,nr=sky_off(ra,dec)
    d=np.hypot(e-er,n-nr); idx=np.argsort(d)[:8]
    print(f"nearest sample2 to {name}:")
    for j in idx: print(f"  sep {d[j]:.2f}as ra {s2.ra.values[j]:.6f} dec {s2.dec.values[j]:.6f} m158 {s2.m158.values[j]:.2f} C1 {s2.C1.values[j]:.2f}",flush=True)
l4=pd.read_csv(f"{RES}/l4_rows_within150as.csv")
for name,(ra,dec) in [("fitted_centre",(ra_fc,dec_fc))]:
    for filt,g in l4.groupby("_filter"):
        d=np.hypot((g.ra_psf.values-ra)*np.cos(np.radians(DEC0)),g.dec_psf.values-dec)*3600
        idx=np.argsort(d)[:3]
        for j in idx:
            if d[j]<6:
                r=g.iloc[j]; print(f"L4 {name} {filt} sep {d[j]:.2f} ra_psf {r.ra_psf:.6f} dec_psf {r.dec_psf:.6f} kron_mag {31.4-2.5*np.log10(r.kron_flux) if r.kron_flux>0 else np.nan:.2f} label {r.label} ext {r.is_extended}",flush=True)

# main ridge points f158
ridge=pd.read_csv(f"{RES}/ridge_main_f158.csv")
print("main ridge f158 points:\n",ridge.to_string(),flush=True)
E_r=be+ridge.r.values*np.sin(np.radians(ridge.pa.values)); N_r=bn+ridge.r.values*np.cos(np.radians(ridge.pa.values))
# distance scatter wrt candidate centres (rel RA0 coords)
cands={"BCG_simbad":(be,bn),"fitted":(fc_e,fc_n)}
for nm,(ra,dec) in [("m18.83",(52.734634,-52.471075)),("SMH",(52.735833,-52.471194)),("m19.12",(52.732957,-52.472399))]:
    cands[nm]=sky_off(ra,dec)
for nm,(ce,cn) in cands.items():
    rr=np.hypot(E_r-ce,N_r-cn)
    print(f"centre {nm}: r median {np.median(rr):.2f} std {np.std(rr):.2f} MAD {1.4826*np.median(np.abs(rr-np.median(rr))):.2f} range {rr.min():.2f}-{rr.max():.2f}",flush=True)
# jackknife circle fit
def circle_fit(E,N):
    A=np.vstack([2*E,2*N,np.ones_like(E)]).T; b=E**2+N**2
    sol,*_=np.linalg.lstsq(A,b,rcond=None); xc,yc,c=sol; R=np.sqrt(max(c+xc**2+yc**2,0)); return xc,yc,R
xs=[];ys=[];Rs=[]
for k in range(len(E_r)):
    m=np.ones(len(E_r),bool); m[k]=False
    xc,yc,R=circle_fit(E_r[m],N_r[m]); xs.append(xc); ys.append(yc); Rs.append(R)
print(f"jackknife centre E {np.mean(xs):.2f}±{np.std(xs)*np.sqrt(len(xs)-1):.2f} N {np.mean(ys):.2f}±{np.std(ys)*np.sqrt(len(ys)-1):.2f} R {np.mean(Rs):.2f}±{np.std(Rs)*np.sqrt(len(Rs)-1):.2f}",flush=True)

# width via local excess per filter
P={}
for filt in ["f158","f062","f106","f146","f213"]:
    z=np.load(f"{RES}/polar_{filt}_BCG.npz"); P[filt]=dict(rc=z["rc"],pc=z["pc"],sub=z["sub"],sigma=float(z["sigma"]))
def local_width(filt,pa_list,r_list):
    rc_,pc_,sub=P[filt]["rc"],P[filt]["pc"],P[filt]["sub"]
    idx=[int(np.argmin(np.abs(pc_-p))) for p in pa_list]
    medp=np.nanmedian(sub[idx,:],axis=0)
    rpk=float(np.median(r_list)); j=int(np.argmin(np.abs(rc_-rpk)))
    # halo baseline linear between +-2as
    jl=int(np.argmin(np.abs(rc_-(rpk-2)))); jr=int(np.argmin(np.abs(rc_-(rpk+2))))
    base=np.interp(rc_,[rc_[jl],rc_[jr]],[medp[jl],medp[jr]])
    exc=medp-base
    pk=exc[j]; half=pk/2
    a=j
    while a>jl and exc[a]>half: a-=1
    b=j
    while b<jr and exc[b]>half: b+=1
    def interp(j1,j2):
        y1,y2=exc[j1],exc[j2]; return rc_[j1]+(half-y1)*(rc_[j2]-rc_[j1])/(y2-y1) if y2!=y1 else rc_[j1]
    rl=interp(a,a+1); rr=interp(b,b-1)
    return float(rr-rl),float(pk),float(rc_[j])
print("\nlocal-excess widths (main ridge PAs per filter track):",flush=True)
for filt in ["f158","f062","f106","f146","f213"]:
    try:
        tr=pd.read_csv(f"{RES}/ridge_main_{filt}.csv")
        w,pk,rpk=local_width(filt,tr.pa.values,tr.r.values)
        print(f"{filt}: FWHM {w:.2f}as peak_excess {pk:.4f} MJy/sr at r {rpk:.2f}  SB_excess mu={31.4-2.5*np.log10(pk*23504.4):.2f} mag/as2 (5sig lim mu={31.4-2.5*np.log10(5*P[filt]['sigma']*23504.4):.2f})",flush=True)
    except Exception as ex: print(filt,"FAIL",ex,flush=True)

# pooled pixels for aperture photometry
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
FACTOR=71.1009  # nJy per (MJy/sr * pixel)
def aperture(filt,ce,cn,rap=0.6,r1=1.2,r2=2.0):
    s=pooled[filt]; d=np.hypot(s["E"]-ce,s["N"]-cn)
    ap=d<=rap; ann=(d>=r1)&(d<=r2)
    if ap.sum()<10 or ann.sum()<10: return np.nan,np.nan,0,0
    bg=np.median(s["V"][ann]); mad=1.4826*np.median(np.abs(s["V"][ann]-bg))
    flux=np.sum(s["V"][ap]-bg)*FACTOR
    sig=mad*np.sqrt(ap.sum()+ap.sum()**2/max(ann.sum(),1))*FACTOR
    return float(flux),float(sig),int(ap.sum()),int(ann.sum())
def mag(fl): return 31.4-2.5*np.log10(fl) if fl>0 else np.nan
# 5 ridge positions from f158 track (evenly spaced indices)
idxs=np.linspace(0,len(ridge)-1,5).round().astype(int)
apos=[(float(E_r[i]),float(N_r[i]),float(ridge.pa.values[i]),float(ridge.r.values[i])) for i in idxs]
print("\nridge aperture positions (E,N rel RA0):",apos,flush=True)
rows=[]
for filt in ["f158","f062","f106","f146","f213"]:
    for k,(ce,cn,pa,r) in enumerate(apos):
        fl,sg,na,nn=aperture(filt,ce,cn)
        flc,sgc,_,_=aperture(filt,ce+2*r*np.sin(np.radians(pa)),cn+2*r*np.cos(np.radians(pa)))  # counter: antipode approx (E,N -> -E,-N rel BCG)
        # proper antipode rel BCG:
        cee=2*be-ce; cnn=2*bn-cn
        flc,sgc,_,_=aperture(filt,cee,cnn)
        rows.append(dict(kind="strand",filter=filt,k=k,pa=pa,r=r,flux_nJy=fl,sig_nJy=sg,mag=mag(fl),counter_flux=flc,counter_sig=sgc,counter_mag=mag(flc)))
    fl,sg,na,nn=aperture(filt,be,bn,rap=1.6,r1=2.4,r2=2.8)
    rows.append(dict(kind="BCG_r1.6",filter=filt,k=-1,pa=np.nan,r=np.nan,flux_nJy=fl,sig_nJy=sg,mag=mag(fl),counter_flux=np.nan,counter_sig=np.nan,counter_mag=np.nan))
    fl,sg,na,nn=aperture(filt,be,bn)
    rows.append(dict(kind="BCG_r0.6",filter=filt,k=-1,pa=np.nan,r=np.nan,flux_nJy=fl,sig_nJy=sg,mag=mag(fl),counter_flux=np.nan,counter_sig=np.nan,counter_mag=np.nan))
ap=pd.DataFrame(rows); ap.to_csv(f"{RES}/aperture_photometry.csv",index=False)
print(ap.to_string(),flush=True)
# summed strand fluxes per filter
for filt,g in ap[ap.kind=="strand"].groupby("filter"):
    F=g.flux_nJy.sum(); S=np.sqrt((g.sig_nJy**2).sum()); Fc=g.counter_flux.sum(); Sc=np.sqrt((g.counter_sig**2).sum())
    print(f"{filt} strand sum flux {F:.0f}±{S:.0f} nJy mag {mag(F):.2f} | counter sum {Fc:.0f}±{Sc:.0f} mag {mag(Fc):.2f}",flush=True)
for a,b in [("f062","f158"),("f106","f158"),("f146","f158"),("f213","f158")]:
    ga=ap[(ap.kind=="strand")&(ap["filter"]==a)]; gb=ap[(ap.kind=="strand")&(ap["filter"]==b)]
    Fa=ga.flux_nJy.sum(); Fb=gb.flux_nJy.sum(); Sa=np.sqrt((ga.sig_nJy**2).sum()); Sb=np.sqrt((gb.sig_nJy**2).sum())
    col=mag(Fa)-mag(Fb); ecol=1.0857*np.sqrt((Sa/Fa)**2+(Sb/Fb)**2) if Fa>0 and Fb>0 else np.nan
    ba=ap[(ap.kind=="BCG_r0.6")&(ap["filter"]==a)].iloc[0]; bb=ap[(ap.kind=="BCG_r0.6")&(ap["filter"]==b)].iloc[0]
    bcol=ba.mag-bb.mag
    print(f"strand colour {a}-{b} = {col:.3f}±{ecol:.3f} | BCG r0.6 colour {bcol:.3f} | diff {col-bcol:+.3f}",flush=True)

# counterimage polar search (survey CSV, BCG centre)
surv=pd.read_csv(f"{RES}/peak_survey.csv")
b=surv[surv.centre=="BCG"]
meanpa=float(np.mean(ridge.pa.values)); rmed=float(np.median(ridge.r.values))
print(f"\nridge mean PA {meanpa:.0f} rmed {rmed:.2f}; antipode PA {(meanpa+180)%360:.0f}",flush=True)
for filt in ["f158","f062"]:
    bf=b[b["filter"]==filt]
    m=np.abs(((bf.pa.values-(meanpa+180)+180)%360)-180)<=90
    m&= (bf.r.values>=0.7*rmed)&(bf.r.values<=1.3*rmed)
    sub=bf[m].sort_values("snr",ascending=False)
    print(f"{filt} counter-sector peaks (PA antipode±90, r 0.7-1.3x): n={len(sub)} top:\n",sub.head(12).to_string(),flush=True)

# companions: sample2 within 30as of ridge polyline (rel BCG coords)
def dist_to_polyline(px,py,xs,ys):
    best=1e9
    for i in range(len(xs)-1):
        x1,y1,x2,y2=xs[i],ys[i],xs[i+1],ys[i+1]
        dx,dy=x2-x1,y2-y1; L2=dx*dx+dy*dy
        t=0 if L2==0 else max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2))
        best=min(best,np.hypot(px-(x1+t*dx),py-(y1+t*dy)))
    return best
xs=E_r-be; ys=N_r-bn
e2,n2=sky_off(s2.ra.values,s2.dec.values)
rows2=[]
for j in range(len(s2)):
    px,py=e2[j]-be,n2[j]-bn
    if np.hypot(px,py)>35: continue
    rows2.append(dict(ra=s2.ra.values[j],dec=s2.dec.values[j],m158=s2.m158.values[j],C1=s2.C1.values[j],
                      r_BCG=float(np.hypot(px,py)),pa_BCG=float(np.degrees(np.arctan2(px,py))%360),
                      dist_ridge=float(dist_to_polyline(px,py,xs,ys))))
comp=pd.DataFrame(rows2).sort_values("dist_ridge")
comp.to_csv(f"{RES}/companions.csv",index=False)
print("\nnearest-to-ridge sample2 sources (r_BCG<35as):\n",comp.head(25).to_string(),flush=True)
print("DONE")
