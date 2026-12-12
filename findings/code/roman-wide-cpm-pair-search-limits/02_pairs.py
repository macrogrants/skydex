import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Pair matching at frozen RULES cuts (10-200 arcsec; dmu <= max(3*sigma_vec,6 mas/yr)) + controls.
# usage: 02_pairs.py [primary|bulk|secondary]
import csv, math, pathlib, random, statistics, sys
import numpy as np
from scipy.spatial import cKDTree
ROOT=pathlib.Path("the project root"); W=ROOT/"work/muse_widepairs"; T=W/"tables"
mode=sys.argv[1] if len(sys.argv)>1 else "primary"
fn={"primary":"primary_pool.csv","secondary":"secondary_pool.csv","bulk":"bulk_pool.csv"}[mode]
rows=list(csv.DictReader(open(T/fn)))
def fl(x):
    try: return float(x)
    except: return float('nan')
samples=sorted(set(r['sample'] for r in rows))
def xyz(ra,dec):
    a=np.radians(ra); d=np.radians(dec); return np.c_[np.cos(d)*np.cos(a),np.cos(d)*np.sin(a),np.sin(d)]
AS=1/3600.0
def find_pairs(ra,dec,pmra,pmdec,era,edec,label):
    # returns list of (i,j,sep,dmu,sigma_vec,threshold)
    u=xyz(ra,dec); tree=cKDTree(u)
    chord=2*math.sin(math.radians(200*AS)/2)
    cand=tree.query_pairs(chord,output_type='ndarray') if len(ra)>1 else np.empty((0,2),dtype=int)
    out=[]; ngeo=0
    if len(cand)==0: return out,0
    i=cand[:,0]; j=cand[:,1]
    dra=(ra[j]-ra[i])*np.cos(np.radians(0.5*(dec[i]+dec[j])))
    sep=np.hypot(dra,dec[j]-dec[i])*3600.0
    m=(sep>=10)&(sep<=200); ngeo=int(m.sum())
    i,j,sep=i[m],j[m],sep[m]
    dmu=np.hypot(pmra[j]-pmra[i],pmdec[j]-pmdec[i])
    sig=np.sqrt(era[i]**2+edec[i]**2+era[j]**2+edec[j]**2)
    thr=np.maximum(3*sig,6.0)
    ok=dmu<=thr
    out=[(int(i[k]),int(j[k]),float(sep[k]),float(dmu[k]),float(sig[k]),float(thr[k])) for k in np.where(ok)[0]]
    return out,ngeo
