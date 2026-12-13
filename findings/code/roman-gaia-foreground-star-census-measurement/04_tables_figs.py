import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_fgstars/results"; FIG="work/muse_fgstars/figs"
import os as _os; _os.makedirs(FIG,exist_ok=True)
audit=pd.read_csv(f"{OUT}/audit_fields.csv",dtype={"prog":str}).set_index("prog")
diag=pd.read_csv(f"{OUT}/gaia_diag.csv",dtype={"prog":str}).set_index("prog")
g2r=pd.read_csv(f"{OUT}/g2r_match_summary.csv",dtype={"prog":str}); r2g=pd.read_csv(f"{OUT}/r2g2_match_summary.csv",dtype={"prog":str})
S={}
for prog in ("1049","1062","1084"):
    S[prog]=dict(box_area=float(audit.loc[prog,"box_area_deg2"]),roman_area=float(audit.loc[prog,"roman_f158_area_deg2"]),
        coverage=float(audit.loc[prog,"coverage_roman_over_box"]),n_box=int(diag.loc[prog,"n_box"]),n_GQ21=int(diag.loc[prog,"n_GQ21"]))
    for tier in ("PLX3","PLX5","PLX5_CLEAN","NEAR1K","PM20"):
        r=g2r[(g2r.prog==prog)&(g2r.tier==tier)&(g2r["shift"]=="real")].iloc[0]
        sh=g2r[(g2r.prog==prog)&(g2r.tier==tier)&(g2r["shift"]!="real")]["n_match"]
        S[prog][tier]=dict(n_gaia=int(r.n_gaia),n_match=int(r.n_match),frac=float(r.frac),
            n_pointlike=int(r.n_match_pointlike_counterpart),med_sep=float(r.med_sep_arcsec),p90_sep=float(r.p90_sep_arcsec),
            shift_mean=float(sh.mean()),shift_min=int(sh.min()),shift_max=int(sh.max()),
            box_density=float(r.n_gaia)/S[prog]["box_area"],matched_density=float(r.n_match)/S[prog]["roman_area"])
    rrow=r2g[(r2g.prog==prog)&(r2g["shift"]=="real")].iloc[0]
    sh=r2g[(r2g.prog==prog)&(r2g["shift"].isin(["E+60","W-60","N+60","S-60"]))]
    S[prog]["R2G"]=dict(n=int(rrow.n_RBRIGHT),n_any=int(rrow.n_any),n_PLX3=int(rrow.n_PLX3),n_PLX5=int(rrow.n_PLX5),n_PLX5_CLEAN=int(rrow.n_PLX5_CLEAN),
        frac_any=float(rrow.n_any/rrow.n_RBRIGHT),frac_PLX5=float(rrow.n_PLX5/rrow.n_RBRIGHT),
        shift_PLX5_mean=float(sh.n_PLX5.mean()),shift_PLX5_min=int(sh.n_PLX5.min()),shift_PLX5_max=int(sh.n_PLX5.max()))
S["totals"]=dict(
    PLX5_match=int(sum(S[p]["PLX5"]["n_match"] for p in ("1049","1062","1084"))),
    PLX5_box=int(sum(S[p]["PLX5"]["n_gaia"] for p in ("1049","1062","1084"))),
    PLX3_match=int(sum(S[p]["PLX3"]["n_match"] for p in ("1049","1062","1084"))),
    RBRIGHT=int(sum(S[p]["R2G"]["n"] for p in ("1049","1062","1084"))),
    R2G_PLX5=int(sum(S[p]["R2G"]["n_PLX5"] for p in ("1049","1062","1084"))))
json.dump(S,open(f"{OUT}/summary.json","w"),indent=1)
# tables.txt bundle
lines=[]
def dump(name,df):
    lines.append(f"### {name}"); lines.append(df.to_string(index=False)); lines.append("")
dump("audit_fields",pd.read_csv(f"{OUT}/audit_fields.csv",dtype={"prog":str}))
dump("gaia_diag",diag.reset_index())
for prog in ("1049","1062","1084"):
    dump(f"gaia_bins_{prog} (PLX box counts, GQ21)",pd.read_csv(f"{OUT}/gaia_bins_{prog}.csv"))
