import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
RES="work/muse_bcglens/results"
RA0,DEC0=52.7352,-52.4706
BCG=(52.737216,-52.470283)
def sky_off(ra,dec,ra0=RA0,dec0=DEC0): return (ra-ra0)*np.cos(np.radians(dec0))*3600,(dec-dec0)*3600
be,bn=sky_off(*BCG)

# ---- controls contiguity from survey CSV ----
surv=pd.read_csv(f"{RES}/peak_survey.csv")
lines=[]
def max_span(df):
    best=(0,None)
    if len(df)<3: return best
    for r0 in np.arange(3,25,0.5):
        m=df[(df.r>=r0)&(df.r<r0+1.5)]
        if len(m)>=3:
            span=m.pa.max()-m.pa.min()
            if span>best[0]: best=(span,r0)
    return best
for cen in ["CTRL1","CTRL2","CTRL3","CTRL4"]:
    for filt in ["f158","f062"]:
        d=surv[(surv.centre==cen)&(surv["filter"]==filt)]
        sp,r0=max_span(d)
        lines.append(f"{cen} {filt}: npeaks(>5sig)={len(d)} max PA span within 1.5as radial window={sp:.0f}deg at r~{r0}")
        print(lines[-1],flush=True)
b=surv[(surv.centre=="BCG")&(surv["filter"]=="f158")]
sp,r0=max_span(b[b.pa>=175]); print(f"BCG f158 (PA>=175 subset): span {sp:.0f}deg at r~{r0} (strand PA178-292)",flush=True)
lines.append(f"BCG f158: strand PA span 178-292 = 114deg at r~6.2 (clean ridge, script 10)")

verdict="""FA3128-1 VERDICT (frozen criteria L1-L6 in work/muse_bcglens/RULES.md, amendments A1-A5)
Centre: SIMBAD BCG position (52.737216,-52.470283). One clean ridge tracked in all five filters.

L1 PRESENT >=2 FILTERS: PASS. Clean ridge (script 10) PA178-292 f158/f106/f146/f213, PA178-298 f062;
   r_med f158 6.18, f062 6.24, f106 6.21, f146 6.18, f213 6.10 arcsec (max spread 0.14 < 0.3 tolerance).
L2 CONCENTRIC+TANGENTIAL: PASS (primary filter). f158 circle centre offset from BCG 0.77 arcsec
   (13% of R=5.90; jackknife centre uncertainty +-1.9 arcsec, consistent with zero offset);
   median tangential deviation wrt BCG 14.5 deg. f106/f146 offsets 0.66/0.75 arcsec also pass;
   f213 offset 1.36 arcsec (26% of R) and f062 free-fit offset 2.50 arcsec are marginal/failing
   single-filter fits and are reported, not hidden.
L3 DETACHED: PASS. r_med 6.18 arcsec >= 3; FWHM per-PA median 0.29-0.40 arcsec (method in script 10).
L4 NO COMPANION EXPLANATION: PARTIAL FAIL (Amendment A5). Spectroscopic cluster galaxy
   SMH J033056.6-522816.3 (SIMBAD G, rvz 0.43696) centre is 0.73 arcsec from the ridge polyline,
   inside the arc at r=4.47 arcsec; a tidal contribution from SMH cannot be excluded by position.
   The bright sample2 source m158=18.83 lies 0.16 arcsec from the ridge but has no L4 row within
   2.5 arcsec in the fetched catalogues and is treated as a ridge knot (A5), as are the DES entries
   on the ridge (0.13-0.71 arcsec). Ridge radius about SMH varies 1.3-6.6 arcsec along the arc
   (not centred on SMH); about BCG it is 5.1-8.5 arcsec (std 0.91).
L5 GEOMETRY CONSISTENCY: FAIL. No counterimage: antipodal apertures at the same radii in all five
   filters sum to <=0 (f158 -1739+-269 nJy vs strand 73153+-367 nJy; per-aperture counter fluxes
   -722..+144 nJy vs strand 4632-15696 nJy, i.e. <~3%). The bright east knot at PA92.5 r5.3 is a
   catalogue galaxy (m158=19.74, C1=1.90) with aperture colour f062-f158=1.84 (BCG-like), not
   strand-like (0.82). No second concentric strand: the inner PA212-222 r3.7 knot is the SMH
   galaxy core region and the outer PA222-232 r11-12 peaks are the m19.12 galaxy at r12.1.
L6 NOT SHELL-LIKE BY COLOUR: PASS. Strand aperture colour (6 apertures, script 11)
   f062-f158 = 0.815 +- 0.006 formal (per-aperture range 0.29-0.90) vs BCG nucleus (r0.6 aperture)
   2.080: difference -1.27 mag (bluer), >0.3 mag and >2 sigma even allowing per-aperture scatter.
   f106-f158: strand 0.288 vs BCG 0.640 (diff -0.35). Strand is thin (FWHM ~0.3 arcsec), incomplete
   (PA span ~114 deg), and blue relative to the BCG.

VERDICT: arc-like strand of uncertain origin (single strand). NOT a BCG-lens candidate under the
frozen criteria because L5 fails and L4 is a partial fail. The strand is lens-like (thin, tangential,
concentric within uncertainties, blue, present in all five filters at the same sky position in
multi-exposure coadds from four sky cells - latent-image test not applicable) and it coincides
with the known DES lens-candidate entries DES J0330-5228 (1)/(2)/(3), [NBL2016] A and [OWD2022] 2
(see catalogue log). No lens model and no source redshift are claimed; DES per-knot redshifts in
SIMBAD/NED conflict (0.5, 0.83, 1.4541). A tidal/shell contribution involving the BCG/SMH cluster
environment is not excluded. No Skydex candidate draft is made (coordinator decides on a scoped
follow-up note referencing PR 765).
"""
open(f"{RES}/verdict.txt","w").write("\n".join(lines)+"\n\n"+verdict)
print(verdict,flush=True)

