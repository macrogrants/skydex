import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# muse_cephvar18 measurement: observed epoch-B-minus-A F146 delta vs OGLE-ephemeris
# predicted delta for KNOWN Cepheids matched in the program-1018 footprint.
# Rules frozen in work/muse_cephvar18/RULES.md BEFORE this script was run.
# Read-only inputs: muse_lmcmira epochs_all.parquet, OGLE4 catalogues in
# work/lmcvar/ext/ogle4/, VMC cep tsv, data/index/exposures_1018.csv.
import numpy as np, pandas as pd, json
from scipy.spatial import cKDTree
from scipy.stats import pearsonr, spearmanr
ROOT="the project root"; W=f"{ROOT}/work/muse_cephvar18"; os.makedirs(W,exist_ok=True)
rng=np.random.default_rng(12345)
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def sex2dec(hms,dms):
    h,m,s=[float(v) for v in hms.split(":")]; ra=15*(h+m/60+s/3600)
    sign=-1 if dms.strip().startswith("-") else 1
    d,mm,ss=[float(v) for v in dms.replace("-","+").split(":")]; dec=sign*(d+mm/60+ss/3600)
    return ra,dec
EXT=f"{ROOT}/work/lmcvar/ext/ogle4"
def load_ogle(pairs, ident_path):
    ident={}
    for line in open(ident_path):
        t=line.split()
        if len(t)>=5 and ":" in t[2] and ":" in t[3]:
            try: ident[t[0]]=(t[1],)+sex2dec(t[2],t[3])
            except Exception: pass
    rows=[]
    for fp,mode in pairs:
        for line in open(fp):
            t=line.split()
            if len(t)<11 or t[0] not in ident: continue
            try:
                Imag=float(t[1]); P=float(t[3]); Perr=float(t[4]); Tmax=float(t[5]); AI=float(t[6])
            except Exception: continue
            def _f(x):
                try: return float(x)
                except Exception: return np.nan
            R21=_f(t[7]) if len(t)>7 else np.nan; phi21=_f(t[8]) if len(t)>8 else np.nan
            R31=_f(t[9]) if len(t)>9 else np.nan; phi31=_f(t[10]) if len(t)>10 else np.nan
            md,ra,dec=ident[t[0]]
            rows.append(dict(name=t[0],mode_file=mode,ra=ra,dec=dec,Imag=Imag,P=P,Perr=Perr,Tmax=Tmax,AI=AI,R21=R21,phi21=phi21,R31=R31,phi31=phi31))
    return pd.DataFrame(rows)
groups={
 "CEP_F": load_ogle([(f"{EXT}/cep_cepF.dat","F")], f"{EXT}/cep_ident.dat"),
 "CEP_1O": load_ogle([(f"{EXT}/cep_cep1O.dat","1O")], f"{EXT}/cep_ident.dat"),
 "T2CEP": load_ogle([(f"{EXT}/t2cep_t2cep.dat","T2")], f"{EXT}/t2cep_ident.dat"),
 "ACEP_F": load_ogle([(f"{EXT}/acep_acepF.dat","AF")], f"{EXT}/acep_ident.dat"),
 "ACEP_1O": load_ogle([(f"{EXT}/acep_acep1O.dat","A1O")], f"{EXT}/acep_ident.dat"),
 "RRab": load_ogle([(f"{EXT}/rrlyr_RRab.dat","RRab")], f"{EXT}/rrlyr_ident.dat"),
 "RRc": load_ogle([(f"{EXT}/rrlyr_RRc.dat","RRc")], f"{EXT}/rrlyr_ident.dat"),
}
groups["CEP_all"]=pd.concat([groups["CEP_F"],groups["CEP_1O"]],ignore_index=True)
groups["ACEP_all"]=pd.concat([groups["ACEP_F"],groups["ACEP_1O"]],ignore_index=True)
groups["CEPALL_PLUS"]=pd.concat([groups["CEP_all"],groups["T2CEP"],groups["ACEP_all"]],ignore_index=True)
groups["RRall"]=pd.concat([groups["RRab"],groups["RRc"]],ignore_index=True)

