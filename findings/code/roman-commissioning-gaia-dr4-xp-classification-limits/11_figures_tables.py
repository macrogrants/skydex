import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, pathlib, shutil
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT=pathlib.Path("work/muse_gaia4xp"); SKY=pathlib.Path("skydex/muse_gaia4xp/roman-commissioning-gaia-dr4-xp-classification-limits"); SKY.mkdir(parents=True,exist_ok=True)
U=pd.read_parquet(OUT/"classified_unique_dedupe.parquet")
xpok=U[U.xp_has_apxp&np.isfinite(U.xp_teff)&np.isfinite(U.xp_logg)]
# HR fig
fig,ax=plt.subplots(figsize=(7,5))
cols={"WD-like":"red","giant-like":"orange","subdwarf-like":"teal","dwarf-like":"blue","unclassified":"grey"}
for cls,g in xpok.groupby("xp_class"):
    m=g.plx_tier=="P3"
    ax.scatter(g.loc[m,"gaia_bp_rp"],g.loc[m,"MG_plx"],s=6,alpha=0.55,color=cols.get(cls,"k"),label=f"{cls} (P3 n={int(m.sum())})")
st=U[U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)]
ax.scatter(st.gaia_bp_rp,st.MG_plx,marker="*",s=180,color="red",edgecolor="k",label="strong HR WD-region (MG>=10,bp<=1)")
ax.set_xlabel("Gaia BP-RP"); ax.set_ylabel("M_G from parallax (P3 only)"); ax.invert_yaxis(); ax.legend(fontsize=7,markerscale=2); ax.set_title("DR4 XP-classified unique Roman bright point sources")
fig.tight_layout(); fig.savefig(SKY/"hr_diagram.png",dpi=110); plt.close(fig)
# coverage fig
mm=U[U.gaia_source_id.astype(str)!=""]
bins=[12,15,17,18,19,19.5,20,20.5,21,22.5]; rows=[]
for lo,hi in zip(bins[:-1],bins[1:]):
    q=mm[(mm.gaia_phot_g_mean_mag>=lo)&(mm.gaia_phot_g_mean_mag<hi)]
    if len(q): rows.append((0.5*(lo+hi),q.xp_has_apxp.mean(),len(q)))
fig,ax=plt.subplots(figsize=(7,4))
ax.plot([r[0] for r in rows],[r[1] for r in rows],"o-"); ax.set_xlabel("Gaia G"); ax.set_ylabel("fraction with DR4 AP-XP row"); ax.set_ylim(-0.05,1.05); ax.grid(alpha=0.3)
for x,y,n in rows: ax.annotate(str(n),(x,y),fontsize=7,xytext=(2,4),textcoords="offset points")
ax.set_title("AP-XP availability vs G (unique matched sources)")
fig.tight_layout(); fig.savefig(SKY/"apxp_coverage.png",dpi=110); plt.close(fig)
# pixel example montage: copy 3 strongHR stamps if present
P=pd.read_csv(OUT/"pixel_verdicts_wdsub.csv",dtype={"prog":str})
imgs=[]
for _,r in P.iterrows():
    if str(r.cutout) and pathlib.Path(r.cutout).exists() and (r.prog=="1084" and r.xp_class in ("unclassified","giant-like")):
        imgs.append(r.cutout)
    if len(imgs)>=3: break
if imgs:
    fig,axes=plt.subplots(1,len(imgs),figsize=(3*len(imgs),3))
    for ax,p in zip(np.atleast_1d(axes),imgs):
        ax.imshow(plt.imread(p)); ax.axis("off")
    fig.suptitle("Strong HR WD-region diagnostics: L3 stamps (1084, F087/F158/F184 panels as rendered)")
    fig.tight_layout(); fig.savefig(SKY/"pixel_examples.png",dpi=90); plt.close(fig)
