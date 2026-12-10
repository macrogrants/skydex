"""TYC 1477-344-1: the 26 Gaia DR4 epoch RVs (not available to the parent) -- a model-free period scan, NOT a Keplerian fit.
Statistic: Lafler-Kinman string-length Theta(P) = sum (v[i+1]-v[i])^2 / sum (v-mean)^2 over phase-sorted points (small = smooth folded curve).
Controls: (1) shuffled RVs (can fail: how small does the minimum Theta get by chance over the same grid?);
          (2) the same scan on HD 241325 (known P = 942.7 d) and TYC 5538-1204-1 (P = 2534 d, longer than the RV span -> should NOT give a clean answer);
          (3) out-of-sample: the 2023 SDSS-V APOGEE velocity against the Gaia curve folded at each acceptable period."""
import csv, json, numpy as np
R=__import__("orbit").REPO_CODE; B="../out/gaia_bulk/"
def load(name):
    rows=list(csv.DictReader(open(B+name+"_rvs_epoch_parameters_single.csv")))
    rows=[r for r in rows if r["rv_validity_flag"]=="True"]
    return np.array([float(r["obs_time_rv"]) for r in rows]),np.array([float(r["radial_velocity"]) for r in rows]),np.array([float(r["radial_velocity_error"]) for r in rows])
def theta(t,v,P,t0=0.0):
    ph=np.mod((t-t0)/P,1); o=np.argsort(ph); vv=v[o]; d=np.diff(np.r_[vv,vv[0]])
    return np.sum(d**2)/np.sum((v-v.mean())**2)
def scan(t,v,pmin,pmax,n=6000):
    f=np.linspace(1/pmax,1/pmin,n); P=1/f; th=np.array([theta(t,v,p) for p in P]); return P,th
def night_bin(t,v,s,gap=0.6):
    o=np.argsort(t); t,v,s=t[o],v[o],s[o]; out=[]; i=0
    while i<len(t):
        j=i
        while j+1<len(t) and t[j+1]-t[i]<gap: j+=1
        w=1/s[i:j+1]**2; out.append((np.sum(w*t[i:j+1])/w.sum(),np.sum(w*v[i:j+1])/w.sum(),1/np.sqrt(w.sum()),j-i+1)); i=j+1
    return map(np.array,zip(*out))
res={}
for name,label in (("tyc-1477-344-1","TARGET"),("hd-241325","CONTROL known P=942.7 d"),("tyc-5538-1204-1","CONTROL P=2534 d > span")):
    t,v,s=load(name); tb,vb,sb,nb=night_bin(t,v,s); span=t.max()-t.min()
    P,th=scan(tb,vb,40.0,min(1600.0,1.2*span)); order=np.argsort(th); best=[]
    for i in order:
        if all(abs(P[i]-b[0])/b[0]>0.03 for b in best): best.append((float(P[i]),float(th[i])))
        if len(best)==5: break
    rng=np.random.default_rng(11); mins=[]
    for _ in range(400):
        vs=rng.permutation(vb); mins.append(min(theta(tb,vs,p) for p in P[::6]))
    mins=np.array(mins); pval=float((np.sum(mins<=best[0][1])+1)/(len(mins)+1))
    print(f"== {name} [{label}]: {len(t)} valid epochs -> {len(tb)} visits (binned within 0.6 d), span {span:.0f} d, RV range {vb.min():.1f}..{vb.max():.1f}")
    print("   best periods (d, Theta):",[(round(a,1),round(b,3)) for a,b in best]," shuffled-RV min Theta: median %.3f, 1st pct %.3f; p(shuffle <= obs) = %.4f"%(np.median(mins),np.percentile(mins,1),pval))
    res[name]=dict(label=label,n_epochs=int(len(t)),n_visits=int(len(tb)),span_d=float(span),best=best,shuffle_min_theta_median=float(np.median(mins)),shuffle_p=pval,visits=[dict(t=float(a),rv=float(b),err=float(c),n=int(d)) for a,b,c,d in zip(tb,vb,sb,nb)])
    if name=="tyc-1477-344-1":
        T,V,S=tb,vb,sb; Pgrid,Th=P,th
# acceptable periods for the target: Theta within a factor 1.5 of the minimum
ok=Pgrid[Th<=1.5*Th.min()]; grp=[]
for p in np.sort(ok):
    if grp and p-grp[-1][-1]<3: grp[-1].append(p)
    else: grp.append([p])
acc=[(float(min(g)),float(max(g)),float(g[np.argmin([theta(T,V,x) for x in g])])) for g in grp]
print("TARGET acceptable period windows (Theta <= 1.5 x min):",[(round(a,1),round(b,1),"best %.1f"%c) for a,b,c in acc])
# folded curve at the best period, and the out-of-sample APOGEE check
ap=json.load(open("../out/tyc1477_result.json")); apo=[e for e in ap["epochs"] if "APOGEE" in e["source"]][0]; t_ap=apo["jd"]-2455197.5; lam=[e for e in ap["epochs"] if "LRS" in e["source"]]; mrs=[e for e in ap["epochs"] if "MRS" in e["source"]][0]
i_min=np.argmin(V); t_dip=T[i_min]
def predict(P,tq,width=0.06):
    ph=np.mod((T-t_dip)/P,1); q=np.mod((tq-t_dip)/P,1); d=np.abs(ph-q); d=np.minimum(d,1-d); m=d<=width
    return (float(q),int(m.sum()),float(V[m].mean()) if m.any() else float("nan"),float(V[m].min()) if m.any() else float("nan"),float(V[m].max()) if m.any() else float("nan"))
checks=[]
for a,b,c in acc:
    for P in (a,c,b):
        q,n,mu,lo,hi=predict(P,t_ap); checks.append(dict(P=P,apogee_phase_after_dip=q,n_gaia_within_0p06_phase=n,gaia_mean=mu,gaia_min=lo,gaia_max=hi,apogee_rv=apo["rv"]))
        print(f"   P={P:7.1f} d: APOGEE (t={t_ap:.1f}) falls at phase {q:.3f} after the deepest dip; Gaia visits within +/-0.06 phase: n={n}, mean {mu:.2f} (range {lo:.2f}..{hi:.2f}); APOGEE {apo['rv']:.2f}")
Pb=acc[np.argmin([theta(T,V,c) for a,b,c in acc])][2]
fold=[dict(t=float(a),phase=float(np.mod((a-t_dip)/Pb,1)),rv=float(b),err=float(c)) for a,b,c in zip(T,V,S)]
print("folded at P=%.1f d (phase 0 = deepest Gaia dip, t=%.2f):"%(Pb,t_dip)); 
for f in sorted(fold,key=lambda f:f["phase"]): print("     phase %.3f  rv %6.2f +/- %.2f  (t=%.1f)"%(f["phase"],f["rv"],f["err"],f["t"]))
# other epochs against the Gaia series
for e in lam+[mrs]:
    tq=e["jd"]-2455197.5; j=np.argmin(np.abs(T-tq)); print(f"   {e['source'][:40]}: t={tq:.1f}, RV {e['rv']:+.2f}+/-{e['err']:.2f}; nearest Gaia visit {T[j]:.1f} ({T[j]-tq:+.1f} d): {V[j]:+.2f}")
res["target_acceptable_windows"]=acc; res["apogee_checks"]=checks; res["fold_best"]=dict(P=Pb,t_dip=float(t_dip),points=fold)
json.dump(res,open("../out/tyc1477_period_scan.json","w"),indent=1)