# epochs product + exposure times
cols=["det","sid","ra","dec","magE1","magE2","magE1ap","magE2ap","n1","n2","sat1","sat2","mean1018","c106_158","c129_158","nn","sharp"]
df=pd.read_parquet(f"{ROOT}/work/muse_lmcmira/epochs_all.parquet",columns=cols)
exp=pd.read_csv(f"{ROOT}/data/index/exposures_1018.csv")
tA_all=exp.loc[exp.mjd_mid.values<61368,"mjd_mid"].values
tB_all=exp.loc[exp.mjd_mid.values>=61368,"mjd_mid"].values
p(f"exposure mjd_mid lists: A n={len(tA_all)} span {tA_all.min():.5f}-{tA_all.max():.5f} med {np.median(tA_all):.5f}; B n={len(tB_all)} span {tB_all.min():.5f}-{tB_all.max():.5f} med {np.median(tB_all):.5f}")
TME_A=float(np.median(tA_all)); TME_B=float(np.median(tB_all)); DT=TME_B-TME_A
p(f"median MJD A={TME_A:.5f} B={TME_B:.5f} dt={DT:.5f}")

common_valid=(df.n1.values>=150)&(df.n2.values>=450)
bothunsat=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
finite=np.isfinite(df.magE1.values)&np.isfinite(df.magE2.values)
# field offset correction (field stars only): median D21 per mean1018 bin
edges=np.array([13,16,17,18,18.5,20,22,24.0])
D21f=df.magE2.values-df.magE1.values; D21apf=df.magE2ap.values-df.magE1ap.values
fieldmask=common_valid&bothunsat&np.isfinite(D21f)
binidx=np.clip(np.digitize(df.mean1018.values,edges)-1,0,len(edges)-2)
off=np.full(len(edges)-1,np.nan); offap=np.full(len(edges)-1,np.nan); fmad=np.full(len(edges)-1,np.nan); fn=np.zeros(len(edges)-1,int)
glob=np.nanmedian(D21f[fieldmask]); globap=np.nanmedian(D21apf[fieldmask&np.isfinite(D21apf)])
for b in range(len(edges)-1):
    m=fieldmask&(binidx==b)
    fn[b]=int(m.sum())
    if m.sum()>=50:
        off[b]=np.median(D21f[m]); fmad[b]=1.4826*np.median(np.abs(D21f[m]-off[b]))
        ma=m&np.isfinite(D21apf); offap[b]=np.median(D21apf[ma]) if ma.sum()>=50 else globap
    else:
        off[b]=glob; offap[b]=globap
    p(f"FIELD bin {edges[b]}-{edges[b+1]}: n={fn[b]} medD21={off[b]:+.4f} MADsig={fmad[b]:.4f} medD21ap={offap[b]:+.4f}")
pd.DataFrame(dict(bin_lo=edges[:-1],bin_hi=edges[1:],n=fn,medD21=off,madsig=fmad,medD21ap=offap)).to_csv(f"{W}/field_noise.csv",index=False)

def sin_mag(t_jd,P,Tmax_JD,AI,Imean):
    phi=((t_jd[:,None]-Tmax_JD[None,:])/P[None,:])%1.0 if np.ndim(t_jd)>0 else (((t_jd-Tmax_JD)/P)%1.0)
    return Imean[None,:]-(AI[None,:]/2.0)*np.cos(2*np.pi*phi)
def predict(g):
    Tm=g.Tmax.values+2450000.0; P=g.P.values; AI=g.AI.values; Im=g.Imag.values
    def medmag(times_mjd):
        m=sin_mag(np.asarray(times_mjd,float)+2400000.5,P,Tm,AI,Im)  # T x N
        flux=10**(-0.4*m)
        return -2.5*np.log10(np.median(flux,axis=0))
    pred_exp=medmag(tB_all)-medmag(tA_all)
    def at(t):
        phi=(((t+2400000.5)-Tm)/P)%1.0
        return Im-(AI/2.0)*np.cos(2*np.pi*phi)
    pred_med=at(TME_B)-at(TME_A)
    dphi=(DT/P)%1.0
    return pred_exp,pred_med,dphi,np.abs(np.sin(np.pi*dphi))

