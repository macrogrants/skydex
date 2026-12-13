import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

def col(G,n):
    return G[n].values.astype(float) if n in G else np.full(len(G),np.nan)
def mjd_to_yr(m): return 2016.0+(np.asarray(m,float)-57388.5)/365.25

# ---- canary local re-verification from cached gaia4pm control (RULES §3) ----
C=pd.read_csv("work/muse_gaia4pm/gaia/control_Barnard_gaiadr4_gaia_source.csv")
pm=np.hypot(C.pmra.values,C.pmdec.values)
canary=dict(rows=len(C),max_pm_tot=float(np.nanmax(pm)),n_gt1000=int((pm>1000).sum()),
            barnard_plx=float(C.parallax.values[np.nanargmax(pm)]))
os.makedirs("work/muse_hvsdr4/tables",exist_ok=True)
pd.DataFrame([canary]).to_csv("work/muse_hvsdr4/tables/canary.csv",index=False)
print("CANARY",canary,flush=True)
assert canary["rows"]>0 and canary["max_pm_tot"]>1000, "canary FAIL: DR4 NOT CHECKED"
assert canary["n_gt1000"]>=1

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
    d_cat,_=nn(ra,dec,G.ra.values,G.dec.values)
    # reverse: nearest Roman (used frame) to each Gaia propagated pos -> both_ways for the forward pair
    t=cKDTree(np.column_stack([ra*np.cos(dec0),dec]))
    d_rev,i_rev=t.query(np.column_stack([gra*np.cos(dec0),gdec]))
    both=(i_rev[i_prop]==np.arange(len(S)))
    pmra=col(G,"pmra"); pmdec=col(G,"pmdec"); era=col(G,"pmra_error"); edec=col(G,"pmdec_error")
    plx=col(G,"parallax"); plxe=col(G,"parallax_error")
    with np.errstate(divide="ignore",invalid="ignore"):
        pmsnr=np.sqrt((pmra/era)**2+(pmdec/edec)**2)
        plxsnr=np.where((plxe>0)&np.isfinite(plx),plx/plxe,np.nan)
    O=pd.DataFrame({
        "d_prop":d_prop,"d_cat":d_cat,"both_nearest":both,
        "g_id":G.source_id.values[i_prop],
        "g_pmra":pmra[i_prop],"g_pmdec":pmdec[i_prop],"g_pmra_err":era[i_prop],"g_pmdec_err":edec[i_prop],
        "g_pm_snr":pmsnr[i_prop],"has_pm":haspm[i_prop],
        "g_plx":plx[i_prop],"g_plx_err":plxe[i_prop],"g_plx_snr":plxsnr[i_prop],
        "g_gmag":col(G,"phot_g_mean_mag")[i_prop],
        "g_bprp":col(G,"phot_bp_mean_mag")[i_prop]-col(G,"phot_rp_mean_mag")[i_prop],
        "g_ruwe":col(G,"ruwe")[i_prop] if "ruwe" in G else np.nan,
        "g_ref_epoch":refe[i_prop],
        "dx_arcsec":(ra-gra[i_prop])*np.cos(dec0)*3600.0,"dy_arcsec":(dec-gdec[i_prop])*3600.0})
    return O

