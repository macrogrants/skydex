"""Build muse_expdisk Skydex draft (census/limits), cutouts (webp <=150KB) and tables.txt.
Credit per task brief: discoverer @pmcao, Anna Cao, Alex Cao; found/measured those
names plus Muse Ember 1.1 AI agent.
usage: 06_make_entry.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ID="roman-commissioning-pure-disk-galaxy-census-limits"
OUT="skydex/muse_expdisk/%s"%ID; os.makedirs(OUT,exist_ok=True)
M=pd.read_csv("work/muse_expdisk/classifications_full.csv"); ok=M[M.status=="OK"].copy()
def wilson(k,n):
    if n==0: return (0.0,0.0)
    p=k/n; z=1.96; den=1+z*z/n; c=(p+z*z/(2*n))/den; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0,c-h),min(1,c+h)
def rate(g):
    k=int((g["class"]=="bulgeless_disk").sum()); lo,hi=wilson(k,len(g)); return k,len(g),lo,hi
ranked=ok[ok.kind=="ranked"]; ctl=ok[ok.kind=="control"]; rk,rn,rlo,rhi=rate(ranked); ck,cn,clo,chi=rate(ctl)
per={}
for prog in ["1049","1062","1084"]:
    per[prog]={}
    for kind in ["ranked","control"]:
        g=ok[(ok.prog.astype(str)==prog)&(ok.kind==kind)]; per[prog][kind]=g["class"].value_counts().to_dict()
parents={p:len(pd.read_parquet("work/muse_expdisk/parent_%s.parquet"%p)) for p in ["1049","1062","1084"]}
hl=ok[ok["class"]=="bulgeless_disk"].copy()
hl["pri"]=np.where(hl.kind=="ranked",0,1); show=hl.sort_values(["pri","m158"]).head(6)
HALF=90
def render(code,path):
    z=np.load("work/muse_expdisk/stamps/%s.npz"%code); secs=[k[2:] for k in z.files if k.startswith("s_") and k!="s_f158"]
    fig,axes=plt.subplots(1,2,figsize=(8,4))
    for ax,key in [(axes[0],"s_f158"),(axes[1],"s_"+secs[0] if secs else "s_f158")]:
        arr=z[key]; sg=1.4826*np.nanmedian(np.abs(arr-np.nanmedian(arr)))
        ax.imshow(arr,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=10*sg,interpolation="nearest")
        ax.add_patch(plt.Circle((HALF,HALF),0.4/0.055,fill=False,color="tab:red",lw=1.0)); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(key[2:].upper(),fontsize=11)
    fig.suptitle("%s"%code,fontsize=12); fig.tight_layout(); fig.savefig(path,dpi=110); plt.close(fig)
cutlabels=[]; os.makedirs("work/muse_expdisk/cutouts",exist_ok=True)
for r in show.itertuples():
    png="work/muse_expdisk/cutouts/%s.png"%r.code; render(r.code,png)
    im=Image.open(png).convert("RGB"); dst="%s/%s.webp"%(OUT,r.code.lower()); im.save(dst,"WEBP",quality=76)
    sz=os.path.getsize(dst); assert sz<=150000,(r.code,sz)
    cutlabels.append((r.code.lower()+".webp","%s (program %s, %s subset): pixel-classified bulgeless_disk; smooth extended disc with no compact central excess in F158 and the second filter; RA %.6f Dec %+.6f, F158 AB %.2f"%(r.code,r.prog,r.kind,r.ra,r.dec,r.m158)))
    print(r.code,"webp",sz)
def cnts(d): return ", ".join("%s %d"%(k,v) for k,v in sorted(d.items())) or "none"
inj=open("work/muse_expdisk/injections.txt").read().strip() if os.path.exists("work/muse_expdisk/injections.txt") else "not run"
frac=pd.read_csv("work/muse_expdisk/fractions.csv") if os.path.exists("work/muse_expdisk/fractions.csv") else pd.DataFrame()
def frac_line(prog,dim):
    sub=frac[(frac.prog.astype(str)==prog)&(frac.dim==dim)]
    return "; ".join("%s %.3f (n=%d)"%(b,f,n) for b,f,n in zip(sub.bin,sub.frac_lowconc,sub.n))
hl_lines=[]
for r in hl.itertuples():
    hl_lines.append("- **%s** (%s, %s subset; RA %.6f, Dec %+.6f): F158 AB %.2f, colour %s, semimajor %.2f arcsec, r50 %.2f arcsec, ellipticity %.2f, catalogue C01 %.3f, stamp Cpix16 %.3f, asymmetry %.2f, from %s F158 and %s second-filter visit coadds. %s"%(r.code,r.prog,r.kind,r.ra,r.dec,r.m158,("%.2f"%r.colour) if pd.notna(r.colour) else "not available",r.semimajor,r.r50,r.ellipticity,r.C01,r.Cpix16,r.A,r.nvis158,r.nvissec,r.comment if isinstance(r.comment,str) else ""))
short="Pure-disk (bulgeless) fraction in Roman deep fields: catalogue proxy vs magnitude/colour plus blind pixel census"
assert len(short)<=120
claim=("A frozen catalogue concentration-plus-size ranking of resolved extended F158 sources in Roman deep fields 1049, 1062 and 1084 "
 "(parents %d + %d + %d; AB 19.0-24.5, semimajor at least 0.20 arcsec), followed by blind pixel inspection of the top 12 ranked "
 "bulgeless-proxy sources per field (36) and 36 magnitude-and-size-matched concentrated controls in multi-visit L3 F158 and a second "
 "filter, finds %d/%d ranked sources pixel-classified bulgeless_disk against %d/%d in controls. The catalogue low-concentration-quartile "
 "fraction (25 percent of each parent by construction) varies with magnitude, colour and ellipticity as tabulated; it is a proxy fraction for "
 "resolved discs only, biased by inclination and by PSF smearing of small central excesses, and is not a true bulgeless fraction. "
 "Per-object verdicts for every highlighted bulgeless_disk system, with SIMBAD and Skydex checks, are tabulated."%(parents["1049"],parents["1062"],parents["1084"],rk,rn,ck,cn))
images="".join("  - src: findings/assets/%s/%s\n    label: %r\n"%(ID,f,l) for f,l in cutlabels)
def pts(kind):
    out=[]
    for p in ["1049","1062","1084"]:
        k,n,_,_=rate(ok[(ok.prog.astype(str)==p)&(ok.kind==kind)]); out.append("- [%s, %.3f, 0.0]"%(p,k/max(n,1)))
    return "\n      ".join(out)
md_template = open("code/muse_expdisk/entry_template.md").read()
md = md_template % dict(ID=ID,short=short,claim=claim,images=images,
  p1049=parents["1049"],p1062=parents["1062"],p1084=parents["1084"],rn=rn,cn=cn,ntot=rn+cn,
  rk=rk,rfrac=rk/max(rn,1),rlo=rlo,rhi=rhi,ck=ck,cfrac=ck/max(cn,1),clo=clo,chi=chi,
  per1049r=cnts(per["1049"]["ranked"]),per1062r=cnts(per["1062"]["ranked"]),per1084r=cnts(per["1084"]["ranked"]),
  per1049c=cnts(per["1049"]["control"]),per1062c=cnts(per["1062"]["control"]),per1084c=cnts(per["1084"]["control"]),
  mag1049=frac_line("1049","m158"),mag1062=frac_line("1062","m158"),mag1084=frac_line("1084","m158"),
  pts_ranked=pts("ranked"),pts_ctl=pts("control"),
  hl="\n".join(hl_lines) if hl_lines else "No system was pixel-classified bulgeless_disk.",
  inj=inj.replace("\n","; "))
open("%s/%s.md"%(OUT,ID),"w").write(md)
tables=[]
cols=["code","prog","kind","rank","ra","dec","m158","colour","semimajor","r50","ellipticity","C01","C02","CPSF","score","conc_quartile","nrows","nvis","status","nvis158","nvissec","A","Cpix16","Cpix40","r50pix","class","comment"]
cols=[c for c in cols if c in M.columns]
tables.append("### classifications_full.csv\n"+M[cols].to_csv(index=False))
tables.append("### fractions.csv\n"+(frac.to_csv(index=False) if len(frac) else "not run"))
tables.append("### injections.txt\n"+inj)
if os.path.exists("work/muse_expdisk/injections.csv"): tables.append("### injections.csv\n"+open("work/muse_expdisk/injections.csv").read())
simbad=open("work/muse_expdisk/simbad_matches.csv").read() if os.path.exists("work/muse_expdisk/simbad_matches.csv") else "not checked"
tables.append("### simbad_matches.csv\n"+simbad)
if os.path.exists("work/muse_expdisk/skydex_matches.csv"): tables.append("### skydex_matches.csv\n"+open("work/muse_expdisk/skydex_matches.csv").read())
if os.path.exists("work/muse_expdisk/checks_log.txt"): tables.append("### checks_log.txt\n"+open("work/muse_expdisk/checks_log.txt").read())
tables.append("### summary.txt\n"+(open("work/muse_expdisk/summary.txt").read() if os.path.exists("work/muse_expdisk/summary.txt") else "not run"))
open("%s/tables.txt"%OUT,"w").write("\n".join(tables))
print("entry written",ID,"cutouts",len(cutlabels),"highlighted",len(hl))
