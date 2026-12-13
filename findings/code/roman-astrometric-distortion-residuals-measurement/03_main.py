import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
try:
    import pyarrow as _pa; _pa.set_cpu_count(1); _pa.set_io_thread_count(1)
except Exception: pass
ARC=3600.0; ROOT="the project root"; OUT=ROOT+"/work/muse_astromdistort"
def tan_project(ra,dec,ra0,dec0):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float)); a0=np.radians(ra0); d0=np.radians(dec0)
    c=np.sin(d0)*np.sin(dec)+np.cos(d0)*np.cos(dec)*np.cos(ra-a0)
    xi=np.cos(dec)*np.sin(ra-a0)/c; eta=(np.cos(d0)*np.sin(dec)-np.sin(d0)*np.cos(dec)*np.cos(ra-a0))/c
    return np.degrees(xi)*ARC, np.degrees(eta)*ARC
def mad_sigma(x):
    x=np.asarray(x,float); x=x[np.isfinite(x)]
    return 1.4826*np.median(np.abs(x-np.median(x))) if len(x)>=5 else np.nan
def decyear(mjd): return 2000.0+(np.asarray(mjd,float)-51544.5)/365.25
FIELDS=[
 dict(field="1049_cosmos", prog="1049", det="work/pm/cosmos/roman_det.parquet", exp="work/pm/cosmos/exposures.csv", gaia="work/pm/ext/gaia_cosmos.csv", master="work/pm/cosmos/roman_master.parquet"),
 dict(field="1062_edfs", prog="1062", det="work/pm/edfs1062/roman_det.parquet", exp="work/pm/edfs1062/exposures.csv", gaia="work/pm/ext/gaia_edfs1062.csv", master="work/pm/edfs1062/roman_master.parquet"),
]
def load_field(cfg):
    ex=pd.read_csv(ROOT+"/"+cfg["exp"])
    M=pd.read_parquet(ROOT+"/"+cfg["master"],columns=["ra0","dec0"])
    ra0=float(M.ra0.iloc[0]); dec0=float(M.dec0.iloc[0])
    gall=pd.read_csv(ROOT+"/"+cfg["gaia"]); gall["source_id"]=gall.source_id.astype("int64")
    g=gall[gall.astrometric_params_solved.isin([31,95])&np.isfinite(gall.pmra)&np.isfinite(gall.pmdec)&np.isfinite(gall.pmra_error)&np.isfinite(gall.pmdec_error)&np.isfinite(gall.ra)&np.isfinite(gall.dec)&gall.phot_g_mean_mag.between(16.0,20.0)].copy()
    # isolation at median epoch using all gaia rows (pm if finite else 0)
    dt_med=float(np.median(decyear(ex.mjd.values))-2016.0)
    axi,aeta=tan_project(gall.ra.values,gall.dec.values,ra0,dec0)
    axip=axi+np.nan_to_num(gall.pmra.values)*dt_med/1000.0; aetap=aeta+np.nan_to_num(gall.pmdec.values)*dt_med/1000.0
    # sample positions at dt_med
    gxi,geta=tan_project(g.ra.values,g.dec.values,ra0,dec0)
    gxip=gxi+g.pmra.values*dt_med/1000.0; getap=geta+g.pmdec.values*dt_med/1000.0
    atree=cKDTree(np.c_[axip,aetap]); stree=cKDTree(np.c_[gxip,getap])
    balls=atree.query_ball_point(np.c_[gxip,getap],r=2.5)
    # count other gaia sources: balls from atree include self (sample is subset of gall); subtract 1 if self present (it is)
    nn=np.array([len(b)-1 for b in balls])
    g=g.assign(xi16=gxi,eta16=geta,gaia_nn25=nn)
    g=g[g.gaia_nn25==0].copy()
    cols=["ie","det","filt","xi","eta","x_psf","y_psf","mag","sn","sharpness","is_extended","nn_distance","edge","psf_flags","image_flags"]
    d=pd.read_parquet(ROOT+"/"+cfg["det"],columns=cols)
    sharp_ok=d.sharpness.isna()|d.sharpness.between(0.3,1.7)
    cut=(~d.is_extended)&(d.sn>=30)&(d.mag>=17.0)&(d.psf_flags<=1)&(d.edge>=50)&(d.nn_distance>2.5)&sharp_ok
    d=d[cut].copy()
    return ex,ra0,dec0,g,d,dt_med
