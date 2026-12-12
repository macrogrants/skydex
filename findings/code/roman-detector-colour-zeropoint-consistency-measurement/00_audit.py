import os
os.environ.setdefault("OMP_NUM_THREADS","1")
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1")
os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import pyarrow.parquet as pq, pandas as pd, glob, math
specs=[("1049","work/pm/cosmos/roman_det.parquet","mag"),("1062","work/pm/edfs1062/roman_det.parquet","mag"),("1084","work/ucd/p1084_p00/det.parquet","psf_flux")]
out=[]
for prog,path,mcol in specs:
    base=["lab","ie","det","filt","epoch","sn","is_extended","sharpness","fwhm","image_flags","psf_flags"]
    cols=base+([mcol] if mcol!="psf_flux" else ["psf_flux"])
    t=pq.read_table(path,columns=cols).to_pandas()
    out.append("== %s %s rows=%d labs=%d ie=%d epochs=%s" % (prog,path,len(t),t.lab.nunique(),t.ie.nunique(),sorted(t.epoch.dropna().unique().tolist())))
    out.append(t.groupby(["filt","det"]).size().unstack(fill_value=0).to_string())
    out.append("sn>=20 frac=%.3f pointlike frac=%.3f" % ((t.sn>=20).mean(), (t.is_extended==False).mean()))
    if mcol=="mag":
        mm=pd.to_numeric(t.mag,errors="coerce")
        out.append("mag finite frac=%.3f mag17-24 frac=%.3f" % (mm.notna().mean(), ((mm>=17)&(mm<=24)).mean()))
    else:
        mm=pd.to_numeric(t.psf_flux,errors="coerce")
        ok=mm>0
        mag=31.4-2.5*mm[ok].apply(math.log10)
        out.append("flux>0 frac=%.3f mag17-24 fracpos=%.3f" % (ok.mean(), ((mag>=17)&(mag<=24)).mean()))
    out.append("det=%s filt=%s" % (sorted(t.det.dropna().unique().tolist()), sorted(t.filt.dropna().unique().tolist())))
    del t
kf=sorted(glob.glob("work/pm/kepler1087/roman/*.parquet"))
out.append("== 1087 Kepler parquets n=%d sample=%s" % (len(kf), kf[:2]))
txt=chr(10).join(out)
open("work/muse_zpconsist/audit.txt","w").write(txt+chr(10))
print(txt)
