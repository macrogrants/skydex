import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_lensedgal")
import l3io, cellwcs
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("work/muse_lensedgal/pixel",exist_ok=True)
PX=0.055  # arcsec/pixel
APER_R=5.5  # px ~0.30 arcsec
plist=pd.read_csv("work/muse_lensedgal/pixel_list.csv",low_memory=False)
print("pixel systems",len(plist),plist.groupby(["control","prog"]).size().to_dict(),flush=True)

# L3 keys index
keys=[]
with open("data/index/keys.tsv") as fh:
    for line in fh:
        k=line.split("\t")[0]
        if "_coadd.asdf" in k: keys.append(k)
def first_key(prog,cell,filt):
    pat=f"/{prog}/L3/"
    cand=sorted([k for k in keys if pat in k and cell in k and f"_{filt}_coadd" in k])
    return cand[0] if cand else None
def all_keys(prog,cell,filt):
    pat=f"/{prog}/L3/"
    return sorted([k for k in keys if pat in k and cell in k and f"_{filt}_coadd" in k])

def aper(img,x,y,r=APER_R):
    xi,yi=int(round(x)),int(round(y)); H=18
    y0,y1=max(0,yi-H),min(img.shape[0],yi+H+1); x0,x1=max(0,xi-H),min(img.shape[1],xi+H+1)
    s=img[y0:y1,x0:x1].astype(float)
    yy,xx=np.mgrid[y0:y1,x0:x1]
    d2=(xx-x)**2+(yy-y)**2
    disk=d2<=r*r; ann=(d2>=10**2)&(d2<=16**2)
    bg=np.nanmedian(s[ann]); npix=int(disk.sum())
    flux=np.nansum(s[disk])-bg*npix
    mad=np.nanmedian(np.abs(s[ann]-bg))*1.4826
    sig=mad*np.sqrt(npix)
    return float(flux),float(sig),float(bg),float(mad),npix

def moments(img,x,y,half=5):
    xi,yi=int(round(x)),int(round(y))
    y0,y1=yi-half,yi+half+1; x0,x1=xi-half,xi+half+1
    if y0<0 or x0<0 or y1>img.shape[0] or x1>img.shape[1]: return (np.nan,)*6
    s=img[y0:y1,x0:x1].astype(float)
    yy,xx=np.mgrid[y0:y1,x0:x1]
    border=np.concatenate([s[0,:],s[-1,:],s[:,0],s[:,-1]])
    bg=np.nanmedian(border); w=np.clip(np.nan_to_num(s-bg),0,None)
    if w.sum()<=0: return (np.nan,)*6
    mx=(w*xx).sum()/w.sum(); my=(w*yy).sum()/w.sum()
    vx=(w*(xx-mx)**2).sum()/w.sum(); vy=(w*(yy-my)**2).sum()/w.sum(); vxy=(w*(xx-mx)*(yy-my)).sum()/w.sum()
    tr=vx+vy; det=vx*vy-vxy*vxy; disc=np.sqrt(max(tr*tr/4-det,0)); l1=tr/2+disc; l2=max(tr/2-disc,1e-9)
    # major axis PA (deg, image coords, from +x axis)
    pa=np.degrees(0.5*np.arctan2(2*vxy,vx-vy))%180
    # arctan2 eigenvector formula gives direction of max variance modulo 180 via above is approximate when vx<vy; refine:
    theta=0.5*np.arctan2(2*vxy,vx-vy)
    # evaluate variance along theta and theta+90, pick larger
    def var_along(t):
        return vx*np.cos(t)**2+2*vxy*np.cos(t)*np.sin(t)+vy*np.sin(t)**2
    if var_along(theta+np.pi/2)>var_along(theta): theta+=np.pi/2
    pa=np.degrees(theta)%180
    return float(mx),float(my),float(np.sqrt(max(l1,0))),float(np.sqrt(l2)),float(pa),float(s.max()-bg)

