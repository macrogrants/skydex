import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, json, math
from scipy.spatial import cKDTree
OUT="work/muse_kbocolors"
M=pd.read_csv(OUT+"/measurements.csv"); M=M[M.match_ok==1]
F=pd.read_csv(OUT+"/per_filter_means.csv")
C=pd.read_csv(OUT+"/colours_per_visit.csv")
COLS=["ra_psf","dec_psf","aper04_flux","aper04_flux_err","aper08_flux","aper08_flux_err","psf_flux","psf_flux_err","is_extended","nn_distance","det"]
def catpath(exp,filt):
    prog=str(exp)[1:6]
    if prog=="01020": return "work/movers/cat/1020/%s_%s.parquet"%(exp,filt)
    if prog=="01049": return "work/transients/cat/1049/%s_%s.parquet"%(exp,filt)
    return None
cache={}
def load(exp,filt,mover_mean):
    key=(exp,filt)
    if key in cache: return cache[key]
    fn=catpath(exp,filt)
    if fn is None or not os.path.exists(fn): cache[key]=None; return None
    d=pd.read_parquet(fn,columns=COLS)
    return d
def prefilter(d,mover_mean):
    if d is None or len(d)==0: return d.iloc[0:0] if d is not None else d
    sn=d.aper04_flux.values/d.aper04_flux_err.values
    ok=np.isfinite(d.ra_psf.values)&np.isfinite(d.dec_psf.values)&np.isfinite(d.aper04_flux.values)&(d.aper04_flux.values>0)&np.isfinite(sn)&(sn>=8)
    if "is_extended" in d: ok&= (~d.is_extended.values.astype(bool))
    if "nn_distance" in d: ok&= (d.nn_distance.values>2.97)
    if np.isfinite(mover_mean) and mover_mean>0: ok&= (d.aper04_flux.values>=mover_mean/4.0)&(d.aper04_flux.values<=mover_mean*4.0)
    return d[ok]
def robust(x):
    x=np.asarray(x); x=x[np.isfinite(x)]
    if len(x)==0: return dict(n=0,median=np.nan,mad_sig=np.nan,p16=np.nan,p84=np.nan,p1=np.nan,p99=np.nan)
    med=float(np.median(x)); mad=float(1.4826*np.median(np.abs(x-med)))
    q=np.percentile(x,[1,16,84,99])
    return dict(n=int(len(x)),median=med,mad_sig=mad,p1=float(q[0]),p16=float(q[1]),p84=float(q[2]),p99=float(q[3]))