tree=cKDTree(unit(df.ra.values,df.dec.values)); rad=2*np.sin(np.radians(1.0/3600)/2)
cosd=np.cos(np.radians(-69.5))
def match_group(g):
    d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad); ok=np.isfinite(d)
    dra=dde=0.0
    if ok.sum()>10:
        mm=df.m_f158.values[j[ok]]<19 if "m_f158" in df else np.zeros(int(ok.sum()),bool)
        # m_f158 not loaded; use mean1018<19 as bright proxy (method deviation disclosed)
        mm=df.mean1018.values[j[ok]]<19
        if mm.sum()>=10:
            jj=j[ok][mm]; dra=float(np.median((g.ra.values[ok][mm]-df.ra.values[jj])*cosd)); dde=float(np.median(g.dec.values[ok][mm]-df.dec.values[jj]))
    d2,j2=tree.query(unit(g.ra.values-dra/cosd,g.dec.values-dde),distance_upper_bound=rad); ok2=np.isfinite(d2)
    idx=np.where(ok2)[0]; jj=j2[idx]
    sep=np.degrees(2*np.arcsin(np.clip(d2[idx]/2,0,1)))*3600
    # dedup: same Roman row matched by >1 catalogue star -> keep nearest
    keep=np.ones(len(idx),bool)
    seen={}
    order=np.argsort(sep)
    for oi in order:
        r=int(jj[oi])
        if r in seen: keep[oi]=False
        else: seen[r]=oi
    return idx[keep],jj[keep],sep[keep],dra,dde,int((~keep).sum())

def build_rows(lab,g):
    idx,jj,sep,dra,dde,ndup=match_group(g)
    gg=g.iloc[idx].reset_index(drop=True)
    pe,pm,dphi,sfac=predict(gg)
    cv=common_valid[jj]; bu=bothunsat[jj]; fin=finite[jj]
    tier=np.where(cv&bu&fin,"HEADLINE",np.where(cv&fin,"SAT","PARTIAL"))
    D21=df.magE2.values[jj]-df.magE1.values[jj]
    D21ap=df.magE2ap.values[jj]-df.magE1ap.values[jj]
    b=binidx[jj]
    out=pd.DataFrame(dict(
        group=lab,name=gg.name.values,mode=gg.mode_file.values,ra_ogle=gg.ra.values,dec_ogle=gg.dec.values,
        ra=df.ra.values[jj],dec=df.dec.values[jj],det=df.det.values[jj],sid=df.sid.values[jj],sep_as=sep,
        P=gg.P.values,AI=gg.AI.values,Imag=gg.Imag.values,Tmax=gg.Tmax.values,R21=gg.R21.values,
        pred_exp=pe,pred_med=pm,dphi=dphi,sfac=sfac,
        magE1=df.magE1.values[jj],magE2=df.magE2.values[jj],D21=D21,dD21=D21-off[b],
        D21ap=D21ap,dD21ap=D21ap-offap[b],mean1018=df.mean1018.values[jj],
        sat1=df.sat1.values[jj],sat2=df.sat2.values[jj],n1=df.n1.values[jj],n2=df.n2.values[jj],
        c106_158=df.c106_158.values[jj],c129_158=df.c129_158.values[jj],nn=df.nn.values[jj],sharp=df.sharp.values[jj],tier=tier))
    p(f"{lab}: ext={len(g)} matched={len(out)} (dup dropped {ndup}) offset=({dra*3600:.3f},{dde*3600:.3f})as tiers HEADLINE={int((tier=='HEADLINE').sum())} SAT={int((tier=='SAT').sum())} PARTIAL={int((tier=='PARTIAL').sum())}")
    return out

allrows=[]
for lab in ["CEP_F","CEP_1O","CEP_all","T2CEP","ACEP_all","CEPALL_PLUS"]:
    r=build_rows(lab,groups[lab]); r.to_csv(f"{W}/matched_{lab}.csv",index=False); allrows.append(r)
rr=build_rows("RRall",groups["RRall"]); rr.to_csv(f"{W}/matched_RRall.csv",index=False)

def slope_origin(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); m=np.isfinite(x)&np.isfinite(y)
    if m.sum()<3 or np.sum(x[m]**2)==0: return np.nan
    return float(np.sum(x[m]*y[m])/np.sum(x[m]**2))
