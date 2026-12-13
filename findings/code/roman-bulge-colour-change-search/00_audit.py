import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, glob, re, json, time
ROOT="."; OUT=ROOT+"/work/muse_bulgecolvar"; os.makedirs(OUT+"/results",exist_ok=True)
log=[]
def say(s): print(s,flush=True); log.append(str(s))
# --- exposures epoch x filt ---
ex=pd.read_csv(ROOT+"/data/index/exposures_1054.csv")
def epo(m):
    if m<61299.5: return "E1"
    if m<61313.5: return "E2"
    if m<61321.5: return "E3"
    if m<61325.5: return "E4"
    return "E5"
ex["ep"]=ex.mjd_mid.map(epo)
say("exposures epoch x filt (counts of exposures):")
say(ex.groupby(["ep","filt"]).size().unstack(fill_value=0).to_string())
say("mjd span per epoch:")
say(ex.groupby("ep")["mjd_mid"].agg(["min","max","count"]).to_string())
say("exposure quality col counts by ep/filt:")
say(ex.groupby(["ep","filt","quality"]).size().to_string())
# --- on-disk compact catalogues ---
for base in ["work/bulge/cat","work/bulge2/cat"]:
    for d in sorted(glob.glob(ROOT+"/"+base+"/*")):
        if not os.path.isdir(d): continue
        fs=glob.glob(d+"/*.npz")
        exps=set()
        for f in fs:
            b=os.path.basename(f); exps.add("_".join(b.split("_")[:2]))
        say(f"cat {base}/{os.path.basename(d)} files={len(fs)} distinct_exp={len(exps)}")
say(f"lc matrices work/bulge/lc files={len(glob.glob(ROOT+'/work/bulge/lc/*.npz'))}")
# --- tiles inventory (counts + split-half repeat scatter ONLY; no cross-epoch colour) ---
tiles=sorted(glob.glob(ROOT+"/work/bulge2/tiles/*.npz"))
say(f"tiles total files={len(tiles)}")
FE=[("F213","E1"),("F213","E2"),("F213","E3"),("F213","E5"),("F184","E3"),("F184","E5"),("F062","E3"),("F062","E5"),("F146","E1"),("F146","E2"),("F087","E1"),("F087","E2"),("F106","E4"),("F129","E4"),("F158","E4")]
# aggregate counters
cnt={}  # (filt,ep) -> dict
paircnt={}
halfdiff={}  # (filt,ep) -> lists of (refmag, dha_db, s_epoch, na, nb) sampled per tile capped
tot_src=0; tiles_nz=0
t0=time.time()
for ti,tf in enumerate(tiles):
    try: z=np.load(tf)
    except Exception: continue
    if "n" not in z.files: continue
    n=int(z["n"]); tot_src+=n
    if n==0: continue
    tiles_nz+=1
    keys=set(z.files)
    for (f,ep) in FE:
        tag=f"{f}_{ep}"
        if f"n_{tag}" not in keys: continue
        nn=z[f"n_{tag}"].astype(int)
        c=cnt.setdefault((f,ep),dict(tiles=0,src_n_ge1=0,src_n_ge2=0,src_n_ge3=0,s_med_sum=0.0,s_n=0))
        c["tiles"]+=1; c["src_n_ge1"]+=int((nn>=1).sum()); c["src_n_ge2"]+=int((nn>=2).sum()); c["src_n_ge3"]+=int((nn>=3).sum())
        if f"s_{tag}" in keys:
            s=z[f"s_{tag}"].astype(float); m=np.isfinite(s)&(nn>=1)
            if m.sum(): c["s_med_sum"]+=float(np.median(s[m])); c["s_n"]+=1
        # split-half repeat scatter sample
        if f"ra_{tag}" in keys and f"rb_{tag}" in keys and f"ref_{f}" in keys:
            ra=z[f"ra_{tag}"].astype(float); rb=z[f"rb_{tag}"].astype(float); ref=z[f"ref_{f}"].astype(float)
            ss=z[f"s_{tag}"].astype(float) if f"s_{tag}" in keys else np.full(n,np.nan)
            m=np.isfinite(ra)&np.isfinite(rb)&np.isfinite(ref)&np.isfinite(ss)
            idx=np.where(m)[0]
            if len(idx)>3000: idx=np.random.default_rng(1).choice(idx,3000,replace=False)
            lst=halfdiff.setdefault((f,ep),[])
            lst.append(np.column_stack([ref[idx],ra[idx]-rb[idx],ss[idx]]))
    # pair completeness counts (presence only, both epochs/filters n>=1): SEP F146-F213, OCT candidates
    def has(f,ep,ge=1):
        k=f"n_{f}_{ep}"
        return (z[k].astype(int)>=ge) if k in keys else np.zeros(n,bool)
    for name,(fa,fb,eps) in {
        "SEP_F146_F213_E1E2":("F146","F213",["E1","E2"]),
        "SEP_F087_F213_E1E2":("F087","F213",["E1","E2"]),
        "OCT_F184_F213_E3E5":("F184","F213",["E3","E5"]),
        "OCT_F062_F213_E3E5":("F062","F213",["E3","E5"]),
        "OCT_F062_F184_E3E5":("F062","F184",["E3","E5"]),
    }.items():
        m=np.ones(n,bool)
        for ep in eps: m&=has(fa,ep)&has(fb,ep)
        paircnt[name]=paircnt.get(name,0)+int(m.sum())
        m2=np.ones(n,bool)
        for ep in eps: m2&=has(fa,ep,2)&has(fb,ep,2)
        paircnt[name+"_nGe2"] = paircnt.get(name+"_nGe2",0)+int(m2.sum())
    if (ti+1)%200==0: say(f"tiles scanned {ti+1} elapsed {time.time()-t0:.0f}s")
