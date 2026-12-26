# reads the 21-cm window of the 0002 product of every scan of the 7 key sets, the 4 'both' sets, the 7 partial sets, and 12 same-weeks southern controls
import pickle,io,json,time,re,os,sys,urllib.request
import numpy as np,h5py,hdf5plugin
sets,full,both,part,ordi,evf=pickle.load(open("out/sets.pkl","rb")); scan,rows=pickle.load(open("out/scan.pkl","rb"))
ctl=[s for s in ordi if 57507.5<s["mjd"]<57531 and -20<s["de"]<-5][:12]
class R(io.RawIOBase):
    def __init__(s,u):
        s.u=u; s.p=0; s.c={}; s.B=65536; q=urllib.request.Request(u,method="HEAD",headers={"User-Agent":"generic-astro-client/1.0"}); s.n=int(urllib.request.urlopen(q,timeout=60).headers["Content-Length"])
    def readable(s): return True
    def seekable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=[0,s.p,s.n][w]+o; return s.p
    def readinto(s,b):
        n=min(len(b),s.n-s.p)
        if n<=0: return 0
        i0,i1=s.p//s.B,(s.p+n-1)//s.B; miss=[i for i in range(i0,i1+1) if i not in s.c]
        if miss:
            a,z=miss[0]*s.B,min(s.n,(miss[-1]+1)*s.B)
            q=urllib.request.Request(s.u,headers={"User-Agent":"generic-astro-client/1.0","Range":f"bytes={a}-{z-1}"}); d=urllib.request.urlopen(q,timeout=180).read()
            for i in range(miss[0],miss[-1]+1): s.c[i]=d[(i-miss[0])*s.B:(i-miss[0]+1)*s.B]
        m=b"".join(s.c[i] for i in range(i0,i1+1)); o=s.p-i0*s.B; b[:n]=m[o:o+n]; s.p+=n; return n
os.makedirs("hi",exist_ok=True); todo=[]
for lab,S in(("full",full),("both",both),("part",part),("ctl",ctl)):
    for s in S:
        for j,k in enumerate(s["k"]): todo.append((lab,s["name"],j,k))
json.dump(todo,open("out/todo.json","w")); print(len(todo))
for lab,nm,j,k in todo:
    f=f"hi/{k[0]}_{k[1]}.npz"
    if os.path.exists(f): continue
    u=[x for x in scan[tuple(k)]["urls"]]
    if not u: print("no url",lab,nm,j,k,scan[tuple(k)]["name"]); continue
    try:
        h=h5py.File(R(u[0]),"r"); d=h["data"]; a=d.attrs; fr=float(a["fch1"])+np.arange(d.shape[-1])*float(a["foff"]); w=np.where(abs(fr-1420.4)<1.45)[0]
        x=np.asarray(d[:,0,w[0]:w[-1]+1],dtype="f8") if d.shape[0]<400 else np.asarray(d[:200,0,w[0]:w[-1]+1],dtype="f8")
        np.savez(f,f=fr[w[0]:w[-1]+1],s=np.median(x,0),src=str(a["source_name"]),dej=float(a["src_dej"]),raj=float(a["src_raj"]),t=float(a["tstart"]),url=u[0]); print("ok",lab,nm,j,x.shape,flush=True)
    except Exception as e: print("FAIL",lab,nm,j,repr(e)[:120],flush=True)
    time.sleep(0.4)
print("done")
