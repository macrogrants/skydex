import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
try:
    import pyarrow as _pa; _pa.set_cpu_count(1); _pa.set_io_thread_count(1)
except Exception: pass
ARC=3600.0; ROOT="the project root"; OUT=ROOT+"/work/muse_astrompm"
def tan_project(ra,dec,ra0,dec0):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float)); a0=np.radians(ra0); d0=np.radians(dec0)
    c=np.sin(d0)*np.sin(dec)+np.cos(d0)*np.cos(dec)*np.cos(ra-a0)
    xi=np.cos(dec)*np.sin(ra-a0)/c; eta=(np.cos(d0)*np.sin(dec)-np.sin(d0)*np.cos(dec)*np.cos(ra-a0))/c
    return np.degrees(xi)*ARC, np.degrees(eta)*ARC
def mad_sigma(x):
    x=np.asarray(x,float); x=x[np.isfinite(x)]
    if len(x)<5: return np.nan
    return 1.4826*np.median(np.abs(x-np.median(x)))
def decyear(mjd): return 2000.0+(np.asarray(mjd,float)-51544.5)/365.25
def wilson(k,n):
    if n==0: return (np.nan,np.nan)
    z=1.96; p=k/n; d=1+z*z/n; c=p+z*z/(2*n); w=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return ((c-w)/d,(c+w)/d)
