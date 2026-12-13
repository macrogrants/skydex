import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Parent samples + calibration aggregates ONLY (no extreme box applied).
# TierP = claimable unsaturated primary; TierS = saturated-inclusive diagnostic.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmc213excess"
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
df=pd.read_parquet(f"{ROOT}/work/muse_lmcrgb/matched_all.parquet")
for a,b in [("f158","f184"),("f158","f213"),("f106","f213"),("f129","f213"),("f106","f158"),("f129","f158"),("f062","f158"),("f087","f158")]:
    df[f"c{a[1:]}_{b[1:]}"]=df[f"m_{a}"].values-df[f"m_{b}"].values
for f in ["f062","f087","f106","f129","f158","f184","f213"]:
    df[f"sig_{f}"]=1.0857/np.maximum(df[f"sn_{f}"].values,1e-6)
df["ec158_213"]=np.sqrt(df.sig_f158.values**2+df.sig_f213.values**2)
df["ec158_184"]=np.sqrt(df.sig_f158.values**2+df.sig_f184.values**2)
df["ec106_213"]=np.sqrt(df.sig_f106.values**2+df.sig_f213.values**2)
valid=np.isfinite(df.mean1018.values)&(df.n1.values>=150)&(df.n2.values>=450)
finite=np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)&np.isfinite(df.m_f184.values)&np.isfinite(df.m_f213.values)
sn10=(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)&(df.sn_f184.values>=10)&(df.sn_f213.values>=10)
sharpok=(df.sharp.values>=0.35)&(df.sharp.values<=1.10)
parentS=valid&finite&sn10&sharpok
satok=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
parentP=parentS&satok&(df.m_f158.values>=18.0)&(df.m_f158.values<=23.0)
df["in_parentS"]=parentS; df["in_parentP"]=parentP; df["common_valid"]=valid
p(f"matched={len(df)} common_valid={int(valid.sum())} parentS={int(parentS.sum())} parentP={int(parentP.sum())}")
cols=["c062_158","c087_158","c106_158","c129_158","c158_184","c158_213","c106_213","c129_213"]
qs=[0.01,0.05,0.16,0.5,0.84,0.95,0.99,0.999,0.9999]
rows=[]
for tier,mask in [("P",parentP),("S",parentS)]:
    sub=df[mask]
    for c in cols:
        v=sub[c].dropna(); row=dict(tier=tier,colour=c,n=len(v))
        for q in qs: row[f"q{q:g}"]=float(v.quantile(q))
        rows.append(row); p(f"tier{tier} {c} n={len(v)} "+" ".join(f"q{q:g}={row[format(q,chr(103)) if False else chr(113)+format(q,chr(103))]:+.3f}" for q in qs))
pd.DataFrame(rows).to_csv(f"{W}/locus_percentiles.csv",index=False)
keep=["det","sid","ra","dec","x","y","nn","sharp","ext","mean1018","magE1","magE2","n1","n2","sat1","sat2","common_valid","in_parentS","in_parentP"]+[f"m_{f}" for f in ["f062","f087","f106","f129","f158","f184","f213"]]+[f"sn_{f}" for f in ["f062","f087","f106","f129","f158","f184","f213"]]+cols+["c158_213","ec158_213","ec158_184","ec106_213"]
keep=list(dict.fromkeys(keep))
df[parentS][keep].to_parquet(f"{W}/parentS.parquet",index=False)
p(f"wrote parentS.parquet rows={int(parentS.sum())}")
def match_quantiles(conefile,label,otypes):
    try: sim=pd.read_csv(f"{W}/{conefile}")
    except Exception as ex: p(f"{label} cone read failed {ex!r}"); return
    p(f"{label} cone rows={len(sim)}")
    if len(sim)==0: return
    tree=cKDTree(unit(df.ra.values,df.dec.values)); rad1=2*np.sin(np.radians(1.0/3600)/2)
    d,j=tree.query(unit(sim.ra.values,sim.dec.values),distance_upper_bound=rad1); ok=np.isfinite(d)
    sim=sim[ok].copy(); sim["sep_as"]=np.degrees(2*np.arcsin(np.minimum(d[ok]/2,1)))*3600; sim["sidx"]=j[ok]
    hit=df.iloc[sim.sidx.values].reset_index(drop=True)
    for c in ["m_f158","mean1018","sat1","sat2","in_parentS","in_parentP","common_valid"]+cols:
        sim[c]=hit[c].to_numpy() if c in hit else np.nan
    sim.to_csv(f"{W}/simbad_matched_{label}.csv",index=False)
    rows2=[]
    for ot in otypes:
        g=sim[sim.otype==ot]
        if len(g)==0: continue
        fin=np.isfinite(g.c158_213.values)&np.isfinite(g.c106_158.values)
        r=dict(otype=ot,n_matched=len(g),n_parentS=int(np.sum(g.in_parentS.values==True)),n_parentP=int(np.sum(g.in_parentP.values==True)),n_colourfinite=int(fin.sum()))
        for c in ["m_f158","c106_158","c129_158","c158_184","c158_213"]:
            v=g[c].values[np.isfinite(g[c].values)]
            r[c+"_med"]=float(np.median(v)) if len(v) else np.nan
            r[c+"_q25"]=float(np.quantile(v,0.25)) if len(v) else np.nan
            r[c+"_q75"]=float(np.quantile(v,0.75)) if len(v) else np.nan
        rows2.append(r)
        p(f" {label} {ot}: matched={len(g)} parentS={r[chr(110)+chr(95)+chr(112)+chr(97)+chr(114)+chr(101)+chr(110)+chr(116)+chr(83)]} parentP={r[chr(110)+chr(95)+chr(112)+chr(97)+chr(114)+chr(101)+chr(110)+chr(116)+chr(80)]} med_m158={r[chr(109)+chr(95)+chr(102)+chr(49)+chr(53)+chr(56)+chr(95)+chr(109)+chr(101)+chr(100)]:.2f} med_c158213={r[chr(99)+chr(49)+chr(53)+chr(56)+chr(95)+chr(50)+chr(49)+chr(51)+chr(95)+chr(109)+chr(101)+chr(100)]:+.2f}")
    pd.DataFrame(rows2).to_csv(f"{W}/simbad_quantiles_{label}.csv",index=False)
