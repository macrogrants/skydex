import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Apply the FROZEN PN box (work/muse_lmcpn/RULES.md) to the parent sample and to
# SIMBAD-matched controls (PN positive; HII/Be*/Em*/WR contaminant rates).
# Controls: shifted IR boxes, blue mirror, shuffle x20, locus contamination.
# No box tuning after this runs.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcpn"
S=pd.read_parquet(f"{W}/parent_all.parquet")
print("parent rows",len(S),flush=True)
pts=np.c_[S.ra.to_numpy()*np.cos(np.radians(S.dec.to_numpy())),S.dec.to_numpy()]*3600
d,_=cKDTree(pts).query(pts,k=2); S["nn_as"]=d[:,1]
BLUE=(S.c062_158<=-0.90)&(S.c087_158<=-0.55)&(S.c106_158<=-0.40)&(S.c129_158<=-0.15)
def box(df,blue,ir213,ir184,nn):
    return (blue&(df.c158_213>=ir213)&(df.c158_184>=ir184)&
            ((df.c158_213-ir213)>=3*df.ec158_213)&((df.c158_184-ir184)>=3*df.ec158_184)&(nn>=1.2))
IR213=-0.45; IR184=-0.22
real=box(S,BLUE,IR213,IR184,S.nn_as)
print(f"REAL passers: {int(real.sum())}",flush=True)
rows=[dict(control="real",n=int(real.sum()))]
for name,sh in [("shift_red_+0.30",+0.30),("shift_blue_-0.30",-0.30),("shift_red_+0.15",+0.15),("shift_blue_-0.15",-0.15)]:
    n=int(box(S,BLUE,IR213+sh,IR184+sh,S.nn_as).sum()); rows.append(dict(control=name,n=n)); print(name,n,flush=True)
