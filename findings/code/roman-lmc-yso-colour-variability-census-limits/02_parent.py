import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Build parent samples and calibration aggregates. NO colour box is applied
# here. Box thresholds are frozen in RULES.md after this calibration.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcyso"
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
ep=pd.read_parquet(f"{ROOT}/work/muse_lmcmira/epochs_all.parquet")
col=pd.read_parquet(f"{ROOT}/work/lmcvar/colors.parquet")
sncols=["det","sid","m_f146"]+[f"sn_{f}" for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]]+[f"n_{f}" for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]]
ep=ep.merge(col[sncols],on=["det","sid"],how="left",suffixes=("","_c"))
FILTS=["f062","f087","f106","f129","f146","f158","f184","f213"]
for a,b in [("f158","f184"),("f158","f213"),("f106","f213"),("f129","f213"),("f146","f158")]:
    ep[f"c{a[1:]}_{b[1:]}"]=ep[f"m_{a}"].values-ep[f"m_{b}"].values
for f in FILTS:
    ep[f"sig_{f}"]=1.0857/np.maximum(ep[f"sn_{f}"].values,1e-6)
def cerr(a,b): return np.sqrt(ep[f"sig_{a}"].values**2+ep[f"sig_{b}"].values**2)
ep["ec158_213"]=cerr("f158","f213"); ep["ec158_184"]=cerr("f158","f184")
ep["ec106_158"]=cerr("f106","f158"); ep["ec129_158"]=cerr("f129","f158"); ep["ec062_158"]=cerr("f062","f158")
common=np.isfinite(ep.mean1018.values)&np.isfinite(ep.magE1.values)&np.isfinite(ep.magE2.values)
valid=common&(ep.n1.values>=150)&(ep.n2.values>=450)
finite=np.isfinite(ep.m_f106.values)&np.isfinite(ep.m_f129.values)&np.isfinite(ep.m_f158.values)&np.isfinite(ep.m_f184.values)&np.isfinite(ep.m_f213.values)
sn10=(ep.sn_f106.values>=10)&(ep.sn_f129.values>=10)&(ep.sn_f158.values>=10)&(ep.sn_f184.values>=10)&(ep.sn_f213.values>=10)
sharpok=(ep.sharp.values>=0.35)&(ep.sharp.values<=1.10)
parentS=valid&finite&sn10&sharpok
satok=(ep.sat1.values<=0.2)&(ep.sat2.values<=0.2)
parentU=parentS&satok&(ep.m_f158.values>=18.0)&(ep.m_f158.values<=23.0)
ep["in_parentS"]=parentS; ep["in_parentU"]=parentU; ep["common_valid"]=valid
p(f"joined={len(ep)} common_valid={int(valid.sum())} parentS={int(parentS.sum())} parentU={int(parentU.sum())}")
cols=["c062_158","c087_158","c106_158","c129_158","c158_184","c158_213","c106_213"]
qs=[0.01,0.05,0.16,0.5,0.84,0.95,0.99]
rows=[]
for tier,mask in [("U",parentU),("S",parentS)]:
    sub=ep[mask]
    for c in cols:
        v=sub[c].dropna(); row=dict(tier=tier,colour=c,n=len(v))
        for q in qs: row[f"p{int(q*1000):03d}"]=float(v.quantile(q))
        rows.append(row); p(f"tier{tier} {c} n={len(v)} "+" ".join(f"p{int(q*1000):03d}={row[fchr(112)+str(int(q*1000))]:+.3f}" if False else f"q{q}={float(v.quantile(q)):+.3f}" for q in qs))