def stats_block(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); m=np.isfinite(x)&np.isfinite(y)
    x,y=x[m],y[m]; n=len(x)
    if n<3: return dict(n=n)
    k=slope_origin(x,y)
    A=np.polyfit(x,y,1) if n>=3 else [np.nan,np.nan]
    r,_=pearsonr(x,y); rho,_=spearmanr(x,y)
    resid=y-k*x
    sel=np.abs(x)>0.10
    sign=float(np.mean(np.sign(y[sel])==np.sign(x[sel]))) if sel.sum()>=3 else np.nan
    bse=np.nan
    if n>=10:
        ks=[]
        for _i in range(2000):
            ii=rng.integers(0,n,n); ks.append(slope_origin(x[ii],y[ii]))
        bse=float(np.nanstd(ks))
    return dict(n=n,k_origin=k,k_bootse=bse,ols_slope=float(A[0]),ols_intercept=float(A[1]),
                pearson_r=float(r),spearman_rho=float(rho),rms_resid=float(np.sqrt(np.mean(resid**2))),
                rms_obs=float(np.sqrt(np.mean(y**2))),rms_pred=float(np.sqrt(np.mean(x**2))),
                sign_agree_abspred_gt0p10=sign,n_sign=int(sel.sum()))

union=allrows[-1]
statrows=[]; permrows=[]
for src,lab in [(union,"CEPALL_PLUS"),(rr,"RRall")]:
    for tier in ["HEADLINE","SAT"]:
        s=src[src.tier.values==tier]
        for predname in ["pred_exp","pred_med"]:
            st=stats_block(s[predname].values,s.dD21.values)
            st.update(sample=lab,tier=tier,pred=predname,obs="dD21_psf"); statrows.append(st)
            p(f"{lab} {tier} {predname} vs dD21: {st}")
        st=stats_block(s.pred_exp.values,s.dD21ap.values); st.update(sample=lab,tier=tier,pred="pred_exp",obs="dD21ap"); statrows.append(st)
        p(f"{lab} {tier} pred_exp vs dD21ap: {st}")
        # permutation control (frozen C1) on pred_exp/psf
        if len(s)>=10:
            prng=np.random.default_rng(999); ks=[]; rs=[]
            x=s.pred_exp.values; y=s.dD21.values
            for _i in range(1000):
                xp=prng.permutation(x)
                ks.append(slope_origin(xp,y))
                rs.append(pearsonr(xp,y)[0])
            realk=slope_origin(x,y); realr=pearsonr(x,y)[0]
            ks=np.array(ks); rs=np.array(rs)
            permrows.append(dict(sample=lab,tier=tier,n=len(s),real_k=realk,perm_k_med=float(np.median(ks)),
                perm_k_q05=float(np.quantile(ks,0.05)),perm_k_q95=float(np.quantile(ks,0.95)),
                real_r=float(realr),perm_r_med=float(np.median(rs)),perm_r_q95=float(np.quantile(rs,0.95)),
                k_percentile=float(np.mean(ks<=realk)*100),r_percentile=float(np.mean(rs<=realr)*100)))
            p(f"PERM {lab} {tier}: real_k={realk:.3f} perm_med={np.median(ks):.3f} q05/q95=({np.quantile(ks,0.05):.3f},{np.quantile(ks,0.95):.3f}) k_pct={np.mean(ks<=realk)*100:.1f} real_r={realr:.3f} perm_r_q95={np.quantile(rs,0.95):.3f}")
pd.DataFrame(statrows).to_csv(f"{W}/tier_stats.csv",index=False)
pd.DataFrame(permrows).to_csv(f"{W}/perm_control.csv",index=False)

# binned tables (frozen bins)
binrows=[]
for src,lab in [(union,"CEPALL_PLUS"),(rr,"RRall")]:
    for tier in ["HEADLINE","SAT"]:
        s=src[src.tier.values==tier]
        for lo,hi in [(0,0.05),(0.05,0.15),(0.15,0.30),(0.30,0.50),(0.50,np.inf)]:
            m=(np.abs(s.pred_exp.values)>=lo)&(np.abs(s.pred_exp.values)<hi)
            if m.sum():
                binrows.append(dict(sample=lab,tier=tier,kind="abs_pred_exp",bin=f"{lo}-{hi}",n=int(m.sum()),
                    med_abs_dD21=float(np.median(np.abs(s.dD21.values[m]))),rms_dD21=float(np.sqrt(np.mean(s.dD21.values[m]**2))),
                    med_abs_pred=float(np.median(np.abs(s.pred_exp.values[m])))))
        for lo,hi in [(0,1),(1,3),(3,10),(10,np.inf)]:
            m=(s.P.values>=lo)&(s.P.values<hi)
            if m.sum():
                binrows.append(dict(sample=lab,tier=tier,kind="period",bin=f"{lo}-{hi}",n=int(m.sum()),
                    med_abs_dD21=float(np.median(np.abs(s.dD21.values[m]))),rms_dD21=float(np.sqrt(np.mean(s.dD21.values[m]**2))),
                    med_abs_pred=float(np.median(np.abs(s.pred_exp.values[m])))))
