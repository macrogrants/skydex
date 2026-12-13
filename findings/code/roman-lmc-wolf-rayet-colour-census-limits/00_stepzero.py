import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero audit for muse_lmcwr. Aggregates only: NO WR box is counted here.
# 1018/1006 inventory; lmcrgb matched_all saturation+completeness by m158 bin;
# lmcbe sample audit (read-only); Planck+free-free wind+dust model colours;
# SIMBAD controls/cones (NGC6543 must-return; 0.45deg emitter cone as lmcbe;
# 2.0deg WR-only cone) matched <1as to matched_all rows (calibration disclosed).
import numpy as np, pandas as pd, re, collections, datetime, io, urllib.parse, requests
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcwr"; os.makedirs(W,exist_ok=True)
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
p("UTC "+datetime.datetime.now(datetime.timezone.utc).isoformat())
# inventory
e=pd.read_csv(f"{ROOT}/data/index/exposures_1018.csv")
p(f"1018 exposures rows={len(e)} filters={e.filt.value_counts().to_dict()} dates={e.start.str[:10].value_counts().sort_index().to_dict()}")
p(f"1018 centre median target ra={e.target_ra.median():.4f} dec={e.target_dec.median():.4f}")
cnt=collections.Counter(); cnt6=collections.Counter()
for line in open(f"{ROOT}/data/index/keys.tsv"):
    if "/1018/L4/" in line and "_cat.parquet" in line:
        m=re.search(r"_(f\d+)_cat",line); cnt[m.group(1) if m else "?"]+=1
    if "/1006/L4/" in line and "_cat.parquet" in line:
        m=re.search(r"_(f\d+)_cat",line); cnt6[m.group(1) if m else "?"]+=1
p(f"1018 L4 cat by filter {dict(cnt)}")
p(f"1006 L4 cat by filter {dict(cnt6)}")
try:
    p("lmcbe chosen pointing: "+open(f"{ROOT}/work/muse_lmcbe/chosen_pointing.txt").read().strip())
    et=pd.read_json(f"{ROOT}/work/muse_lmcbe/exposure_times.json",typ="series")
    p(f"lmcbe 1006 exposure_times n={len(et)} min={et.min()} max={et.max()}")
except Exception as ex: p(f"chosen pointing read failed {ex!r}")
# lmcrgb matched_all audit
cols=["det","sid","ra","dec","nn","sharp","ext","mean1018","sat1","sat2","n1","n2","common",
      "m_f062","m_f087","m_f106","m_f129","m_f158","m_f184","m_f213",
      "sn_f062","sn_f087","sn_f106","sn_f129","sn_f146","sn_f158","sn_f184","sn_f213"]
M=pd.read_parquet(f"{ROOT}/work/muse_lmcrgb/matched_all.parquet",columns=cols)
p(f"matched_all(rows from lmcrgb, read-only) rows={len(M)} cols={list(M.columns)}")
common=np.isfinite(M.mean1018.values)
valid=common&(M.n1.values>=150)&(M.n2.values>=450)
p(f"common(finite mean1018)={int(common.sum())} common_valid={int(valid.sum())}")
M["c158_184"]=M.m_f158.values-M.m_f184.values
M["c158_213"]=M.m_f158.values-M.m_f213.values
# saturation by m158 bin, common_valid
rows=[]
bins=np.arange(12.0,24.01,0.5)
for lo,hi in zip(bins[:-1],bins[1:]):
    m=valid&(M.m_f158.values>=lo)&(M.m_f158.values<hi); n=int(m.sum())
    if n==0: continue
    unsat=float(np.mean((M.sat1.values[m]<=0.2)&(M.sat2.values[m]<=0.2)))
    finall=float(np.mean(np.isfinite(M.m_f062.values[m])&np.isfinite(M.m_f158.values[m])&np.isfinite(M.m_f184.values[m])&np.isfinite(M.m_f213.values[m])))
    sn5=float(np.mean((M.sn_f062.values[m]>=5)&(M.sn_f158.values[m]>=5)&(M.sn_f184.values[m]>=5)&(M.sn_f213.values[m]>=5)))
    r=dict(lo=lo,hi=hi,n_commonvalid=n,frac_both_unsat_le02=unsat,frac_finite_062_158_184_213=finall,frac_sn5_key=sn5)
    rows.append(r); p(f" m158 {lo:.1f}-{hi:.1f} n={n} both_unsat={unsat:.4f} finite4={finall:.3f} sn5key={sn5:.3f}")
pd.DataFrame(rows).to_csv(f"{W}/saturation_by_m158.csv",index=False)
for lo,hi in [(13,17.5),(17.5,18),(18,18.5)]:
    m=np.isfinite(M.m_f158.values)&(M.m_f158.values>=lo)&(M.m_f158.values<hi)
    p(f" m158 {lo}-{hi} allrows n={int(m.sum())} both_unsat frac={float(np.mean((M.sat1.values[m]<=0.2)&(M.sat2.values[m]<=0.2))) if m.sum() else 0:.4f}")
