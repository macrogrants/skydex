import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def nearest(ra,dec,df):
    if len(df)==0: return np.nan,-1
    t=cKDTree(unit(df.ra,df.dec)); d,i=t.query(unit([ra],[dec]))
    return float(2*np.degrees(np.arcsin(min(d[0]/2,1)))*3600), int(i)

rows=[]
# known 1049 graded with thE/rarc
g=pd.read_csv("work/lens/known/known_1049_graded.csv",low_memory=False)
lens1049=pd.read_csv("work/muse_lensedgal/lens_1049.csv",low_memory=False)
sys1049=pd.read_csv("work/muse_lensedgal/systems_all.csv",low_memory=False)
sys1049=sys1049[(sys1049.prog==1049)&(sys1049.control=="real")]
feats1049=pd.read_csv("work/muse_lensedgal/features_1049.csv",low_memory=False)
n_known_210=0; n_in_sample_210=0; n_tier_210=0; n_known_all=0; n_in_sample_all=0
for _,r in g.iterrows():
    thE=r["thE"] if "thE" in r else np.nan; rarc=r["rarc"] if "rarc" in r else np.nan
    rho=float(rarc) if np.isfinite(rarc) else (float(thE) if np.isfinite(thE) else np.nan)
    # rarc in this table is arc radius when present (see Faure entries); thE otherwise
    sep,li=nearest(r.ra,r.dec,lens1049)
    in_sample = sep<=2.0
    tier=""
    if in_sample:
        ss=sys1049[(np.abs(sys1049.lens_ra-lens1049.ra.iloc[li])<1e-6)]
        tier=",".join(ss.tier.tolist()) if len(ss) else "none"
    rows.append(dict(source="known1049",name=r["name"],ra=r.ra,dec=r.dec,thE=thE,rarc=rarc,rho_used=rho,
                     in_lens_sample=bool(in_sample),sep_to_lenssample=sep,tier_system=tier))
    n_known_all+=1; n_in_sample_all+=int(in_sample)
    if np.isfinite(rho) and 2.0<=rho<=10.0:
        n_known_210+=1; n_in_sample_210+=int(in_sample); n_tier_210+=int(in_sample and tier not in ("","none"))
print(f"known1049 total {n_known_all} in lens sample {n_in_sample_all}")
print(f"known1049 rho(thE/rarc) in [2,10]: {n_known_210} in lens sample {n_in_sample_210} with Tier system {n_tier_210}")

specials=[
 ("DESJ0352-4928",58.20175,-49.47048,"1062","lenscat; ring r~4.5as around group (Hendrik entry)"),
 ("PR580",263.570746,73.300260,"1084","arc 1.60as counter 0.98as (rho<2 blind spot)"),
 ("Hendrik1062A",58.92575,-48.95660,"1062","ring r~1.2as (rho<2 blind spot)"),
 ("COSMOS5921+0638",149.84071,2.11063,"1049","known lensed quasar; lens-galaxy check (PR740 control)"),
]
alllens={p:pd.read_csv(f"work/muse_lensedgal/lens_{p}.csv",low_memory=False) for p in ["1062","1084","1049"]}
allfeats={p:pd.read_csv(f"work/muse_lensedgal/features_{p}.csv",low_memory=False) for p in ["1062","1084","1049"]}
allsys=pd.read_csv("work/muse_lensedgal/systems_all.csv",low_memory=False)
allsys=allsys[allsys.control=="real"]
for name,ra,dec,prog,note in specials:
    sep,li=nearest(ra,dec,alllens[prog])
    # systems centred within 2as of this position
    ss=allsys[(allsys.prog==int(prog))]
    if len(ss):
        ssep=3600*np.hypot((ss.lens_ra.to_numpy()-ra)*np.cos(np.radians(dec)),ss.lens_dec.to_numpy()-dec)
        tiers=",".join(ss.tier.to_numpy()[ssep<=2.0].tolist()) if (ssep<=2.0).any() else "none"
    else: tiers="none"
    # features within 2-10as of the special position if in lens sample, else within 10as generally (count)
    f=allfeats[prog]
    fsep=3600*np.hypot((f.ra.to_numpy()-ra)*np.cos(np.radians(dec)),f.dec.to_numpy()-dec)
    rows.append(dict(source="special",name=name,ra=ra,dec=dec,thE=np.nan,rarc=np.nan,rho_used=np.nan,
                     in_lens_sample=bool(sep<=2.0),sep_to_lenssample=sep,tier_system=tiers))
    print(f"SPECIAL {name} ({prog}) sep_to_lenssample={sep:.2f}as in_sample={sep<=2.0} tier={tiers} n_features_2_10as={int(((fsep>=2)&(fsep<=10)).sum())} n_features_lt2as={int((fsep<2).sum())} note={note}",flush=True)
    if bool(sep<=2.0):
        print("  lens row:",alllens[prog].iloc[li][["cell","ra","dec","C","mag158_f4","r50_f158"]].to_dict())

out=pd.DataFrame(rows); out.to_csv("work/muse_lensedgal/positive_control.csv",index=False)
with open("work/muse_lensedgal/positive_control.txt","w") as fh:
    fh.write(f"known1049 total {n_known_all} in lens sample {n_in_sample_all}\n")
    fh.write(f"known1049 rho in [2,10]: {n_known_210}, in lens sample {n_in_sample_210}, Tier system {n_tier_210}\n")
    fh.write("specials printed in log; see positive_control.csv\n")
print(out[out.source=="special"].to_string(index=False))
print("DONE")
