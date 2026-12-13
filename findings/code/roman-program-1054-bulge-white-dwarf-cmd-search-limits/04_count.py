import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import json, numpy as np, pandas as pd
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),"work/muse_wdbulge/results")
box=json.load(open(f"{OUT}/box_frozen.json"))
print("BOX (frozen in RULES/amendments):",box,flush=True)
rng=np.random.default_rng(20261213)
def tiers(m):
    return np.where((m>=18)&(m<23),"A",np.where((m>=23)&(m<25),"B",np.where((m>=25)&(m<26.5),"C","X")))
def count_block(df,mcol,c1col,lo,hi,c2ok=None):
    t=tiers(df[mcol].values); c1=df[c1col].values
    out={}
    for lab in "ABC":
        sel=(t==lab)
        real=int((sel&(c1>=lo)&(c1<=hi)).sum())
        def sh(s):
            return int((sel&(c1+s>=lo)&(c1+s<=hi)).sum())
        # scrambled: independent permutation of C1 within tier
        sc=[]
        idx=np.nonzero(sel)[0]
        base=c1[idx].copy()
        for _ in range(20):
            perm=rng.permutation(base)
            sc.append(int(((perm>=lo)&(perm<=hi)).sum()))
        out[lab]=dict(clean=int(sel.sum()),real=real,p07=sh(0.7),m07=sh(-0.7),p14=sh(1.4),
                      scr_mean=float(np.mean(sc)),scr_sd=float(np.std(sc)),
                      c2_ok=(int((sel&(c1>=lo)&(c1<=hi)&c2ok).sum()) if c2ok is not None else None))
    return out
def verdict_lines(name,res):
    L=[f"== {name} =="]
    for lab in "AB":
        r=res[lab]; mc=(r["p07"]+r["m07"])/2.0
        ratio=r["real"]/mc if mc>0 else np.nan
        sig=(r["real"]-mc)/np.sqrt(r["real"]+mc) if (r["real"]+mc)>0 else np.nan
        ok=bool(ratio>=1.5 and sig>=3)
        r["ratio"]=ratio; r["sig"]=sig; r["pass"]=ok
        _cl=r["clean"]; _re=r["real"]; _p7=r["p07"]; _m7=r["m07"]; _p14=r["p14"]; _sm=r["scr_mean"]; _ss=r["scr_sd"]; _c2=r["c2_ok"]
        L.append(f" tier{lab} clean={_cl} real={_re} blue07={_p7} red07={_m7} p14={_p14} scr_mean={_sm:.1f} scr_sd={_ss:.1f} c1c2={_c2} ratio_real/meanctrl={ratio:.3f} excess_sig={sig:.2f} PASS={ok}")
    r=res["C"]
    _cl=r["clean"]; _re=r["real"]; _p7=r["p07"]; _m7=r["m07"]; _p14=r["p14"]; _sm=r["scr_mean"]
    L.append(f" tierC clean={_cl} real={_re} blue07={_p7} red07={_m7} p14={_p14} scr_mean={_sm:.1f} (counts only)")
    return L
L=[]
# P1
p=pd.read_parquet(f"{OUT}/clean_p1.parquet")
c2ok=(p.C2.values<=box["p1_c2hi"])
res1=count_block(p,"m158","C1",box["p1_c1lo"],box["p1_c1hi"],c2ok)
L+=verdict_lines("P1 Oct12 F106-F158 (F129 secondary)",res1)
_m=pd.read_parquet(f"{OUT}/matched_p1.parquet")
def _mag(f):
    with np.errstate(invalid="ignore",divide="ignore"): return 31.4-2.5*np.log10(np.where(f>0,f,np.nan))
