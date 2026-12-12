import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_astrompm"; ID="roman-gaia-pm-anomaly-census-measurement"
epath=ROOT+"/skydex/muse_astrompm/"+ID+"/"+ID+".md"
pix=pd.read_csv(W+"/pixel_verdicts.csv"); tail=pd.read_csv(W+"/tail_inspect.csv")
lines=[]; candlines=[]
npass=0
for _,r in pix.iterrows():
    t=tail[tail.source_id==r.source_id].iloc[0]
    lines.append("- %s Gaia %d (Roman rid %d, RA %.5f Dec %.5f): pixel verdict %s; filter %s det %d exp %s; main peak %.3f arcsec from the Roman position; second peak %.3f of the main peak at %.2f arcsec from the Roman position; Gaia-propagated minus Roman separation %.3f arcsec."%(r.field,int(r.source_id),int(r.rid),t.ra_r,t.dec_r,r.verdict,r["filter"],int(r.det),r.exp,r.peak_dist_arcsec,r.second_peak_ratio,r.second_peak_dist_from_roman,r.gaia_minus_roman_arcsec))
    candlines.append("- %s Gaia %d G %.2f: anomaly A=(%.2f, %.2f) mas/yr, |A|=%.2f mas/yr, S_A=%.1f; pixel verdict %s. Follow-up note only, not a claim."%(r.field,int(r.source_id),t.G,t.Ax,t.Ay,t.Aabs,t.S_A,r.verdict))
    if r.verdict=="PASS": npass+=1
s=open(epath).read()
s=s.replace("PIXEL_BLOCK_PLACEHOLDER","\n".join(lines))
s=s.replace("PIXEL_CANDS_PLACEHOLDER","\n".join(candlines))
s=s.replace("batch_count: 5","batch_count: "+str(npass))
open(epath,"w").write(s)
print("filled; passers:",npass,"of",len(pix))
