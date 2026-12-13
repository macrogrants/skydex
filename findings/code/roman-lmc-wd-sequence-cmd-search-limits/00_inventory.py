import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# muse_lmcwdseq step-zero inventory: AGGREGATES ONLY, no WD box counted.
# Read-only reuse: work/muse_lmcrgb/matched_all.parquet (1018 F146 epoch means
# positional-joined to 1006 colours on date-B sid/det, as in lmcrgb/lmchb),
# exposures_1018.csv, muse_crowding recovery (read only, in RULES text).
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_lmcwdseq"); os.makedirs(os.path.join(W,"results"),exist_ok=True)
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))

e=pd.read_csv(os.path.join(ROOT,"data/index/exposures_1018.csv"))
p(f"1018 exposures rows={len(e)} filters={e.filt.value_counts().to_dict() if 'filt' in e else e.iloc[:,1].value_counts().to_dict()}")
p(f"1018 cols={list(e.columns)}")
p(f"1018 centre median target ra={e.target_ra.median():.4f} dec={e.target_dec.median():.4f} ra_range=({e.target_ra.min():.3f},{e.target_ra.max():.3f}) dec_range=({e.target_dec.min():.3f},{e.target_dec.max():.3f})")

df=pd.read_parquet(os.path.join(ROOT,"work/muse_lmcrgb/matched_all.parquet"))
p(f"matched_all rows={len(df)} cols={list(df.columns)}")
# depth: counts by mag bins (no colour box)
for col in ["m_f158","m_f106","m_f062","mean1018"]:
    if col not in df: continue
    v=df[col].values
    p(f"-- {col}: finite={int(np.isfinite(v).sum())}")
    for lo in np.arange(18.0,28.01,1.0):
        n=int(np.sum((v>=lo)&(v<lo+1.0)))
        p(f"   {col} {lo:.0f}-{lo+1:.0f}: {n}")
# S/N>=10 finite counts by m_f158 bin
sncol={"m_f158":"sn_f158","m_f106":"sn_f106","m_f062":"sn_f062","m_f129":"sn_f129"}
if all(c in df for c in sncol):
    m158=df["m_f158"].values
    ok10=np.isfinite(m158)&(df["sn_f158"].values>=10)&np.isfinite(df["m_f106"].values)&(df["sn_f106"].values>=10)&np.isfinite(df["m_f062"].values)&(df["sn_f062"].values>=10)
    p(f"S/N>=10 finite in F062/F106/F158: {int(ok10.sum())}")
    for lo in np.arange(18.0,28.01,0.5):
        n=int(np.sum(ok10&(m158>=lo)&(m158<lo+0.5)))
        p(f"   sn10 m158 {lo:.1f}-{lo+0.5:.1f}: {n}")
# common-valid depth
common=df["common"].values.astype(bool) if "common" in df else np.zeros(len(df),bool)
valid=common&(df.n1.values>=150)&(df.n2.values>=450)
p(f"common={int(common.sum())} common_valid(n1>=150,n2>=450)={int(valid.sum())}")
v=df["m_f158"].values
for lo in np.arange(18.0,27.01,1.0):
    p(f"   valid m158 {lo:.0f}-{lo+1:.0f}: {int(np.sum(valid&(v>=lo)&(v<lo+1)))}")
# colour medians by mag (locus aggregates, no box)
if "c106_158" in df:
    for lo in [18,20,22,23,24,25]:
        m=valid&(v>=lo)&(v<lo+1.0)&np.isfinite(df.c106_158.values)
        if m.sum()>10:
            p(f" locus valid m158 {lo}-{lo+1} n={int(m.sum())} med c106={np.nanmedian(df.c106_158.values[m]):.3f} q05={np.nanquantile(df.c106_158.values[m],0.05):.3f} med c062={np.nanmedian(df.c062_158.values[m]):.3f} q05={np.nanquantile(df.c062_158.values[m],0.05):.3f} med c129={np.nanmedian(df.c129_158.values[m]):.3f}")
# theory: monochromatic AB mag at pivot wavelengths, sphere radius R at d=10pc (M) and LMC DM=18.49
# B_nu(T); F_nu = pi * B_nu * (R/d)^2 ; m_AB = -2.5log10(F_nu_Jy/3631)
h=6.62607015e-34; c=299792458.0; kb=1.380649e-23; pc=3.085677581e16; Rsun=6.957e8
lam={"F062":0.62e-6,"F106":1.06e-6,"F129":1.29e-6,"F146":1.46e-6,"F158":1.58e-6,"F184":1.84e-6}
def m_mono(T,R_Rsun,d_pc, lam_m):
    nu=c/lam_m; x=h*nu/(kb*T)
    B=2*h*nu**3/c**2/(np.exp(x)-1)  # W/m2/Hz/sr
    F=np.pi*B*(R_Rsun*Rsun/(d_pc*pc))**2  # W/m2/Hz
    Fjy=F/1e-26
    return -2.5*np.log10(Fjy/3631.0)
p("THEORY monochromatic AB (pivot approx): Sun check M_F158(T5778,R1,10pc)=%.2f M_F146=%.2f M_F062=%.2f"%(m_mono(5778,1,10,lam["F158"]),m_mono(5778,1,10,lam["F146"]),m_mono(5778,1,10,lam["F062"])))
DM=18.49; d_lmc_pc=10**(DM/5+1)
p(f"LMC DM={DM} d={d_lmc_pc:.0f} pc")
rows=[]
for T in [4000,5000,6000,8000,10000,15000,20000,30000,50000,100000]:
    for R in [0.008,0.0127,0.02]:
        ms={k:m_mono(T,R,d_lmc_pc,v) for k,v in lam.items()}
        r=dict(T=T,R_Rsun=R,m158_LMC=ms["F158"],m146_LMC=ms["F146"],m062_LMC=ms["F062"],c062_158=ms["F062"]-ms["F158"],c106_158=ms["F106"]-ms["F158"],c129_158=ms["F129"]-ms["F158"],c146_158=ms["F146"]-ms["F158"])
        rows.append(r)
        p(f" BB T={T} R={R}Rsun @LMC: m158={ms['F158']:.2f} m146={ms['F146']:.2f} m062={ms['F062']:.2f} c062-158={r['c062_158']:.2f} c106-158={r['c106_158']:.2f} c129-158={r['c129_158']:.2f}")
pd.DataFrame(rows).to_csv(os.path.join(W,"results/theory_wd_mags.csv"),index=False)
# nn / sharp / ext availability
for col in ["nn","sharp","ext","sat1","sat2"]:
    if col in df:
        vv=df[col].values; p(f"{col}: finite={int(np.isfinite(vv.astype(float)).sum())} median={np.nanmedian(vv.astype(float)):.4f}")
open(os.path.join(W,"results/inventory.txt"),"w").write("\n".join(L)+"\n")
print("DONE00 inventory")
