"""Verdicts (RULES sec.4), figures, summary.txt, tables bundle."""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_wdforced/results"; FIGS="work/muse_wdforced/figs"; os.makedirs(FIGS,exist_ok=True)
m=pd.read_csv(f"{OUT}/forced_measurements.csv"); gr=pd.read_csv(f"{OUT}/forced_groups.csv")
lat=pd.read_csv(f"{OUT}/latent.csv") if os.path.exists(f"{OUT}/latent.csv") else pd.DataFrame()
def istrue(v): return str(v).lower() in ("true","1")
gr["forced_pass_b"]=gr.forced_pass.map(istrue)
# latent per (target,visit): max final frac
latmax={}
if len(lat):
    for (tid,vis),g in lat.groupby(["target_id","visit"]):
        latmax[(tid,int(vis))]=float(np.nanmax(g.latent_frac_of_dev.values)) if np.isfinite(g.latent_frac_of_dev.values).any() else 0.0
def latent_fail(tid,vis):
    return latmax.get((tid,int(vis)),0.0)>=0.20
def cent_fail(row):
    return pd.notna(row.get("cent_shift_arcsec")) and float(row.cent_shift_arcsec)>=0.3
planted=open(f"{OUT}/planted.txt").read() if os.path.exists(f"{OUT}/planted.txt") else "missing"
planted_ok=("True" in planted)
verdicts=[]
for tid,g in gr.groupby("target_id"):
    role=str(g.role.iloc[0]); name=str(g["name"].iloc[0])
    byv={int(r.visit):r for _,r in g.iterrows()}
    v0=byv.get(0); v1=byv.get(1)
    def passes(r):
        return bool(r is not None and istrue(r.forced_pass) and not latent_fail(tid,int(r.visit)) and not cent_fail(r))
    def rawpass(r): return bool(r is not None and istrue(r.forced_pass))
    p0,p1=passes(v0),passes(v1)
    latfail_any = (v0 is not None and rawpass(v0) and latent_fail(tid,0)) or (v1 is not None and rawpass(v1) and latent_fail(tid,1))
    centfail_any = (v0 is not None and rawpass(v0) and cent_fail(v0)) or (v1 is not None and rawpass(v1) and cent_fail(v1))
    if v0 is None or int(v0.get("n",0))<2:
        verdict="indeterminate" if role!="disc" else "indeterminate"
        reason="visit0 untestable at pixel level / no group"
    elif (not rawpass(v0)) :
        verdict="artefact"; reason="forced pass fails in triggering visit 0"
    elif latfail_any:
        verdict="artefact"; reason="latent FAIL (>=20% of deviation) on a surviving pair"
    elif centfail_any:
        verdict="artefact"; reason="centroid shift >=0.3 arcsec in a passing group"
    elif p0 and p1:
        verdict="variable-consistent"; reason="forced pass in BOTH visits, latent+centroid pass both"
    elif p0 and (v1 is None or int(v1.get("n",0))<2):
        verdict="indeterminate"; reason="forced pass visit0 only; visit1 untestable"
    elif p0:
        verdict="indeterminate"; reason="forced pass visit0 only (single-visit)"
    else:
        verdict="indeterminate"; reason="mixed/failing vetting in a passing visit"
    if not planted_ok and verdict=="variable-consistent":
        verdict="indeterminate"; reason+="; planted pipeline check failed (RULES sec.6 downgrade)"
    verdicts.append(dict(target_id=tid,role=role,name=name,verdict=verdict,reason=reason,
        v0_n=(int(v0.n) if v0 is not None and pd.notna(v0.get("n")) else 0),v1_n=(int(v1.n) if v1 is not None and pd.notna(v1.get("n")) else 0),
        v0_pass=(p0 if v0 is not None else False),v1_pass=(p1 if v1 is not None else False),
        v0_force_pass=(rawpass(v0) if v0 is not None else False),v1_force_pass=(rawpass(v1) if v1 is not None else False),
        v0_frac_range=(float(v0.frac_range) if v0 is not None and pd.notna(v0.get("frac_range")) else np.nan),
        v1_frac_range=(float(v1.frac_range) if v1 is not None and pd.notna(v1.get("frac_range")) else np.nan),
        v0_p=(float(v0.p) if v0 is not None and pd.notna(v0.get("p")) else np.nan),
        v1_p=(float(v1.p) if v1 is not None and pd.notna(v1.get("p")) else np.nan),
        v0_maxdev=(float(v0.maxdev_sigma) if v0 is not None and pd.notna(v0.get("maxdev_sigma")) else np.nan),
        v1_maxdev=(float(v1.maxdev_sigma) if v1 is not None and pd.notna(v1.get("maxdev_sigma")) else np.nan),
        v0_cent_shift=(float(v0.cent_shift_arcsec) if v0 is not None and pd.notna(v0.get("cent_shift_arcsec")) else np.nan),
        v1_cent_shift=(float(v1.cent_shift_arcsec) if v1 is not None and pd.notna(v1.get("cent_shift_arcsec")) else np.nan),
        latent_max_frac_v0=latmax.get((tid,0),np.nan),latent_max_frac_v1=latmax.get((tid,1),np.nan),
        v0_cat_frac=(float(v0.cat_frac_range) if v0 is not None and pd.notna(v0.get("cat_frac_range")) else np.nan),
        v1_cat_frac=(float(v1.cat_frac_range) if v1 is not None and pd.notna(v1.get("cat_frac_range")) else np.nan),
        v0_ratio=(float(v0.ratio_forced_over_cat) if v0 is not None and pd.notna(v0.get("ratio_forced_over_cat")) else np.nan),
        v1_ratio=(float(v1.ratio_forced_over_cat) if v1 is not None and pd.notna(v1.get("ratio_forced_over_cat")) else np.nan)))
