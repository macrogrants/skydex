import os, sys, time
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
sys.path.insert(0,"code/muse_miradeep")
import numpy as np, pandas as pd
from miralib import load, evaluate, trend_stats, ls_stats, screen, DV, OUT
lc=load(); freq=np.load(f"{OUT}/freq_grid.npy"); res=pd.read_csv(f"{OUT}/search_all.csv")
groups=dict(tuple(lc.groupby("rid",observed=True)))
pool=res[(res.red_primary)&(res.screen_pass==1)]
print(f"vet pool (red_primary screen passers) n={len(pool)}",flush=True)
if len(pool): print(pool[["rid","P_best","power","amp","dchi2_lin","dchi2_quad","slope_span","ls_pass","lin_pass","quad_pass"]].to_string(index=False),flush=True)
# diagnostics table for all red passers plus top-5 red by power and by dchi2_lin (for viewing audit)
diag_rids=[]
for df in [pool, res[res.red_primary].sort_values("power",ascending=False).head(5), res[res.red_primary].sort_values("dchi2_lin",ascending=False).head(5)]:
    for r in df.rid.astype(int):
        if r not in diag_rids: diag_rids.append(int(r))

def slope_of(t,y,dy):
    tr=trend_stats(t,y,dy); return tr
def subgroup_tests(g,full):
    t=g.mjd.values; y=g.y.values; dy=g.dyt.values
    dates=np.array(sorted(g.date.unique())); parity={d:i%2 for i,d in enumerate(dates)}
    subs={"blue":g.filt.isin(["f087","f106","f129"]).values,"redfilt":g.filt.isin(["f158","f184"]).values,
          "even_date":np.array([parity[d]==0 for d in g.date.values]),"odd_date":np.array([parity[d]==1 for d in g.date.values])}
    out={}
    for nm,m in subs.items():
        if m.sum()>=20:
            tr=slope_of(t[m],y[m],dy[m]); out[nm+"SlopeSpan"]=tr["slope_span"]; out[nm+"N"]=int(m.sum())
            if full["P_best"]<=75:
                try:
                    ls2,_,_=ls_stats(t[m],y[m],dy[m],freq); out[nm+"P"]=float(ls2["P_best"])
                except Exception: out[nm+"P"]=np.nan
        else: out[nm+"SlopeSpan"]=np.nan; out[nm+"N"]=int(m.sum())
    return out

rng=np.random.default_rng(20261213); rows=[]
for rid in diag_rids:
    g=groups[int(rid)]; t,y,dy=g.mjd.values,g.y.values,g.dyt.values
    full0=res[res.rid==rid].iloc[0]
    subs=subgroup_tests(g,full0)
    # scramble 200 both statistics
    cnt_pow=0; cnt_dchi=0
    for s in range(200):
        ys=y.copy()
        for f in np.unique(g.filt.values):
            m=g.filt.values==f; ys[m]=rng.permutation(ys[m])
        o,ls_,tr_=evaluate(t,ys,dy,freq)
        if o["power"]>=full0.power: cnt_pow+=1
        if o["dchi2_lin"]>=full0.dchi2_lin: cnt_dchi+=1
    p_pow=(1+cnt_pow)/201; p_dchi=(1+cnt_dchi)/201
    # flag-excluded
    bits=g.image_flags.values.astype(np.int64); mflag=~(((bits&(1<<30))!=0)|((bits&1)!=0))
    of,_,_=evaluate(t[mflag],y[mflag],dy[mflag],freq) if mflag.sum()>=40 else (dict(P_best=np.nan,power=np.nan,amp=np.nan,slope_span=np.nan,screen_pass=0),None,None)
    # uncorrected
    ou,_,_=evaluate(t,g.yu.values,g.dyu.values,freq)
    # drop most deviant cell
    cells=[]
    for (d,f),gg in g.groupby(["date","filt"]):
        if len(gg)>=3: cells.append((abs(float(np.median(gg.y.values))),d,f))
    cells.sort(reverse=True); ow=dict(P_best=np.nan,amp=np.nan,slope_span=np.nan,screen_pass=0,power=np.nan)
    drop_desc=""
    if cells:
        _,dd,ff=cells[0]; drop_desc=f"{dd}/{ff}"; mw=~((g.date.values==dd)&(g.filt.values==ff))
        ow,_,_=evaluate(t[mw],y[mw],dy[mw],freq)
    # aperture bright/faint by fitted linear model sign half
    trfull=trend_stats(t,y,dy); mod=trfull["_mod_lin"]
    ratio=g.aper02.values/np.where(np.abs(g.flux.values)>0,g.flux.values,np.nan)
    hi=mod>=np.median(mod); lo=~hi
    ar_hi=float(np.nanmedian(ratio[hi])); ar_lo=float(np.nanmedian(ratio[lo]))
    rows.append(dict(rid=int(rid),red_primary=bool(full0.red_primary),screen_pass=int(full0.screen_pass),P_best=float(full0.P_best),power=float(full0.power),amp=float(full0.amp),dchi2_lin=float(full0.dchi2_lin),dchi2_quad=float(full0.dchi2_quad),slope_span=float(full0.slope_span),
        p_scramble_power=p_pow,p_scramble_dchi2=p_dchi,
        flag_P=of["P_best"],flag_amp=of["amp"],flag_slope=of["slope_span"],flag_power=of["power"],flag_screen=of["screen_pass"],
        unc_P=ou["P_best"],unc_amp=ou["amp"],unc_slope=ou["slope_span"],unc_power=ou["power"],unc_screen=ou["screen_pass"],
        dropcell=drop_desc,drop_P=ow["P_best"],drop_amp=ow["amp"],drop_slope=ow["slope_span"],drop_power=ow["power"],drop_screen=ow["screen_pass"],
        aper_hi=ar_hi,aper_lo=ar_lo,aper_ratio_diff=abs(ar_hi-ar_lo)/max(abs(ar_lo),1e-9),**subs))
    print(f"vet rid={rid} p_pow={p_pow:.3f} p_dchi={p_dchi:.3f} flagP={of['P_best']} uncP={ou['P_best']} drop={drop_desc}",flush=True)
vet=pd.DataFrame(rows); vet.to_csv(f"{OUT}/vet_passers.csv",index=False)
print(vet.to_string(index=False),flush=True)
print("DONE03",flush=True)
