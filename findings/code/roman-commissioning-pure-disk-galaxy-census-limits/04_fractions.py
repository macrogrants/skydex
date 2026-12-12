"""Catalogue low-concentration proxy fractions vs mag/colour/ellipticity per field.
RULES.md: Q4_diffuse = lowest-concentration quartile of conc_sub per field
(conc_sub high = diffuse). Overall 25% by construction; bin variation is the result.
usage: 04_fractions.py  outputs work/muse_expdisk/fractions.csv, fractions.txt"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
rows=[]; lines=[]
for prog in ["1049","1062","1084"]:
    P=pd.read_parquet("work/muse_expdisk/parent_%s.parquet"%prog)
    P["lowconc"]=(P.conc_quartile=="Q4_diffuse").astype(float)
    lines.append("== %s parent n=%d colour_n=%d =="%(prog,len(P),np.isfinite(P.colour.values).sum()))
    def add(dim,vals,bins,labels):
        idx=np.digitize(vals,bins)
        for i,lab in enumerate(labels):
            m=idx==i; sub=P[m]
            if len(sub)==0: continue
            f=float(sub.lowconc.mean()); n=len(sub)
            # Wilson 95%
            z=1.96; den=1+z*z/n; cen=(f+z*z/(2*n))/den; half=z*np.sqrt(f*(1-f)/n+z*z/(4*n*n))/den
            rows.append(dict(prog=prog,dim=dim,bin=lab,n=n,frac_lowconc=f,lo=cen-half,hi=cen+half))
            lines.append("%s %s %s n=%d frac=%.3f [%.3f,%.3f]"%(prog,dim,lab,n,f,cen-half,cen+half))
    add("m158",P.m158.values,[21,22,23,24.5],["19-21","21-22","22-23","23-24.5"])
    # colour terciles among finite
    c=P.colour.values; ok=np.isfinite(c)
    if ok.sum()>30:
        qs=np.nanquantile(c[ok],[1/3,2/3]); labv=np.where(c<=qs[0],"col_lo",np.where(c<=qs[1],"col_mid","col_hi"))
        for lab in ["col_lo","col_mid","col_hi"]:
            sub=P[ok&(labv==lab)]; f=float(sub.lowconc.mean()); n=len(sub); z=1.96; den=1+z*z/n; cen=(f+z*z/(2*n))/den; half=z*np.sqrt(f*(1-f)/n+z*z/(4*n*n))/den
            rows.append(dict(prog=prog,dim="colour_tercile",bin=lab+" edges=%.2f/%.2f"%(qs[0],qs[1]),n=n,frac_lowconc=f,lo=cen-half,hi=cen+half))
            lines.append("%s colour %s (edges %.2f,%.2f) n=%d frac=%.3f [%.3f,%.3f]"%(prog,lab,qs[0],qs[1],n,f,cen-half,cen+half))
    e=P.ellipticity.values; qs=np.quantile(e,[1/3,2/3]); labv=np.where(e<=qs[0],"ell_lo",np.where(e<=qs[1],"ell_mid","ell_hi"))
    for lab in ["ell_lo","ell_mid","ell_hi"]:
        sub=P[labv==lab]; f=float(sub.lowconc.mean()); n=len(sub); z=1.96; den=1+z*z/n; cen=(f+z*z/(2*n))/den; half=z*np.sqrt(f*(1-f)/n+z*z/(4*n*n))/den
        rows.append(dict(prog=prog,dim="ellipticity_tercile",bin=lab+" edges=%.2f/%.2f"%(qs[0],qs[1]),n=n,frac_lowconc=f,lo=cen-half,hi=cen+half))
        lines.append("%s ellipticity %s (edges %.2f,%.2f) n=%d frac=%.3f [%.3f,%.3f]"%(prog,lab,qs[0],qs[1],n,f,cen-half,cen+half))
    # size bins (completeness caveat)
    add("semimajor",P.semimajor.values,[0.3,0.5,0.8],["0.20-0.30","0.30-0.50","0.50-0.80",">=0.80"])
F=pd.DataFrame(rows); F.to_csv("work/muse_expdisk/fractions.csv",index=False)
open("work/muse_expdisk/fractions.txt","w").write("\n".join(lines)+"\n"); print("\n".join(lines))
