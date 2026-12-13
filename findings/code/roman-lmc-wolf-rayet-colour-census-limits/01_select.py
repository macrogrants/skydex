import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Frozen WR colour census (RULES.md frozen 2026-12-13 before this script ran).
# Tiers U (unsaturated tail) and S (saturated-inclusive diagnostic) from lmcrgb
# matched_all (read-only). Controls: IR shifts, mirror, shuffle x20, locus,
# contaminant pass-through, SIMBAD WR* positive control (both flows).
import numpy as np, pandas as pd, json
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcwr"
assert open(f"{W}/RULES.md").read().find("frozen 2026-12-13")>=0, "RULES freeze marker missing"
# frozen box
B062,B087,B106=-0.50,-0.30,-0.20
IR213,IR184=-0.40,-0.20
cols=["det","sid","ra","dec","nn","sharp","ext","mean1018","magE1","magE2","sat1","sat2","n1","n2","common",
      "m_f062","m_f087","m_f106","m_f129","m_f158","m_f184","m_f213",
      "sn_f062","sn_f087","sn_f106","sn_f129","sn_f146","sn_f158","sn_f184","sn_f213"]
M=pd.read_parquet(f"{ROOT}/work/muse_lmcrgb/matched_all.parquet",columns=cols)
print("matched_all rows",len(M),flush=True)
for f in ["f062","f087","f106","f129","f158","f184","f213"]:
    pass
M["c062_158"]=M.m_f062-M.m_f158; M["c087_158"]=M.m_f087-M.m_f158; M["c106_158"]=M.m_f106-M.m_f158
M["c129_158"]=M.m_f129-M.m_f158; M["c158_184"]=M.m_f158-M.m_f184; M["c158_213"]=M.m_f158-M.m_f213
def emag(sn): return 1.0857362/np.where(np.asarray(sn)>0,np.asarray(sn,float),np.nan)
M["e158_213"]=np.sqrt(emag(M.sn_f158.values)**2+emag(M.sn_f213.values)**2)
M["e158_184"]=np.sqrt(emag(M.sn_f158.values)**2+emag(M.sn_f184.values)**2)
M["valid"]=M.common.values&(M.n1.values>=150)&(M.n2.values>=450)
M["both_unsat"]=(M.sat1.values<=0.2)&(M.sat2.values<=0.2)
fin=np.isfinite(M[["m_f062","m_f087","m_f106","m_f129","m_f158","m_f184","m_f213"]].values).all(axis=1)
qual=(M.valid.values&fin&(M.sn_f158.values>=10)&(M.sn_f062.values>=5)&(M.sn_f087.values>=5)&(M.sn_f106.values>=5)&(M.sn_f129.values>=5)&(M.sn_f184.values>=5)&(M.sn_f213.values>=5)&(M.sharp.values>=0.30)&(M.sharp.values<=1.30)&(M.ext.values==False)&(M.nn.values>=1.2))
def blue_mask(df,ir213=IR213,ir184=IR184):
    return (df.c062_158.values<=B062)&(df.c087_158.values<=B087)&(df.c106_158.values<=B106)
def box_mask(df,ir213=IR213,ir184=IR184):
    return blue_mask(df)&(df.c158_213.values>=ir213)&(df.c158_184.values>=ir184)&((df.c158_213.values-ir213)/df.e158_213.values>=3)&((df.c158_184.values-ir184)/df.e158_184.values>=3)
def mirror_mask(df):
    return blue_mask(df)&(df.c158_213.values<=-0.60)&(df.c158_184.values<=-0.45)
def colour_only(df):
    return blue_mask(df)&(df.c158_213.values>=IR213)&(df.c158_184.values>=IR184)
