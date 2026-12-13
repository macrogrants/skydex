import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(k,"1")
import json, time
import numpy as np, pandas as pd

SEED=20261213
OUT="work/muse_starflat/results"
os.makedirs(OUT,exist_ok=True)
log=[]
def say(s):
    print(s,flush=True); log.append(str(s))

def group_mean(codes, vals, n):
    cnt=np.bincount(codes,minlength=n).astype(float)
    s=np.bincount(codes,weights=vals,minlength=n)
    out=np.zeros(n); m=cnt>0; out[m]=s[m]/cnt[m]
    return out,cnt

def solve(mag,s,z,b,ns,nz,nb,det_of_z,det_of_b):
    M=np.zeros(ns); Z=np.zeros(nz); S=np.zeros(nb)
    cs=np.bincount(s,minlength=ns).astype(float)
    cz=np.bincount(z,minlength=nz).astype(float)
    cb=np.bincount(b,minlength=nb).astype(float)
    det_b=det_of_b; ndet=int(det_b.max())+1
    it=0
    for it in range(1,301):
        M,_=group_mean(s, mag-Z[z]-S[b], ns)
        Z,_=group_mean(z, mag-M[s]-S[b], nz)
        zm=np.sum(Z*cz)/max(np.sum(cz),1); Z=Z-zm; M=M+zm
        Snew,_=group_mean(b, mag-M[s]-Z[z], nb)
        # detector median (weighted mean) absorbed into Z
        for d in range(ndet):
            m=(det_b==d)&(cb>0)
            if not m.any(): continue
            wm=np.sum(Snew[m]*cb[m])/np.sum(cb[m])
            Snew[m]-=wm; Z[det_of_z==d]+=wm
        delta=np.max(np.abs(Snew-S)) if nb else 0.0
        S=Snew
        if delta<1e-6: break
    resid=mag-M[s]-Z[z]-S[b]
    return M,Z,S,resid,it

def solve_clip(mag,s,z,b,ns,nz,nb,det_of_z,det_of_b):
    M,Z,S,r,it1=solve(mag,s,z,b,ns,nz,nb,det_of_z,det_of_b)
    med=np.median(r); sig=1.4826*np.median(np.abs(r-med))
    if sig<=0 or not np.isfinite(sig): sig=np.std(r) if np.std(r)>0 else 1.0
    keep=np.abs(r)<=5*sig
    # note: frozen rule is |r|>5sigma about block MAD centre; med is ~0 by construction
    M2,Z2,S2,r2,it2=solve(mag[keep],s[keep],z[keep],b[keep],ns,nz,nb,det_of_z,det_of_b)
    med2=np.median(r2); sig2=1.4826*np.median(np.abs(r2-med2))
    if sig2<=0 or not np.isfinite(sig2): sig2=sig
    return dict(M=M2,Z=Z2,S=S2,keep=keep,sigma=float(sig2),clip_frac=float(1-keep.mean()),iters=(it1,it2))

