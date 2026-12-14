import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import csv, math, collections
ROOT="the project root"; W=ROOT+"/work/muse_lag2mapslmc/"
os.makedirs(W, exist_ok=True)
def shift(a,b):
    dra=(b[0]-a[0])*3600*math.cos(math.radians(a[1])); ddec=(b[1]-a[1])*3600
    return math.hypot(dra,ddec)
def load1018():
    rows=list(csv.DictReader(open(ROOT+"/data/index/exposures_1018.csv")))
    out=[]
    for r in rows:
        out.append(dict(prog="1018",exp=r["exp"],filt=r["filt"].lower(),mjd=float(r["mjd_mid"]),start=r["start"],exptime=float(r["exptime"]),ra=float(r["ra_ref"]),dec=float(r["dec_ref"]),roll=float(r["roll_ref"])))
    return sorted(out,key=lambda r:r["mjd"])
def load1006():
    rows=[r for r in csv.DictReader(open(ROOT+"/work/transients/followup/CT1_third_roman_visits.csv")) if r["prog"]=="1006"]
    out=[]
    for r in rows:
        out.append(dict(prog="1006",exp=r["exp"],filt=r["filt"].lower(),mjd=float(r["mjd_mid"]),start=r["start"],exptime=float(r["exptime"]),ra=float(r["ra_ref"]),dec=float(r["dec_ref"]),roll=float(r["roll_ref"])))
    return sorted(out,key=lambda r:r["mjd"])
def q(v,qs):
    s=sorted(v); return [round(float(s[min(len(s)-1,int(x*len(s)))]),3) for x in qs]
def lag_ok(rows,i,lag):
    """Check rule for predecessor rows[i] -> rows[i+lag]: same filter as pred,
    exptime within 2% of pred, every step gap <15 min, cumulative shift >60 arcsec."""
    if i+lag>=len(rows): return False,"beyond table",None,None,None,None
    pr=rows[i]; su=rows[i+lag]
    cum=shift((pr["ra"],pr["dec"]),(su["ra"],su["dec"]))
    step_gaps=[(rows[j+1]["mjd"]-rows[j]["mjd"])*1440.0 for j in range(i,i+lag)]
    step_shifts=[shift((rows[j]["ra"],rows[j]["dec"]),(rows[j+1]["ra"],rows[j+1]["dec"])) for j in range(i,i+lag)]
    dt=(su["mjd"]-pr["mjd"])*1440.0
    samef=(su["filt"]==pr["filt"]); eqx=abs(su["exptime"]-pr["exptime"])<=0.02*pr["exptime"]
    gaps_ok=all(0<g<15 for g in step_gaps)
    ok=bool(samef and eqx and gaps_ok and cum>60)
    reason="" if ok else "filt=%s eqx=%s gaps_ok=%s cum>60=%s"%(samef,eqx,gaps_ok,cum>60)
    return ok,reason,su,cum,dt,(step_gaps,step_shifts)
summary=[]; audit=[]
seq={}
for prog,rows in (("1006",load1006()),("1018",load1018())):
    seq[prog]=rows
    gaps=[(b["mjd"]-a["mjd"])*1440.0 for a,b in zip(rows,rows[1:])]
    shifts=[shift((a["ra"],a["dec"]),(b["ra"],b["dec"])) for a,b in zip(rows,rows[1:])]
    summary.append(f"PROG {prog} n_exp={len(rows)} dates {rows[0]['start']} .. {rows[-1]['start']} filters={dict(collections.Counter(r['filt'] for r in rows))} exptimes={dict(collections.Counter(r['exptime'] for r in rows))}")
    summary.append(f"  step gap_min pct[0,25,50,75,90,99]={q(gaps,[0,.25,.5,.75,.9,.99])} max={max(gaps):.1f}")
    summary.append(f"  step shift_arcsec pct[0,25,50,75,90,99]={q(shifts,[0,.25,.5,.75,.9,.99])} max={max(shifts):.1f}")
    for lag in (2,3):
        nok=0; ntot=0
        for i in range(len(rows)-lag):
            ok,reason,su,cum,dt,steps=lag_ok(rows,i,lag)
            ntot+=1
            if ok: nok+=1
        summary.append(f"  lag{lag} windows (all preds): {nok}/{ntot} pass same-filter eqx step-gap<15 cumshift>60")
