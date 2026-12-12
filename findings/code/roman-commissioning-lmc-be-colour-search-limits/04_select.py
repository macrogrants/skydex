import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Apply the FROZEN proxy box (work/muse_lmcbe/RULES.md) to the parent sample and to
# the SIMBAD-matched known controls. Controls: shifted colour boxes, blue mirror,
# magnitude-matched shuffle of the red filters. No box tuning after this runs.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
W="work/muse_lmcbe"
S=pd.read_parquet(f"{W}/parent_all.parquet")
print("parent rows",len(S),flush=True)
def cerr(a,b):
    ea=1.0857*S[f"e_{a}"]/S[f"f_{a}"]; eb=1.0857*S[f"e_{b}"]/S[f"f_{b}"]
    return np.sqrt(ea**2+eb**2)
S["ec062_158"]=cerr("f062","f158"); S["ec087_158"]=cerr("f087","f158"); S["ec106_158"]=cerr("f106","f158")
S["ec158_184"]=cerr("f158","f184"); S["ec158_213"]=cerr("f158","f213"); S["ec146_213"]=cerr("f146","f213")
pts=np.c_[S.ra.to_numpy()*np.cos(np.radians(S.dec.to_numpy())),S.dec.to_numpy()]*3600
d,_=cKDTree(pts).query(pts,k=2); S["nn_as"]=d[:,1]
def box(df, ir213, ir184, blue062):
    return ((df.c062_158<=blue062)&(df.c087_158<=0.0)&(df.c106_158<=0.0)&
            (df.c158_213>=ir213)&(df.c158_184>=ir184)&
            ((df.c158_213-ir213)>=3*df.ec158_213)&((df.c158_184-ir184)>=3*df.ec158_184)&
            (df.nn_as>=1.2))
# FROZEN thresholds, identical to RULES.md (checked at run time by eye against RULES)
BLUE062=0.0; IR213=-0.45; IR184=-0.22
real=box(S,IR213,IR184,BLUE062)
print(f"REAL passers (blue062<={BLUE062}, c158_213>={IR213}, c158_184>={IR184}, 3sigma, nn>=1.2): {int(real.sum())}",flush=True)
rows=[dict(control="real",n=int(real.sum()))]
for name,sh in [("shift_red_+0.30",+0.30),("shift_blue_-0.30",-0.30),("shift_red_+0.15",+0.15),("shift_blue_-0.15",-0.15)]:
    n=int(box(S,IR213+sh,IR184+sh,BLUE062).sum()); rows.append(dict(control=name,n=n)); print(name,n,flush=True)
mir=((S.c062_158<=BLUE062)&(S.c087_158<=0.0)&(S.c106_158<=0.0)&(S.c158_213<=-0.60)&(S.c158_184<=-0.45))
rows.append(dict(control="blue_mirror_ir",n=int(mir.sum()))); print("blue_mirror_ir",int(mir.sum()),flush=True)
rng=np.random.default_rng(20261212)
blue=S[(S.c062_158<=BLUE062)&(S.c087_158<=0.0)&(S.c106_158<=0.0)].copy()
print("blue parent for shuffle",len(blue),flush=True)
sh_counts=[]
for it in range(20):
    B=blue.copy()
    for col in ("f_f184","e_f184","f_f213","e_f213"):
        B[col]=B.groupby([B.det,(B.m_f158//1).astype(int)])[col].transform(lambda x: rng.permutation(x.to_numpy()))
    m158=31.4-2.5*np.log10(np.where(B.f_f158>0,B.f_f158,np.nan))
    B["c158_184"]=m158-(31.4-2.5*np.log10(np.where(B.f_f184>0,B.f_f184,np.nan)))
    B["c158_213"]=m158-(31.4-2.5*np.log10(np.where(B.f_f213>0,B.f_f213,np.nan)))
    B["ec158_184"]=np.sqrt((1.0857*B.e_f158/B.f_f158)**2+(1.0857*B.e_f184/B.f_f184)**2)
    B["ec158_213"]=np.sqrt((1.0857*B.e_f158/B.f_f158)**2+(1.0857*B.e_f213/B.f_f213)**2)
    sh_counts.append(int(box(B,IR213,IR184,BLUE062).sum()))
print("shuffle x20",sh_counts,flush=True)
rows.append(dict(control="shuffle_mean",n=float(np.mean(sh_counts)))); rows.append(dict(control="shuffle_sd",n=float(np.std(sh_counts))))
pd.DataFrame(rows).to_csv(f"{W}/control_counts.csv",index=False)
loc=(blue.c158_213>=IR213)&(blue.c158_184>=IR184)
print(f"locus: blue parent {len(blue)}, beyond IR thresholds (no signif/nn) {int(loc.sum())} = {loc.mean():.4f}",flush=True)
P=S[real].copy()
sim=pd.read_csv(f"{W}/simbad_matched.csv")
if len(P):
    ptsP=np.c_[P.ra.to_numpy()*np.cos(np.radians(P.dec.to_numpy())),P.dec.to_numpy()]*3600
    stree=cKDTree(np.c_[sim.ra.to_numpy()*np.cos(np.radians(sim.dec.to_numpy())),sim.dec.to_numpy()]*3600)
    sd,si=stree.query(ptsP,k=1); P["simbad_sep"]=sd; P["simbad_id"]=sim.main_id.to_numpy()[si]; P["simbad_otype"]=sim.otype.to_numpy()[si]
else:
    P["simbad_sep"]=np.nan; P["simbad_id"]=""; P["simbad_otype"]=""
P.to_csv(f"{W}/passers.csv",index=False)
print("passers with SIMBAD <2as:",int((P.simbad_sep<2).sum()) if len(P) else 0,flush=True)
if len(P): print(P[["ra","dec","det","m_f158","c062_158","c158_184","c158_213","simbad_id","simbad_otype","simbad_sep"]].to_string(),flush=True)
M=pd.read_csv(f"{W}/simbad_matched.csv")
M["ec158_213"]=1.0857*np.sqrt(1/M.sn_f158**2+1/M.sn_f213**2)
M["ec158_184"]=1.0857*np.sqrt(1/M.sn_f158**2+1/M.sn_f184**2)
rec=[]
for ot in ["Be*","Em*"]:
    sub=M[(M.otype==ot)&(M.in1018==True)]
    den=sub.dropna(subset=["c062_158","c158_213","c158_184"])
    ok=den[(den.c062_158<=BLUE062)&(den.c087_158<=0.0)&(den.c106_158<=0.0)&(den.c158_213>=IR213)&(den.c158_184>=IR184)&((den.c158_213-IR213)>=3*den.ec158_213)&((den.c158_184-IR184)>=3*den.ec158_184)]
    print(f"RECOVERY {ot}: in1018 matched={len(sub)} with colours={len(den)} pass_box={len(ok)} ids={list(ok.main_id)}",flush=True)
    rec.append(dict(otype=ot,n_matched_in1018=len(sub),n_with_colours=len(den),n_pass_box=len(ok),pass_ids=";".join(ok.main_id.astype(str))))
M.to_csv(f"{W}/simbad_matched_witherr.csv",index=False)
pd.DataFrame(rec).to_csv(f"{W}/recovery_counts.csv",index=False)
print("done select")
