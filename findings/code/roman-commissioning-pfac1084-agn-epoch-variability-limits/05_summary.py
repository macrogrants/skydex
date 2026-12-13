import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
ROOT="."; W=ROOT+"/work/muse_pfacagnvar"
def wilson(k,n):
    if n==0: return (np.nan,np.nan,np.nan)
    p=k/n; z=1.959964; den=1+z*z/n; cen=(p+z*z/(2*n))/den; half=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return float(p),float(max(0,cen-half)),float(min(1,cen+half))
ren=pd.read_csv(W+"/renorm_factors.csv"); C=pd.read_csv(W+"/candidates_raw.csv")
fr=pd.read_csv(W+"/filter_screen_rates.csv"); inj=pd.read_csv(W+"/injections.csv")
agn=pd.read_csv(W+"/agn_targets.csv"); agni=pd.read_csv(W+"/agn_targets_infield.csv")
lines=[]
lines.append("muse_pfacagnvar summary (PFAC 1084, epoch0 2026-10-01..14 vs epoch1 2026-12-01)")
lines.append("AGN catalogue union dedup: %d entries; in-field (Roman-refined): %d (Milliquas %d, WISE %d in deduped union; eROSITA: no PFAC fieldcat file, tde fieldcats_status eRASS1 cone 0 rows)"%(len(agn),len(agni),int(agn.f_mq.sum()),int(agn.f_wise.sum())))
# flag breakdown testable
ft=pd.read_csv(W+"/filter_tests.csv")
testable=set(ft[ft["sample"]=="agn"].tid.unique())
agni2=agni.copy(); agni2["tid"]=agni2.index
sub=agni2[agni2.tid.isin(testable)]
candset=set(C[(C["sample"]=="agn")&(C.candidate==1)].tid.unique())
for lab,mask in [("Milliquas",sub.f_mq==1),("WISE-only",(sub.f_wise==1)&(sub.f_mq==0))]:
    ids=set(sub.loc[mask,"tid"]); lines.append("flag %s: testable %d candidates %d"%(lab,len(ids),len(ids&candset)))
lines.append("Renormalisation (ensemble stars only):")
for _,r in ren.iterrows():
    lines.append(" %s R=%.4f floor_logscatter=%.4f n_stars=%d amp_floor_approx=%.3f"%(r.filt,r.R,r.floor_logscatter,int(r.n_stars),max(0.15,5*r.floor_logscatter)))
for s in ["agn","star","deepvar"]:
    subc=C[C["sample"]==s]; k=int(subc.candidate.sum()); n=len(subc); p,lo,hi=wilson(k,n)
    lines.append("%s: testable targets=%d candidates=%d frac=%.4f Wilson95=[%.4f,%.4f] any-filter-screen=%d"%(s,n,k,p,lo,hi,int((subc.n_pass>0).sum())))
lines.append("Per-filter screen rates:")
lines.append(fr.to_string(index=False))
lines.append("Injections (stars, per-filter recovery):")
lines.append(inj.to_string(index=False))
try:
    lines.append("Injections candidate-level:")
    lines.append(pd.read_csv(W+"/injections_candidate.csv").to_string(index=False))
except Exception as e:
    lines.append("injections_candidate.csv missing: %s"%e)
def frac(s):
    subc=C[C["sample"]==s]; return (subc.candidate.sum()/len(subc) if len(subc) else np.nan, int(subc.candidate.sum()), len(subc))
pa,ka,na=frac("agn"); ps,ks,ns=frac("star")
if na and ns:
    diff=pa-ps; se=np.sqrt(pa*(1-pa)/na+ps*(1-ps)/ns)
    lines.append("Excess candidate fraction AGN-stars = %.4f +- %.4f; 95%% UL approx %.4f"%(diff,se,diff+1.645*se))
# deepvar ensemble offsets cross-check (diagnostics only)
try:
    dv=pd.read_csv(ROOT+"/work/muse_deepvar/results/ensemble_offsets.csv")
    lines.append("deepvar ensemble offsets (diagnostics, their sample): max|offset|=%.4f over %d cells; >=2%% cells %d"%(
        np.nanmax(np.abs(dv.offset.values.astype(float))) if dv.offset.notna().any() else np.nan, len(dv), int((np.abs(dv.offset.values.astype(float))>=0.02).sum())))
except Exception as e:
    lines.append("deepvar offsets not checked: %s"%e)
open(W+"/summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
