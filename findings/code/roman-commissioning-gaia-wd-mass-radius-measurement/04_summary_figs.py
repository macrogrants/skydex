import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
# muse_wdmass step 04: group stats, relative diagnostic (RULES A2), figures, summary.txt
import json, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT="work/muse_wdmass/results"; FIG="work/muse_wdmass/figs"
t=pd.read_csv(f"{OUT}/per_object_table.csv"); ctrl=json.load(open(f"{OUT}/scramble_control.json"))
head=t[(t.role=="headline")&t.primary_T1T2]; allp=t[t.primary_T1T2]
medLR=head.logR_ratio.median(); medLT=head.logT_ratio.median()
t["rel_logR"]=t.logR_ratio-medLR; t["rel_logT"]=t.logT_ratio-medLT
t["rel_z_logR"]=(t.rel_logR/t.logR_ratio_sig).abs(); t["rel_z_logT"]=(t.rel_logT/t.logT_ratio_sig).abs()
t["rel_standout"]=(((t.rel_z_logR>3.5)&(t.rel_logR.abs()>0.15))|((t.rel_z_logT>3.5)&(t.rel_logT.abs()>0.10)))
t.to_csv(f"{OUT}/per_object_table.csv",index=False); t.to_parquet(f"{OUT}/per_object_table.parquet",index=False)
head=t[(t.role=="headline")&t.primary_T1T2]; allp=t[t.primary_T1T2]
def stats(sub,label):
    return (f"{label}: n={len(sub)} R_F158 median {sub.R_F158.median():.4f} "
            f"IQR[{sub.R_F158.quantile(.25):.4f},{sub.R_F158.quantile(.75):.4f}] Rsun; "
            f"M_impl median {sub.M_impl.median():.2f} IQR[{sub.M_impl.quantile(.25):.2f},{sub.M_impl.quantile(.75):.2f}] Msun range[{sub.M_impl.min():.2f},{sub.M_impl.max():.2f}]; "
            f"Teff_BPRP median {sub.Teff_BPRP.median():.0f}K range[{sub.Teff_BPRP.min():.0f},{sub.Teff_BPRP.max():.0f}]; "
            f"logR_ratio median {sub.logR_ratio.median():.3f} MAD-sigma {1.4826*np.median(np.abs(sub.logR_ratio-sub.logR_ratio.median())):.3f} mean MC sigma {sub.logR_ratio_sig.mean():.3f}; "
            f"logT_ratio median {sub.logT_ratio.median():.3f}; frozen outliers {int(sub.outlier.sum())} watch {int(sub.watch.sum())} rel_standout {int(sub.rel_standout.sum())}")
lines=[]
lines.append("MUSE_WDMASS SUMMARY (RULES frozen 2026-12-13 14:04 UTC + A1 flux-error, A2 diagnostic)")
lines.append(f"Sample deduped: {len(t)} total (headline PFAC1084+COSMOS1049 primary T1+T2 n={(len(head))}; headline incl T3 n={int((t.role=='headline').sum())}; supplementary EDFS1062 n={int((t.role=='supplementary').sum())})")
lines.append(stats(head,"HEADLINE PRIMARY (1084+1049, plx S/N>=5)"))
lines.append(stats(allp,"ALL PRIMARY (incl 1062 supplementary)"))
lines.append(stats(t[t.role=='headline'],"HEADLINE incl T3 sensitivity"))
for p in (1084,1049,1062): lines.append(stats(t[t.prog==p],f"prog{p} all tiers"))
lines.append(f"Scramble control (RULES sec.6.2): {json.dumps(ctrl)}")
lines.append(f"Relative diagnostic medians (headline primary): logR_ratio {medLR:.3f} logT_ratio {medLT:.3f}")
lines.append("Frozen outlier flags (verbatim, systematic-dominated, NOT claimed individually):")
for _,r in t[t.outlier].iterrows():
    lines.append(f"  prog{int(r.prog)} ra{r.ra:.5f} dec{r.dec:.4f} tier{r.plx_tier} i={r.outlier_i} ii={r.outlier_ii} iii={r.outlier_iii} zlogR{r.z_logR:.1f} zlogT{r.z_logT:.1f} pixel={r.wdseq_pixel_status} growth={r.wdseq_pixel_growth}")
