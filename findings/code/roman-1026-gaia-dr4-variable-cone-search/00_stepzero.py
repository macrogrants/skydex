import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero (frozen RULES 2026-12-14T09:30Z): Roman 1026 footprint from the read-only
# sibling catalogue cache. Aggregates only; NO Gaia query/matching here.
import numpy as np, pandas as pd, datetime
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr41026var"); os.makedirs(W,exist_ok=True)
RA0,DEC0=282.25,38.33334; COSD=np.cos(np.radians(DEC0))
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
cat=pd.read_parquet(os.path.join(ROOT,"work/muse_1026brightflux/results/catalogue_1026.parquet"))
p("stepzero %s  (RULES frozen 2026-12-14T09:30Z before any DR4 cone count)"%datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
p("roman catalogue rows=%d cols=%s"%(len(cat),",".join(cat.columns)))
flux=pd.to_numeric(cat.psf_flux,errors="coerce"); ferr=pd.to_numeric(cat.psf_flux_err,errors="coerce")
snr=flux/ferr; mag=31.4-2.5*np.log10(flux.where(flux>0))
cat["snr"]=snr; cat["mag_f146"]=mag
for thr in (5,10):
    m=snr>=thr
    p("S/N>=%d n=%d  RA %.6f..%.6f Dec %.6f..%.6f  mag %.2f..%.2f  pointlike(sharp0.3-1.3,notext)=%d"%(
        thr,int(m.sum()),cat.ra_psf[m].min(),cat.ra_psf[m].max(),cat.dec_psf[m].min(),cat.dec_psf[m].max(),
        float(mag[m].min()),float(mag[m].max()),
        int((m&cat.sharpness.between(0.3,1.3)&(~cat.is_extended.fillna(False))).sum())))
p("detectors=%s"%sorted(cat.det.dropna().unique().astype(int).tolist()))
p("mag bins S/N>=10: "+" ".join("<=%g:%d"%(b,int(((snr>=10)&(mag<=b)).sum())) for b in (16,18,19,20,21,22,24)))
# Hull from S/N>=5 rows decimated x10 (projected arcsec about centre)
sub=cat[snr>=5].iloc[::10]
x=((sub.ra_psf.values-RA0)*COSD*3600.0); y=((sub.dec_psf.values-DEC0)*3600.0)
pts=np.column_stack([x[np.isfinite(x)&np.isfinite(y)],y[np.isfinite(x)&np.isfinite(y)]])
try:
    from scipy.spatial import ConvexHull
    hull=ConvexHull(pts); verts=pts[hull.vertices]
    area=0.5*abs(np.sum(verts[:,0]*np.roll(verts[:,1],-1)-np.roll(verts[:,0],-1)*verts[:,1]))/3600.0**2
    np.save(os.path.join(W,"footprint_hull_proj.npy"),verts)
    p("hull decimated n=%d vertices=%d area=%.4f deg2  x %.1f..%.1f as  y %.1f..%.1f as"%(len(pts),len(verts),area,verts[:,0].min(),verts[:,0].max(),verts[:,1].min(),verts[:,1].max()))
except Exception as e:
    p("HULL FAILED %s %s"%(type(e).__name__,e))
# ext_all field check (read-only): coverage ranges per catalogue
try:
    e=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
    for c,g in e.groupby("cat"):
        p("ext_all %s n=%d RA %.2f..%.2f Dec %.2f..%.2f"%(c,len(g),g.ra.min(),g.ra.max(),g.dec.min(),g.dec.max()))
    p("ext_all verdict: LMC-only coverage; NOT used for 1026 disposition (RULES).")
except Exception as ex:
    p("ext_all check FAILED %s %s"%(type(ex).__name__,ex))
p("DONE00")
open(os.path.join(W,"00_stepzero.log.txt"),"w").write(chr(10).join(L)+chr(10))
