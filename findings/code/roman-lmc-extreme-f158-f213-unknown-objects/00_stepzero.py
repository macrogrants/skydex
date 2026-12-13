import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero aggregates ONLY for muse_lmc213excess: inventory, saturation by
# F158, TierP-locus extreme quantiles, Planck/reddening/dust model colours.
# No extreme box is counted here; thresholds are frozen afterwards in RULES.md.
import numpy as np, pandas as pd, re, collections, datetime
ROOT="the project root"; W=f"{ROOT}/work/muse_lmc213excess"
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
p("UTC "+datetime.datetime.now(datetime.timezone.utc).isoformat())
e=pd.read_csv(f"{ROOT}/data/index/exposures_1018.csv")
p(f"1018 exposures={len(e)} filters={e.filt.value_counts().to_dict()} dates={e.start.str[:10].value_counts().sort_index().to_dict()}")
p(f"1018 centre median target ra={e.target_ra.median():.4f} dec={e.target_dec.median():.4f}")
cnt=collections.Counter(); cnt6=collections.Counter()
for line in open(f"{ROOT}/data/index/keys.tsv"):
    if "/1018/L4/" in line and "_cat.parquet" in line:
        m=re.search(r"_(f\d+)_cat",line); cnt[m.group(1) if m else "?"]+=1
    if "/1006/L4/" in line and "_cat.parquet" in line:
        m=re.search(r"_(f\d+)_cat",line); cnt6[m.group(1) if m else "?"]+=1
p(f"1018 L4 cat by filter {dict(cnt)}")
p(f"1006 L4 cat by filter {dict(cnt6)}")
p("CONCLUSION: 1018 is F146-only (no colour). Colours from 1006 pointing visit 01001001 idx 047 (2026-11-09) via muse_lmcrgb matched_all.parquet (lmcmira epochs_all x lmcvar colors.parquet on det,sid).")
try: p("lmcbe chosen pointing: "+open(f"{ROOT}/work/muse_lmcbe/chosen_pointing.txt").read().strip())
except Exception as ex: p(f"pointing read failed {ex!r}")
df=pd.read_parquet(f"{ROOT}/work/muse_lmcrgb/matched_all.parquet")
p(f"matched_all rows={len(df)} cols={list(df.columns)}")
for a,b in [("f158","f184"),("f158","f213"),("f106","f213"),("f129","f213"),("f106","f158"),("f129","f158")]:
    df[f"c{a[1:]}_{b[1:]}"]=df[f"m_{a}"].values-df[f"m_{b}"].values
valid=(np.isfinite(df.mean1018.values)&(df.n1.values>=150)&(df.n2.values>=450))
p(f"common_valid={int(valid.sum())}")
rows=[]; bins=np.arange(13.0,24.01,0.5)
for lo,hi in zip(bins[:-1],bins[1:]):
    m=valid&(df.m_f158.values>=lo)&(df.m_f158.values<hi); n=int(m.sum())
    if n==0: continue
    unsat=float(np.mean((df.sat1.values[m]<=0.2)&(df.sat2.values[m]<=0.2)))
    key5=np.isfinite(df.c158_213.values[m])&(df.sn_f158.values[m]>=10)&(df.sn_f213.values[m]>=10)&(df.sn_f184.values[m]>=10)&(df.sn_f106.values[m]>=10)&(df.sn_f129.values[m]>=10)
    r=dict(m158_lo=float(lo),m158_hi=float(hi),n_commonvalid=n,frac_bothunsat_le02=unsat,frac_sn10_key5_finite=float(np.mean(key5)))
    rows.append(r); p(f" m158 {lo:.1f}-{hi:.1f} n={n} both_unsat={unsat:.4f} sn10key5finite={float(np.mean(key5)):.3f}")
pd.DataFrame(rows).to_csv(f"{W}/saturation_by_m158.csv",index=False)
# TierP-locus extreme quantiles (no box): unsaturated, 18<=m158<=23, SN10 key5, sharp
tierp=valid&(df.sat1.values<=0.2)&(df.sat2.values<=0.2)&(df.m_f158.values>=18.0)&(df.m_f158.values<=23.0)&(df.sharp.values>=0.35)&(df.sharp.values<=1.10)&np.isfinite(df.c158_213.values)&np.isfinite(df.c158_184.values)&(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)&(df.sn_f184.values>=10)&(df.sn_f213.values>=10)
p(f"TierP-locus calibration n={int(tierp.sum())} (no colour box applied)")
qs=[0.5,0.9,0.99,0.999,0.9999,0.99999]
qrows=[]
for c in ["c062_158","c106_158","c129_158","c158_184","c158_213","c106_213","c129_213"]:
    v=df.loc[tierp,c].dropna().values; row=dict(colour=c,n=len(v))
    for q in qs: row[f"q{q:g}"]=float(np.quantile(v,q))
    qrows.append(row); p(f" {c}: "+" ".join(f"q{q:g}={row[chr(113)+format(q,chr(103))]:+.3f}" for q in qs))
