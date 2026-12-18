import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Figures (3, viewed) + tables.txt/query_caches.txt bundles. Frozen RULES 2026-12-14T09:30Z.
import json, glob
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr41026var"); RAW=os.path.join(W,"raw"); RES=os.path.join(W,"results"); FIG=os.path.join(W,"fig")
os.makedirs(FIG,exist_ok=True)
RA0,DEC0=282.25,38.33334; COSD=np.cos(np.radians(DEC0))
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
counts=json.load(open(os.path.join(RES,"counts.json")))
ranked=pd.read_csv(os.path.join(RES,"candidates_ranked.csv")) if os.path.exists(os.path.join(RES,"candidates_ranked.csv")) else pd.DataFrame()
figd=pd.read_csv(os.path.join(RES,"hull_figdata.csv"))
cat=pd.read_parquet(os.path.join(ROOT,"work/muse_1026brightflux/results/catalogue_1026.parquet"))
cat["snr"]=pd.to_numeric(cat.psf_flux,errors="coerce")/pd.to_numeric(cat.psf_flux_err,errors="coerce")
cat["mag_f146"]=31.4-2.5*np.log10(pd.to_numeric(cat.psf_flux,errors="coerce").where(lambda s:s>0))
rx=(cat.ra_psf.values-RA0)*COSD*3600; ry=(cat.dec_psf.values-DEC0)*3600
hull=np.load(os.path.join(W,"footprint_hull_proj.npy"))
# Fig1 footprint
fig,ax=plt.subplots(figsize=(7,6))
sub=cat[cat.snr>=5].iloc[::7]
sx=(sub.ra_psf.values-RA0)*COSD*3600; sy=(sub.dec_psf.values-DEC0)*3600
ax.scatter(sx,sy,s=1,c="0.85",label="Roman S/N>=5 rows (1/7 sampled)")
ax.plot(np.r_[hull[:,0],hull[0,0]],np.r_[hull[:,1],hull[0,1]],"k-",lw=1.2,label="footprint hull (decimated)")
m=figd.real_sep.values<=0.3
ax.scatter(figd.px.values[m],figd.py.values[m],s=9,c="tab:blue",label="DR4 vari in hull, matched <0.3as (%d)"%int(m.sum()))
ax.scatter(figd.px.values[~m],figd.py.values[~m],s=14,facecolors="none",edgecolors="tab:red",label="DR4 vari in hull, unmatched (%d)"%int((~m).sum()))
ax.set_xlabel("projected offset from (282.25,+38.33334) [arcsec, east]"); ax.set_ylabel("north [arcsec]")
ax.set_title("Program 1026 footprint and Gaia DR4 variable sources in hull"); ax.legend(fontsize=7,loc="best"); ax.set_aspect("equal")
fig.tight_layout(); fig.savefig(os.path.join(FIG,"footprint_map.png"),dpi=82); plt.close(fig)
# Fig2 funnel + controls
specs=["rrlyrae","cepheid","eclipsing_binary","short_timescale","long_period_variable","rotation_modulation"]
labels=["cone\nfetched","in hull+PM","matched<0.3as","N1-N3 pass"]
fig,axes=plt.subplots(1,2,figsize=(10,4.2))
x=np.arange(len(specs))
for i,lab in enumerate(labels):
    key=["cone_fetched","in_hull","matched03_hull","pre_pass"][i]
    vals=[counts[s][key] for s in specs]
    axes[0].bar(x+(i-1.5)*0.18,[max(v,0.4) for v in vals],width=0.18,label=lab)
axes[0].set_xticks(x); axes[0].set_xticklabels([s.replace("_","\n") for s in specs],fontsize=7)
axes[0].set_yscale("log"); axes[0].set_ylabel("sources (log)"); axes[0].set_title("Per-table funnel (log)"); axes[0].legend(fontsize=8)
ctrl=counts["controls"]
axes[1].bar(["real","shift +10as E","shift +10as N"],[ctrl["real_pre"],ctrl["shiftx_pre"],ctrl["shifty_pre"]],color=["tab:blue","tab:orange","tab:green"])
axes[1].set_ylabel("pre-SIMBAD gate passers (N1-N3)"); axes[1].set_title("Real vs shifted controls")
for i,v in enumerate([ctrl["real_pre"],ctrl["shiftx_pre"],ctrl["shifty_pre"]]): axes[1].text(i,v,str(v),ha="center",va="bottom")
fig.tight_layout(); fig.savefig(os.path.join(FIG,"recovery_funnel.png"),dpi=110); plt.close(fig)
# Fig3 G vs Roman F146 scatter for hull matched (nearest roman row)
fin=np.isfinite(rx)&np.isfinite(ry)
tree=cKDTree(np.column_stack([rx[fin],ry[fin]]))
idxfin=np.where(fin)[0]
d,j=tree.query(np.column_stack([figd.px.values,figd.py.values]),k=1)
figd["roman_mag_nearest"]=cat.mag_f146.values[idxfin[j]]; figd["sep_nearest"]=d
mm=figd[figd.sep_nearest<=0.3]
fig,ax=plt.subplots(figsize=(7,5.5))
ax.scatter(mm.phot_g_mean_mag,mm.roman_mag_nearest,s=8,c="tab:blue",alpha=0.6,label="hull DR4 vari matched <0.3as (n=%d)"%len(mm))
g=np.linspace(12,23,10); ax.plot(g,g-2.0,"k--",lw=1,label="G-2 guide (illustrative)")
ax.set_xlabel("Gaia DR4 G [mag]"); ax.set_ylabel("Roman F146 [mag] (single exposure)"); ax.set_xlim(12,23); ax.set_ylim(24,12)
ax.set_title("Roman cross-check: Gaia G vs Roman F146 for matched DR4 variables"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"g_vs_f146.png"),dpi=95); plt.close(fig)
for f in ["footprint_map.png","recovery_funnel.png","g_vs_f146.png"]:
    from PIL import Image
    im=np.asarray(Image.open(os.path.join(FIG,f)).convert("L"),dtype=float)
    p("FIG %s bytes=%d std=%.1f mean=%.1f"%(f,os.path.getsize(os.path.join(FIG,f)),im.std(),im.mean()))
