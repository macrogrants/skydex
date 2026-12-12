import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
Q=pd.read_csv('work/muse_galaxypairs/pixel_quant.csv')
P=pd.read_parquet('work/muse_photoz/sample_photoz.parquet').set_index('sid')
SYS=pd.read_csv('work/muse_galaxypairs/systems_deduped.csv')
df=pd.read_parquet('work/muse_galaxypairs/pairs_P21.parquet')
prim=df[(df.theta>=1.5)&(df.theta<=20)&(df.dzU<=2)&(df.rproj_kpc<=100)].copy()
# dedupe rep map
mask=(P.z_phot>=0.06)&(P.z_phot<=0.49)&(P.m_f158<=21)&(P.ncol>=3)&(~P.is_outlier.fillna(False))
T=P[mask]
parent={}
def find(x):
    parent.setdefault(x,x)
    while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
    return x
def union(a,b):
    ra,rb=find(a),find(b)
    if ra!=rb: parent[max(ra,rb)]=min(ra,rb)
for a,b in zip(df[df.theta<0.5].sid_i,df[df.theta<0.5].sid_j): union(int(a),int(b))
rep={int(s):find(int(s)) for s in T.index.values}
prim['ri']=[rep[int(s)] for s in prim.sid_i]; prim['rj']=[rep[int(s)] for s in prim.sid_j]
prim=prim[prim.ri!=prim.rj].drop_duplicates(subset=['ri','rj'],keep='first')
# visual verdicts recorded after viewing stamps/sysNN.png and zoom_sysNN.png (2026-12-12)
visual={
0:("FAIL-ARTEFACT","both crosses in halo/spikes of saturated bright star at top of stamp; no distinct galaxy at either cross (member 1309325 quant SNR 2.9)"),
11:("AMBIGUOUS","zoom: distinct galaxies present for min pair, but 1498895 peak offset 3.6px exceeds frozen 3px criterion"),
}
def sys_verdict(si):
    if si in visual: return visual[si]
    return ("PASS-DISTINCT","two distinct extended galaxies at catalogue crosses in F158+F106 (zoom panel for group systems); no split/artefact at crosses")
interacting={1:"faint shared halo/connecting light between the two galaxies (interacting-suspect subflag)"}
rows=[]
sysrows=[]
for si in range(40):
    mem=[int(x) for x in str(SYS.iloc[si].members).split(';')]
    sub=prim[(prim.ri.isin(mem))&(prim.rj.isin(mem))].sort_values('theta')
    r=sub.iloc[0]; a=P.loc[int(r.ri)]; b=P.loc[int(r.rj)]
    verdict,note=sys_verdict(si)
    dc1=abs(float(a.c129_158)-float(b.c129_158)) if np.isfinite(a.c129_158) and np.isfinite(b.c129_158) else np.nan
    dc2=abs(float(a.c106_129)-float(b.c106_129)) if np.isfinite(a.c106_129) and np.isfinite(b.c106_129) else np.nan
    proj="PROJECTION-SUSPECT(colour)" if (np.isfinite(dc1) and dc1>0.5) or (np.isfinite(dc2) and dc2>0.5) else ""
    multi="multi-member system; verdict applies to closest pair, other members noted in stamp" if len(mem)>2 else ""
    sysrows.append(dict(sysidx=si,members=';'.join(map(str,mem)),n_members=len(mem),minpair=f"{int(r.ri)}-{int(r.rj)}",theta=float(r.theta),rproj_kpc=float(r.rproj_kpc),dzU=float(r.dzU),zmean=float(r.zmean),verdict=verdict,note=note,interacting_note=interacting.get(si,""),colour_flag=proj,dcol_129_158=dc1,dcol_106_129=dc2,companion_note=multi))
    for s in mem:
        pr=P.loc[s]; q=Q[(Q.sysidx==si)&(Q.sid==s)]
        rows.append(dict(sysidx=si,sid=s,ra=float(pr.ra),dec=float(pr.dec),cell=pr.cell,m_f158=float(pr.m_f158),z_phot=float(pr.z_phot),ncov_f158=float(pr.ncov_f158),single_visit=bool(pr.single_visit),latent_applicability=("NOT_APPLICABLE multi-visit ncov>=2" if float(pr.ncov_f158)>=2 else "NOT_CHECKED single-visit member (ncov<2)"),peak_offset_px=float(q.peak_offset_px.iloc[0]) if len(q) else np.nan,aperture_snr_r5=float(q.aperture_snr_r5.iloc[0]) if len(q) else np.nan,verdict_system=verdict))
V=pd.DataFrame(rows); S=pd.DataFrame(sysrows)
V.to_csv('work/muse_galaxypairs/pixel_verdicts.csv',index=False)
S.to_csv('work/muse_galaxypairs/system_verdicts.csv',index=False)
print(S.verdict.value_counts().to_dict())
print(S.to_string(index=False))
print('colour flags', (S.colour_flag!="").sum()); print(S[S.colour_flag!=""].to_string(index=False))
print('single-visit members',int(V.single_visit.sum()),'of',len(V))