pd.DataFrame(qrows).to_csv(f"{W}/locus_extreme_quantiles.csv",index=False)
# joint extreme tail aggregates (quantile-level, not a frozen box): fractions above grid thresholds in TierP locus
for t213 in (0.10,0.20,0.30,0.40,0.50,0.60,0.80,1.00):
    m=tierp&(df.c158_213.values>=t213)
    p(f" TierP-locus frac c158_213>={t213:+.2f}: n={int(m.sum())} frac={float(m.sum()/max(tierp.sum(),1)):.6f}")
for t213,t184 in [(0.30,0.15),(0.40,0.20),(0.50,0.25),(0.60,0.30),(0.80,0.40)]:
    m=tierp&(df.c158_213.values>=t213)&(df.c158_184.values>=t184)
    p(f" TierP-locus joint c158_213>={t213:+.2f} & c158_184>={t184:+.2f}: n={int(m.sum())} frac={float(m.sum()/max(tierp.sum(),1)):.6f}")
# model colours
PIV={"f062":0.620,"f087":0.868,"f106":1.063,"f129":1.293,"f146":1.468,"f158":1.580,"f184":1.843,"f213":2.132}
def planck(lam,T):
    x=14387.77/(lam*T); return lam**-3/np.expm1(x)
def cols_of(fl):
    m={k:-2.5*np.log10(max(v,1e-300)) for k,v in fl.items()}
    return dict(c062_158=m["f062"]-m["f158"],c106_158=m["f106"]-m["f158"],c129_158=m["f129"]-m["f158"],c158_184=m["f158"]-m["f184"],c158_213=m["f158"]-m["f213"],c106_213=m["f106"]-m["f213"],c129_213=m["f129"]-m["f213"])
def redden(base,Av): return {k:v*10**(-0.4*Av*(PIV[k]/0.55)**-1.7*0.83) for k,v in base.items()}
mrows=[]
for T in (2500,3000,3500,4000,5000,6000,8000):
    base={k:planck(v,T) for k,v in PIV.items()}
    for Av in (0.0,1.0,2.0,3.0,5.0,8.0): mrows.append(dict(model=f"photosphere T{T} Av{Av:g}",kind="photosphere",T_K=T,Av=Av,dust_T=None,dust213=0.0,**cols_of(redden(base,Av))))
for T in (3000,4000,6000):
    base={k:planck(v,T) for k,v in PIV.items()}
    for Td in (300,500,800,1200):
        for d213 in (0.5,1.0,2.0,5.0,10.0):
            for Av in (0.0,1.0,3.0):
                fl={}
                for k,v in PIV.items():
                    dust=d213*base["f213"]*planck(v,Td)/planck(PIV["f213"],Td); fl[k]=base[k]+dust
                mrows.append(dict(model=f"dusty T{T} Tdust{Td} dust213x{d213} Av{Av:g}",kind="dusty",T_K=T,Av=Av,dust_T=Td,dust213=d213,**cols_of(redden(fl,Av))))
M=pd.DataFrame(mrows); M.to_csv(f"{W}/model_colours_extreme.csv",index=False)
ph=M[M.kind=="photosphere"]; dk=M[M.kind=="dusty"]
p(f"model photospheres: max c158_213={ph.c158_213.max():+.2f} (T{int(ph.loc[ph.c158_213.idxmax()].T_K)} Av{ph.loc[ph.c158_213.idxmax()].Av:g}); max c158_184={ph.c158_184.max():+.2f}")
for t213,t184 in [(0.30,0.15),(0.40,0.20),(0.50,0.25),(0.60,0.30)]:
    pf=int(((ph.c158_213>=t213)&(ph.c158_184>=t184)).sum()); df_=int(((dk.c158_213>=t213)&(dk.c158_184>=t184)).sum())
    p(f" model joint >={t213:+.2f}/+{t184:.2f}: photospheres {pf}/{len(ph)}, dusty {df_}/{len(dk)}")
for _,r in M.iterrows():
    if (r.kind=="photosphere" and r.T_K in (3000,4000) and r.Av in (0.0,3.0,5.0)) or (r.kind=="dusty" and r.T_K in (3000,6000) and r.Av==0.0 and r.dust213 in (1.0,2.0,5.0) and r.dust_T in (500,800)):
        p(f" {r.model:44s} c106_158={r.c106_158:+.2f} c129_158={r.c129_158:+.2f} c158_184={r.c158_184:+.2f} c158_213={r.c158_213:+.2f} c106_213={r.c106_213:+.2f}")
p("DISCLOSURE: aggregates only; no extreme-box passer was counted or listed in step-zero.")
open(f"{W}/stepzero_audit.txt","w").write("\n".join(L)+"\n")
print("DONE00 stepzero aggregates only")