_m["m158"]=_mag(_m.f158.values); _m["C1"]=_mag(_m.f106.values)-_m["m158"]
_m["sn158"]=_m.f158/_m.e158; _m["sn106"]=_m.f106/_m.e106
ext1=_m[(_m.ext158)&(_m.sn158>=10)&(_m.sn106>=10)&np.isfinite(_m.C1)].copy()
t1=tiers(ext1.m158.values)
for lab in "ABC":
    sel=(t1==lab); _in=(ext1.C1.values>=box["p1_c1lo"])&(ext1.C1.values<=box["p1_c1hi"]); L.append(f" P1 extended gauge tier{lab}: n={int((sel&_in).sum())} of {int(sel.sum())} ext-clean")
pas1=p[(p.C1>=box["p1_c1lo"])&(p.C1<=box["p1_c1hi"])&np.isin(tiers(p.m158.values),["A","B"])].copy()
pas1["tier"]=tiers(pas1.m158.values); pas1["c2_ok"]=pas1.C2.values<=box["p1_c2hi"]; pas1["subfield"]="P1"
pas1.to_parquet(f"{OUT}/passers_p1.parquet",index=False)
L.append(f"P1 passers A/B stored={len(pas1)} (c2_ok={int(pas1.c2_ok.sum())})")
# P2 (optionally restricted to low-locus pointings per frozen json)
q=pd.read_parquet(f"{OUT}/clean_p2.parquet")
mode=box.get("p2_pointings")
if mode:
    loc=pd.read_csv(f"{OUT}/p2_pointing_locus.csv")
    keep=set(zip(loc[loc.med<mode["thresh"]].exp184,loc[loc.med<mode["thresh"]].det))
    n0=len(q); q=q[[(e,d) in keep for e,d in zip(q.exp184,q.det)]].copy()
    L.append(f"P2 restriction mode={mode}: clean {n0} -> {len(q)} on {len(keep)} low-locus pointings")
_qall=pd.read_parquet(f"{OUT}/clean_p2.parquet")
res2all=count_block(_qall,"m184","C1",box["p2_c1lo"],box["p2_c1hi"],None)
del _qall
L+=verdict_lines("P2 F062-F184 ALL pointings (gauge)",res2all)
_m2=pd.read_parquet(f"{OUT}/matched_p2.parquet",columns=["f062","e062","f184","e184","ext184","C1"] if False else ["f062","e062","f184","e184","ext184"])
_m2["m184"]=_mag(_m2.f184.values); _m2["C1"]=_mag(_m2.f062.values)-_m2["m184"]
_m2["sn184"]=_m2.f184/_m2.e184; _m2["sn062"]=_m2.f062/_m2.e062
_e2=_m2[(_m2.ext184)&(_m2.sn184>=10)&(_m2.sn062>=10)&np.isfinite(_m2.C1)]
_t2=tiers(_e2.m184.values)
for lab in "ABC":
    _sel=(_t2==lab); _in2=(_e2.C1.values>=box["p2_c1lo"])&(_e2.C1.values<=box["p2_c1hi"]); L.append(f" P2 extended gauge tier{lab}: n={int((_sel&_in2).sum())} of {int(_sel.sum())} ext-clean")
del _m2,_e2
res2=count_block(q,"m184","C1",box["p2_c1lo"],box["p2_c1hi"],None)
L+=verdict_lines("P2 F062-F184 (all/restricted per box json)",res2)
pas2=q[(q.C1>=box["p2_c1lo"])&(q.C1<=box["p2_c1hi"])&np.isin(tiers(q.m184.values),["A","B"])].copy()
pas2["tier"]=tiers(pas2.m184.values); pas2["subfield"]="P2"
pas2.to_parquet(f"{OUT}/passers_p2.parquet",index=False)
L.append(f"P2 passers A/B stored={len(pas2)}")
rows=[]
for sub,res in [("P1",res1),("P2",res2),("P2ALL",res2all)]:
    for lab in "ABC":
        r=dict(res[lab]); r["subfield"]=sub; r["tier"]=lab; rows.append(r)
pd.DataFrame(rows).to_csv(f"{OUT}/counts.csv",index=False)
txt="\n".join(L); open(f"{OUT}/counts.txt","w").write(txt+"\n"); print(txt); print("DONE04")