def match_field(cfg,ex,ra0,dec0,g,d,shift_x=0.0,shift_y=0.0,inject=False):
    ie2mjd=dict(zip(ex.ie.values,ex.mjd.values)); ie2filt=dict(zip(ex.ie.values,ex.filt.values))
    recs=[]
    # group roman by (ie,det)
    for (ie,det),cell in d.groupby(["ie","det"],sort=True):
        if ie not in ie2mjd: continue
        dt=float(decyear(ie2mjd[ie])-2016.0)
        gx=g.xi16.values+g.pmra.values*dt/1000.0+shift_x; gy=g.eta16.values+g.pmdec.values*dt/1000.0+shift_y
        rtree=cKDTree(np.c_[cell.xi.values,cell.eta.values])
        dist,idx=rtree.query(np.c_[gx,gy],k=1)
        m=dist<0.5
        if not m.any(): continue
        gi=np.where(m)[0]; ri=idx[m]
        # unique roman: drop duplicated ri
        uniq,first=np.unique(ri,return_index=True); gi=gi[first]; ri=ri[first]
        # unique gaia vs roman: no other gaia within 0.5 of this roman (use full gaia tree at this epoch)
        gtree=cKDTree(np.c_[gx,gy])
        balls=gtree.query_ball_point(np.c_[cell.xi.values[ri],cell.eta.values[ri]],r=0.5)
        keep=np.array([len(b)==1 for b in balls]); gi=gi[keep]; ri=ri[keep]
        if len(gi)==0: continue
        sub=cell.iloc[ri]; gs=g.iloc[gi]
        dx=(sub.xi.values-gx[gi])*1000.0; dy=(sub.eta.values-gy[gi])*1000.0
        xps=sub.x_psf.values.astype(float); yps=sub.y_psf.values.astype(float)
        dxinj=np.zeros(len(dx)); dyinj=np.zeros(len(dx))
        if inject:
            dxinj=20.0*np.sin(2*np.pi*xps/4096.0)*np.cos(np.pi*yps/4096.0)
            dyinj=15.0*np.cos(2*np.pi*yps/4096.0)*np.sin(np.pi*xps/4096.0)
            dx=dx+dxinj; dy=dy+dyinj
        recs.append(pd.DataFrame(dict(field=cfg["field"],prog=cfg["prog"],ie=int(ie),det=int(det),filt=str(ie2filt[ie]),
            source_id=gs.source_id.values,G=gs.phot_g_mean_mag.values,pmra_g=gs.pmra.values,pmdec_g=gs.pmdec.values,parallax=gs.parallax.values,
            x_psf=xps,y_psf=yps,xi_r=sub.xi.values,eta_r=sub.eta.values,dx=dx,dy=dy,dxinj=dxinj,dyinj=dyinj,
            mag=sub.mag.values,sn=sub.sn.values,match_dist=dist[m][first][keep] if False else dist[gi])))
    if not recs: return pd.DataFrame()
    return pd.concat(recs,ignore_index=True)
def frame_residuals(df):
    # returns df with dxr,dyr,use,cellclass and coef dataframe
    df=df.copy(); df["dxr"]=np.nan; df["dyr"]=np.nan; df["use"]=False; df["cellclass"]="excluded"
    coefs=[]
    if len(df)==0: return df,pd.DataFrame(coefs)
    for (field,ie,det),idxs in df.groupby(["field","ie","det"]).groups.items():
        idx=np.asarray(idxs); n=len(idx)
        if n<8: continue
        sub=df.loc[idx]; xn=(sub.x_psf.values-2048.0)/2048.0; yn=(sub.y_psf.values-2048.0)/2048.0
        A=np.c_[np.ones(n),xn,yn]
        if n>=25:
            predx=np.zeros(n); predy=np.zeros(n); cx=cy=np.full(3,np.nan)
            for axis,vals in (("x",sub.dx.values),("y",sub.dy.values)):
                keep=np.ones(n,bool); coef=np.zeros(3)
                for _ in range(3):
                    coef,*_=np.linalg.lstsq(A[keep],vals[keep],rcond=None)
                    r=vals-A@coef; s=mad_sigma(r[keep])
                    if not np.isfinite(s) or s==0: break
                    keep=np.abs(r)<4*s
                    if keep.sum()<10: break
                if axis=="x": cx=coef; predx=A@coef
                else: cy=coef; predy=A@coef
            df.loc[idx,"dxr"]=sub.dx.values-predx; df.loc[idx,"dyr"]=sub.dy.values-predy
            df.loc[idx,"use"]=True; df.loc[idx,"cellclass"]="A"
            coefs.append(dict(field=field,ie=int(ie),det=int(det),n=n,ax0=cx[0],ax1=cx[1],ax2=cx[2],ay0=cy[0],ay1=cy[1],ay2=cy[2]))
        else:
            df.loc[idx,"dxr"]=sub.dx.values-np.median(sub.dx.values); df.loc[idx,"dyr"]=sub.dy.values-np.median(sub.dy.values)
            df.loc[idx,"use"]=True; df.loc[idx,"cellclass"]="T"
            coefs.append(dict(field=field,ie=int(ie),det=int(det),n=n,ax0=np.median(sub.dx.values),ax1=np.nan,ax2=np.nan,ay0=np.median(sub.dy.values),ay1=np.nan,ay2=np.nan))
    return df,pd.DataFrame(coefs)