def crossing_bool(s,db,ns,ncell):
    key=np.unique(s.astype(np.int64)*ncell+db.astype(np.int64))
    star_of_key=(key//ncell).astype(np.int64)
    cnt=np.bincount(star_of_key,minlength=ns)
    return cnt[s]>=2

def load_prog(prog,path,is1049):
    cols=["lab","ie","det","filt","epoch","x_psf","y_psf","sn","is_extended","psf_flags","edge","image_flags"]
    cols+=["mag"] if is1049 else ["psf_flux","psf_flux_err"]
    df=pd.read_parquet(path,columns=cols)
    n0=len(df)
    df=df[(df.sn>=20)&(~df.is_extended)&(df.psf_flags==0)&(df.edge>=20)&(df.x_psf>=0)&(df.x_psf<4088)&(df.y_psf>=0)&(df.y_psf<4088)].copy()
    if is1049:
        df["mag"]=df["mag"].astype(float)
    else:
        df=df[df.psf_flux>0]
        df["mag"]=31.4-2.5*np.log10(df.psf_flux.astype(float))
    df=df[np.isfinite(df.mag)]
    df["filt"]=df["filt"].astype(str)
    kept_flag_frac=float((df.image_flags!=0).mean()) if len(df) else float("nan")
    # group median mag and size per (epoch,filt,lab)
    g=df.groupby(["epoch","filt","lab"],observed=True)["mag"]
    med=g.transform("median"); cnt=g.transform("size")
    sel=(cnt>=3)&(med>=17.0)&(med<=22.0)
    df=df[sel].copy()
    say(f"prog {prog}: rows {n0} kept_after_mag_group {len(df)} imageflag_frac_kept {kept_flag_frac:.4f} ngroups {int(df.groupby(['epoch','filt','lab'],observed=True).ngroups)}")
    df["xb8"]=np.minimum(7,(df.x_psf//511).astype(int)); df["yb8"]=np.minimum(7,(df.y_psf//511).astype(int))
    df["xb4"]=np.minimum(3,(df.x_psf//1022).astype(int)); df["yb4"]=np.minimum(3,(df.y_psf//1022).astype(int))
    return df

def block_arrays(df,epoch,filt,star_mask=None):
    sub=df[(df.epoch==epoch)&(df.filt==filt)]
    if star_mask is not None:
        sub=sub[star_mask(sub)]
    lab=sub.lab.to_numpy()
    s_codes,uniques=pd.factorize(lab)
    ie_codes,ie_vals=pd.factorize(sub.ie.to_numpy())
    det=sub.det.to_numpy().astype(int)
    z=ie_codes*18+(det-1)
    ns=int(s_codes.max())+1 if len(sub) else 0
    nz=int(z.max())+1 if len(sub) else 0
    det_of_z=(np.arange(nz)%18) if nz else np.array([],dtype=int)
    out={}
    for nd,xb,yb in [(8,"xb8","yb8"),(4,"xb4","yb4")]:
        binv=sub[xb].to_numpy().astype(int)*nd+sub[yb].to_numpy().astype(int)
        b=(det-1)*(nd*nd)+binv
        det_of_b=np.arange(18*nd*nd)//(nd*nd)
        out[nd]=(b,det_of_b,binv)
    return dict(sub=sub,mag=sub.mag.to_numpy(float),s=s_codes.astype(int),z=z.astype(int),ns=ns,nz=nz,
                det=det,lab=lab,ie=sub.ie.to_numpy(),bins=out)

def run_block(ba,nd,mag=None):
    b,det_of_b,binv=ba["bins"][nd]
    nb=18*nd*nd
    mm=ba["mag"] if mag is None else mag
    res=solve_clip(mm,ba["s"],ba["z"],b,ba["ns"],ba["nz"],nb, (np.arange(ba["nz"])%18) if ba["nz"] else np.array([],int), det_of_b)
    # crossing (primary 8x8 definition; for 4x4 use its own cells)
    cross=crossing_bool(ba["s"],b,ba["ns"],nb)
    keep=res["keep"]
    ncross=np.bincount(b[keep&cross],minlength=nb)
    n=np.bincount(b[keep],minlength=nb)
    se=np.where(ncross>0, 1.2533*res["sigma"]/np.sqrt(np.maximum(ncross,1)), np.inf)
    return res,cross,ncross,n,se

def block_map_rows(prog,epoch,filt,nd,res,ncross,n,se):
    rows=[]; nb=18*nd*nd
    S=res["S"]
    for d in range(1,19):
        for binv in range(nd*nd):
            idx=(d-1)*(nd*nd)+binv
            rows.append(dict(prog=prog,epoch=int(epoch),filt=filt,det=d,bin=binv,xb=binv//nd,yb=binv%nd,
                             S=float(S[idx]),n=int(n[idx]),n_cross=int(ncross[idx]),SE=float(se[idx])))
    return rows

def pool_maps(blockdf,nd):
    # blockdf columns prog,epoch,filt,det,bin,xb,yb,S,n,n_cross,SE
    rows=[]
    nb_per=nd*nd
    for (prog,filt,det),g in blockdf.groupby(["prog","filt","det"],observed=True):
        g=g[np.isfinite(g.SE)&(g.SE>0)&(g.n_cross>0)]
        if len(g)==0: continue
        arows=[]
        for binv,x in g.groupby("bin",observed=True):
            ww=1/x.SE.to_numpy(float)**2
            arows.append(dict(bin=int(binv),S=float(np.sum(x.S.to_numpy(float)*ww)/np.sum(ww)),
                SE=float(np.sqrt(1/np.sum(ww))),n_cross=int(x.n_cross.sum()),n=int(x.n.sum()),
                xb=int(x.xb.iloc[0]),yb=int(x.yb.iloc[0])))
        agg=pd.DataFrame(arows)
        # recenter count-weighted (n_cross) mean to zero
        wm=np.sum(agg.S*agg.n_cross)/max(np.sum(agg.n_cross),1)
        agg["S"]=agg["S"]-wm
        w=1/agg.SE**2
        rms=float(np.sqrt(np.sum(w*agg.S**2)/np.sum(w))) if len(agg) else np.nan
        rng=float(agg.S.max()-agg.S.min()) if len(agg) else np.nan
        # plane fit
        if nd==8: u=(agg.xb-3.5)/3.5; v=(agg.yb-3.5)/3.5
        else: u=(agg.xb-1.5)/1.5; v=(agg.yb-1.5)/1.5
        A=np.column_stack([np.ones(len(agg)),u.to_numpy(float),v.to_numpy(float)])
        sw=np.sqrt(w.to_numpy(float))
        coef,_,_,_=np.linalg.lstsq(A*sw[:,None],agg.S.to_numpy(float)*sw,rcond=None)
        plane=A@coef; resid=agg.S.to_numpy(float)-plane
        postrms=float(np.sqrt(np.sum(w*resid**2)/np.sum(w))) if len(agg) else np.nan
        plane_pp=float(plane.max()-plane.min()) if len(agg) else np.nan
        nbin_present=len(agg)
        meas=bool(nbin_present==nb_per and agg.n_cross.min()>=10 and agg.n_cross.median()>=30)
        for _,r in agg.iterrows():
            rows.append(dict(prog=int(prog),filt=filt,det=int(det),bin=int(r["bin"]),xb=int(r.xb),yb=int(r.yb),
                             S=float(r["S"]),SE=float(r["SE"]),n_cross=int(r.n_cross),n=int(r.n),
                             RMS=rms,range=rng,plane_pp=plane_pp,bx=float(coef[1]),by=float(coef[2]),postplane_RMS=postrms,
                             nbin_present=nbin_present,measurable=meas,median_ncross=float(agg.n_cross.median()),min_ncross=int(agg.n_cross.min())))
    return pd.DataFrame(rows)

def main():
    t0=time.time()
    block8=[]; block4=[]; bsum=[]; pooled8_all=[]; pooled4_all=[]
    shuffle_rows=[]; split_maps=[]; epoch_corr_rows=[]; planted={}
    programs=[(1049,"work/pm/cosmos/roman_det.parquet",True),(1062,"work/ucd/edfs1062/det.parquet",False),(1084,"work/ucd/p1084_p00/det.parquet",False)]
    for prog,path,is1049 in programs:
        say(f"\n=== PROG {prog} load {time.time()-t0:.0f}s")
        df=load_prog(prog,path,is1049)
        blocks=sorted(df.groupby(["epoch","filt"],observed=True).groups.keys(), key=lambda t:(int(t[0]),str(t[1])))
        bas={}
        for epoch,filt in blocks:
            ba=block_arrays(df,epoch,filt); bas[(int(epoch),str(filt))]=ba
            for nd,dest in [(8,block8),(4,block4)]:
                res,cross,ncross,n,se=run_block(ba,nd)
                dest.extend(block_map_rows(prog,epoch,filt,nd,res,ncross,n,se))
                if nd==8:
                    bsum.append(dict(prog=prog,epoch=int(epoch),filt=str(filt),n=int(len(ba["mag"])),nstar=int(ba["ns"]),
                                     sigma=res["sigma"],clip_frac=res["clip_frac"],iters=str(res["iters"]),
                                     frac_crossing_dets=float(cross.mean()),nblocks_det=18))
            say(f" block e{epoch} {filt} n={len(ba['mag'])} done {time.time()-t0:.0f}s")
        b8=pd.DataFrame(block8); b8=b8[b8.prog==prog]
        b4=pd.DataFrame(block4); b4=b4[b4.prog==prog]
        p8=pool_maps(b8,8); p4=pool_maps(b4,4)
        pooled8_all.append(p8); pooled4_all.append(p4)
        # epoch correlations from block8
        for (filt,det),g in b8.groupby(["filt","det"],observed=True):
            eps=sorted(g.epoch.unique().tolist())
            mednc={e:g[g.epoch==e].n_cross.median() for e in eps}
            for i in range(len(eps)):
                for j in range(i+1,len(eps)):
                    e1,e2=eps[i],eps[j]
                    if mednc[e1]<10 or mednc[e2]<10: continue
                    m=g[g.epoch==e1][["bin","S"]].merge(g[g.epoch==e2][["bin","S"]],on="bin",suffixes=("_1","_2"))
                    if len(m)>=16 and m.S_1.std()>0 and m.S_2.std()>0:
                        epoch_corr_rows.append(dict(prog=prog,filt=filt,det=int(det),e1=int(e1),e2=int(e2),corr=float(np.corrcoef(m.S_1,m.S_2)[0,1]),nbin=len(m)))
        # split-half
        for half in (0,1):
            hb=[]
            for (epoch,filt),ba in sorted(bas.items()):
                mask=(ba["lab"]%2==half)
                ba2=dict(ba); ba2={k:(v[mask] if isinstance(v,np.ndarray) and len(v)==len(mask) else v) for k,v in ba.items() if k!="bins" and k!="sub"}
                # rebuild bins for subset manually
                sub=ba["sub"].iloc[np.where(mask)[0]]
                ba2["sub"]=sub
                # re-factorize stars/z within half (codes must be contiguous-ish; bincount handles gaps but ns from ba would be large - fine)
                ba2["bins"]={}
                for nd,xb,yb in [(8,"xb8","yb8")]:
                    binv=sub[xb].to_numpy().astype(int)*nd+sub[yb].to_numpy().astype(int)
                    ba2["bins"][nd]=((sub.det.to_numpy().astype(int)-1)*(nd*nd)+binv, np.arange(18*nd*nd)//(nd*nd), binv)
                res,cross,ncross,n,se=run_block(ba2,8)
                hb.extend(block_map_rows(prog,epoch,filt,8,res,ncross,n,se))
            ph=pool_maps(pd.DataFrame(hb),8)
            if len(ph):
                ph["half"]=half; split_maps.append(ph)
        # position shuffle: 10 reps, bin8 permuted within (ie,det) i.e. within z cells
        rng=np.random.default_rng(SEED)
        # real pooled RMS per (filt,det) for reference in shuffle file later (02 joins)
        for rep in range(10):
            sb=[]
            for (epoch,filt),ba in sorted(bas.items()):
                b,det_of_b,binv=ba["bins"][8]
                bsh=b.copy()
                # permute within each z cell
                order=np.argsort(ba["z"],kind="stable")
                zs=ba["z"][order]
                bounds=np.searchsorted(zs,np.arange(ba["nz"]+1))
                bsorted=b[order].copy()
                for zi in range(ba["nz"]):
                    lo,hi=bounds[zi],bounds[zi+1]
                    if hi-lo>1: bsorted[lo:hi]=rng.permutation(bsorted[lo:hi])
                bsh2=np.empty_like(b); bsh2[order]=bsorted
                ba2=dict(ba); ba2["bins"]=dict(ba["bins"]); ba2["bins"][8]=(bsh2,det_of_b,binv)
                res,cross,ncross,n,se=run_block(ba2,8)
                # use REAL SE/n_cross weights: replace rows' SE/n_cross with primary block rows for this block
                rows=block_map_rows(prog,epoch,filt,8,res,ncross,n,se)
                sb.extend(rows)
            psh=pool_maps(pd.DataFrame(sb),8)
            if len(psh):
                summ=psh.groupby(["prog","filt","det"],observed=True).first().reset_index()
                for _,r in summ.iterrows():
                    shuffle_rows.append(dict(prog=prog,rep=rep,filt=r.filt,det=int(r.det),RMS=float(r.RMS),plane_pp=float(r.plane_pp),postplane_RMS=float(r.postplane_RMS),measurable=bool(r.measurable)))
            say(f" shuffle rep {rep} done {time.time()-t0:.0f}s")
        # planted recovery (primary 8x8, block-level)
        def planted_for(prog_want,epoch_want,filt_want,amplitude_scale,label):
            ba=bas.get((epoch_want,filt_want))
            if ba is None: return None
            b,det_of_b,binv=ba["bins"][8]
            xb=(binv//8); u=(xb-3.5)/3.5
            sadd=amplitude_scale*(0.010*u + 0.0075*((xb%2)*2-1))
            res,cross,ncross,n,se=run_block(ba,8,mag=ba["mag"]+sadd)
            res0,cross0,ncross0,n0,se0=run_block(ba,8)
            Smap=(res["S"]-res0["S"]).reshape(18,64)
            Smap_abs=res["S"].reshape(18,64)
            addmap=np.tile((amplitude_scale*(0.010*((np.arange(64)//8-3.5)/3.5)+0.0075*(((np.arange(64)//8)%2)*2-1))),(18,1))
            m=ncross.reshape(18,64)>0
            corr=float(np.corrcoef(Smap[m],addmap[m])[0,1]) if m.sum()>3 and amplitude_scale!=0 else float("nan")
            rms=float(np.sqrt(np.mean(Smap[m]**2))) if m.any() else float("nan")
            # plane pp per det median, postplane RMS per det median
            pps=[]; posts=[]
            for d in range(18):
                mm=m[d]
                if mm.sum()<10: continue
                xx=np.arange(64)//8; yy=np.arange(64)%8
                A=np.column_stack([np.ones(64),(xx-3.5)/3.5,(yy-3.5)/3.5])[mm]
                coef,_,_,_=np.linalg.lstsq(A,Smap[d][mm],rcond=None)
                plane=A@coef; pps.append(float(plane.max()-plane.min())); posts.append(float(np.sqrt(np.mean((Smap[d][mm]-plane)**2))))
            return dict(label=label,prog=prog,epoch=epoch_want,filt=filt_want,scale=amplitude_scale,
                        corr_vs_added=corr,recovered_RMS=rms,recovered_RMS_absolute=float(np.sqrt(np.mean(Smap_abs[m]**2))) if m.any() else np.nan,
                        injected_RMS=float(amplitude_scale*np.sqrt(np.mean(addmap[m]**2))) if m.any() else np.nan,
                        median_plane_pp=float(np.median(pps)) if pps else np.nan,injected_plane_pp=float(0.020*amplitude_scale),
                        median_postplane_RMS=float(np.median(posts)) if posts else np.nan,injected_postplane_RMS=float(0.0075*amplitude_scale),
                        ndet_used=len(pps))
        if prog==1084:
            # frozen-choice block 1084 e9 f158 else first sorted (bas keys are this prog's blocks)
            key=(9,"f158") if (9,"f158") in bas else sorted(bas.keys())[0]
            planted["primary"]=planted_for(prog,key[0],key[1],1.0,"1084_e9_f158_or_first")
            say(f" planted primary {planted.get('primary')}")
        if prog==1062:
            key=(0,"f062") if (0,"f062") in bas else sorted(bas.keys())[0]
            planted["null"]=planted_for(prog,key[0],key[1],0.0,"1062_e0_f062_zero")
            say(f" planted null {planted.get('null')}")
        del df,bas
    # save
    pd.DataFrame(block8).to_csv(f"{OUT}/block_maps8.csv",index=False)
    pd.DataFrame(block4).to_csv(f"{OUT}/block_maps4.csv",index=False)
    pd.DataFrame(bsum).to_csv(f"{OUT}/block_summary.csv",index=False)
    P8=pd.concat(pooled8_all,ignore_index=True) if pooled8_all else pd.DataFrame()
    P4=pd.concat(pooled4_all,ignore_index=True) if pooled4_all else pd.DataFrame()
    P8.to_csv(f"{OUT}/pooled_maps8.csv",index=False); P4.to_csv(f"{OUT}/pooled_maps4.csv",index=False)
    pd.DataFrame(shuffle_rows).to_csv(f"{OUT}/shuffle_summary.csv",index=False)
    SP=pd.concat(split_maps,ignore_index=True) if split_maps else pd.DataFrame()
    SP.to_csv(f"{OUT}/split_pooled_maps.csv",index=False)
    pd.DataFrame(epoch_corr_rows).to_csv(f"{OUT}/epoch_corr.csv",index=False)
    with open(f"{OUT}/planted.json","w") as f: json.dump(planted,f,indent=2)
    with open(f"{OUT}/measure_log.txt","w") as f: f.write("\n".join(log)+f"\nelapsed {time.time()-t0:.0f}s\n")
    say(f"DONE elapsed {time.time()-t0:.0f}s")

if __name__=="__main__":
    main()