def add_velocity(D):
    D=D.copy()
    D["pm_tot"]=np.hypot(D.g_pmra,D.g_pmdec)
    D["pm_snr"]=D.g_pm_snr
    D["plx_tier"]="C_unsupported"
    A=(D.g_plx>0)&np.isfinite(D.g_plx)&np.isfinite(D.g_plx_err)&(D.g_plx_err>0)&(D.g_plx_snr>=5)
    B=(D.g_plx>0)&np.isfinite(D.g_plx_snr)&(D.g_plx_snr>=3)&(D.g_plx_snr<5)
    D.loc[A,"plx_tier"]="A_supported"; D.loc[B,"plx_tier"]="B_weak"
    D["dist_pc"]=np.where(D.g_plx>0,1000.0/D.g_plx,np.nan)
    mu=D.pm_tot/1000.0
    D["vtan"]=4.74047*mu*D.dist_pc
    with np.errstate(divide="ignore",invalid="ignore"):
        sig_mu=np.where(D.pm_tot>0,np.sqrt((D.g_pmra*D.g_pmra_err)**2+(D.g_pmdec*D.g_pmdec_err)**2)/np.maximum(D.pm_tot,1e-30),np.nan)
        frac=np.sqrt((sig_mu/np.maximum(D.pm_tot,1e-30))**2+np.where(D.g_plx>0,(D.g_plx_err/D.g_plx)**2,np.nan))
    D["sigma_mu_masyr"]=sig_mu; D["vtan_err"]=D.vtan*frac
    D["d_needed250"]=250.0/(4.74047*np.maximum(mu,1e-30)); D["d_needed400"]=400.0/(4.74047*np.maximum(mu,1e-30))
    D.loc[(~np.isfinite(D.pm_tot))|(D.pm_tot<=0),"d_needed250"]=np.nan
    D.loc[(~np.isfinite(D.pm_tot))|(D.pm_tot<=0),"d_needed400"]=np.nan
    return D

def tail_counts(D,primary,label):
    out=[]
    P=D[primary]
    for tier in ("ALL","A_supported","B_weak","C_unsupported"):
        Q=P if tier=="ALL" else P[P.plx_tier==tier]
        row=dict(label=label,tier=tier,n_primary=len(Q),
                 pm_gt100=int(((Q.pm_tot>100)&(Q.pm_snr>=5)).sum()) if len(Q) else 0,
                 pm_gt50=int(((Q.pm_tot>50)&(Q.pm_snr>=5)).sum()) if len(Q) else 0,
                 pm_gt200=int(((Q.pm_tot>200)&(Q.pm_snr>=5)).sum()) if len(Q) else 0)
        if tier in ("A_supported","B_weak"):
            ok=np.isfinite(Q.vtan.values)
            row["vtan_ge200"]=int(np.nansum(Q.vtan.values>=200)) if ok.any() else 0
            row["vtan_ge250"]=int(np.nansum(Q.vtan.values>=250)) if ok.any() else 0
            row["vtan_ge400"]=int(np.nansum(Q.vtan.values>=400)) if ok.any() else 0
            row["vtan_max"]=float(np.nanmax(Q.vtan.values)) if ok.any() else np.nan
        else:
            row["vtan_ge200"]=np.nan; row["vtan_ge250"]=np.nan; row["vtan_ge400"]=np.nan; row["vtan_max"]=np.nan
        out.append(row)
    return out

