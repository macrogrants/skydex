import os, sys
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
sys.path.insert(0,"code/muse_ceph")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cephlib import load, tmpl_s, OUT
os.makedirs("work/muse_ceph/figs",exist_ok=True)
res=pd.read_csv(f"{OUT}/search_all.csv"); scr=pd.read_csv(f"{OUT}/scrambles.csv"); inj=pd.read_csv(f"{OUT}/injections.csv")
vet=pd.read_csv(f"{OUT}/vet_passers.csv") if os.path.exists(f"{OUT}/vet_passers.csv") else pd.DataFrame()
freq=np.load(f"{OUT}/freq_grid.npy")
lc=load(); groups=dict(tuple(lc.groupby("rid",observed=True)))
# claim-ready evaluation (RULES sec.6) for tier1 screen passers
def claim_ready(row_v):
    checks=[]
    checks.append(("screen_tier1", bool(row_v.screen_pass==1 and row_v.tier1)))
    checks.append(("replication", bool(row_v.n_filt_ok>=2 and row_v.n_split_ok==2)))
    checks.append(("scramble_p<0.01", bool(row_v.p_scramble200<0.01)))
    checks.append(("sine_best", bool(row_v.dchi2_tmpl>=1.10*row_v.dchi2_sine_sameP and (not np.isfinite(row_v.deepvar_sine_dchi2) or row_v.dchi2_tmpl>row_v.deepvar_sine_dchi2))))
    checks.append(("flag_sens", bool(np.isfinite(row_v.flag_A) and row_v.flag_A>=0.20 and row_v.flag_A>=0.5*row_v.A_ptp)))
    checks.append(("ensemble_sens", bool(row_v.unc_A>=0.20 and row_v.unc_A>=0.5*row_v.A_ptp)))
    checks.append(("wildcell_sens", bool(np.isfinite(row_v.drop_A) and row_v.drop_A>=0.20 and row_v.drop_A>=0.5*row_v.A_ptp)))
    checks.append(("aperture", bool(np.isfinite(row_v.aper_ratio_diff) and row_v.aper_ratio_diff<=0.25)))
    return checks
claim=[]
if len(vet):
    for r in vet.itertuples():
        ch=claim_ready(r); claim.append(dict(rid=int(r.rid),all_1_to_8=all(v for _,v in ch),checks=";".join(f"{k}={'PASS' if v else 'FAIL'}" for k,v in ch)))
claimdf=pd.DataFrame(claim); claimdf.to_csv(f"{OUT}/claim_ready.csv",index=False)
n_claim=int(claimdf.all_1_to_8.sum()) if len(claimdf) else 0
# Fig1 screen plane
fig,ax=plt.subplots(figsize=(7,5))
ax.scatter(res.loc[~res.tier1,"A_ptp"],res.loc[~res.tier1,"dchi2_tmpl"],s=4,alpha=0.4,label="non-Tier1 real")
ax.scatter(res.loc[res.tier1,"A_ptp"],res.loc[res.tier1,"dchi2_tmpl"],s=4,alpha=0.5,label=f"Tier1 real (n={int(res.tier1.sum())})")
ax.scatter(scr.A_ptp,scr.dchi2_tmpl,s=3,alpha=0.25,label=f"scrambles (n={len(scr)})")
ax.axhline(60,color="red",ls="--"); ax.axvline(0.30,color="red",ls="--")
ax.set_xlabel("best template peak-to-peak amplitude A_ptp (fractional)"); ax.set_ylabel("dchi2_template vs constant")
ax.set_title(f"Cepheid-template screen (P=1-50 d): real {int(res.screen_pass.sum())} pass, Tier1 {int(res.loc[res.tier1,'screen_pass'].sum())}, scrambles {int(scr.screen_pass.sum())}/{len(scr)}")
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig("work/muse_ceph/figs/screen_plane.png",dpi=110); plt.close(fig)
# Fig2 folded diagnostics (vet rids)
rids=list(vet.rid.astype(int)) if len(vet) else []
if rids:
    ncols=3; nrows=int(np.ceil(len(rids)/ncols)); fig,axes=plt.subplots(nrows,ncols,figsize=(11,3.2*nrows),squeeze=False)
    for ax,rid in zip(axes.flat,rids):
        g=groups[rid]; f0=res[res.rid==rid].iloc[0]; t=g.mjd.values; t0=float(t.min())
        ph=np.mod((t-t0)/f0.P_best,1.0)
        for filt,gg in g.groupby("filt"):
            m=g.filt.values==filt; ax.scatter(np.mod((t[m]-t0)/f0.P_best,1.0),g.y.values[m],s=7,alpha=0.7,label=filt)
        xs=np.linspace(0,1,200); ax.plot(xs,f0.A_ptp*tmpl_s(xs+f0.phi_best,float(f0.r_best))- (f0.A_ptp*0.5),color="k",lw=1.2,label="template (shifted)")
        # note: template plotted with median offset approx -A/2 for display relative to y median ~0; label says shifted
        ax.axhline(0,color="gray",lw=0.5); ax.set_title(f"rid {rid} P={f0.P_best:.2f}d r={f0.r_best} A={f0.A_ptp:.3f} pass={int(f0.screen_pass)}",fontsize=9)
        ax.set_xlabel("phase"); ax.set_ylabel("y (frac)")
    for ax in axes.flat[len(rids):]: ax.axis("off")
    fig.tight_layout(); fig.savefig("work/muse_ceph/figs/folded_diagnostics.png",dpi=80); plt.close(fig)