def bin_table(df,binsize,nbin,minn):
    u=df[df.use].copy()
    if len(u)==0: return pd.DataFrame()
    u["bx"]=np.clip((u.x_psf.values//binsize).astype(int),0,nbin-1); u["by"]=np.clip((u.y_psf.values//binsize).astype(int),0,nbin-1)
    g=u.groupby(["field","prog","det","bx","by"])
    out=g.agg(N=("dxr","size"),meddx=("dxr","median"),meddy=("dyr","median"),meandx=("dxr","mean"),meandy=("dyr","mean")).reset_index()
    out["sigx_bin"]=np.nan; out["sigy_bin"]=np.nan
    # per-detector MAD sigma for bin errors
    for (field,det),sub in u.groupby(["field","det"]):
        sx=mad_sigma(sub.dxr.values); sy=mad_sigma(sub.dyr.values)
        m=(out.field==field)&(out.det==det)
        out.loc[m,"sigx_bin"]=1.2533*sx/np.sqrt(out.loc[m,"N"].values); out.loc[m,"sigy_bin"]=1.2533*sy/np.sqrt(out.loc[m,"N"].values)
        out.loc[m,"madx_det"]=sx; out.loc[m,"mady_det"]=sy
    out=out[out.N>=minn].copy(); return out
def amplitude_from_bins(b):
    if len(b)==0 or b.N.sum()==0: return np.nan,np.nan
    v=b.meddx.values**2+b.medy.values**2 if False else b.meddx.values**2+b.meddy.values**2
    A=np.sqrt(np.average(v,weights=b.N.values)); Amed=np.median(np.sqrt(v)); return A,Amed
def mc_amplitudes(b,rng,ndraw=2000):
    if len(b)==0: return np.nan,np.nan,np.nan
    sx=b.sigx_bin.values; sy=b.sigy_bin.values; w=b.N.values
    # noise only
    dx0=rng.normal(0,sx[:,None],size=(len(b),ndraw)); dy0=rng.normal(0,sy[:,None],size=(len(b),ndraw))
    A0=np.sqrt(np.average(dx0**2+dy0**2,axis=0,weights=w))
    dx1=b.meddx.values[:,None]+rng.normal(0,sx[:,None],size=(len(b),ndraw)); dy1=b.meddy.values[:,None]+rng.normal(0,sy[:,None],size=(len(b),ndraw))
    A1=np.sqrt(np.average(dx1**2+dy1**2,axis=0,weights=w))
    return float(np.mean(A0)),float(np.percentile(A1,16)),float(np.percentile(A1,84))
rng=np.random.default_rng(20261213)
all_det=[]; all_detfilt=[]; bins4_all=[]; bins8_all=[]; split_rows=[]; vario_rows=[]; shift_rows=[]; plant_rows=[]; coef_all=[]; det_parquet=[]
summ=[]
for cfg in FIELDS:
    ex,ra0,dec0,g,d,dt_med=load_field(cfg)
    summ.append(f"{cfg['field']} gaia_sample_isolated={len(g)} roman_passrows={len(d)} cells={(d.groupby(['ie','det']).ngroups)} dt_med={dt_med:.3f} ra0={ra0} dec0={dec0}")
    raw=match_field(cfg,ex,ra0,dec0,g,d)
    summ.append(f"{cfg['field']} real_matched_detections={len(raw)} cells_with_match={raw.groupby(['ie','det']).ngroups if len(raw) else 0}")
    df,coefs=frame_residuals(raw); coef_all.append(coefs)
    df["half"]=0
    for _f,_sub in df.groupby("field"):
        _ids=np.sort(_sub.source_id.unique()); _perm=np.random.default_rng(20261213).permutation(len(_ids))
        _hmap={int(s):int(_perm[k]%2) for k,s in enumerate(_ids)}
        df.loc[_sub.index,"half"]=df.loc[_sub.index,"source_id"].map(_hmap).astype(int)
    summ.append(f"{cfg['field']} use_after_cellcuts={int(df.use.sum())} affine_cells={int((df[df.use].groupby(['ie','det']).cellclass.first()=='A').sum())} trans_cells={int((df[df.use].groupby(['ie','det']).cellclass.first()=='T').sum())}")
    det_parquet.append(df)
    b4=bin_table(df,1024,4,10); bins4_all.append(b4)
    b8=bin_table(df,512,8,20); bins8_all.append(b8)
    u=df[df.use]
    # per detector headline (pooled filters)
    for det,subb in b4.groupby("det"):
        A,Amed=amplitude_from_bins(subb); Anoise,Alo,Ahi=mc_amplitudes(subb,rng)
        subu=u[u.det==det]
        all_det.append(dict(field=cfg["field"],prog=cfg["prog"],det=int(det),Ndet=int(len(subu)),Ncells=int(subu.groupby(['ie']).ngroups),Nfilt=int(subu.filt.nunique()),
            med_vector_mag=float(np.hypot(np.median(subu.dxr.values),np.median(subu.dyr.values))),madx=float(mad_sigma(subu.dxr.values)) if len(subu) else np.nan,mady=float(mad_sigma(subu.dyr.values)) if len(subu) else np.nan,
            nbins4=int(len(subb)),A_mas=A,A_med_mas=Amed,A_noise_mas=Anoise,A_lo84=Alo,A_hi84=Ahi))
    # per detector-filter 4x4
    df_f=df.copy()
    # reuse bin_table logic by grouping extra: quick manual via b4 on filt-split subsets
    for filt,subdf in df_f.groupby("filt"):
        bf=bin_table(subdf,1024,4,10)
        if len(bf)==0: continue
        for det,subb in bf.groupby("det"):
            A,Amed=amplitude_from_bins(subb)
            all_detfilt.append(dict(field=cfg["field"],prog=cfg["prog"],det=int(det),filt=filt,Ndet=int(((subdf.use)&(subdf.det==det)).sum()),nbins4=int(len(subb)),A_mas=A,A_med_mas=Amed))
    # split-half by source_id parity, 4x4
    for det in sorted(u.det.unique()):
        subu=u[u.det==det]
        halves={}
        for par in (0,1):
            s=subu[subu.half.values==par]
            bb=bin_table(s.assign(use=True),1024,4,5)
            halves[par]=bb.set_index(["bx","by"]) if len(bb) else pd.DataFrame()
        if len(halves[0]) and len(halves[1]):
            common=halves[0].index.intersection(halves[1].index)
            if len(common)>=4:
                x1=np.r_[halves[0].loc[common,"meddx"].values,halves[0].loc[common,"meddy"].values]
                x2=np.r_[halves[1].loc[common,"meddx"].values,halves[1].loc[common,"meddy"].values]
                r=float(np.corrcoef(x1,x2)[0,1]) if np.std(x1)>0 and np.std(x2)>0 else np.nan
                diff=np.hypot(halves[0].loc[common,"meddx"].values-halves[1].loc[common,"meddx"].values,halves[0].loc[common,"meddy"].values-halves[1].loc[common,"meddy"].values)
                split_rows.append(dict(field=cfg["field"],det=int(det),nbins_common=int(len(common)),r_split=r,mean_abs_diff_mas=float(np.mean(diff)),median_abs_diff_mas=float(np.median(diff))))
            else:
                split_rows.append(dict(field=cfg["field"],det=int(det),nbins_common=int(len(common)),r_split=np.nan,mean_abs_diff_mas=np.nan,median_abs_diff_mas=np.nan))
        else:
            split_rows.append(dict(field=cfg["field"],det=int(det),nbins_common=0,r_split=np.nan,mean_abs_diff_mas=np.nan,median_abs_diff_mas=np.nan))
    # variogram + structure scale from 8x8, split-half lag correlation
    # build half bin tables on 8x8
    half8={}
    for par in (0,1):
        s=u[u.half.values==par]; half8[par]=bin_table(s.assign(use=True),512,8,10)
    for det in sorted(b8.det.unique()) if len(b8) else []:
        bb=b8[b8.det==det].copy()
        if len(bb)<16:
            vario_rows.append(dict(field=cfg["field"],det=int(det),nbins8=int(len(bb)),gamma_512=np.nan,gamma_1024=np.nan,gamma_2048=np.nan,gamma_3072=np.nan,gamma_4096=np.nan,rho_512=np.nan,rho_1024=np.nan,rho_2048=np.nan,rho_3072=np.nan,rho_4096=np.nan,structure_scale_px=np.nan,structure_note="NOT_MEASURED_lt16bins"))
            continue
        cx=(bb.bx.values+0.5)*512.0; cy=(bb.by.values+0.5)*512.0; vx=bb.meddx.values; vy=bb.meddy.values
        h1=half8[0][half8[0].det==det].set_index(["bx","by"]) if len(half8[0]) else pd.DataFrame()
        h2=half8[1][half8[1].det==det].set_index(["bx","by"]) if len(half8[1]) else pd.DataFrame()
        gam={}; rho={}
        for htarget in (512,1024,2048,3072,4096):
            diffs=[]; pairs1=[]; pairs2=[]
            for i in range(len(bb)):
                for jj in range(i+1,len(bb)):
                    h=float(np.hypot(cx[i]-cx[jj],cy[i]-cy[jj])); hb=int(round(h/512.0))*512
                    if hb!=htarget: continue
                    diffs.append((vx[i]-vx[jj])**2+(vy[i]-vy[jj])**2)
                    # split-half lag pairs: half1 at i vs half2 at j and vice versa
                    keyi=(int(bb.bx.values[i]),int(bb.by.values[i])); keyj=(int(bb.bx.values[jj]),int(bb.by.values[jj]))
                    if keyi in h1.index and keyj in h2.index and keyi in h2.index and keyj in h1.index:
                        pairs1 += [h1.loc[keyi,"meddx"],h1.loc[keyi,"meddy"],h2.loc[keyi,"meddx"],h2.loc[keyi,"meddy"]]
                        pairs2 += [h2.loc[keyj,"meddx"],h2.loc[keyj,"meddy"],h1.loc[keyj,"meddx"],h1.loc[keyj,"meddy"]]
            gam[htarget]=float(0.5*np.mean(diffs)) if diffs else np.nan
            rho[htarget]=float(np.corrcoef(pairs1,pairs2)[0,1]) if len(pairs1)>=8 and np.std(pairs1)>0 and np.std(pairs2)>0 else np.nan
        # structure scale: first h rho<0.5 interpolated
        hs=[512,1024,2048,3072,4096]; scale=np.nan; note=""
        if np.isfinite(rho.get(512,np.nan)) and rho[512]<0.5: scale=512.0; note="le512"
        else:
            for a_,b_ in zip(hs[:-1],hs[1:]):
                if np.isfinite(rho.get(a_,np.nan)) and np.isfinite(rho.get(b_,np.nan)) and rho[a_]>=0.5 and rho[b_]<0.5:
                    scale=float(a_+(rho[a_]-0.5)/(rho[a_]-rho[b_])*(b_-a_)); note="interp_rho0.5"; break
            if not np.isfinite(scale):
                if all(np.isfinite(rho.get(h,np.nan)) and rho[h]>=0.5 for h in hs if np.isfinite(rho.get(h,np.nan))): note="gt4096"
                else: note="undefined_rho_missing"
        vario_rows.append(dict(field=cfg["field"],det=int(det),nbins8=int(len(bb)),
            gamma_512=gam.get(512),gamma_1024=gam.get(1024),gamma_2048=gam.get(2048),gamma_3072=gam.get(3072),gamma_4096=gam.get(4096),
            rho_512=rho.get(512),rho_1024=rho.get(1024),rho_2048=rho.get(2048),rho_3072=rho.get(3072),rho_4096=rho.get(4096),
            structure_scale_px=scale,structure_note=note))
    # shifted controls K1
    for sname,sx,sy in [("shift_+30Dec",0.0,30.0),("shift_-30Dec",0.0,-30.0),("shift_+30RA",30.0,0.0)]:
        raw_s=match_field(cfg,ex,ra0,dec0,g,d,shift_x=sx,shift_y=sy)
        if len(raw_s)==0:
            shift_rows.append(dict(field=cfg["field"],shift=sname,n_matched=0,A_pooled_mas=np.nan)); continue
        dfs,_=frame_residuals(raw_s); bs=bin_table(dfs,1024,4,10)
        # pooled A over detectors (weighted by bin N)
        if len(bs):
            A=np.sqrt(np.average(bs.meddx.values**2+bs.meddy.values**2,weights=bs.N.values))
        else: A=np.nan
        shift_rows.append(dict(field=cfg["field"],shift=sname,n_matched=int(len(raw_s)),n_use=int(dfs.use.sum()),A_pooled_mas=float(A) if np.isfinite(A) else np.nan))
    # planted K3
    raw_p=match_field(cfg,ex,ra0,dec0,g,d,inject=True)
    dfp,_=frame_residuals(raw_p)
    bp=bin_table(dfp,1024,4,10)
    # injected bin medians per (det,bx,by) from dfp dxinj (before frame removal)
    up=dfp[dfp.use].copy(); up["bx"]=np.clip((up.x_psf.values//1024).astype(int),0,3); up["by"]=np.clip((up.y_psf.values//1024).astype(int),0,3)
    injb=up.groupby(["det","bx","by"]).agg(injdx=("dxinj","median"),injdy=("dyinj","median")).reset_index()
    mm=bp.merge(injb,on=["det","bx","by"],how="inner")
    if len(mm)>=6:
        x=np.r_[mm.injdx.values,mm.injdy.values]; y=np.r_[mm.meddx.values,mm.meddy.values]
        slope=float(np.sum(x*y)/np.sum(x*x)) if np.sum(x*x)>0 else np.nan
        # fit with intercept too
        A_mat=np.c_[x,np.ones(len(x))]; coef,*_=np.linalg.lstsq(A_mat,y,rcond=None)
        rms=float(np.sqrt(np.mean((y-(coef[0]*x+coef[1]))**2)))
        Arec=float(np.sqrt(np.average(mm.meddx.values**2+mm.meddy.values**2,weights=mm.N.values)))
        Ainj=float(np.sqrt(np.average(mm.injdx.values**2+mm.injdy.values**2,weights=mm.N.values)))
        plant_rows.append(dict(field=cfg["field"],nbins=int(len(mm)),slope_nointercept=slope,slope_withintercept=float(coef[0]),intercept_mas=float(coef[1]),rms_diff_mas=rms,A_recovered_mas=Arec,A_injected_mas=Ainj))
    else:
        plant_rows.append(dict(field=cfg["field"],nbins=int(len(mm)),slope_nointercept=np.nan,slope_withintercept=np.nan,intercept_mas=np.nan,rms_diff_mas=np.nan,A_recovered_mas=np.nan,A_injected_mas=np.nan))
pd.DataFrame(all_det).to_csv(OUT+"/per_detector.csv",index=False)
pd.DataFrame(all_detfilt).to_csv(OUT+"/per_detector_filter.csv",index=False)
pd.concat(bins4_all,ignore_index=True).to_csv(OUT+"/bins4.csv",index=False)
pd.concat(bins8_all,ignore_index=True).to_csv(OUT+"/bins8.csv",index=False)
pd.DataFrame(split_rows).to_csv(OUT+"/split_half.csv",index=False)
pd.DataFrame(vario_rows).to_csv(OUT+"/variogram.csv",index=False)
pd.DataFrame(shift_rows).to_csv(OUT+"/shifted.csv",index=False)
pd.DataFrame(plant_rows).to_csv(OUT+"/planted.csv",index=False)
pd.concat(coef_all,ignore_index=True).to_csv(OUT+"/cell_coefs.csv",index=False)
pd.concat(det_parquet,ignore_index=True).to_parquet(OUT+"/detections.parquet")
open(OUT+"/controls_summary.txt","w").write("\n".join(summ)+"\n")
print("\n".join(summ))
print(pd.DataFrame(all_det).to_string(index=False))
print(pd.DataFrame(split_rows).to_string(index=False))
print(pd.DataFrame(vario_rows).to_string(index=False))
print(pd.DataFrame(shift_rows).to_string(index=False))
print(pd.DataFrame(plant_rows).to_string(index=False))
