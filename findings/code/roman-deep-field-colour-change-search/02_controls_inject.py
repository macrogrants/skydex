import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
ROOT="."; RES=ROOT+"/work/muse_deepcolvar/results"
rng=np.random.default_rng(20261213)
lines=[]
def say(s): print(s,flush=True); lines.append(str(s))
def passcount(C,sC,use):
    with np.errstate(all="ignore"):
        Cx=np.where(use,C,np.nan)
        if np.all(~use): return 0
        Cmax=np.nanmax(np.where(use,C,-np.inf),axis=1); Cmin=np.nanmin(np.where(use,C,np.inf),axis=1)
        nuse=use.sum(axis=1); ok=nuse>=2
        Cmax=np.where(ok,Cmax,np.nan); Cmin=np.where(ok,Cmin,np.nan); D=Cmax-Cmin
        elo=np.argmin(np.where(use,C,np.inf),axis=1); ehi=np.argmax(np.where(use,C,-np.inf),axis=1)
        sigD=np.sqrt(sC[np.arange(len(C)),elo]**2+sC[np.arange(len(C)),ehi]**2); S=D/sigD
        m=ok&(D>=0.35)&(S>=6)
        return int(m.sum())
for prog in ["1049","1062","1084"]:
    E=pd.read_parquet(RES+"/epoch_colour_"+prog+".parquet")
    S=pd.read_parquet(RES+"/source_summary_"+prog+".parquet")
    epochs=sorted(E.epoch.unique().tolist())
    labs=S.lab.values
    def mat(col):
        p=E.pivot(index="lab",columns="epoch",values=col).reindex(index=labs,columns=epochs)
        return p.values
    C=mat("C"); sC=mat("sigmaC"); magA=mat("magA"); magB=mat("magB")
    use=np.isfinite(C)
    elig=((S.nuse.values>=2)&(S.med_magA.values>=18)&(S.med_magA.values<=26.5)&(S.med_magB.values>=18)&(S.med_magB.values<=26.5)&(S.med_nn.values>=1.5)&(S.max_sigmaC.values<=0.12))
    idx=np.where(elig)[0]
    say("prog "+prog+" epochs "+str(epochs)+" eligible "+str(len(idx))+" real_pass_D_S_in_eligible "+str(passcount(C[idx],sC[idx],use[idx])))
    binA=np.floor(S.med_magA.values*2)/2
    maskkey=np.array(["".join("1" if x else "0" for x in row) for row in use])
    # groups by (bin,mask)
    from collections import defaultdict
    groups=defaultdict(list)
    for i in idx: groups[(binA[i],maskkey[i])].append(i)
    for ctrl in ["vecperm","wrongstar"]:
        counts=[]
        for rep in range(5):
            Cf=C[idx].copy()
            pos={lab_i:k for k,lab_i in enumerate(idx)}
            for key,members in groups.items():
                if len(members)<2: continue
                mem=np.array(members); perm=rng.permutation(mem)
                # avoid self mapping effect negligible
                for dst,src_i in zip(mem,perm):
                    k=pos[dst]
                    if ctrl=="vecperm": Cf[k]=C[src_i]
                    else: Cf[k]=magA[dst]-magB[src_i]
            counts.append(passcount(Cf,sC[idx],use[idx]))
        say("prog "+prog+" control "+ctrl+" pass_counts_5reps "+str(counts))
    # injections
    for dinj in [0.30,0.50,0.80]:
        rec=0; trial=600
        # 2000 total per prog across 3 amplitudes = 666/667 each approx; use 667 draws per amplitude with replacement from eligible
        draws=rng.choice(idx,size=667,replace=True)
        for i in draws:
            usable=np.where(use[i])[0]
            if len(usable)<2: continue
            Ct=C[i].copy(); Ct[usable[0]]+=dinj
            # D,S for single
            vals=Ct[usable]; Dv=vals.max()-vals.min()
            lo=usable[int(np.argmin(vals))]; hi=usable[int(np.argmax(vals))]
            sigD=np.sqrt(sC[i,lo]**2+sC[i,hi]**2)
            if Dv>=0.35 and Dv/sigD>=6: rec+=1
        say("prog "+prog+" inject_first_epoch_dC "+str(dinj)+" recovered "+str(rec)+"/667 = "+format(rec/667,".3f"))
open(RES+"/02_summary.txt","w").write("\n".join(lines)+"\n")
# combined readable
open(ROOT+"/work/muse_deepcolvar/results/controls_summary.txt","w").write("\n".join(lines)+"\n")
