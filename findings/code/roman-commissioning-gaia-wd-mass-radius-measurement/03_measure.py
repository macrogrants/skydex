import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
# muse_wdmass step 03: Teff/R/M measurement + MC + controls. Frozen RULES sec.2-6 (A1 flux-error conversion).
import json, numpy as np, pandas as pd
OUT="work/muse_wdmass/results"; RNG=np.random.default_rng(20261213)
h=6.62607015e-27; c=2.99792458e10; kb=1.380649e-16; RSUN=6.957e10; PC=3.0856775814913673e18
LAM={"BP":532.,"RP":797.,"G":673.,"F062":620.,"F106":1060.,"F158":1580.}  # nm, RULES sec.4a
def Bnu(T,lam_nm):
    lam=lam_nm*1e-7; nu=c/lam; x=h*nu/(kb*np.asarray(T,float))
    return (2*h*nu**3/c**2)/np.expm1(np.clip(x,None,700))
def colour_grid(l1,l2):
    T=np.exp(np.linspace(np.log(2500.),np.log(40000.),1200))
    col=-2.5*np.log10(Bnu(T,LAM[l1])/Bnu(T,LAM[l2]))  # decreases with T
    return T,col[::-1],col  # xp increasing = reversed T? build interp helper below
_GRIDS={}
def teff_from_colour(col,l1,l2):
    if (l1,l2) not in _GRIDS:
        T=np.exp(np.linspace(np.log(2500.),np.log(40000.),1200))
        cc=-2.5*np.log10(Bnu(T,LAM[l1])/Bnu(T,LAM[l2]))
        _GRIDS[(l1,l2)]=(cc,T)  # cc decreasing
    cc,T=_GRIDS[(l1,l2)]
    return np.exp(np.interp(np.asarray(col,float),cc[::-1],np.log(T[::-1])))
MGRID=np.linspace(0.05,1.43,3000); MCH=1.44
RTH=0.0112*np.sqrt((MCH/MGRID)**(2/3)-(MGRID/MCH)**(2/3))
def mass_from_R(R):
    return np.exp(np.interp(np.log(np.asarray(R,float)),np.log(RTH)[::-1],np.log(MGRID[::-1])))
def radius_from(mag,T,lam_nm,d_pc):
    fnu=3631.*10**(-0.4*np.asarray(mag,float))*1e-23
    return (np.asarray(d_pc,float)*PC)*np.sqrt(fnu/(np.pi*Bnu(T,lam_nm)))/RSUN
df=pd.read_parquet(f"{OUT}/sample_deduped.parquet")
err=pd.read_csv(f"{OUT}/gaia_phot_errors.csv")
df=df.merge(err[["prog","ra","dec","gaia_source_id_exact","err_G","err_BP","err_RP","matched"]],on=["prog","ra","dec"],how="left")
assert df.matched.all()
for _col,fb in [("err_G",0.01),("err_BP",0.025),("err_RP",0.025)]:
    df[_col]=np.where(np.isfinite(df[_col])&(df[_col]>0),df[_col],fb)
df["d_pc"]=1000./df.gaia_plx
df["MG_recomp"]=df.gaia_G+5*np.log10(df.gaia_plx/1000.)+5
df["MG_diff"]=df.MG_recomp-df.gaia_MG
df["MF158"]=df.m_f158+5*np.log10(df.gaia_plx/1000.)+5
df["sig_m158"]=1.0857/df.sn_f158
df["colour_G_F158"]=df.gaia_G-df.m_f158
# nominal
Tbp=teff_from_colour(df.gaia_bp_rp.values,"BP","RP"); Tgf=teff_from_colour(df.colour_G_F158.values,"G","F158")
df["Teff_BPRP_nom"]=Tbp; df["Teff_GF158_nom"]=Tgf
df["R_F158_nom"]=radius_from(df.m_f158.values,Tbp,1580.,df.d_pc.values)
df["R_G_nom"]=radius_from(df.gaia_G.values,Tbp,673.,df.d_pc.values)
df["R_alt_nom"]=radius_from(df.m_f158.values,Tgf,1580.,df.d_pc.values)
df["M_impl_nom"]=mass_from_R(df["R_F158_nom"].values)
# Monte Carlo 2000 draws/object (RULES sec.5)
ND=2000; recs=[]
for i,r in df.iterrows():
    plx=r.gaia_plx+r.gaia_plxerr*RNG.standard_normal(ND)
    plx=plx[plx>0]
    n=len(plx)
    m158=r.m_f158+r.sig_m158*RNG.standard_normal(n); G=r.gaia_G+r.err_G*RNG.standard_normal(n)
    BP=r.gaia_bp_rp+r.err_BP*RNG.standard_normal(n)  # placeholder overwritten below (BP-RP draws)
    # proper BP-RP draws: need separate BP/RP mags; use TAP mags merged? err on colour = sqrt(errBP^2+errRP^2) about stored colour
    bprp=r.gaia_bp_rp+np.sqrt(r.err_BP**2+r.err_RP**2)*RNG.standard_normal(n)
    d=1000./plx
    Tb=teff_from_colour(bprp,"BP","RP"); Tg=teff_from_colour(G-m158,"G","F158")
    RF=radius_from(m158,Tb,1580.,d); RG=radius_from(G,Tb,673.,d)
    Mi=mass_from_R(RF)
    def med(a): return float(np.median(a))
    def sig(a): return float((np.percentile(a,84)-np.percentile(a,16))/2)
    lr=np.log10(RF/RG); lt=np.log10(Tg/Tb); lm=np.log10(Mi)
    recs.append(dict(idx=i,Teff_BPRP=med(Tb),Teff_BPRP_sig=sig(Tb),Teff_GF158=med(Tg),Teff_GF158_sig=sig(Tg),
        R_F158=med(RF),R_F158_sig=sig(RF),R_G=med(RG),R_G_sig=sig(RG),R_alt=med(radius_from(m158,Tg,1580.,d)),
        M_impl=med(Mi),M_impl_sig=sig(Mi),logR_ratio=med(lr),logR_ratio_sig=sig(lr),
        logT_ratio=med(lt),logT_ratio_sig=sig(lt),logM_sig=sig(lm),MF158_mc=med(m158+5*np.log10(plx/1000.)+5)))
