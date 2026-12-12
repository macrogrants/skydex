import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, json
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT="./work/muse_orionyso"; SK="./skydex/muse_orionyso"
summ=json.load(open(os.path.join(OUT,"census_summary.json"))); diag=json.load(open(os.path.join(OUT,"diag_control_decomp.json")))
pix=pd.read_csv(os.path.join(OUT,"pixel_top60.csv"))
for c in ["pix_mag213","pix_mag106","pix_mag146"]:
    if c in pix: pix[c]=pix[c]-15.0  # MJy->nJy slip fix; colours unchanged
samp=pd.read_csv(os.path.join(OUT,"sample_colours.csv"))
# Fig1 colour-colour locus
fig,ax=plt.subplots(figsize=(7,5))
m1=~samp.primary.values
ax.scatter(samp.c106_213.values[m1],samp.c146_213.values[m1],s=2,alpha=0.25,label=f"sample non-box ({int(m1.sum())} shown)")
ax.scatter(samp.c106_213.values[~m1],samp.c146_213.values[~m1],s=6,color="crimson",label="primary box (%d)" % summ["primary"])
ax.axvline(1.20,color="k",lw=1); ax.axhline(0.55,color="k",lw=1)
ax.axvline(0.40,color="gray",ls="--",lw=1); ax.axhline(0.15,color="gray",ls="--",lw=1,label="shifted-blue box corner")
ax.set_xlim(-0.5,4.5); ax.set_ylim(-0.5,2.5); ax.set_xlabel("F106-F213 (AB mag)"); ax.set_ylabel("F146-F213 (AB mag)")
ax.set_title("Orion 1083 Tier-B sample: colour locus and frozen primary box"); ax.legend(fontsize=8); fig.tight_layout()
fig.savefig(os.path.join(OUT,"colour_locus.png"),dpi=150); plt.close(fig)
# Fig2 pixel catalogue vs pixel colour
fig,ax=plt.subplots(figsize=(6.5,5))
ok=pix.pixel_pass.values
ax.scatter(pix.cat_c106_213.values[~ok],pix.pix_c106_213.values[~ok],s=18,color="firebrick",label=f"FAIL ({int((~ok).sum())})")
if ok.any(): ax.scatter(pix.cat_c106_213.values[ok],pix.pix_c106_213.values[ok],s=28,color="forestgreen",label=f"PASS ({int(ok.sum())})")
lim=[0,6]; ax.plot(lim,lim,"k--",lw=1,label="1:1"); ax.plot(lim,[x-0.4 for x in lim],"gray",lw=0.7); ax.plot(lim,[x+0.4 for x in lim],"gray",lw=0.7)
ax.axhline(0.90,color="gray",ls=":",lw=1)
ax.set_xlim(0,6); ax.set_ylim(-1,6); ax.set_xlabel("catalogue F106-F213"); ax.set_ylabel("pixel aperture F106-F213")
ax.set_title("Top-60 primary survivors: pixel vs catalogue colour"); ax.legend(fontsize=8); fig.tight_layout()
fig.savefig(os.path.join(OUT,"pixel_check_top60.png"),dpi=150); plt.close(fig)
# Fig3 stamps top 4 pixel rows any pass first
st=np.load(os.path.join(OUT,"pixel_stamps_top60.npz"))
order=pix.sort_values(["pixel_pass","excess_sig"] if "excess_sig" in pix else ["pixel_pass"],ascending=False) if False else pix
fig,axs=plt.subplots(4,2,figsize=(8,11))
for i in range(4):
    r=pix.iloc[i]; cid=int(r.cid)
    for j,f in enumerate(["f106","f213"]):
        ax=axs[i,j]; k=f"{cid}_{f}"
        if k in st:
            im=st[k]; v=np.nanpercentile(im[np.isfinite(im)],99) if np.isfinite(im).any() else 1
            ax.imshow(np.log10(np.clip(im,0.01,None)+1),vmin=0,vmax=np.log10(max(v,1)+1),cmap="viridis")
        ax.plot([25],[25],"+",color="red",ms=10); ax.set_title(f"cid {cid} {f} rank {int(r["rank"])} pass={bool(r.pixel_pass)}",fontsize=8); ax.set_xticks([]); ax.set_yticks([])
fig.tight_layout(); fig.savefig(os.path.join(OUT,"pixel_stamps_top4.png"),dpi=120); plt.close(fig)
print("figs done",os.path.getsize(os.path.join(OUT,"colour_locus.png")),os.path.getsize(os.path.join(OUT,"pixel_check_top60.png")),os.path.getsize(os.path.join(OUT,"pixel_stamps_top4.png")))
# tables bundle
lines=[]
def dump(name,obj):
    lines.append(f"### {name}\n"); lines.append(obj if isinstance(obj,str) else json.dumps(obj,indent=1)); lines.append("\n")
dump("census_summary.json",summ); dump("diag_control_decomp.json (Amendment A1 diagnostic)",diag)
dump("pixel_top60.csv",pix.to_csv(index=False))
surv=pd.read_csv(os.path.join(OUT,"survivors.csv"))
cols=["cid","ra","dec","mag_f213","mag_f106","c106_213","c146_213","c158_213","c062_106","onc_deg","nearest_master_sep","excess_sig","disposition","simbad_main","simbad_otype","simbad_sep1","skydex_sep"]
dump("survivors.csv (901 primary-box rows; columns)",surv[[c for c in cols if c in surv]].to_csv(index=False))
ctrl=pd.read_csv(os.path.join(OUT,"control_recovery.csv")); dump("control_recovery.csv aggregated by otype x reason (per-row table in work/)",ctrl.groupby(["otype","reason"]).size().reset_index(name="n").to_csv(index=False))
open(os.path.join(OUT,"tables_bundle.txt"),"w").write("\n".join(lines))
print("tables bytes",os.path.getsize(os.path.join(OUT,"tables_bundle.txt")))