pd.DataFrame(rows).to_csv(f"{W}/locus_percentiles.csv",index=False)
keep=["det","sid","ra","dec","x","y","nn","sharp","ext","magE0","magE1","magE2","magE1ap","magE2ap","n1","n2","sat1","sat2","mean1018","common_valid","in_parentS","in_parentU"]+[f"m_{f}" for f in FILTS]+[f"sn_{f}" for f in FILTS]+cols+["ec158_213","ec158_184","ec106_158","ec129_158","ec062_158"]
ep[parentS][keep].to_parquet(f"{W}/parentS.parquet",index=False)
p(f"wrote parentS.parquet rows={int(parentS.sum())}")
# SIMBAD matched calibration quantiles (no box)
def match_quantiles(conefile,label,otypes):
    sim=pd.read_csv(f"{W}/{conefile}"); p(f"{label} cone rows={len(sim)} {sim.otype.value_counts().to_dict() if len(sim) else {}}")
    if len(sim)==0: return
    tree=cKDTree(unit(ep.ra.values,ep.dec.values)); rad1=2*np.sin(np.radians(1.0/3600)/2)
    d,j=tree.query(unit(sim.ra.values,sim.dec.values),distance_upper_bound=rad1); ok=np.isfinite(d)
    sim=sim[ok].copy(); sim["sep_as"]=np.degrees(2*np.arcsin(np.minimum(d[ok]/2,1)))*3600; sim["sidx"]=j[ok]
    hit=ep.iloc[sim.sidx.values].reset_index(drop=True)
    for c in ["m_f158","mean1018","sat1","sat2","in_parentS","in_parentU","common_valid"]+cols:
        sim[c]=hit[c].to_numpy() if c in hit else np.nan
    sim.to_csv(f"{W}/simbad_matched_{label}.csv",index=False)
    rows2=[]
    for ot in otypes:
        g=sim[sim.otype==ot]
        if len(g)==0: continue
        fin=np.isfinite(g.c158_213.values)&np.isfinite(g.c106_158.values)
        r=dict(otype=ot,n_matched=len(g),n_commonvalid=int(np.nansum(g.common_valid.values>0)) if len(g) else 0,
               n_parentS=int(np.sum(g.in_parentS.values==True)),n_parentU=int(np.sum(g.in_parentU.values==True)),n_colourfinite=int(fin.sum()))
        for c in ["m_f158","c106_158","c129_158","c158_184","c158_213","c062_158"]:
            v=g[c].values[np.isfinite(g[c].values)]
            r[f"{c}_med"]=float(np.median(v)) if len(v) else np.nan
            r[f"{c}_q25"]=float(np.quantile(v,0.25)) if len(v) else np.nan
            r[f"{c}_q75"]=float(np.quantile(v,0.75)) if len(v) else np.nan
        rows2.append(r)
        p(f" {label} {ot}: matched={len(g)} parentS={r[chr(110)+chr(95)+chr(112)+chr(97)+chr(114)+chr(101)+chr(110)+chr(116)+chr(83)]} parentU={r[chr(110)+chr(95)+chr(112)+chr(97)+chr(114)+chr(101)+chr(110)+chr(116)+chr(85)]} colourfinite={r[chr(110)+chr(95)+chr(99)+chr(111)+chr(108)+chr(111)+chr(117)+chr(114)+chr(102)+chr(105)+chr(110)+chr(105)+chr(116)+chr(101)]} med_m158={r[chr(109)+chr(95)+chr(102)+chr(49)+chr(53)+chr(56)+chr(95)+chr(109)+chr(101)+chr(100)]:.2f} med_c106={r[chr(99)+chr(49)+chr(48)+chr(54)+chr(95)+chr(49)+chr(53)+chr(56)+chr(95)+chr(109)+chr(101)+chr(100)]:+.2f} med_c158_213={r[chr(99)+chr(49)+chr(53)+chr(56)+chr(95)+chr(50)+chr(49)+chr(51)+chr(95)+chr(109)+chr(101)+chr(100)]:+.2f} med_c158_184={r[chr(99)+chr(49)+chr(53)+chr(56)+chr(95)+chr(49)+chr(56)+chr(52)+chr(95)+chr(109)+chr(101)+chr(100)]:+.2f}")
    pd.DataFrame(rows2).to_csv(f"{W}/simbad_quantiles_{label}.csv",index=False)
match_quantiles("simbad_cone060.csv","cone060",["Y*O","Y*?","TT*","Or*","Be*","Em*","PN","HII","WR*","C*","Ab*"])
match_quantiles("simbad_yso_cone2deg.csv","yso2deg",["Y*O","Y*?","Or*"])
# ext contaminant quantiles on parentS sky positions (aggregates only)
ext=pd.read_parquet(f"{ROOT}/work/lmcvar/ext/ext_all.parquet")
subS=ep[parentS].reset_index(drop=True)
tree=cKDTree(unit(subS.ra.values,subS.dec.values)); rad1=2*np.sin(np.radians(1.0/3600)/2)
groups={
 "OGLE3_OSARG_RGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG RGB",na=False)],
 "OGLE3_Mira": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("Mira",na=False)],
 "OGLE3_SRV": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("SRV",na=False)],
 "Gaia_LPV": ext[(ext.cat=="GaiaDR3var")&(ext.vtype=="LPV")],
 "OGLE4_RRLYR_neg": ext[(ext.cat=="OGLE4")&ext.vtype.str.contains("rrlyr",na=False)],
}
rows3=[]
for lab,g in groups.items():
    if len(g)==0: continue
    d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad1); ok=np.isfinite(d)
    m=subS.iloc[j[ok]]
    r=dict(group=lab,ext_n=len(g),matched_parentS=int(ok.sum()))
    for c in ["m_f158","c106_158","c158_213","c158_184"]:
        v=m[c].values[np.isfinite(m[c].values)]; r[f"{c}_med"]=float(np.median(v)) if len(v) else np.nan
    rows3.append(r); p(f"ext {lab}: ext={len(g)} matchedS={int(ok.sum())} med_m158={r[chr(109)+chr(95)+chr(102)+chr(49)+chr(53)+chr(56)+chr(95)+chr(109)+chr(101)+chr(100)]:.2f} med_c106={r[chr(99)+chr(49)+chr(48)+chr(54)+chr(95)+chr(49)+chr(53)+chr(56)+chr(95)+chr(109)+chr(101)+chr(100)]:+.2f} med_c158_213={r[chr(99)+chr(49)+chr(53)+chr(56)+chr(95)+chr(50)+chr(49)+chr(49)+chr(51)+chr(95)+chr(109)+chr(101)+chr(100)]:+.2f}" if False else f"ext {lab}: ext={len(g)} matchedS={int(ok.sum())} med_m158={r.get(chr(109)+chr(95)+chr(102)+chr(49)+chr(53)+chr(56)+chr(95)+chr(109)+chr(101)+chr(100),float(chr(110)+chr(97)+chr(110))):.2f}")
pd.DataFrame(rows3).to_csv(f"{W}/ext_quantiles.csv",index=False)
open(f"{W}/02_parent.log.txt","w").write("\n".join(L)+"\n")
print("DONE02 parent calibration, no box applied")
