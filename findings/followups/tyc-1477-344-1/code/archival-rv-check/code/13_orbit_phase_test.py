"""Phase test of Gaia DR4 epoch RVs against a FIXED Gaia astrometric orbit (no orbital elements are refitted).
Model: RV(t) = gamma + K * s(t),  s(t) = cos(nu(t)+omega) + e cos(omega) from the catalogue P, e, omega, T_p.
Linear least squares gives the signed K and its error; the astrometric orbit predicts |K| (dark companion) but not its sign.
Controls: (1) permutation of RVs among epochs (can fail: tells how often noise gives this |K|/sigma);
          (2) the same code on HD 241325 and TYC 5538-1204-1, whose parents publish epoch RVs and a K;
          (3) chronological split halves.
usage: python3 13_orbit_phase_test.py            -> validation targets only
       python3 13_orbit_phase_test.py <zipfile> <orbit-name> [rv_lo rv_hi]   -> a Gaia EPOCH_PARAMETERS_RVS_SINGLE zip
"""
import sys, json, csv, zipfile, io, numpy as np
from orbit import *
def linfit(t,v,s,name):
    o=ORBITS[name]; sh=rv_shape(t,o["P"],o["e"],o["omega"],o["Tp"]); w=1/s**2
    A=np.vstack([np.ones_like(sh),sh]).T; C=np.linalg.inv(A.T@(A*w[:,None])); p=C@(A.T@(w*v))
    chi2=np.sum(w*(v-A@p)**2); g0=np.sum(w*v)/np.sum(w); chi2_const=np.sum(w*(v-g0)**2)
    return dict(gamma=p[0],K=p[1],eK=np.sqrt(C[1,1]),egamma=np.sqrt(C[0,0]),chi2=chi2,chi2_const=chi2_const,dof=len(v)-2,gamma_const=g0,shape_span=float(sh.max()-sh.min()))
def fixedK(t,v,s,name,K,sign):
    o=ORBITS[name]; sh=sign*K*rv_shape(t,o["P"],o["e"],o["omega"],o["Tp"]); w=1/s**2; g=np.sum(w*(v-sh))/np.sum(w)
    return dict(gamma=g,chi2=np.sum(w*(v-sh-g)**2))
def analyse(label,name,t,v,s,nperm=20000,seed=3):
    t,v,s=map(np.asarray,(t,v,s)); rng=np.random.default_rng(seed)
    f=linfit(t,v,s,name); Kp=K_of(ORBITS[name])
    # scale errors so that the best model has chi2/dof = 1 if it is worse than that (conservative)
    infl=max(1.0,np.sqrt(f["chi2"]/f["dof"])); z=f["K"]/(f["eK"]*infl)
    zs=np.empty(nperm)
    for i in range(nperm):
        idx=rng.permutation(len(v)); g=linfit(t,v[idx],s[idx],name); zs[i]=g["K"]/(g["eK"]*max(1.0,np.sqrt(g["chi2"]/g["dof"])))
    p_perm=float((np.sum(np.abs(zs)>=abs(z))+1)/(nperm+1))
    o=np.argsort(t); h=len(t)//2; halves=[]
    for idx in (o[:h],o[h:]):
        try: g=linfit(t[idx],v[idx],s[idx],name); halves.append(dict(n=int(len(idx)),K=float(g["K"]),eK=float(g["eK"]*max(1.0,np.sqrt(g["chi2"]/max(g["dof"],1)))),shape_span=g["shape_span"]))
        except Exception as e: halves.append(dict(error=str(e)))
    out=dict(label=label,orbit=name,n=int(len(v)),K_fit=float(f["K"]),eK_formal=float(f["eK"]),eK_scaled=float(f["eK"]*infl),error_inflation=float(infl),z=float(z),
             gamma_fit=float(f["gamma"]),egamma=float(f["egamma"]*infl),chi2_orbit_shape=float(f["chi2"]),chi2_constant=float(f["chi2_const"]),dof=int(f["dof"]),
             K_predicted_abs=float(Kp),shape_span_sampled=f["shape_span"],perm_p_value=p_perm,split_halves=halves,
             fixedK_plus=fixedK(t,v,s,name,Kp,+1),fixedK_minus=fixedK(t,v,s,name,Kp,-1))
    out["tension_with_+Kpred_sigma"]=float((f["K"]-Kp)/(f["eK"]*infl)); out["tension_with_-Kpred_sigma"]=float((f["K"]+Kp)/(f["eK"]*infl)); out["tension_with_zero_sigma"]=float(z)
    return out
