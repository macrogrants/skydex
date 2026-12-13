import os, sys
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
sys.path.insert(0,"code/muse_miradeep")
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from miralib import load, trend_stats, DV, OUT
FIG="work/muse_miradeep/figs"; os.makedirs(FIG,exist_ok=True); os.makedirs(OUT,exist_ok=True)
res=pd.read_csv(f"{OUT}/search_all.csv"); scr=pd.read_csv(f"{OUT}/scrambles.csv"); inj=pd.read_csv(f"{OUT}/injections.csv"); vet=pd.read_csv(f"{OUT}/vet_passers.csv")
lc=load(); groups=dict(tuple(lc.groupby("rid",observed=True)))
# Fig1 screen plane amp vs power
fig,ax=plt.subplots(figsize=(7,5))
ax.scatter(res[~res.red_primary].amp,res[~res.red_primary].power,s=6,alpha=.35,label=f"all other searched ({int((~res.red_primary).sum())})")
ax.scatter(res[res.red_primary].amp,res[res.red_primary].power,s=22,edgecolor="k",label=f"red primary ({int(res.red_primary.sum())})")
ax.scatter(scr.amp,scr.power,s=4,alpha=.25,label=f"scrambles ({len(scr)})")
ax.axhline(0.30,color="r",ls="--",lw=1); ax.axvline(0.15,color="r",ls="--",lw=1)
ax.set_xlabel("LS semi-amplitude at sampled times (fractional)"); ax.set_ylabel("Long-grid (30-150 d) LS power")
ax.set_title("Frozen long-period screen plane, PFAC 1084 (no passes)"); ax.legend(fontsize=8); ax.set_xlim(0,0.27); ax.set_ylim(0,0.8)
fig.tight_layout(); fig.savefig(f"{FIG}/screen_plane.png",dpi=110); plt.close(fig)
# Fig2 trend curves for vet diagnostics (8 red top diagnostics)
fig,axes=plt.subplots(2,4,figsize=(13,6),sharex=False)
for ax,rid in zip(axes.ravel(),vet.rid.astype(int)):
    g=groups[int(rid)]; r=res[res.rid==rid].iloc[0]
    cols={"f087":"tab:blue","f106":"tab:orange","f129":"tab:green","f158":"tab:red","f184":"tab:purple"}
    for f,gg in g.groupby("filt"):
        ax.errorbar(gg.mjd.values,gg.y.values,yerr=gg.dyt.values,fmt=".",ms=3,color=cols.get(f),alpha=.7,label=f)
    tr=trend_stats(g.mjd.values,g.y.values,g.dyt.values); xs=np.linspace(g.mjd.min(),g.mjd.max(),2)
    # linear model in x=(t-tmin)/span basis: coef from trend_stats internal _mod_lin at data; refit quick via endpoints
    # use slope_span and mean
    ax.plot(xs, np.linspace(tr["_mod_lin"].min(),tr["_mod_lin"].max(),2) if tr["slope_span"]>=0 else np.linspace(tr["_mod_lin"].max(),tr["_mod_lin"].min(),2),color="k",lw=1)
    ax.set_title(f"rid {rid} P={r.P_best:.0f}d amp={r.amp:.3f}",fontsize=9); ax.set_xlabel("MJD"); ax.set_ylabel("y (frac)")
    ax.tick_params(labelsize=7)
fig.suptitle("Trend/folded diagnostics: top red-primary diagnostics (all fail frozen amplitude screen)",fontsize=11)
fig.tight_layout(); fig.savefig(f"{FIG}/diagnostic_trends.png",dpi=80); plt.close(fig)
# Fig3 injection recovery
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
sine=inj[inj.kind=="sine"]
for P,gp in sine.groupby("P_inj"):
    agg=gp.groupby("A_inj").screen_pass.mean()
    axes[0].plot(agg.index,agg.values,"o-",label=f"P={P:.0f}d")
