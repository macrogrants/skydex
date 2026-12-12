import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, json, math
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT="work/muse_kbocolors"
L=pd.read_csv(OUT+"/locus_per_visit.csv"); C=pd.read_csv(OUT+"/colours_per_visit.csv"); P=pd.read_csv(OUT+"/colours_per_object.csv")
F=pd.read_csv(OUT+"/per_filter_means.csv"); SAN=pd.read_csv(OUT+"/locus_sanity.csv"); M=pd.read_csv(OUT+"/measurements.csv")
def wmean(x,e):
    x=np.asarray(x,float); e=np.asarray(e,float); ok=np.isfinite(x)&np.isfinite(e)&(e>0); x=x[ok]; e=e[ok]
    if len(x)==0: return (np.nan,np.nan,0)
    w=1/e**2; return (float(np.sum(w*x)/np.sum(w)),float(math.sqrt(1/np.sum(w))),int(len(x)))
def spearman(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float); ok=np.isfinite(a)&np.isfinite(b); a=a[ok]; b=b[ok]
    if len(a)<5: return np.nan
    ra=pd.Series(a).rank().values; rb=pd.Series(b).rank().values; return float(np.corrcoef(ra,rb)[0,1])
S={}
for tier in ("A","B"):
    for kind in ("headline","adjacent"):
        g=L[(L.tier==tier)&(L.pairkind==kind)]
        if len(g):
            S[tier+"_"+kind]=dict(n_visit_pairs=int(len(g)),median_z=float(g.z_aper04.median()),max_abs_z=float(g.z_aper04.abs().max()),frac_absz_gt2=float(np.mean(g.z_aper04.abs()>2)),frac_absz_gt3=float(np.mean(g.z_aper04.abs()>3)),n_outlier_frozen=int(((g.z_aper04.abs()>=3.5)&(g.mover_aper04_err<=0.30)&(g.locus_n>=30)).sum()),
                mover_colour_wmean=wmean(g.mover_aper04_colour,g.mover_aper04_err)[0],mover_colour_wmean_err=wmean(g.mover_aper04_colour,g.mover_aper04_err)[1])
# inter-visit headline discrepancies
disc=[]
for obj,g in L[(L.pairkind=="headline")].groupby("object"):
    if len(g)==2:
        a,b=g.iloc[0],g.iloc[1]; d=float(a.mover_aper04_colour-b.mover_aper04_colour); sd=float(math.sqrt(a.mover_aper04_err**2+b.mover_aper04_err**2))
        disc.append(dict(object=obj,tier=a.tier,visit_a=a.visit,visit_b=b.visit,colour_a=float(a.mover_aper04_colour),colour_b=float(b.mover_aper04_colour),diff=d,diff_err=sd,diff_sigma=d/sd if sd>0 else np.nan))
D=pd.DataFrame(disc); D.to_csv(OUT+"/intervisit_headline.csv",index=False)
# bias diagnostics paired differences (visit-pairs with both colours)
B=[]
for _,r in L.iterrows():
    if np.isfinite(r.mover_psf_colour) and np.isfinite(r.mover_aper04_colour): B.append(dict(tier=r.tier,object=r.object,visit=r.visit,pair="%s-%s"%(r.filt_a,r.filt_b),kind="psf_minus_aper04",delta=float(r.mover_psf_colour-r.mover_aper04_colour),rate=float(r.rate_arcsec_h)))
    if np.isfinite(r.mover_aper08_colour) and np.isfinite(r.mover_aper04_colour): B.append(dict(tier=r.tier,object=r.object,visit=r.visit,pair="%s-%s"%(r.filt_a,r.filt_b),kind="aper08_minus_aper04",delta=float(r.mover_aper08_colour-r.mover_aper04_colour),rate=float(r.rate_arcsec_h)))
BI=pd.DataFrame(B); BI.to_csv(OUT+"/bias_diffs.csv",index=False)
bias={}
for kind,g in BI.groupby("kind"):
    for tier in ("A","B"):
        gg=g[g.tier==tier]
        if len(gg): bias[kind+"_"+tier]=dict(n=int(len(gg)),median_diff=float(gg["delta"].median()),mad_sig=float(1.4826*np.median(np.abs(gg["delta"]-gg["delta"].median()))),mean_diff=float(gg["delta"].mean()),spearman_rate=float(spearman(gg.rate,gg["delta"])))