V=pd.DataFrame(verdicts).sort_values(["role","target_id"])
V.to_csv(f"{OUT}/verdicts.csv",index=False)
print(V.to_string())
# figures: 7 passers forced vs catalogue (normalized), and control pass-rate bars
seven=V[V.role.isin(["unresolved","negctl"])]
fig,axes=plt.subplots(7,2,figsize=(8,11),sharex=False)
mok=m[m.status=="ok"].copy()
for i,(tid,row) in enumerate(seven.iterrows()):
    tid=row.target_id; g0=mok[mok.target_id==tid]
    for j,vis in enumerate([0,1]):
        ax=axes[i,j]; g=g0[g0.visit==vis].sort_values("mjd")
        if len(g)==0:
            ax.set_title(str(row.name)+chr(32)+str(vis)+chr(58)+chr(32)+chr(110)+chr(111)+chr(32)+chr(112)+chr(111)+chr(105)+chr(110)+chr(116)+chr(115),fontsize=8); continue
        t=(g.mjd-g.mjd.min())*1440
        ax.errorbar(t,g.flux_r4/np.median(g.flux_r4),yerr=g.err_r4/np.median(g.flux_r4),fmt="o-",ms=4,label="forced r4")
        ax.plot(t,g.cat_flux/np.median(g.cat_flux),"s--",ms=4,label="catalogue")
        ax.set_title(f"{tid.split()[-1]} visit {vis} ({row.verdict})",fontsize=8)
        ax.set_xlabel("min in visit"); ax.grid(alpha=0.3)
        if i==0 and j==0: ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(f"{FIGS}/forced_vs_catalogue_7.png",dpi=70); plt.close(fig)
# control pass rate panel
disc=gr[gr.role=="disc"].copy(); disc["pb"]=disc.forced_pass.map(istrue)
fig,ax=plt.subplots(figsize=(7,3.5))
labels=[]; rates=[]
for vis in [0,1]:
    sub=disc[(disc.visit==vis)&(disc.n>=2)]
    labels.append(f"visit {vis} testable={len(sub)}"); rates.append(float(sub.pb.mean()) if len(sub) else np.nan)
ax.bar(labels,rates,color="#257de0"); ax.set_ylabel("forced-pass fraction"); ax.set_ylim(0,1)
for i,r in enumerate(labels): ax.text(i,rates[i]+0.02,f"{rates[i]:.3f}" if np.isfinite(rates[i]) else "nan",ha="center")
ax.set_title("Disc-control forced-pass rate (frozen set, n=24)")
fig.tight_layout(); fig.savefig(f"{FIGS}/disc_control_passrate.png",dpi=70); plt.close(fig)
# summary
L=[]
L.append("=== SUMMARY muse_wdforced ===")
L.append("PLANTED:"); L.append(planted.strip())
L.append(f"measurements ok rows={int((m.status=="ok").sum())} of {len(m)}; unmatched={int((m.status!="ok").sum())}")
L.append("VERDICTS (7 passers):")
for _,r in seven.iterrows():
    L.append(f"{r["name"]} role={r.role} verdict={r.verdict} v0: n={r.v0_n} pass={r.v0_force_pass} frac_range={r.v0_frac_range:.3f} p={r.v0_p:.3g} maxdev={r.v0_maxdev:.2f} cat_frac={r.v0_cat_frac:.3f} ratio={r.v0_ratio:.3f} cent={r.v0_cent_shift:.3f}arcsec latmax={r.latent_max_frac_v0} | v1: n={r.v1_n} pass={r.v1_force_pass} frac_range={r.v1_frac_range} p={r.v1_p} maxdev={r.v1_maxdev} cat_frac={r.v1_cat_frac} ratio={r.v1_ratio} cent={r.v1_cent_shift} latmax={r.latent_max_frac_v1} | {r.reason}")
for vis in [0,1]:
    sub=disc[(disc.visit==vis)&(disc.n>=2)]
    L.append(f"DISC visit{vis}: testable groups={len(sub)} forced-pass={int(sub.pb.sum())} rate={(float(sub.pb.mean()) if len(sub) else float(nan)):.3f}")
sub=disc[disc.n>=2]
L.append(f"DISC pooled: groups={len(sub)} pass={int(sub.pb.sum())} rate={float(sub.pb.mean()):.3f}")
L.append("DISC verdict counts: "+V[V.role=="disc"].verdict.value_counts().to_dict().__str__())
L.append("NEGCTL verdicts: "+seven[seven.role=="negctl"][["name","verdict"]].values.tolist().__str__())
if len(lat):
    L.append(f"LATENT rows={len(lat)} max_frac={float(np.nanmax(lat.latent_frac_of_dev.values)) if np.isfinite(lat.latent_frac_of_dev.values).any() else 0}")
txt="\n".join(str(x) for x in L)
open(f"{OUT}/summary.txt","w").write(txt+"\n"); print(txt)
# tables bundle for draft
with open("skydex/muse_wdforced/roman-kepler-wd-candidate-forced-photometry-follow-up/tables.txt","w") as f:
    for fn in ["disc_controls_frozen.csv","forced_groups.csv","verdicts.csv","latent.csv"]:
        p=f"{OUT}/{fn}"
        if os.path.exists(p):
            f.write(f"### {fn}\n"); f.write(open(p).read()); f.write("\n")
    f.write("### planted.txt\n"); f.write(planted+"\n")
    f.write("### summary.txt\n"); f.write(txt+"\n")
print("DONE05")