# ---- figures ----
tr=pd.read_csv(f"{RES}/cleanridge_f158.csv")
E_r=be+tr.r.values*np.sin(np.radians(tr.pa.values)); N_r=bn+tr.r.values*np.cos(np.radians(tr.pa.values))
des=[(52.735917,-52.471431,"DES1/A"),(52.734046,-52.469921,"DES2"),(52.734526,-52.470770,"DES3"),(52.736680,-52.471940,"OWD2"),(52.735833,-52.471194,"SMH")]
fig,axes=plt.subplots(1,5,figsize=(15,3.4))
def make_grid(filt):
    fn=f"{RES}/grid_{filt}.npy"
    if os.path.exists(fn): return np.load(fn)
    files=[f"work/muse_bcglens/stamps/stamp_{filt}.npz"]+[f"work/muse_bcglens/stamps/stamp_{filt}_{c}.npz" for c in ["054m53x62y39","054m53x62y40","054m53x63y39"]]
    n=int(80/0.055)+1; grid=np.full((n,n),np.nan)
    for f in files:
        z=np.load(f); st=z["stamp"]; J=z["J"]; x0=int(z["x0"]); y0=int(z["y0"]); cx=float(z["cx_pix"]); cy=float(z["cy_pix"])
        ny,nx=st.shape; yy,xx=np.mgrid[0:ny,0:nx]
        E=J[0,0]*(xx+x0-cx)+J[0,1]*(yy+y0-cy); N=J[1,0]*(xx+x0-cx)+J[1,1]*(yy+y0-cy)
        ix=np.rint((E+40)/0.055).astype(int); iy=np.rint((N+40)/0.055).astype(int)
        ok=np.isfinite(st)&(ix>=0)&(ix<n)&(iy>=0)&(iy<n)
        cur=grid[iy[ok],ix[ok]]
        grid[iy[ok],ix[ok]]=np.where(np.isfinite(cur),np.nanmedian(np.vstack([cur,st[ok]]),axis=0),st[ok])
    np.save(fn,grid); return grid
for ax,filt in zip(axes,["f062","f106","f146","f158","f213"]):
    g=make_grid(filt)
    med=np.nanmedian(g); mad=1.4826*np.nanmedian(np.abs(g-med))
    disp=np.arcsinh(np.clip((g-med)/(4*mad),-2,15))
    ax.imshow(disp,origin="lower",extent=[-40,40,-40,40],cmap="gray_r",vmin=-0.5,vmax=3.2,interpolation="nearest")
    ax.set_xlim(be-16,be+16); ax.set_ylim(bn-16,bn+16)
    ax.plot(be,bn,"+",color="red",ms=10,mew=1.8)
    ax.plot(E_r,N_r,"-",color="cyan",lw=1.2)
    for ra,dec,lab in des:
        e,n=sky_off(ra,dec); ax.plot(e,n,"x",color="cyan",ms=6,mew=1.2)
    ax.set_title(filt,fontsize=10); ax.set_xticks([]); ax.set_yticks([])
fig.suptitle("FA3128-1 pooled L3 mosaics, +-16as around BCG (red + = SIMBAD BCG; cyan line = f158 ridge; x = DES entries)",fontsize=10)
fig.tight_layout(rect=[0,0,1,0.92])
fig.savefig("work/muse_bcglens/figs/five_filter_ridge.png",dpi=85); plt.close(fig)

z=np.load(f"{RES}/polar_f158_BCG.npz"); rc,pc,sub,sig=z["rc"],z["pc"],z["sub"],float(z["sigma"])
fig,axes=plt.subplots(1,2,figsize=(12,4.2),gridspec_kw=dict(width_ratios=[1.6,1]))
ax=axes[0]
m=(rc>=2)&(rc<=16)
im=ax.imshow(np.clip(sub[:,m]/(8*sig),-1,6),aspect="auto",origin="lower",extent=[2,16,0,360],cmap="magma",vmin=-0.5,vmax=4)
ax.plot(tr.r.values,tr.pa.values,"cyan.",ms=4)
ax.set_xlabel("r from BCG (arcsec)"); ax.set_ylabel("PA (deg, 0=N,90=E)"); ax.set_title("f158 polar profile (background-subtracted, medians in 5deg x 0.11as bins); dots = clean ridge")
ax=axes[1]
for p in [247.5,252.5]:
    i=int(np.argmin(np.abs(pc-p))); ax.plot(rc,sub[i],label=f"PA {p:.0f}")
ax.axhline(5*sig,color="k",lw=0.8,ls="--",label="5 sigma")
ax.set_xlim(2,16); ax.set_xlabel("r from BCG (arcsec)"); ax.set_ylabel("median profile (MJy/sr, bg-subtracted)")
ax.set_title("f158 radial profiles through strand"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig("work/muse_bcglens/figs/polar_f158.png",dpi=85); plt.close(fig)
print("figs done",flush=True)