target=C[(C.pairkind.isin(["headline","adjacent"]))&np.isfinite(C.aper04_colour)].copy()
rows=[]; star_rows=[]
print("target visit-pairs",len(target),flush=True)
for ti,t in enumerate(target.itertuples()):
    visit=t.visit; fa=t.filt_a; fb=t.filt_b
    cache.clear()
    mf={}
    for f in (fa,fb):
        r=F[(F.visit==visit)&(F.filt==f)]
        mf[f]=float(r.aper04_flux.iloc[0]) if len(r) else np.nan
    ga=M[(M.visit==visit)&(M.filt==fa)].sort_values("mjd"); gb=M[(M.visit==visit)&(M.filt==fb)].sort_values("mjd")
    if len(ga)==0 or len(gb)==0: continue
    seen={}; colours04=[]; colourspsf=[]; colours08=[]
    for _,ra_ in ga.iterrows():
        ea=str(ra_.exp_id); eb=str(gb.iloc[int(np.argmin(np.abs(gb.mjd.values-ra_.mjd)))].exp_id)
        da=prefilter(load(ea,fa,mf[fa]),mf[fa]); db=prefilter(load(eb,fb,mf[fb]),mf[fb])
        if da is None or db is None or len(da)<5 or len(db)<5: continue
        dec0=math.radians(float(np.median(da.dec_psf.values)))
        xa=np.column_stack([da.ra_psf.values*math.cos(dec0)*3600.0,da.dec_psf.values*3600.0])
        xb=np.column_stack([db.ra_psf.values*math.cos(dec0)*3600.0,db.dec_psf.values*3600.0])
        tree=cKDTree(xa); dist,j=tree.query(xb,k=1)
        for jj in range(len(db)):
            if dist[jj]>0.5: continue
            i=int(j[jj]); ra_s=float(da.ra_psf.values[i]); dec_s=float(da.dec_psf.values[i])
            key=(int(round(ra_s*7200)),int(round(dec_s*7200)))
            if key in seen: continue
            seen[key]=1
            def col(dfa,dfb,fc):
                A=float(dfa[fc].values[i]); B=float(dfb[fc].values[jj])
                return float(-2.5*math.log10(A/B)) if A>0 and B>0 else np.nan
            c04=col(da,db,"aper04_flux"); c08=col(da,db,"aper08_flux") if ("aper08_flux" in da and "aper08_flux" in db) else np.nan; cps=col(da,db,"psf_flux")
            if np.isfinite(c04): colours04.append(c04)
            if np.isfinite(c08): colours08.append(c08)
            if np.isfinite(cps): colourspsf.append(cps)
            star_rows.append(dict(tier=t.tier,object=t.object,visit=visit,filt_a=fa,filt_b=fb,ra=ra_s,dec=dec_s,aper04_colour=c04,aper08_colour=c08,psf_colour=cps))
    L=robust(colours04); L8=robust(colours08); Lp=robust(colourspsf)
    def zperc(cval,ecol,Ld):
        if not np.isfinite(cval) or Ld["n"]<1 or not np.isfinite(Ld["median"]): return (np.nan,np.nan)
        sig=math.sqrt((Ld["mad_sig"] if np.isfinite(Ld["mad_sig"]) else 0)**2+(ecol if np.isfinite(ecol) else 0)**2)
        z=float((cval-Ld["median"])/sig) if sig>0 else np.nan
        arr=np.asarray(colours04 if Ld is L else colourspsf); arr=arr[np.isfinite(arr)]
        pct=float(np.mean(arr<=cval)) if len(arr) else np.nan
        return (z,pct)
    z04,p04=zperc(t.aper04_colour,t.aper04_colour_err,L)
    zps,pps=zperc(t.psf_colour,t.psf_colour_err,Lp) if np.isfinite(getattr(t,"psf_colour",np.nan)) else (np.nan,np.nan)
    z08,p08=zperc(t.aper08_colour,t.aper08_colour_err,L8) if np.isfinite(getattr(t,"aper08_colour",np.nan)) else (np.nan,np.nan)
    rows.append(dict(tier=t.tier,object=t.object,visit=visit,filt_a=fa,filt_b=fb,pairkind=t.pairkind,class_label=t.class_label,rate_arcsec_h=t.rate_arcsec_h,
        mover_aper04_colour=t.aper04_colour,mover_aper04_err=t.aper04_colour_err,mover_aper08_colour=getattr(t,"aper08_colour",np.nan),mover_psf_colour=getattr(t,"psf_colour",np.nan),mover_psf_err=getattr(t,"psf_colour_err",np.nan),
        locus_n=L["n"],locus_median=L["median"],locus_mad_sig=L["mad_sig"],locus_p16=L["p16"],locus_p84=L["p84"],locus_p1=L["p1"],locus_p99=L["p99"],
        locus08_n=L8["n"],locus08_median=L8["median"],locus08_mad_sig=L8["mad_sig"],
        locuspsf_n=Lp["n"],locuspsf_median=Lp["median"],locuspsf_mad_sig=Lp["mad_sig"],
        z_aper04=z04,pct_aper04=p04,z_psf=zps,pct_psf=pps,z_aper08=z08,pct_aper08=p08,
        mover_a_flux=mf[fa],mover_b_flux=mf[fb]))
    if (ti+1)%20==0: print("done",ti+1,"/",len(target),flush=True)
R=pd.DataFrame(rows); R.to_csv(OUT+"/locus_per_visit.csv",index=False)
S=pd.DataFrame(star_rows); S.to_csv(OUT+"/star_colours.csv",index=False)
# control sanity: star z vs own locus (leave-in)
san=[]
for (visit,fa,fb),g in S.groupby(["visit","filt_a","filt_b"]):
    x=g.aper04_colour.values; x=x[np.isfinite(x)]
    if len(x)<30: continue
    med=np.median(x); mad=1.4826*np.median(np.abs(x-med))
    if mad<=0: continue
    z=(x-med)/mad; san.append(dict(visit=visit,filt_a=fa,filt_b=fb,n=int(len(x)),median=float(med),mad_sig=float(mad),frac_absz_gt3=float(np.mean(np.abs(z)>3)),frac_absz_gt5=float(np.mean(np.abs(z)>5)),rms_z=float(np.sqrt(np.mean(z**2)))))
SAN=pd.DataFrame(san); SAN.to_csv(OUT+"/locus_sanity.csv",index=False)
summ=dict(n_visit_pairs=int(len(R)),n_star_rows=int(len(S)),
 locus_n_median=float(R.locus_n.median()) if len(R) else None,
 n_lowN=int((R.locus_n<30).sum()) if len(R) else 0,
 sanity_median_frac_absz_gt3=float(SAN.frac_absz_gt3.median()) if len(SAN) else None)
json.dump(summ,open(OUT+"/stars_meta.json","w"),indent=1)
print(json.dumps(summ,indent=1))
if len(R): print(R.sort_values("z_aper04",key=lambda s: s.abs(),ascending=False).head(20)[["tier","object","visit","filt_a","filt_b","mover_aper04_colour","mover_aper04_err","locus_median","locus_mad_sig","locus_n","z_aper04","pct_aper04","z_psf"]].to_string(index=False))
