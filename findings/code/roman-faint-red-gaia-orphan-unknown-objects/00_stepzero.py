import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero ONLY: build faint-tier parent point-like samples (no Gaia matching,
# no orphan selection), save parents, print colour-percentile aggregates.
# Parent cuts are the ones that will be frozen in RULES.md after this run.
import sys, glob, warnings, json
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

def ab(fl): return 31.4-2.5*np.log10(np.where(fl>0,fl,np.nan))
def pct(s):
    s=pd.Series(s).dropna()
    if len(s)==0: return {}
    q=[0.5,1,2,5,25,50,75,95,98,99,99.5]
    return {f"p{v:g}": round(float(s.quantile(v/100)),4) for v in q}

rows=[]; guides=[]
# --- 1049 / 1062 from pm roman_master (read-only) ---
for prog, src in [("1049","work/pm/cosmos/roman_master.parquet"),
                  ("1062","work/pm/edfs1062/roman_master.parquet")]:
    M=pd.read_parquet(src)
    filts=[c[4:] for c in M.columns if c.startswith("mag_") and c[4:] in ("f062","f087","f106","f129","f158","f184","f213")]
    cols=["rid","ra","dec","mjd","nexp","nep","sharp","ext","fwhm","ell","nn","edge_med"]
    for f in filts:
        for c in [f"mag_{f}",f"sn_{f}",f"n_{f}"]:
            if c in M: cols.append(c)
    M=M[cols].copy(); M["prog"]=prog
    pt=(M.ext<=0.5)&M.sharp.between(0.5,1.1)
    faint=(M.mag_f158>20.0)&(M.mag_f158<=23.0)&(M.sn_f158>=10)&(M.nep>=2)&np.isfinite(M.ra)&np.isfinite(M.dec)
    S=M[pt&faint].copy()
    S["c062_158"]=S.mag_f062-S.mag_f158 if "mag_f062" in S else np.nan
    if "mag_f106" in S: S["c106_184"]=S.mag_f106-S.mag_f184
    if "mag_f106" in S: S["c106_158"]=S.mag_f106-S.mag_f158
    if "mag_f184" in S: S["c158_184"]=S.mag_f158-S.mag_f184
    S.to_parquet(f"work/muse_romanredorphan/parent_{prog}.parquet",index=False)
    print(prog,"master",len(M),"parent faint pointlike",len(S),flush=True)
    print(" filters",filts,flush=True)
    for c in ["c062_158","c106_184","c106_158","c158_184"]:
        if c in S:
            sub=S[S[c].notna()]
            # require colour sn>=5 where available for percentile calc
            print(" ",c,"n",len(sub),pct(sub[c]),flush=True)
            rows.append(dict(field=prog,colour=c,n=len(sub),**pct(sub[c])))
    rows.append(dict(field=prog,colour="MAGBINS",n=len(S),
                     **{f"n{lo}-{hi}": int(((S.mag_f158>lo)&(S.mag_f158<=hi)).sum()) for lo,hi in [(20,21),(21,22),(22,23)]}))
    print(" magbins",rows[-1],flush=True)

# --- 1084 from cached L3 sky-cell cats (read-only), faint pre-cut mag<=23.5 ---
prog="1084"
files=sorted(glob.glob("work/highz/cat/1084/*.parquet"))
print("1084 files",len(files),flush=True)
cols=["ra","dec","psf_flux","psf_flux_err","sharpness","ellipticity","fwhm","is_extended","filt","visit"]
parts=[]
flim=10**((31.4-23.5)/2.5)
for i,f in enumerate(files):
    try: d=pd.read_parquet(f,columns=cols)
    except Exception as e: print("skip",f,e); continue
    d=d[np.isfinite(d.psf_flux)&(d.psf_flux>=flim)]
    if len(d): parts.append(d)
    if i%400==0: print(" file",i,flush=True)
D=pd.concat(parts,ignore_index=True); del parts
D["filt"]=D["filt"].astype(str).str.lower()
print("1084 faint-pre rows",len(D),D.filt.value_counts().to_dict(),flush=True)
Dn=D[D.filt=="f158"].copy()
dec0=np.radians(np.median(Dn.dec.values))
xy=np.column_stack([Dn.ra.values*np.cos(dec0),Dn.dec.values])
pr=cKDTree(xy).query_pairs(0.6/3600.0,output_type="ndarray")
g=coo_matrix((np.ones(len(pr),np.int8),(pr[:,0],pr[:,1])),shape=(len(Dn),len(Dn)))
Dn["lab"]=connected_components(g,directed=False)[1]; del pr,g,xy
Dn["mag"]=ab(Dn.psf_flux.values); Dn["sn"]=Dn.psf_flux.values/Dn.psf_flux_err.values
agg=Dn.groupby("lab").agg(ra=("ra","median"),dec=("dec","median"),mag_f158=("mag","median"),
    sn_f158=("sn","median"),sharp=("sharpness","median"),ell=("ellipticity","median"),
    fwhm=("fwhm","median"),ext=("is_extended","mean"),n158=("mag","size"),nvis=("visit","nunique")).reset_index()
agg["prog"]=prog; agg["rid"]=agg["lab"]; agg["nexp"]=agg["n158"]; agg["nep"]=agg["nvis"]
treeC=cKDTree(np.column_stack([agg.ra.values*np.cos(dec0),agg.dec.values]))
for filt in sorted(set(D.filt)-{"f158"}):
    sub=D[D.filt==filt]
    dist,idx=treeC.query(np.column_stack([sub.ra.values*np.cos(dec0),sub.dec.values]))
    ok=dist<=0.6/3600.0
    mags=ab(sub.psf_flux.values)
    s=pd.Series(mags[ok]); ii=idx[ok]
    med=s.groupby(ii).median()
    agg[f"mag_{filt}"]=np.nan; agg.loc[med.index.values,f"mag_{filt}"]=med.values
    cnt=s.groupby(ii).size()
    agg[f"n_{filt}"]=0; agg.loc[cnt.index.values,f"n_{filt}"]=cnt.values
    print(" 1084",filt,"matched clusters",len(med),flush=True)
del D,Dn
for c in ["f106","f184","f062"]:
    if f"mag_{c}" not in agg: agg[f"mag_{c}"]=np.nan
agg["c106_158"]=agg.mag_f106-agg.mag_f158
agg["c106_184"]=agg.mag_f106-agg.mag_f184
agg["c158_184"]=agg.mag_f158-agg.mag_f184
agg["c062_158"]=agg.mag_f062-agg.mag_f158
pt=(agg.ext<=0.5)&(agg.ell<=0.5)&agg.sharp.between(0.3,1.3)
faint=(agg.mag_f158>20.0)&(agg.mag_f158<=23.0)&(agg.sn_f158>=10)&(agg.nvis>=2)
S=agg[pt&faint].copy()
S.to_parquet("work/muse_romanredorphan/parent_1084.parquet",index=False)
print("1084 parent faint pointlike",len(S),"of faint clusters",int(faint.sum()),flush=True)
for c in ["c062_158","c106_158","c106_184","c158_184"]:
    sub=S[S[c].notna()]
    print(" ",c,"n",len(sub),pct(sub[c]),flush=True)
    rows.append(dict(field=prog,colour=c,n=len(sub),**pct(sub[c])))
rows.append(dict(field=prog,colour="MAGBINS",n=len(S),
                 **{f"n{lo}-{hi}": int(((S.mag_f158>lo)&(S.mag_f158<=hi)).sum()) for lo,hi in [(20,21),(21,22),(22,23)]}))

# --- LMC 1006 pointing sample (read-only reuse of muse_lmcbe matched sample) ---
src="work/muse_lmcbe/sample_01001001_047.parquet"
L=pd.read_parquet(src)
print("LMC1006 sample rows",len(L),flush=True)
for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]:
    L[f"mag_{f}"]=ab(L[f"f_{f}"].values)
    L[f"sn_{f}"]=L[f"f_{f}"].values/np.where(L[f"e_{f}"].values>0,L[f"e_{f}"].values,np.nan)
    L[f"n_{f}"]=1
