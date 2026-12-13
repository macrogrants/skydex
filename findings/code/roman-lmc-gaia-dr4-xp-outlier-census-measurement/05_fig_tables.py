import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Figures + compact tables. Regenerated from 03/04 outputs only. Finalist tables split to respect staged-file size limits.
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4lmcxp"); RES=os.path.join(W,"results"); FIG=os.path.join(W,"fig")
os.makedirs(FIG,exist_ok=True)
F=pd.read_csv(os.path.join(RES,"unknown_objects_ranked.csv"),dtype={"source_id":str})
S=pd.read_csv(os.path.join(RES,"summary_counts.csv"))
print("finalists",len(F),F.verdict.value_counts().to_dict())
fig,ax=plt.subplots(figsize=(7,5))
try:
    B=pd.read_csv(os.path.join(RES,"locus_bins.csv")); ok=B.n>=200
    ax.plot(0.5*(B.bin_lo[ok]+B.bin_hi[ok]),10**B.med_logteff[ok],"-",color="0.7",lw=1,label="bulk locus median (bins>=200)")
except Exception as e:
    print("locus overlay skip",e)
colmap={"unknown candidate":"red","unknown candidate (SIMBAD pending)":"orange","known-match":"blue","control-consistent":"0.55"}
for v,g in F.groupby("verdict"):
    ax.scatter(g.bp_rp,g.teff_gspphot,s=25,c=colmap.get(v,"k"),label="%s (%d)"%(v,len(g)),alpha=0.8,edgecolors="k",linewidths=0.3)
ax.set_xlim(-0.5,4.0); ax.set_ylim(2500,40000); ax.set_yscale("log")
ax.set_xlabel("Gaia DR4 bp_rp (mag)"); ax.set_ylabel("teff_gspphot (K, log scale)"); ax.legend(fontsize=8,loc="lower left")
ax.set_title("LMC XP locus (bulk bins) + finalists by verdict")
fig.tight_layout(); fig.savefig(os.path.join(FIG,"fig_locus.png"),dpi=65); plt.close(fig)
fig,ax=plt.subplots(figsize=(7,4.5))
try:
    cm=S.section=="channel_main_hull_Qxp"; cc=S.section=="channel_control_Qxp"
    chans=list(S[cm].channel.values)
    mv=[float(S[cm].rate_per10k_Qxp.values[i]) for i in range(cm.sum())]
    cv=[float(S[cc].rate_per10k_Qxp.values[i]) if cc.sum()>i else np.nan for i in range(len(chans))]
    x=np.arange(len(chans)); w=0.38
    ax.bar(x-w/2,mv,w,label="main hull (per 10k QXP)"); ax.bar(x+w/2,cv,w,label="control cone (per 10k QXP)")
    ax.set_xticks(x); ax.set_xticklabels(chans,rotation=20,fontsize=8)
    ax.set_ylabel("rate per 10k QXP sources"); ax.legend(fontsize=8)
    ax.set_title("XP outlier channel rates: main hull vs shifted control cone")
except Exception as e:
    ax.text(0.5,0.5,"channel rates unavailable: %s"%e,ha="center")
fig.tight_layout(); fig.savefig(os.path.join(FIG,"fig_channel_rates.png"),dpi=65); plt.close(fig)
fig,ax=plt.subplots(figsize=(7,5))
g=F[np.isfinite(pd.to_numeric(F.roman_m_f158,errors="coerce"))]
ax.scatter(pd.to_numeric(g.roman_c106_158,errors="coerce"),pd.to_numeric(g.roman_m_f158,errors="coerce"),s=28,c=[colmap.get(v,"k") for v in g.verdict],alpha=0.85,edgecolors="k",linewidths=0.3)
ax.invert_yaxis(); ax.set_xlabel("Roman c106_158 = m_f106 - m_f158"); ax.set_ylabel("Roman m_f158 (AB)")
ax.set_title("Finalists with Roman counterparts (colour-mag, verdict colours)")
for v in colmap: ax.scatter([],[],c=colmap[v],label=v)
ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"fig_roman_cmd.png"),dpi=65); plt.close(fig)
# compact finalist tables (split for stage size limits); verdict codes: U/P/K/C
code={"unknown candidate":"U","unknown candidate (SIMBAD pending)":"UP","known-match":"K","control-consistent":"C"}
cols=["rank","source_id","channels","roman_tier","phot_g_mean_mag","bp_rp","teff_gspphot","logg_gspphot","ew_espels_halpha_probability","neuron_oa_dist_percentile_rank","log_bpchi","log_rpchi","classprob_dsc_combmod_star","classprob_dsc_combmod_galaxy","classprob_dsc_combmod_quasar","roman_m_f158","roman_c106_158","roman_c129_158","roman_sat1","roman_sat2","ext_cat_prop","ext_vtype_prop","spectraltype_espels","libname_gspphot"]
C=F.copy(); C["vcode"]=C.verdict.map(code)
keep=["rank","vcode"]+[c for c in cols if c not in ("rank",) and c in C.columns]
def write_compact(df,path,header):
    with open(path,"w") as fh:
        fh.write(header+"\n"); fh.write(df[keep].to_csv(index=False,float_format="%.4g"))
    print(path,os.path.getsize(path))
hdr="rank,vcode(U=unknown candidate,UP=unknown candidate SIMBAD pending,K=known-match,C=control-consistent),source_id,channels,roman_tier,G,bp_rp,teff,logg,ew_halpha_prob,oa_pctile,log_bpchi,log_rpchi,comb_star,comb_gal,comb_qso,roman_m158,roman_c106_158,roman_c129_158,roman_sat1,roman_sat2,ext_cat,ext_vtype,spectraltype_espels,libname"
unk=C[C.verdict.str.startswith("unknown candidate")]; known=C[C.verdict=="known-match"]; ctrl=C[C.verdict=="control-consistent"]
write_compact(unk,os.path.join(RES,"tables_unknowns.txt"),hdr)
write_compact(known,os.path.join(RES,"tables_known.txt"),hdr)
h=len(ctrl)//2
write_compact(ctrl.iloc[:h],os.path.join(RES,"tables_control_a.txt"),hdr)
write_compact(ctrl.iloc[h:],os.path.join(RES,"tables_control_b.txt"),hdr)
lines=["### summary_counts.csv",S.to_csv(index=False,float_format="%.5g"),"### locus_bins.csv"]
try: lines.append(pd.read_csv(os.path.join(RES,"locus_bins.csv")).to_csv(index=False,float_format="%.5g"))
except Exception: pass
lines.append("### counts finalists=%d verdicts=%s tiers=%s"%(len(F),F.verdict.value_counts().to_dict(),F.roman_tier.value_counts().to_dict()))
open(os.path.join(RES,"tables.txt"),"w").write("\n".join(lines))
print("DONE05")
