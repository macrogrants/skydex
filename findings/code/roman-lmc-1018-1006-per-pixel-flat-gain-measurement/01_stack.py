"""muse_lmcflatpix 01_stack: per-pixel flat-field gain stacks per
(program,filter,detector) from the frozen sample (RULES.md 2026-12-14).
Per frame: L2 range reads (data,dq,dq2), L4 bbox-only catalogue mask
(+2px, muse_lmcskyflat Amendment C1 primary), two 5-sigma clips,
normalisation by the frame's muse_lmcskyflat block plane, f=data*SB/P-1.
Per group accumulates early/late sums+counts and two roll-shuffled
stacks (per-frame rolls, deterministic seeds recorded per frame),
computes frozen group + pixel-prefix-band statistics, writes one row
per group to groups.csv and band rows to bands.csv. Exemplar central
1024x1024 crops for three frozen groups saved under work/crops/.
Resumable on completed (prog,filt,det) groups already in groups.csv.
Nothing else retained."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, time, traceback, csv as csvm
sys.path.insert(0,"code/muse_lmcflatpix")
import numpy as np, pandas as pd, pyarrow as pa
import l3io, catread

ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
SB=1e15/206264.806**2
CATCOLS=["bbox_xmin","bbox_xmax","bbox_ymin","bbox_ymax"]
_sizes=None
def fetch_catalogue_bbox(prog,exp,det,fl):
    global _sizes
    if _sizes is None:
        _sizes={}
        with open("data/index/keys.tsv") as fh:
            for line in fh:
                if line.startswith(("roman/public/1006/L4/","roman/public/1018/L4/")) and "_cat.parquet" in line:
                    p=line.rstrip("\n").split("\t")
                    if len(p)>=3: _sizes[p[0]]=int(p[2])
    ckey=f"roman/public/{prog}/L4/{exp}_{det}_{fl}_cat.parquet"
    cols,_m,_n=catread.read_remote_parquet_columns(ckey,_sizes[ckey],CATCOLS,gap=0)
    return pa.table(cols)

def bbox_mask(shape,cat):
    """bbox+2px union via exact int32 difference array (identical to
    muse_lmcskyflat catalogue_mask primary; corners close at (by1,*))."""
    H,W=shape
    def col(n): return cat.column(n).to_numpy().astype(float)
    xmin,xmax,ymin,ymax=col("bbox_xmin"),col("bbox_xmax"),col("bbox_ymin"),col("bbox_ymax")
    ok=np.isfinite(xmin)&np.isfinite(xmax)&np.isfinite(ymin)&np.isfinite(ymax)
    bx0=np.clip(xmin[ok].astype(int)-2,0,W); bx1=np.clip(xmax[ok].astype(int)+3,0,W)
    by0=np.clip(ymin[ok].astype(int)-2,0,H); by1=np.clip(ymax[ok].astype(int)+3,0,H)
    kb=(bx1>bx0)&(by1>by0)
    diff=np.zeros((H+1,W+1),dtype=np.int32)
    np.add.at(diff,(by0[kb],bx0[kb]),1); np.add.at(diff,(by0[kb],bx1[kb]),-1)
    np.add.at(diff,(by1[kb],bx0[kb]),-1); np.add.at(diff,(by1[kb],bx1[kb]),1)
    return diff.cumsum(axis=0).cumsum(axis=1)[:H,:W]>0

_frames=None
def plane_lookup(exp,det,filt):
    global _frames
    if _frames is None:
        fr=pd.read_csv("work/muse_lmcskyflat/frames_new.csv",dtype={"exp":str})
        _frames={(str(r.exp),str(r.det),str(r.filt)):(float(r.plane_a_njy_as2),float(r.bx_njy_as2),float(r.by_njy_as2),str(r.status),str(r.badq)) for r in fr.itertuples()}
    return _frames[(str(exp),str(det),str(filt))]

U=None; V=None
def load_f(prog,exp,det,filt,plant=None,fixed_usable=None):
    """Return (f float32 NaN-unusable, frac_usable0, frac_usable_clip, ncat).
    plant: optional per-pixel multiplier array applied to data before clip/norm.
    fixed_usable: optional boolean mask used instead of the clip passes
    (planted common-clip diagnostic only; default path unchanged)."""
    global U,V
    fl=str(filt).lower()
    key=f"roman/public/{prog}/L2/{exp}_{det}_{fl}_cal.asdf"
    hdr=l3io.header(key)
    data=l3io.read_array(key,"data",hdr=hdr).astype(np.float32)
    if plant is not None:
        data=data*(1.0+plant)
    dq=l3io.read_array(key,"dq",hdr=hdr)
    try: dq2=l3io.read_array(key,"dq2",hdr=hdr)
    except Exception: dq2=np.zeros_like(dq)
    cat=fetch_catalogue_bbox(int(prog),str(exp),str(det),fl)
    ncat=int(cat.num_rows)
    base=np.isfinite(data)&(dq==0)&(dq2==0)
    del dq,dq2
    cmask=bbox_mask(data.shape,cat); del cat
    usable0=base&(~cmask); del base,cmask
    frac0=float(usable0.mean()) if usable0.size else 0.0
    if fixed_usable is not None:
        usable=fixed_usable.copy()
        frac_clip=float(usable.mean())
        a,bx,by,_st,_bq=plane_lookup(exp,det,filt)
        H,W=data.shape
        if U is None or U.shape!=(W,):
            U=((np.arange(W,dtype=np.float32)-2043.5)/2043.5)
            V=((np.arange(H,dtype=np.float32)-2043.5)/2043.5)
        plane=(a+bx*U[None,:]+by*V[:,None]).astype(np.float32)
        f=(data*SB)/plane-1.0
        f=np.where(usable,f,np.nan).astype(np.float32)
        return f,frac0,frac_clip,ncat
    usable=usable0
    for _ in range(2):
        n=int(usable.sum())
        if n==0: break
        vals=data[usable]
        med=float(np.median(vals)); mad=float(np.median(np.abs(vals-med))); sig=1.4826*mad
        if sig<=0 or not np.isfinite(sig): break
        new=usable&(data>=med-5*sig)&(data<=med+5*sig)
        if int(new.sum())==n: usable=new; break
        usable=new
    frac_clip=float(usable.mean())
    a,bx,by,_st,_bq=plane_lookup(exp,det,filt)
    H,W=data.shape
    if U is None or U.shape!=(W,):
        U=((np.arange(W,dtype=np.float32)-2043.5)/2043.5)
        V=((np.arange(H,dtype=np.float32)-2043.5)/2043.5)
    plane=(a+bx*U[None,:]+by*V[:,None]).astype(np.float32)
    f=(data*SB)/plane-1.0
    f=np.where(usable,f,np.nan).astype(np.float32)
    return f,frac0,frac_clip,ncat

def cov_stats(e,l,mask):
    if mask is None: return (np.nan,)*4+(0,)
    ev=e[mask].astype(np.float64); lv=l[mask].astype(np.float64)
    n=len(ev)
    if n<2: return (np.nan,np.nan,np.nan,np.nan,0)
    ec=ev-ev.mean(); lc=lv-lv.mean()
    ve=float(ec@ec/n); vl=float(lc@lc/n); cov=float(ec@lc/n)
    r=cov/np.sqrt(ve*vl) if ve>0 and vl>0 else np.nan
    return cov,r,ve,vl,n

def rms_about_median(x,mask):
    if int(mask.sum())<2: return np.nan
    v=x[mask].astype(np.float64); med=np.median(v)
    return float(np.sqrt(np.mean((v-med)**2)))

def H8(M,V):
    """Amendment H1 high-pass: subtract aligned 8x8 block mean (valid>=32/64).
    M float map (NaN invalid), V validity mask. Returns (hp, valid_hp)."""
    H,W=M.shape
    X=np.where(V,M,0.0).astype(np.float32)
    Xr=X.reshape(H//8,8,W//8,8); Vr=V.reshape(H//8,8,W//8,8)
    cnt=Vr.sum(axis=(1,3)); s=Xr.sum(axis=(1,3))
    bm=np.where(cnt>=32,s/np.maximum(cnt,1),np.nan).astype(np.float32)
    bmp=np.repeat(np.repeat(bm,8,axis=0),8,axis=1)
    hp=(M-bmp).astype(np.float32)
    vcnt=np.repeat(np.repeat(cnt,8,axis=0),8,axis=1)
    valid=V&(vcnt>=32)&np.isfinite(bmp)
    return hp,valid

EDGES_T=[0,1022,2044,3066,4088]
EDGES_B=list(range(0,4088,511))+[4088]
EXEMPLARS={(1006,"F146","wfi07"),(1018,"F146","wfi07"),(1006,"F062","wfi01")}

def process_group(prog,filt,det,exp_rows,group_index,frame_seed_start,frames_fh,frames_cols):
    H=W=4088
    sums={k:np.zeros((H,W),dtype=np.float32) for k in ("e","l","r1e","r1l","r2e","r2l")}
    cnts={k:np.zeros((H,W),dtype=np.int16) for k in ("e","l","r1e","r1l","r2e","r2l")}
    seed=frame_seed_start; nok={"early":0,"late":0}
    for r in exp_rows:
        exp=str(r["exp"]); half=str(r["half"]); fl=str(filt).lower()
        dy1=int((seed*7919)%2048+512); dx1=int((seed*104729)%2048+512)
        dy2=-dy1; dx2=-dx1
        row=dict(prog=int(prog),filt=str(filt),det=str(det),exp=exp,date=str(r.get("date","")),
                 epoch=str(r.get("epoch","")),half=half,frame_seed=int(seed),
                 roll1_dy=dy1,roll1_dx=dx1,roll2_dy=dy2,roll2_dx=dx2,status="ERROR")
        try:
            a,bx,by,st,bq=plane_lookup(exp,det,filt)
            if st!="OK" or (bq not in ("","nan","NaN")):
                row["status"]=f"SKIP_frames_{st}_{bq}"
                raise RuntimeError("skip")
            f,frac0,frac_clip,ncat=load_f(prog,exp,det,filt)
            row.update(frac_usable0=frac0,frac_usable_clip=frac_clip,ncat=ncat,
                       plane_a=a,plane_bx=bx,plane_by=by,status="OK" if frac0>=0.10 else "BADQ_frac")
            if frac0<0.10:
                raise RuntimeError("badq_frac")
            nok[half]+=1
            v=np.isfinite(f); f0=np.where(v,f,0.0).astype(np.float32)
            suf="e" if half=="early" else "l"
            sums[suf]+=f0; cnts[suf]+=v
            fr=np.roll(f,shift=(dy1,dx1),axis=(0,1)); vr=np.isfinite(fr)
            sums["r1"+suf]+=np.where(vr,fr,0.0).astype(np.float32); cnts["r1"+suf]+=vr; del fr,vr
            fr=np.roll(f,shift=(dy2,dx2),axis=(0,1)); vr=np.isfinite(fr)
            sums["r2"+suf]+=np.where(vr,fr,0.0).astype(np.float32); cnts["r2"+suf]+=vr; del fr,vr,f0,f,v
        except RuntimeError:
            pass
        except Exception as ex:
            row["status"]=f"ERROR_{type(ex).__name__}:{str(ex)[:160]}"
            traceback.print_exc()
        w=csvm.DictWriter(frames_fh,fieldnames=frames_cols,extrasaction="ignore")
        if frames_fh.tell()==0: w.writeheader()
        w.writerow({c:row.get(c,"") for c in frames_cols})
        seed+=1
    def meanmap(s,c):
        out=np.full((H,W),np.nan,dtype=np.float32)
        np.divide(sums[s],cnts[c],out=out,where=cnts[c]>0)
        return out
    E=meanmap("e","e"); L=meanmap("l","l")
    R1E=meanmap("r1e","r1e"); R1L=meanmap("r1l","r1l"); R2E=meanmap("r2e","r2e"); R2L=meanmap("r2l","r2l")
    cntT=(cnts["e"].astype(np.int32)+cnts["l"].astype(np.int32))
    split_valid=(cnts["e"]>=1)&(cnts["l"]>=1)
    thresh=4 if int(prog)==1018 else 3
    primary=split_valid&(cntT>=thresh)
    F=np.full((H,W),np.nan,dtype=np.float32)
    np.divide(sums["e"]+sums["l"],cntT,out=F,where=cntT>0)
    # raw (all-scale) descriptive stats, gated nothing (Amendment H1)
    cov_raw,r_raw,ve_raw,vl_raw,nsp_raw=cov_stats(E,L,split_valid)
    a_pix_raw=rms_about_median(F,primary)
    # Amendment H1: high-pass pixel-to-pixel maps gate everything below
    Ehp,ev_hp=H8(E,cnts["e"]>=1); Lhp,lv_hp=H8(L,cnts["l"]>=1); Fhp,fv_hp=H8(F,cntT>0)
    split_hp=split_valid&ev_hp&lv_hp; primary_hp=primary&fv_hp&ev_hp&lv_hp
    cov,r,ve,vl,nsp=cov_stats(Ehp,Lhp,split_hp)
    sigma_cov=float(np.sqrt(ve*vl/nsp)) if nsp>0 and np.isfinite(ve) and np.isfinite(vl) else np.nan
    # shuffle maps + covs (high-passed identically)
    def shuf_stats(pfx):
        c1=cnts[pfx+"e"].astype(np.int32); c2=cnts[pfx+"l"].astype(np.int32)
        sv=(c1>=1)&(c2>=1); pr=sv&((c1+c2)>=thresh)
        Sf=np.full((H,W),np.nan,dtype=np.float32)
        np.divide(sums[pfx+"e"]+sums[pfx+"l"],(c1+c2),out=Sf,where=(c1+c2)>0)
        Ea=meanmap(pfx+"e",pfx+"e"); La=meanmap(pfx+"l",pfx+"l")
        Eah,eah=H8(Ea,c1>=1); Lah,lah=H8(La,c2>=1); Sfh,sfh=H8(Sf,(c1+c2)>0)
        svh=sv&eah&lah; prh=pr&sfh&eah&lah
        c,rr,_,_,ns=cov_stats(Eah,Lah,svh)
        a_sh=rms_about_median(Sfh,primary_hp&prh)
        return c,rr,a_sh,ns,Sfh
    cov_r1,r_r1,a_sh1,ns1,S1=shuf_stats("r1")
    cov_r2,r_r2,a_sh2,ns2,S2=shuf_stats("r2")
    cov_roll_med=float(np.median([abs(cov_r1),abs(cov_r2)])) if np.isfinite(cov_r1) and np.isfinite(cov_r2) else np.nan
    a_pix=rms_about_median(Fhp,primary_hp)
    # C2 permutation-null on subsample (inside stack pass, maps in memory)
    r_perm_p95=np.nan; r_perm_max=np.nan
    if nsp>0:
        idx=np.flatnonzero(split_hp)[::64]
        ev=Ehp.ravel()[idx].astype(np.float64); lv=Lhp.ravel()[idx].astype(np.float64)
        ok=np.isfinite(ev)&np.isfinite(lv); ev,lv=ev[ok],lv[ok]
        if len(ev)>100:
            rng=np.random.default_rng(20261214+int(group_index))
            ec=ev-ev.mean(); lc0=lv-lv.mean(); den=np.sqrt((ec@ec)*(lc0@lc0))
            rp=[]
            for _ in range(20):
                lp=lc0[rng.permutation(len(lc0))]
                rp.append(float(ec@lp/den)) if den>0 else None
            rp=[x for x in rp if x is not None]
            if rp: r_perm_p95=float(np.percentile(rp,95)); r_perm_max=float(np.max(rp))
    # bands
    band_rows=[]
    def band_stats(kind,bid,ys,ye,xs,xe):
        m=split_hp[ys:ye,xs:xe]
        c,rr,bve,bvl,nb=cov_stats(Ehp[ys:ye,xs:xe],Lhp[ys:ye,xs:xe],m)
        mp=primary_hp[ys:ye,xs:xe]
        ap=rms_about_median(Fhp[ys:ye,xs:xe],mp)
        band_rows.append(dict(prog=int(prog),filt=str(filt),det=str(det),band_type=kind,band_id=int(bid),
            n_split=int(nb),n_primary=int(mp.sum()),cov=c,r=rr,A_repro=float(np.sqrt(max(c,0.0))) if np.isfinite(c) else np.nan,
            A_pix=ap,sigma_cov=float(np.sqrt(bve*bvl/nb)) if nb>0 and np.isfinite(bve) and np.isfinite(bvl) else np.nan))
        return c,rr
    tile_cov_pos=0; tile_arepros=[]
    bid=0
    for iy in range(4):
        for ix in range(4):
            c,rr=band_stats("tile",bid,EDGES_T[iy],EDGES_T[iy+1],EDGES_T[ix],EDGES_T[ix+1])
            if np.isfinite(c) and c>0: tile_cov_pos+=1
            tile_arepros.append(np.sqrt(max(c,0.0)) if np.isfinite(c) else np.nan)
            bid+=1
    for iy in range(8): band_stats("row",iy,EDGES_B[iy],EDGES_B[iy+1],0,4088)
    for ix in range(8): band_stats("col",ix,0,4088,EDGES_B[ix],EDGES_B[ix+1])
    med_tile_arepro=float(np.nanmedian(tile_arepros)) if tile_arepros else np.nan
    measurable=bool(nok["early"]>=2 and nok["late"]>=2 and nsp>=1000000 and int(primary_hp.sum())>=1000000)
    floor_cov=max(cov_roll_med,sigma_cov) if np.isfinite(cov_roll_med) and np.isfinite(sigma_cov) else np.nan
    gate1=bool(measurable and np.isfinite(cov) and np.isfinite(floor_cov) and floor_cov>0 and cov>10*floor_cov)
    gate2=bool(tile_cov_pos>=12 and np.isfinite(med_tile_arepro) and med_tile_arepro>0)
    gate3=bool(np.isfinite(r) and nsp>0 and r>5/np.sqrt(nsp))
    verdict="REPRODUCIBLE-PIXEL-GAIN" if (measurable and gate1 and gate2 and gate3) else ("UNMEASURABLE" if not measurable else "NO-REPRODUCIBLE-PIXEL-GAIN")
    grow=dict(prog=int(prog),filt=str(filt),det=str(det),group_index=int(group_index),
        n_sel=len(exp_rows),n_ok_early=nok["early"],n_ok_late=nok["late"],
        n_split=int(nsp),n_primary=int(primary_hp.sum()),
        frac_split_valid=float(nsp/(H*W)),frac_primary_valid=float(primary_hp.sum()/(H*W)),
        A_pix=a_pix,A_sh1=a_sh1,A_sh2=a_sh2,cov_split=cov,
        A_pix_raw=a_pix_raw,cov_raw=cov_raw,
        A_repro_raw=float(np.sqrt(max(cov_raw,0.0))) if np.isfinite(cov_raw) else np.nan,
        r_split_raw=r_raw,
        A_repro=float(np.sqrt(max(cov,0.0))) if np.isfinite(cov) else np.nan,
        r_split=r,var_early=ve,var_late=vl,sigma_cov=sigma_cov,
        cov_roll1=cov_r1,cov_roll2=cov_r2,cov_roll_med=cov_roll_med,
        r_roll1=r_r1,r_roll2=r_r2,
        floor_amp=float(np.sqrt(floor_cov)) if np.isfinite(floor_cov) and floor_cov>=0 else np.nan,
        r_perm_p95=r_perm_p95,r_perm_max=r_perm_max,
        tiles_cov_pos=int(tile_cov_pos),median_tile_A_repro=med_tile_arepro,
        gate1_cov=gate1,gate2_bands=gate2,gate3_r=gate3,measurable=measurable,verdict=verdict)
    if (int(prog),str(filt),str(det)) in EXEMPLARS:
        os.makedirs("work/muse_lmcflatpix/crops",exist_ok=True)
        sl=np.s_[1532:2556,1532:2556]
        np.savez_compressed(f"work/muse_lmcflatpix/crops/exemplar_{prog}_{filt}_{det}.npz",
            E=E[sl],L=L[sl],F=F[sl],Ehp=Ehp[sl],Lhp=Lhp[sl],Fhp=Fhp[sl],cnt_total=cntT[sl].astype(np.uint8),
            primary=primary[sl],split_valid=split_valid[sl],primary_hp=primary_hp[sl],split_hp=split_hp[sl])
    del E,L,R1E,R1L,R2E,R2L,F,S1,S2,Ehp,Lhp,Fhp,sums,cnts
    return grow,band_rows,seed

def main():
    man=pd.read_csv("work/muse_lmcflatpix/sample_flatpix.csv",dtype={"exp":str})
    # deterministic group order sorted (prog,filt,det); frames chronological within group (sample sorted by start per group as filtered)
    dets=[f"wfi{i:02d}" for i in range(1,19)]
    groups=[]
    for (prog,filt),g in man.groupby(["prog","filt"],sort=True):
        gg=g.sort_values("start")
        for d in dets: groups.append((int(prog),str(filt),d,gg))
    gpath="work/muse_lmcflatpix/groups.csv"; bpath="work/muse_lmcflatpix/bands.csv"; fpath="work/muse_lmcflatpix/frames_flatpix.csv"
    done=set()
    if os.path.exists(gpath) and os.path.getsize(gpath)>0:
        old=pd.read_csv(gpath); done=set(zip(old.prog.astype(int),old.filt.astype(str),old.det.astype(str)))
        print(f"resume: {len(done)} groups done",flush=True)
    grow_cols=None; band_cols=None
    frames_cols=["prog","filt","det","exp","date","epoch","half","frame_seed","roll1_dy","roll1_dx","roll2_dy","roll2_dx","status","frac_usable0","frac_usable_clip","ncat","plane_a","plane_bx","plane_by"]
    gf=open(gpath,"a",buffering=1); bf=open(bpath,"a",buffering=1); ff=open(fpath,"a",buffering=1)
    seed=0; t0=time.time()
    for gi,(prog,filt,det,gg) in enumerate(groups):
        exp_rows=[r._asdict() if hasattr(r,"_asdict") else dict(r) for r in gg.to_dict("records")]
        if (prog,filt,det) in done:
            seed+=len(exp_rows); continue
        try:
            grow,brows,seed=process_group(prog,filt,det,exp_rows,gi,seed,ff,frames_cols)
        except Exception as ex:
            traceback.print_exc(); seed+=len(exp_rows); continue
        if grow_cols is None:
            grow_cols=list(grow.keys()) if not (os.path.exists(gpath) and os.path.getsize(gpath)>0) else pd.read_csv(gpath,nrows=0).columns.tolist()
        if band_cols is None:
            band_cols=list(brows[0].keys()) if brows and not (os.path.exists(bpath) and os.path.getsize(bpath)>0) else (pd.read_csv(bpath,nrows=0).columns.tolist() if os.path.exists(bpath) and os.path.getsize(bpath)>0 else (list(brows[0].keys()) if brows else []))
        w=csvm.DictWriter(gf,fieldnames=grow_cols,extrasaction="ignore")
        if gf.tell()==0: w.writeheader()
        w.writerow({c:grow.get(c,"") for c in grow_cols})
        wb=csvm.DictWriter(bf,fieldnames=band_cols,extrasaction="ignore")
        if bf.tell()==0: wb.writeheader()
        for br in brows: wb.writerow({c:br.get(c,"") for c in band_cols})
        print(f"[{gi+1}/{len(groups)}] {prog} {filt} {det} {grow['verdict']} A_pix={grow['A_pix']:.5f} A_repro={grow['A_repro']:.5f} r={grow['r_split']:.4f} {round(time.time()-t0)}s",flush=True)
    gf.close(); bf.close(); ff.close()
    print("DONE",round(time.time()-t0),flush=True)

if __name__=="__main__":
    main()