L["c062_158"]=L.mag_f062-L.mag_f158
L["c106_184"]=L.mag_f106-L.mag_f184
L["c106_158"]=L.mag_f106-L.mag_f158
L["c158_184"]=L.mag_f158-L.mag_f184
keep=["det","ra","dec","x_psf","y_psf","sharp_f146","ext_f146","r50_f146","in1018"]+[c for c in L.columns if c.startswith(("mag_","sn_","n_","c0","c1","f_","e_"))]
L2=L[keep].copy(); L2["prog"]="LMC1006"; L2["rid"]=np.arange(len(L2))
pt=L2.sharp_f146.between(0.3,1.3)&(L2.ext_f146<0.5)
faint=(L2.mag_f158>20.0)&(L2.mag_f158<=23.0)&(L2.sn_f158>=10)&(L2.sn_f146>=10)&(L2.in1018==True)
S=L2[pt&faint].copy()
S.to_parquet("work/muse_romanredorphan/parent_LMC.parquet",index=False)
print("LMC parent faint pointlike in1018",len(S),flush=True)
print(" LMC ra range",float(S.ra.min()),float(S.ra.max()),"dec",float(S.dec.min()),float(S.dec.max()),flush=True)
print(" LMC med ra/dec",float(S.ra.median()),float(S.dec.median()),flush=True)
for c in ["c062_158","c106_184","c106_158","c158_184"]:
    sub=S[S[c].notna()]
    print(" ",c,"n",len(sub),pct(sub[c]),flush=True)
    rows.append(dict(field="LMC1006",colour=c,n=len(sub),**pct(sub[c])))
rows.append(dict(field="LMC1006",colour="MAGBINS",n=len(S),
                 **{f"n{lo}-{hi}": int(((S.mag_f158>lo)&(S.mag_f158<=hi)).sum()) for lo,hi in [(20,21),(21,22),(22,23)]}))
rows.append(dict(field="LMC1006",colour="FOOTPRINT",n=len(S),ra_min=float(S.ra.min()),ra_max=float(S.ra.max()),
                 dec_min=float(S.dec.min()),dec_max=float(S.dec.max()),ra_med=float(S.ra.median()),dec_med=float(S.dec.median())))

R=pd.DataFrame(rows)
R.to_csv("work/muse_romanredorphan/stepzero_aggregates.csv",index=False)
with open("work/muse_romanredorphan/stepzero_summary.txt","w") as fh:
    fh.write(R.to_string(index=False)+"\n")
print(R.to_string(index=False),flush=True)
print("STEPZERO DONE")
