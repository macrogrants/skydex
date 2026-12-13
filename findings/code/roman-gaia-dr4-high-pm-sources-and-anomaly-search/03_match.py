import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

def col(G,name):
    return G[name].values.astype(float) if name in G else np.full(len(G),np.nan)

def mjd_to_yr(mjd): return 2016.0+(np.asarray(mjd,float)-57388.5)/365.25  # J2016.0 = MJD 57388.5 (A3 fix)

# ---- Roman positional sigma per source (frozen) ----
def roman_sigma(prog,S):
    sx=np.full(len(S),0.01); sy=np.full(len(S),0.01)
    if prog in ("1049","1062"):
        M=pd.read_parquet(f"work/pm/{'cosmos' if prog=='1049' else 'edfs1062'}/roman_master.parquet",
                          columns=["rid","xstd","ystd","nexp"])
        m=dict(zip(M.rid.values,range(len(M))))
        idx=np.array([m.get(r,-1) for r in S.rid.values])
        ok=idx>=0
        sx[ok]=np.maximum(M.xstd.values[idx[ok]]/np.sqrt(np.maximum(M.nexp.values[idx[ok]],1)),0.01)
        sy[ok]=np.maximum(M.ystd.values[idx[ok]]/np.sqrt(np.maximum(M.nexp.values[idx[ok]],1)),0.01)
    else:
        P=pd.read_parquet("work/muse_gaiaorphans/pervisit_1084.parquet")
        labmap={l:i for i,l in enumerate(S.lab.values)} if "lab" in S else {}
        dec0=np.radians(np.median(S.dec.values))
        for l, g in P.groupby("lab"):
            i=labmap.get(l)
            if i is None or len(g)<2: continue
            sx[i]=max(np.std((g.ra.values-np.mean(g.ra.values))*np.cos(dec0))*3600/np.sqrt(len(g)),0.01)
            sy[i]=max(np.std(g.dec.values-np.mean(g.dec.values))*3600/np.sqrt(len(g)),0.01)
    return sx,sy

def match_field(S,G,roman_yr,dra=0.0,ddec=0.0):
    dec0=np.radians(np.median(S.dec.values))
    ra=S.ra.values+dra/3600.0/np.cos(dec0); dec=S.dec.values+ddec/3600.0
    haspm=np.isfinite(col(G,"pmra"))&np.isfinite(col(G,"pmdec"))
    refe=col(G,"ref_epoch"); refe=np.where(np.isfinite(refe),refe,2017.5)
    dt=roman_yr-refe
    gra=G.ra.values.copy(); gdec=G.dec.values.copy()
    gra[haspm]+=(col(G,"pmra")[haspm]*dt[haspm]/3.6e6)/np.cos(np.radians(G.dec.values[haspm]))
    gdec[haspm]+=col(G,"pmdec")[haspm]*dt[haspm]/3.6e6
    def nn(qra,qdec,cra,cdec):
        t=cKDTree(np.column_stack([cra*np.cos(dec0),cdec]))
        d,i=t.query(np.column_stack([qra*np.cos(dec0),qdec])); return d*3600.0,i
    d_prop,i_prop=nn(ra,dec,gra,gdec)
    d_cat,i_cat=nn(ra,dec,G.ra.values,G.dec.values)
    # reverse: nearest Roman (shifted frame) to each Gaia propagated pos
    t=cKDTree(np.column_stack([ra*np.cos(dec0),dec]))
    d_rev,i_rev=t.query(np.column_stack([gra*np.cos(dec0),gdec]))
    rx=np.cos(dec0)*(ra-G.ra.values[i_prop]*0)  # placeholder overwritten below
    # residual vector Roman - propagated Gaia (arcsec E,N), using unshifted Roman for real; for shifts uses shifted ra/dec
    dx=(ra-gra[i_prop])*np.cos(dec0)*3600.0; dy=(dec-gdec[i_prop])*3600.0
    pmra=col(G,"pmra"); pmdec=col(G,"pmdec"); pmrae=col(G,"pmra_error"); pmdece=col(G,"pmdec_error")
    plx=col(G,"parallax"); plxe=col(G,"parallax_error")
    with np.errstate(divide="ignore",invalid="ignore"):
        pmsnr=np.sqrt((pmra/pmrae)**2+(pmdec/pmdece)**2)
        plxsnr=np.where((plx>0)&(plxe>0),plx/plxe,np.nan)
    pmrae_i=pmrae[i_prop]; pmdece_i=pmdece[i_prop]
    out=pd.DataFrame({
        "d_prop":d_prop,"d_cat":d_cat,"i_prop":i_prop,"i_cat":i_cat,
        "g_id":G.source_id.values[i_prop],"g_id_cat":G.source_id.values[i_cat],
        "g_haspm":haspm[i_prop],"dx_arcsec":dx,"dy_arcsec":dy,
        "g_pmra":pmra[i_prop],"g_pmdec":pmdec[i_prop],
        "g_pmra_err":pmrae[i_prop],"g_pmdec_err":pmdece[i_prop],
        "g_pm_snr":pmsnr[i_prop],"g_pmra_pmdec_corr":col(G,"pmra_pmdec_corr")[i_prop] if "pmra_pmdec_corr" in G else np.nan,
        "g_plx":plx[i_prop],"g_plx_err":plxe[i_prop],"g_plx_snr":plxsnr[i_prop],
        "g_gmag":col(G,"phot_g_mean_mag")[i_prop],
        "g_bprp":col(G,"phot_bp_mean_mag")[i_prop]-col(G,"phot_rp_mean_mag")[i_prop],
        "g_ruwe":col(G,"ruwe")[i_prop] if "ruwe" in G else np.nan,
        "g_ra_err_mas":col(G,"ra_error")[i_prop],"g_dec_err_mas":col(G,"dec_error")[i_prop],
        "g_ref_epoch":refe[i_prop],"g_dt_yr":dt[i_prop],
        "rev_d_for_g":d_rev[i_prop]*3600.0,"rev_i_for_g":i_rev[i_prop],
        "g_ra_cat":G.ra.values[i_prop],"g_dec_cat":G.dec.values[i_prop],
    })
    return out