lines.append("Watch (frozen, >3sig no floor):")
for _,r in t[t.watch].iterrows():
    lines.append(f"  prog{int(r.prog)} ra{r.ra:.5f} dec{r.dec:.4f} tier{r.plx_tier} pixel={r.wdseq_pixel_status}")
lines.append("Relative standouts (A2 diagnostic, NOT claimed mass-radius outliers):")
for _,r in t[t.rel_standout].iterrows():
    lines.append(f"  prog{int(r.prog)} ra{r.ra:.5f} dec{r.dec:.4f} tier{r.plx_tier} rel_logR{r.rel_logR:.3f}({r.rel_z_logR:.1f}sig) rel_logT{r.rel_logT:.3f}({r.rel_z_logT:.1f}sig) TeffBPRP{r.Teff_BPRP:.0f} TeffGF158{r.Teff_GF158:.0f} Mimpl{r.M_impl:.2f} pixel={r.wdseq_pixel_status}")
lines.append(f"Any sec5(iii) mass-range outliers: {int(t.outlier_iii.sum())}; M_impl range all: [{t.M_impl.min():.2f},{t.M_impl.max():.2f}]")
lines.append("Pixel coverage: wdseq pixel ok n="+str(int((t.wdseq_pixel_status=='ok').sum()))+" no_det n="+str(int((t.wdseq_pixel_status=='no_det_f158').sum()))+" growth>1.3: "+str(t[t.wdseq_pixel_growth>1.3][['prog','ra','dec','wdseq_pixel_growth']].to_dict('records')))
lines.append("Duplicate control: 2 dropped rows (1084 sep 0.004as dm_f158 0.010; 1062 sep 0.22as dm 0.000) — see duplicate_rows_dropped.csv; within mag errors.")
txt="\n".join(lines); open(f"{OUT}/summary.txt","w").write(txt+"\n"); print(txt)
# figures
MCH=1.44; Mg=np.linspace(0.15,1.35,400); Rth=0.0112*np.sqrt((MCH/Mg)**(2/3)-(Mg/MCH)**(2/3))
fig,axes=plt.subplots(1,2,figsize=(10,4.2))
ax=axes[0]
for lab,sub,mk in [("headline primary",head,"o"),("headline T3",t[(t.role=='headline')&~t.primary_T1T2],"s"),("EDFS supplementary",t[t.role=='supplementary'],"^")]:
    ax.errorbar(sub.M_impl,sub.R_F158,yerr=sub.R_F158_sig,fmt=mk,ms=5,capsize=2,label=lab)
ax.plot(Mg,Rth,"k-",lw=1.2,label="stated zero-T relation")
ax.set_xlabel("Implied mass from inverting the stated relation [Msun]"); ax.set_ylabel("Photometric radius R_F158 [Rsun]")
ax.set_title("R_F158 vs M_impl (points on curve by construction)"); ax.legend(fontsize=8); ax.grid(alpha=.3)
ax=axes[1]
for lab,sub,mk in [("headline primary",head,"o"),("headline T3",t[(t.role=='headline')&~t.primary_T1T2],"s"),("EDFS supplementary",t[t.role=='supplementary'],"^")]:
    ax.errorbar(sub.Teff_BPRP,sub.logR_ratio,yerr=sub.logR_ratio_sig,fmt=mk,ms=5,capsize=2,label=lab)
ax.axhline(medLR,color="k",ls="--",lw=1,label=f"headline-primary median {medLR:.2f}")
ax.axhline(0,color="grey",lw=.8)
ax.set_xlabel("Teff from BP-RP blackbody [K]"); ax.set_ylabel("log10(R_F158/R_G)")
ax.set_title("Colour-route radius consistency (systematic)"); ax.legend(fontsize=8); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(f"{FIG}/mass_radius.png",dpi=150); plt.close(fig)
print("FIG bytes",os.path.getsize(f"{FIG}/mass_radius.png"))
print("DONE04")