match_quantiles("simbad_cone060_all.csv","cone060all",["Y*O","Y*?","TT*","Or*","C*","Mi*","SR*","Be*","Em*","PN","HII","WR*","Ab*","M*"])
match_quantiles("simbad_cone2deg_red.csv","cone2degred",["Y*O","Y*?","TT*","Or*","C*","Mi*","Be*","Em*","PN","HII","WR*","Ab*"])
ext=pd.read_parquet(f"{ROOT}/work/lmcvar/ext/ext_all.parquet")
subS=df[parentS].reset_index(drop=True)
tree=cKDTree(unit(subS.ra.values,subS.dec.values)); rad1=2*np.sin(np.radians(1.0/3600)/2)
groups={
 "OGLE3_OSARG_RGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG RGB",na=False)],
 "OGLE3_OSARG_AGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG AGB",na=False)],
 "OGLE3_Mira": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("Mira",na=False)],
 "OGLE3_SRV": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("SRV",na=False)],
 "Gaia_LPV": ext[(ext.cat=="GaiaDR3var")&(ext.vtype=="LPV")],
 "VMC_all": ext[ext.cat=="VMC"],
 "VSX_all": ext[ext.cat=="VSX"],
 "OGLE4_all": ext[ext.cat=="OGLE4"],
 "OGLE4_RRLYR_neg": ext[(ext.cat=="OGLE4")&ext.vtype.str.contains("rrlyr",na=False)],
}
rows3=[]
for lab,g in groups.items():
    if len(g)==0: continue
    d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad1); ok=np.isfinite(d)
    m=subS.iloc[j[ok]]
    r=dict(group=lab,ext_n=len(g),matched_parentS=int(ok.sum()),matched_parentP=int(np.sum(m.in_parentP.values==True)) if len(m) else 0)
    for c in ["m_f158","c106_158","c158_213","c158_184"]:
        v=m[c].values[np.isfinite(m[c].values)]; r[c+"_med"]=float(np.median(v)) if len(v) else np.nan
    rows3.append(r); p(f"ext {lab}: ext={len(g)} matchedS={int(ok.sum())} matchedP={r[chr(109)+chr(97)+chr(116)+chr(99)+chr(104)+chr(101)+chr(100)+chr(95)+chr(112)+chr(97)+chr(114)+chr(101)+chr(110)+chr(116)+chr(80)]} med_c158213={r[chr(99)+chr(49)+chr(53)+chr(56)+chr(95)+chr(50)+chr(49)+chr(51)+chr(95)+chr(109)+chr(101)+chr(100)]:+.2f}")
pd.DataFrame(rows3).to_csv(f"{W}/ext_quantiles.csv",index=False)
open(f"{W}/02_parent.log.txt","w").write("\n".join(L)+"\n")
print("DONE02 parent calibration, no box applied")