tiers={
 "U": M[qual&M.both_unsat.values&(M.m_f158.values>=18.0)&(M.m_f158.values<=23.0)].copy(),
 "S": M[qual&(M.m_f158.values>=13.0)&(M.m_f158.values<=23.0)].copy(),
}
summary={}
ctl_rows=[]; mag_rows=[]; passers={}
for name,T in tiers.items():
    print(f"Tier {name} parent {len(T)}",flush=True)
    bk=box_mask(T)
    bl=blue_mask(T)
    ironly=(T.c158_213.values>=IR213)&(T.c158_184.values>=IR184)
    row=dict(tier=name,n_parent=len(T),n_blue=int(bl.sum()),n_box=int(bk.sum()),
             n_colour_only=int(colour_only(T).sum()),n_mirror=int(mirror_mask(T).sum()),
             locus_blue_beyond_ir=int((bl&ironly).sum()),
             locus_frac_beyond_ir=float((bl&ironly).sum()/max(bl.sum(),1)),
             frac_both_unsat_parent=float(T.both_unsat.mean()))
    for d,lab in [(0.30,"shift_p030"),(0.15,"shift_p015"),(-0.15,"shift_m015"),(-0.30,"shift_m030")]:
        row[lab]=int(box_mask(T,IR213+d,IR184+d).sum())
    # shuffle x20 among blue subset
    B=T[bl].copy(); sh=[]
    rng0=np.random.default_rng(20261212)
    if len(B)>0:
        grp=(B.det.astype(str).values+"|"+np.floor(B.m_f158.values).astype(int).astype(str))
        un,codes=np.unique(grp,return_inverse=True)
        idx_by=[np.where(codes==k)[0] for k in range(len(un))]
        m184=B.m_f184.values.copy(); m213=B.m_f213.values.copy(); s184=B.sn_f184.values.copy(); s213=B.sn_f213.values.copy(); e184=B.e158_184.values.copy(); e213=B.e158_213.values.copy()
        # permuted errors: recompute from permuted sn and own sn158
        for it in range(20):
            rng=np.random.default_rng(20261212+it)
            p184=np.arange(len(B)); p213=np.arange(len(B))
            for idx in idx_by:
                if len(idx)>1:
                    p184[idx]=rng.permutation(idx); p213[idx]=rng.permutation(idx)
            c213p=B.m_f158.values-m213[p213]; c184p=B.m_f158.values-m184[p184]
            e213p=np.sqrt(emag(B.sn_f158.values)**2+emag(s213[p213])**2)
            e184p=np.sqrt(emag(B.sn_f158.values)**2+emag(s184[p184])**2)
            ok=(c213p>=IR213)&(c184p>=IR184)&((c213p-IR213)/e213p>=3)&((c184p-IR184)/e184p>=3)
            sh.append(int(ok.sum()))
    row["shuffle_mean"]=float(np.mean(sh)) if sh else 0.0
    row["shuffle_sd"]=float(np.std(sh)) if sh else 0.0
    row["shuffle_vals"]=";".join(str(x) for x in sh)
    ctl_rows.append(row); summary[name]=row
    print(row,flush=True)
    P=T[bk].copy()
    P["sig213"]=(P.c158_213-IR213)/P.e158_213; P["sig184"]=(P.c158_184-IR184)/P.e158_184
    P["sigmin"]=np.minimum(P.sig213,P.sig184)
    passers[name]=P
    # per-mag bins
    bins=np.arange(13.0,23.51,0.5)
    for lo,hi in zip(bins[:-1],bins[1:]):
        mm=(T.m_f158.values>=lo)&(T.m_f158.values<hi); n=int(mm.sum())
        if n==0 and name=="U": continue
        sub=T[mm]; bk2=box_mask(sub)
        mag_rows.append(dict(tier=name,lo=lo,hi=hi,n_parent=n,n_blue=int(blue_mask(sub).sum()),n_box=int(bk2.sum()),
                             frac_both_unsat=float(sub.both_unsat.mean()) if n else np.nan,
                             frac_box=float(bk2.mean()) if n else np.nan,
                             shift_p030=int(box_mask(sub,IR213+0.30,IR184+0.30).sum()),
                             shift_m030=int(box_mask(sub,IR213-0.30,IR184-0.30).sum()),
                             mirror=int(mirror_mask(sub).sum())))
