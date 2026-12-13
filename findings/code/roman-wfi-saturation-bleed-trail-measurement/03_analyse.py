import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_satbleed/"
M=pd.read_csv(W+"measurements.csv", dtype={"prog":str,"exp":str})
T=pd.read_csv(W+"targets.csv", dtype={"prog":str,"exp":str})
print(f"measurements rows {len(M)} targets {len(T)} edge_fail {int(M.get('edge_fail',0).sum()) if 'edge_fail' in M else 0}")
M=M[M.edge_fail==0].copy() if "edge_fail" in M else M
M["maskmax"]=M[["maskfrac_yp","maskfrac_ym","maskfrac_xp","maskfrac_xm"]].max(axis=1)
M["quality"]=(M.maskmax<=0.30)
print("quality pass frac", float(M.quality.mean()), "n", int(M.quality.sum()))
Q=M[M.quality].copy()
BINORD=["<15","15-16","16-17","17-18","18-19","19-20"]
def med(g,col): return float(np.nanmedian(g[col].to_numpy(dtype=float))) if len(g) else np.nan
# headline: prog x filt x ab_bin x sat
rows=[]
for (prog,filt,ab,sat),g in Q.groupby(["prog","filt","ab_bin","sat"], sort=False):
    rows.append(dict(prog=prog,filt=filt,ab_bin=ab,sat=bool(sat),n=len(g),
        med_len_yp20=med(g,"len_yp_20"),med_len_ym20=med(g,"len_ym_20"),med_len_xp20=med(g,"len_xp_20"),med_len_xm20=med(g,"len_xm_20"),
        med_len_yp5=med(g,"len_yp_5"),med_len_yp100=med(g,"len_yp_100"),
        med_len_ypm_shift41_20=med(g,"len_yp_shift41_20"),med_len_ymm_shift41_20=med(g,"len_ym_shift41_20"),
        med_sum_yp=med(g,"sum_yp"),med_sum_ym=med(g,"sum_ym"),med_sum_xp=med(g,"sum_xp"),med_sum_xm=med(g,"sum_xm"),
        med_peak_njy=med(g,"peak_njy_njy") if "peak_njy_njy" in g else med(g,"peak_njy"),
        med_nabove100=med(g,"n_above_100sig_11"),med_dqfrac_yp=med(g,"dqfrac_yp"),med_dqfrac_ym=med(g,"dqfrac_ym")))
H=pd.DataFrame(rows); H["ab_ord"]=H.ab_bin.map({b:i for i,b in enumerate(BINORD)})
H=H.sort_values(["prog","filt","ab_ord","sat"]).drop(columns="ab_ord")
H.to_csv(W+"headline.csv",index=False)
# pooled prog x ab_bin x sat
rows=[]
for (prog,ab,sat),g in Q.groupby(["prog","ab_bin","sat"],sort=False):
    rows.append(dict(prog=prog,ab_bin=ab,sat=bool(sat),n=len(g),med_len_yp20=med(g,"len_yp_20"),med_len_ym20=med(g,"len_ym_20"),
                     med_len_xp20=med(g,"len_xp_20"),med_len_xm20=med(g,"len_xm_20"),med_sum_yp=med(g,"sum_yp"),med_sum_ym=med(g,"sum_ym"),
                     med_peak_njy=med(g,"peak_njy")))
P=pd.DataFrame(rows); P["ab_ord"]=P.ab_bin.map({b:i for i,b in enumerate(BINORD)}); P=P.sort_values(["prog","ab_ord","sat"]).drop(columns="ab_ord")
P.to_csv(W+"pooled_prog.csv",index=False)
# bleed axis verdict: pooled sat AB<17
sat17=Q[(Q.sat)&(Q.ab<17)]
axis_vals={d: float(np.median(sat17[f"len_{d}_20"])) if len(sat17) else np.nan for d in ("yp","ym","xp","xm")}
axis=max(axis_vals, key=lambda k: axis_vals[k]) if len(sat17) else "yp"
print("axis medians (sat AB<17 pooled):",axis_vals,"-> axis",axis,"n=",len(sat17))
# onset per prog x filt: faintest bin (largest AB ord) where satfrac>0.5 OR median axis len>10, using ALL quality targets in bin
onrows=[]
for (prog,filt),g0 in Q.groupby(["prog","filt"]):
    onset=None; onset25=None
    for b in BINORD:
        g=g0[g0.ab_bin==b]
        if not len(g): continue
        satfrac=float(g.sat.mean()); mlen=float(np.median(g[f"len_{axis}_20"]))
        if (satfrac>0.5 or mlen>10): onset=(b,satfrac,mlen)  # faintest satisfying bin = transition
        if mlen>25: onset25=(b,satfrac,mlen)
    onrows.append(dict(prog=prog,filt=filt,onset_bin=onset[0] if onset else "",onset_satfrac=onset[1] if onset else np.nan,onset_medlen=onset[2] if onset else np.nan,
                       len25_bin=onset25[0] if onset25 else "",len25_medlen=onset25[2] if onset25 else np.nan))
ON=pd.DataFrame(onrows); ON.to_csv(W+"onset.csv",index=False)
# per-detector: sat AB<18 pooled
rows=[]
for det,g in Q[(Q.sat)&(Q.ab<18)].groupby("det"):
    rows.append(dict(det=int(det),n=len(g),med_len_axis20=med(g,f"len_{axis}_20"),med_sum_axis=med(g,f"sum_{axis}"),
                     med_len_yp20=med(g,"len_yp_20"),med_len_ym20=med(g,"len_ym_20"),med_peak_njy=med(g,"peak_njy")))
