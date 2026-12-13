import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, glob, time
ROOT="."; OUT=ROOT+"/work/muse_bulgecolvar/results"; os.makedirs(OUT,exist_ok=True)
log=[]
def say(s): print(s,flush=True); log.append(str(s))
# k(filt,magbin) = max split-half k over GOOD epochs (audit_splithalf_scatter.csv), floored 1.0.
# F213 E1 and F087 E1 halves are contaminated (trailed _0001 in even half) and excluded from the k table;
# SEP F213 E1 uses the odd half (rb, _0002 exposures) with s scaled by sqrt(2) for the half sample.
GOOD_EP={"F213":{"E2","E3"},"F184":{"E3"},"F062":{"E3"},"F146":{"E1","E2"},"F087":{"E2"}}
kmap={}
K=pd.read_csv(ROOT+"/work/muse_bulgecolvar/results/audit_splithalf_scatter.csv")
for r in K.itertuples():
    if r.ep not in GOOD_EP.get(r.filt,set()): continue
    key=(r.filt,int(r.lo)); kmap[key]=max(kmap.get(key,1.0),float(r.k_half))
say("kmap good-epoch max: "+str({k:round(v,3) for k,v in sorted(kmap.items())}))
def kval(filt,mag):
    mag=np.asarray(mag,float); bins=[15,17,18,19,20,21,22,24,26]
    avail=sorted([lo for (f,lo) in kmap if f==filt])
    out=np.ones(mag.shape,float)
    for lo in bins:
        hi=bins[bins.index(lo)+1] if bins.index(lo)+1<len(bins) else 99
        m=(mag>=lo)&(mag<hi)
        if not m.any(): continue
        if lo in avail: v=kmap[(filt,lo)]
        else:
            lower=[a for a in avail if a<lo]; upper=[a for a in avail if a>lo]
            src=(lower[-1] if lower else upper[0]); v=kmap[(filt,src)]
        out[m]=max(1.0,v)
    out[mag<15]=max(1.0,kmap.get((filt,avail[0]),1.0)) if avail else 1.0
    return out