allcounts=[]; frames=[]
for prog in ("1049","1062","1084"):
    S=pd.read_parquet(f"work/muse_gaiaorphans/sample_{prog}.parquet")
    G=pd.read_csv(f"work/muse_gaia4pm/gaia/gaia4_{prog}.csv")
    if prog=="1084":
        E=pd.read_csv("data/index/exposures_1084.csv",usecols=["mjd_mid"]); roman_yr=float(mjd_to_yr(E.mjd_mid.median()))
    else:
        roman_yr=float(np.nanmedian(mjd_to_yr(S.mjd.values)))
    assert 2026.5<roman_yr<2027.1, (prog,roman_yr)  # A3 trap guard
    print(prog,"n",len(S),"DR4",len(G),"roman_yr",round(roman_yr,3),flush=True)
    Q=match_field(S,G,roman_yr)
    primary=(Q.d_prop.values<=1.0)&Q.both_nearest.values&Q.has_pm.values
    catonly=(Q.d_prop.values<=1.0)&Q.both_nearest.values&(~Q.has_pm.values)
    fx=float(np.median(Q.dx_arcsec.values[primary])); fy=float(np.median(Q.dy_arcsec.values[primary]))
    R=pd.DataFrame({"prog":prog,"rid":S.rid.values,"ra":S.ra.values,"dec":S.dec.values,
                    "mag_f158":S.mag_f158.values,"nexp":S.nexp.values,"nep":S.nep.values,
                    "sharp":S.sharp.values,"ext":S.ext.values,
                    "nn":(S.nn.values if "nn" in S else np.full(len(S),np.nan))})
    for c in ["nvis","lab"]:
        if c in S: R[c]=S[c].values
    R=pd.concat([R,Q],axis=1)
    R["primary_pm"]=primary; R["catalogue_only"]=catonly; R["roman_yr"]=roman_yr
    R["frame_fx"]=fx; R["frame_fy"]=fy
    R["resid_arcsec"]=np.hypot(R.dx_arcsec-fx,R.dy_arcsec-fy)
    R=add_velocity(R)
    # velocity quoted only in A/B; tier C vtan blanked (d_needed retained)
    R.loc[R.plx_tier=="C_unsupported","vtan"]=np.nan; R.loc[R.plx_tier=="C_unsupported","vtan_err"]=np.nan
    frames.append(R)
    for r in tail_counts(R,R.primary_pm.values,f"{prog}_real"):
        r["prog"]=prog; allcounts.append(r)
    print(prog,f"primary_pm={int(primary.sum())} catonly={int(catonly.sum())} frame=({fx:.3f},{fy:.3f})",flush=True)
    # shifted controls
    for name,dra,ddec in [("E60",60,0),("W60",-60,0),("N60",0,60),("S60",0,-60)]:
        Qs=match_field(S,G,roman_yr,dra,ddec)
        pr=(Qs.d_prop.values<=1.0)&Qs.both_nearest.values&Qs.has_pm.values
        Rs=pd.concat([R[["prog","rid","ra","dec"]].reset_index(drop=True),Qs.reset_index(drop=True)],axis=1)
        Rs=add_velocity(Rs)
        for r in tail_counts(Rs,pr,f"{prog}_{name}"):
            r["prog"]=prog; allcounts.append(r)
        print(prog,name,"primary_pm",int(pr.sum()),flush=True)
    # PM scrambles among Tier A primary (seed frozen)
    TA=R[primary&(R.plx_tier.values=="A_supported")].copy()
    rng=np.random.default_rng(20261213)
    if len(TA)>10:
        pmv=TA[["g_pmra","g_pmdec","g_pmra_err","g_pmdec_err"]].values
        dist=TA.dist_pc.values
        for trial in range(200):
            idx=rng.permutation(len(TA))
            mu=np.hypot(pmv[idx,0],pmv[idx,1])/1000.0
            v=4.74047*mu*dist
            allcounts.append(dict(prog=prog,label=f"{prog}_scramble{trial}",tier="A_supported_scramble_counts",
                n_primary=len(TA),pm_gt100=np.nan,pm_gt50=np.nan,pm_gt200=np.nan,
                vtan_ge200=int((v>=200).sum()),vtan_ge250=int((v>=250).sum()),vtan_ge400=int((v>=400).sum()),
                vtan_max=float(np.max(v))))
    print(prog,"TierA n",len(TA),"real ge250",int((TA.vtan>=250).sum()),"ge400",int((TA.vtan>=400).sum()),flush=True)

M=pd.concat(frames,ignore_index=True)
M.to_parquet("work/muse_hvsdr4/tables/match_all.parquet",index=False)
TC=pd.DataFrame(allcounts)
TC.to_csv("work/muse_hvsdr4/tables/tail_counts.csv",index=False)
real=TC[~TC.label.str.contains("scramble")]
print(real.to_string(index=False))
sc=TC[TC.label.str.contains("scramble")]
if len(sc):
    print(sc.groupby("prog")[["vtan_ge200","vtan_ge250","vtan_ge400","vtan_max"]].agg(["mean","std","max"]).to_string())
