import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Summary tables + figures from final tables only (RULES sec.10-11). Verifies figures non-blank.
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"work/muse_gaia4var/results"); FIG=os.path.join(ROOT,"work/muse_gaia4var/figs"); os.makedirs(FIG,exist_ok=True)
lines=[]; cand=[]
stats=pd.read_csv(os.path.join(OUT,"match_stats.csv"))
for prog in ("1049","1062","1084"):
    G=pd.read_csv(os.path.join(OUT,f"deduped_{prog}.csv"),dtype={"source_id":str})
    prim=G.tier=="primary_pm"; sec=G.tier=="secondary_nopm_cat"
    lines.append(f"### field {prog}")
    lines.append(f"DR4 vari_summary rows in box={len(G)} pm_ok={int(G.pm_ok.sum())} ref_epoch_vals={sorted(G.ref_epoch.dropna().unique().tolist())[:4]} roman_med_yr={float(G.roman_med_yr.iloc[0]):.3f}")
    lines.append(f"tiers primary_pm={int(prim.sum())} secondary_nopm={int(sec.sum())} near={int((G.tier=='near_0p3_2').sum())} unmatched={int((G.tier=='unmatched').sum())}")
    if prim.sum(): lines.append(f"primary sep arcsec median={float(G.loc[prim,'sep_prop'].median()):.4f} p90={float(G.loc[prim,'sep_prop'].quantile(0.9)):.4f} max={float(G.loc[prim,'sep_prop'].max()):.4f}")
    lines.append(f"prior-known among primary: dr3_id={int((prim&G.dr3_id_match).sum())} dr3_pos={int((prim&G.dr3_pos_match).sum())} skydex={int((prim&G.skydex_hit).sum())} any_prior={int((prim&G.prior_known).sum())} NOVEL_primary={int(G.novel_dr4.sum())}")
    lines.append(f"classifiers among novel primary: {G.loc[G.novel_dr4,'classifier_best_class_name'].value_counts(dropna=False).head(12).to_dict() if 'classifier_best_class_name' in G else 'no classifier col'}")
    lines.append(f"period-known among novel primary={int((G.novel_dr4&np.isfinite(G.period_d)).sum())} period_src={G.loc[G.novel_dr4,'period_src'].value_counts(dropna=False).to_dict()}")
    ms=stats[stats.prog==prog]; lines.append("match controls: "+"; ".join(f"{r.control}: pm03={int(r.n_matched_pm03)} (periodknown {int(r.n_matched_pm03_periodknown)})" for _,r in ms.iterrows()))
    # Tier C (pm fields)
    if "roman_magstd_f158" in G:
        tc=G.novel_dr4&(G.roman_magstd_f158>=0.10)
        if "roman_n_f158" in G: tc=tc&(G.roman_n_f158>=20)
        if "roman_sn_f158" in G: tc=tc&(G.roman_sn_f158>=10)
        lines.append(f"TierC catalogue-suggestive (magstd_f158>=0.10,n>=20,sn>=10) among novel primary={int(tc.sum())} (descriptive only)")
    cand.append(G[G.novel_dr4].copy())
# Tier A
try:
    A=pd.read_csv(os.path.join(OUT,"tierA_1084.csv"),dtype={"source_id":str})
    for lab in ["real","shift_ra10","shift_dec10"]:
        s=A[A.control==lab]; conf=s[s.R_screen|s.R_period|s.R_fixedP]
        lines.append(f"TierA1084 {lab}: n={len(s)} searchable={int(s.searchable.sum())} screen={int(s.R_screen.sum())} period={int(s.R_period.sum())} fixedP={int(s.R_fixedP.sum())} range={int(s.R_range.sum())} confirmed={len(conf)} novel_confirmed={int((conf.novel_dr4==True).sum()) if len(conf) else 0}")
        if lab=="real" and len(conf): lines.append(conf[["source_id","best_class","period_d","period_src","roman_P_best","roman_power","roman_amp","A_fixed","A_fixed_snr","scramble_frac","novel_dr4"]].to_string(index=False))
except Exception as e: lines.append(f"TierA unavailable {e!r}")
# Tier B
try:
    B=pd.read_csv(os.path.join(OUT,"tierB_results.csv"),dtype={"source_id":str})
    for (prog,lab),s in B.groupby(["prog","control"]):
        ps=s[s.pass_tierb]; lines.append(f"TierB {prog} {lab}: filter-cells tested={len(s)} passes={int(s.pass_tierb.sum())} stars={ps.source_id.nunique()} novel_stars={ps.loc[ps.novel_dr4==True,'source_id'].nunique() if len(ps) else 0}")
    real=B[(B.control=="real")&B.pass_tierb]; lines.append("TierB real passers (filter cells):\n"+(real.to_string(index=False) if len(real) else "none"))
except Exception as e: lines.append(f"TierB unavailable {e!r}")
C=pd.concat(cand,ignore_index=True) if cand else pd.DataFrame()
C.to_csv(os.path.join(OUT,"novel_candidates_all.csv"),index=False)
open(os.path.join(OUT,"summary_tables.txt"),"w").write("\n".join(lines)+"\n")
print("\n".join(lines))
# Figures
try:
    fig,axes=plt.subplots(1,2,figsize=(10,4))
    x=np.arange(len(stats)); labs=stats.prog.astype(str)+"/"+stats.control.astype(str)
    axes[0].bar(range(len(stats)),stats.n_matched_pm03,color=["tab:blue" if c=="real" else "tab:orange" for c in stats.control]); axes[0].set_xticks(range(len(stats))); axes[0].set_xticklabels(labs,rotation=60,ha="right",fontsize=7); axes[0].set_ylabel("PM-propagated matches <=0.3 arcsec"); axes[0].set_title("DR4-to-Roman matches: real vs shifted")
    A=pd.read_csv(os.path.join(OUT,"tierA_1084.csv"))
    for lab,col in [("real","tab:blue"),("shift_ra10","tab:orange"),("shift_dec10","tab:green")]:
        s=A[A.control==lab]; axes[1].scatter(s.roman_amp,s.roman_power,s=8,label=lab,color=col,alpha=0.7)
    axes[1].axhline(0.30,color="k",lw=0.8); axes[1].axvline(0.15,color="k",lw=0.8); axes[1].set_xlabel("Roman LS amp (1084 Tier A)"); axes[1].set_ylabel("LS power"); axes[1].set_title("Tier A screen plane (1084)"); axes[1].legend(fontsize=8)
    fig.tight_layout(); p=os.path.join(FIG,"match_and_tierA.png"); fig.savefig(p,dpi=130); plt.close(fig)
    from PIL import Image
    im=np.asarray(Image.open(p).convert("L"),dtype=float); print("FIG",p,"std",float(im.std()),"nonwhite_frac",float((im<250).mean()),"bytes",os.path.getsize(p))
    assert im.std()>1 and (im<250).mean()>0.01
except Exception as e:
    print("FIGURE FAILED",repr(e)); raise
print("SUMMARY DONE")
