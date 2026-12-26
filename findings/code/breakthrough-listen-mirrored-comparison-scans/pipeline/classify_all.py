# classify every scan whose label can be tied to a star. Variants of a header Dec, given the true Dec d:
#  ok      header = d
#  pack    sign put on the degrees only when packing (-D*10000 + MMSS): 100-seconds/100-minutes carry, header = -(D-1) - unpack(10000-MMSS)
#  degsign header = -D + M/60 + S/3600 (sign on the degrees only)
#  sign    header = -d (sign lost)
#  zero    0,0    raw: |dec|>90 (packed number not decoded)
import json,gzip,glob,re,sys,collections,math,pickle
import numpy as np
sys.path.insert(0,"code")
from offsets_hip import hip,sep,starpos; from unpack import fault
def degsign(d):
    a=abs(d); D=int(a); return -D+(a-D) if d<0 else d
def variants(d): return {"ok":d,"pack":fault(d),"degsign":degsign(d),"sign":-d}
def classify(ra,de,r,d,tol):
    if abs(ra)<1e-6 and abs(de)<1e-6: return "zero",None
    if abs(de)>90: return "raw",None
    best=min(((sep(ra,de,r,v),k) for k,v in variants(d).items() if (k in("ok","sign") or d<0)),key=lambda q:(q[0]>tol,["ok","pack","degsign","sign"].index(q[1]) if q[0]<=tol else 0,q[0]))
    o=sep(ra,de,r,d)
    return (best[1],best[0]) if best[0]<=tol else ("other",o)
def scans(d="cache/list_HDF5_filterbank"):
    # one compact row per scan and receiver (the first file listed, bldata copy preferred); keeps memory under 300 MB
    S={}; K=("ra","decl","mjd","center_freq","url")
    for f in sorted(glob.glob(d+"/*.gz")):
        for x in json.load(gzip.open(f)):
            if x["ra"] is None: continue
            k=(sys.intern(x["telescope"]),sys.intern(x["target"]),round(x["mjd"],3),round(x["center_freq"] or 0,-2)); o=S.get(k)
            if o is None or ("bldata" in x["url"] and "bldata" not in o[0]["url"]): S[k]=[{q:x[q] for q in K}]
    return S
if __name__=="__main__":
    S=scans(); C=collections.Counter(); R=[]
    for (t,n,m,f),L in S.items():
        g=re.fullmatch(r"(?i)B?_?HIP_?(\d+)[A-Z]{0,2}(_S|_R|_OFF)?",n)
        if not g or int(g[1]) not in hip: continue
        r,d=starpos(int(g[1]),m); x=L[0]; k,o=classify(x["ra"],x["decl"],r,d,2.0)
        suf=g[2] or ""
        C[(t,suf,"S" if d<0 else "N",k)]+=1
        R.append((t,n,m,f,int(g[1]),suf,x["ra"],x["decl"],r,d,k,o,x["url"]))
    pickle.dump(R,open("data/hip_scans.pkl","wb"))
    for k,v in sorted(C.items()): print(v,k)
    print("== primary-label scans that fit no variant")
    for q in sorted(R,key=lambda q:q[2]):
        if q[10]=="other" and q[5] in("","_S"): print("%s %s %.3f f%.0f hdr %.4f %.4f star %.4f %.4f off %.2f' %s"%(q[0],q[1],q[2],q[3],q[6],q[7],q[8],q[9],q[11],q[12].split("/")[-1][:75]))