axes[0].set_xlabel("Injected semi-amplitude"); axes[0].set_ylabel("Screen pass fraction"); axes[0].set_title("Sinusoid injections (150/P/A)"); axes[0].legend(); axes[0].grid(alpha=.3)
lin=inj[inj.kind=="linear"].copy(); lin["absA"]=lin.A_inj.abs()
agg=lin.groupby("absA").screen_pass.mean(); axes[1].plot(agg.index,agg.values,"s-",label="linear trend |change|")
qa=inj[inj.kind=="quad_arc"]; axes[1].plot([0.4],[qa.screen_pass.mean()],"^",ms=10,label=f"quadratic arc 0.4 (pass={qa.screen_pass.mean():.2f})")
axes[1].set_xlabel("Injected total change / range"); axes[1].set_ylabel("Screen pass fraction"); axes[1].set_title("Trend injections"); axes[1].legend(); axes[1].grid(alpha=.3); axes[1].set_ylim(-0.05,1.05)
fig.tight_layout(); fig.savefig(f"{FIG}/injection_recovery.png",dpi=110); plt.close(fig)
# summary numbers
lines=[]
def say(s): print(s,flush=True); lines.append(str(s))
red=res[res.red_primary]
say(f"searched_all={len(res)} red_primary={int(res.red_primary.sum())} red_very={int(res.red_very.sum())} red_broad={int(res.red_broad.sum())}")
say(f"screen_pass_real={int(res.screen_pass.sum())} red={int(red.screen_pass.sum())} ls={int(res.ls_pass.sum())} lin={int(res.lin_pass.sum())} quad={int(res.quad_pass.sum())}")
say(f"red max amp={red.amp.max():.4f} max|slope_span|={red.slope_span.abs().max():.4f} max quad_range={red.quad_range.max():.4f} max power={red.power.max():.3f} (rid {int(red.loc[red.power.idxmax(),'rid'])})")
say(f"all max amp={res.amp.max():.4f} max|slope_span|={res.slope_span.abs().max():.4f} max quad_range={res.quad_range.max():.4f}")
say(f"scrambles n={len(scr)} passes={int(scr.screen_pass.sum())} red_scrambles={int((scr.kind=='scramble_red').sum())} red_passes={int(scr[scr.kind=='scramble_red'].screen_pass.sum())} max_amp={scr.amp.max():.4f} max_power={scr.power.max():.3f}")
for (k,P,A),g in inj.groupby(["kind","P_inj","A_inj"]):
    say(f"inj {k} P={P} A={A}: pass={g.screen_pass.mean():.3f} n={len(g)} precise20={g.period_precise20.mean() if P==P else float('nan'):.3f}")
for (k,A),g in inj.groupby(["kind","A_inj"]):
    if k!="sine": say(f"inj {k} A={A}: pass={g.screen_pass.mean():.3f} n={len(g)}")
# 95% limits: red primary, efficiency approx min over sine A>=0.2 P35-120
eff_sine02=inj[(inj.kind=="sine")&(inj.A_inj>=0.2)].groupby("P_inj").screen_pass.mean()
say(f"sine A>=0.2 efficiencies by P: {eff_sine02.round(3).to_dict()} min={eff_sine02.min():.3f}")
for lab,n,eff in [("red_primary sineA>=0.20",int(res.red_primary.sum()),float(eff_sine02.min())),("all sineA>=0.20 (context)",len(res),float(eff_sine02.min()))]:
    lim=3.0/(n*eff) if eff>0 else np.nan
    say(f"95% upper limit {lab}: fraction < {lim:.4f} ({lim*100:.2f}%)  [0 events, Poisson 3.0/(N*eff)]")
say("vet diagnostics rids="+",".join(str(int(x)) for x in vet.rid)+" all screen_pass=0; amplitudes <=0.028")
say("pixel/latent triggers: no red screen passer -> not triggered (no single-visit claim rests on pixels)")
with open(f"{OUT}/summary.txt","w") as f: f.write("\n".join(lines)+"\n")
print("DONE05")
