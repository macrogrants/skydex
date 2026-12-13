import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Figures + concatenated tables.txt from frozen outputs (03/04). No new matching.
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4varlmc"); RES=os.path.join(W,"results"); FIG=os.path.join(W,"fig"); os.makedirs(FIG,exist_ok=True)
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def ist(s): return s.astype(str).str.lower().isin(["true","1","1.0","t"])
master=pd.read_csv(os.path.join(RES,"dr4_master.csv"))
rec=pd.read_csv(os.path.join(RES,"recovery_summary.csv")); cep_tier=pd.read_csv(os.path.join(RES,"cep_tier_split.csv")).iloc[0]
cen=open(os.path.join(RES,"footprint_centre.txt")).read().split(); ra0,dec0=float(cen[0]),float(cen[1]); cos0=np.cos(np.radians(dec0))
hull=np.load(os.path.join(RES,"footprint_hull_proj.npy"))
# Fig1 footprint map
fig,ax=plt.subplots(figsize=(6.2,4.4))
df=pd.read_parquet(os.path.join(ROOT,"work/muse_lmcrgb/matched_all.parquet"),columns=["ra","dec","common","n1","n2"])
valid=df[df.common&(df.n1>=150)&(df.n2>=450)].iloc[::60]
ax.scatter((valid.ra.values-ra0)*cos0,valid.dec.values-dec0,s=0.4,c="0.82",label="Roman common-valid (decimated)")
hx=np.r_[hull[:,0],hull[0,0]]; hy=np.r_[hull[:,1],hull[0,1]]; ax.plot(hx,hy,"k-",lw=0.8,label="footprint hull")
h=master[ist(master.in_hull)&ist(master.pmok)]
for col,lab,colr,mk in [("in_rrlyrae","DR4 RRlyrae","red","o"),("in_cepheid","DR4 Cepheid","darkorange","s")]:
    s2=h[ist(h[col])]; mt=ist(s2.sep_any_as.where(s2.sep_any_as<=0.3,False)) if False else (pd.to_numeric(s2.sep_any_as,errors="coerce")<=0.3)
    ax.scatter((s2.ra_prop.values-ra0)*cos0,s2.dec_prop.values-dec0,s=15,c=colr,marker=mk,alpha=0.75,label=lab+" matched")
    ax.scatter((s2.ra_prop.values[~mt.values]-ra0)*cos0,s2.dec_prop.values[~mt.values]-dec0,s=28,facecolors="none",edgecolors=colr,label=lab+" unmatched")
