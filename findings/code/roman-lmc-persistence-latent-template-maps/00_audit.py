import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import csv, math, collections
ROOT="the project root"; W=ROOT+"/work/muse_lmcpersistencemap/"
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
summary=[]; selpairs=[]
for prog,rows in (("1018",load1018()),("1006",load1006())):
    gaps=[]; shifts=[]
    for a,b in zip(rows,rows[1:]):
        gaps.append((b["mjd"]-a["mjd"])*1440.0); shifts.append(shift((a["ra"],a["dec"]),(b["ra"],b["dec"])))
    summary.append(f"PROG {prog} n_exp={len(rows)} dates {rows[0]['start']} .. {rows[-1]['start']} filters={dict(collections.Counter(r['filt'] for r in rows))} exptimes={dict(collections.Counter(r['exptime'] for r in rows))}")
    summary.append(f"  gap_min pct[0,25,50,75,90,99]={q(gaps,[0,.25,.5,.75,.9,.99])} max={max(gaps):.1f}")
    summary.append(f"  shift_arcsec pct[0,25,50,75,90,99]={q(shifts,[0,.25,.5,.75,.9,.99])} max={max(shifts):.1f}")
    summary.append(f"  consecutive pairs shift>60: {sum(s>60 for s in shifts)}  shift>60&gap<15min: {sum(s>60 and g<15 for s,g in zip(shifts,gaps))}  same-filter-equal-exptime-shift>60-gap<15: ")
    nsel=0
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        if a["filt"]==b["filt"] and abs(b["exptime"]-a["exptime"])<=0.02*a["exptime"] and 0<gaps[i]<15 and shifts[i]>60: nsel+=1
    summary[-1]+=str(nsel)
    if prog=="1018":
        segs=collections.defaultdict(list)
        for r in rows: segs[r["exp"][:13]].append(r)
        for k,v in sorted(segs.items()):
            summary.append(f"  1018 segment {k} n={len(v)} {v[0]['start']}..{v[-1]['start']} first-last shift={shift((v[0]['ra'],v[0]['dec']),(v[-1]['ra'],v[-1]['dec'])):.3f}arcsec roll {v[0]['roll']:.3f}->{v[-1]['roll']:.3f}")
        summary.append("  1018 transitions shift>60 or gap>60min:")
        for a,b,g,s in zip(rows,rows[1:],gaps,shifts):
            if s>60 or g>60:
                summary.append(f"    {a['exp']} -> {b['exp']} gap={g:.2f}min shift={s:.1f}arcsec filt {a['filt']}->{b['filt']} expt {a['exptime']}->{b['exptime']} rolldiff={abs(b['roll']-a['roll']):.3f}deg")
        # frozen 1018 special pairs
        idx={r["exp"]:i for i,r in enumerate(rows)}
        a="r0101801003001001216_0001"; b="r0101801004001001001_0001"; c="r0101802001001001001_0001"
        assert a in idx and b in idx and c in idx, "1018 special exposures missing"
        ia,ib,ic=idx[a],idx[b],idx[c]
        assert ib==ia+1 and ic==ib+1
        selpairs.append(dict(grp="1018jump",rprog="1018",filt="f146",pred_exp=a,succ_exp=b,pair_id="1018jump",
            gap_min=(rows[ib]["mjd"]-rows[ia]["mjd"])*1440.0,shift_arcsec=shifts[ia],exptime_pred=rows[ia]["exptime"],exptime_succ=rows[ib]["exptime"]))
        selpairs.append(dict(grp="1018long",rprog="1018",filt="f146",pred_exp=b,succ_exp=c,pair_id="1018long",
            gap_min=(rows[ic]["mjd"]-rows[ib]["mjd"])*1440.0,shift_arcsec=shifts[ib],exptime_pred=rows[ib]["exptime"],exptime_succ=rows[ic]["exptime"]))
    if prog=="1006":
        # greedy non-overlapping separated lag-1 pairs per filter; earliest two per filter
        chosen={}; last_succ=-10; taken=collections.Counter()
        for i in range(1,len(rows)):
            if i-1<last_succ+1: continue
            f=rows[i]["filt"]
            if taken[f]>=2: continue
            if rows[i]["filt"]!=rows[i-1]["filt"]: continue
            if abs(rows[i]["exptime"]-rows[i-1]["exptime"])>0.02*rows[i-1]["exptime"]: continue
            if not (0<gaps[i-1]<15): continue
            if not (shifts[i-1]>60): continue
            taken[f]+=1; last_succ=i
            selpairs.append(dict(grp="1006",rprog="1006",filt=f,pred_exp=rows[i-1]["exp"],succ_exp=rows[i]["exp"],
                pair_id="1006_%s_pair%d"%(f,taken[f]),gap_min=gaps[i-1],shift_arcsec=shifts[i-1],
                exptime_pred=rows[i-1]["exptime"],exptime_succ=rows[i]["exptime"]))
        summary.append(f"  1006 selected separated lag-1 pairs (earliest two per filter): {dict(taken)}")
with open(W+"pairs_selected.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=list(selpairs[0].keys())); w.writeheader(); w.writerows(selpairs)
open(W+"audit_summary.txt","w").write("\n".join(summary)+"\n")
print("\n".join(summary))
print("SELECTED",len(selpairs))
for p in selpairs: print(p)
