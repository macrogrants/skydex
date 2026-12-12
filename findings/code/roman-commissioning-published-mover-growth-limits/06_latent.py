import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, re, sys
sys.path.insert(0,"code/muse_activeast")
from importlib import import_module
P04=import_module("04_pixel")
OUT="work/muse_activeast"
L=[]
def P(s): print(s,flush=True); L.append(s)
def abmag(f): return 31.4-2.5*np.log10(f) if np.isfinite(f) and f>0 else np.nan
# targets: pixel-measured passers if pixel_measurements has screen_pass objects, else top1 sanity exposure labelled as such
try:
    agg=pd.read_csv(f"{OUT}/object_aggregate.csv"); passers=agg[agg.screen_pass].object.tolist()
except Exception: passers=[]
pix=None
if os.path.exists(f"{OUT}/pixel_measurements.csv"):
    pix=pd.read_csv(f"{OUT}/pixel_measurements.csv")
if pix is not None and len(pix) and len(passers):
    T=pix[pix.object.isin(passers)] if "object" in pix else pix
    tag="screen-pass pixel-verified objects"
else:
    # top1 sanity: single highest prim_z exposure from pixel_measurements
    T=pix.iloc[[0]] if pix is not None and len(pix) else pd.DataFrame()
    tag="NO screen passer: latent test run on the top1 pixel cross-check exposure only (sanity, not a candidate)"
P(f"latent targets ({tag}): {len(T)}")
keys_path="work/transients/followup/third/keys_wcs.tsv"
if not os.path.exists(keys_path): keys_path="data/index/keys.tsv"
prog_exps={}
for line in open(keys_path):
    k=line.split("\t")[0]
    m=re.match(r"roman/public/(\d+)/L2/((r\d{19})_\d{4})_wfi(\d\d)_([a-z0-9]+)_wcs\.asdf$",k)
    if m: prog_exps.setdefault(m.group(1),{})[m.group(2)]=m.group(5)
rows=[]
M=pd.read_csv(f"{OUT}/measurements_cat.csv")
for r in T.itertuples():
    exp=str(r.exp); det=int(r.det); prog=str(int(exp[1:6]))
    exps=sorted(prog_exps.get(prog,{}).keys())
    if exp not in exps:
        rows.append(dict(label=r.label,exp=exp,status="exp not in key list")); continue
    k=exps.index(exp)
    f4n=np.nan
    if hasattr(r,"F8_nJy") and np.isfinite(r.F8_nJy): f4n=float(r.F4*r.scale_njy_per_pix) if hasattr(r,"F4") and np.isfinite(r.scale_njy_per_pix) else np.nan
    xpix=float(r.x_pix); ypix=float(r.y_pix)
    for back in (1,2):
        if k-back<0: continue
        pexp=exps[k-back]; pfilt=prog_exps[prog][pexp]
        try:
            cat,cfn=P04.fetch_cat(int(prog),pexp,det,pfilt)
            xc="x_psf" if "x_psf" in cat else "x_centroid"; yc="y_psf" if "y_psf" in cat else "y_centroid"
            fc="aper04_flux" if "aper04_flux" in cat else "psf_flux"
            d=np.hypot(cat[xc].values.astype(float)-xpix,cat[yc].values.astype(float)-ypix)
            w6=cat[d<6]; w40=cat[d<40]
            b6=float(w6[fc].max()) if len(w6) else np.nan; b40=float(w40[fc].max()) if len(w40) else np.nan
            expl=1.2e-4*b6 if np.isfinite(b6) else np.nan
            ratio=f4n/expl if np.isfinite(expl) and expl>0 and np.isfinite(f4n) else np.nan
            fail=bool(np.isfinite(b6) and abmag(b6)<19 and (not np.isfinite(ratio) or ratio<=1000))
            rows.append(dict(label=r.label,exp=exp,det=det,prev_exp=pexp,prev_filt=pfilt,back=back,n_within6=int(len(w6)),brightest_ab_within6=abmag(b6),brightest_flux_within6=b6,brightest_ab_within40=abmag(b40),expected_latent_njy=expl,measured_F4_njy=f4n,ratio=ratio,status="FAIL" if fail else "ok"))
            os.remove(cfn)
        except Exception as e:
            rows.append(dict(label=r.label,exp=exp,prev_exp=pexp,back=back,status="FAILED "+repr(e)[:120]))
O=pd.DataFrame(rows); O.to_csv(f"{OUT}/latent_check.csv",index=False)
if len(O):
    for lab,g in O.groupby("label"):
        P(f"{lab}: {len(g)} pairs, fails={int((g.status=='FAIL').sum())} fetchfails={int(g.status.astype(str).str.startswith('FAILED').sum())} minAB6={g.brightest_ab_within6.min() if 'brightest_ab_within6' in g else np.nan} minAB40={g.brightest_ab_within40.min() if 'brightest_ab_within40' in g else np.nan}")
else:
    P("no predecessor pairs (exposure at start of key list) — stated as not testable for this exposure")
open(f"{OUT}/latent_summary.txt","w").write("\n".join(L)+"\n")