def nn_within(ra1,dec1,ra2,dec2,r):
    dec0=np.radians(np.median(dec1))
    t=cKDTree(np.column_stack([ra2*np.cos(dec0),dec2]))
    d,i=t.query(np.column_stack([ra1*np.cos(dec0),dec1]))
    return (d<=r/3600.0),d*3600.0

# pm lists + astrompm candidates (read-only)
pm={}
pm["1049"]=pd.read_csv("work/pm/cosmos/products/cosmos_candidates_final.csv")
for _c in ("ra_roman","ra"):
    if _c in pm["1049"]: ra_c=_c; break
dc="dec_roman" if "dec_roman" in pm["1049"] else "dec"
pm["1049"]=pm["1049"][[ra_c,dc]].rename(columns={ra_c:"ra",dc:"dec"})
_e=pd.read_csv("work/pm/edfs1062/products/edfs_candidates.csv",usecols=["ra_roman","dec_roman"])
pm["1062"]=_e.rename(columns={"ra_roman":"ra","dec_roman":"dec"})
try:
    _k=pd.read_csv("work/pm/kepler1087/products/kepler_candidates.csv")
    _kc=[c for c in _k.columns if c.lower() in ("ra","ra_roman","rra")]
    _kd=[c for c in _k.columns if c.lower() in ("dec","dec_roman","rdec")]
    pm["kepler"]=_k[[_kc[0],_kd[0]]].rename(columns={_kc[0]:"ra",_kd[0]:"dec"}) if _kc and _kd else None
    print("kepler list rows", 0 if pm["kepler"] is None else len(pm["kepler"]), flush=True)
except Exception as e:
    pm["kepler"]=None; print("kepler list read failed:",e,flush=True)
ast=pd.read_csv("work/muse_astrompm/candidates_pixel.csv")
ast_ids=set(ast.source_id.astype(str)); ast_ra=ast.ra_r.values; ast_dec=ast.dec_r.values
print("astrompm candidate ids:",len(ast_ids),flush=True)