# tables.txt
T=[]
def t(s=""): T.append(str(s))
t("# muse_gaiadr41026var tables (Gaia DR4 vari cone toward Roman program 1026)")
t("Cone centre (282.25,+38.33334) r=0.80 deg; epoch 2026.811; RULES frozen 2026-12-14T09:30Z.")
t("")
t("## TAP status per table (COUNT-checked; truncated => denominator is a lower bound)")
for k in sorted(counts.keys()):
    if isinstance(counts[k],dict) and ("cone_fetched" in counts[k]): t("%s: %s"%(k,counts[k]))
t("")
t("## vari_summary in_vari flags in cone (counts only; membership denominators are the specific tables)")
for k in sorted(counts.keys()):
    if k.startswith("summary_flag_"): t("%s = %s"%(k,counts[k]))
t("")
t("## Controls and planted test")
t(json.dumps(counts["controls"],indent=1))
t("headline_controls_ok (real N1-N3 > both shifts) = %s"%counts["headline_controls_ok"])
t("")
t("## Step-zero / match logs")
for fn in ["00_stepzero.log.txt","03_match.log.txt","04_rank_simbad.log.txt"]:
    f=os.path.join(W,fn)
    if os.path.exists(f): t("### "+fn); t(open(f).read())
t("")
t("## Ranked pre-SIMBAD / SIMBAD-dispositioned candidates (all rows)")
if len(ranked):
    cols=[c for c in ["rank","tier","source_id","classifier","classifier_prob","period_d","period_src","phot_g_mean_mag","bp_rp","ra_prop","dec_prop","cand_subcase","sep_any_as","dist_nearest_snr5_as","roman_mag_f146","roman_snr","roman_sharpness","gate_N4","simbad_main_id","ned_verdict","final_verdict"] if c in ranked.columns]
    t(ranked[cols].to_string(index=False))
else:
    t("(no ranked candidates file)")
t("")
t("## G strata for hull specific-table sources (matched fraction)")
h=figd.copy(); h["matched"]=h.real_sep<=0.3
for lo,hi in [(0,18),(18,19),(19,20),(20,99)]:
    s=h[(h.phot_g_mean_mag>=lo)&(h.phot_g_mean_mag<hi)]
    t("G [%g,%g): hull n=%d matched<0.3as=%d (%.3f)"%(lo,hi,len(s),int(s.matched.sum()),(s.matched.mean() if len(s) else float("nan"))))
t("")
t("## Classifier counts among hull sources")
if "classifier" in h.columns:
    t(h.classifier.value_counts(dropna=False).to_string())
t("")
t("## Query logs")
for fn in ["raw/query_log.txt","raw/simbad_query_log.txt"]:
    f=os.path.join(W,fn)
    if os.path.exists(f): t("### "+fn); t(open(f).read())
open(os.path.join(RES,"tables.txt"),"w").write(chr(10).join(T)+chr(10))
p("tables.txt bytes=%d lines=%d"%(os.path.getsize(os.path.join(RES,"tables.txt")),len(T)))
# query_caches.txt: every ADQL issued
Q=[]
for f in sorted(glob.glob(os.path.join(RAW,"*.adql.txt"))):
    Q.append("### "+os.path.basename(f)); Q.append(open(f).read().strip())
open(os.path.join(RES,"query_caches.txt"),"w").write(chr(10).join(Q)+chr(10))
p("query_caches.txt bytes=%d adql files=%d"%(os.path.getsize(os.path.join(RES,"query_caches.txt")),len(Q)//2))
open(os.path.join(W,"05_fig_tables.log.txt"),"w").write(chr(10).join(L)+chr(10))
p("DONE05")