# lmcbe sample audit (read-only, aggregate)
try:
    b=pd.read_parquet(f"{ROOT}/work/muse_lmcbe/sample_01001001_047.parquet",columns=["ra","dec","in1018","f_f158","e_f158"])
    mb=31.4-2.5*np.log10(np.where(b.f_f158.values>0,b.f_f158.values,np.nan))
    p(f"lmcbe sample rows={len(b)} in1018={int(b.in1018.sum())} m158 finite={int(np.isfinite(mb).sum())} q01/q05/med={np.nanquantile(mb,[.01,.05,.5])} n(m158<18)={int(np.nansum(mb<18))} n(m158<17.5)={int(np.nansum(mb<17.5))}")
except Exception as ex: p(f"lmcbe sample audit failed {ex!r}")
# model colours: Planck f_nu at pivots + free-free wind (nu^0.6) + optional dust
PIV={"f062":0.620,"f087":0.868,"f106":1.063,"f129":1.293,"f146":1.464,"f158":1.577,"f184":1.842,"f213":2.132}
hck=14387.77  # um K
def planck_fnu(lam_um,T):
    x=hck/(lam_um*T)
    return lam_um**-3/np.expm1(x)
mrows=[]
for T in [20000,40000,80000,150000]:
    ph={k:planck_fnu(v,T) for k,v in PIV.items()}
    for wfrac in [0.0,0.3,1.0,3.0]:
        # wind/total at f158 = wfrac/(1+wfrac) of photosphere-set scale: add wfrac*ph158*(nu/nu158)^0.6
        tot={}
        for k,v in PIV.items():
            tot[k]=ph[k]+wfrac*ph["f158"]*(PIV["f158"]/v)**0.6
        def C(a,b): return -2.5*np.log10(tot[a]/tot[b])
        mrows.append(dict(model=f"Planck{T}K_wind{wfrac}",T_K=T,wind_at158=wfrac,dust213=0.0,
            c062_158=C("f062","f158"),c087_158=C("f087","f158"),c106_158=C("f106","f158"),c129_158=C("f129","f158"),
            c158_184=C("f158","f184"),c158_213=C("f158","f213")))
for T,dust in [(40000,0.5),(40000,1.0),(80000,1.0)]:
    ph={k:planck_fnu(v,T) for k,v in PIV.items()}
    # 800K blackbody dust, normalised to dust213 * ph213
    dp={k:planck_fnu(v,800) for k,v in PIV.items()}
    tot={k:ph[k]+dust*ph["f213"]*(dp[k]/dp["f213"]) for k in PIV}
    def C(a,b,tot=tot): return -2.5*np.log10(tot[a]/tot[b])
    mrows.append(dict(model=f"Planck{T}K_dust800_{dust}",T_K=T,wind_at158=0.0,dust213=dust,
        c062_158=C("f062","f158"),c087_158=C("f087","f158"),c106_158=C("f106","f158"),c129_158=C("f129","f158"),
        c158_184=C("f158","f184"),c158_213=C("f158","f213")))
MM=pd.DataFrame(mrows); MM.to_csv(f"{W}/model_colours.csv",index=False)
p("MODEL COLOURS (Planck f_nu at Roman pivots; wind = free-free nu^0.6 component, wfrac x photosphere at F158; dust = 800K BB normalised at F213):")
p(MM.round(3).to_string(index=False))
# line-dilution note (same arithmetic as lmcbe): EW nm in band width W nm -> -2.5log10(1+EW/W)
for band,Wnm in [("F062",250),("F106",230),("F129",270),("F158",310),("F213",400)]:
    s=" ".join(f"EW{int(ew)}nm:{-2.5*np.log10(1+ew/Wnm):.3f}mag" for ew in [2,10,50])
    p(f" line dilution {band} width~{Wnm}nm {s}")
# SIMBAD
H={"User-Agent":"astro-catalog-client/1.0"}; EP="https://simbad.harvard.edu/simbad/sim-tap/sync"
def tap(q):
    url=EP+"?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":q,"format":"csv"})
    r=requests.get(url,headers=H,timeout=180); p(f" simbad status {r.status_code}")
    if r.status_code!=200: p(r.text[:400]); return pd.DataFrame()
    t=r.text.strip()
    if "QUERY_STATUS" in t and "ERROR" in t.split("QUERY_STATUS")[1][:200]:
        p(" TAP ERROR "+t[200:600]); return pd.DataFrame()
    return pd.read_csv(io.StringIO(t)) if len(t.splitlines())>=2 else pd.DataFrame()