pd.DataFrame(ctl_rows).to_csv(f"{W}/control_counts.csv",index=False)
pd.DataFrame(mag_rows).to_csv(f"{W}/counts_by_mag.csv",index=False)
keep=["det","sid","ra","dec","nn","sharp","ext","mean1018","sat1","sat2","both_unsat",
      "m_f062","m_f087","m_f106","m_f129","m_f158","m_f184","m_f213",
      "c062_158","c087_158","c106_158","c129_158","c158_184","c158_213","e158_184","e158_213",
      "sn_f062","sn_f087","sn_f106","sn_f129","sn_f158","sn_f184","sn_f213","sig213","sig184","sigmin"]
for name,P in passers.items():
    P.sort_values("sigmin",ascending=False).to_csv(f"{W}/passers_{name}.csv",index=False,columns=[c for c in keep if c in P.columns])
    print(f"passers {name} -> passers_{name}.csv n={len(P)}",flush=True)
# --- positive control: SIMBAD WR* cone2 in both flows ---
rec=[]
def eval_colour(df):
    # df has c*, e* columns; colour-only finite
    finm=np.isfinite(df[["c062_158","c087_158","c106_158","c158_184","c158_213"]].values).all(axis=1) if len(df) else np.array([],bool)
    co=colour_only(df) if len(df) else np.array([],bool)
    return finm,co
wr=pd.read_csv(f"{W}/simbad_wr_cone2.csv")
pts=np.c_[M.ra.values*np.cos(np.radians(M.dec.values)),M.dec.values]*3600.0
tree=cKDTree(pts)
q=np.c_[wr.ra.values*np.cos(np.radians(wr.dec.values)),wr.dec.values]*3600.0
sd,si=tree.query(q,k=1)
hits=wr[sd<1.0].copy()
minsep=float(sd.min()) if len(sd) else np.nan
rec.append(dict(flow="matched_all",sample="WR_cone2",n_cone=len(wr),n_matched_lt1as=int((sd<1).sum()),min_sep_as=minsep,
                n_colour_finite=0,n_colour_box=0,n_tierU=0,n_tierS=0,note="nearest matched_all row to HD35517 is 7.5as; see stepzero"))
if len(hits):
    H=M.iloc[si[sd<1.0]].reset_index(drop=True)
    finm,co=eval_colour(H)
    u=(H.valid.values&H.both_unsat.values&(H.m_f158.values>=18)&(H.m_f158.values<=23)); s=(H.valid.values&(H.m_f158.values>=13)&(H.m_f158.values<=23))
    rec[-1].update(n_colour_finite=int(finm.sum()),n_colour_box=int((co&finm).sum()),n_tierU=int((co&u).sum()),n_tierS=int((co&s).sum()))
