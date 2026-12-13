import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, glob, json
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"work/muse_m13apclass"); RES=os.path.join(OUT,"results"); FIG=os.path.join(OUT,"figs"); RAW=os.path.join(OUT,"raw")
os.makedirs(FIG,exist_ok=True)
CRA,CDEC=250.4218,36.4599; COSD=np.cos(np.radians(CDEC))
M=pd.read_csv(os.path.join(RES,"dsc_master.csv"),dtype={"source_id":str})
try: HL=pd.read_csv(os.path.join(RES,"headline.csv"),dtype={"source_id":str})
except Exception: HL=pd.DataFrame()
try: POOL=pd.read_csv(os.path.join(RES,"headline_pool_pre.csv"),dtype={"source_id":str})
except Exception: POOL=pd.DataFrame()
# Fig1 sky map (arcmin offsets)
def off(ra,dec): return (np.asarray(ra,float)-CRA)*COSD*60.0,(np.asarray(dec,float)-CDEC)*60.0
fig,ax=plt.subplots(figsize=(7.5,6))
for lab,mask,col,ms,al in [("AP_Q90",M.AP_Q90,"#cc3311",5,0.7),("AP_G90",M.AP_G90,"#2266aa",5,0.7),("pool_pre (Q/G gates)",M.pool_pre,"#111111",14,0.9)]:
    s=M[mask]; x,y=off(s.ra,s.dec); ax.scatter(x,y,s=ms,alpha=al,color=col,label=f"{lab} (n={int(mask.sum())})")
if len(HL):
    x,y=off(HL.ra_prop,HL.dec_prop); ax.scatter(x,y,s=70,marker="*",color="#cc9911",edgecolors="k",label=f"HEADLINE unknown ({len(HL)})",zorder=5)
for r in [2,5,15,30,45]:
    th=np.linspace(0,2*np.pi,200); ax.plot(r*np.cos(th),r*np.sin(th),":",color="0.6",lw=0.8)
ax.set_xlabel("offset from M13 centre (arcmin, E)"); ax.set_ylabel("offset (arcmin, N)")
ax.set_title("Gaia DR4 DSC tiers in the M13 cone (r<=45 arcmin shown)\nAP_Q90/AP_G90 in cone; black = frozen headline-family pool before SIMBAD/Skydex")
ax.legend(fontsize=8,markerscale=1.2); ax.set_aspect("equal"); fig.tight_layout(); fig.savefig(os.path.join(FIG,"sky_dsc.png"),dpi=130); plt.close(fig)
# Fig2 PM plane
fig,ax=plt.subplots(figsize=(7,5))
sub=M[np.isfinite(M.pmra)]
rng=np.random.default_rng(7)
if len(sub)>12000: sub=sub.sample(12000,random_state=7)
cols={"PM-MEMBER":"#2266aa","PM-XGAL":"#cc3311","PM-AMBIG":"#cc9911","PM-MISSING":"#bbbbbb"}
for t in ["PM-MISSING","PM-MEMBER","PM-AMBIG","PM-XGAL"]:
    s=sub[sub.pm_tier==t]; full=int((M.pm_tier==t).sum())
    if len(s): ax.scatter(s.pmra,s.pmdec,s=4,alpha=0.5,color=cols[t],label=f"{t} (cone n={full})")
# DSC-tier rows overplotted
for lab,mask,col in [("AP_Q90 or DQ90",M.AP_Q90|M.DQ90,"#000000"),("AP_G90 or GAL90",M.AP_G90|M.GAL90,"#228844")]:
    s=M[mask&np.isfinite(M.pmra)]
    if len(s): ax.scatter(s.pmra,s.pmdec,s=9,marker="x",color=col,alpha=0.85,label=f"{lab} (n={len(s)})")
ax.plot(-3.142,-2.564,"k+",ms=15,mew=2); ax.plot(0,0,"k*",ms=10)
ax.set_xlim(-15,10); ax.set_ylim(-15,10)
ax.set_xlabel("DR4 pmra (mas/yr)"); ax.set_ylabel("DR4 pmdec (mas/yr)")
ax.set_title("Proper motions: DSC rows vs M13 bulk (+) and zero (*)\nPM-XGAL = zero-consistent, bulk-inconsistent",fontsize=9)
ax.legend(fontsize=7); fig.tight_layout(); fig.savefig(os.path.join(FIG,"pm_plane_dsc.png"),dpi=95); plt.close(fig)
# Fig3 radial strata
try: A=pd.read_csv(os.path.join(RES,"strata.csv"))
except Exception: A=pd.DataFrame()
if len(A):
    lab=[f"{int(a)}-{int(b)}" for a,b in zip(A.rlo,A.rhi)]
    fig,axs=plt.subplots(1,2,figsize=(10,4.2))
    x=np.arange(len(A)); w=0.38
    axs[0].bar(x-w/2,A.AP_Q90,width=w,color="#cc3311",label="AP_Q90")
    axs[0].bar(x+w/2,A.AP_G90,width=w,color="#2266aa",label="AP_G90")
    axs[0].bar(x,A.DQ90,width=w*0.6,color="0.3",label="DQ90")
    axs[0].set_yscale("log"); axs[0].set_xticks(x); axs[0].set_xticklabels(lab,fontsize=8)
    axs[0].set_ylabel("count (log)"); axs[0].set_xlabel("radius (arcmin)"); axs[0].set_title("DSC tier counts vs radius (core crowding)"); axs[0].legend(fontsize=8)
    axs[1].bar(x,A.pool_pre,color="#cc9911")
    axs[1].set_yscale("log"); axs[1].set_xticks(x); axs[1].set_xticklabels(lab,fontsize=8)
    axs[1].set_ylabel("count (log)"); axs[1].set_xlabel("radius (arcmin)"); axs[1].set_title(f"Headline-family pool_pre vs radius (total {int(A.pool_pre.sum())})")
    fig.tight_layout(); fig.savefig(os.path.join(FIG,"strata.png"),dpi=130); plt.close(fig)
