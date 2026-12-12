import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time, numpy as np, asdf
sys.path.insert(0,"code"); sys.path.insert(0,"code/muse_cosmicrate")
from s3util import get
import detect_fast as dm
CHUNKS={
 "deepA":[("1084","r0108408002001001001_0001",list(range(1,10)),"F158"),("1084","r0108408002001001001_0002",list(range(10,19)),"F158")],
 "deepB":[("1084","r0108409001001001001_0001",list(range(10,19)),"F158"),("1084","r0108409001001001001_0002",list(range(1,10)),"F158")],
 "highA":[("1049","r0104903003001002001_0001",list(range(1,7)),"F158"),("1049","r0104903003001002001_0002",list(range(7,13)),"F158"),("1049","r0104903003001002001_0003",list(range(13,19)),"F158")],
 "highB":[("1049","r0104903003001002001_0004",list(range(1,7)),"F158"),("1049","r0104903003001002002_0001",list(range(7,13)),"F158"),("1049","r0104903003001002002_0002",list(range(13,19)),"F158")],
}
def load1(): return float(open("/proc/loadavg").read().split()[0])
def pack(cl):
    if not cl: return dict(y=np.array([],int),x=np.array([],int),npix=np.array([],int),sigN=np.array([]),sigB=np.array([]),nmr=np.array([]),s3=np.array([]),s5=np.array([]),dq_peak=np.array([],int),dq_any_jump=np.array([],int),pix_y=np.array([],int),pix_x=np.array([],int),pix_start=np.array([0],int))
    ys=[];xs=[];starts=[0]
    for c in cl: ys+=c["ys"]; xs+=c["xs"]; starts.append(len(ys))
    return dict(y=np.array([c["y"] for c in cl]),x=np.array([c["x"] for c in cl]),npix=np.array([c["npix"] for c in cl]),
      sigN=np.array([c["sigN"] for c in cl]),sigB=np.array([c["sigB"] for c in cl]),nmr=np.array([c["neigh_max_ratio"] for c in cl]),
      s3=np.array([c["sum3_ratio"] for c in cl]),s5=np.array([c["sum5_ratio"] for c in cl]),dq_peak=np.array([c["dq_peak"] for c in cl]),
      dq_any_jump=np.array([c["dq_any_jump"] for c in cl]),pix_y=np.array(ys,int),pix_x=np.array(xs,int),pix_start=np.array(starts,int))
def fetch(prog,exp,d,filt):
    key=f"roman/public/{prog}/L2/{exp}_wfi{d:02d}_{filt.lower()}_cal.asdf"
    url="https://stpubdata.s3.amazonaws.com/"+key
    try:
        with asdf.open(url) as af:
            r=af.tree["roman"]; sci=np.asarray(r["data"],dtype=np.float32); err=np.asarray(r["err"],dtype=np.float32); dq=np.asarray(r["dq"])
            exptime=float(r["meta"]["exposure"]["effective_exposure_time"])
        return sci,err,dq,exptime,"remote"
    except Exception as e:
        print("remote failed",key,type(e).__name__,str(e)[:200],"fallback full download",flush=True)
        dest="work/muse_cosmicrate/cal/tmp.asdf"
        if os.path.exists(dest): os.remove(dest)
        get(key,dest)
        with asdf.open(dest,memmap=True) as af:
            r=af.tree["roman"]; sci=np.asarray(r["data"],dtype=np.float32); err=np.asarray(r["err"],dtype=np.float32); dq=np.asarray(r["dq"])
            exptime=float(r["meta"]["exposure"]["effective_exposure_time"])
        os.remove(dest); return sci,err,dq,exptime,"full"
def main(chunk):
    todo=[]
    for prog,exp,dets,filt in CHUNKS[chunk]:
        for d in dets: todo.append((prog,exp,d,filt))
    for (prog,exp,d,filt) in todo:
        out=f"work/muse_cosmicrate/chunks/{chunk}_{prog}_{exp}_wfi{d:02d}.npz"
        if os.path.exists(out): print("skip",out,flush=True); continue
        L=load1()
        if L>=27: print("GATE load",L,"exit3",flush=True); sys.exit(3)
        t0=time.time(); sci,err,dq,exptime,mode=fetch(prog,exp,d,filt); tdl=time.time()-t0
        t1=time.time(); both=dm.detect_both(sci,err,dq); tp=time.time()-t1
        hw_y,hw_x=np.nonzero(((dq.astype(np.uint64)&(2048|4096))!=0)&np.isfinite(sci)&np.isfinite(err))
        dn_y,dn_x=np.nonzero(((dq.astype(np.uint64)&1)!=0)&np.isfinite(sci)&np.isfinite(err))
        data=dict(prog=prog,exp=exp,det=d,filt=filt,exptime=exptime,valid_count=both["valid_count"],mode=mode,
          n_real=len(both["real"]),n_inv=len(both["inv"]),dl_sec=tdl,parse_sec=tp,
          seed_y=both["seed_y"],seed_x=both["seed_x"],hw_y=hw_y.astype(np.int32),hw_x=hw_x.astype(np.int32),
          dn_y=dn_y.astype(np.int32),dn_x=dn_x.astype(np.int32))
        for pre,cl in [("r",both["real"]),("i",both["inv"])]:
            pk=pack(cl)
            for k,v in pk.items(): data[pre+"_"+k]=v
        np.savez_compressed(out,**data)
        print(f"done {chunk} {prog} {exp} wfi{d:02d} real={len(both[chr(114)+chr(101)+chr(97)+chr(108)])} inv={len(both[chr(105)+chr(110)+chr(118)])} fetch={tdl:.0f}s({mode}) detect={tp:.0f}s load={load1():.1f}",flush=True)
    print("CHUNK COMPLETE",chunk,flush=True)
if __name__=="__main__": main(sys.argv[1])
