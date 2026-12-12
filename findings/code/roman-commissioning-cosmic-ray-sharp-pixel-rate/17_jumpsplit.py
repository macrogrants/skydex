import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, numpy as np, pandas as pd
files=sorted(glob.glob("work/muse_cosmicrate/chunks/*.npz"))
seedcnt={d:np.zeros((4088,4088),dtype=np.uint8) for d in range(1,19)}
dnucnt={d:np.zeros((4088,4088),dtype=np.uint8) for d in range(1,19)}
hwa={d:set() for d in range(1,19)}; data={}
for f in files:
    z=np.load(f); d=int(z["det"]); data[f]=z
    s=np.zeros((4088,4088),bool); s[z["seed_y"],z["seed_x"]]=True; seedcnt[d]+=s.astype(np.uint8)
    t=np.zeros((4088,4088),bool); t[z["dn_y"],z["dn_x"]]=True; dnucnt[d]+=t.astype(np.uint8)
    hwa[d].update(zip(z["hw_y"].tolist(),z["hw_x"].tolist()))
hotunion={}
for d in range(1,19):
    m=(seedcnt[d]>=3)|(dnucnt[d]>=3)
    if hwa[d]:
        yy=np.array([p[0] for p in hwa[d]]); xx=np.array([p[1] for p in hwa[d]]); m[yy,xx]=True
    hotunion[d]=m
def kept(z,prefix):
    d=int(z["det"]); hu=hotunion[d]; starts=z[prefix+"_pix_start"]; py=z[prefix+"_pix_y"]; px=z[prefix+"_pix_x"]; k=np.ones(len(z[prefix+"_y"]),bool)
    for i in range(len(k)):
        a,b=int(starts[i]),int(starts[i+1])
        if hu[py[a:b],px[a:b]].any(): k[i]=False
    return k
rows=[]
for f,z in data.items():
    prog=str(z["prog"])
    for prefix,lab in [("r","real"),("i","inv")]:
        k=kept(z,prefix); sig=z[prefix+"_sigN"][k]; jmp=z[prefix+"_dq_any_jump"][k]
        for lo,hi,nm in [(12,20,"12-20"),(20,40,"20-40"),(40,100,"40-100"),(100,1e18,">100")]:
            m=(sig>=lo)&(sig<hi); rows.append(dict(prog=prog,kind=lab,sigbin=nm,n=int(m.sum()),jump=int(jmp[m].sum())))
df=pd.DataFrame(rows); df.to_csv("work/muse_cosmicrate/jumpsplit.csv",index=False)
print(df.to_string())
for prog,g in df.groupby("prog"):
    for lab in ["real","inv"]:
        gg=g[g.kind==lab]; print(prog,lab,"total",int(gg.n.sum()),"jump",int(gg.jump.sum()),"frac",round(float(gg.jump.sum()/max(gg.n.sum(),1)),3))
print("net jump recovery: (jump_real-jump_inv)/(N_real-N_inv) per prog:")
for prog in ["1049","1084"]:
    g=df[df.prog==prog]; jr=int(g[g.kind=="real"].jump.sum()); ji=int(g[g.kind=="inv"].jump.sum()); nr=int(g[g.kind=="real"].n.sum()); ni=int(g[g.kind=="inv"].n.sum())
    print(prog, f"({jr}-{ji})/({nr}-{ni}) = {(jr-ji)/max(nr-ni,1):.3f}")
