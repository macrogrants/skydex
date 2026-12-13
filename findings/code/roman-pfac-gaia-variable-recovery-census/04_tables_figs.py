import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
W="work/muse_gaiavars"; OUT=W+"/results"; FIG=W+"/figs"; os.makedirs(FIG,exist_ok=True)
def wilson(k,n):
    if n==0: return (np.nan,np.nan,np.nan)
    z=1.959964; p=k/n; den=1+z*z/n; c=p+z*z/(2*n); h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return (100*p,100*max(0,(c-h)/den),100*min(1,(c+h)/den))
def frac(k,n): 
    p,lo,hi=wilson(k,n); return f"{k}/{n} = {p:.1f}% [{lo:.1f}%, {hi:.1f}%]" if n>=10 else f"{k}/{n} (n<10, count only)"
m=pd.read_csv(OUT+"/matched.csv")
ex=pd.read_csv(OUT+"/expanded_all.csv"); real=ex[ex.control=="real"].copy()
# fix master_f158 for real from matched by source_id where expanded NaN
mm=dict(zip(m.source_id,m.master_f158_ab))
real["master_f158_ab"]=real.master_f158_ab.fillna(real.source_id.map(mm))
ls=pd.read_csv("work/muse_deepvar/results/ls_all.csv")
shift=pd.read_csv(OUT+"/shifted_controls.csv")
L=[]
L.append("### denominators")
L.append(f"D_cone vari_summary rows (TAP 1.0deg cone, 2026-12-13) = {len(m)+(209-len(m))} total returned 209; pm_ok analysed = {len(m)}")
L.append(f"period-known (rrlyrae/cepheid/eclipsing/short_timescale/ms_oscillator precedence in RULES) = {int(np.isfinite(m.period_d).sum())}")
L.append(f"D_master (pm-ok matched to ucd master within 0.3arcsec) = {int(m.in_master.sum())}")
L.append(f"D_sample (matched to deepvar sample) = {int(np.isfinite(m.rid).sum())}")
L.append(f"D_searched (rid in deepvar ls_all) = {int(m.searched.sum())}")
L.append(f"decomposition pm-ok rows: {m.decomp.value_counts().to_dict()}")
L.append(f"expanded searchable (recomputed LS, n>=40 etc) = {int(real.searchable.sum())} of {len(real)} master rows")
L.append("")
L.append("### astrometry (audit 00, on-disk gaia_source vs deepvar sample)")
L.append("raw 2016 positions: 1112 within 0.3arcsec, median sep 0.060arcsec. PM-propagated to 2026.75: 1145 within 0.3arcsec, median sep 0.0044arcsec, p90 0.014arcsec, median offset (0.0003,0.0004)arcsec. Final radius 0.3arcsec. Matched Gaia-var to sample separations (arcsec): "+str(np.percentile(m.loc[np.isfinite(m.rid),"sep_sample"].values,[0,50,90,100]).round(4).tolist() if np.isfinite(m.rid).any() else "none"))
L.append("")
L.append("### primary tiers (D_sample, deepvar ls_all reused)")
prim=m[np.isfinite(m.rid)]
L.append(f"R_screen {frac(int((prim.roman_screen_pass==1).sum()),len(prim))}")
L.append(f"R_amp(amp>=0.15) {frac(int((prim.roman_amp>=0.15).sum()),len(prim))}")
L.append(f"R_period period-known in sample = {int(np.isfinite(prim.period_d).sum())} (undefined denominator)")
L.append(f"recovered_any(screen or amp-tier as defined in RULES; period tiers undefined) = {int(((prim.roman_screen_pass==1)|(prim.roman_amp>=0.15)).sum())}/{len(prim)}")
L.append("all-sample baselines ls_all: searched=%d screen=%d amp>=0.15=%d power>=0.30=%d"%(len(ls),int(ls.screen_pass.sum()),int((ls.amp>=0.15).sum()),int((ls.power>=0.30).sum())))
L.append("")
L.append("### shifted controls (sample, from 02_match)")
for _,r in shift.iterrows(): L.append(f"{r.control}: matched {int(r.n_matched)} screen {int(r.screen)} amp15 {int(r.amp15)} period {int(r.period)}")
L.append("")
L.append("### expanded tiers (D_master=111 recomputed, searchable subset)")
for lab,sub in [("real",real),("shift_ra10",ex[ex.control=="shift_ra10"]),("shift_dec10",ex[ex.control=="shift_dec10"])]:
    ssub=sub[sub.searchable] if lab=="real" else sub
    L.append(f"{lab}: n={len(sub)} searchable={int(sub.searchable.sum())} R_screen={int(sub.R_screen.sum())} R_amp={int(sub.R_amp.sum())} R_period={int(sub.R_period.sum())} R_fixedP={int(sub.R_fixedP.sum())}")
sr=real[real.searchable]
L.append(f"expanded R_screen searchable {frac(int(sr.R_screen.sum()),len(sr))}")
L.append(f"expanded R_amp searchable {frac(int(sr.R_amp.sum()),len(sr))}")
pk=real[np.isfinite(real.period_d)]
L.append(f"period-known in master {len(pk)}; with finite A_fixed {int(np.isfinite(pk.A_fixed).sum())}; R_fixedP {int(pk.R_fixedP.sum())}")
L.append(f"period-known searchable {int(pk.searchable.sum())}")
L.append("")
L.append("### period-known detail (all 15 in cone, pm-ok)")
for _,r in m[np.isfinite(m.period_d)].sort_values("period_d").iterrows():
    L.append(f"src {int(r.source_id)} class={r.best_class_name} P={r.period_d:.6g}d src={r.period_src} G={r.phot_g_mean_mag:.2f} GaiaAmp={r.range_mag_g_fov:.3f} decomp={r.decomp} masterF158={r.master_f158_ab}")