ax.set_xlabel("RA offset from centre (deg, cos dec scaled)"); ax.set_ylabel("Dec offset (deg)")
ax.set_title("Roman 1018/1006 footprint and DR4 RR Lyrae / Cepheids in hull")
ax.legend(fontsize=7,markerscale=2); fig.tight_layout(); fig.savefig(os.path.join(FIG,"footprint_map.png"),dpi=85); plt.close(fig)
# Fig2 recovery denominators
fig,axes=plt.subplots(1,2,figsize=(7.2,4.4))
rr=rec[rec.label.str.startswith("RR")].iloc[0]
ax=axes[0]
vals=[rr.n_table_cone,rr.n_footprint_pmok,rr.n_matched03,rr.n_inbox]
labs=["cone\ntable","in hull\n+PM","matched\n0.3as","in HB\nbox"]
ax.bar(range(len(vals)),vals,color=["0.7","0.55","0.4","red"]); ax.set_xticks(range(len(vals))); ax.set_xticklabels(labs,fontsize=8)
for i,v in enumerate(vals): ax.text(i,v,str(int(v)),ha="center",va="bottom",fontsize=9)
ax.set_title("DR4 RR Lyrae funnel"); ax.set_ylabel("sources")
cep=rec[rec.label.str.startswith("CEP")].iloc[0]
ax=axes[1]
cats=["cone","in hull+PM","matched","in strip:\nTierP","in strip:\nTierS only","in strip:\nnot parentS"]
cvals=[cep.n_table_cone,cep.n_footprint_pmok,cep.n_matched03,int(cep_tier.n_strip_parentP),int(cep_tier.n_strip_parentS_notP),int(cep_tier.n_strip_not_parentS)]
ax.bar(range(len(cvals)),cvals,color=["0.7","0.55","0.4","green","orange","purple"])
ax.set_xticks(range(len(cvals))); ax.set_xticklabels(cats,fontsize=7.5,rotation=18,ha="right")
for i,v in enumerate(cvals): ax.text(i,v,str(int(v)),ha="center",va="bottom",fontsize=9)
ax.set_title("DR4 Cepheids funnel (saturation tiers)")
fig.suptitle("Recovery denominators: RR Lyrae in HB box; Cepheids in strip by tier",fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"recovery_funnel.png"),dpi=110); plt.close(fig)
# Fig3 CMD planes
fig,axes=plt.subplots(1,2,figsize=(7.4,4.6),sharex=False)
s=h[ist(h.in_rrlyrae)&(pd.to_numeric(h.sep_any_as,errors="coerce")<=0.3)]
ax=axes[0]
ax.scatter(s.roman_c062_158,s.roman_mean1018,s=16,c="0.75",label="matched RR")
sin=s[ist(s.roman_hb)]
ax.scatter(sin.roman_c062_158,sin.roman_mean1018,s=26,c="red",label="in HB box")
ax.add_patch(plt.Rectangle((-0.90,19.0),1.20,1.6,fill=False,ec="red",lw=1.2))
ax.set_xlim(-1.6,1.2); ax.set_ylim(21.2,18.4); ax.set_xlabel("F062-F158 (1006)"); ax.set_ylabel("1018 mean F146 mag"); ax.set_title("RR Lyrae counterparts vs HB box"); ax.legend(fontsize=7)
s2=h[ist(h.in_cepheid)&(pd.to_numeric(h.sep_any_as,errors="coerce")<=0.3)]
ax=axes[1]
ax.scatter(s2.roman_c106_158,s2.roman_m_f158,s=18,c="0.75",label="matched CEP")
sp=s2[ist(s2.roman_strip)&ist(s2.roman_parentP)]; ss=s2[ist(s2.roman_strip)&~ist(s2.roman_parentP)]
ax.scatter(sp.roman_c106_158,sp.roman_m_f158,s=30,c="green",label="strip + TierP")
ax.scatter(ss.roman_c106_158,ss.roman_m_f158,s=30,c="orange",label="strip, TierS/notP")
ax.add_patch(plt.Rectangle((-0.45,13.0),0.55,11.0,fill=False,ec="red",lw=1.2))
ax.set_xlim(-1.2,1.2); ax.set_ylim(24,13); ax.set_xlabel("F106-F158 (1006)"); ax.set_ylabel("F158 mag"); ax.set_title("Cepheid counterparts vs strip box"); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"cmd_planes.png"),dpi=110); plt.close(fig)
for f in sorted(os.listdir(FIG)):
    from PIL import Image
    im=np.asarray(Image.open(os.path.join(FIG,f)).convert("L"),dtype=float)
    p("FIG %s size=%d std=%.1f nonwhite_frac=%.3f"%(f,os.path.getsize(os.path.join(FIG,f)),im.std(),float(np.mean(im<245))))
# tables.txt
out=[]
def sec(name,path=None,txt=None,maxrows=300):
    out.append("### "+name)
    if txt is not None: out.append(txt)
    elif path and os.path.exists(path):
        t=open(path).read().strip().splitlines()
        if len(t)>maxrows: t=t[:maxrows]+["... (%d more lines; rebuild with scripts)"%(len(t)-maxrows)]
        out.append(chr(10).join(t))
    out.append("")