mc=pd.DataFrame(recs).set_index("idx")
df=df.join(mc)
# outlier rules sec.5 (frozen)
def s(x): return float(x)
df["z_logR"]=(df.logR_ratio/df.logR_ratio_sig).abs(); df["z_logT"]=(df.logT_ratio/df.logT_ratio_sig).abs()
edge_dist=np.where(df.M_impl<0.20,np.log10(df.M_impl/0.20),np.where(df.M_impl>1.30,np.log10(df.M_impl/1.30),0.0))
df["mass_edge_z"]=(edge_dist/df.logM_sig).abs()
df["outlier_i"]=(df.z_logR>3.5)&(df.logR_ratio.abs()>0.15)
df["outlier_ii"]=(df.z_logT>3.5)&(df.logT_ratio.abs()>0.10)
df["outlier_iii"]=(edge_dist!=0)&(df.mass_edge_z>3.5)
df["outlier"]=df.outlier_i|df.outlier_ii|df.outlier_iii
df["watch"]=((df.z_logR>3)|(df.z_logT>3)|(df.mass_edge_z>3))&~df.outlier
df["primary_T1T2"]=df.plx_tier.isin(["T1","T2"])
cols=["prog","role","ra","dec","tier","plx_tier","primary_T1T2","gaia_source_id_exact","gaia_sep","gaia_plx","gaia_plxerr","plx_snr","d_pc",
 "gaia_G","err_G","err_BP","err_RP","gaia_MG","MG_recomp","MG_diff","m_f158","sn_f158","sig_m158","MF158","gaia_bp_rp","colour_G_F158","roman_colour","roman_colour_name",
 "Teff_BPRP","Teff_BPRP_sig","Teff_GF158","Teff_GF158_sig","R_F158","R_F158_sig","R_G","R_G_sig","R_alt","M_impl","M_impl_sig",
 "Teff_BPRP_nom","R_F158_nom","R_G_nom","M_impl_nom","logR_ratio","logR_ratio_sig","z_logR","logT_ratio","logT_ratio_sig","z_logT","logM_sig","mass_edge_z",
 "outlier_i","outlier_ii","outlier_iii","outlier","watch","nn_parent_arcsec","wdseq_pixel_status","wdseq_pixel_growth","wdseq_latent_frac"]
t=df[cols].copy(); t.to_csv(f"{OUT}/per_object_table.csv",index=False); t.to_parquet(f"{OUT}/per_object_table.parquet",index=False)
print(t[["prog","plx_tier","ra","dec","d_pc","MF158","Teff_BPRP","R_F158","R_G","M_impl","z_logR","z_logT","outlier","watch"]].to_string())
print("Rth range M[0.2,1.3]:",RTH[-1] if False else (0.0112*np.sqrt((1.44/1.3)**(2/3)-(1.3/1.44)**(2/3)),0.0112*np.sqrt((1.44/0.2)**(2/3)-(0.2/1.44)**(2/3))))
print("MG diff max abs",t.MG_diff.abs().max())
# scrambled-parallax control (RULES sec.6.2): shuffle plx among primary objects, nominal recompute
rng2=np.random.default_rng(20261214); ctrl={}
for label,sub in [("headline_primary",df[(df.role=="headline")&df.primary_T1T2]),("all_primary",df[df.primary_T1T2]),("headline_alltxn",df[df.role=="headline"])]:
    plx=sub.gaia_plx.values.copy(); logs=[]; ms=[]
    for _ in range(200):
        rng2.shuffle(plx); d=1000./plx
        R=radius_from(sub.m_f158.values,sub.Teff_BPRP_nom.values,1580.,d); logs.append(np.std(np.log10(R))); ms.append(np.std(mass_from_R(R)))
    ctrl[label]=dict(n=len(sub),real_std_logR=float(np.std(np.log10(sub.R_F158_nom.values))),scramble_std_logR_mean=float(np.mean(logs)),scramble_std_logR_sd=float(np.std(logs)),
                     real_std_M=float(np.std(sub.M_impl_nom.values)),scramble_std_M_mean=float(np.mean(ms)))
print(ctrl)
json.dump(ctrl,open(f"{OUT}/scramble_control.json","w"),indent=1)
# duplicate-row control (sec.6.3)
dup=pd.read_csv(f"{OUT}/duplicate_rows_dropped.csv")
if len(dup):
    print("DUPLICATE ROWS:"); print(dup.to_string())
print("DONE03")
