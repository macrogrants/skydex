import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero audit for muse_lmcyso: inventory, saturation by mag, colour
# completeness, Planck+disk+reddening model colours, variability ensemble
# aggregates. AGGREGATES ONLY. No YSO box is counted in this script.
import numpy as np, pandas as pd, re, collections, datetime
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcyso"; os.makedirs(W,exist_ok=True)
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
p("CONCLUSION: 1018 is F146-only (no colour). Colours from 1006 pointing visit 01001001 idx 047 (2026-11-09) via the lmcmira epochs_all positional join + lmcvar colors.parquet (same flow as lmcrgb matched_all). Variability from 1018 epoch means E0(1006 F146)/E1(2026-11-17)/E2(2026-11-29/30).")
try:
    p("lmcbe chosen pointing: "+open(f"{ROOT}/work/muse_lmcbe/chosen_pointing.txt").read().strip())
except Exception as ex: p(f"pointing read failed {ex!r}")
# joined table (read-only inputs)
ep=pd.read_parquet(f"{ROOT}/work/muse_lmcmira/epochs_all.parquet")
p(f"epochs_all rows={len(ep)} cols={list(ep.columns)}")
col=pd.read_parquet(f"{ROOT}/work/lmcvar/colors.parquet")
sncols=["det","sid"]+[f"sn_{f}" for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]]+[f"n_{f}" for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]]
ep=ep.merge(col[sncols],on=["det","sid"],how="left",suffixes=("","_c"))
for a,b in [("f158","f184"),("f158","f213"),("f106","f213"),("f129","f213")]:
    ep[f"c{a[1:]}_{b[1:]}"]=ep[f"m_{a}"].values-ep[f"m_{b}"].values
ep["D21r"]=ep.magE2.values-ep.magE1.values
ep["D20r"]=ep.magE2.values-ep.magE0.values
ep["D21apr"]=ep.magE2ap.values-ep.magE1ap.values
p(f"joined rows={len(ep)}")
common=np.isfinite(ep.mean1018.values)&np.isfinite(ep.magE1.values)&np.isfinite(ep.magE2.values)
valid=common&(ep.n1.values>=150)&(ep.n2.values>=450)
p(f"common={int(common.sum())} common_valid(n1>=150,n2>=450)={int(valid.sum())}")
# saturation + completeness by m158 bin
rows=[]; bins=np.arange(13.0,24.01,0.5)
for lo,hi in zip(bins[:-1],bins[1:]):
    m=valid&(ep.m_f158.values>=lo)&(ep.m_f158.values<hi); n=int(m.sum())
    if n==0: continue
    unsat=float(np.mean((ep.sat1.values[m]<=0.2)&(ep.sat2.values[m]<=0.2)))
    sn10=float(np.mean((ep.sn_f106.values[m]>=10)&(ep.sn_f129.values[m]>=10)&(ep.sn_f158.values[m]>=10)&(ep.sn_f184.values[m]>=10)&(ep.sn_f213.values[m]>=10)))
    r=dict(m158_lo=float(lo),m158_hi=float(hi),n_commonvalid=n,frac_bothunsat_le02=unsat,frac_sn10_key5=sn10,
           med_c106_158=float(np.nanmedian(ep.c106_158.values[m])),med_c158_213=float(np.nanmedian(ep.c158_213.values[m])),
           med_c062_158=float(np.nanmedian(ep.c062_158.values[m])))
    rows.append(r); p(f" m158 {lo:.1f}-{hi:.1f} n={n} both_unsat={unsat:.3f} sn10key5={sn10:.3f} medc106={r[chr(109)+chr(101)+chr(100)+chr(95)+chr(99)+chr(49)+chr(48)+chr(54)+chr(95)+chr(49)+chr(53)+chr(56)]:+.3f} medc158={r[chr(109)+chr(101)+chr(100)+chr(95)+chr(99)+chr(49)+chr(53)+chr(56)+chr(95)+chr(50)+chr(49)+chr(51)]:+.3f}")
pd.DataFrame(rows).to_csv(f"{W}/saturation_by_m158.csv",index=False)
# variability ensemble aggregates in parent-quality unsaturated sample, by mean1018 bin
pq=valid&(ep.sat1.values<=0.2)&(ep.sat2.values<=0.2)&(ep.sharp.values>=0.35)&(ep.sharp.values<=1.10)
p(f"parent-quality unsat sharp sample (no colour cut) n={int(pq.sum())}")
rows=[]
for lo,hi in [(18,19),(19,20),(20,21),(21,22),(22,23),(23,24)]:
    m=pq&(ep.mean1018.values>=lo)&(ep.mean1018.values<hi); n=int(m.sum())
    if n<50: continue
    def msig(x):
        x=np.asarray(x,float); x=x[np.isfinite(x)]; med=np.median(x); return med,1.4826*np.median(np.abs(x-med))
    med,sig=msig(ep.D21r.values[m]); meda,siga=msig(ep.D21apr.values[m]); med20,sig20=msig(ep.D20r.values[m])
    d21=np.abs(ep.D21r.values[m]-med); frac25=float(np.mean(d21>=0.25)); frac6=float(np.mean((d21>=0.25)&(d21>=6*sig))) if sig>0 else np.nan
    r=dict(mean1018_lo=lo,mean1018_hi=hi,n=n,medD21=med,sigD21=sig,medD21ap=meda,sigD21ap=siga,medD20=med20,sigD20=sig20,frac_absD21ge025=frac25,frac_ge025_and6sig=frac6)
    rows.append(r); p(f" mean1018 {lo}-{hi} n={n} medD21={med:+.4f} sigD21={sig:.4f} medD20={med20:+.4f} sigD20={sig20:.4f} frac|D21|>=0.25={frac25:.5f} frac&6sig={frac6:.5f}")
