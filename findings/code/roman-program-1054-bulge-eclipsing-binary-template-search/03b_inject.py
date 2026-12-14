import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""EB injections through trigger+binned+exact gates 1-8 (RULES frozen 2026-12-13).
36 cells P x dp x duty x ds/dp, 20 stars/cell, 720 total, 3 fixed units."""
import sys, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eblib as E
ROOT=E.ROOT; WORK=os.path.join(ROOT,"work","muse_bulgeebnative")
SEED=20261213
CELLS=[]
for P in (0.06,0.12,0.18):
    for dp in (0.15,0.30,0.50):
        for duty in (0.06,0.15):
            for ratio in (0.0,0.5):
                CELLS.append((P,dp,duty,ratio))

def main():
    rows=[]
    for unit in ["f0_n2_wfi01","f2_n2_wfi09","f4_n2_wfi14"]:
        U=E.load_unit(unit)
        pos={int(s):i for i,s in enumerate(U["selidx"])}
        v=pd.read_csv(os.path.join(ROOT,"work","bulge","varindex",unit+".csv"))
        q=v[(v.sin_dchi<10)&(v.nbad<=2)&(v.nvis==10)].sort_values("star")
        # stride-sample 240 stars present in our clean selection
        cand=[int(s) for s in q.star.values if int(s) in pos]
        stride=max(1,len(cand)//240)
        chosen=cand[::stride][:240]
        idx=np.array([pos[s] for s in chosen])
        f0=U["f"][idx].copy(); e=U["e"][idx]; t_day=U["t_day"]; t_h=U["t_h"]
        meta=[]
        rng=np.random.default_rng([SEED,999])
        for i in range(len(chosen)):
            P,dp,duty,ratio=CELLS[i%36]
            ph0=rng.uniform(0,P)
            u=((t_day-ph0)/P)%1.0
            model=np.zeros_like(t_day)
            model[u<duty]-=dp
            c2=0.5+duty/2; d2=np.minimum(np.abs(u-c2),1-np.abs(u-c2))
            if ratio>0: model[d2<duty/2]-=dp*ratio
            f0[i]=(1.0+f0[i])*(1.0+model)-1.0
            meta.append((P,dp,duty,ratio))
        tr=E.trigger_block(f0,e,t_h)
        Tspan=float(t_day.max()-t_day.min())
        freqs=np.arange(1/E.P_MAX,1/E.P_MIN+1e-9,0.01/Tspan)
        bb=E.binned_best(f0,e,t_day,freqs)
        for i in range(len(chosen)):
            P,dp,duty,ratio=meta[i]
            rec=dict(unit=unit,star=int(chosen[i]),P_in=P,dp_in=dp,duty_in=duty,ratio_in=ratio,
                     bin_snr=float(bb["snr"][i]),P_rec=np.nan,P_claim=np.nan,rec=False,rec_harm=False,trig_S=float(tr["bestS"][i]))
            ch=E.a2_windows(tr,i,f0.shape[1])
            rec["n_windows"]=len(ch)
            if len(ch)>=2 and np.isfinite(bb["snr"][i]) and bb["snr"][i]>=8 and bb["depth"][i]>=0.08:
                r=f0[i]; ee=e[i]
                ex=E.exact_refit(t_day,r,ee,float(bb["P"][i]))
                if np.isfinite(ex["snr"]):
                    rec["P_rec"]=ex["P"]
                    if ex["snr"]>=10 and ex["depth"]>=0.10:
                        st=E.fold_stats(t_day,r,ee,ex["P"],ex["t0_off"],ex["duty"]*ex["P"],dx=U["dx"][idx[i]],dy=U["dy"][idx[i]])
                        ev=st["events"]; nz3=int(sum(1 for vv in ev.values() if vv["zmin"]<=-3))
                        g3=(st["n_in"]>=3 and nz3>=2)
                        g4=np.isfinite(st["snr_dropbest"]) and st["snr_dropbest"]>=7
                        g5=np.isfinite(st["medz_in"]) and st["medz_in"]<=-1.5
                        g7=np.isfinite(st["sine_range"]) and np.isfinite(st["depth"]) and st["sine_range"]<0.5*st["depth"]
                        gc=(np.isfinite(st["cdx_sig"]) and abs(st["cdx_sig"])<3 and np.isfinite(st["cdy_sig"]) and abs(st["cdy_sig"])<3)
                        d0,s0,ev0=st["oe"][0][0],st["oe"][0][1],st["oe"][0][3]
                        d1,s1,ev1=st["oe"][1][0],st["oe"][1][1],st["oe"][1][3]
                        if ev0>=2 and ev1>=2 and np.isfinite(d0) and np.isfinite(d1) and d0>0:
                            g6=(abs(d0-d1)/np.sqrt(s0**2+s1**2)<=3) and (0.5<=d1/d0<=2.0)
                        else: g6=True
                        st2=E.fold_stats(t_day,r,ee,2*ex["P"],ex["t0_off"],ex["duty"]*ex["P"],dx=U["dx"][idx[i]],dy=U["dy"][idx[i]])
                        eb2=bool(np.isfinite(st2["depth2"]) and st2["depth2"]>=0.05 and np.isfinite(st2["snr2"]) and st2["snr2"]>=3 and np.isfinite(st2["depth"]) and st2["depth"]>=0.10 and np.isfinite(st2["snr"]) and st2["snr"]>=10)
                        if g3 and g4 and g5 and g7 and gc and (g6 or eb2):
                            rec["P_claim"]=float(2*ex["P"] if eb2 else ex["P"])
                            if abs(rec["P_claim"]/P-1)<=0.03: rec["rec"]=True
                            elif abs(rec["P_claim"]/(2*P)-1)<=0.03 or abs(rec["P_claim"]/(P/2)-1)<=0.03: rec["rec_harm"]=True
            rows.append(rec)
        print(unit,"done rec",sum(r["rec"] for r in rows if r["unit"]==unit),"/",len(chosen),flush=True)
    I=pd.DataFrame(rows); I.to_csv(os.path.join(WORK,"injections.csv"),index=False)
    lines=[]
    for (P,dp,duty,ratio),sub in I.groupby(["P_in","dp_in","duty_in","ratio_in"]):
        lines.append(f"P={P} dp={dp} duty={duty} ds/dp={ratio} rec={int(sub.rec.sum())}/{len(sub)} harm={int(sub.rec_harm.sum())}")
    for P,sub in I.groupby("P_in"):
        lines.append(f"P_in={P} overall rec={int(sub.rec.sum())}/{len(sub)} harm={int(sub.rec_harm.sum())}")
    open(os.path.join(WORK,"summary_inject.txt"),"w").write("\n".join(lines)+"\n")
    print("\n".join(lines),flush=True)
if __name__=="__main__": main()
