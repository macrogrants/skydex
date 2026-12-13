import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, csv, json, itertools, os.path as op
OUT="work/muse_hotpix"; N=4088; NPIX=N*N
EXPS=[("E1","1084","F158","2026-10-14","r0108408002001001001_0001"),("E2","1084","F158","2026-10-29","r0108409001001001001_0001"),("E3","1084","F158","2026-12-01","r0108413002001002001_0001"),("E4","1049","F158","2026-10-24","r0104901001001002001_0001"),("E5","1049","F158","2026-11-12","r0104902002001002001_0001"),("E6","1049","F158","2026-12-08","r0104903003001002001_0001")]
SECFILT=[("1084","F184","r0108408001001002001_0001"),("1049","F062","r0104901001001001001_0001")]
EARLY=["E1","E4","E2"]; LATE=["E5","E3","E6"]; P1084=["E1","E2","E3"]; P1049=["E4","E5","E6"]
def load(det,tag_exp):
    tag,exp=tag_exp; return np.load(f"{OUT}/seeds/{tag}_{exp}_wfi{det:02d}.npz")
def keys_of(z,prefix=""):
    y=z["y"] if prefix=="" else z["yi"]; x=z["x"] if prefix=="" else z["xi"]; sig=z["sig"] if prefix=="" else z["sigi"]
    m=sig>=10; return (y[m].astype(np.int64)*N+x[m].astype(np.int64)), sig[m]
def seg_median(keys,sigs,uniq):
    order=np.argsort(keys,kind="stable"); ks=keys[order]; ss=sigs[order]
    idx=np.searchsorted(ks,uniq); idx2=np.searchsorted(ks,uniq,side="right")
    med=np.empty(len(uniq),dtype=np.float32)
    for i in range(len(uniq)): med[i]=np.median(ss[idx[i]:idx2[i]])
    return med
def prob_ge5(p):
    tot=0.0
    for r in (5,6):
        for comb in itertools.combinations(range(6),r):
            pr=1.0
            for i in range(6): pr*= p[i] if i in comb else (1-p[i])
            tot+=pr
    return tot
