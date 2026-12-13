import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, glob
RES="work/muse_gaiadr4m13/results"; RAW="work/muse_gaiadr4m13/raw"; FIG="work/muse_gaiadr4m13/figs"; os.makedirs(FIG,exist_ok=True)
rng=np.random.default_rng(7)
G=pd.read_csv(f"{RES}/dr4_cone_classified.csv")
bulka=-3.142; bulkd=-2.564
sub=G[np.isfinite(G.pmra)]
if len(sub)>9000: sub=sub.sample(9000,random_state=7)
fig,ax=plt.subplots(figsize=(7,5))
cols={"member":"#2266aa","outlier":"#cc3311","grey":"#999999"}
for v in ["grey","member","outlier"]:
    s=sub[sub.pm_verdict==v]; ax.scatter(s.pmra,s.pmdec,s=3,alpha=0.55,color=cols[v],label=f"{v} (cone n={(G.pm_verdict==v).sum()})")
ax.plot(bulka,bulkd,"k+",ms=14,mew=2)
ax.set_xlim(-15,10); ax.set_ylim(-15,10)
ax.set_xlabel("DR4 pmra (mas/yr)"); ax.set_ylabel("DR4 pmdec (mas/yr)")
ax.set_title("Gaia DR4 proper motions in the M13 cone (r<=0.75 deg)\nbulk (median, r<=15 arcmin, G<=20.5) = (-3.142, -2.564), s=0.408 mas/yr")
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(f"{FIG}/pm_plane.png",dpi=130); plt.close(fig)
A=pd.read_csv(f"{RES}/annuli.csv")
fig,axs=plt.subplots(1,2,figsize=(10,4.2))
lab=[f"{int(a)}-{int(b)}" for a,b in zip(A.rlo,A.rhi)]
axs[0].bar(lab,A.outlier/np.maximum(A.n_dr4_pm,1)*100,color="#cc3311")
axs[0].set_ylabel("PM-outlier fraction among DR4 PM sources (%)"); axs[0].set_xlabel("radius from M13 centre (arcmin)")
axs[0].set_title("Outlier fraction vs radius\n(offset cone: 52% outliers at fixed bulk)")
axs[1].bar(lab,A.dr4_matched_roman/np.maximum(A.n_roman_date1,1)*100,color="#2266aa")
axs[1].set_ylabel("DR4 sources matched to a Roman date-1 source per 100 Roman (%)"); axs[1].set_xlabel("radius from M13 centre (arcmin)")
axs[1].set_title("Gaia DR4 vs Roman counts vs radius\n(core crowding suppresses both)")
for ax in axs: ax.tick_params(labelsize=8)
fig.tight_layout(); fig.savefig(f"{FIG}/annuli.png",dpi=130); plt.close(fig)
cats=["vari_summary\nin cone","matched to\nRoman (0.3as)","in prior Roman\nselections (2as)","V3 new-variable\ncandidates (frozen)","shifted V3\nanalogue (mean)"]
vals=[24302,19283,55,16012,1980]
fig,ax=plt.subplots(figsize=(8,4.4))
ax.bar(cats,vals,color=["#2266aa","#228844","#cc9911","#cc3311","#888888"])
ax.set_yscale("log"); ax.set_ylabel("count (log scale)")
ax.set_title("DR4 variables in the M13 cone: funnel\nV3 is dominated by classifier-only vari_summary rows (14706 of 16012 have no period-table row)")
for i,v in enumerate(vals): ax.text(i,v*1.25,f"{v}",ha="center",fontsize=10)
ax.tick_params(labelsize=8); fig.tight_layout(); fig.savefig(f"{FIG}/var_funnel.png",dpi=130); plt.close(fig)
# tables bundle
out=[]
def sec(name,path):
    out.append(f"\n### {name}\n")
    try: out.append(open(path).read())
    except Exception as e: out.append(f"(missing {path}: {e})\n")
