"""Synthetic positive control (RULES): blackbody carbon-star SEDs through colour cuts.
In-field SIMBAD C* sample is zero (01_simbad_probe), so this is the recovery test.
Median stacked errors per (prog,mag) from bright point-like parent sources.
Noise: Gaussian in flux, 200 realisations per (T,Av,m158,prog-template)."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
EE=dict(f062=0.80,f087=0.79,f106=0.78,f129=0.71,f158=0.62,f184=0.52)
PIV=dict(f062=0.62,f087=0.87,f106=1.06,f129=1.29,f158=1.58,f184=1.84)
rng=np.random.default_rng(20261212)
def bb_colours(T,Av):
    lam=np.array([PIV[k] for k in PIV]); x=1.439e4/(T*lam); B=lam**-3/np.expm1(np.clip(x,1e-6,700)); mag=-2.5*np.log10(B)
    mm=mag+Av*(lam/0.55)**-1.7*0.83; ks=list(PIV)
    return {f: mm[ks.index(f)]-mm[ks.index("f158")] for f in ks}  # colour vs f158, f158=0
def passes_colour(c,ce,sn,prog,T,Av):
    # c dict colour vs f158; ce colour errors; sn dict
    if prog=="1049":
        return (sn["f158"]>=10 and sn["f062"]>=3 and c["f062"]>=3.0 and c["f062"]>=3*ce["f062"] and c["f062"]<=7.0)
    ok = sn["f158"]>=10 and sn["f087"]>=5 and sn["f106"]>=5 and sn["f184"]>=5
    ok &= c["f087"]>=1.30 and c["f087"]>=3*ce["f087"]
    ok &= c["f106"]>=0.70 and c["f106"]>=3*ce["f106"] and c["f106"]<=2.0
    ok &= -0.50 <= (-c["f184"]) <= 0.65
    if sn.get("f129",0)>=5: ok &= (c["f129"]>=0.25)
    if prog=="1062" and sn.get("f062",0)>=3: ok &= c["f062"]>=2.0 and c["f062"]>=3*ce["f062"]
    return bool(ok)
rows=[]
# median errors: use locus bright sample approx via sample files: median e_f for sources m158 in bin, sn158>=30
errtab={}
for prog in ["1062","1084","1049"]:
    D=pd.read_parquet(f"work/muse_redcompact/sample_{prog}.parquet", columns=[c for c in pd.read_parquet(f"work/muse_redcompact/sample_{prog}.parquet").columns if c.startswith(("f_","e_")) or c in ("sharp_f158","ext_f158")] if False else None)
    # simpler: read needed cols via pyarrow? use full read once per prog (short)
    for mtarget in [20,22]:
        fc=D["f_f158"].to_numpy("f8")/0.62; m=31.4-2.5*np.log10(np.where(fc>0,fc,np.nan))
        sel=(m>=mtarget-0.5)&(m<mtarget+0.5)&(D.f_f158/D.e_f158>=30)
        d={}
        for f in PIV:
            if f"e_{f}" in D: d[f]=float(np.nanmedian(D[f"e_{f}"].to_numpy("f8")[sel])/EE[f])
        errtab[(prog,mtarget)]=d; print(prog,mtarget,d,flush=True)
    del D
for prog in ["1062","1084","1049"]:
  for T in [2000,2200,2500,2800,3000,3500]:
    for Av in [0,1,3]:
      bc=bb_colours(T,Av)  # m_f - m_f158
      for m158 in [20,22]:
        errs=errtab[(prog,m158)]
        # true fluxes (EE corrected nJy): m_f = m158+bc[f]
        mtrue={f:m158+bc[f] for f in PIV}
        ftrue={f:10**((31.4-mtrue[f])/2.5) for f in PIV}
        npass=0; N=200
        for i in range(N):
            meas={}; sn={}; ce={}; mm={}
            for f in PIV:
                if f not in errs: continue
                obs=rng.normal(ftrue[f]*EE[f], errs[f]*EE[f])  # errs stored EE-corrected median; raw err = *EE
                fc=obs/EE[f]
                mm[f]=31.4-2.5*np.log10(fc) if fc>0 else np.nan
                me=(2.5/np.log(10))*(errs[f]/fc) if fc>0 else np.nan
                sn[f]=fc/errs[f] if errs[f]>0 else np.nan
                ce[f]=me
            c={f:mm.get(f,np.nan)-mm.get("f158",np.nan) for f in PIV}
            cer={f:np.sqrt(max(ce.get(f,np.nan),0)**2+max(ce.get("f158",np.nan),0)**2) if f in ce and "f158" in ce else np.nan for f in PIV}
            cer["f184"]=np.sqrt(max(ce.get("f158",0),0)**2+max(ce.get("f184",0),0)**2)
            if passes_colour(c,cer,sn,prog,T,Av): npass+=1
        rows.append(dict(prog=prog,T=T,Av=Av,m158=mtarget if False else m158,recovery=npass/N,npass=npass,N=N))
        print(rows[-1],flush=True)
pd.DataFrame(rows).to_csv("work/muse_carbonstars/injection_recovery.csv",index=False)
print(pd.DataFrame(rows).pivot_table(index=["T","Av"],columns="prog",values="recovery"))