inv=open(os.path.join(W,"raw","tap_schema_tables_gaiadr4.csv")).read().strip().splitlines()
sec("tap_schema_inventory_summary",txt="gaiadr4 tables total=%d; vari tables present (01_tap_inventory, cached raw/tap_schema_tables_gaiadr4.csv):\n%s"%((len(inv)-1),chr(10).join(x for x in inv if "vari" in x)))
sec("counts_by_table",os.path.join(RES,"counts_by_table.csv"))
sec("summary_flag_counts (vari_summary in_vari_* flags, cone+hull)",os.path.join(RES,"summary_flag_counts.csv"))
sec("recovery_summary",os.path.join(RES,"recovery_summary.csv"))
sec("cep_tier_split",os.path.join(RES,"cep_tier_split.csv"))
sec("recovery_strata",os.path.join(RES,"recovery_strata.csv"))
sec("classifier_counts_hull_pmok",os.path.join(RES,"classifier_counts_hull.csv"))
sec("controls_shifted",os.path.join(RES,"controls.csv"))
try:
    u=pd.read_csv(os.path.join(RES,"unknown_objects_ranked.csv"))
    sec("unknown_tier_counts",txt=u.tier.value_counts().sort_index().to_string()+"\nN4 pass=%d final N1-N5 candidates=%d (see final_candidates_53)"%(int(u.gate_N4.str.startswith("pass").sum()),int(u.final_verdict.str.startswith("CANDIDATE").sum())))
    fc=u[u.final_verdict.str.startswith("CANDIDATE")]
    cols=["rank","tier","source_id","dr4_tables","classifier","classifier_prob","period_d","phot_g_mean_mag","ra_prop","dec_prop","cand_subcase","roman_m_f158","roman_parentP","dist_nearest_valid_as","gate_N5"]
    sec("final_candidates_passing_N1_N5 (catalogue-level, unconfirmed; not pixel-checked)",txt=fc[[c for c in cols if c in fc]].to_csv(index=False))
    sec("unknowns_rank1_30",txt=u.head(30)[[c for c in cols if c in u]].to_csv(index=False))
except Exception as e:
    sec("unknowns_error",txt=repr(e))
sec("simbad_disposition_top60",os.path.join(RES,"simbad_disposition.csv"))
sec("stepzero_log",os.path.join(W,"00_stepzero.log.txt"))
sec("query_log_gaia_tap",os.path.join(W,"raw","query_log.txt"))
sec("query_log_simbad",os.path.join(W,"raw","simbad_query_log.txt"))
# cache manifest
man=[]
rawdir=os.path.join(W,"raw")
for f in sorted(os.listdir(rawdir)):
    fp=os.path.join(rawdir,f)
    if f.endswith(".csv"):
        try: man.append("%s rows=%d bytes=%d"%(f,max(0,sum(1 for _ in open(fp))-1),os.path.getsize(fp)))
        except Exception: man.append(f)
    elif f.endswith(".adql.txt"): man.append(f+" (ADQL, in query_caches manifest)")
sec("query_cache_manifest (full CSV caches live in work raw/; ADQL+logs bundled in query_caches.txt; scripts rebuild CSVs)",txt=chr(10).join(man))
open(os.path.join(RES,"tables.txt"),"w").write(chr(10).join(out)+chr(10))
# query_caches.txt bundle (ADQL + logs, small)
qc=[]
for f in sorted(os.listdir(rawdir)):
    if f.endswith(".adql.txt") or f in ("query_log.txt","simbad_query_log.txt"):
        qc.append("### "+f); qc.append(open(os.path.join(rawdir,f)).read())
open(os.path.join(RES,"query_caches.txt"),"w").write(chr(10).join(qc)+chr(10))
p("tables.txt bytes=%d query_caches bytes=%d"%(os.path.getsize(os.path.join(RES,"tables.txt")),os.path.getsize(os.path.join(RES,"query_caches.txt"))))
open(os.path.join(W,"05_fig_tables.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE05")
