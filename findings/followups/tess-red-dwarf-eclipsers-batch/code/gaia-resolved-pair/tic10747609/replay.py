"""Re-fit the two TESS sequences and test both Gaia components."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

HERE=Path(__file__).resolve().parent
E0,P0,S0=3385.8993,5.98383,.482
A=1511212525458984448  # SkyDex target
B=1511212525458984320  # brighter, southern companion

def fit_series(aperture="proj",correct=True):
    a=pd.read_csv(HERE/"tess.csv")
    if correct: a["btjd"]+=a.correction_s/86400
    rows=[]
    for (s,k,j),d in a.groupby(["sector","cycle","secondary"]):
        seed=E0+P0*(k+j*S0)
        x=(d.btjd.to_numpy()-seed)*24
        if min(abs(x))>4 or sum(abs(x)>4)<3: continue
        cadence=np.median(np.diff(x))
        flux=d[aperture].to_numpy()
        flux=flux/np.median(flux[abs(x)>4])
        center=x[np.argmin(np.where(abs(x)<4,flux,2))]
        u=x[:,None]+np.linspace(-.48,.48,25)*cadence
        def fn(p):
            t,depth,width,flat,intercept,slope=p
            dip=np.clip((1-2*abs(u-t)/width)/(1-flat),0,1).mean(axis=1)
            return intercept+slope*x-depth*dip-flux
        sol=least_squares(fn,[center,.105,1.98,.12,1,0],loss="soft_l1",f_scale=.006,
            bounds=([-4,.002,1.1,0,.85,-.01],[4,.35,3,.65,1.15,.01]))
        mid,dep,width,flat,_,_=sol.x
        good=(abs(x-mid)<.85).sum()>=3 and min((x-mid<-1.3).sum(),(x-mid>1.3).sum())>=3
        rows.append([s,k,j,seed+mid/24,mid,dep,width,flat,good and dep>.05])
    return pd.DataFrame(rows,columns=["s","k","j","time","offset_h","depth","width","flat","ok"])

def solve(d):
    m=np.c_[np.ones(len(d)),d.k,d.j]
    p=np.linalg.lstsq(m,d.time,rcond=None)[0]
    delta=(d.time-m@p)*1440
    print(f"n={len(d)} E={p[0]:.7f} P={p[1]:.9f} phase={p[2]/p[1]:.7f} max |O-C|={max(abs(delta)):.2f} min")
    return p

def phase(t,p):
    e,period,lag=p
    offsets=np.array([((t-e-j*lag+period/2)%period-period/2)*24 for j in [0,1]])
    return abs(offsets).argmin(axis=0),np.take_along_axis(offsets,abs(offsets).argmin(axis=0)[None,:],axis=0)[0]

def check(p,verbose=False):
    g=pd.read_csv(HERE/"gaia.csv")
    for star in [B,A]:
        d=g[g.source_id==star].copy()
        d["j"],d["h"]=phase(d.btjd.to_numpy(),p)
        d["loss"]=100*(1-d.g_flux/d.g_flux.median())
        k=d.h.abs()<1
        print(star,len(d),sum(k),"in ±1 h, median / min / max % loss",np.round([d.loss[k].median(),d.loss[k].min(),d.loss[k].max()],3))
        if verbose:
            print(d[k].sort_values("btjd")[["btjd","j","h","loss","g_n_obs","transit_proc_flags"]].round(5).to_string(index=False))
            print(d.nsmallest(9,"g_flux")[["btjd","h","loss","g_n_obs"]].round(3).to_string(index=False))
if __name__=="__main__":
    d=fit_series()
    print(d.round(5).to_string(index=False))
    d=d[d.ok].copy()
    p=solve(d)
    print("Clock from the report")
    check([E0,P0,S0*P0])
    print("Revised TESS clock")
    check(p,True)
    for j in [0,1]:
        t=d[d.j==j]
        period,e=np.polyfit(t.k,t.time,1)
        print("Sequence",j,"P",round(period,9),"epoch",round(e,7))
    print("Raw FFI timestamp variant")
    raw=fit_series(correct=False)
    check(solve(raw[raw.ok]))
    print("Alternative aperture")
    alt=fit_series("box")
    check(solve(alt[alt.ok]))
    for year in [22,49,76]:
        print("Hold out",year,year+1)
        omit=d.s.isin([year,year+1])
        e,period,lag=pp=solve(d[~omit])
        r=d[omit]
        print("Held out max |O-C| min",round(max(abs((r.time-e-period*r.k-lag*r.j)*1440)),3))
        check(pp)