def main():
    rows=[]; crosstabs=[]
    pooled=dict(emp=0,hot=0,warm=0,anydq=0,hw=0,static_hw=0,static_hw_notemp=0,rtn=0,inv=0)
    for det in range(1,19):
        zs={tag:load(det,(tag,exp)) for tag,prog,filt,date,exp in EXPS}
        seed={}; seed_sig={}; loose_cnt={}
        allk=[]; alls=[]
        for tag,z in zs.items():
            k,s=keys_of(z); seed[tag]=k; allk.append(k); alls.append(s)
            seed_sig[tag]=s
            lk=z["y"].astype(np.int64)*N+z["x"].astype(np.int64); loose_cnt[tag]=lk
        allk=np.concatenate(allk); alls=np.concatenate(alls)
        uniq,cnts=np.unique(allk,return_counts=True)
        static_k=uniq[cnts>=5]
        med=seg_median(allk[alls>=0],alls,static_k) if len(static_k) else np.array([],dtype=np.float32)
        # seg_median over all seed10 entries:
        med=seg_median(allk,alls,static_k) if len(static_k) else med
        hot_k=static_k[med>=20]; warm_k=static_k[(med>=10)&(med<20)]
        # RTN: loose counts 2..4? seed10 2-4, loose>=2, loose<=4
        lk_all=np.concatenate(list(loose_cnt.values())); lu,lc=np.unique(lk_all,return_counts=True)
        n_loose_ge5=int((lc>=5).sum()); n_loose_ge4=int((lc>=4).sum()); n_loose_ge6=int((lc>=6).sum())
        lmap=dict(zip(lu.tolist(),lc.tolist(),strict=False)) if False else {int(k):int(v) for k,v in zip(lu,lc)}
        cand124=uniq[(cnts>=2)&(cnts<=4)]
        # sig ratio among loose: build per-pixel loose sig list for cand only via dict for those keys
        rtn=0
        if len(cand124):
            candset=set(cand124.tolist())
            sig_by={}
            for tag,z in zs.items():
                lk=z["y"].astype(np.int64)*N+z["x"].astype(np.int64); sg=z["sig"]
                for kk,ss in zip(lk.tolist(),sg.tolist()):
                    if kk in candset: sig_by.setdefault(kk,[]).append(ss)
            for kk in cand124.tolist():
                v=sig_by.get(kk,[])
                if len(v)>=2 and len(v)<=4 and max(v)/max(min(v),1e-9)>=3: rtn+=1
        # inverted persistent
        ik=[]; 
        for z in zs.values():
            k,s=keys_of(z,"i"); ik.append(k)
        ik=np.concatenate(ik) if ik else np.array([],dtype=np.int64)
        iu,ic=np.unique(ik,return_counts=True) if len(ik) else (np.array([]),np.array([]))
        inv_pers=int((ic>=5).sum())
        # DQ static
        dz=np.load(f"{OUT}/dq/dqstatic_wfi{det:02d}.npz")
        s_hot=dz["static_hot"]; s_warm=dz["static_warm"]; s_dnu=dz["static_dnu"]
        def at(mask,ks):
            if len(ks)==0: return np.zeros(0,dtype=bool)
            yy=(ks//N).astype(int); xx=(ks%N).astype(int); return mask[yy,xx]
        emp_any=np.zeros(len(static_k),dtype=bool) if len(static_k)==0 else (at(s_hot,static_k)|at(s_warm,static_k)|at(s_dnu,static_k))
        emp_hw=(at(s_hot,static_k)|at(s_warm,static_k)) if len(static_k) else np.zeros(0,dtype=bool)
        hw_mask=s_hot|s_warm; static_hw=int(hw_mask.sum())
        notemp_hw=int(static_hw - int(emp_hw.sum())) if len(static_k) else static_hw
        # time/program splits (seed>=2/3)
        def ge2(tags):
            a=set(seed[tags[0]].tolist()); b=set(seed[tags[1]].tolist()); c=set(seed[tags[2]].tolist())
            return (a&b)|(a&c)|(b&c)
        A=ge2(EARLY); B=ge2(LATE); C=ge2(P1084); D=ge2(P1049)
        p=[len(seed[t])/NPIX for t,_ ,_,_,_ in [(e[0],0,0,0,0) for e in EXPS]]
        p=[len(seed[e[0]])/NPIX for e in EXPS]
        rand_exp=prob_ge5(p)*NPIX
        dy=(static_k//N).astype(int) if len(static_k) else np.array([],dtype=int); dx=(static_k%N).astype(int) if len(static_k) else np.array([],dtype=int)
        np.savez_compressed(f"{OUT}/static_wfi{det:02d}.npz",y=dy,x=dx,medsig=med,hot=med>=20 if len(med) else np.zeros(0,dtype=bool))
        row=dict(det=det,n_static=int(len(static_k)),n_hot=int(len(hot_k)),n_warm=int(len(warm_k)),n_ge6=int((cnts>=6).sum()),n_ge4=int((cnts>=4).sum()),
                 n_loose_ge5=n_loose_ge5,n_loose_ge4=n_loose_ge4,n_loose_ge6=n_loose_ge6,frac_static=len(static_k)/NPIX,frac_hot=len(hot_k)/NPIX,frac_warm=len(warm_k)/NPIX,
                 dq_static_hot=int(s_hot.sum()),dq_static_warm=int(s_warm.sum()),dq_static_dnu=int(s_dnu.sum()),dq_static_hw=static_hw,
                 dq_frac_hot=float(s_hot.mean()),dq_frac_warm=float(s_warm.mean()),
                 rec_any=float(emp_any.mean()) if len(static_k) else 0.0,rec_hw=float(emp_hw.mean()) if len(static_k) else 0.0,
                 false_hw=float(notemp_hw/static_hw) if static_hw else 0.0,
                 n_rtn_like=int(rtn),n_inv_persistent=inv_pers,
                 early_n=len(A),late_n=len(B),early_late_overlap=len(A&B),prog1084_n=len(C),prog1049_n=len(D),prog_overlap=len(C&D),
                 rand_expected_ge5=float(rand_exp))
        rows.append(row)
        pooled["emp"]+=row["n_static"]; pooled["hot"]+=row["n_hot"]; pooled["warm"]+=row["n_warm"]; pooled["anydq"]+=int(emp_any.sum()); pooled["hw"]+=int(emp_hw.sum()); pooled["static_hw"]+=static_hw; pooled["static_hw_notemp"]+=notemp_hw; pooled["rtn"]+=rtn; pooled["inv"]+=inv_pers
        print(det,row,flush=True)
    with open(f"{OUT}/per_detector.csv","w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    # second filter
    sfrows=[]
    for prog,filt,exp in SECFILT:
        for det in (1,4,7,10,13,16):
            z=np.load(f"{OUT}/seeds/SF_{exp}_wfi{det:02d}.npz"); k,s=keys_of(z)
            st=np.load(f"{OUT}/static_wfi{det:02d}.npz"); sk=st["y"].astype(np.int64)*N+st["x"].astype(np.int64)
            frac=float(np.isin(sk,k).mean()) if len(sk) else 0.0
            sfrows.append(dict(prog=prog,filt=filt,det=det,n_static=len(sk),frac_seed_in_sf=frac))
    with open(f"{OUT}/second_filter.csv","w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(sfrows[0].keys())); w.writeheader(); w.writerows(sfrows)
    # E1 vs E6 jaccard HOT/WARM per det
    jac=[]
    for det in range(1,19):
        a=np.load(f"{OUT}/dq/mask_E1_wfi{det:02d}.npz"); b=np.load(f"{OUT}/dq/mask_E6_wfi{det:02d}.npz")
        r=dict(det=det)
        for bit in ("hot","warm","dnu"):
            u=int((a[bit]|b[bit]).sum()); i=int((a[bit]&b[bit]).sum()); r[bit+"_jaccard_E1E6"]=i/u if u else 0.0; r[bit+"_E1"]=int(a[bit].sum()); r[bit+"_E6"]=int(b[bit].sum())
        jac.append(r)
    with open(f"{OUT}/dq_jaccard_E1E6.csv","w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(jac[0].keys())); w.writeheader(); w.writerows(jac)
    summ=dict(pooled=pooled,rec_any=pooled["anydq"]/pooled["emp"] if pooled["emp"] else 0,rec_hw=pooled["hw"]/pooled["emp"] if pooled["emp"] else 0,false_hw=pooled["static_hw_notemp"]/pooled["static_hw"] if pooled["static_hw"] else 0)
    json.dump(summ,open(f"{OUT}/summary.json","w"),indent=1); print(summ)
if __name__=="__main__": main()