lines.append("### NOTE: g2r n_match_pointlike_counterpart diagnostic is VOID (see AMENDMENT_A1); do not interpret"); dump("g2r_match_summary (real + 4 shifts)",g2r)
dump("r2g2_match_summary AMENDED denominator (gaiaorphans bright samples; see AMENDMENT_A1) real + shifts + bins",r2g)
# Roman-matched PLX5 bins by G/dist/colour from matched rows
M=pd.read_parquet(f"{OUT}/plx5_roman_matched_allfields.parquet")
def bins(df,col,edges,labels):
    lab=pd.cut(df[col],bins=edges,labels=labels,include_lowest=True)
    lab=np.array([x if pd.notna(x) else "missing" for x in lab]); s=pd.Series(lab).value_counts()
    return pd.DataFrame({"bin":labels+["missing"],"n":[int(s.get(l,0)) for l in labels+["missing"]]})
for dim,col,edges,labels in [("G","phot_g_mean_mag",[-9,15,16,17,18,19,20,21],["<15","15-16","16-17","17-18","18-19","19-20","20-21"]),("dist_pc","dist_pc",[0,250,500,1000,2000,5000,20000,1e12],["<250","250-500","500-1000","1000-2000","2000-5000","5000-20000",">=20000"]),("BP-RP","bp_rp",[-9,0,0.5,1,1.5,2,2.5,99],["<0","0-0.5","0.5-1","1-1.5","1.5-2","2-2.5",">=2.5"])]:
    for prog in ("1049","1062","1084","ALL"):
        sub=M if prog=="ALL" else M[M.prog==prog]
        b=bins(sub,col,edges,labels); b.insert(0,"field",prog); b.insert(0,"dim",dim); dump(f"PLX5 Roman-matched {prog} by {dim}",b)
open(f"{OUT}/tables.txt","w").write("\n".join(lines))
# Figures
fig,axes=plt.subplots(1,2,figsize=(8.5,3.6))
for prog,col in [("1049","tab:blue"),("1062","tab:orange"),("1084","tab:green")]:
    b=pd.read_csv(f"{OUT}/gaia_bins_{prog}.csv")
    g=b[(b.tier=="PLX5")&(b.dim=="G")]
    order=["<15","15-16","16-17","17-18","18-19","19-20","20-21"]
    vals=[int(g[g.bin==o].n.iloc[0]) if (g.bin==o).any() else 0 for o in order]
    axes[0].plot(order,vals,marker="o",color=col,label=prog+" box")
    d=b[(b.tier=="PLX5")&(b.dim=="dist_pc")]
    orderd=["<250","250-500","500-1000","1000-2000","2000-5000","5000-20000",">=20000"]
    valsd=[int(d[d.bin==o].n.iloc[0]) if (d.bin==o).any() else 0 for o in orderd]
    axes[1].plot(orderd,valsd,marker="o",color=col,label=prog+" box")
axes[0].set_xlabel("Gaia G bin"); axes[0].set_ylabel("PLX5 Gaia rows in box"); axes[0].set_title("PLX5 counts vs G (box)"); axes[0].tick_params(axis="x",rotation=35); axes[0].legend(fontsize=8)
axes[1].set_xlabel("naive distance bin (pc)"); axes[1].set_ylabel("PLX5 Gaia rows in box"); axes[1].set_title("PLX5 counts vs distance (box)"); axes[1].tick_params(axis="x",rotation=35); axes[1].legend(fontsize=8)
fig.tight_layout(); fig.savefig(f"{FIG}/plx5_box_counts.png",dpi=130); plt.close(fig)
# fig2: R2G PLX5 fraction vs m158
fig,ax=plt.subplots(figsize=(7.5,3.6))
labs=["<17","17-18","18-19","19-20"]
for prog,col in [("1049","tab:blue"),("1062","tab:orange"),("1084","tab:green")]:
    sub=r2g[r2g["shift"]=="real_bin:m158:"+prog]  # never matches; replaced below
    rows=[]
    for L in labs:
        r=r2g[(r2g.prog==prog)&(r2g["shift"]==f"real_bin:m158:{L}")]
        rows.append((L,float(r.n_PLX5.iloc[0]/r.n_RBRIGHT.iloc[0]) if len(r) and r.n_RBRIGHT.iloc[0] else np.nan))
    ax.plot(labs,[v for _,v in rows],marker="o",color=col,label=prog)
ax.set_xlabel("Roman F158 bin (bright sample, amended)"); ax.set_ylabel("fraction with Gaia PLX5 match")
ax.set_title("Roman bright stars with a Gaia PLX5 counterpart"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(f"{FIG}/r2g_plx5_fraction.png",dpi=130); plt.close(fig)
print("TABLES_FIGS DONE",S["totals"])