# lmcbe flow
try:
    S=pd.read_parquet(f"{ROOT}/work/muse_lmcbe/sample_01001001_047.parquet")
    S1=S[S.in1018==True].reset_index(drop=True)
    for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]:
        S1[f"m_{f}"]=31.4-2.5*np.log10(np.where(S1[f"f_{f}"].values>0,S1[f"f_{f}"].values,np.nan))
        S1[f"sn_{f}"]=S1[f"f_{f}"].values/S1[f"e_{f}"].values
    S1["c062_158"]=S1.m_f062-S1.m_f158; S1["c087_158"]=S1.m_f087-S1.m_f158; S1["c106_158"]=S1.m_f106-S1.m_f158
    S1["c129_158"]=S1.m_f129-S1.m_f158; S1["c158_184"]=S1.m_f158-S1.m_f184; S1["c158_213"]=S1.m_f158-S1.m_f213
    S1["e158_213"]=np.sqrt(emag(S1.sn_f158.values)**2+emag(S1.sn_f213.values)**2)
    S1["e158_184"]=np.sqrt(emag(S1.sn_f158.values)**2+emag(S1.sn_f184.values)**2)
    pts1=np.c_[S1.ra.values*np.cos(np.radians(S1.dec.values)),S1.dec.values]*3600.0
    sd1,si1=cKDTree(pts1).query(q,k=1)
    H=S1.iloc[si1[sd1<1.0]].reset_index(drop=True)
    finm,co=eval_colour(H) if len(H) else (np.array([],bool),np.array([],bool))
    # tiers in this flow proxied by mag range only (no sat flag there)
    u=(H.m_f158.values>=18)&(H.m_f158.values<=23) if len(H) else np.array([],bool)
    s=(H.m_f158.values>=13)&(H.m_f158.values<=23) if len(H) else np.array([],bool)
    row=dict(flow="lmcbe_in1018",sample="WR_cone2",n_cone=len(wr),n_matched_lt1as=int((sd1<1).sum()),min_sep_as=float(sd1.min()) if len(sd1) else np.nan,
             n_colour_finite=int(finm.sum()) if len(H) else 0,n_colour_box=int((co&finm).sum()) if len(H) else 0,
             n_tierU=int((co&u).sum()) if len(H) else 0,n_tierS=int((co&s).sum()) if len(H) else 0,
             note="HD35517 only; nearest-row fluxes fragmented (no F158/F213), mag-range proxy tiers (no sat flag in this flow)")
    rec.append(row)
    if len(H):
        det=H[["ra","dec","m_f062","m_f087","m_f106","m_f129","m_f146","m_f158","m_f184","m_f213","c062_158","c158_184","c158_213"]].copy()
        det.to_csv(f"{W}/wr_control_lmcbeflow.csv",index=False)
        print("WR lmcbe-flow matched rows:\n",det.to_string(index=False),flush=True)
except Exception as ex:
    print("lmcbe flow WR control failed",type(ex).__name__,ex,flush=True)
    rec.append(dict(flow="lmcbe_in1018",sample="WR_cone2",n_cone=len(wr),n_matched_lt1as=-1,min_sep_as=np.nan,n_colour_finite=0,n_colour_box=0,n_tierU=0,n_tierS=0,note=f"FAILED {ex!r}"))
# contaminants cone045 matched_all
try:
    sim=pd.read_csv(f"{W}/simbad_cone045_matched.csv")
    # re-derive colours/e from M rows via sidx (same M order as stepzero)
    H=M.iloc[sim.sidx.values].reset_index(drop=True)
    finm,co=eval_colour(H)
    qualH=(np.isfinite(H.m_f158.values)&(H.sn_f158.values>=10))
    cont=[]
    for ot,g in sim.groupby("otype"):
        idx=g.index.values; pos=[list(sim.index).index(i) for i in idx]
        # sim index is 0..n-1 after read_csv in groupby order preserved by position in H (built in sim order)
        sub=H.iloc[pos]
        f2,c2=eval_colour(sub)
        cont.append(dict(otype=ot,n_matched=len(sub),n_colour_finite=int(f2.sum()),n_colour_box=int((c2&f2).sum()),
                         frac_box_of_finite=float((c2&f2).sum()/max(f2.sum(),1))))
    pd.DataFrame(cont).to_csv(f"{W}/contaminant_rates.csv",index=False)
    print("contaminants:\n",pd.DataFrame(cont).to_string(index=False),flush=True)
except Exception as ex:
    print("contaminant rates failed",type(ex).__name__,ex,flush=True)
pd.DataFrame(rec).to_csv(f"{W}/recovery_counts.csv",index=False)
print(pd.DataFrame(rec).to_string(index=False),flush=True)
json.dump(summary,open(f"{W}/select_summary.json","w"),indent=1,default=str)
print("done 01_select",flush=True)