L.append("")
def bybins(df,col,bins,labels,rec_col="R_screen",searchable_only=True):
    out=[]
    if searchable_only and "searchable" in df: df=df[df.searchable]
    for i in range(len(bins)-1):
        if i==0: s=df[df[col]<bins[1]]
        elif i==len(bins)-2: s=df[df[col]>=bins[-2]]
        else: s=df[(df[col]>=bins[i])&(df[col]<bins[i+1])]
        k=int((s[rec_col]==True).sum()) if rec_col in s else 0
        out.append(f"{labels[i]}: {frac(k,len(s))}")
    s=df[~np.isfinite(df[col])]; out.append(f"missing: {frac(int((s[rec_col]==True).sum()) if rec_col in s else 0,len(s))}")
    return out
L.append("### expanded searchable recovery by Gaia G magnitude (R_screen)")
L.extend(bybins(sr,"phot_g_mean_mag",[0,16,18,19,20,99],["<16","16-18","18-19","19-20",">=20"]))
L.append("### expanded searchable recovery by Roman master F158 AB (R_screen)")
L.extend(bybins(sr,"master_f158_ab",[0,17,18,19,20,99],["<17","17-18","18-19","19-20",">=20"]))
L.append("### expanded searchable recovery by Gaia amplitude range_mag_g_fov (R_screen)")
L.extend(bybins(sr,"range_mag_g_fov",[0,0.1,0.3,1.0,99],["<0.1","0.1-0.3","0.3-1",">=1"]))
L.append("### expanded searchable recovery by class (R_screen)")
for c,s in sr.groupby(sr.best_class_name.fillna("missing")):
    L.append(f"{c}: {frac(int((s.R_screen==True).sum()),len(s))}")
L.append("### primary D_sample by class (R_screen/amp, counts)")
for c,s in prim.groupby(prim.best_class_name.fillna("missing")):
    L.append(f"{c}: n={len(s)} screen={int((s.roman_screen_pass==1).sum())} amp15={int((s.roman_amp>=0.15).sum())}")
L.append("")
L.append("### Roman amp (expanded searchable) summary")
L.append(f"max roman_amp={sr.roman_amp.max():.4f} median={sr.roman_amp.median():.4f} n amp>=0.10: {int((sr.roman_amp>=0.10).sum())}")
L.append(f"max roman_power={sr.roman_power.max():.3f}")
L.append("deepvar context reused: scrambles 2000 -> 0 screen passes; sine injections A>=0.20 screen recovery 98.7-100%, A=0.10 period-precise 98-100% but screen 0%; eclipse depth0.5 screen 33-37%")
open(OUT+"/tables.txt","w").write("\n".join(L)+"\n")
open(OUT+"/summary.txt","w").write("\n".join(L)+"\n")
print("\n".join(L))
# FIG1 denominator flow
fig,ax=plt.subplots(figsize=(8,4.2))
labels=["Gaia vari cone","PM-ok","In Roman master","Deepvar sample","Expanded searchable"]
vals=[209,len(m),int(m.in_master.sum()),int(np.isfinite(m.rid).sum()),int(real.searchable.sum())]
ax.barh(labels[::-1],vals[::-1],color="#4a6fa5")
for i,v in enumerate(vals[::-1]): ax.text(v+3,i,str(v),va="center")
ax.set_xlabel("rows"); ax.set_title("PFAC Gaia-variable denominator flow (2026-12-13 TAP cone)"); ax.set_xlim(0,max(vals)*1.18)
fig.tight_layout(); fig.savefig(FIG+"/denominator_flow.png",dpi=150); plt.close(fig)
# FIG2 recovery limits
fig,ax=plt.subplots(figsize=(8,4.2))
cats=["Primary D_sample\nscreen (reused)","Primary D_sample\namp>=0.15 (reused)","Expanded searchable\nscreen (recomputed)","Expanded searchable\namp>=0.15 (recomputed)"]
ks=[0,0,0,0]; ns=[len(prim),len(prim),len(sr),len(sr)]; ups=[wilson(0,n)[2] for n in ns]
ax.bar(cats,ks,color="#4a6fa5"); ax.errorbar(range(len(ns)),ks,yerr=[[0]*4,ups],fmt="none",ecolor="black",capsize=4,elinewidth=1.4)
for i,(n,u) in enumerate(zip(ns,ups)): ax.text(i,u+1.5,f"0/{n}\n95% upper {u:.1f}%",ha="center",fontsize=9)
ax.set_ylabel("recovered percent"); ax.set_ylim(0,max(ups)*1.25+5); ax.set_title("Gaia-variable recovery in Roman PFAC: all tiers zero, Wilson 95% upper limits")
fig.tight_layout(); fig.savefig(FIG+"/recovery_limits.png",dpi=150); plt.close(fig)
# FIG3 roman vs gaia amp
fig,ax=plt.subplots(figsize=(6.5,4.5))
s2=sr[np.isfinite(sr.range_mag_g_fov)&np.isfinite(sr.roman_amp)]
ax.scatter(s2.range_mag_g_fov,s2.roman_amp,s=28,color="#4a6fa5",edgecolor="k",linewidth=0.4)
ax.axhline(0.15,color="r",ls="--",label="deepvar amp cut 0.15")
ax.set_xlabel("Gaia G range_mag_g_fov (mag)"); ax.set_ylabel("Roman LS semi-amplitude (fractional)"); ax.set_title(f"Expanded searchable Gaia vars in PFAC (n={len(s2)})"); ax.legend()
fig.tight_layout(); fig.savefig(FIG+"/roman_vs_gaia_amp.png",dpi=150); plt.close(fig)
print("figs done")