allpairs=[]; summary=[]
for s in samples:
    rs=[r for r in rows if r['sample']==s]
    n=len(rs)
    if n<2:
        summary.append(f"{s} [{mode}]: n={n} too few"); continue
    ra=np.array([fl(r['ra']) for r in rs]); dec=np.array([fl(r['dec']) for r in rs])
    pmra=np.array([fl(r['pmra']) for r in rs]); pmdec=np.array([fl(r['pmdec']) for r in rs])
    era=np.array([fl(r['err_ra']) for r in rs]); edec=np.array([fl(r['err_dec']) for r in rs])
    # missing-error substitution: sample median per axis (RULES sec2)
    for arr in (era,edec):
        med=float(np.nanmedian(arr)); arr[~np.isfinite(arr)]=med
    real,ngeo=find_pairs(ra,dec,pmra,pmdec,era,edec,s)
    # scrambled: permute (ra,dec) pairs among rows, 20 seeds (bulk: 5 seeds to bound cost, labelled)
    nscr=20 if mode!="bulk" else 5
    scr=[]
    for seed in range(nscr):
        rng=random.Random(1000+seed); perm=list(range(n)); rng.shuffle(perm)
        pra=ra[perm]; pdec=dec[perm]
        # positions permuted but attach to star index: find_pairs(i,j) with permuted coords for star i
        p,_=find_pairs(pra,pdec,pmra,pmdec,era,edec,s); scr.append(len(p))
    # A1 shifted trials: (b1) per-star random displacement 300-600 arcsec x10; (b2) cross-catalogue dec displacement (raw, ~2x unordered expectation)
    jit=[]
    for seed in range(10):
        rng=np.random.default_rng(5000+seed)
        ang=rng.uniform(0,2*np.pi,n); rad=rng.uniform(300,600,n)/3600.0
        jra=ra+(rad*np.cos(ang))/np.cos(np.radians(dec)); jdec=dec+rad*np.sin(ang)
        p,_=find_pairs(jra,jdec,pmra,pmdec,era,edec,s); jit.append(len(p))
    def cross_pairs(sh):
        # A original x B shifted by sh arcsec in dec; exclude same star
        uB=xyz(ra,dec+sh/3600.0); tree=cKDTree(uB); chord=2*math.sin(math.radians(200*AS)/2)
        lst=tree.query_ball_point(xyz(ra,dec),chord); cnt=0
        for a,bs in enumerate(lst):
            for b in bs:
                if b==a: continue
                dra=(ra[b]-ra[a])*math.cos(math.radians(dec[a])); sep=math.hypot(dra,dec[b]+sh/3600.0-dec[a])*3600
                if not (10<=sep<=200): continue
                dmu=math.hypot(pmra[b]-pmra[a],pmdec[b]-pmdec[a]); sg=math.sqrt(era[a]**2+edec[a]**2+era[b]**2+edec[b]**2)
                if dmu<=max(3*sg,6.0): cnt+=1
        return cnt
    cross=[cross_pairs(sh) for sh in (300,-300,600,-600)]
    sm=float(np.mean(scr)); ssd=float(np.std(scr,ddof=1)) if len(scr)>1 else 0.0
    excess=len(real)-sm; sig=(excess/ssd if ssd>0 else float('nan'))
    summary.append(f"{s} [{mode}]: n_stars={n} geometric_10-200arcsec={ngeo} REAL_pass={len(real)} scramble_x{nscr} mean={sm:.2f} sd={ssd:.2f} counts={scr} jitter300-600arcsec_x10={jit} (mean {np.mean(jit):.2f}) cross_dec_displaced(+300,-300,+600,-600,raw~2x)={cross} excess_over_scramble_mean={excess:.2f} ({sig:.2f} sd_of_scramble)")
    for (i,j,sep,dmu,sg,thr) in real:
        a,b=rs[i],rs[j]
        dmag=""
        try: dmag=f"{abs(fl(a['mag'])-fl(b['mag'])):.2f}"
        except: pass
        mu_mean=0.5*(math.hypot(fl(a['pmra']),fl(a['pmdec']))+math.hypot(fl(b['pmra']),fl(b['pmdec'])))
        downtier = (a.get('comp_flag') or b.get('comp_flag') or mode=="secondary")
        allpairs.append(dict(sample=s,pool_mode=mode,tier=("downtier" if downtier else "primary"),
            name_a=a['name'],ra_a=fl(a['ra']),dec_a=fl(a['dec']),t_a=fl(a['t_roman']),pmra_a=fl(a['pmra']),pmdec_a=fl(a['pmdec']),err_a_ra=fl(a['err_ra']),err_a_dec=fl(a['err_dec']),mag_band=a['mag_band'],mag_a=a['mag'],cls_a=a['cls'],status_a=a['status'],comp_flag_a=a.get('comp_flag',''),dist_pm_a=a['dist_pm'],
            name_b=b['name'],ra_b=fl(b['ra']),dec_b=fl(b['dec']),t_b=fl(b['t_roman']),pmra_b=fl(b['pmra']),pmdec_b=fl(b['pmdec']),err_b_ra=fl(b['err_ra']),err_b_dec=fl(b['err_dec']),mag_b=b['mag'],cls_b=b['cls'],status_b=b['status'],comp_flag_b=b.get('comp_flag',''),dist_pm_b=b['dist_pm'],
            sep_arcsec=round(sep,2),dmu_masyr=round(dmu,2),sigma_vec=round(sg,2),threshold=round(thr,2),mu_mean=round(mu_mean,1),dmag=dmag))
    print(summary[-1],flush=True)
fields=list(allpairs[0].keys()) if allpairs else ["sample","pool_mode","tier","name_a","ra_a","dec_a"]
with open(T/f"pairs_passing_{mode}.csv","w",newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(allpairs)
with open(T/f"pair_counts_{mode}.txt","w") as f: f.write("\n".join(summary)+"\n")
print("TOTAL passing",len(allpairs))
