"""Collect search outputs: stage counts, dedup real passers (2 arcsec), summary txt."""
import os,sys,json,glob
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np,pandas as pd
here=os.path.dirname(os.path.abspath(__file__)); root=os.path.abspath(os.path.join(here,"..",".."))
W=os.path.join(root,"work","muse_bulgetransit")
def sep_as(ra1,dec1,ra2,dec2):
    return 3600*np.hypot((ra1-ra2)*np.cos(np.deg2rad(dec1)),dec1-dec2)
def main():
    metas=[]; frames=[]
    for jf in sorted(glob.glob(os.path.join(W,"search","*.json"))):
        m=json.load(open(jf)); metas.append(m)
    rows=[]
    for m in metas:
        for mode,c in m["counts"].items(): rows.append(dict(det=m["det"],mode=mode,**{k:v for k,v in c.items() if k!="fail_stage"}))
    cnt=pd.DataFrame(rows); os.makedirs(os.path.join(W,"results"),exist_ok=True)
    cnt.to_csv(os.path.join(W,"results","stage_counts.csv"),index=False)
    tot=cnt.groupby("mode")[["n_usable","n_searched","n_trigger","n_A2","n_pass"]].sum().reset_index()
    # passer rows
    for cf in sorted(glob.glob(os.path.join(W,"search","*.csv"))):
        df=pd.read_csv(cf); frames.append(df)
    allr=pd.concat(frames,ignore_index=True) if frames else pd.DataFrame()
    allr.to_csv(os.path.join(W,"results","all_bls_rows.csv"),index=False)
    pas=allr[(allr["mode"]=="real")&(allr["pass_all"]==1)].sort_values("snr",ascending=False).reset_index(drop=True) if len(allr) else allr
    keep=[]
    for i,r in pas.iterrows():
        dup=False
        for j in keep:
            k=pas.loc[j]
            if sep_as(r.ra,r.dec,k.ra,k.dec)<2.0: dup=True; break
        if not dup: keep.append(i)
    ded=pas.loc[keep].reset_index(drop=True) if len(pas) else pas
    ded.to_csv(os.path.join(W,"results","passers_dedup.csv"),index=False)
    with open(os.path.join(W,"results","summary.txt"),"w") as f:
        f.write(f"units: {len(metas)} (json files)\n\nStage totals by mode:\n"); f.write(tot.to_string()+"\n")
        f.write(f"\nraw real passers: {len(pas)}  dedup (<2arcsec): {len(ded)}\n")
        f.write(f"searched star-series total (real): {int(tot[tot["mode"]=="real"].n_searched.sum()) if len(tot) else 0}\n")
        if len(ded):
            f.write("\nDedup passers (snr desc):\n")
            cols=[c for c in ["det","sid","ra","dec","mag","sigma_frac","bls_period","bls_duration","depth","snr","n_in","n_events_z2","depth_trig","nn_dist"] if c in ded.columns]
            f.write(ded[cols].to_string()+"\n")
            f.write("\nperiod repeats: "+str(ded["bls_period"].round(6).value_counts().head(10).to_dict())+"\n")
    print(tot.to_string()); print(f"raw pass {len(pas)} dedup {len(ded)}")
if __name__=="__main__": main()