stats=[]
for prog in ("1049","1062","1084"):
    S=pd.read_parquet(f"work/muse_gaiaorphans/sample_{prog}.parquet")
    G=pd.read_csv(f"work/muse_gaia4pm/gaia/gaia4_{prog}.csv")
    print(prog,"sample",len(S),"DR4 rows",len(G),flush=True)
    if prog=="1084":
        E=pd.read_csv("data/index/exposures_1084.csv",usecols=["mjd_mid"])
        roman_yr=float(mjd_to_yr(E.mjd_mid.median()))
    else:
        roman_yr=float(np.nanmedian(mjd_to_yr(S.mjd.values)))
    print(prog,"roman_yr",round(roman_yr,3),"ref_epoch med",float(np.nanmedian(col(G,'ref_epoch'))),flush=True)
    sx,sy=roman_sigma(prog,S)
    Q=match_field(S,G,roman_yr)
    primary=Q.d_prop.values<=1.0
    # catalogue tier for 2p handled: primary includes them only if nearest is itself at catalogue pos (d_prop uses catalogue for no-PM). fine.
    # frame offset + flux median from primary matches with PM
    fx=np.nanmedian(Q.dx_arcsec.values[primary]); fy=np.nanmedian(Q.dy_arcsec.values[primary])
    gflux=(Q.g_gmag.values-S.mag_f158.values)
    fmed=np.nanmedian(gflux[primary])
    print(prog,f"primary={int(primary.sum())} frame_offset=({fx:.3f},{fy:.3f})arcsec fluxmed(G-F158)={fmed:.3f}",flush=True)
    dxc=Q.dx_arcsec.values-fx; dyc=Q.dy_arcsec.values-fy
    sigx=np.sqrt(Q.g_ra_err_mas.values**2+(Q.g_pmra_err.values*Q.g_dt_yr.values)**2+(sx*1000)**2)  # mas
    sigy=np.sqrt(Q.g_dec_err_mas.values**2+(Q.g_pmdec_err.values*Q.g_dt_yr.values)**2+(sy*1000)**2)
    with np.errstate(divide="ignore",invalid="ignore"):
        resid_snr=np.sqrt((dxc*1000/sigx)**2+(dyc*1000/sigy)**2)
    resid=np.hypot(dxc,dyc)
    pmr=Q.g_pmra.values; pmd=Q.g_pmdec.values
    pmtot=np.hypot(pmr,pmd); pmsnr=Q.g_pm_snr.values
    fluxok=np.abs(gflux-fmed)<2.0
    sameid=Q.g_id.values==Q.g_id_cat.values
    bothnearest=(Q.rev_d_for_g.values>=Q.d_prop.values-1e-9)  # this Roman is nearest to that Gaia (rev_i is self)
    extended=(Q.d_prop.values>1.0)&(Q.d_prop.values<=5.0)
    long_anom=(extended&(pmsnr>=5)&(resid>1.0)&(resid_snr>5)&fluxok&sameid&bothnearest)
    highpm=(primary&(pmtot>100)&(pmsnr>=5))
    # dedupe flags
    pm_match=np.zeros(len(S),bool); kep_match=np.zeros(len(S),bool)
    if prog in pm:
        ok,d=nn_within(S.ra.values,S.dec.values,pm[prog].ra.values,pm[prog].dec.values,2.0); pm_match=ok
    if pm.get("kepler") is not None:
        ok,d=nn_within(S.ra.values,S.dec.values,pm["kepler"].ra.values,pm["kepler"].dec.values,2.0); kep_match=ok
    ok_ast,d_ast=nn_within(S.ra.values,S.dec.values,ast_ra,ast_dec,2.0)
    ast_id_match=np.array([str(x) in ast_ids for x in Q.g_id.values])
    known=(pm_match|kep_match|ok_ast|ast_id_match)
    highpm_new=highpm&(~known)
    long_new=long_anom&(~known)
    R=pd.DataFrame({"rid":S.rid.values,"prog":prog,"ra":S.ra.values,"dec":S.dec.values,
        "mag_f158":S.mag_f158.values,
        "d_prop":Q.d_prop.values,"d_cat":Q.d_cat.values,"primary":primary,"extended":extended,
        "g_id":Q.g_id.values,"g_pmra":pmr,"g_pmdec":pmd,"g_pmra_err":Q.g_pmra_err.values,"g_pmdec_err":Q.g_pmdec_err.values,
        "pm_tot":pmtot,"pm_snr":pmsnr,"g_plx":Q.g_plx.values,"g_plx_err":Q.g_plx_err.values,"g_plx_snr":Q.g_plx_snr.values,
        "g_gmag":Q.g_gmag.values,"g_bprp":Q.g_bprp.values,"g_ruwe":Q.g_ruwe.values,"g_ref_epoch":Q.g_ref_epoch.values,
        "resid_dx":dxc,"resid_dy":dyc,"resid_arcsec":resid,"resid_snr":resid_snr,
        "sigx_mas":sigx,"sigy_mas":sigy,"roman_sigx_arcsec":sx,"roman_sigy_arcsec":sy,
        "flux_dev":gflux-fmed,"same_id_both":sameid,"both_nearest":bothnearest,
        "pm_list_match":pm_match,"kepler_match":kep_match,"astrompm_match_2arcsec":ok_ast,"astrompm_id_match":ast_id_match,
        "known_pm_or_astrompm":known,"highpm":highpm,"highpm_new":highpm_new,
        "long_anomaly":long_anom,"long_anomaly_new":long_new,
        "frame_fx":fx,"frame_fy":fy,"flux_med_g_minus_f158":fmed,"roman_yr":roman_yr})
    for c in S.columns:
        if c not in R.columns and c not in ("ra","dec","rid","prog"):
            R[c]=S[c].values
    # prior gaiaorphan class
    R["gaiaorphan_prior"]=""
    f=f"work/muse_gaiaorphans/orphans_final_{prog}.csv"
    if os.path.exists(f):
        O=pd.read_csv(f)
        if "rid" in O:
            clc=[c for c in O.columns if "class" in c.lower() or c=="tri_class"]
            idc="lab" if (prog=="1084" and "lab" in O and "lab" in R) else "rid"
            key=O[idc].values; vals=O[clc[0]].astype(str).values if clc else np.array(["orphan"]*len(O))
            mp=dict(zip(key,vals)); R["gaiaorphan_prior"]=R[idc].map(mp).fillna("").astype(str) if idc in R else ""
    R.to_parquet(f"work/muse_gaia4pm/match_{prog}.parquet",index=False)
    print(prog,f"primary={int(primary.sum())} highpm={int(highpm.sum())} highpm_new={int(highpm_new.sum())} long_anom={int(long_anom.sum())} long_new={int(long_new.sum())}",flush=True)
    print(prog,"highPM>50:",int((primary&(pmtot>50)&(pmsnr>=5)).sum()),">200:",int((primary&(pmtot>200)&(pmsnr>=5)).sum()),
          "plxSNR>=3 among highpm_new:",int((highpm_new&(Q.g_plx_snr.values>=3)).sum()),flush=True)
    # shifted controls (real frame/flux medians reused)
    for name,dra,ddec in [("real",0,0),("E60",60,0),("W60",-60,0),("N60",0,60),("S60",0,-60)]:
        if name=="real":
            stats.append(dict(prog=prog,shift=name,n=len(S),primary=int(primary.sum()),
                highpm=int(highpm.sum()),highpm_new=int(highpm_new.sum()),
                long_anom=int(long_anom.sum()),long_new=int(long_new.sum()),
                highpm50=int((primary&(pmtot>50)&(pmsnr>=5)).sum()),highpm200=int((primary&(pmtot>200)&(pmsnr>=5)).sum())))
            continue
        Qs=match_field(S,G,roman_yr,dra,ddec)
        pr=Qs.d_prop.values<=1.0
        pt=np.hypot(Qs.g_pmra.values,Qs.g_pmdec.values); ps=Qs.g_pm_snr.values
        dxs=Qs.dx_arcsec.values-fx; dys=Qs.dy_arcsec.values-fy
        sxs=np.sqrt(Qs.g_ra_err_mas.values**2+(Qs.g_pmra_err.values*Qs.g_dt_yr.values)**2+(sx*1000)**2)
        sys_=np.sqrt(Qs.g_dec_err_mas.values**2+(Qs.g_pmdec_err.values*Qs.g_dt_yr.values)**2+(sy*1000)**2)
        rs=np.sqrt((dxs*1000/sxs)**2+(dys*1000/sys_)**2); rr=np.hypot(dxs,dys)
        gf=Qs.g_gmag.values-S.mag_f158.values
        la=((Qs.d_prop.values>1.0)&(Qs.d_prop.values<=5.0)&(ps>=5)&(rr>1.0)&(rs>5)&(np.abs(gf-fmed)<2.0)&(Qs.g_id.values==Qs.g_id_cat.values)&(Qs.rev_d_for_g.values>=Qs.d_prop.values-1e-9))
        stats.append(dict(prog=prog,shift=name,n=len(S),primary=int(pr.sum()),
            highpm=int((pr&(pt>100)&(ps>=5)).sum()),highpm_new=np.nan,long_anom=int(la.sum()),long_new=np.nan,
            highpm50=int((pr&(pt>50)&(ps>=5)).sum()),highpm200=int((pr&(pt>200)&(ps>=5)).sum())))
        print(prog,name,"primary",int(pr.sum()),"highpm",int((pr&(pt>100)&(ps>=5)).sum()),"long",int(la.sum()),flush=True)
ST=pd.DataFrame(stats); ST.to_csv("work/muse_gaia4pm/match_stats.csv",index=False)
print(ST.to_string(index=False))
