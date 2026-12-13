import os
for k in ["OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
import numpy as np, pandas as pd, glob, csv, collections
from scipy.spatial import cKDTree
ROOT="."; OUT=ROOT+"/work/muse_m13wd/results"; os.makedirs(OUT,exist_ok=True)
RA0,DEC0=250.4218,36.4599
def mag(f,e): return 31.4-2.5*np.log10(np.where((f>0)&np.isfinite(f),f,np.nan))
# exposure inventory
rows=list(csv.DictReader(open(ROOT+"/data/index/exposures_1055.csv")))
print("EXPOSURES_1055 total",len(rows))
print(" by filt",collections.Counter(r["filt"] for r in rows))
print(" by filt+date",sorted(collections.Counter((r["start"][:10],r["filt"]) for r in rows).items()))
print(" exptime unique",collections.Counter(r["exptime"] for r in rows))
# keys L4 cats counts per filter (grep-free, from keys.tsv prefix scan limited)
print("KEYS_1055_L4_catparquet_by_filter:")
cnt=collections.Counter()
for line in open(ROOT+"/data/index/keys.tsv"):
 if line.startswith("roman/public/1055/L4/") and line.rstrip("\n").endswith("_cat.parquet"):
  k=line.split("\t")[0]; filt=k.rsplit("_",2)[-2] if "_p_" not in k else k.rsplit("_",2)[-2]
  cnt[filt]+=1
print(dict(cnt))
# colour catalogues inventory
files=sorted(glob.glob(ROOT+"/work/m13/colors/*.parquet"))
data={}
for f in files:
 t=pd.read_parquet(f); name=os.path.basename(f); data[name]=t
 print("COLORFILE",name,len(t),"cols",list(t.columns),"is_ext dtype",str(t.is_extended.dtype),"ext_frac_true",float(t.is_extended.mean()) if len(t) else 0)
# v2 join to f146 base
VMAP={"f062":"v02001001002001_f062.parquet","f087":"v02001001016001_f087.parquet","f106":"v02001001003001_f106.parquet","f129":"v02001001004001_f129.parquet","f146":"v02001001007001_f146.parquet","f184":"v02001001006001_f184.parquet","f213":"v02001001001001_f213.parquet"}
def get(visit,filt):
 return data[VMAP[filt]]
base=get("02001001007001","f146").copy()
print("V2_BASE_F146",len(base))
# radial distance arcmin
cosd=np.cos(np.radians(DEC0))
base["r_arcmin"]=np.hypot((base.ra.values-RA0)*cosd,(base.dec.values-DEC0))*60
print("V2_F146 footprint r_arcmin quantiles",np.nanpercentile(base.r_arcmin,[0,50,90,99,100]))
filters=["f062","f087","f106","f129","f184","f213"]
joined=base[["ra","dec","r_arcmin"]].copy()
joined["m146"]=mag(base.psf_flux.values,base.psf_flux_err.values); joined["sn146"]=base.psf_flux.values/base.psf_flux_err.values; joined["ext146"]=base.is_extended.values
xy=np.c_[(base.ra.values-RA0)*cosd*3600,(base.dec.values-DEC0)*3600]; tree=cKDTree(xy)
for filt in filters:
 t=get("02001001007001",filt) if filt!="f087" else get("02001001016001",filt)
 xy2=np.c_[(t.ra.values-RA0)*cosd*3600,(t.dec.values-DEC0)*3600]
 d,idx=cKDTree(xy2).query(xy,k=1)
 m=mag(t.psf_flux.values,t.psf_flux_err.values); sn=t.psf_flux.values/t.psf_flux_err.values
 ok=d<1.0
 joined[f"m{filt[1:]}"]=np.where(ok,m[idx],np.nan); joined[f"sn{filt[1:]}"]=np.where(ok,sn[idx],np.nan); joined[f"ext{filt[1:]}"]=np.where(ok,t.is_extended.values[idx],np.nan); joined[f"sep{filt[1:]}"]=d
 print(f"JOIN v2 F146->{filt} matched<1as {int(ok.sum())} / {len(base)} median_sep_arcsec {np.median(d):.3f}")
joined.to_parquet(OUT+"/audit_v2_joined.parquet")
# clean point-like aggregates only (no box)
clean=joined[(joined.sn146>=10)&(joined.sn062>=8)&(joined.sn213>=10)&(joined.ext146==False)&(joined.ext062==False)&(joined.ext213==False)].copy()
print("CLEAN_V2 (sn146>=10,sn62>=8,sn213>=10,ext False in 146/062/213)",len(clean))
for c in ["m062","m087","m106","m129","m146","m184","m213"]:
 print(" mag",c,"finite",int(np.isfinite(clean[c]).sum()),"percentiles",np.round(np.nanpercentile(clean[c],[1,5,50,95,99]),2) if np.isfinite(clean[c]).sum() else None)
pairs=[("062","213"),("062","146"),("087","213"),("106","213"),("129","213"),("184","213"),("062","106")]
clean["mb"]=clean.m146
bins=[(16,18),(18,20),(20,21),(21,22),(22,23),(23,24),(24,25),(25,26),(26,28)]
print("LOCUS by m146 bin: n median q05 q95 colours")
for lo,hi in bins:
 s=clean[(clean.mb>=lo)&(clean.mb<hi)]
 if len(s)<20: print(lo,hi,len(s)); continue
 out=[]
 for a,b in pairs:
  col=s[f"m{a}"]-s[f"m{b}"]; col=col[np.isfinite(col)]
  out.append(f"{a}-{b}:{np.median(col):+.2f}[{np.percentile(col,5):+.2f},{np.percentile(col,95):+.2f}]n{len(col)}")
 print(f"bin {lo}-{hi} n={len(s)} "+" ".join(out))
print("LOCUS radial zones by m146 bin (062-213,106-213 medians)")
for zlo,zhi in [(0,2),(2,5),(5,8),(8,15),(15,30)]:
 s0=clean[(clean.r_arcmin>=zlo)&(clean.r_arcmin<zhi)]
 print(f"zone r{zlo}-{zhi} nclean={len(s0)}")
 for lo,hi in [(18,21),(21,23),(23,25)]:
  s=s0[(s0.mb>=lo)&(s0.mb<hi)]
  if len(s)<20: print(" ",lo,hi,len(s)); continue
  c1=s.m062-s.m213; c2=s.m106-s.m213
  print(f"  m146 {lo}-{hi} n={len(s)} 062-213 med {np.nanmedian(c1):+.2f} q05 {np.nanpercentile(c1,5):+.2f} | 106-213 med {np.nanmedian(c2):+.2f} q05 {np.nanpercentile(c2,5):+.2f}")
# blackbody monochromatic AB colours f_nu
piv={"062":0.620,"087":0.892,"106":1.060,"129":1.293,"146":1.464,"158":1.577,"184":1.842,"213":2.130}
hck=1.4387769 # cm K? use um: hc/k=14387.77 um K
print("BLACKBODY monochromatic AB colours (m_a-m_b = -2.5log10(Bnu_a/Bnu_b))")
for T in [12000,10000,8000,6000,5000,4000,3000]:
 lam=np.array([piv[k] for k in piv]); nu=1/lam
 x=14387.77/(lam*T); Bnu=nu**3/(np.exp(x)-1)
 col={k:-2.5*np.log10(Bnu[i]/Bnu[list(piv).index("213")]) for i,k in enumerate(piv)}
 print(T, {k:round(float(v),2) for k,v in col.items()})
# SIMBAD field WD control matched colours (calibration aggregates, on-disk previous query)
simb=pd.read_csv(ROOT+"/work/m13/ext/simbad_field_0p75deg.csv")
wd=simb[simb.otype.isin(["WD*","WD?"])].copy()
wd["r_arcmin"]=np.hypot((wd.ra.values-RA0)*cosd,(wd.dec.values-DEC0))*60
print(f"SIMBAD_FIELD_WD_0.75deg n={len(wd)} WDstar={(wd.otype==chr(87)+chr(68)+chr(42)).sum()} WDq={(wd.otype==chr(87)+chr(68)+chr(63)).sum()} r<15arcmin={int((wd.r_arcmin<15).sum())} r<25={int((wd.r_arcmin<25).sum())}")
xyw=np.c_[(wd.ra.values-RA0)*cosd*3600,(wd.dec.values-DEC0)*3600]; d,idx=tree.query(xyw,k=1)
wd["sep"]=d; sub=joined.iloc[idx].copy(); sub["simbad_name"]=wd.main_id.values; sub["otype"]=wd.otype.values; sub["sp_type"]=wd.sp_type.values; sub["wd_r"]=wd.r_arcmin.values; sub["sep_from_f146cat"]=d
matched=sub[sub.sep_from_f146cat<1.0]
print(f"SIMBAD_WD matched to v2 F146 cat <1as: {len(matched)} / {len(wd)}")
print(matched[["simbad_name","otype","sp_type","wd_r","m146","m062","m106","m213"]].to_string(index=False))
matched.to_csv(OUT+"/audit_simbad_wd_matched.csv",index=False); wd.to_csv(OUT+"/audit_simbad_wd_all.csv",index=False)
print("AUDIT_DONE no box counts computed")
