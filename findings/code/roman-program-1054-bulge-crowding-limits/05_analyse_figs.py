import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings, glob, json, numpy as np, pandas as pd
warnings.simplefilter("ignore")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_crowdbulge"
meas=pd.concat([pd.read_csv(p) for p in sorted(glob.glob(OUT+"/pixel_measurements_f*_*.csv"))],ignore_index=True)
pos=pd.concat([pd.read_csv(p) for p in sorted(glob.glob(OUT+"/pixel_positions_f*_*.csv"))],ignore_index=True)
def recmask(df):
    prim=(df.snr.values>=5)&(df.offset_pix.values<=1.42)
    return prim
meas["prim"]=recmask(meas)
meas["rec10"]=(meas.snr.values>=10)&(meas.offset_pix.values<=1.42)
meas["fluxcons"]=meas.prim&(meas.ratio.values>=0.5)&(meas.ratio.values<=2.0)
meas.to_csv(OUT+"/pixel_measurements_all.csv",index=False)
def agg(df,keys,col="fluxcons"):
    g=df.groupby(keys)[col].agg(["mean","count"]).reset_index()
    g["err"]=np.sqrt(np.clip(g["mean"]*(1-g["mean"]),0,None)/np.maximum(g["count"],1))
    return g
real=meas[meas.kind=="real"]
a_field=agg(real,["field","mag_true"],"fluxcons"); a_field10=agg(real,["field","mag_true"],"rec10"); a_prim=agg(real,["field","mag_true"],"prim")
a_q=agg(real,["q_cut","mag_true"],"fluxcons")
a_qprim=agg(real,["q_cut","mag_true"],"prim")
ctrl=meas.groupby("kind")["prim"].agg(["mean","count"])
ctrl10=meas.groupby("kind")["rec10"].agg(["mean","count"])
ctrl_field=meas.groupby(["field","kind"])["prim"].agg(["mean","count"]).reset_index()
# crowding limits per field: faintest mag with fluxcons>=0.5 and >=0.8 at n>=20
limits={}
for f in [0,3,5]:
    sub=a_field[(a_field.field==f)&(a_field["count"]>=20)].sort_values("mag_true")
    lim5=lim8=None
    for t in [0.8,0.5]:
        ok=sub[sub["mean"]>=t]
        lim=float(ok.mag_true.max()) if len(ok) else None
        if t==0.8: lim8=lim
        else: lim5=lim
    # "faintest contiguous from bright" : first bin below threshold breaks
    def contig(thr):
        last=None
        for _,r in sub.iterrows():
            if r["mean"]>=thr: last=float(r.mag_true)
            else: break
        return last
    limits[f]=dict(limit80=contig(0.8),limit50=contig(0.5),table=sub.to_dict("records"))
cat=pd.read_csv(OUT+"/catalogue_recovery.csv") if os.path.exists(OUT+"/catalogue_recovery.csv") else pd.DataFrame()
dens=pd.read_csv(OUT+"/per_detector_density.csv"); magd=pd.read_csv(OUT+"/density_vs_mag.csv")
summary=dict(limits={str(k):dict(limit80=v["limit80"],limit50=v["limit50"]) for k,v in limits.items()},
    ctrl_prim={str(k):dict(mean=float(v["mean"]),n=int(v["count"])) for k,v in ctrl.iterrows()},
    ctrl10={str(k):dict(mean=float(v["mean"]),n=int(v["count"])) for k,v in ctrl10.iterrows()},
    n_positions=len(pos),n_meas=len(meas))
# key pooled numbers for entry
for f in [0,3,5]:
    for col,lab in [("fluxcons","fc"),("prim","prim")]:
        gg=agg(real[real.field==f],["mag_true"],col); summary[f"f{f}_{lab}"]={str(r.mag_true):[round(float(r["mean"]),3),int(r["count"])] for _,r in gg.iterrows()}