pd.DataFrame(binrows).to_csv(f"{W}/binned.csv",index=False)
for r in binrows: p(f"BIN {r}")

# headline per-star listing (all HEADLINE Cepheids)
hl=union[union.tier.values=="HEADLINE"]
p(f"HEADLINE Cepheid stars (n={len(hl)}):")
p(hl[["name","mode","P","AI","pred_exp","pred_med","dD21","dD21ap","magE1","magE2","sat1","sat2","mean1018","c106_158"]].to_string(index=False) if len(hl) else " none")

# VMC secondary (T0-free if no Tmax column)
try:
    v=pd.read_csv(f"{ROOT}/work/lmcvar/ext/vmc_cep_ripepi2022.tsv",sep="\t",comment="#")
    v.columns=[c_ for c_ in v.columns]
    num=pd.to_numeric(v.get("RAJ2000"),errors="coerce")
    v=v[np.isfinite(num)].reset_index(drop=True)
    cols_l=[c_.lower() for c_ in v.columns]
    has_tmax=any(("epoch" in c_ or "tmax" in c_ or "t0"==c_.strip()) for c_ in cols_l)
    p(f"VMC parsed rows={len(v)} cols={list(v.columns)} has_tmax_col={has_tmax}")
    ra_v=pd.to_numeric(v["RAJ2000"],errors="coerce").values; dec_v=pd.to_numeric(v["DEJ2000"],errors="coerce").values
    Per=pd.to_numeric(v["Per"],errors="coerce").values
    AmpK=pd.to_numeric(v["AmpKsmag"],errors="coerce").values if "AmpKsmag" in v else np.full(len(v),np.nan)
    d,j=tree.query(unit(ra_v,dec_v),distance_upper_bound=rad); ok=np.isfinite(d)
    p(f"VMC raw1as matched={int(ok.sum())} of parsed {len(v)}")
    if ok.sum():
        jj=j[ok]; cv=common_valid[jj]; bu=bothunsat[jj]
        dphi_v=(DT/Per[ok])%1.0; s_v=np.abs(np.sin(np.pi*dphi_v)); proxy=AmpK[ok]*s_v
        D21v=df.magE2.values[jj]-df.magE1.values[jj]; b=binidx[jj]; dcorr=D21v-off[b]
        vdf=pd.DataFrame(dict(Per=Per[ok],AmpKs=AmpK[ok],dphi=dphi_v,sfac=s_v,proxy_abs=proxy,dD21=dcorr,
                              tier=np.where(cv&bu,"HEADLINE",np.where(cv,"SAT","PARTIAL")),mean1018=df.mean1018.values[jj]))
        vdf.to_csv(f"{W}/vmc_matched.csv",index=False)
        for tier in ["HEADLINE","SAT"]:
            ss=vdf[vdf.tier.values==tier]
            p(f"VMC {tier} n={len(ss)}")
            if len(ss)>=3:
                p(f"  spearman(|dD21|,proxy)={spearmanr(np.abs(ss.dD21.values),ss.proxy_abs.values)}")
                for lo,hi in [(0,0.33),(0.33,0.66),(0.66,1.01)]:
                    mm=(ss.sfac.values>=lo)&(ss.sfac.values<hi)
                    if mm.sum(): p(f"  sfac {lo}-{hi}: n={int(mm.sum())} med|dD21|={np.median(np.abs(ss.dD21.values[mm])):.3f} medAiProxy={np.median(ss.proxy_abs.values[mm]):.3f}")
except Exception as ex:
    p(f"VMC secondary failed (recorded not checked): {ex}")

summary=dict(dt_median=float(DT),tme_a=TME_A,tme_b=TME_B,
    headline_cep_n=int((union.tier.values=="HEADLINE").sum()),
    sat_cep_n=int((union.tier.values=="SAT").sum()),
    partial_cep_n=int((union.tier.values=="PARTIAL").sum()))
json.dump(summary,open(f"{W}/summary.json","w"),indent=1)
open(f"{W}/01_measure_audit.txt","w").write("\n".join(L))
p("DONE measure")
