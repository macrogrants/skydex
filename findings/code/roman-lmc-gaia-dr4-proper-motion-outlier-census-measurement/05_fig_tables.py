import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Figures + tables.txt / query_caches.txt bundles. Reads results only.
import glob
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4lmcpm"); RES=os.path.join(W,"results"); FIG=os.path.join(W,"fig")
os.makedirs(FIG,exist_ok=True)
summ=pd.read_csv(os.path.join(RES,"bulk_summary.csv"))
bulk=summ[summ.section=="bulk"].iloc[0]
cra,cdec=float(bulk.bulk_ra),float(bulk.bulk_dec)
main=pd.read_parquet(os.path.join(RES,"scored_main.parquet"))
ctrlf=os.path.join(RES,"scored_control.parquet")
ctrl=pd.read_parquet(ctrlf) if os.path.exists(ctrlf) else None
F=pd.read_csv(os.path.join(RES,"finalists_final.csv"))
scored=main[main.scored.values.astype(bool)] if "scored" in main else main
sub=scored.iloc[::max(1,len(scored)//8000)]
# FIG1 PM plane
fig,ax=plt.subplots(figsize=(5.6,4.0))
ax.scatter(sub.pmra.values-cra,sub.pmdec.values-cdec,s=2,c="0.75",alpha=0.5,label="in-hull scored (subsample)")
colmap={"runaway candidate":"red","runaway candidate (SIMBAD pending)":"orange","foreground-supported":"blue","control-consistent":"0.35"}
for v,c in colmap.items():
    g=F[F.verdict==v]
    if len(g): ax.scatter(g.dra.values,g.ddec.values,s=22,c=c,label="%s (n=%d)"%(v,len(g)),edgecolors="k",linewidths=0.3)
ax.axhline(0,color="k",lw=0.8); ax.axvline(0,color="k",lw=0.8)
ax.set_xlabel("pmra - bulk_ra (mas/yr)"); ax.set_ylabel("pmdec - bulk_dec (mas/yr)")
ax.set_title("LMC footprint DR4 PM plane, bulk=(%.3f,%.3f)"%(cra,cdec))
lim=np.nanpercentile(np.abs(np.r_[sub.pmra.values-cra,sub.pmdec.values-cdec]),99.5)
ax.set_xlim(-max(lim,2),max(lim,2)); ax.set_ylim(-max(lim,2),max(lim,2)); ax.legend(fontsize=7,loc="best")
fig.tight_layout(); fig.savefig(os.path.join(FIG,"pm_plane.png"),dpi=75); plt.close(fig)
# FIG2 D distributions real vs control
fig,axes=plt.subplots(1,2,figsize=(7.6,3.2))
for ax,col,lab in [(axes[0],"D","log10 D (sigma vs LMC bulk; dashed = frozen D=6)"),(axes[1],"offset","log10 offset (mas/yr; dashed = frozen 1.0)")]:
    r=np.log10(np.maximum(scored[col].values,1e-3))
    ax.hist(r,bins=45,color="0.6",label="real in-hull scored n=%d"%len(r))
    if ctrl is not None and "D" in ctrl:
        cvals=ctrl[col].values if col in ctrl else None
        if cvals is not None:
            c2=c2v=cvals[np.isfinite(cvals)&(ctrl.pmra_error.values>0)] if "pmra_error" in ctrl else cvals
            scale=len(r)/max(len(c2),1)
            ax.hist(np.log10(np.maximum(c2,1e-3)),bins=45,color="red",alpha=0.45,weights=np.full(len(c2),scale),label="control cone (scaled x%.2f)"%scale)
            # scale visually by reweighting not available in hist quickly: note in legend only
    ax.set_xlabel(lab); ax.set_ylabel("count (control scaled to real n)")
    ax.legend(fontsize=7)
axes[0].set_title("Significance D"); axes[1].set_title("PM offset from bulk")
for ax in axes: ax.axvline(np.log10(6) if ax is axes[0] else np.log10(1.0),color="k",ls="--",lw=1,label="frozen gate")
fig.tight_layout(); fig.savefig(os.path.join(FIG,"d_offset_distributions.png"),dpi=75); plt.close(fig)
# FIG3 footprint map
cen=open(os.path.join(RES,"footprint_centre.txt")).read().split(); ra0,dec0=float(cen[0]),float(cen[1]); cos0=np.cos(np.radians(dec0))
hull=np.load(os.path.join(RES,"footprint_hull_proj.npy"))
fig,ax=plt.subplots(figsize=(6.2,4.4))
ax.fill(hull[:,0],hull[:,1],color="0.92",ec="k",lw=0.8,label="1018 hull")
for v,c in colmap.items():
    g=F[F.verdict==v]
    if len(g): ax.scatter((g.ra_prop.values-ra0)*cos0,g.dec_prop.values-dec0,s=20,c=c,label="%s (n=%d)"%(v,len(g)),edgecolors="k",linewidths=0.3)
ax.set_xlabel("RA offset (deg, projected)"); ax.set_ylabel("Dec offset (deg)")
ax.set_title("Finalists in the 1018 footprint"); ax.legend(fontsize=7); ax.set_aspect("equal")
fig.tight_layout(); fig.savefig(os.path.join(FIG,"footprint_finalists.png"),dpi=75); plt.close(fig)
for f in ["pm_plane.png","d_offset_distributions.png","footprint_finalists.png"]:
    st=os.stat(os.path.join(FIG,f)); print(f,st.st_size)
# tables.txt bundle
out=[]
def sec(t): out.append("\n### "+t+"\n")
def addfile(path,label):
    sec(label)
    if os.path.exists(path):
        out.append(open(path).read())
    else: out.append("(missing: %s)"%label)
sec("bulk_summary.csv"); out.append(summ.to_string())
addfile(os.path.join(RES,"per_detector.csv"),"per_detector.csv")
sec("finalists (ALL runaway-candidate rows compact; top-60 foreground-supported and top-60 control-consistent by D in full; full 36026-row disposition table is results/finalists_final.csv in the work folder, rebuilt by 03/04)")
cols=["rank","verdict","source_id","ra_prop","dec_prop","D","offset","phot_g_mean_mag","ruwe","parallax","parallax_sn","roman_tier","roman_m_f158","ext_cat_prop","ext_sep_prop","gate_simbad"]
fullcols=cols+["verdict_reason","pmra","pmdec","pmra_error","pmdec_error","dra","ddec","parallax_error","parallax_tier","roman_c062_158","roman_sat1","roman_sat2","dist_nearest_valid_as","ext_cat_cat","ext_vtype_cat","ext_sep_cat","simbad_main_id"]
run=F[F.verdict.str.startswith("runaway")]
out.append("### ALL runaway-candidate verdict rows (n=%d, compact cols)\n"%len(run))
runc=run[[c for c in cols if c in run.columns]].copy()
for _c in runc.select_dtypes(include="number").columns: runc[_c]=runc[_c].round(5)
out.append(runc.to_csv(index=False))
for lab in ["foreground-supported","control-consistent"]:
    g=F[F.verdict==lab].head(60)
    out.append("### top-60 %s by D (n_total=%d, full cols)\n"%(lab,len(F[F.verdict==lab])))
    out.append(g[[c for c in fullcols if c in g.columns]].to_csv(index=False))
out.append("(00_stepzero.log.txt kept in work folder; aggregates are in the entry text and bulk_summary)")
open(os.path.join(RES,"tables.txt"),"w").write(chr(10).join(out))
# query_caches.txt: all ADQL + logs + manifest of raw csvs with row counts/sizes
q=[]
q.append("Gaia DR4 TAP and SIMBAD TAP ADQL strings issued (2026-12-13), plus dated logs.")
q.append("Full CSV responses are cached in the work raw folder and rebuilt by 01/02/04 scripts.")
for f in sorted(glob.glob(os.path.join(W,"raw","*.adql.txt"))):
    q.append("\n### raw/"+os.path.basename(f)+"\n"+open(f).read().strip())
for f in sorted(glob.glob(os.path.join(W,"raw","*_query_log.txt")))+[os.path.join(W,"raw","query_log.txt")]:
    if os.path.exists(f): q.append("\n### "+os.path.basename(f)+"\n"+open(f).read())
q.append("\n### raw CSV manifest (name bytes)")
for f in sorted(glob.glob(os.path.join(W,"raw","*.csv"))):
    q.append("%s %d"%(os.path.basename(f),os.path.getsize(f)))
open(os.path.join(RES,"query_caches.txt"),"w").write(chr(10).join(q))
print("tables.txt bytes",os.path.getsize(os.path.join(RES,"tables.txt")))
print("query_caches.txt bytes",os.path.getsize(os.path.join(RES,"query_caches.txt")))
print("DONE05")
