import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Merge finalists + cones + skydex + pixels -> per-object verdicts (UNKNOWN-OBJECTS
# table), summary counts, and figures. Verdict hierarchy frozen in RULES.md.
import json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
W="work/muse_romanredorphan"
F=pd.read_csv(f"{W}/finalists.csv",dtype={"fid_str":str})
F["field"]=F["field"].astype(str)
# cones
try: C=pd.read_csv(f"{W}/cone_disposition.csv",dtype={"fid_str":str})
except Exception: C=pd.DataFrame(columns=["fid_str"])
# skydex (produced by 03b inline step in run_all, or 06 reads if present)
try: SX=pd.read_csv(f"{W}/skydex_matches.csv",dtype={"query":str})
except Exception: SX=pd.DataFrame()
# pixels deep
pix={}
try:
    PD=pd.read_csv(f"{W}/pixel_deep_log.csv",dtype={"fid_str":str})
    for r in PD.itertuples():
        if r.status=="OK":
            ok=bool(r.npanels>=2 and r.peakfrac_med>=0.5 and r.peakoff_med<=2.0)
            pix[str(r.fid_str)]=("PASS" if ok else "FAIL", f"deep panels={int(r.npanels)} peakfrac={r.peakfrac_med:.2f} off={r.peakoff_med:.1f}px snr={r.peak_snr_med:.1f}")
        else:
            pix[str(r.fid_str)]=("NOT_VERIFIED", f"deep {r.status}")
except Exception as e:
    print("pixel_deep read fail",e)
try:
    PL=pd.read_csv(f"{W}/pixel_lmc_log.csv",dtype={"fid_str":str})
    for r in PL.itertuples():
        lat="latent-adapted-pass" if bool(r.latent_adapted_pass) else "latent-adapted-FAIL"
        pix[str(r.fid_str)]=("PASS" if bool(r.pixel_pass) else "FAIL", f"LMC L2 {lat} earliest={r.earliest_filt} sn={float(r.earliest_sn):.1f}")
except Exception as e:
    print("pixel_lmc read fail (may be no LMC finalists)",e)
def skydex_for(fid):
    if len(SX)==0: return "NOT_CHECKED (no skydex_matches.csv)"
    m=SX[SX["query"].astype(str)==str(fid)]
    if len(m)==0: return "pass (no Skydex<10as)"
    near=m[m.sep_arcsec<2.0]
    if len(near): return "HIT<2as: "+", ".join(near.finding_id.astype(str))
    return f"{len(m)} match(es) 2-10as: "+", ".join(m.finding_id.astype(str).unique()[:3])
CALIB={"1049":(-0.225,0.780),"1062":(-0.488,0.135),"1084":(-0.795,0.214),"LMC":(-0.987,0.237)}
rows=[]
for r in F.itertuples():
    fid=str(r.fid_str)
    crow=C[C.fid_str==fid] if len(C) else C
    sim=str(crow.simbad_verdict.iloc[0]) if len(crow) else "NOT_CHECKED (no cone row)"
    ned=str(crow.ned_verdict.iloc[0]) if len(crow) else "NOT_CHECKED (no cone row)"
    viz=str(crow.vizier_verdict.iloc[0]) if len(crow) else "NOT_CHECKED (no cone row)"
    sx=skydex_for(fid)
    pv,pnote=pix.get(fid,("NOT_VERIFIED","no pixel row"))
    pred=float(r.pred_G_dr4cal) if pd.notna(r.pred_G_dr4cal) else np.nan
    # verdict hierarchy (frozen)
    if sim.startswith("HIT"): verdict="KNOWN-SIMBAD"
    elif sx.startswith("HIT<2as"): verdict="KNOWN-SKYDEX"
    elif pv=="FAIL": verdict="ARTEFACT-PIXEL-FAIL"
    elif pv=="NOT_VERIFIED": verdict="UNKNOWN-PIXEL-NOT-VERIFIED"
    elif pred>=21.5: verdict="EXPECTED-BELOW-GAIA (predG>=21.5, pixel PASS)"
    elif ned.startswith("HIT") or viz.startswith("HIT"): verdict="KNOWN-CROSSID (NED/VizieR<2as, pixel PASS, predG<21.5)"
    elif not (CALIB.get(r.field,(-9,9))[0] <= float(r.prim_colour) <= CALIB.get(r.field,(-9,9))[1]): verdict="UNKNOWN-PIXEL-PASS-EXTRAPOLATED (predG<21.5 but predG extrapolated beyond calibration range; A4)"
    else: verdict="UNKNOWN-PIXEL-PASS"
    rows.append(dict(fid_str=fid,field=r.field,extreme=r.extreme,ra=float(r.ra),dec=float(r.dec),
                     mag_f158=float(r.mag_f158),prim_colour=float(r.prim_colour),pred_G_dr4cal=pred,
                     dr3_dprop1=float(r.dr3_dprop1),dr4_dprop1=float(r.dr4_dprop1),dr3_dcat=float(r.dr3_dcat),dr4_dcat=float(r.dr4_dcat),
                     simbad=sim,ned=ned,vizier=viz,skydex=sx,pixel=pv,pixel_note=pnote,
                     predG_extrapolated=bool(not (CALIB.get(r.field,(-9,9))[0] <= float(r.prim_colour) <= CALIB.get(r.field,(-9,9))[1])),
                     verdict=verdict))
U=pd.DataFrame(rows)
U.to_csv(f"{W}/unknown_objects.csv",index=False)
print(U.verdict.value_counts().to_string(),flush=True)
print(U.to_string(index=False),flush=True)
# figures
counts=pd.read_csv(f"{W}/counts.csv"); controls=pd.read_csv(f"{W}/controls.csv")
TH=json.load(open(f"{W}/thresholds.json"))
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
ax=axes[0]
cex=counts[counts.extreme.isin(["red","blue"])].copy()
cex["field"]=cex["field"].astype(str)
x=np.arange(len(cex)); w=0.35
ax.bar(x-w/2,[c.n_clean_orphan for c in cex.itertuples()],w,label="clean orphans (no DR3/DR4)")
ax.bar(x+w/2,[c.n_orphan_predG_lt215 for c in cex.itertuples()],w,label="of which predG<21.5")
ax.set_xticks(x,[f"{c.field} {c.extreme}" for c in cex.itertuples()],rotation=30,ha="right",fontsize=7)
ax.set_ylabel("sources"); ax.set_title("Extreme-colour clean orphans only (none strata in tables.txt)"); ax.legend(fontsize=8); ax.grid(alpha=0.3,axis="y")
for xi,c in zip(x,cex.itertuples()):
    ax.text(xi-w/2,c.n_clean_orphan+1,str(int(c.n_clean_orphan)),fontsize=7,ha="center")
ax=axes[1]
cc=controls[(controls.magbin.isin(["20-21","21-22","22-23"]))&(controls.field.astype(str)!="LMC")].copy()
pool=cc.groupby(["magbin","shift"]).agg(norph=("n_clean_orphan","sum"),ntot=("n","sum")).reset_index()
pool["frac"]=pool.norph/pool.ntot
for sh in ["real","E60","W60","N60","S60"]:
    sub=pool[pool["shift"]==sh].sort_values("magbin")
    if len(sub): ax.plot(sub.magbin.astype(str),sub.frac,marker="o",label=sh)
ax.set_ylabel("clean-orphan fraction (deep fields pooled, LMC excluded)"); ax.set_xlabel("F158 mag bin")
ax.set_title("Shifted controls (deep pooled): orphan fraction by mag bin\n(LMC orphan frac ~0.00002 real vs shifted, see tables.txt)"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
print(pool.to_string(index=False),flush=True)
fig.tight_layout(); fig.savefig(f"{W}/fig_counts_controls.png",dpi=110,bbox_inches="tight"); plt.close(fig)
# colour-mag figure from parents + finalists
fig,axes=plt.subplots(2,2,figsize=(11,8)); axes=axes.ravel()
for ax,pg in zip(axes,["1049","1062","1084","LMC"]):
    try: S=pd.read_parquet(f"{W}/parent_{pg}.parquet")
    except Exception: ax.axis("off"); continue
    prim=Pc=None
    if pg=="1049": c=S["mag_f062"]-S["mag_f158"] if "mag_f062" in S else S["c062_158"]
    else: c=S["c106_184"]
    ax.scatter(c,S["mag_f158"],s=2,alpha=0.35,label="parent faint point-like")
    fu=U[U.field==pg]
    if len(fu): ax.scatter(fu.prim_colour,fu.mag_f158,s=55,marker="*",color="red",label="finalists")
    ax.axvline(TH[pg]["red"],color="red",ls="--",lw=1); ax.axvline(TH[pg]["blue"],color="blue",ls="--",lw=1)
    ax.set_title(f"{pg} prim colour (red gate {TH[pg]['red']:.2f}, blue {TH[pg]['blue']:.2f})",fontsize=9)
    ax.set_xlabel("primary colour"); ax.set_ylabel("F158 AB"); ax.grid(alpha=0.3); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(f"{W}/fig_colour_mag.png",dpi=110,bbox_inches="tight"); plt.close(fig)
# pixel contact sheets (split by field group so each stays legible / <=150KB)
import glob
from PIL import Image
def contact(files,out):
    if not files: return
    thumbs=[]
    for f in files:
        im=Image.open(f); im.thumbnail((420,420)); thumbs.append((f,im.copy()))
    ncol=4; nrow=int(np.ceil(len(thumbs)/ncol))
    fig,axes=plt.subplots(nrow,ncol,figsize=(11,2.8*nrow)); axes=np.ravel(axes)
    for ax in axes: ax.axis("off")
    for ax,(f,im) in zip(axes,thumbs):
        ax.imshow(im); ax.set_title(f.split("/")[-1].replace(".png",""),fontsize=7)
    fig.tight_layout(); fig.savefig(out,dpi=100,bbox_inches="tight"); plt.close(fig)
    print("contact",out,len(thumbs),flush=True)
allf=sorted(glob.glob(f"{W}/pixel/*.png"))
contact([f for f in allf if "/1049-" in f or "/1062-" in f],f"{W}/fig_pixel_contact_1049_1062.png")
contact([f for f in allf if "/1084-" in f],f"{W}/fig_pixel_contact_1084.png")
with open(f"{W}/verdict_summary.txt","w") as fh:
    fh.write(U.verdict.value_counts().to_string()+"\n\n"); fh.write(U.to_string(index=False)+"\n")
print("VERDICTS DONE unknown_pixel_pass=",int((U.verdict=="UNKNOWN-PIXEL-PASS").sum()),flush=True)
