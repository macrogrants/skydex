import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
# Step-zero ONLY: on-disk inventory + AGB/dust model colours. No box count taken here.
import numpy as np, pandas as pd, glob
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_bulgeagb"; os.makedirs(W,exist_ok=True)
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
d=pd.read_csv(f"{ROOT}/data/index/exposures_1054.csv"); d["date"]=d.start.str[:10]
p(f"exposures_1054 rows={len(d)}")
p("date x filt:\n"+pd.crosstab(d.date,d.filt).to_string())
p(f"filt totals {d.filt.value_counts().to_dict()}")
p(f"ra_ref {d.ra_ref.min():.3f}-{d.ra_ref.max():.3f} dec_ref {d.dec_ref.min():.3f}-{d.dec_ref.max():.3f}")
for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]:
    files=sorted(glob.glob(f"{ROOT}/work/bulge/cat/{f}/*.npz"))
    exps=sorted(set(os.path.basename(x).rsplit("_wfi",1)[0] for x in files))
    p(f"cat {f}: {len(files)} det-files {len(exps)} exposures")
    if f in ("f106","f129","f158"): p("  files: "+", ".join(os.path.basename(x) for x in files))
def cen(poly): return np.array(str(poly).split(),float).reshape(4,2).mean(0)
def paircheck(fa,fb):
    a=pd.read_csv(f"{ROOT}/work/bulge/cat/index_{fa}.csv"); b=pd.read_csv(f"{ROOT}/work/bulge/cat/index_{fb}.csv")
    ca=np.array([cen(x) for x in a.poly]); cb=np.array([cen(x) for x in b.poly])
    dd,j=cKDTree(cb*np.array([0.87,1.0])).query(ca*np.array([0.87,1.0])); ok=dd*3600<2.0
    p(f"pairing {fa}-{fb}: {int(ok.sum())}/{len(a)} det pointings <2arcsec; {fa} mjd {a.mjd.min():.1f}-{a.mjd.max():.1f}, {fb} mjd {b.mjd.min():.1f}-{b.mjd.max():.1f}")
for fa,fb in [("f062","f184"),("f087","f213")]: paircheck(fa,fb)
# --- AGB model colours: Planck star + dust-shell blackbody component + reddening ---
bands={"f062":620,"f087":868,"f106":1060,"f129":1293,"f146":1468,"f158":1580,"f184":1843,"f213":2132}
order=list(bands); piv={f:v/1000 for f,v in bands.items()}
def planck(T,lam):
    x=14388.0/(lam*T); return lam**-3/np.expm1(np.clip(x,None,500))
def mkcols(flux):
    m={f:-2.5*np.log10(max(flux[f],1e-300)) for f in order}
    return {f"{a}-{b}":m[a]-m[b] for a,b in [("f106","f158"),("f129","f158"),("f062","f184"),("f087","f213")]}
rows=[]
for Tstar in (2200,2800,3400,4000):
    base={f:planck(Tstar,piv[f]) for f in order}
    for Td in (500,800,1200):
        for fdust in (0.0,0.5,1.0,3.0,10.0):
            # dust component normalised at F213: fdust x star flux at F213
            for Av in (0,3,6,10,15):
                fl={}
                for f in order:
                    v=base[f]+fdust*base["f213"]*planck(Td,piv[f])/planck(Td,piv["f213"])
                    v*=10**(-0.4*Av*(piv[f]/0.55)**-1.7*0.83)
                    fl[f]=v
                rows.append(dict(kind=f"AGB T{Tstar} dust{Td} fdust{fdust} Av{Av}",Tstar=Tstar,Td=Td,fdust=fdust,Av=Av,**mkcols(fl)))
for T in (3500,4500,6000,9000):
    base={f:planck(T,piv[f]) for f in order}
    for Av in (0,3,6,10,15):
        fl={f:base[f]*10**(-0.4*Av*(piv[f]/0.55)**-1.7*0.83) for f in order}
        rows.append(dict(kind=f"BB T{T} Av{Av}",Tstar=T,Td=0,fdust=0,Av=Av,**mkcols(fl)))
M=pd.DataFrame(rows); M.to_csv(f"{W}/model_colours_agb_bulge.csv",index=False)
p("\nAGB model colours at Av=0 (Tstar rows, Td=800): 062-184 / 087-213 / 106-158 / 129-158")
for _,r in M[(M.kind.str.startswith("AGB"))&(M.Av==0)&(M.Td==800)].iterrows():
    p(f" {r.kind}: {r[chr(102)+chr(48)+chr(54)+chr(50)+chr(45)+chr(102)+chr(49)+chr(56)+chr(52)]:+.2f} {r[chr(102)+chr(48)+chr(56)+chr(55)+chr(45)+chr(102)+chr(50)+chr(49)+chr(51)]:+.2f} {r[chr(102)+chr(49)+chr(48)+chr(54)+chr(45)+chr(102)+chr(49)+chr(53)+chr(56)]:+.2f} {r[chr(102)+chr(49)+chr(50)+chr(57)+chr(45)+chr(102)+chr(49)+chr(53)+chr(56)]:+.2f}")
p("\nAGB ranges by Av (all Tstar/Td/fdust):")
for Av in (0,3,6,10,15):
    s=M[(M.kind.str.startswith("AGB"))&(M.Av==Av)]
    for c in ["f062-f184","f087-f213","f106-f158","f129-f158"]:
        p(f" Av={Av} {c}: {s[c].min():+.2f}..{s[c].max():+.2f} med {s[c].median():+.2f}")
p("\nComparison BB (dust-free stars):")
for _,r in M[M.kind.str.startswith("BB")].iterrows():
    p(f" {r.kind}: 062-184={r[chr(102)+chr(48)+chr(54)+chr(50)+chr(45)+chr(102)+chr(49)+chr(56)+chr(52)]:+.2f} 087-213={r[chr(102)+chr(48)+chr(56)+chr(55)+chr(45)+chr(102)+chr(50)+chr(49)+chr(51)]:+.2f} 106-158={r[chr(102)+chr(49)+chr(48)+chr(54)+chr(45)+chr(102)+chr(49)+chr(53)+chr(56)]:+.2f} 129-158={r[chr(102)+chr(49)+chr(50)+chr(57)+chr(45)+chr(102)+chr(49)+chr(53)+chr(56)]:+.2f}")
p("\nEXTINCTION/SATURATION STATEMENT: normal dust-free stars at Av>=6 reach 062-184 of several mag, overlapping dust AGB models; box alone cannot separate interstellar reddening from circumstellar dust. Bright bulge AGB tip (DM~14.5) is expected at m_ref well below 17.5 in these exposures (saturated/unreliable); unsaturated parent 17.5-25 therefore censuses only faint/heavily-obscured/foreground tail — stated limit, bright tier counted diagnostically only.")
open(f"{W}/stepzero_audit.txt","w").write("\n".join(L)+"\n"); print("wrote stepzero_audit.txt model_colours_agb_bulge.csv",flush=True)