say(f"nonempty tiles={tiles_nz} total master sources summed over tiles={tot_src}")
say("per filter-epoch tile counts (tiles_present, src n>=1, n>=2, n>=3, median-of-tile-medians s):")
rows=[]
for (f,ep),c in sorted(cnt.items()):
    rows.append(dict(filt=f,ep=ep,**c, s_med=(c["s_med_sum"]/c["s_n"] if c["s_n"] else np.nan)))
    say(f"{f} {ep} tiles={c['tiles']} n>=1:{c['src_n_ge1']} n>=2:{c['src_n_ge2']} n>=3:{c['src_n_ge3']} smed={rows[-1]['s_med']:.4f}")
pd.DataFrame(rows).to_csv(OUT+"/results/audit_filt_epoch_counts.csv",index=False)
say("pair completeness (sources with n>=1 in both filters at both epochs; and n>=2 variant):")
for k,v in sorted(paircnt.items()): say(f"{k} {v}")
# split-half scatter: robust sigma of (ra-rb) by ref-mag bin; predicted = 2*s_epoch (halves each ~sqrt2*s), ratio k_half
say("split-half repeat scatter (ra-rb): robust sigma by ref-mag bin, ratio to 2*s_epoch median:")
krows=[]
for (f,ep),lst in sorted(halfdiff.items()):
    A=np.vstack(lst); ref=A[:,0]; d=A[:,1]; s=A[:,2]
    for lo,hi in [(15,17),(17,18),(18,19),(19,20),(20,21),(21,22),(22,24),(24,26)]:
        m=(ref>=lo)&(ref<hi)&np.isfinite(d)
        if m.sum()<200: continue
        med=np.median(d[m]); sig=1.4826*np.median(np.abs(d[m]-med))
        pred=float(np.median(2*s[m]))
        k=float(sig/pred) if pred>0 else np.nan
        krows.append(dict(filt=f,ep=ep,lo=lo,hi=hi,n=int(m.sum()),sig_diff=float(sig),pred_2s=pred,k_half=k))
        say(f"{f} {ep} mag[{lo},{hi}) n={int(m.sum())} sig(ra-rb)={sig:.4f} med2s={pred:.4f} k_half={k:.2f} med_d={med:+.4f}")
pd.DataFrame(krows).to_csv(OUT+"/results/audit_splithalf_scatter.csv",index=False)
say("DONE audit elapsed %.0fs"%(time.time()-t0))
open(OUT+"/audit.txt","w").write("\n".join(log)+"\n")