# Fig3 injections
fig,axes=plt.subplots(1,3,figsize=(13,4))
for ax,r_true in zip(axes,(0.15,0.30,0.22)):
    sub=inj[inj.r_true==r_true]
    for P in (1.7,3.5,9.0,25.0,45.0):
        s=sub[sub.P_inj==P].groupby("A_inj").screen_pass.mean()
        ax.plot(s.index,s.values,marker="o",label=f"P={P}d")
    ax.set_title(f"r_true={r_true}"); ax.set_xlabel("injected A_ptp"); ax.set_ylabel("screen pass fraction (n=100/P/A)"); ax.set_ylim(-0.03,1.03); ax.legend(fontsize=8)
# third axis note in title
fig.suptitle("Injection recovery through frozen template screen (100 curves per config)")
fig.tight_layout(); fig.savefig("work/muse_ceph/figs/injection_recovery.png",dpi=110); plt.close(fig)
# Summary
tier1=res[res.tier1]; non=res[~res.tier1]
injg=inj.groupby(["r_true","P_inj","A_inj"]).screen_pass.agg(["mean","size"]).reset_index()
def eff_min(r,A):
    s=injg[(injg.r_true==r)&(injg.A_inj==A)]["mean"]; return float(s.min()) if len(s) else np.nan
def eff_mean(r,A):
    s=injg[(injg.r_true==r)&(injg.A_inj==A)]["mean"]; return float(s.mean()) if len(s) else np.nan
N1=int(res.tier1.sum())
lines=[]
lines.append(f"searched_all={len(res)} tier1={N1} tier2_broad={int(res.tier2.sum())} tier2only={int((res.tier2&~res.tier1).sum())} outside_tier2={int((~res.tier2).sum())}")
lines.append(f"mag tiers all: "+"; ".join([f"{lo}-{hi}={int(((res.mag_f158>=lo)&(res.mag_f158<hi)).sum())}" for lo,hi in [(17,19),(19,20.5),(20.5,22.01)]]))
lines.append(f"mag tiers tier1: "+"; ".join([f"{lo}-{hi}={int(((res.mag_f158>=lo)&(res.mag_f158<hi)&res.tier1).sum())}" for lo,hi in [(17,19),(19,20.5),(20.5,22.01)]]))
lines.append(f"screen_pass_real={int(res.screen_pass.sum())} tier1={int(tier1.screen_pass.sum())} tier2only={int(res.loc[res.tier2&~res.tier1,'screen_pass'].sum())} outside={int(res.loc[~res.tier2,'screen_pass'].sum())}")
lines.append(f"tier1 max A_ptp={tier1.A_ptp.max():.4f} (rid {int(tier1.loc[tier1.A_ptp.idxmax(),'rid'])}) max dchi2={tier1.dchi2_tmpl.max():.1f} (rid {int(tier1.loc[tier1.dchi2_tmpl.idxmax(),'rid'])}) max power={tier1.template_power.max():.3f} (rid {int(tier1.loc[tier1.template_power.idxmax(),'rid'])})")
lines.append(f"all max A_ptp={res.A_ptp.max():.4f} max dchi2={res.dchi2_tmpl.max():.1f}")
lines.append(f"scrambles n={len(scr)} passes={int(scr.screen_pass.sum())} tier1_scrambles={int((scr.kind=='scramble_tier1').sum())} tier1_passes={int(scr.loc[scr.kind=='scramble_tier1','screen_pass'].sum())} maxA={scr.A_ptp.max():.4f} maxdchi2={scr.dchi2_tmpl.max():.1f}")
for r in injg.r_true.unique():
    for A in sorted(injg.A_inj.unique()):
        sub=injg[(injg.r_true==r)&(injg.A_inj==A)]
        lines.append(f"inj r={r} A={A}: "+" ".join([f"P{P}:pass={row['mean']:.3f}(n={int(row['size'])}) prec3={inj[(inj.r_true==r)&(inj.P_inj==P)&(inj.A_inj==A)].period_precise3.mean():.3f}" for P,row in zip(sub.P_inj,sub.to_dict("records"))]))
for A in (0.30,0.50):
    for r in (0.15,0.30):
        e=eff_min(r,A); lines.append(f"95% limit tier1 A_ptp>={A} r={r}: fraction < {3.0/(N1*e) if e>0 else np.inf:.4f} [{ '0 events, Poisson 3.0/(N*eff_min)' }] eff_min={e:.3f} eff_mean={eff_mean(r,A):.3f} N={N1}")
lines.append(f"vet diagnostics rids={rids} claim_ready_1to8={n_claim}")
if len(claimdf): lines.append(claimdf.to_string(index=False))
lines.append(f"pixel/latent triggers: tier1 screen passers passing vet 1-8 = {n_claim}; pixel spot-check {'RUN' if n_claim else 'not triggered (no claim-ready passer)'}; latent: no single-visit claim rests on pixels; AB>=17 self-latent negligible (recorded in RULES sec.6.10)")
lines.append("dedupe: vet table records in_deepvar_diag / in_miradeep_diag per rid")
open(f"{OUT}/summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines)); print("DONE05")
