import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v]="1"
import numpy as np, pandas as pd
root="."; W=f"{root}/work/muse_eclipticpm"
assert float(open("/proc/loadavg").read().split()[0])<48
rng=np.random.default_rng(20261213)
d=pd.read_parquet(f"{W}/detections_p04.parquet")
pm=pd.read_parquet(f"{W}/pm_p04.parquet").set_index("id")
byid={i:g for i,g in d.groupby("id")}
def pm_from(g, labels=None):
    x=g.xic.values; y=g.etac.values; e=(g.epoch.values if labels is None else labels)
    t=g.mjd.values
    m0=e==0; m1=e==1
    if m0.sum()<1 or m1.sum()<1: return None
    dt=(t[m1].mean()-t[m0].mean())/365.25
    return ((x[m1].mean()-x[m0].mean())*1000/dt,(y[m1].mean()-y[m0].mean())*1000/dt)
lines=[]
def log(s): print(s,flush=True); lines.append(s)
log(f"eligible clusters {len(pm)} real gate passers {int(pm.gate.sum())}")
# C1 shuffle
counts=[]
ids=list(pm.index)
for sh in range(20):
    c=0
    for i in ids:
        g=byid.get(i)
        if g is None: continue
        lab=g.epoch.values.copy(); rng.shuffle(lab)
        # FIX (2026-12-13): dt must be the REAL epoch dt, not shuffled-label dt
        x=g.xic.values; y=g.etac.values; tt=g.mjd.values
        m0=lab==0; m1=lab==1
        dt_real=(tt[g.epoch.values==1].mean()-tt[g.epoch.values==0].mean())/365.25
        r=((x[m1].mean()-x[m0].mean())*1000/dt_real,(y[m1].mean()-y[m0].mean())*1000/dt_real)
        if r is None: continue
        row=pm.loc[i]; S=np.hypot(r[0]/row.sE,r[1]/row.sE*0+ r[1]/row.sN) if False else np.sqrt((r[0]/row.sE)**2+(r[1]/row.sN)**2)
        mu=np.hypot(r[0],r[1])
        if S>=6 and mu>=250 and row.isol and row.mover_ok: c+=1
    counts.append(c); log(f"shuffle {sh}: {c}")
log(f"SHUFFLE mean {np.mean(counts):.2f} range {min(counts)}-{max(counts)} vs real {int(pm.gate.sum())}")
# C2 injections
parents=pm[(pm.S<2)&(pm.isol)&(pm.mover_ok)]
log(f"injection parents S<2 isol+mover_ok: {len(parents)}")
pres=[]
for mu_inj in (150,300,600,1200,2400):
    ok=0; N=300
    for k in range(N):
        i=rng.choice(parents.index.values); g=byid[i].copy(); row=parents.loc[i]
        pa=rng.uniform(0,2*np.pi); pe=mu_inj*np.cos(pa); pn=mu_inj*np.sin(pa)
        tref=g.mjd.mean()
        g["xic"]=g.xic.values+pe*(g.mjd.values-tref)/365.25/1000.0
        g["etac"]=g.etac.values+pn*(g.mjd.values-tref)/365.25/1000.0
        r=pm_from(g)
        S=np.sqrt((r[0]/row.sE)**2+(r[1]/row.sN)**2); mu=np.hypot(r[0],r[1])
        if S>=6 and mu>=250: ok+=1
    pres.append((mu_inj,ok,N)); log(f"INJECT mu={mu_inj}: {ok}/{N} = {ok/N:.3f}")
# split-half vet for passers
pas=pm[pm.gate].copy()
vet=[]
for i,row in pas.iterrows():
    g=byid[i]; rec={"id":i}
    for half in (0,1):
        sel=g[g.ie.values%2==half]
        # pm within half: need both epochs present
        if sel.epoch.nunique()<2: rec[f"pm{half}"]=np.nan; continue
        r=pm_from(sel); rec[f"pmE{half}"]=r[0]; rec[f"pmN{half}"]=r[1]
    if "pmE0" in rec and "pmE1" in rec:
        s=np.sqrt(2)*np.array([row.sE,row.sN])
        dd=np.array([rec["pmE0"]-rec["pmE1"],rec["pmN0"]-rec["pmN1"]])
        rec["split_diff_sig"]=float(np.sqrt(np.sum((dd/(np.sqrt(2)*s))**2)))  # diff err = sqrt(s0^2+s1^2)=s*sqrt2... s already half-sigma; keep simple
        rec["split_diff_masyr"]=float(np.hypot(dd[0],dd[1]))
    # per-filter F158-only PM
    sel=g[g.filt.astype(str)=="f158"]
    if sel.epoch.nunique()==2 and (sel.epoch==0).sum()>=2 and (sel.epoch==1).sum()>=2:
        r=pm_from(sel); rec["f158_pmE"]=r[0]; rec["f158_pmN"]=r[1]; rec["f158_mu"]=float(np.hypot(r[0],r[1]))
    vet.append(rec)
vet=pd.DataFrame(vet); vet.to_csv(f"{W}/passer_vet_p04.csv",index=False)
log("split-half / f158 vet:\n"+vet.to_string())
open(f"{W}/controls.txt","w").write("\n".join(lines)+"\n")
pd.DataFrame(pres,columns=["mu_inj","rec","n"]).to_csv(f"{W}/injections.csv",index=False)
print("DONE controls")