FIELDS=[
 dict(field="1049_cosmos", prog="1049", master="work/pm/cosmos/roman_master.parquet", gaia="work/pm/ext/gaia_cosmos.csv", pm="work/pm/cosmos/pm_all.parquet", prim="f158", magsat=17.5),
 dict(field="1062_edfs", prog="1062", master="work/pm/edfs1062/roman_master.parquet", gaia="work/pm/ext/gaia_edfs1062.csv", pm="work/pm/edfs1062/pm_all.parquet", prim="f106", magsat=18.0),
]
rate_rows=[]; split_rows=[]; shift_rows=[]; inj_rows=[]; b_rows=[]; agree_rows=[]; summary=[]
allA=[]
for cfg in FIELDS:
    prim=cfg["prim"]; magcol="mag_"+prim; magstdcol="magstd_"+prim
    g=pd.read_csv(ROOT+"/"+cfg["gaia"])
    g["source_id"]=g.source_id.astype("int64")
    gall=g.copy()
    g=g[g.astrometric_params_solved.isin([31,95]) & np.isfinite(g.pmra) & np.isfinite(g.pmdec) & np.isfinite(g.pmra_error) & np.isfinite(g.pmdec_error) & (g.phot_g_mean_mag<=20.5)].copy()
    M=pd.read_parquet(ROOT+"/"+cfg["master"])
    ra0=float(M.ra0.iloc[0]); dec0=float(M.dec0.iloc[0])
    filtcols=[c for c in M.columns if c.startswith("n_f") or c.startswith("mag_f")]
    Msub=M[["rid","xi","eta","ra","dec","ext","sharp","nexp","edge_med","psfflag_max","nn","mjd","xstd","ystd",magcol,magstdcol]+[c for c in filtcols if c not in (magcol,)+tuple()]].copy()
    # roman cuts (frozen rules)
    rc = (Msub.ext<0.5) & Msub.sharp.between(0.3,1.7) & (Msub.nexp>=4) & (Msub.edge_med>30) & (Msub.psfflag_max<=1) & Msub[magcol].between(cfg["magsat"],22.0)
    if magstdcol in Msub: rc = rc & (Msub[magstdcol]<0.5)
    R=Msub[rc].reset_index(drop=True)
    dt_med=float(np.median(decyear(R.mjd.values))-2016.0)
    gxi,g_eta=tan_project(g.ra.values,g.dec.values,ra0,dec0)
    g=g.assign(xi16=gxi,eta16=g_eta)
    g["xip"]=g.xi16+g.pmra.values*dt_med/1000.0; g["etap"]=g.eta16+g.pmdec.values*dt_med/1000.0
    rtree=cKDTree(np.c_[R.xi.values,R.eta.values]); gtree=cKDTree(np.c_[g.xip.values,g.etap.values])
    dist,idx=rtree.query(np.c_[g.xip.values,g.etap.values],k=1)
    keep=dist<0.5
    # uniqueness: one Gaia per Roman (count duplicates) and no other Gaia within 0.5 of Roman
    g2=g[keep].copy(); g2["ridx"]=idx[keep]; g2["match_dist"]=dist[keep]
    dup=g2.duplicated(subset=["ridx"],keep=False); g2=g2[~dup].copy()
    balls=gtree.query_ball_point(np.c_[g2.xip.values,g2.etap.values],r=0.5)
    g2=g2[[len(b)==1 for b in balls]].copy()
    r=R.iloc[g2.ridx.values].reset_index(drop=True)
    dt=decyear(r.mjd.values)-2016.0
    xip=g2.xi16.values+g2.pmra.values*dt/1000.0; etap=g2.eta16.values+g2.pmdec.values*dt/1000.0
    dx=(r.xi.values-xip)*1000.0; dy=(r.eta.values-etap)*1000.0  # mas
    # Gaia neighbours within 2.5 arcsec (all gaia rows in cone table, propagated approx with dt_med)
    axi,aeta=tan_project(gall.ra.values,gall.dec.values,ra0,dec0)
    axip=axi+np.nan_to_num(gall.pmra.values)*dt_med/1000.0; aetap=aeta+np.nan_to_num(gall.pmdec.values)*dt_med/1000.0
    atree=cKDTree(np.c_[axip,aetap])
    nb=atree.query_ball_point(np.c_[xip,etap],r=2.5)
    gaia_nn=np.array([len(x)-1 for x in nb])
    df=pd.DataFrame(dict(field=cfg["field"],prog=cfg["program"] if "program" in cfg else cfg["prog"],source_id=g2.source_id.values,rid=r.rid.values,G=g2.phot_g_mean_mag.values,pmra_g=g2.pmra.values,pmdec_g=g2.pmdec.values,pmra_e=g2.pmra_error.values,pmdec_e=g2.pmdec_error.values,ra_e=g2.ra_error.values,dec_e=g2.dec_error.values,ruwe=g2.ruwe.values,parallax=g2.parallax.values,params=g2.astrometric_params_solved.values,ra_g=g2.ra.values,dec_g=g2.dec.values,ra_r=r.ra.values,dec_r=r.dec.values,dt=dt,dx_mas=dx,dy_mas=dy,gaia_nn25=gaia_nn,roman_nn=r.nn.values,roman_mag=r[magcol].values,roman_magstd=r[magstdcol].values if magstdcol in r else np.nan,nexp=r.nexp.values,edge_med=r.edge_med.values,sharp=r.sharp.values,xstd=r.xstd.values,ystd=r.ystd.values,match_dist=g2.match_dist.values))
    for c in filtcols: df[c]=r[c].values if c in r else np.nan
    # local frame: 60 nearest reference stars G<19.5 within 600 arcsec, exclude self
    refmask=np.where(df.G.values<19.5)[0]
    reftree=cKDTree(np.c_[r.xi.values[refmask],r.eta.values[refmask]])
    locx=np.full(len(df),np.nan); locy=np.full(len(df),np.nan); nloc=np.zeros(len(df),int)
    # map position in ref array
    pos_in_ref={int(v):k for k,v in enumerate(refmask)}
    dd,ii=reftree.query(np.c_[r.xi.values,r.eta.values],k=min(80,len(refmask)))
    for n in range(len(df)):
        cand=[]
        for dpos,k in zip(dd[n],ii[n]):
            if dpos>600: continue
            gi=int(refmask[k])
            if gi==n: continue
            cand.append(gi)
            if len(cand)>=60: break
        if len(cand)>=20:
            locx[n]=np.median(dx[cand]); locy[n]=np.median(dy[cand]); nloc[n]=len(cand)
    medx=np.nanmedian(dx); medy=np.nanmedian(dy)
    bad=np.isnan(locx); locx[bad]=medx; locy[bad]=medy; nloc[bad]=-1
    df["locx"]=locx; df["locy"]=locy; df["nloc"]=nloc
    df["Ax"]=(dx-locx)/dt; df["Ay"]=(dy-locy)/dt
    df["clean"]=(df.gaia_nn25==0)&(df.roman_nn>2.5)
    df["gbin"]=np.clip(np.floor(df.G.values),14,20).astype(int)
    # empirical sigma per G bin from ALL
    sig={}
    for gb,sub in df.groupby("gbin"):
        sig[int(gb)]=(mad_sigma(sub.Ax.values),mad_sigma(sub.Ay.values),len(sub))
    df["sigx"]=df.gbin.map(lambda v: sig[int(v)][0]); df["sigy"]=df.gbin.map(lambda v: sig[int(v)][1])
    df["S_A"]=np.hypot(df.Ax/df.sigx,df.Ay/df.sigy); df["Aabs"]=np.hypot(df.Ax,df.Ay)
    df["sig_formal"]=np.hypot(df.Ax*0+np.sqrt(df.ra_e.values**2+(df.pmra_e.values*dt)**2+ (np.nan_to_num(r.xstd.values)*1000)**2/np.maximum(df.nexp.values,1)),0)  # placeholder replaced below
    # formal per-axis (mas/yr): Gaia pos err and pm err*dt, Roman scatter/sqrt(nexp), all /dt
    fx=np.sqrt(df.ra_e.values**2+(df.pmra_e.values*dt)**2+np.nan_to_num(r.xstd.values*1000)**2/np.maximum(df.nexp.values,1))/dt
    fy=np.sqrt(df.dec_e.values**2+(df.pmdec_e.values*dt)**2+np.nan_to_num(r.ystd.values*1000)**2/np.maximum(df.nexp.values,1))/dt
    df["sigfx"]=fx; df["sigfy"]=fy; df["S_formal"]=np.hypot(df.Ax/fx,df.Ay/fy)
    allA.append(df)
    summary.append(cfg["field"]+" gaia_rows="+str(len(gall))+" gaia_5_6param_Gle20.5="+str(len(g))+" roman_cuts="+str(len(R))+" matched_ALL="+str(len(df))+" clean="+str(int(df.clean.sum()))+" dt_med="+f"{dt_med:.3f}"+" sig_bins="+str(sig))
    # rate tables
    thresholds=[("S>=5 & |A|>=2",5.0,2.0),("S>=4 & |A|>=2",4.0,2.0),("S>=5 & |A|>=3",5.0,3.0),("S>=5 & |A|>=5",5.0,5.0),("|A|>=3 (any S)",0.0,3.0),("|A|>=5 (any S)",0.0,5.0)]
    for sname,smask in [("ALL",np.ones(len(df),bool)),("CLEAN",df.clean.values)]:
        sub=df[smask]; N=len(sub)
        for tname,smin,amin in thresholds:
            sel=(sub.S_A.values>=smin)&(sub.Aabs.values>=amin) if smin>0 else (sub.Aabs.values>=amin)
            k=int(sel.sum())
            if smin>0: exp=N*np.exp(-0.5*smin*smin)
            else:
                siso=np.sqrt(0.5*(sub.sigx.values**2+sub.sigy.values**2)); exp=float(np.sum(np.exp(-0.5*(amin/siso)**2)))
            lo,hi=wilson(k,N)
            rate_rows.append(dict(field=cfg["field"],sample=sname,threshold=tname,N=N,k=k,expected_gauss=exp,excess=k-exp,excess_err=float(np.sqrt(k+exp)),rate_per1000=1000*k/N if N else np.nan,lo_per1000=1000*lo,hi_per1000=1000*hi))
    # splits on headline tail, CLEAN where applicable plus gaia_nn split on ALL
    def add_split(var,bins,labels,mask):
        sub=df[mask]
        head=(sub.S_A.values>=5)&(sub.Aabs.values>=2)
        vals=sub[var].values if var in sub else None
        for lab,lo_,hi_ in zip(labels,bins[:-1],bins[1:]):
            m=(vals>=lo_)&(vals<hi_)
            if var=="gaia_nn25": m=(vals==lo_) if hi_==lo_+1 else (vals>=lo_)
            N=int(m.sum()); k=int((head&m).sum())
            if N: split_rows.append(dict(field=cfg["field"],split=var,bin=lab,N=N,k=k,rate_per1000=1000*k/N))
    add_split("G",[14,16,18,19,20.5],["14-16","16-18","18-19","19-20.5"],df.clean.values)
    add_split("roman_nn",[0,1.5,3,1e9],["<1.5","1.5-3",">3"],df.clean.values)
    add_split("ruwe",[0,1.0,1.4,1e9],["<1.0","1.0-1.4",">1.4"],df.clean.values)
    add_split("parallax",[-1,1,3,1e9],["<1","1-3",">3"],df.clean.values)
    add_split("roman_mag",[cfg["magsat"],cfg["magsat"]+1,cfg["magsat"]+2,22.01],["sat+0-1","sat+1-2","sat+2+"],df.clean.values)
    add_split("gaia_nn25",[0,1,2,999],["0","1",">=2"],np.ones(len(df),bool))
    # shifted controls C1
    for shname,sx,sy in [("shift_+30Dec",0,30.0),("shift_-30Dec",0,-30.0),("shift_+30RA",30.0,0)]:
        d2,idx2=rtree.query(np.c_[g.xip.values+sx,g.etap.values+sy],k=1)
        m2=d2<0.5
        # roman cuts already in R; count matches per input gaia star passing gaia cut
        subg=g[m2]; subr=R.iloc[idx2[m2]]
        if len(subg)==0:
            shift_rows.append(dict(field=cfg["field"],shift=shname,n_input=len(g),n_matched=0,frac=np.nan,k_tail=0)); continue
        dt2=decyear(subr.mjd.values)-2016.0
        xip2=subg.xi16.values+subg.pmra.values*dt2/1000.0+sx; etap2=subg.eta16.values+subg.pmdec.values*dt2/1000.0+sy
        dx2=(subr.xi.values-xip2)*1000.0-medx; dy2=(subr.eta.values-etap2)*1000.0-medy
        Ax2=dx2/dt2; Ay2=dy2/dt2
        gb=np.clip(np.floor(subg.phot_g_mean_mag.values),14,20).astype(int)
        defsx=float(np.nanmedian([v[0] for v in sig.values()])); defsy=float(np.nanmedian([v[1] for v in sig.values()])); sxv=np.array([sig.get(int(v),(defsx,defsy,0))[0] for v in gb]); syv=np.array([sig.get(int(v),(defsx,defsy,0))[1] for v in gb])
        S2=np.hypot(Ax2/sxv,Ay2/syv); A2=np.hypot(Ax2,Ay2)
        k=int(((S2>=5)&(A2>=2)).sum())
        shift_rows.append(dict(field=cfg["field"],shift=shname,n_input=len(g),n_matched=int(m2.sum()),frac=float(m2.mean()),k_tail=k))
    # injection C4 on CLEAN
    rng=np.random.default_rng(20261212)
    sub=df[df.clean].reset_index(drop=True)
    for amp in (2.0,5.0,10.0):
        sel=rng.random(len(sub))<0.05
        if sel.sum()==0: continue
        ang=rng.uniform(0,2*np.pi,sel.sum())
        Ax_inj=sub.Ax.values.copy(); Ay_inj=sub.Ay.values.copy()
        Ax_inj[sel]+=amp*np.cos(ang); Ay_inj[sel]+=amp*np.sin(ang)
        S_inj=np.hypot(Ax_inj/sub.sigx.values,Ay_inj/sub.sigy.values); A_inj=np.hypot(Ax_inj,Ay_inj)
        rec=int(((S_inj>=5)&(A_inj>=2)&sel).sum())
        inj_rows.append(dict(field=cfg["field"],amp_mas_yr=amp,n_injected=int(sel.sum()),n_recovered_headline=rec,efficiency=rec/max(int(sel.sum()),1)))
    # Method B
    colsB=["g_source_id","pmx","pmy","g_pmra","g_pmdec","g_pmra_error","g_pmdec_error","g_phot_g_mean_mag","g_ruwe","used","notie","E","pm_err","S","rid"]
    B=pd.read_parquet(ROOT+"/"+cfg["pm"],columns=[c for c in colsB if c in pd.read_parquet(ROOT+"/"+cfg["pm"],columns=colsB[:1]).columns])
    # safer: re-read with available cols from schema via first read above may drop; use pyarrow names
    import pyarrow.parquet as pq
    names=pq.ParquetFile(ROOT+"/"+cfg["pm"]).schema_arrow.names
    use=[c for c in colsB if c in names]
    B=pd.read_parquet(ROOT+"/"+cfg["pm"],columns=use)
    for c in ("used","notie","E"):
        if c not in B: B[c]=False
    bm=np.isfinite(B.g_pmra)&np.isfinite(B.g_pmdec)&np.isfinite(B.pmx)&np.isfinite(B.pmy)&(B.used==True)&(B.notie!=True)&(B.E!=True)
    if "g_ruwe" in B: bm=bm&(B.g_ruwe<1.4)
    B=B[bm].copy(); B["Bx"]=B.pmx-B.g_pmra; B["By"]=B.pmy-B.g_pmdec; B["Babs"]=np.hypot(B.Bx,B.By)
    B["gbin"]=np.floor(B.g_phot_g_mean_mag.values).astype(int)
    bsig={}
    for gb,ss in B.groupby("gbin"): bsig[int(gb)]=(mad_sigma(ss.Bx.values),mad_sigma(ss.By.values),len(ss))
    B["sigx"]=B.gbin.map(lambda v: bsig.get(int(v),(np.nan,np.nan,0))[0]); B["sigy"]=B.gbin.map(lambda v: bsig.get(int(v),(np.nan,np.nan,0))[1])
    B=B[np.isfinite(B.sigx)&np.isfinite(B.sigy)&(B.sigx>0)&(B.sigy>0)].copy()
    B["S_B"]=np.hypot(B.Bx/B.sigx,B.By/B.sigy)
    for tname,smin,amin in thresholds[:4]:
        sel=(B.S_B.values>=smin)&(B.Babs.values>=amin); k=int(sel.sum()); N=len(B)
        b_rows.append(dict(field=cfg["field"],method="B_pm_all_minus_Gaia",threshold=tname,N=N,k=k,expected_gauss=N*np.exp(-0.5*smin*smin),sig_median=float(np.nanmedian(np.r_[B.sigx.values,B.sigy.values]))))
    # B slope (positive control C5), MAD-clipped linear fit per axis
    for axis,colx,coly,errcol in [("RA","g_pmra","pmx","g_pmra_error"),("Dec","g_pmdec","pmy","g_pmdec_error")]:
        x=B[colx].values; y=B[coly].values; sel=np.ones(len(B),bool)
        for _ in range(4):
            A=np.c_[x[sel],np.ones(sel.sum())]; p,*_=np.linalg.lstsq(A,y[sel],rcond=None)
            r=y-(p[0]*x+p[1]); s=mad_sigma(r[sel]); sel=np.abs(r)<4*s
        summary.append(cfg["field"]+" MethodB_clean_sample="+str(len(B))+" "+axis+" slope="+f"{p[0]:.4f}"+" offset="+f"{p[1]:.3f}"+" MAD="+f"{s:.3f}")
    # agreement for A headline tail (CLEAN and ALL)
    df["inB"]=df.source_id.isin(set(B.g_source_id.astype("int64").values))
    mrg=df.merge(B[["g_source_id","Bx","By","S_B","Babs","sigx","sigy"]],left_on="source_id",right_on="g_source_id",how="left",suffixes=("","_B"))
    head=mrg[(mrg.S_A>=5)&(mrg.Aabs>=2)]
    for _,row in head.iterrows():
        if np.isfinite(row.Bx):
            agree = abs(row.Bx-row.Ax)<3*row.sigx_B if "sigx_B" in row else False
            # sig cols collide: B sigx renamed? pandas suffixes: sigx (A) vs sigx_B? check names at runtime via columns
            agree_rows.append(dict(field=cfg["field"],source_id=int(row.source_id),clean=bool(row.clean),Ax=row.Ax,Ay=row.Ay,S_A=row.S_A,Bx=row.Bx,By=row.By,S_B=row.S_B))
        else:
            agree_rows.append(dict(field=cfg["field"],source_id=int(row.source_id),clean=bool(row.clean),Ax=row.Ax,Ay=row.Ay,S_A=row.S_A,Bx=np.nan,By=np.nan,S_B=np.nan))
    # C5: tail rate among 30 highest |Gaia pm| CLEAN
    subc=df[df.clean].copy(); subc["gpm"]=np.hypot(subc.pmra_g,subc.pmdec_g)
    top=subc.nlargest(30,"gpm"); k5=int(((top.S_A>=5)&(top.Aabs>=2)).sum())
    summary.append(cfg["field"]+" C5_top30_Gaia_pm_tail="+str(k5)+"/30 gpm_range="+f"{top.gpm.min():.1f}-{top.gpm.max():.1f}")
    mrg.to_parquet(OUT+"/matched_"+cfg["field"]+".parquet")
    B.to_parquet(OUT+"/methodB_"+cfg["field"]+".parquet")
pd.DataFrame(rate_rows).to_csv(OUT+"/rates.csv",index=False)
pd.DataFrame(split_rows).to_csv(OUT+"/splits.csv",index=False)
pd.DataFrame(shift_rows).to_csv(OUT+"/shifted.csv",index=False)
pd.DataFrame(inj_rows).to_csv(OUT+"/injection.csv",index=False)
pd.DataFrame(b_rows).to_csv(OUT+"/methodB_rates.csv",index=False)
pd.DataFrame(agree_rows).to_csv(OUT+"/agreement_tail.csv",index=False)
open(OUT+"/controls_summary.txt","w").write("\n".join(summary)+"\n")
print("\n".join(summary))
print(pd.DataFrame(rate_rows).to_string(index=False))
print(pd.DataFrame(b_rows).to_string(index=False))
print(pd.DataFrame(shift_rows).to_string(index=False))
print(pd.DataFrame(inj_rows).to_string(index=False))
