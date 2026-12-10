"""Injection-recovery for the 4041396 phase test (subset B, 17 epochs): scramble the observed velocities over the epochs (destroys any real phase relation, keeps the real noise
distribution incl. non-Gaussian tails), add the orbit-predicted signal with amplitude K_true, refit.  Answers: (a) would the test have seen the predicted orbit? (b) how often does
a real signal of either sign give a K_fit as close to zero as observed?"""
import csv, json, numpy as np, importlib
from orbit import *
pt=importlib.import_module("13_orbit_phase_test")
rows=[r for r in csv.DictReader(open("../out/bh4041396_gaia_epoch_rv.csv")) if r["in_B"]=="True"]
t=np.array([float(r["obs_time_rv_days_from_J2010_TCB"]) for r in rows])-J2010_TO_REF; v=np.array([float(r["rv_kms"]) for r in rows]); s=np.array([float(r["rv_err_kms"]) for r in rows])
o=ORBITS["gaia-bh-4041396"]; sh=rv_shape(t,o["P"],o["e"],o["omega"],o["Tp"]); obs=pt.linfit(t,v,s,"gaia-bh-4041396")["K"]
rng=np.random.default_rng(3); out={"K_obs":float(obs)}
print("observed K_fit = %.2f km/s (n=%d)"%(obs,len(v)))
for K in (27.6,22.4,-22.4,-27.6,0.0):
    fits=[]
    for _ in range(4000):
        idx=rng.permutation(len(v)); vv=v[idx]+K*sh; ss=s[idx]; fits.append(pt.linfit(t,vv,ss,"gaia-bh-4041396")["K"])
    fits=np.array(fits); p=float(np.mean(fits<=obs)) if K>0 else float(np.mean(fits>=obs)) if K<0 else float(np.mean(np.abs(fits)>=abs(obs)))
    print("inject K=%+6.1f: recovered median %+6.1f, 16-84%% %+6.1f..%+6.1f; fraction with K_fit %s observed: %.4f"%(K,np.median(fits),*np.percentile(fits,[16,84]),"<=" if K>0 else ">=" if K<0 else "|.|>=",p))
    out[str(K)]=dict(median=float(np.median(fits)),p16=float(np.percentile(fits,16)),p84=float(np.percentile(fits,84)),p_as_extreme_as_observed=p)
json.dump(out,open("../out/bh4041396_injection.json","w"),indent=1)