def show(r):
    print(f"== {r['label']} (n={r['n']}): K_fit = {r['K_fit']:+.2f} +/- {r['eK_scaled']:.2f} km/s (formal {r['eK_formal']:.2f}, error inflation x{r['error_inflation']:.2f}); predicted |K| = {r['K_predicted_abs']:.2f}")
    print(f"   gamma = {r['gamma_fit']:+.2f} +/- {r['egamma']:.2f};  chi2 orbit-shape {r['chi2_orbit_shape']:.1f} vs constant {r['chi2_constant']:.1f} (dof {r['dof']});  sampled shape span {r['shape_span_sampled']:.2f} of max 2")
    print(f"   vs +K: {r['tension_with_+Kpred_sigma']:+.2f} sigma; vs -K: {r['tension_with_-Kpred_sigma']:+.2f} sigma; vs 0: {r['tension_with_zero_sigma']:+.2f} sigma; permutation p(|z|>=obs) = {r['perm_p_value']:.4f}")
    print("   split halves:",[ (h.get('n'),round(h.get('K',float('nan')),1),round(h.get('eK',float('nan')),1)) for h in r['split_halves']])
if __name__=="__main__":
    R=__import__("orbit").REPO_CODE; res=[]
    rows=list(csv.DictReader(open(R+"hd-241325/plot-epoch-rv.csv")))
    res.append(analyse("VALIDATION HD 241325 (parent K1 = 21.81)","hd-241325",[float(r["t_days_from_J2010_TCB"])-J2010_TO_REF for r in rows],[float(r["rv_kms"]) for r in rows],[float(r["rv_err_kms"]) for r in rows]))
    d=json.load(open(R+"tyc-5538-1204-1/results.json"))["rv_epochs"]
    res.append(analyse("VALIDATION TYC 5538-1204-1 (parent K1 = 13.56, astrometric orbit)","tyc-5538-1204-1",np.array(d["obs_time_tcb_days_j2010"])-J2010_TO_REF,d["radial_velocity_kms"],d["radial_velocity_error_kms"]))
    if len(sys.argv)>=3:
        z=zipfile.ZipFile(sys.argv[1]); nm=[n for n in z.namelist() if n.lower().endswith(".csv")][0]
        rows=list(csv.DictReader(io.StringIO(z.read(nm).decode())))
        def fl(x):
            try: return float(x)
            except: return float("nan")
        t=np.array([fl(r["obs_time_rv"]) for r in rows])-J2010_TO_REF; v=np.array([fl(r["radial_velocity"]) for r in rows]); s=np.array([fl(r["radial_velocity_error"]) for r in rows])
        ok=np.isfinite(t)&np.isfinite(v)&np.isfinite(s)&(s>0)
        print("epoch rows:",len(rows),"finite:",int(ok.sum()),"columns:",list(rows[0].keys()))
        res.append(analyse(f"{sys.argv[2]} all finite epochs",sys.argv[2],t[ok],v[ok],s[ok]))
        if len(sys.argv)>=5:
            lo,hi=float(sys.argv[3]),float(sys.argv[4]); m=ok&(v>=lo)&(v<=hi)
            res.append(analyse(f"{sys.argv[2]} epochs inside Gaia's robust interval [{lo},{hi}]",sys.argv[2],t[m],v[m],s[m]))
        json.dump(res,open(f"../out/phase_test_{sys.argv[2]}.json","w"),indent=1)
    else: json.dump(res,open("../out/phase_test_validation.json","w"),indent=1)
    for r in res: show(r)