SYS=0.025; MAGLO,MAGHI=15.0,22.0
SUBFIELDS=[
 dict(name="SEP", filtA="F146", filtB="F213", epochs=["E1","E2"]),
 dict(name="OCT", filtA="F184", filtB="F213", epochs=["E3","E5"]),
]
tiles=sorted(glob.glob(ROOT+"/work/bulge2/tiles/*.npz"))
say(f"tiles {len(tiles)} magwindow [{MAGLO},{MAGHI}] SYS {SYS}")
allpass=[]
for sf in SUBFIELDS:
    t0=time.time(); fA,fB,eps=sf["filtA"],sf["filtB"],sf["epochs"]
    say(f"=== subfield {sf['name']} A={fA} B={fB} epochs={eps}")
    recs=[]
    for ti,tf in enumerate(tiles):
        try: z=np.load(tf)
        except Exception: continue
        if "n" not in z.files or int(z["n"])==0: continue
        keys=set(z.files); ok=True
        for ep in eps:
            for f in (fA,fB):
                for p in ("n_","r_","s_"):
                    if p+f"{f}_{ep}" not in keys: ok=False
        if not ok: continue
        n=int(z["n"]); m=np.ones(n,bool)
        for j,ep in enumerate(eps):
            for f in (fA,fB):
                m&=(z[f"n_{f}_{ep}"].astype(int)>=1)
                m&=np.isfinite(z[f"s_{f}_{ep}"].astype(float))
        # SEP E1 F213: require odd-half rb finite (the value used)
        if sf["name"]=="SEP":
            if "rb_F213_E1" not in keys: continue
            m&=np.isfinite(z["rb_F213_E1"].astype(float))
        if m.sum()==0: continue
        idx=np.where(m)[0]
        d=dict(tile=os.path.basename(tf)[:-4], row=idx.astype(int), ra=z["ra"][idx].astype(float), dec=z["dec"][idx].astype(float),
               nn_d=z["nn_d"][idx].astype(float), refA=z[f"ref_{fA}"][idx].astype(float), refB=z[f"ref_{fB}"][idx].astype(float))
        if "crowd05" in keys: d["crowd05"]=z["crowd05"][idx].astype(float)
        for j,ep in enumerate(eps):
            for f,lab in [(fA,"A"),(fB,"B")]:
                d[f"n{lab}{j}"]=z[f"n_{f}_{ep}"][idx].astype(int)
                d[f"r{lab}{j}"]=z[f"r_{f}_{ep}"][idx].astype(float)
                d[f"sraw{lab}{j}"]=z[f"s_{f}_{ep}"][idx].astype(float)
                if f"ra_{f}_{ep}" in keys: d[f"ra{lab}{j}"]=z[f"ra_{f}_{ep}"][idx].astype(float)
                if f"rb_{f}_{ep}" in keys: d[f"rb{lab}{j}"]=z[f"rb_{f}_{ep}"][idx].astype(float)
                if f"c_{f}_{ep}" in keys: d[f"c{lab}{j}"]=z[f"c_{f}_{ep}"][idx].astype(float)
        # SEP E1 B(F213) value = rb (odd half); keep combined r in rB0_raw for the record
        if sf["name"]=="SEP":
            d["rB0_raw"]=d["rB0"].copy(); d["rB0"]=z["rb_F213_E1"][idx].astype(float)
        recs.append(pd.DataFrame(d))
        if (ti+1)%300==0: say(f" scanned {ti+1} tiles cumulative rows {sum(len(r) for r in recs)} elapsed {time.time()-t0:.0f}s")
    if not recs:
        say(" no rows"); continue
    D=pd.concat(recs,ignore_index=True)
    say(f"rows present both filters both epochs: {len(D)}")
    C=[]; sC=[]
    for j in range(2):
        magA=D.refA.values+D[f"rA{j}"].values; magB=D.refB.values+D[f"rB{j}"].values
        sAbase=D[f"srawA{j}"].values; sBbase=D[f"srawB{j}"].values
        if sf["name"]=="SEP" and j==0: sBbase=sBbase*np.sqrt(2.0)  # rb half-sample
        sA=np.sqrt((kval(fA,D.refA.values)*sAbase)**2+SYS**2)
        sB=np.sqrt((kval(fB,D.refB.values)*sBbase)**2+SYS**2)
        ok=np.isfinite(magA)&np.isfinite(magB)&np.isfinite(sA)&np.isfinite(sB)
        C.append(np.where(ok,magA-magB,np.nan)); sC.append(np.sqrt(sA**2+sB**2))
        D[f"magA{j}"]=magA; D[f"magB{j}"]=magB; D[f"sigA{j}"]=sA; D[f"sigB{j}"]=sB; D[f"C{j}"]=C[-1]; D[f"sigC{j}"]=sC[-1]
    D["D"]=np.abs(C[1]-C[0]); D["sigD"]=np.sqrt(sC[0]**2+sC[1]**2); D["S"]=D.D/D.sigD
    D["maxsigC"]=np.maximum(sC[0],sC[1])
    D["subfield"]=sf["name"]; D["filtA"]=fA; D["filtB"]=fB; D["ep0"]=eps[0]; D["ep1"]=eps[1]
    D.to_parquet(OUT+f"/source_{sf['name']}.parquet",index=False)
    elig=(D.refA.values>=MAGLO)&(D.refA.values<=MAGHI)&(D.refB.values>=MAGLO)&(D.refB.values<=MAGHI)&(D.nn_d.values>=1.5)&(D.maxsigC.values<=0.12)&np.isfinite(D.D.values)
    say(f"eligible (mag window, nn>=1.5, maxsigC<=0.12, finite D): {int(elig.sum())} of {len(D)}")
    m=elig&(D.D.values>=0.35)&(D.S.values>=6)
    P=D[m].copy(); P=P.sort_values("S",ascending=False).reset_index(drop=True)
    if len(P): P["rank_S"]=np.arange(1,len(P)+1)
    say(f"PASSERS {sf['name']} n={len(P)}")
    if len(P): say(P[["tile","row","ra","dec","D","S","C0","C1","refA","refB","nn_d"]].head(40).to_string())
    allpass.append(P)
    say(f"elapsed {time.time()-t0:.0f}s")
AP=pd.concat([p for p in allpass if len(p)],ignore_index=True) if any(len(p) for p in allpass) else pd.DataFrame()
cols=["subfield","tile","row","ra","dec","D","S","C0","C1","sigC0","sigC1","refA","refB","nn_d","filtA","filtB","ep0","ep1","rank_S"]
if len(AP):
    AP["overall_rank"]=np.arange(1,len(AP)+1); AP.to_csv(OUT+"/screen_passers.csv",index=False)
else:
    pd.DataFrame(columns=cols).to_csv(OUT+"/screen_passers.csv",index=False)
say("TOTAL PASSERS "+str(len(AP)))
open(OUT+"/01_log.txt","w").write("\n".join(log)+"\n")