# --- frozen 1006 pairs: exact lag-1 pairs from muse_lmcpersistencemap (read-only) ---
P=list(csv.DictReader(open(ROOT+"/work/muse_lmcpersistencemap/pairs_selected.csv")))
pairs1006=[p for p in P if p["grp"]=="1006"]
rows=seq["1006"]; idx={r["exp"]:i for i,r in enumerate(rows)}
assert len(pairs1006)==16, len(pairs1006)
for p in pairs1006:
    i=idx[p["pred_exp"]]
    assert rows[i+1]["exp"]==p["succ_exp"], (p, rows[i+1]["exp"])
    for lag in (2,3):
        ok,reason,su,cum,dt,steps=lag_ok(rows,i,lag)
        sg,ss=steps if steps else ([None]*lag,[None]*lag)
        audit.append(dict(prog="1006",pair_id=p["pair_id"],filt_pred=rows[i]["filt"],lag=lag,
            pred_exp=rows[i]["exp"],succ_exp=(su["exp"] if su else None),succ_filt=(su["filt"] if su else None),
            exptime_pred=rows[i]["exptime"],exptime_succ=(su["exptime"] if su else None),
            cum_shift_arcsec=cum,dt_from_pred_min=dt,
            step_gaps_min=";".join("%.3f"%g for g in sg),step_shifts_arcsec=";".join("%.2f"%s for s in ss),
            ok=bool(ok),reason=reason))
        summary.append(f"  1006 {p['pair_id']} lag{lag}: succ={su['exp'] if su else None} ok={ok} cum={cum:.1f} dt={dt:.2f}min steps_gaps={['%.2f'%g for g in sg]} steps_shift={['%.1f'%s for s in ss]} {reason}")
for lag in (2,3):
    qrows=[a for a in audit if a["lag"]==lag]
    summary.append(f"  FROZEN 1006 lag{lag}: {sum(a['ok'] for a in qrows)}/{len(qrows)} pass")
# --- 1018: all lag2/lag3 windows audited; expect 0 pass (within-epoch same pointing / long gaps / unequal exptime) ---
rows=seq["1018"]
gaps=[(b["mjd"]-a["mjd"])*1440.0 for a,b in zip(rows,rows[1:])]
shifts=[shift((a["ra"],a["dec"]),(b["ra"],b["dec"])) for a,b in zip(rows,rows[1:])]
segs=collections.defaultdict(list)
for r in rows: segs[r["exp"][:13]].append(r)
for k,v in sorted(segs.items()):
    summary.append(f"  1018 segment {k} n={len(v)} {v[0]['start']}..{v[-1]['start']} first-last shift={shift((v[0]['ra'],v[0]['dec']),(v[-1]['ra'],v[-1]['dec'])):.3f}arcsec roll {v[0]['roll']:.3f}->{v[-1]['roll']:.3f}")
summary.append("  1018 transitions step shift>60 or gap>60min:")
for a,b,g,s in zip(rows,rows[1:],gaps,shifts):
    if s>60 or g>60:
        summary.append(f"    {a['exp']} -> {b['exp']} gap={g:.2f}min shift={s:.1f}arcsec filt {a['filt']}->{b['filt']} expt {a['exptime']}->{b['exptime']}")
for lag in (2,3):
    nok=0
    for i in range(len(rows)-lag):
        ok,reason,su,cum,dt,steps=lag_ok(rows,i,lag)
        if ok: nok+=1
    summary.append(f"  1018 lag{lag} windows (all preds): {nok}/{len(rows)-lag} pass -- within-segment cum shifts ~1 arcsec (same pointing, excluded); separated windows cross the tile jump / 12-day gap and fail eqx or step-gap")
    # detail the separated-transition windows: preds within lag steps before a transition index
    tidx={r["exp"]:i for i,r in enumerate(rows)}
    specials=[]
    for base_exp in ("r0101801003001001216_0001","r0101801004001001001_0001","r0101802001001001001_0001"):
        j=tidx[base_exp]
        for i in range(max(0,j-lag),min(len(rows)-lag,j+1)):
            if any(a["prog"]=="1018" and a.get("pred_exp")==rows[i]["exp"] and a["lag"]==lag for a in audit): continue
            ok,reason,su,cum,dt,steps=lag_ok(rows,i,lag)
            if not any(s[2]==rows[i]["exp"] and s[3]==lag for s in specials):
                specials.append((rows[i]["exp"],lag,su["exp"] if su else None,ok,reason,round(cum,1) if cum else None))
    for sp in sorted(set(specials)):
        summary.append(f"    1018 transition window pred={sp[0]} lag{lag} succ={sp[2]} ok={sp[3]} cum={sp[5]} {sp[4]}")
        audit.append(dict(prog="1018",pair_id="1018_window",filt_pred="f146",lag=lag,pred_exp=sp[0],succ_exp=sp[2],
            succ_filt="f146",exptime_pred=None,exptime_succ=None,cum_shift_arcsec=sp[5],dt_from_pred_min=None,
            step_gaps_min="",step_shifts_arcsec="",ok=bool(sp[3]),reason=str(sp[4])))
with open(W+"pair_audit.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=list(audit[0].keys())); w.writeheader(); w.writerows(audit)
open(W+"audit_summary.txt","w").write("\n".join(summary)+"\n")
print("\n".join(summary))
print("AUDIT ROWS",len(audit))
