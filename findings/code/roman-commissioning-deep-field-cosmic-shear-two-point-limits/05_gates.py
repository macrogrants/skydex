import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
R="work/muse_shear2pt/results"
XI=pd.read_csv(f"{R}/xi_profiles.csv"); SM=pd.read_csv(f"{R}/summary_stats.csv")
DG=pd.read_csv(f"{R}/diagnostics.csv"); PL=pd.read_csv(f"{R}/planted_profiles.csv")
RT=pd.read_csv(f"{R}/random_rotations.csv")
def get(scope,kind,stat):
    r=SM[(SM.scope.astype(str)==str(scope))&(SM.kind==kind)&(SM.stat==stat)]
    return r.iloc[0] if len(r) else None
def combine(rows):
    v=np.array([r.wmean_diag for r in rows],float); e=np.array([r.wmean_diag_err for r in rows],float)
    ok=np.isfinite(v)&np.isfinite(e)&(e>0); w=1/e[ok]**2
    return float(np.sum(w*v[ok])/np.sum(w)),float(np.sqrt(1/np.sum(w)))
gates=[]
pool=get("pooled","primary","plus")
poolp=XI[XI.prog=="pooled"].sort_values("rlo")
g1_bins_ok=bool(np.all(poolp[poolp.rlo>=60].xi_plus.values>0))
g1_sig=float(pool.wmean_diag/pool.wmean_diag_err); g1=bool(g1_sig>5 and g1_bins_ok)
gates.append(dict(gate="G1",pass_=g1,detail=f"pooled xi_plus 60-480 {pool.wmean_diag:+.3e} +- {pool.wmean_diag_err:.3e} diag-jk ({g1_sig:.2f} sigma), all bins >0: {g1_bins_ok}"))
flds={}
for pr in ["1062","1084"]:
    r=get(pr,"primary","plus"); flds[pr]=r
g2=bool(all(float(flds[p].wmean_diag/flds[p].wmean_diag_err)>2 for p in flds))
gates.append(dict(gate="G2",pass_=g2,detail="; ".join(f"{p} {float(flds[p].wmean_diag):+.3e}+-{float(flds[p].wmean_diag_err):.3e} ({float(flds[p].wmean_diag/flds[p].wmean_diag_err):+.2f} sigma)" for p in flds)))
g3ok=True; g3d=[]
for stat,col in [("plus_imag","xi_plus_imag"),("minus_imag","xi_minus_imag")]:
    r=get("pooled","primary",stat); s=abs(float(r.wmean_diag/r.wmean_diag_err)); mx=float(np.max(np.abs(poolp[col].values/poolp[col+"_jk"].values)))
    g3d.append(f"{stat} wmean {float(r.wmean_diag):+.3e}+-{float(r.wmean_diag_err):.3e} ({s:.2f} sigma), max bin {mx:.2f} sigma")
    g3ok=g3ok and (s<2) and (mx<=3)
gates.append(dict(gate="G3",pass_=bool(g3ok),detail="; ".join(g3d)))
ss=combine([get(p,"star_star","plus") for p in ["1062","1084"] if get(p,"star_star","plus") is not None])
sg=combine([get(p,"star_galaxy","plus") for p in ["1062","1084"] if get(p,"star_galaxy","plus") is not None])
ss_ub=abs(ss[0])+1.96*ss[1]
g4=bool(abs(ss[0]/ss[1])<2.5 and abs(sg[0]/sg[1])<2.5 and float(pool.wmean_diag)>3*ss_ub)
gates.append(dict(gate="G4",pass_=g4,detail=f"star-star combined {ss[0]:+.3e}+-{ss[1]:.3e} ({ss[0]/ss[1]:+.2f} sigma), UB95|ss|={ss_ub:.3e}; star-galaxy {sg[0]:+.3e}+-{sg[1]:.3e} ({sg[0]/sg[1]:+.2f} sigma); galaxy >3xUB95: {float(pool.wmean_diag)>3*ss_ub}"))
rp=RT[RT.scope=="pooled"]
g5max=float(np.max(np.abs(rp.trial_mean.values/rp.trial_std.values))) if len(rp) else np.nan
g5=bool(g5max<2)
gates.append(dict(gate="G5",pass_=g5,detail=f"pooled random-rotation max |trial_mean|/trial_std over bins/stats = {g5max:.3f} (frozen literal criterion, lenient)"))
plp=PL[PL.scope=="pooled"].sort_values("bin")
plant_pass=bool(np.all(np.abs((plp.diff_plus-plp.planted_truth_plus).values)<=3*np.abs(plp.jk_plus.values)))
# shape-noise expectation pooled
sigcomps=[]
for pr in ["1062","1084"]:
    M=pd.read_parquet(f"{R}/sources_{pr}.parquet")
    m=(M.m158.values>=20)&(M.m158.values<=24)&(M.frac_ext.values>=0.5)&(M.semi_med.values>=0.20)&(M.nn_med.values>=1.0)&(M.eabs_c.values<0.9)
    sigcomps.append(1.4826*np.median(np.abs(np.concatenate([M.e1c.values[m],M.e2c.values[m]])-np.median(np.concatenate([M.e1c.values[m],M.e2c.values[m]])))))