gg=agg(real,["mag_true"],"fluxcons"); summary["pooled_fluxcons"]={str(r.mag_true):[round(float(r["mean"]),3),int(r["count"])] for _,r in gg.iterrows()}
gg=agg(real,["mag_true"],"prim"); summary["pooled_prim"]={str(r.mag_true):[round(float(r["mean"]),3),int(r["count"])] for _,r in gg.iterrows()}
# q pooled over mag 23.5 (representative)
sub=real[real.mag_true==23.5]; gg=agg(sub,["q_cut"],"fluxcons"); summary["q_fluxcons_23p5"]={str(int(r.q_cut)):[round(float(r["mean"]),3),int(r["count"])] for _,r in gg.iterrows()}
if len(cat):
    cat["qstr"]=cat.q.astype(str)
    c=cat[(cat.qstr=="-1")&(cat.kind=="real")]
    summary["cat_rec"]={}
    summary["cat_rec_reliable"]={}
    for f in [0,3,5]:
        s=c[c.field==f]; summary["cat_rec"][str(f)]={str(r.mag_true):round(float(r.rec),3) for _,r in s.iterrows() if np.isfinite(r.rec)}
        summary["cat_rec_reliable"][str(f)]={str(r.mag_true):round(float(r.rec),3) for _,r in s.iterrows() if np.isfinite(r.rec) and r.widened==0 and r.ndonor>=500}
    summary["cat_blank_max"]=float(cat[cat.kind=="blank"].rec.max()) if len(cat[cat.kind=="blank"]) else None
    summary["cat_inv_max"]=float(cat[cat.kind=="inv"].rec.max()) if len(cat[cat.kind=="inv"]) else None
# donor catalogue depth per pixel field (from saved L4 donor samples)
import glob as _g
don=pd.concat([pd.read_csv(p) for p in sorted(_g.glob(OUT+"/donor_sample_f*_*.csv"))],ignore_index=True)
summary["donor_mag"]={}
for f in [0,3,5]:
    s=don[don.field==f]; summary["donor_mag"][str(f)]=dict(n=int(len(s)),mag_med=float(s.mag.median()),mag_p99=float(s.mag.quantile(0.99)),mag_max=float(s.mag.max()),
        frac_mag_gt20=float((s.mag>20).mean()),frac_mag_gt21=float((s.mag>21).mean()),frac_mag_gt22=float((s.mag>22).mean()),
        err_at_19_20=float(s[(s.mag>19)&(s.mag<20)].psf_flux_err.median()) if ((s.mag>19)&(s.mag<20)).any() else None)
summary["blank_by_field"]={str(int(k[0])):{str(k[1]):round(float(v),3) for k,v in []} for k in []}
_bf=meas[meas.kind=="blank"].groupby("field")["prim"].mean()
summary["blank_by_field"]={str(int(k)):round(float(v),3) for k,v in _bf.items()}
_pf=meas[meas.kind=="real"].groupby("field")["prim"].mean()
summary["prim_by_field"]={str(int(k)):round(float(v),3) for k,v in _pf.items()}
json.dump(summary,open(OUT+"/analysis_summary.json","w"),indent=1)
# tables.txt
lines=[]
lines.append("### per_field_summary.csv\n"+open(OUT+"/per_field_summary.csv").read())
lines.append("### per-detector density (range per field)\n"+dens.groupby("field").agg(ncut=("n_cut","sum"),dens_med=("density_per_arcmin2","median"),dens_min=("density_per_arcmin2","min"),dens_max=("density_per_arcmin2","max"),nnmed_med=("nn_med","median"),n30med_med=("n30_med","median"),frac2pix=("frac_nn_lt_2pix","mean"),frac10pix=("frac_nn_lt_10pix","mean")).to_string())
lines.append("\n### density_vs_mag pooled by field (sum over detectors)\n"+magd.groupby(["field","mag_lo","mag_hi"]).agg(n=("n","sum"),frac2=("frac_nncut_lt_2pix","mean"),frac5=("frac_nncut_lt_5pix","mean")).to_string())
lines.append("\n### pixel flux-consistent recovery by field x mag\n"+a_field.pivot(index="mag_true",columns="field",values="mean").round(3).to_string()+"\ncounts:\n"+a_field.pivot(index="mag_true",columns="field",values="count").to_string())
lines.append("\n### pixel primary (SNR>=5) recovery by field x mag\n"+a_prim.pivot(index="mag_true",columns="field",values="mean").round(3).to_string())
lines.append("\n### pixel flux-consistent by q_cut x mag (pooled fields)\n"+a_q.pivot(index="mag_true",columns="q_cut",values="mean").round(3).to_string()+"\ncounts:\n"+a_q.pivot(index="mag_true",columns="q_cut",values="count").to_string())
lines.append("\n### controls primary rate\n"+ctrl.to_string()+"\n"+ctrl_field.to_string())
lines.append("\n### limits\n"+json.dumps(summary["limits"],indent=1))
_rr=meas[(meas.kind=="real")&(meas.mag_true.isin([20.5,22.5]))].groupby(["field","mag_true"])["ratio"].describe(percentiles=[0.16,0.5,0.84])
lines.append("\n### fitted/true flux ratio percentiles (real injections)\n"+_rr.round(3).to_string())
lines.append("\n### donor catalogue magnitude counts by 1-mag bin and field\n"+don.groupby("field").apply(lambda s: pd.Series(np.histogram(s.mag,bins=np.arange(15,27,1))[0],index=np.arange(15,26)),include_groups=False).to_string())
if len(cat):
    lines.append("\n### catalogue-level recovery (q=-1, real)\n"+cat[(cat.qstr=="-1")&(cat.kind=="real")].pivot(index="mag_true",columns="field",values="rec").round(3).to_string()+"\nndonor:\n"+cat[(cat.qstr=="-1")&(cat.kind=="real")].pivot(index="mag_true",columns="field",values="ndonor").to_string()+"\nwidened:\n"+cat[(cat.qstr=="-1")&(cat.kind=="real")].pivot(index="mag_true",columns="field",values="widened").to_string())
    lines.append("\n### donor catalogue depth by pixel field\n"+json.dumps(summary["donor_mag"],indent=1))
    lines.append("\n### blank/primary by field\nblank "+json.dumps(summary["blank_by_field"])+" real-primary "+json.dumps(summary["prim_by_field"]))