DT=pd.DataFrame(rows).sort_values("det"); DT.to_csv(W+"per_detector.csv",index=False)
# planted
try:
    PL=pd.read_csv(W+"planted.csv"); plant_txt=open(W+"planted_summary.txt").read().strip()
    plant_line=plant_txt.splitlines()[0]
except Exception as e:
    PL=None; plant_line=f"planted not available ({e!r})"
lines=[]
lines.append(f"measurements: {len(M)} rows, {len(T)} targets selected, quality (maskmax<=0.30) {int(Q.shape[0])} rows ({float(M.quality.mean()):.3f})")
lines.append(f"bleed axis (pooled sat AB<17, n={len(sat17)}): {axis} medians yp={axis_vals.get('yp'):.1f} ym={axis_vals.get('ym'):.1f} xp={axis_vals.get('xp'):.1f} xm={axis_vals.get('xm'):.1f} px (length_beyond8@20)")
lines.append("")
lines.append("HEADLINE prog x filt x ab_bin x sat (medians, quality targets):")
lines.append(H.to_string(index=False))
lines.append("\nPOOLED prog x ab_bin x sat:")
lines.append(P.to_string(index=False))
lines.append("\nONSET (faintest bin with satfrac>0.5 or median axis len>10; and len>25 bin):")
lines.append(ON.to_string(index=False))
lines.append("\nPER-DETECTOR sat AB<18:")
lines.append(DT.to_string(index=False))
lines.append("\nPLANTED: "+plant_line)
if PL is not None: lines.append(PL.to_string(index=False))
# control comparisons pooled sat vs unsat AB<17
for satlab,gg in [("sat",Q[(Q.sat)&(Q.ab<17)]),("unsat",Q[(~Q.sat)&(Q.ab<17)]),("sat18-19",Q[(Q.sat)&(Q.ab>=18)&(Q.ab<19)]),("unsat18-19",Q[(~Q.sat)&(Q.ab>=18)&(Q.ab<19)])]:
    if len(gg):
        lines.append(f"{satlab} n={len(gg)} medlen yp20={np.median(gg.len_yp_20):.1f} ym20={np.median(gg.len_ym_20):.1f} xp20={np.median(gg.len_xp_20):.1f} xm20={np.median(gg.len_xm_20):.1f} shift41yp20={np.median(gg.len_yp_shift41_20):.1f} medpeak={np.median(gg.peak_njy):.3g}")

# supplementary (post-freeze breakdown, disclosed): point-source subset is_extended==False
try:
    TT = T.set_index("target_id") if "target_id" in T else None
    if TT is not None and "is_extended" in TT:
        Q2 = Q.copy(); Q2["is_extended"] = TT.loc[Q2.target_id, "is_extended"].to_numpy()
        rows = []
        for (prog,ab,sat),g in Q2[(~Q2.is_extended)].groupby(["prog","ab_bin","sat"],sort=False):
            rows.append(dict(prog=prog,ab_bin=ab,sat=bool(sat),n=len(g),med_len_yp20=med(g,"len_yp_20"),med_len_ym20=med(g,"len_ym_20"),med_len_xp20=med(g,"len_xp_20"),med_len_xm20=med(g,"len_xm_20"),med_sum_yp=med(g,"sum_yp"),med_peak_njy=med(g,"peak_njy")))
        PS = pd.DataFrame(rows); PS["ab_ord"] = PS.ab_bin.map({b:i for i,b in enumerate(BINORD)}); PS = PS.sort_values(["prog","ab_ord","sat"]).drop(columns="ab_ord")
        PS.to_csv(W+"pooled_pointsource.csv", index=False)
        lines.append("\nSUPPLEMENTARY point-source subset (is_extended==False, catalogue flag):")
        lines.append(PS.to_string(index=False))
        gsat = Q2[(~Q2.is_extended)&(Q2.sat)&(Q2.ab<17)]; guns = Q2[(~Q2.is_extended)&(~Q2.sat)&(Q2.ab<17)]
        if len(gsat): lines.append(f"pointsat AB<17 n={len(gsat)} medlen yp20={np.median(gsat.len_yp_20):.1f} ym20={np.median(gsat.len_ym_20):.1f} xp20={np.median(gsat.len_xp_20):.1f} xm20={np.median(gsat.len_xm_20):.1f}")
        if len(guns): lines.append(f"pointunsat AB<17 n={len(guns)} medlen yp20={np.median(guns.len_yp_20):.1f} ym20={np.median(guns.len_ym_20):.1f} xp20={np.median(guns.len_xp_20):.1f} xm20={np.median(guns.len_xm_20):.1f}")
        lines.append(f"extended fraction: sat AB<17 {float(Q2[(Q2.sat)&(Q2.ab<17)].is_extended.mean()):.3f} (n={int(((Q2.sat)&(Q2.ab<17)).sum())}); unsat AB<17 {float(Q2[(~Q2.sat)&(Q2.ab<17)].is_extended.mean()):.3f} (n={int(((~Q2.sat)&(Q2.ab<17)).sum())})")
except Exception as e:
    lines.append(f"point-source supplementary FAILED {e!r}")


# asymmetry (axis minus opposite) for saturated bins, pooled programmes
lines.append("\nASYMMETRY saturated pooled (median of per-target differences, 20sigma):")
for b in BINORD:
    g = Q[(Q.sat)&(Q.ab_bin==b)]
    if len(g)>=3:
        lines.append(f"AB {b} n={len(g)} yp-ym={np.median(g.len_yp_20-g.len_ym_20):.1f} xp-xm={np.median(g.len_xp_20-g.len_xm_20):.1f} med yp={np.median(g.len_yp_20):.1f} ym={np.median(g.len_ym_20):.1f} xp={np.median(g.len_xp_20):.1f} xm={np.median(g.len_xm_20):.1f}")

open(W+"summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines[:8]))
print("... full summary in summary.txt")