sigc=float(np.mean(sigcomps))
bins3=poolp[poolp.rlo>=60]
var_bin=(sigc**2)**2/np.maximum(bins3.npairs.values,1)  # var(xi) approx sigma_comp^4/Npairs
# weights used in diag wmean
e=bins3.xi_plus_jk.values; w=(1/e**2); wn=w/w.sum()
shape_err=float(np.sqrt(np.sum(wn**2*var_bin)))
jk_scalar=float(pool.wmean_jktrial_err) if np.isfinite(pool.wmean_jktrial_err) else float(pool.wmean_diag_err)
g6=bool(g2 and plant_pass and jk_scalar<=2*shape_err)
mx=float(np.max(np.abs((plp.diff_plus-plp.planted_truth_plus).values/np.abs(plp.jk_plus.values))))
gates.append(dict(gate="G6",pass_=g6,detail=f"per-field G2={g2}; planted pooled pass={plant_pass} (max|diff-truth|/jk {mx:.3f}); jk scalar err {jk_scalar:.3e} vs 2x shape-noise {2*shape_err:.3e} (sigma_comp={sigc:.3f})"))
G=pd.DataFrame(gates); G.to_csv(f"{R}/gate_results.csv",index=False)
detected=bool(G["pass_"].all())
print(G.to_string(index=False)); print("DETECTED",detected)
# systematics budget
rows=[]
rows.append(dict(item="galaxy_xi_plus_pooled_wmean_60_480",value=float(pool.wmean_diag),err=float(pool.wmean_diag_err),note="diag-jk; scalar-jk err in summary_stats" ))
rows.append(dict(item="galaxy_xi_plus_UL95_60_480",value=float(pool.wmean_diag+1.96*pool.wmean_diag_err),err=np.nan,note="estimate+1.96 sigma_diagjk" ))
rows.append(dict(item="star_star_xi_plus_combined",value=ss[0],err=ss[1],note="PSF leakage floor estimator" ))
rows.append(dict(item="star_galaxy_xi_plus_combined",value=sg[0],err=sg[1],note="PSF leakage cross term" ))
for stat in ["plus_imag","minus_imag"]:
    r=get("pooled","primary",stat); rows.append(dict(item=f"parity_{stat}_pooled",value=float(r.wmean_diag),err=float(r.wmean_diag_err),note="B-mode/parity null" ))
unc=DG[DG.kind=="uncorrected"]
for lo in [60.,120.,240.]:
    d=unc[np.isclose(unc.rlo,lo)]; rows.append(dict(item=f"uncorr_minus_corr_bin_{int(lo)}",value=float(np.average(d.diff_plus,weights=d.npairs)),err=np.nan,note="PSF subtraction impact per bin (pair-weighted fields)" ))
rows.append(dict(item="random_rotation_scatter_max_trialstd",value=float(rp.trial_std.max()),err=np.nan,note="max over pooled bins/stats of trial std" ))
rows.append(dict(item="shape_noise_sigma_comp",value=sigc,err=np.nan,note="MAD sigma of e1c/e2c primary eligible pooled fields" ))
rows.append(dict(item="shape_noise_wmean_err_expected",value=shape_err,err=np.nan,note="sigma_comp^2/sqrt(Npairs) combined bins" ))
try:
    PV=pd.read_csv(f"{R}/psf_vectors.csv")
    for pr in ["1062","1084"]:
        rows.append(dict(item=f"psf_vector_median_{pr}",value=float(PV[PV.prog.astype(str)==pr].psf_abs.median()),err=np.nan,note=f"own exp-det median vectors, n={int((PV.prog.astype(str)==pr).sum())}" ))
except Exception as e: print(e)
B=pd.DataFrame(rows); B.to_csv(f"{R}/systematics_budget.csv",index=False)
print(B.to_string(index=False))
open(f"{R}/verdict.txt","w").write(("DETECTED" if detected else "BOUNDED_NULL")+chr(10))
