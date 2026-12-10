"""Gaia DR4 4041396206419566464: do Gaia's own RVS epoch velocities (not used by the parent) follow the astrometric orbit?
Orbit: Gaia DR4 nss_two_body_orbit 'Orbital' solution, held fixed.  Subsets are defined from Gaia's flags before any fit:
  A = rv_validity_flag True;  B = every epoch within 60 km/s of the median (drops the four gross outliers);  C = B without epochs whose rv_outlier_probability >= 0.9."""
import csv, json, numpy as np, importlib
from orbit import *
pt=importlib.import_module("13_orbit_phase_test")
rows=list(csv.DictReader(open("../out/gaia_bulk/gaia-bh-4041396_rvs_epoch_parameters_single.csv")))
t=np.array([float(r["obs_time_rv"]) for r in rows])-J2010_TO_REF; v=np.array([float(r["radial_velocity"]) for r in rows]); s=np.array([float(r["radial_velocity_error"]) for r in rows])
valid=np.array([r["rv_validity_flag"]=="True" for r in rows]); pout=np.array([float(r["rv_outlier_probability"] or "nan") for r in rows])
med=np.median(v); B=np.abs(v-med)<60; C=B&(pout<0.9)
name="gaia-bh-4041396"; o=ORBITS[name]
print("n epochs",len(v),"valid",valid.sum(),"B",B.sum(),"C",C.sum(),"median RV %.1f"%med, "per-transit expected S/N:",sorted(round(float(r["expected_sig_to_noise"]),1) for r in rows)[::5])
res=[]
for lab,m in (("A: Gaia-valid epochs",valid),("B: within 60 km/s of median",B),("C: B and outlier probability < 0.9",C)):
    r=pt.analyse(f"Gaia DR4 4041396206419566464, {lab}",name,t[m],v[m],s[m]); pt.show(r); res.append(r)
# K prediction with uncertainties
Ks=[]; rng=np.random.default_rng(5)
for _ in range(20000):
    P=o["P"]+rng.normal()*o["eP"]; e=float(np.clip(o["e"]+rng.normal()*o["ee"],0,0.95))
    Ks.append(K_from_astrometry(o["a0"]+rng.normal()*o["ea0"],o["plx"]+rng.normal()*o["eplx"],P,e,o["inc"]+rng.normal()*o["einc"]))
Kq=np.percentile(Ks,[16,50,84]); print("predicted |K| (raw DR4 NSS parallax): %.1f (16-84%%: %.1f-%.1f) km/s"%(Kq[1],Kq[0],Kq[2]))
Kzp=K_from_astrometry(o["a0"],o["plx"]+0.052,o["P"],o["e"],o["inc"]); print("with the parent's +0.052 mas zero-point: |K| = %.1f km/s"%Kzp)
# sensitivity to the orbit's own phase uncertainty: shift T_p and P within 1 sigma
sens=[]
for dTp in (-1,0,1):
    for dP in (-1,0,1):
        ORBITS["tmp"]=dict(o,Tp=o["Tp"]+dTp*o["eTp"],P=o["P"]+dP*o["eP"]); f=pt.linfit(t[B],v[B],s[B],"tmp"); infl=max(1,np.sqrt(f["chi2"]/f["dof"])); sens.append((dTp,dP,round(float(f["K"]),1),round(float(f["eK"]*infl),1)))
print("subset B, K_fit for (dTp,dP) in units of 1 sigma:",sens)
tab=[dict(obs_time_rv_days_from_J2010_TCB=float(r["obs_time_rv"]),rv_kms=float(r["radial_velocity"]),rv_err_kms=float(r["radial_velocity_error"]),rv_validity_flag=r["rv_validity_flag"],rv_invalid_reason=r["rv_invalid_reason"],
          rv_outlier_probability=r["rv_outlier_probability"],expected_sig_to_noise=float(r["expected_sig_to_noise"]),in_A=bool(a),in_B=bool(b),in_C=bool(c),
          orbit_shape=float(rv_shape(tt,o["P"],o["e"],o["omega"],o["Tp"])[0]),orbit_phase=float(np.mod((tt-o["Tp"])/o["P"],1))) for r,tt,a,b,c in zip(rows,t,valid,B,C)]
w=csv.DictWriter(open("../out/bh4041396_gaia_epoch_rv.csv","w",newline=""),fieldnames=list(tab[0].keys())); w.writeheader(); w.writerows(tab)
json.dump(dict(tests=res,K_pred_16_50_84=list(map(float,Kq)),K_pred_zp_corrected=float(Kzp),phase_sensitivity_subset_B=sens,median_rv=float(med)),open("../out/bh4041396_result.json","w"),indent=1)