for f in ["sky_dsc.png","pm_plane_dsc.png","strata.png"]:
    p=os.path.join(FIG,f); print(f, os.path.getsize(p) if os.path.exists(p) else "MISSING",flush=True)
# tables bundle
out=[]
def sec(name,path):
    out.append(f"\n### {name}\n")
    try: out.append(open(path).read())
    except Exception as e: out.append(f"(missing {path}: {e})\n")
sec("stepzero.txt",os.path.join(RES,"stepzero.txt"))
sec("match_summary.txt",os.path.join(RES,"match_summary.txt"))
sec("strata.csv",os.path.join(RES,"strata.csv"))
sec("shifted.csv",os.path.join(RES,"shifted.csv"))
sec("dispose_summary.txt",os.path.join(RES,"dispose_summary.txt"))
if os.path.exists(os.path.join(RES,"headline.csv")):
    H=pd.read_csv(os.path.join(RES,"headline.csv"),dtype={"source_id":str})
    keep=["pool_rank","family","source_id","ra_prop","dec_prop","r_arcmin","phot_g_mean_mag","bp_rp","q_probQ","gc_probG","ap_probQ","ap_probG","ap_probS","pm_tier","D_BULK","D_ZERO","parallax","poe","FG","ASTRO_BAD","roman_sep","roman_sid","roman_det","roman_mag","roman_nn","roman_sat_frac","roman_both_dates","roman_c_f062_f146","roman_c_f146_f158","roman_c_f158_f213","known_sep","known_name","simbadfield_sep","simbadfield_name","simbad_fresh","skydex_hit5"]
    keep=[c for c in keep if c in H.columns]
    out.append("\n### headline.csv (UNKNOWN-OBJECTS table rows passing all frozen gates incl fresh SIMBAD + Skydex)\n"+(H[keep].to_csv(index=False) if len(H) else "(empty: 0 headline rows)\n"))
if os.path.exists(os.path.join(RES,"finalists30.csv")):
    F30=pd.read_csv(os.path.join(RES,"finalists30.csv"),dtype={"source_id":str})
    keep=["fin_rank","pool_rank","family","source_id","ra_prop","dec_prop","r_arcmin","phot_g_mean_mag","fam_prob","pm_tier","roman_sep","roman_mag","roman_nn","known_sep","known_name","simbadfield_sep","simbadfield_name","simbad_fresh","skydex_hit5","headline_pass"]
    keep=[c for c in keep if c in F30.columns]
    out.append("\n### finalists30.csv (ranked pool top30 with fresh SIMBAD + Skydex disposition)\n"+F30[keep].to_csv(index=False))
sec("pixel_headline.csv",os.path.join(RES,"pixel_headline.csv"))
sec("skydex_matches.csv",os.path.join(RES,"skydex_matches.csv"))
sec("simbad_fresh.csv",os.path.join(RES,"simbad_fresh.csv"))
sec("tap_log.txt (ESA TAP inventory/canary/cone log)",os.path.join(RAW,"tap_log.txt"))
sec("simbad_query_log (canary/finalist cone names logged in dispose_summary)",os.path.join(RES,"dispose_summary.txt"))
open(os.path.join(RES,"tables.txt"),"w").write("\n".join(out))
# query caches manifest
qc=[]
for f in sorted(glob.glob(os.path.join(RAW,"*"))):
    qc.append(f"{os.path.basename(f)} {os.path.getsize(f)} bytes")
open(os.path.join(RES,"query_caches.txt"),"w").write("Cached query texts/logs in work/muse_m13apclass/raw (rebuilt by 01_tap.py; SIMBAD by 03_dispose.py):\n"+"\n".join(qc)+"\n")
print("FIGS_TABLES DONE tables bytes",os.path.getsize(os.path.join(RES,"tables.txt")),"caches bytes",os.path.getsize(os.path.join(RES,"query_caches.txt")))
