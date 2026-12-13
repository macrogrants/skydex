import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd, glob, re, collections
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_bulgepn"; os.makedirs(W,exist_ok=True)
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
d=pd.read_csv(f"{ROOT}/data/index/exposures_1054.csv"); d["date"]=d.start.str[:10]
p(f"exposures_1054 rows={len(d)} quality={d.quality.value_counts().to_dict()}")
p("date x filt:\n"+pd.crosstab(d.date,d.filt).to_string())
p(f"filt totals {d.filt.value_counts().to_dict()}")
p(f"ra_ref range {d.ra_ref.min():.3f}-{d.ra_ref.max():.3f} dec_ref {d.dec_ref.min():.3f}-{d.dec_ref.max():.3f}")
for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]:
    files=sorted(glob.glob(f"{ROOT}/work/bulge/cat/{f}/*.npz"))
    exps=sorted(set(os.path.basename(x).rsplit("_wfi",1)[0] for x in files))
    p(f"cat {f}: {len(files)} det-files {len(exps)} exposures; first={exps[:2]} last={exps[-2:] if exps else []}")
    if f in ("f106","f129","f158"):
        p(f"  files: "+", ".join(os.path.basename(x) for x in files))
# index pairing checks
def cen(poly):
    v=np.array(str(poly).split(),float).reshape(4,2); return v.mean(0)
def paircheck(fa,fb):
    try:
        a=pd.read_csv(f"{ROOT}/work/bulge/cat/index_{fa}.csv"); b=pd.read_csv(f"{ROOT}/work/bulge/cat/index_{fb}.csv")
    except Exception as e:
        p(f"pair {fa}-{fb}: no index {e}"); return
    p(f"index {fa}: {len(a)} cols={list(a.columns)} mjd {a.mjd.min():.1f}-{a.mjd.max():.1f}")
    p(f"index {fb}: {len(b)} cols={list(b.columns)} mjd {b.mjd.min():.1f}-{b.mjd.max():.1f}")
    ca=np.array([cen(x) for x in a.poly]); cb=np.array([cen(x) for x in b.poly])
    dd,j=cKDTree(cb*np.array([0.87,1.0])).query(ca*np.array([0.87,1.0]))
    ok=dd*3600<2.0
    p(f"pairing {fa}-{fb}: {int(ok.sum())}/{len(a)} det pointings <2arcsec")
    if ok.sum():
        sub=a[ok]; p(f"  paired {fa} exp dates approx mjd range {sub.mjd.min():.2f}-{sub.mjd.max():.2f} n_exp={sub.exp.nunique() if chr(101)+chr(120)+chr(112) in sub else chr(63)}")
    # sample npz keys / crowding
    for f,idx in [(fa,a),(fb,b)]:
        if len(idx):
            fn=str(idx.file.values[0]); z=np.load(fn); nn=z["nn_distance"] if "nn_distance" in z.files else np.array([])
            p(f"  sample {f} {os.path.basename(fn)} keys={z.files} n={len(nn)} nn_med={np.nanmedian(nn):.2f} nn_p10={np.nanpercentile(nn,10):.2f}" if len(nn) else f"  sample {f} keys={z.files}")
for fa,fb in [("f062","f184"),("f087","f213"),("f062","f213")]:
    paircheck(fa,fb)
# PN model colours incl heavy bulge reddening
bands={"f062":(480,730,620),"f087":(758,977,868),"f106":(927,1192,1060),"f129":(1130,1454,1293),"f146":(966,1934,1468),"f158":(1380,1774,1580),"f184":(1683,2004,1843),"f213":(1893,2380,2132)}
order=list(bands); piv={f:v[2]/1000 for f,v in bands.items()}
def planck(T,lam):
    x=14388.0/(lam*T); return lam**-3/np.expm1(x)
def cols(flux):
    m={f:-2.5*np.log10(max(flux[f],1e-300)) for f in order}
    pairs=[("f106","f158"),("f129","f158"),("f062","f184"),("f087","f213"),("f062","f158"),("f158","f184"),("f158","f213")]
    return {f"{a}-{b}":m[a]-m[b] for a,b in pairs}