mir=BLUE&(S.c158_213<=-0.65)&(S.c158_184<=-0.35)
rows.append(dict(control="blue_mirror_ir",n=int(mir.sum()))); print("blue_mirror_ir",int(mir.sum()),flush=True)
print("blue parent (4 blue cuts)",int(BLUE.sum()),flush=True)
loc=BLUE&(S.c158_213>=IR213)&(S.c158_184>=IR184)
print(f"locus: blue parent {int(BLUE.sum())}, beyond IR thresholds (no signif/nn) {int(loc.sum())} = {float(loc.sum()/max(BLUE.sum(),1)):.4f}",flush=True)
rng=np.random.default_rng(20261212)
blueS=S[BLUE].copy(); print("shuffle base rows",len(blueS),flush=True)
sh_counts=[]
for it in range(20):
    B=blueS.copy()
    for col in ("f_f184","e_f184","f_f213","e_f213"):
        B[col]=B.groupby([B.det,(B.m_f158//1).astype(int)])[col].transform(lambda x: rng.permutation(x.to_numpy()))
    B["c158_184"]=B.m_f158-(31.4-2.5*np.log10(np.where(B.f_f184>0,B.f_f184,np.nan)))
    B["c158_213"]=B.m_f158-(31.4-2.5*np.log10(np.where(B.f_f213>0,B.f_f213,np.nan)))
    B["ec158_184"]=np.sqrt((1.0857*B.e_f158/B.f_f158)**2+(1.0857*B.e_f184/B.f_f184)**2)
    B["ec158_213"]=np.sqrt((1.0857*B.e_f158/B.f_f158)**2+(1.0857*B.e_f213/B.f_f213)**2)
    bblue=(B.c062_158<=-0.90)&(B.c087_158<=-0.55)&(B.c106_158<=-0.40)&(B.c129_158<=-0.15)
    sh_counts.append(int(box(B,bblue,IR213,IR184,B.nn_as).sum()))
print("shuffle x20",sh_counts,flush=True)
rows.append(dict(control="shuffle_mean",n=float(np.mean(sh_counts)))); rows.append(dict(control="shuffle_sd",n=float(np.std(sh_counts))))
rows.append(dict(control="locus_beyond_ir_n",n=int(loc.sum()))); rows.append(dict(control="blue_parent_n",n=int(BLUE.sum())))
pd.DataFrame(rows).to_csv(f"{W}/control_counts.csv",index=False)
P=S[real].copy()
P["sigmin_ir"]=np.minimum((P.c158_213-IR213)/P.ec158_213,(P.c158_184-IR184)/P.ec158_184)
sim=pd.read_csv(f"{W}/simbad_cone045.csv")
stree=cKDTree(np.c_[sim.ra.to_numpy()*np.cos(np.radians(sim.dec.to_numpy())),sim.dec.to_numpy()]*3600)
if len(P):
    sd,si=stree.query(np.c_[P.ra.to_numpy()*np.cos(np.radians(P.dec.to_numpy())),P.dec.to_numpy()]*3600,k=1)
    P["simbad_sep"]=sd; P["simbad_id"]=sim.main_id.to_numpy()[si]; P["simbad_otype"]=sim.otype.to_numpy()[si]
else:
    P["simbad_sep"]=np.nan; P["simbad_id"]=""; P["simbad_otype"]=""
P=P.sort_values("sigmin_ir",ascending=False)
P.to_csv(f"{W}/passers.csv",index=False)
print("passers with SIMBAD cone <2as:",int((P.simbad_sep<2).sum()) if len(P) else 0,flush=True)
if len(P): print(P[["ra","dec","det","m_f158","c062_158","c158_184","c158_213","sigmin_ir","simbad_id","simbad_otype","simbad_sep"]].head(30).to_string(),flush=True)
# --- staged recovery / contaminant rates through the identical box ---
M=pd.read_csv(f"{W}/simbad_matched.csv")
# nearest-parent nn (for in-parent controls, their matched parent row nn)
ptree=cKDTree(pts)
def ctrl_nn(r):
    if not (r.in_parent==True): return np.nan
    dd,ii=ptree.query([r.ra*np.cos(np.radians(r.dec))*3600,r.dec*3600],k=1)
    return float(S.nn_as.iloc[ii]) if dd<1.0 else np.nan
M["nn_as"]=[ctrl_nn(r) for _,r in M.iterrows()]
blueM=(M.c062_158<=-0.90)&(M.c087_158<=-0.55)&(M.c106_158<=-0.40)&(M.c129_158<=-0.15)
M["ec158_213"]=1.0857*np.sqrt(1/M.sn_f158**2+1/M.sn_f213**2)
M["ec158_184"]=1.0857*np.sqrt(1/M.sn_f158**2+1/M.sn_f184**2)
passcol=blueM&(M.c158_213>=IR213)&(M.c158_184>=IR184)&((M.c158_213-IR213)>=3*M.ec158_213)&((M.c158_184-IR184)>=3*M.ec158_184)
passfull=passcol&(M.in_parent==True)&(M.nn_as>=1.2)
M["pass_colour"]=passcol; M["pass_full"]=passfull
M.to_csv(f"{W}/simbad_matched_staged.csv",index=False)
rec=[]
for ot in ["PN","HII","Be*","Em*","WR"]:
    sub=M[M.otype==ot]
    den=sub[(sub.in1018==True)&sub.c062_158.notna()&sub.c158_213.notna()&sub.c158_184.notna()]
    okf=den[den.pass_full==True]; okc=den[den.pass_colour==True]
    rec.append(dict(otype=ot,n_cone_matched=int(len(sub)),n_in1018=int((sub.in1018==True).sum()),
                    n_with_colours=int(len(den)),n_in_parent=int((den.in_parent==True).sum()),
                    n_pass_colour=int(len(okc)),n_pass_full=int(len(okf)),
                    pass_full_ids=";".join(okf.main_id.astype(str)),pass_colour_ids=";".join(okc.main_id.astype(str))))
    print(f"RECOVERY {ot}: matched={len(sub)} in1018={int((sub.in1018==True).sum())} with_colours={len(den)} in_parent={int((den.in_parent==True).sum())} pass_colour={len(okc)} pass_full={len(okf)} ids={list(okf.main_id)}",flush=True)
pd.DataFrame(rec).to_csv(f"{W}/recovery_counts.csv",index=False)
print("done select")
