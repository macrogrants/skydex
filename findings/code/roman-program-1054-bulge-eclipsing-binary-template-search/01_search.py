import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Stage A/A2 trigger + binned prescreen + exact EB template + gates 1-8 +
per-star scrambled FAP (gate 9), per RULES frozen 2026-12-13 (+A1).
Per-unit parts in work/muse_bulgeebnative/parts01/<unit>.csv (resumable).
Usage: 01_search.py [unit-glob]   (default f?_n2_wfi??)"""
import sys, glob, json, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eblib as E
ROOT=E.ROOT
WORK=os.path.join(ROOT,"work","muse_bulgeebnative")
PART=os.path.join(WORK,"parts01"); os.makedirs(PART,exist_ok=True)
SEED=20261213
COARSE_FREQS=np.linspace(1/0.21,1/0.03,200)

def trig_counts(f,e,t_h,seed):
    tr=E.trigger_block(f,e,t_h)
    n=len(f)
    pas=(tr["bestS"]>=8.5)&(tr["bestD"]>=0.08)&np.isfinite(tr["bestS"])
    a2=np.zeros(n,bool); nwin=np.zeros(n,int)
    for i in np.nonzero(pas)[0]:
        ch=E.a2_windows(tr,int(i),f.shape[1]); nwin[i]=len(ch); a2[i]=len(ch)>=2
    return tr,pas,a2,nwin

def process_unit(unit):
    out=os.path.join(PART,unit+".csv")
    if os.path.exists(out):
        print(unit,"skip (part exists)",flush=True); return
    U=E.load_unit(unit)
    f,e,t_h,t_day=U["f"],U["e"],U["t_h"],U["t_day"]
    n=len(f)
    tr,pas,a2,nwin=trig_counts(f,e,t_h,SEED)
    # inverted control
    tri,pasi,a2i,_=trig_counts(-f,e,t_h,SEED)
    # one per-star scrambled realization
    import zlib
    rng=np.random.default_rng([SEED,zlib.crc32(unit.encode())])
    perm=np.argsort(rng.random(f.shape),axis=1)
    fscr=np.take_along_axis(f,perm,axis=1)
    trs,passc,a2s,_=trig_counts(fscr,e,t_h,SEED)
    Tspan=float(t_day.max()-t_day.min())
    freqs=np.arange(1/E.P_MAX,1/E.P_MIN+1e-9,0.01/Tspan)
    idx=np.nonzero(a2)[0]
    rows=[]
    if len(idx):
        bb=E.binned_best(f[idx],e[idx],t_day,freqs)
        for ii,gi in enumerate(idx):
            rec=dict(unit=unit,star=int(U["selidx"][gi]),ra=float(U["ra"][gi]),dec=float(U["dec"][gi]),
                     mag=float(U["mag"][gi]),x=float(U["x"][gi]),y=float(U["y"][gi]),nn_arcsec=float(U["nn"][gi]),
                     sig=float(U["sig"][gi]),nbad=int(U["nbad"][gi]),trig_S=float(tr["bestS"][gi]),trig_depth=float(tr["bestD"][gi]),
                     trig_W=int(tr["bestW"][gi]),trig_J=int(tr["bestJ"][gi]),n_windows=int(nwin[gi]),
                     bin_snr=float(bb["snr"][ii]),bin_depth=float(bb["depth"][ii]),bin_P=float(bb["P"][ii]),
                     bin_width=int(bb["width_bins"][ii]),bin_start=int(bb["bin_start"][ii]),
                     exact_snr=np.nan,exact_depth=np.nan,P_best=np.nan,duty_best=np.nan,t0_off=np.nan,
                     depth2=np.nan,snr2=np.nan,n_in=np.nan,n_in2=np.nan,medz_in=np.nan,sine_range=np.nan,
                     snr_dropbest=np.nan,cdx=np.nan,cdy=np.nan,cdx_sig=np.nan,cdy_sig=np.nan,
                     n_events=np.nan,n_events_z3=np.nan,oe_d0=np.nan,oe_d1=np.nan,oe_sig0=np.nan,oe_sig1=np.nan,oe_ev0=np.nan,oe_ev1=np.nan,
                     P_claim=np.nan,eb_class="",depth_claim=np.nan,gates18=False,harm_ambig=False,alias_edge=False,
                     p_scr=np.nan,coarse_real=np.nan,pass_all=False,tier=("CLEAN" if U["mag"][gi]>=17.5 else "SATRISK"))
            if np.isfinite(bb["snr"][ii]) and bb["snr"][ii]>=8 and bb["depth"][ii]>=0.08:
                r=f[gi]; ee=e[gi]
                ex=E.exact_refit(t_day,r,ee,float(bb["P"][ii]))
                if np.isfinite(ex["snr"]):
                    for k in ("snr","depth","P","duty","t0_off","n_in"):
                        rec["exact_"+k if k=="snr" else ("exact_depth" if k=="depth" else k)]=ex[k]
                    # rename mapping above: exact_snr/exact_depth/P_best/duty_best/t0_off/n_in
                    rec["P_best"]=ex["P"]; rec["duty_best"]=ex["duty"]
                    if not (ex["snr"]>=10 and ex["depth"]>=0.10):
                        rows.append(rec); continue
                    st=E.fold_stats(t_day,r,ee,ex["P"],ex["t0_off"],ex["duty"]*ex["P"],dx=U["dx"][gi],dy=U["dy"][gi])
                    rec.update(depth2=st["depth2"],snr2=st["snr2"],n_in=st["n_in"],n_in2=st["n_in2"],medz_in=st["medz_in"],
                               sine_range=st["sine_range"],snr_dropbest=st["snr_dropbest"],cdx=st["cdx"],cdy=st["cdy"],
                               cdx_sig=st["cdx_sig"],cdy_sig=st["cdy_sig"])
                    ev=st["events"]; rec["n_events"]=len(ev); rec["n_events_z3"]=int(sum(1 for v in ev.values() if v["zmin"]<=-3))
                    for par,key in ((0,"0"),(1,"1")):
                        dv,sg,nn,nev=st["oe"][par]
                        rec[f"oe_d{key}"]=dv; rec[f"oe_sig{key}"]=sg; rec[f"oe_ev{key}"]=nev
                    # gates 1-8 at P_best
                    g1=ex["snr"]>=10; g2=ex["depth"]>=0.10; g3=(st["n_in"]>=3 and rec["n_events_z3"]>=2)
                    g4=np.isfinite(st["snr_dropbest"]) and st["snr_dropbest"]>=7
                    g5=(np.isfinite(st["medz_in"]) and st["medz_in"]<=-1.5) and (ex["duty"]<=0.30)
                    g7=np.isfinite(st["sine_range"]) and np.isfinite(st["depth"]) and st["sine_range"]<0.5*st["depth"]
                    gc=(np.isfinite(st["cdx_sig"]) and abs(st["cdx_sig"])<3 and np.isfinite(st["cdy_sig"]) and abs(st["cdy_sig"])<3)
                    # odd/even gate
                    d0,s0,ev0=st["oe"][0][0],st["oe"][0][1],st["oe"][0][3]
                    d1,s1,ev1=st["oe"][1][0],st["oe"][1][1],st["oe"][1][3]
                    if ev0>=2 and ev1>=2 and np.isfinite(d0) and np.isfinite(d1):
                        diffsig=abs(d0-d1)/np.sqrt(s0**2+s1**2) if (s0==s0 and s1==s1) else np.inf
                        ratio=(d1/d0) if d0>0 else np.nan
                        g6=(diffsig<=3) and np.isfinite(ratio) and (0.5<=ratio<=2.0)
                    else:
                        g6=True
                    gates18=bool(g1 and g2 and g3 and g4 and g5 and g7 and gc)
                    # EB2 test at 2P
                    st2=E.fold_stats(t_day,r,ee,2*ex["P"],ex["t0_off"],ex["duty"]*ex["P"],dx=U["dx"][gi],dy=U["dy"][gi])
                    eb2=bool(np.isfinite(st2["depth2"]) and st2["depth2"]>=0.05 and np.isfinite(st2["snr2"]) and st2["snr2"]>=3
                             and np.isfinite(st2["depth"]) and st2["depth"]>=0.10 and np.isfinite(st2["snr"]) and st2["snr"]>=10)
                    # harmonic ambiguity
                    sh,_,_,_=E._exact_at_P(t_day,r,ee,ex["P"]/2.0,ex["duty"]*ex["P"])
                    harm=bool((np.isfinite(sh) and sh>=0.9*ex["snr"]) or (np.isfinite(st2["snr"]) and st2["snr"]>=0.9*ex["snr"]))
                    rec["harm_ambig"]=harm
                    if gates18 and (g6 or eb2):
                        rec["gates18"]=True
                        if eb2:
                            rec["eb_class"]="EB2"; rec["P_claim"]=2*ex["P"]
                            rec["depth_claim"]=float(max(st2["depth"],st2["depth2"]))
                        else:
                            rec["eb_class"]="EB1"; rec["P_claim"]=ex["P"]; rec["depth_claim"]=float(ex["depth"])
                        rec["alias_edge"]=bool(abs(rec["P_claim"]/E.P_MIN-1)<0.02 or abs(rec["P_claim"]/E.P_MAX-1)<0.02 or
                                               abs(np.log(rec["P_claim"]/E.P_MIN))<0.02 or abs(np.log(rec["P_claim"]/E.P_MAX))<0.02)
                    # scrambled FAP for gates18 passers
                    if rec["gates18"]:
                        rngs=np.random.default_rng([SEED,zlib.crc32(unit.encode()),int(U["selidx"][gi])])
                        realc=E.binned_best(r[None,:],ee[None,:],t_day,COARSE_FREQS)["snr"][0]
                        rec["coarse_real"]=float(realc)
                        fsc=np.empty((199,len(r)))
                        for q in range(199): fsc[q]=r[rngs.permutation(len(r))]
                        sc=E.binned_best(fsc,np.tile(ee,(199,1)),t_day,COARSE_FREQS)["snr"]
                        rec["p_scr"]=float((1+int((sc>=realc).sum()))/200.0)
                        rec["pass_all"]=bool(rec["p_scr"]<=0.01)
            rows.append(rec)
    R=pd.DataFrame(rows)
    R.to_csv(out,index=False)
    meta=dict(unit=unit,n_sample=int(n),n_trig=int(pas.sum()),n_a2=int(a2.sum()),
              n_trig_inv=int(pasi.sum()),n_a2_inv=int(a2i.sum()),n_trig_scr=int(passc.sum()),n_a2_scr=int(a2s.sum()),
              n_binpass=int(((R.bin_snr>=8)&(R.bin_depth>=0.08)).sum()) if len(R) else 0,
              n_gates18=int(R.gates18.sum()) if len(R) else 0,n_passall=int(R.pass_all.sum()) if len(R) else 0)
    json.dump(meta,open(os.path.join(PART,unit+".json"),"w"),indent=1)
    print(unit,meta,flush=True)

def main():
    pat=sys.argv[1] if len(sys.argv)>1 else "f?_n2_wfi??"
    files=sorted(glob.glob(os.path.join(ROOT,"work","bulge","lc",pat+".npz")))
    units=[os.path.basename(f)[:-4] for f in files]
    print("units",len(units),flush=True)
    for u in units: process_unit(u)
    # concatenate
    parts=[pd.read_csv(os.path.join(PART,u+".csv")) for u in units if os.path.exists(os.path.join(PART,u+".csv"))]
    R=pd.concat(parts,ignore_index=True) if parts else pd.DataFrame()
    R.to_csv(os.path.join(WORK,"search.csv"),index=False)
    metas=[json.load(open(os.path.join(PART,u+".json"))) for u in units if os.path.exists(os.path.join(PART,u+".json"))]
    M=pd.DataFrame(metas); M.to_csv(os.path.join(WORK,"stage_counts01.csv"),index=False)
    lines=[]
    def P(s):
        print(s,flush=True); lines.append(str(s))
    if len(M):
        P(f"units={len(M)} sample_stars={int(M.n_sample.sum())}")
        P(f"trigger real={int(M.n_trig.sum())} inverted={int(M.n_trig_inv.sum())} scrambled1={int(M.n_trig_scr.sum())}")
        P(f"A2 real={int(M.n_a2.sum())} inverted={int(M.n_a2_inv.sum())} scrambled1={int(M.n_a2_scr.sum())}")
        P(f"binned pass={int(M.n_binpass.sum())} gates18={int(M.n_gates18.sum())} pass_all(+FAP)={int(M.n_passall.sum())}")
    if len(R):
        C=R[R.pass_all==True]
        P(f"pass_all rows={len(C)} EB1={int((C.eb_class=='EB1').sum())} EB2={int((C.eb_class=='EB2').sum())}")
        for tier,sub in C.groupby("tier"): P(f" tier {tier} n={len(sub)}")
        C.to_csv(os.path.join(WORK,"candidates.csv"),index=False)
    open(os.path.join(WORK,"summary01.txt"),"w").write("\n".join(lines)+"\n")

if __name__=="__main__": main()
