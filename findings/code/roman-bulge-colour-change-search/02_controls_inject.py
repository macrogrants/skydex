import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
ROOT="."; RES=ROOT+"/work/muse_bulgecolvar/results"
rng=np.random.default_rng(20261213)
lines=[]
def say(s): print(s,flush=True); lines.append(str(s))
def passcount(C,sC,elig):
    D=np.abs(C[:,1]-C[:,0]); sigD=np.sqrt(sC[:,0]**2+sC[:,1]**2); S=D/sigD
    return int((elig&(D>=0.35)&(S>=6)).sum())
for name in ["SEP","OCT"]:
    try: D=pd.read_parquet(RES+f"/source_{name}.parquet")
    except Exception as e: say(name+" no source file "+repr(e)); continue
    C=np.column_stack([D.C0.values,D.C1.values]); sC=np.column_stack([D.sigC0.values,D.sigC1.values])
    magA=np.column_stack([D.magA0.values,D.magA1.values]); magB=np.column_stack([D.magB0.values,D.magB1.values])
    elig=(D.refA.values>=15)&(D.refA.values<=22)&(D.refB.values>=15)&(D.refB.values<=22)&(D.nn_d.values>=1.5)&(D.maxsigC.values<=0.12)&np.isfinite(D.D.values)
    idx=np.where(elig)[0]
    say(f"{name} eligible {len(idx)} real_pass {passcount(C,sC,elig)}")
    binA=np.floor(D.refA.values*2)/2
    from collections import defaultdict
    groups=defaultdict(list)
    for i in idx: groups[binA[i]].append(i)
    for ctrl in ["vecperm","wrongstar"]:
        counts=[]
        for rep in range(5):
            Cf=C.copy()
            for key,members in groups.items():
                if len(members)<2: continue
                mem=np.array(members); perm=rng.permutation(mem)
                for dst,src_i in zip(mem,perm):
                    if ctrl=="vecperm": Cf[dst]=C[src_i]
                    else: Cf[dst]=magA[dst]-magB[src_i]
            counts.append(passcount(Cf,sC,elig))
        say(f"{name} control {ctrl} pass_counts_5reps {counts}")
    for dinj in [0.30,0.50,0.80]:
        rec=0; trial=1000
        draws=rng.choice(idx,size=trial,replace=True) if len(idx) else np.array([],int)
        for i in draws:
            Ct=C[i].copy(); Ct[0]+=dinj
            Dv=abs(Ct[1]-Ct[0]); sigD=np.sqrt(sC[i,0]**2+sC[i,1]**2)
            if Dv>=0.35 and Dv/sigD>=6: rec+=1
        say(f"{name} inject_first_epoch_dC {dinj} recovered {rec}/{trial} = {rec/max(trial,1):.3f}")
open(RES+"/02_summary.txt","w").write("\n".join(lines)+"\n")
say("DONE")