print("figs done",imgs)
# tables bundle
lines=[]
def sec(t): lines.append(f"\n### {t}")
sec("TAP inventory (2026-12-13, sequential, UA sky-gaia4xp/1.0)")
lines.append("DR4 tables present: gaiadr4.gaia_source, gaiadr4.ap_xp, gaiadr4.ap_xp_supp, gaiadr4.xp_summary, gaiadr4.ap_class. No per-source XP mean-spectrum table in DR4 TAP_SCHEMA (no gaiadr4.xp_*_mean_spectrum; DR3-named gaiadr3.xp_continuous/sampled_mean_spectrum also absent). OA/UCA neuron tables are SOM prototypes without source_id. Must-return control: DR4 source_id 3836258810193119360 (G=14.29, 150.0613/+2.1526) returns 1 gaiadr4.ap_xp row (teff_gspphot 6130.1 K, logg 4.178), 1 xp_summary row (41 BP/40 RP transits), 1 ap_class row (star prob 1.0). Datalink probe for that source: connection aborted -> full BP/RP coefficient spectra NOT retrieved / NOT CHECKED. Classification uses TAP ap_xp GSP-Phot parameters + gaia_source BP/RP photometry only.")
sec("Roman sample and matching (unique sources after 1-arcsec dedupe of parent rows)")
lines.append(U.groupby("prog").size().to_string())
lines.append("\nUnique class counts (frozen xp_class):")
lines.append(U.groupby(["prog","xp_class"]).size().to_string())
sec("Real vs shifted controls (matched rows, frozen classes on control matches)")
try: lines.append(pd.read_csv(OUT/"controls_class_counts.csv").to_string(index=False))
except Exception as e: lines.append(str(e))
lines.append("\nMatch counts (rows): 1049 real 4889 vs shift+60RA 62 / shift-60Dec 67; 1062 real 2598 vs 32/14; 1084 real 9476 vs 141/128. Unique Gaia ids real: 2565/1775/5939.")
sec("AP-XP coverage vs G (unique matched)")
for x,y,n in rows: lines.append(f"G~{x}: frac={y:.3f} n={n}")
sec("Dedupe overlaps <2as (unique set)")
oc=[c for c in U.columns if c.startswith("overlap_")]
lines.append(U[oc].sum().to_string())
cl=U[U.claimed_unusual]
lines.append(f"\nclaimed_unusual unique {len(cl)}; overlap_any_prior {int(cl.overlap_any_prior.sum())}; non-overlap {int((~cl.overlap_any_prior).sum())}")
lines.append(cl.groupby(["prog","xp_class"]).size().to_string())
sec("Strong supplementary HR WD-region diagnostics (MG>=10, bp<=1.0, P3; NOT frozen WD-like)")
st2=st[["prog","ra","dec","gaia_source_id","gaia_phot_g_mean_mag","gaia_bp_rp","MG_plx","plxsn","xp_teff","xp_logg","xp_class","overlap_any_prior","overlap_pm_all_catalogue"]]
lines.append(st2.to_string(index=False))
sec("Pixel verdicts (49-object Amendment-A4 set)")
lines.append(P.groupby(["prog","pixel_pass"]).size().to_string())
lines.append("\nNote: 1084 edge-cell catalogues contain F158 rows only (meta-verified for cell 261p72x59y63: only f158 visits); F087/F184 pixel = NOT CHECKED for those 1084 objects. F158 growth/centroid verdicts stand (see pixel_verdicts_wdsub.csv in work bundle).")
lines.append(P[["idx","prog","ra","dec","xp_class","pixel_pass"]].to_string(index=False))
sec("Skydex cones (match.py, 2 arcsec, index 2026-12-13T05:40:37Z)")
for f in ["skydex_claimed_matches.csv","skydex_strongHR_matches.csv"]:
    try: lines.append(f"\n{f}:\n"+pd.read_csv(OUT/f).to_string(index=False))
    except Exception as e: lines.append(f"{f}: {e}")
sec("Per-object pixel-set evidence (join pixel_set_gaia4xp.csv x pixel_verdicts_wdsub.csv by idx order in work files)")
PS=pd.read_csv(OUT/"pixel_set_gaia4xp.csv",dtype={"prog":str})
lines.append(PS[["prog","ra","dec","gaia_source_id","xp_class","pixel_group","gaia_phot_g_mean_mag","gaia_bp_rp","MG_plx","plxsn","xp_teff","xp_logg"]].to_string(index=False))
(OUT/"tables_bundle.txt").write_text("\n".join(lines))
shutil.copy(OUT/"tables_bundle.txt", SKY/"tables.txt")
print("tables done", (OUT/"tables_bundle.txt").stat().st_size)
print("cutouts retained in work (delete after entry review per brief):", len(list((OUT/"cutouts_wdsub").glob("*.png"))))