open(OUT+"/tables.txt","w").write("\n".join(lines))
print(json.dumps(summary,indent=1)); print("limits",summary["limits"])
# FIG1 density + NN
fig,axes=plt.subplots(1,3,figsize=(13,4.2))
piv=dens.pivot(index="det",columns="field",values="density_per_arcmin2")
im=axes[0].imshow(piv.values,aspect="auto",cmap="viridis"); axes[0].set_xticks(range(6),[f"f{i}" for i in range(6)]); axes[0].set_yticks(range(18),piv.index); axes[0].set_title("Cut-source density /arcmin2\n(LC night-2 masters)"); axes[0].set_ylabel("detector"); fig.colorbar(im,ax=axes[0],shrink=0.8)
for f in range(6):
    sub=dens[dens.field==f]; axes[1].hist(sub.nn_med,bins=12,alpha=0.6,label=f"f{f}")
axes[1].set_xlabel("per-detector median NN (arcsec)"); axes[1].set_ylabel("detectors"); axes[1].set_title("NN crowding by subfield"); axes[1].legend(fontsize=7)
mm=magd.groupby(["field","mag_lo"]).agg(frac5=("frac_nncut_lt_5pix","mean")).reset_index()
for f in range(6):
    s=mm[mm.field==f]; axes[2].plot(s.mag_lo+0.5,s.frac5,marker="o",label=f"f{f}")
axes[2].set_xlabel("catalogue mag bin"); axes[2].set_ylabel("fraction with cut source <5 pix (0.54 arcsec)"); axes[2].set_title("Confusion fraction vs magnitude"); axes[2].legend(fontsize=7,ncol=2)
fig.tight_layout(); fig.savefig(OUT+"/fig_density.png",dpi=150); plt.close(fig)
# FIG2 recovery
fig,axes=plt.subplots(1,3,figsize=(13,4.2))
for f,c in [(0,"C0"),(3,"C1"),(5,"C2")]:
    s=a_field[a_field.field==f]; axes[0].errorbar(s.mag_true,s["mean"],yerr=s.err,marker="o",label=f"f{f} flux-consistent")
    s2=a_prim[a_prim.field==f]; axes[0].plot(s2.mag_true,s2["mean"],"--",marker="x",color=c,label=f"f{f} prim")
axes[0].axhline(0.5,color="gray",lw=0.8); axes[0].set_xlabel("true F146 mag"); axes[0].set_ylabel("recovery"); axes[0].set_title("Pixel recovery vs mag by subfield"); axes[0].legend(fontsize=7); axes[0].set_ylim(-0.05,1.05)
for q in range(5):
    s=a_q[a_q.q_cut==q]
    if len(s): axes[1].errorbar(s.mag_true,s["mean"],yerr=s.err,marker="o",label=f"Q{q}")
axes[1].axhline(0.5,color="gray",lw=0.8); axes[1].set_xlabel("true F146 mag"); axes[1].set_title("Flux-consistent recovery vs N30 quintile"); axes[1].legend(fontsize=7); axes[1].set_ylim(-0.05,1.05)
kinds=["real","blank","inv","shuf"]; vals=[float(ctrl.loc[k,"mean"]) if k in ctrl.index else np.nan for k in kinds]
axes[2].bar(kinds,vals); axes[2].set_ylabel("primary SNR>=5 rate"); axes[2].set_title("Controls (all positions pooled)"); axes[2].set_ylim(0,1)
for i,v in enumerate(vals):
    if np.isfinite(v): axes[2].text(i,v+0.02,f"{v:.3f}",ha="center",fontsize=8)
fig.tight_layout(); fig.savefig(OUT+"/fig_recovery.png",dpi=150); plt.close(fig)
print("DONE figs")