ctrl=tap("SELECT main_id, ra, dec, otype FROM basic WHERE main_id='NGC 6543'")
p("CONTROL NGC6543: "+(ctrl.to_string() if len(ctrl) else "EMPTY"))
assert len(ctrl) and "6543" in str(ctrl.main_id.iloc[0]), "must-return control failed"
def cone(ra,dec,rad,otypes,top=5000):
    ol=",".join("'"+o+"'" for o in otypes)
    q=f"SELECT TOP {top} main_id, ra, dec, otype, sp_type FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{rad})) AND otype IN ({ol})"
    return tap(q)
bat=__import__("pandas").DataFrame()
try:
    _u=EP+"?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":"SELECT main_id, ra, dec, otype, sp_type FROM basic WHERE main_id='BAT99 109'","format":"csv"})
    _r=requests.get(_u,headers=H,timeout=180); _t=_r.text.strip()
    bat=pd.read_csv(io.StringIO(_t)) if _r.status_code==200 and len(_t.splitlines())>=2 and "ERROR" not in _t[:2000] else pd.DataFrame()
except Exception as ex: p(f"BAT99 control failed {ex!r}")
p("CONTROL BAT99-109 (known LMC WR, query-path): "+(bat.to_string() if len(bat) else "EMPTY"))
assert len(bat) and "BAT99" in str(bat.main_id.iloc[0]) and str(bat.otype.iloc[0])=="WR*", "BAT99 must-return control failed (SIMBAD otype for WR is WR*)"
c045=cone(80.3867,-69.5657,0.45,["Be*","Em*","WR*","sg*","PN","HII"])
p(f"cone045 rows={len(c045)} "+(str(c045.otype.value_counts().to_dict()) if len(c045) else ""))
c045.to_csv(f"{W}/simbad_cone045.csv",index=False)
c2=cone(80.3867,-69.5657,2.0,["WR*"])
p(f"cone WR r2.0 rows={len(c2)}")
if len(c2): p(c2.to_string(index=False))
c2.to_csv(f"{W}/simbad_wr_cone2.csv",index=False)
# match cones to matched_all <1as (aggregate calibration, disclosed)
pts=np.c_[M.ra.values*np.cos(np.radians(M.dec.values)),M.dec.values]*3600.0
tree=cKDTree(pts)
def match_sim(sim,label):
    if not len(sim): p(f"{label}: no rows to match"); return pd.DataFrame()
    q=np.c_[sim.ra.values*np.cos(np.radians(sim.dec.values)),sim.dec.values]*3600.0
    sd,si=tree.query(q,k=1); sim=sim.copy(); sim["sep_as"]=sd; sim["sidx"]=si
    m=sim[sim.sep_as<1.0].copy(); hit=M.iloc[m.sidx.values].reset_index(drop=True)
    for c in ["c158_184","c158_213","m_f062","m_f087","m_f106","m_f129","m_f158","m_f184","m_f213","mean1018","sat1","sat2","n1","n2","common","sharp","nn","sn_f062","sn_f158","sn_f184","sn_f213"]:
        m[c]=hit[c].to_numpy() if c in hit else np.nan
    m["c062_158"]=m.m_f062-m.m_f158; m["c087_158"]=m.m_f087-m.m_f158; m["c106_158"]=m.m_f106-m.m_f158; m["c129_158"]=m.m_f129-m.m_f158
    m["valid"]=m.common.values&(m.n1.values>=150)&(m.n2.values>=450)
    p(f"{label} matched<1as={len(m)} by otype={m.otype.value_counts().to_dict() if len(m) else {}}")
    if len(m):
        cols2=["main_id","otype","sp_type","sep_as","m_f158","c062_158","c087_158","c106_158","c158_184","c158_213","sat1","sat2","valid"]
        p(m[cols2].round(3).to_string(index=False))
        summ=m.groupby("otype").agg(n=("main_id","size"),med_m158=("m_f158","median"),med_c062=("c062_158","median"),med_c158_213=("c158_213","median"),med_c158_184=("c158_184","median"),frac_both_unsat=("sat1",lambda s: np.nan))
        # both-unsat fraction per otype manually
        bu=m.assign(bu=((m.sat1<=0.2)&(m.sat2<=0.2)).astype(float)).groupby("otype")["bu"].mean()
        summ["frac_both_unsat"]=bu
        p(" by-otype medians:\n"+summ.round(3).to_string())
    return m
m045=match_sim(c045,"cone045"); m045.to_csv(f"{W}/simbad_cone045_matched.csv",index=False)
m2=match_sim(c2,"WRcone2"); m2.to_csv(f"{W}/simbad_wr_matched.csv",index=False)
open(f"{W}/stepzero_audit.txt","w").write("\n".join(L)+"\n")
p("wrote stepzero_audit.txt, saturation_by_m158.csv, model_colours.csv, simbad csvs")