sec("match_summary.txt",f"{RES}/match_summary.txt")
sec("annuli.csv",f"{RES}/annuli.csv")
sec("shifted.csv",f"{RES}/shifted.csv")
sec("injection.csv",f"{RES}/injection.csv")
sec("prior_recovery.csv (per prior object)",f"{RES}/prior_recovery.csv")
sec("dispose_summary.txt",f"{RES}/dispose_summary.txt")
F=pd.read_csv(f"{RES}/finalists.csv").head(30)
keep=["fin_rank","fin_class","ra","dec","mag","r_arcmin","nn","both_dates","dr4_source_id","dr4_phot_g_mean_mag","dr4_bp_rp","dr4_pm_verdict","dr4_chi2_pm","dr4_parallax","plx_snr","dr4_period_d","dr4_period_table","dr4_class","dr4_class_prob","sep_prior","sep_known","sep_simbadfield","known_name","simbadfield_name","simbad_fresh","dr4_only","v3_newvar","blend_flag"]
keep=[c for c in keep if c in F.columns]
out.append("\n### finalists.csv (30 ranked finalists, disposition columns)\n"+F[keep].to_csv(index=False))
sec("finalist_lc.csv (Roman startable LS stats by finalist)",f"{RES}/finalist_lc.csv")
sec("pixel_finalists.csv",f"{RES}/pixel_finalists.csv")
sec("skydex_matches.csv",f"{RES}/skydex_matches.csv")
sec("unknowns_prelim.csv HEAD (full file in work, not staged)",f"{RES}/unknowns_prelim_head.csv") if os.path.exists(f"{RES}/unknowns_prelim_head.csv") else None
try:
    U=pd.read_csv(f"{RES}/unknowns_prelim.csv"); out.append(f"\n### unknowns_prelim.csv summary\nrows={len(U)}\n"+U.verdict_headline.value_counts().to_string()+"\n(full 22656-row file retained in work dir; rebuilt by 03_match.py)\n")
except Exception as e: out.append(f"\n### unknowns summary FAIL {e}\n")
sec("inventory_log.txt",f"{RAW}/inventory_log.txt")
sec("query_log.txt",f"{RAW}/query_log.txt")
sec("simbad_query_log.txt",f"{RAW}/simbad_query_log.txt")
sec("audit.txt (step-zero)",f"{RES}/audit.txt")
open(f"{RES}/tables.txt","w").write("".join(out))
# query caches text: cone ADQLs + logs (by-id period chunks listed by manifest)
qc=[]
qc.append("ESA TAP Gaia DR4 query caches for muse_gaiadr4m13 (2026-12-13).\nCone-tile ADQLs and logs follow; by-id period-table chunk ADQL/CSV files are in raw/ and rebuilt by 02_query.py (manifest counts below).\n")
for pat in ["control_*.adql.txt","gaia_source_m13_*.adql.txt","vari_summary_m13_*.adql.txt","gaia_source_offset_*.adql.txt","tap_schema_*.adql.txt","simbad_canary*.adql.txt"]:
    for f in sorted(glob.glob(f"{RAW}/{pat}")):
        qc.append(f"\n### {os.path.basename(f)}\n"+open(f).read())
for f in sorted(glob.glob(f"{RAW}/*flag_m13_*.csv")):
    qc.append(f"BYID {os.path.basename(f)} rows={sum(1 for _ in open(f))-1}\n")
for name in ["inventory_log.txt","query_log.txt","simbad_query_log.txt"]:
    p=f"{RAW}/{name}"
    if os.path.exists(p): qc.append(f"\n### {name}\n"+open(p).read())
open(f"{RES}/query_caches.txt","w").write("".join(qc))
for f in ["pm_plane.png","annuli.png","var_funnel.png"]:
    import os as _o; print(f,_o.path.getsize(f"{FIG}/{f}"))
print("tables bytes",os.path.getsize(f"{RES}/tables.txt"),"qc bytes",os.path.getsize(f"{RES}/query_caches.txt"))
print("FIGS TABLES DONE")
