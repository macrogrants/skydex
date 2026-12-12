import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"
import numpy as np, pandas as pd
ROOT="."; W=ROOT+"/work/muse_agnexpoch"
def wilson(k,n):
    if n==0: return (np.nan,np.nan,np.nan)
    p=k/n; z=1.959964; den=1+z*z/n; cen=(p+z*z/(2*n))/den; half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return float(p),float(max(0,cen-half)),float(min(1,cen+half))
ren=pd.read_csv(W+"/renorm_factors.csv"); C=pd.read_csv(W+"/candidates_raw.csv")
fr=pd.read_csv(W+"/filter_screen_rates.csv"); inj=pd.read_csv(W+"/injections.csv")
agn=pd.read_csv(W+"/agn_targets.csv"); agni=pd.read_csv(W+"/agn_targets_infield.csv")
lines=[]
lines.append("muse_agnexpoch summary (EDFS 1062, epochs 2026-09-29 vs 2026-10-11)")
lines.append("AGN catalogue union dedup: %d entries; in-field (Roman-refined): %d (Milliquas %d, eROSITA %d, WISE %d in raw union)"%(len(agn),len(agni),int(agn.f_mq.sum()),int(agn.f_ero.sum()),int(agn.f_wise.sum())))
lines.append("Renormalisation (ensemble stars only):")
for _,r in ren.iterrows():
    amp_floor=max(0.15,5*np.exp(r.floor_logscatter)-5)  # approx 5*logscatter in frac units shown raw too
    lines.append(" %s R=%.4f floor_logscatter=%.4f n_stars=%d amp_floor_approx=%.3f"%(r.filt,r.R,r.floor_logscatter,int(r.n_stars),max(0.15,5*r.floor_logscatter)))
for s in ["agn","star","dwarf"]:
    sub=C[C["sample"]==s]; k=int(sub.candidate.sum()); n=len(sub); p,lo,hi=wilson(k,n)
    lines.append("%s: testable targets=%d candidates=%d frac=%.4f Wilson95=[%.4f,%.4f] any-filter-screen=%d"%(s,n,k,p,lo,hi,int((sub.n_pass>0).sum())))
lines.append("Per-filter screen rates:")
lines.append(fr.to_string(index=False))
lines.append("Injections (stars, per-filter recovery):")
lines.append(inj.to_string(index=False))
# excess UL: normal approx on candidate fraction diff vs stars
def frac(s):
    sub=C[C["sample"]==s]; return (sub.candidate.sum()/len(sub) if len(sub) else np.nan, int(sub.candidate.sum()), len(sub))
pa,ka,na=frac("agn"); ps,ks,ns=frac("star"); pdw,kdw,ndw=frac("dwarf")
if na and ns:
    diff=pa-ps; se=np.sqrt(pa*(1-pa)/na+ps*(1-ps)/ns)
    lines.append("Excess candidate fraction AGN-stars = %.4f +- %.4f; 95%% UL approx %.4f"%(diff,se,diff+1.645*se))
open(W+"/summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