def sharpness(img,x,y):
    xi,yi=int(round(x)),int(round(y)); half=5
    s=img[yi-half:yi+half+1,xi-half:xi+half+1].astype(float)
    if not np.isfinite(s).any(): return 0
    border=np.concatenate([s[0,:],s[-1,:],s[:,0],s[:,-1]]); bg=np.nanmedian(border)
    peak=np.nanmax(s); thr=bg+0.5*(peak-bg)
    m=s>thr
    # BFS from peak pixel
    pi,pj=np.unravel_index(np.nanargmax(s),s.shape)
    seen=set([(pi,pj)]); stack=[(pi,pj)]
    while stack:
        a,b=stack.pop()
        for da,db in [(1,0),(-1,0),(0,1),(0,-1)]:
            na,nb=a+da,b+db
            if 0<=na<m.shape[0] and 0<=nb<m.shape[1] and m[na,nb] and (na,nb) not in seen:
                seen.add((na,nb)); stack.append((na,nb))
    return len(seen)

def tau_deg(pa_major, dx, dy):
    # tangent direction angle (major-axis line convention, deg from +x, mod 180)
    rad=np.degrees(np.arctan2(dy,dx))%180
    tang=(rad+90)%180
    d=abs(pa_major-tang)%180
    return float(min(d,180-d))

rows=[]; verdicts=[]; cutouts={}
# group by (prog, cell)
plist["sysid"]=plist.control.astype(str)+"_"+plist.prog.astype(str)+"_"+plist.pixel_rank.astype(str)
ONLY=os.environ.get("PIXEL_ONLY","")
if ONLY:
    keep=set(ONLY.split(","))
    plist=plist[plist.sysid.isin(keep)].reset_index(drop=True)
    print("PIXEL_ONLY filter:",len(plist),sorted(keep),flush=True)
groups={}
for _,r in plist.iterrows():
    groups.setdefault((str(r.prog),r.lens_cell),[]).append(r)