# class grouped headline (Tier A, per-visit colours; weighted mean + n objects/visits)
cg=[]
for lab,g in L[(L.tier=="A")&(L.pairkind=="headline")].groupby("class_label"):
    mu,err,n=wmean(g.mover_aper04_colour,g.mover_aper04_err)
    cg.append(dict(class_label=lab,n_objects=int(g.object.nunique()),n_visits=int(len(g)),colour_wmean=mu,colour_err=err,objects=";".join(sorted(g.object.unique()))))
CG=pd.DataFrame(cg); CG.to_csv(OUT+"/class_summary.csv",index=False)
# missing headline primary
miss=[]
for (obj,visit),g in F[F.filt.isin(["f062","f158"])].groupby(["object","visit"]):
    have=set(g.filt)
    if have=={"f062","f158"}:
        sn={r.filt:r.aper04_sn for r in g.itertuples()}
        if min(sn.values())<3: miss.append(dict(object=obj,visit=visit,reason="aper04 mean S/N<3 in f062 (%.2f) or f158 (%.2f)"%(sn.get("f062",np.nan),sn.get("f158",np.nan))))
MISS=pd.DataFrame(miss); MISS.to_csv(OUT+"/missing_headline.csv",index=False)
summ=dict(stats=S,bias=bias,sanity_median_frac_absz_gt3=float(SAN.frac_absz_gt3.median()) if len(SAN) else None,
 sanity_median_frac_absz_gt5=float(SAN.frac_absz_gt5.median()) if len(SAN) else None,
 n_locus_rows=int(len(L)),n_star_rows=json.load(open(OUT+"/stars_meta.json")).get("n_star_rows"),
 f213_per_filter_rows=int((F.filt=="f213").sum()))
json.dump(summ,open(OUT+"/summary.json","w"),indent=1,default=str)
# figures
os.makedirs(OUT+"/figures",exist_ok=True)
g=L[(L.tier=="A")&(L.pairkind=="headline")].sort_values(["object","visit"])
fig,ax=plt.subplots(figsize=(7.2,4.6))
y=np.arange(len(g))[::-1]
ax.errorbar(g.mover_aper04_colour.values,y,xerr=g.mover_aper04_err.values,fmt="o",ms=4,color="k",ecolor="k",label="mover aper04 colour")
for yi,(_,r) in zip(y,g.iterrows()):
    ax.plot([r.locus_median-r.locus_mad_sig,r.locus_median+r.locus_mad_sig],[yi,yi],color="tab:blue",lw=3,alpha=0.55)
ax.plot([],[],color="tab:blue",lw=3,alpha=0.55,label="same-exposure star locus median +/- robust sigma")
ax.set_yticks(y); ax.set_yticklabels([("%s %s"%(r.object,r.visit.split("#")[-1])) for r in g.itertuples()],fontsize=7)
ax.set_xlabel("F062-F158 colour (mag, aper04)"); ax.set_title("Published movers (Tier A) vs same-exposure stars: F062-F158",fontsize=10); ax.legend(fontsize=8); ax.grid(axis="x",alpha=0.3)
fig.tight_layout(); fig.savefig(OUT+"/figures/forest_headline.png",dpi=160); plt.close(fig)
fig,ax=plt.subplots(figsize=(7.2,4.2))
for tier,marker in (("A","o"),("B","x")):
    gg=BI[(BI.kind=="psf_minus_aper04")&(BI.tier==tier)]
    ax.scatter(gg.rate,gg["delta"],marker=marker,label="Tier "+tier,s=28)
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("source-table rate (arcsec/h)"); ax.set_ylabel("psf colour minus aper04 colour (mag)")
ax.set_title("PSF-vs-aperture colour bias diagnostic (trailing check)",fontsize=10); ax.legend(fontsize=8); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(OUT+"/figures/bias_psf_vs_aper04.png",dpi=160); plt.close(fig)
for f in ("forest_headline.png","bias_psf_vs_aper04.png"):
    a=np.asarray(plt.imread(OUT+"/figures/"+f),dtype=float); print(f,"bytes",os.path.getsize(OUT+"/figures/"+f),"std",float(a.std()))
    assert a.std()>0 and os.path.getsize(OUT+"/figures/"+f)>5000, "figure looks empty: "+f
print(json.dumps(summ,indent=1,default=str)[:6000])