lineboost={"lines0":{f:0 for f in order},"lines_weak":{"f062":0.05,"f087":0.01,"f106":0.03,"f129":0.05,"f146":0.03,"f158":0.01,"f184":0,"f213":0.01},"lines_mod":{"f062":0.20,"f087":0.03,"f106":0.10,"f129":0.15,"f146":0.08,"f158":0.02,"f184":0.01,"f213":0.03},"lines_strong":{"f062":0.40,"f087":0.05,"f106":0.20,"f129":0.30,"f146":0.15,"f158":0.03,"f184":0.02,"f213":0.08}}
rows=[]
for T in (30000,50000,100000,150000):
    base={f:planck(T,piv[f]) for f in order}
    for lname,lb in lineboost.items():
        if lname=="lines0": continue
        for ff in (0.0,0.5,1.0):
            for Td,d213 in ((None,0.0),(200,2.0)):
                for Av in (0,1,2,4,6,10,15):
                    fl={}
                    norm=base["f158"]
                    for f in order:
                        v=(base[f]*(1+lb[f])+ff*norm)
                        if Td: v+= (base["f213"]*(1+lb["f213"])+ff*norm)*d213*planck(Td,piv[f])/planck(Td,piv["f213"])
                        v*=10**(-0.4*Av*(piv[f]/0.55)**-1.7*0.83)
                        fl[f]=v
                    rows.append(dict(kind=f"PN T{T} {lname} ff{ff} dust{Td}_{d213} Av{Av}",Av=Av,T=T,flavour=f"{lname} ff{ff} dust{Td}_{d213}",**cols(fl)))
for T in (6000,15000,100000):
    base={f:planck(T,piv[f]) for f in order}
    for Av in (0,2,4,6,10,15):
        fl={f:base[f]*10**(-0.4*Av*(piv[f]/0.55)**-1.7*0.83) for f in order}
        rows.append(dict(kind=f"BB T{T} Av{Av}",Av=Av,T=T,flavour="star",**cols(fl)))
M=pd.DataFrame(rows); M.to_csv(f"{W}/model_colours_pn_bulge.csv",index=False)
p("\nPN model colours (T=50000, lines_mod ff=0.5 dustNone): by Av")
sub=M[(M.kind.str.contains("PN T50000 lines_mod ff0.5 dustNone"))]
for _,r in sub.iterrows(): p(f" Av={r.Av:g}: 106-158={r[chr(102)+chr(49)+chr(48)+chr(54)+chr(45)+chr(102)+chr(49)+chr(53)+chr(56)]:+.2f} 129-158={r[chr(102)+chr(49)+chr(50)+chr(57)+chr(45)+chr(102)+chr(49)+chr(53)+chr(56)]:+.2f} 062-184={r[chr(102)+chr(48)+chr(54)+chr(50)+chr(45)+chr(102)+chr(49)+chr(56)+chr(52)]:+.2f} 087-213={r[chr(102)+chr(48)+chr(56)+chr(55)+chr(45)+chr(102)+chr(50)+chr(49)+chr(51)]:+.2f}")
p("\nPN flavour ranges at Av=0 and Av=5 (T=50000 all flavours):")
for Av in (0,2,4,6,10):
    s=M[(M[chr(84)]==50000)&(M.kind.str.startswith("PN"))&(M.Av==Av)]
    if len(s):
        for c in ["f106-f158","f129-f158","f062-f184","f087-f213"]:
            p(f" Av={Av} {c}: {s[c].min():+.2f}..{s[c].max():+.2f}")
p("\nComparison BB colours Av=0/5:")
for _,r in M[M.kind.str.startswith("BB")].iterrows():
    if r.Av in (0,5): p(f" {r.kind}: 106-158={r[chr(102)+chr(49)+chr(48)+chr(54)+chr(45)+chr(102)+chr(49)+chr(53)+chr(56)]:+.2f} 062-184={r[chr(102)+chr(48)+chr(54)+chr(50)+chr(45)+chr(102)+chr(49)+chr(56)+chr(52)]:+.2f} 087-213={r[chr(102)+chr(48)+chr(56)+chr(55)+chr(45)+chr(102)+chr(50)+chr(49)+chr(51)]:+.2f}")
p("\nEXTINCTION DEGENERACY STATEMENT: bulge fields lie a few deg from GC; Av of order several to >10 with strong small-scale variation. Absolute blue colours (lmcpn LMC box) require Av<~3 for F106-F158<=-0.40 and Av<~1-2 for F062-F184<=-0.9 type cuts. True bulge-distance PNe are shifted redward by 0.15*Av in F106-F158 and 0.58*Av in F062-F184, i.e. into/through the reddened stellar locus. Model grid above quantifies this BEFORE any survivor count.")
open(f"{W}/stepzero_audit.txt","w").write("\n".join(L)+"\n"); print("wrote stepzero_audit.txt model_colours_pn_bulge.csv")