pd.DataFrame(rows).to_csv(f"{W}/variability_ensemble_by_mag.csv",index=False)
# model colours: Planck photosphere + Av reddening; plus disk dust blackbody
PIV={"f062":0.620,"f087":0.868,"f106":1.063,"f129":1.293,"f146":1.468,"f158":1.580,"f184":1.843,"f213":2.132}
def planck(lam,T):
    x=14387.77/(lam*T); return lam**-3/np.expm1(x)
def cols_of(fl):
    m={k:-2.5*np.log10(max(v,1e-300)) for k,v in fl.items()}
    return dict(c062_158=m["f062"]-m["f158"],c087_158=m["f087"]-m["f158"],c106_158=m["f106"]-m["f158"],c129_158=m["f129"]-m["f158"],c146_158=m["f146"]-m["f158"],c158_184=m["f158"]-m["f184"],c158_213=m["f158"]-m["f213"],c106_213=m["f106"]-m["f213"])
mrows=[]
for T in (3000,4000,5000,6000,8000,10000):
    base={k:planck(v,T) for k,v in PIV.items()}
    for Av in (0.0,1.0,2.0,3.0,5.0):
        fl={k:v*10**(-0.4*Av*(PIV[k]/0.55)**-1.7*0.83) for k,v in base.items()}
        mrows.append(dict(model=f"photosphere T{T} Av{Av:g}",kind="photosphere",T_K=T,Av=Av,disk_T=None,dust213=0.0,**cols_of(fl)))
for T in (4500,6000):
    base={k:planck(v,T) for k,v in PIV.items()}
    for Td in (300,500,800,1200):
        for d213 in (0.5,1.0,2.0,5.0):
            for Av in (0.0,1.0,3.0):
                fl={}
                for k,v in PIV.items():
                    dust=d213*base["f213"]*planck(v,Td)/planck(PIV["f213"],Td)
                    fl[k]=(base[k]+dust)*10**(-0.4*Av*(v/0.55)**-1.7*0.83)
                mrows.append(dict(model=f"disk T{T} Tdust{Td} dust213x{d213} Av{Av:g}",kind="disk",T_K=T,Av=Av,disk_T=Td,dust213=d213,**cols_of(fl)))
M=pd.DataFrame(mrows); M.to_csv(f"{W}/model_colours_yso.csv",index=False)
p("model colours selected rows:")
for _,r in M.iterrows():
    if (r.kind=="photosphere" and r.T_K in (4000,6000) and r.Av in (0.0,3.0)) or (r.kind=="disk" and r.dust213 in (1.0,5.0) and r.Av==0.0 and r.T_K==6000):
        p(f" {r.model:42s} c062_158={r.c062_158:+.2f} c106_158={r.c106_158:+.2f} c129_158={r.c129_158:+.2f} c158_184={r.c158_184:+.2f} c158_213={r.c158_213:+.2f} c106_213={r.c106_213:+.2f}")
p("Disk summary (T=6000, Av=0): range of c158_213 and c106_158 by dust213:")
sub=M[(M.T_K==6000)&(M.Av==0.0)&(M.kind=="disk")]
for d,g in sub.groupby("dust213"):
    p(f" dust213={d:g} Tdust {sorted(g.disk_T.unique())}: c158_213 {g.c158_213.min():+.2f}..{g.c158_213.max():+.2f} c106_158 {g.c106_158.min():+.2f}..{g.c106_158.max():+.2f}")
p("Reddened photosphere summary (T=6000):")
sub=M[(M.T_K==6000)&(M.kind=="photosphere")]
for _,r in sub.iterrows(): p(f" Av={r.Av:g} c062_158={r.c062_158:+.2f} c106_158={r.c106_158:+.2f} c158_184={r.c158_184:+.2f} c158_213={r.c158_213:+.2f}")
p("DISCLOSURE: no parent colour-box/YSO survivor was counted in step-zero. Aggregates above (quantiles, saturation fractions, ensemble MADs, model colours) are the calibration for the frozen RULES.md thresholds.")
open(f"{W}/stepzero_audit.txt","w").write("\n".join(L)+"\n")
print("DONE00 stepzero aggregates only")