for (prog,cell),sysrows in sorted(groups.items()):
    filts=sorted(set([r.lens_B for r in sysrows]+["f158"]))
    arrays={}
    for filt in filts:
        candkeys=all_keys(prog,cell,filt)
        if not candkeys: continue
        chosen=None
        for key in candkeys:
            print("fetch",prog,cell,filt,key,flush=True)
            arr=l3io.read_array(key,"data")
            # coverage test: finite fraction in 21x21 patch at any lens in group
            ok=False
            for r0 in sysrows:
                lx0,ly0=cellwcs.sky2pix(prog,cell,r0.lens_ra,r0.lens_dec)
                xi0,yi0=int(round(lx0)),int(round(ly0))
                patch=arr[max(0,yi0-10):yi0+11,max(0,xi0-10):xi0+11]
                if patch.size and np.isfinite(patch).mean()>0.5: ok=True; break
            if ok:
                chosen=arr; print("  covered",key,flush=True); break
            else:
                print("  NOT covered, trying next visit",flush=True); del arr
        if chosen is not None: arrays[filt]=chosen
    for r in sysrows:
        B=r.lens_B; thresh=0.5 if B=="f062" else 0.4
        lx,ly=cellwcs.sky2pix(prog,cell,r.lens_ra,r.lens_dec)
        feats=[("feat1",r.feat1_ra,r.feat1_dec)]
        if r.tier=="D": feats.append(("feat2",r.feat2_ra,r.feat2_dec))
        meas={}
        for lab,ra,dec in [("lens",r.lens_ra,r.lens_dec)]+feats:
            x,y=cellwcs.sky2pix(prog,cell,ra,dec)
            rec=dict(sysid=r.sysid,control=r.control,prog=prog,cell=cell,tier=r.tier,label=lab,ra=float(ra),dec=float(dec),
                     pix_x=float(x),pix_y=float(y),dx_arcsec=float((x-lx)*PX),dy_arcsec=float((y-ly)*PX))
            rec["rho_arcsec"]=float(np.hypot(rec["dx_arcsec"],rec["dy_arcsec"])) if lab!="lens" else 0.0
            for filt in filts:
                if filt not in arrays: continue
                img=arrays[filt]
                flux,sig,bg,mad,npix=aper(img,x,y)
                rec[f"flux_{filt}"]=flux*71.05; rec[f"sn_{filt}"]=flux/sig if sig>0 else np.nan
                rec[f"mag_{filt}"]=31.4-2.5*np.log10(flux*71.05) if flux>0 else np.nan
                mx,my,maj,minor,pa,pk=moments(img,x,y,half=5 if lab!="lens" else 10)
                rec[f"maj_{filt}"]=maj; rec[f"min_{filt}"]=minor; rec[f"pa_{filt}"]=pa
                if lab!="lens" and filt=="f158":
                    rec["centroid_off_arcsec"]=float(np.hypot(mx-x,my-y)*PX)
                    rec["tau_f158"]=tau_deg(pa, x-lx, y-ly) if np.isfinite(pa) else np.nan
                    rec["sharp_f158"]=sharpness(img,x,y)
                    mx2,my2,maj2,minor2,pa2,pk2=moments(img,x,y,half=10)
                    rec["maj21_f158"]=maj2; rec["min21_f158"]=minor2
            if B in filts and "f158" in filts and np.isfinite(rec.get(f"mag_{B}",np.nan)) and np.isfinite(rec.get("mag_f158",np.nan)):
                rec["Cpix"]=float(rec[f"mag_{B}"]-rec["mag_f158"])
            else:
                rec["Cpix"]=np.nan
            meas[lab]=rec; rows.append(rec)
        # verdict (pre-known-check)
        reasons=[]
        L=meas["lens"]; det_ok=True; col_ok=True
        for lab,_ra,_dec in feats:
            m=meas[lab]
            snB=m.get(f"sn_{B}",np.nan); sn158=m.get("sn_f158",np.nan)
            ndet=sum(1 for f in filts if np.isfinite(m.get(f"sn_{f}",np.nan)) and m.get(f"sn_{f}",0)>=5)
            if not (ndet>=2 and (m.get("centroid_off_arcsec",99)<=0.5)):
                det_ok=False; reasons.append(f"{lab}:det/centroid(ndet5={ndet},off={m.get('centroid_off_arcsec',np.nan):.2f})")
            if not np.isfinite(m.get("Cpix",np.nan)) or not np.isfinite(L.get("Cpix",np.nan)) or (L["Cpix"]-m["Cpix"]<thresh):
                col_ok=False; reasons.append(f"{lab}:contrast({L.get('Cpix',np.nan):.2f}vs{m.get('Cpix',np.nan):.2f}<{thresh})")
        if len(feats)==2:
            if abs(meas["feat1"].get("Cpix",np.nan)-meas["feat2"].get("Cpix",np.nan))>0.5:
                col_ok=False; reasons.append("featcolour-diff>0.5")
        def ext_tang(m):
            maj=m.get("maj_f158",np.nan); minor=m.get("min_f158",np.nan)
            return np.isfinite(maj) and np.isfinite(minor) and minor>0 and (maj/minor>=1.5) and np.isfinite(m.get("tau_f158",np.nan)) and m["tau_f158"]<=35
        def core_like(m):
            # large red extended source centred on feature
            return (np.isfinite(m.get("maj21_f158",np.nan)) and m["maj21_f158"]>8 and np.isfinite(m.get("Cpix",np.nan)) and np.isfinite(L.get("Cpix",np.nan)) and (L["Cpix"]-m["Cpix"]<0.3))
        morph_ok=False
        if len(feats)==1:
            morph_ok=False  # singles never claimed; still classify below
        else:
            if any(ext_tang(meas[l]) for l,_a,_d in feats):
                morph_ok=True
            elif all((meas[l].get("sharp_f158",0)>=3 and not core_like(meas[l])) for l,_a,_d in feats):
                morph_ok=True
            else:
                reasons.append("morphology")
        # per-feature labels
        labels={}
        for lab,_a,_d in feats:
            m=meas[lab]
            ndet=sum(1 for f in filts if np.isfinite(m.get(f"sn_{f}",np.nan)) and m.get(f"sn_{f}",0)>=3)
            if core_like(m): labels[lab]="neighbour"
            elif m.get("sharp_f158",0)<3 or ndet<2 or m.get("centroid_off_arcsec",99)>0.5: labels[lab]="artefact"
            elif ext_tang(m): labels[lab]="arc-candidate"
            elif np.isfinite(m.get("maj_f158",np.nan)) and np.isfinite(m.get("min_f158",np.nan)) and m.get("min_f158",1)>0 and m["maj_f158"]/m["min_f158"]>=1.5:
                labels[lab]="tidal/spiral-arm(radial-extended)"
            elif r.tier=="D": labels[lab]="arc-candidate(compact-double)"
            else: labels[lab]="neighbour"
        tierD = (r.tier=="D")
        passed = bool(tierD and det_ok and col_ok and morph_ok)
        if not tierD: reasons.append("single-no-counterimage")
        verdicts.append(dict(sysid=r.sysid,control=r.control,prog=prog,cell=cell,tier=r.tier,lens_ra=float(r.lens_ra),lens_dec=float(r.lens_dec),
                             lens_mag158f4=float(r.lens_mag158f4),lens_C=float(r.lens_C),massproxy=float(r.massproxy),
                             feat1_label=labels.get("feat1",""),feat2_label=labels.get("feat2",""),
                             rho1=float(meas["feat1"]["rho_arcsec"]),rho2=float(meas["feat2"]["rho_arcsec"]) if "feat2" in meas else np.nan,
                             Cpix_lens=float(L.get("Cpix",np.nan)),Cpix1=float(meas["feat1"].get("Cpix",np.nan)),
                             Cpix2=float(meas["feat2"].get("Cpix",np.nan)) if "feat2" in meas else np.nan,
                             tau1=float(meas["feat1"].get("tau_f158",np.nan)),tau2=float(meas["feat2"].get("tau_f158",np.nan)) if "feat2" in meas else np.nan,
                             angle_cat=float(r.angle) if np.isfinite(r.angle) else np.nan,sep_cat=float(r.sep) if np.isfinite(r.sep) else np.nan,
                             verdict="PASS_PIXEL_PREKNOWN" if passed else "REJECTED",reasons=";".join(reasons)))
        # cutouts + PNG
        H=110; xi,yi=int(round(lx)),int(round(ly))
        store={}
        for filt in filts:
            if filt in arrays:
                cut=arrays[filt][yi-H:yi+H+1,xi-H:xi+H+1].astype(np.float32)
                store[filt]=cut
        if store:
            np.savez_compressed(f"work/muse_lensedgal/pixel/{r.sysid}.npz",lens_xy=np.array([lx,ly]),**store)
            fig,axes=plt.subplots(1,3,figsize=(12,4))
            for axi,filt in enumerate(filts[:2]):
                if filt not in store: continue
                cut=store[filt]; v=np.nanpercentile(cut,[1,99.5])
                axes[axi].imshow(np.arcsinh(np.nan_to_num(cut)),vmin=np.arcsinh(v[0]),vmax=np.arcsinh(v[1]),cmap="viridis",origin="lower")
                axes[axi].set_title(f"{filt} {prog} {r.sysid}"); axes[axi].set_xlim(0,cut.shape[1]); axes[axi].set_ylim(0,cut.shape[0])
            if len(filts)>=2 and filts[0] in store and "f158" in store:
                def norm(c):
                    lo,hi=np.nanpercentile(c,[50,99.8]); return np.clip((c-lo)/(hi-lo+1e-9),0,1)
                b=filts[0]
                rgb=np.dstack([norm(store["f158"]),norm((store["f158"]+store[b])/2),norm(store[b])])
                axes[2].imshow(rgb,origin="lower"); axes[2].set_title(f"colour R=f158 B={b}")
            for ax in axes:
                for lab,_ra,_dec in [("lens",r.lens_ra,r.lens_dec)]+feats:
                    x,y=cellwcs.sky2pix(prog,cell,_ra,_dec)
                    ax.plot(x-(lx-H),y-(ly-H),marker="+",ms=13,mew=2,color="red" if lab=="lens" else "cyan")
                    ax.text(x-(lx-H)+3,y-(ly-H)+3,lab,color="red" if lab=="lens" else "cyan",fontsize=10)
            fig.tight_layout(); fig.savefig(f"work/muse_lensedgal/pixel/{r.sysid}.png",dpi=110); plt.close(fig)
    for f in filts:
        if f in arrays: del arrays[f]

suf="_fix" if ONLY else ""
pd.DataFrame(rows).to_csv(f"work/muse_lensedgal/pixel/photometry{suf}.csv",index=False)
v=pd.DataFrame(verdicts); v.to_csv(f"work/muse_lensedgal/pixel/verdicts{suf}.csv",index=False)
print(v.groupby(["control","tier","verdict"]).size().to_string())
print(v[v.verdict=="PASS_PIXEL_PREKNOWN"].to_string(index=False))
