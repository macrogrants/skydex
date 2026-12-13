import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# muse_lmcwdseq frozen selection (RULES 2026-12-13 15:59 UTC). Box T primary,
# Box O diagnostic. Controls sec.4. Catalogue-level only; no pixel reads here.
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_lmcwdseq"); R=os.path.join(W,"results"); os.makedirs(R,exist_ok=True)
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
df=pd.read_parquet(os.path.join(ROOT,"work/muse_lmcrgb/matched_all.parquet"))
p(f"parent matched_all rows={len(df)}")
common=df["common"].values.astype(bool)
valid=common&(df.n1.values>=150)&(df.n2.values>=450)
finite=np.isfinite(df.m_f062.values)&np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)
sn10=(df.sn_f062.values>=10)&(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)
sharpok=(df.sharp.values>=0.35)&(df.sharp.values<=1.10)
extok=(df.ext.values<0.5)
satok=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
clean=valid&finite&sn10&sharpok&extok&satok
p(f"cutflow matched={len(df)} common={int(common.sum())} valid={int(valid.sum())} finite4={int((valid&finite).sum())} sn10={int((valid&finite&sn10).sum())} sharp={int((valid&finite&sn10&sharpok).sum())} ext<0.5={int((valid&finite&sn10&sharpok&extok).sum())} sat={int((valid&finite&sn10&sharpok&extok&satok).sum())} CLEAN={int(clean.sum())}")
p(f"clean ext>=0.5-except-ext gauge parent={int((valid&finite&sn10&sharpok&satok&~extok).sum())}")
m=df.m_f158.values; c106=df.c106_158.values; c062=df.c062_158.values; c129=df.c129_158.values
def inbox(maglo,maghi,c106lo=-0.95,c106hi=-0.20,c062lo=-2.10,c062hi=0.30,c129lo=-0.55,c129hi=-0.05,shift=0.0,mask=None):
    sel=(m>=maglo)&(m<=maghi)&(c106>=c106lo+shift)&(c106<=c106hi+shift)&(c062>=c062lo)&(c062<=c062hi)&(c129>=c129lo)&(c129<=c129hi)
    return sel if mask is None else sel&mask
rows=[]
def cnt(label,sel,mask=None):
    mm=clean if mask is None else mask
    n=int((sel&mm).sum()); rows.append(dict(label=label,n=n)); p(f" COUNT {label}: {n}"); return n
# Box T and Box O real
cnt("BoxT_real_clean_[27.5,34]",inbox(27.5,34.0))
cnt("BoxO_real_clean_[23,24]",inbox(23.0,24.0))
# raw non-clean BoxT mag range
rawT=(m>=27.5)&(m<=34.0)
p(f" RAW m158 in [27.5,34] all rows={int(rawT.sum())} finite158={int((rawT&np.isfinite(m)).sum())}")
for lo,hi in [(24,26),(26,27.5),(27.5,34)]:
    p(f" RAW m158 [{lo},{hi}] all={int(((m>=lo)&(m<=hi)).sum())} sn10finite4={int(((m>=lo)&(m<=hi)&finite&sn10).sum())}")
# single-band 1018
if "mean1018" in df:
    mm1018=df.mean1018.values; fin=np.isfinite(mm1018)
    nT=int(np.sum(fin&(mm1018>=27.5)&(mm1018<=34.0)))
    p(f" SINGLE-BAND 1018 mean1018 in [27.5,34]: {nT} (finite mean1018 rows={int(fin.sum())}, max finite mean1018={np.nanmax(mm1018):.2f})")
    rows.append(dict(label="singleband1018_[27.5,34]",n=nT))
    for lo,hi in [(23,24),(24,26),(26,27.5)]:
        rows.append(dict(label=f"singleband1018_[{lo},{hi}]",n=int(np.sum(fin&(mm1018>=lo)&(mm1018<=hi)))))
# colour shifts
for sh in [0.3,-0.3,0.7,-0.7]:
    cnt(f"BoxT_shiftC106{sh:+.1f}",inbox(27.5,34.0,shift=sh))
    cnt(f"BoxO_shiftC106{sh:+.1f}",inbox(23.0,24.0,shift=sh))
# magnitude-shifted (same colours)
for lo,hi in [(21,23),(23,24),(24,26),(26,27.5)]:
    cnt(f"magshift_[{lo},{hi}]_WDcolours",inbox(float(lo),float(hi)))
# also 18-21 parent context
cnt("magshift_[18,21]_WDcolours",inbox(18.0,21.0))
# red mirror
def redmirror(maglo,maghi,mask=None):
    sel=(m>=maglo)&(m<=maghi)&(c106>=0.20)&(c106<=0.95)&(c062>=-0.30)&(c062<=2.10)&(c129>=0.05)&(c129<=0.55)
    return sel if mask is None else sel&mask
cnt("BoxT_redmirror",redmirror(27.5,34.0))
cnt("BoxO_redmirror",redmirror(23.0,24.0))
# scramble C106 independently within BoxO mag tier (clean, 23-24), seed 20261213, 20 perms
rng=np.random.default_rng(20261213)
tiermask=clean&(m>=23.0)&(m<=24.0)
idx=np.where(tiermask)[0]
if len(idx)>0:
    c106_t=c106[idx]; c062_t=c062[idx]; c129_t=c129[idx]
    base=np.sum((c106_t>=-0.95)&(c106_t<=-0.20)&(c062_t>=-2.10)&(c062_t<=0.30)&(c129_t>=-0.55)&(c129_t<=-0.05))
    sc=[]
    for i in range(20):
        perm=rng.permutation(c106_t)
        sc.append(int(np.sum((perm>=-0.95)&(perm<=-0.20)&(c062_t>=-2.10)&(c062_t<=0.30)&(c129_t>=-0.55)&(c129_t<=-0.05))))
    p(f" SCRAMBLE BoxO tier n={len(idx)} base={int(base)} perm_mean={np.mean(sc):.1f} perm_min={min(sc)} perm_max={max(sc)} perms={sc}")
    rows.append(dict(label="scramble_BoxO_mean",n=float(np.mean(sc))))
    # BoxT tier scramble if non-empty
tbody=np.where(clean&(m>=27.5)&(m<=34.0))[0]
p(f" BoxT-tier clean n={len(tbody)} (scramble n/a if 0)")
# extended gauge
extmask=valid&finite&sn10&sharpok&satok&(df.ext.values>=0.5)
cnt("BoxO_extgauge_ext>=0.5",inbox(23.0,24.0),mask=extmask)
cnt("BoxT_extgauge_ext>=0.5",inbox(27.5,34.0),mask=extmask)
pd.DataFrame(rows).to_csv(os.path.join(R,"counts.csv"),index=False)
# per-candidate tables: BoxT (all) and BoxO (all clean passers)
cols=[c for c in ["det","sid","ra","dec","m_f158","m_f106","m_f062","m_f129","c106_158","c062_158","c129_158","sn_f158","sn_f106","sn_f062","sn_f129","nn","sharp","ext","sat1","sat2","mean1018"] if c in df.columns]
selT=clean&inbox(27.5,34.0); selO=clean&inbox(23.0,24.0)
colsT=list(cols)
t=df[selT][colsT].copy() if colsT else df[selT]
o=df[selO][colsT].copy() if colsT else df[selO]
t.to_csv(os.path.join(R,"boxT_passers.csv"),index=False)
o.to_csv(os.path.join(R,"boxO_passers.csv"),index=False)
p(f"PASSERS BoxT={len(t)} BoxO={len(o)}")
if len(o):
    p(f" BoxO mag range {o.m_f158.min():.2f}-{o.m_f158.max():.2f} nn>=1arcsec: {int((o.nn>=1.0).sum())}/{len(o)} nn median={o.nn.median():.3f}")
    p(f" BoxO c106 median={o.c106_158.median():.3f} c062 median={o.c062_158.median():.3f}")
    # per-mag sub-bins
    for lo in [23.0,23.5]:
        p(f"  BoxO m158 {lo}-{lo+0.5}: {int(((o.m_f158>=lo)&(o.m_f158<lo+0.5)).sum())}")
# depth statement numeric: faintest S/N10 clean mag
p(f" clean max m_f158={np.nanmax(m[clean]):.3f} clean n m158>24: {int((clean&(m>24)).sum())} m158 24-24.5 sn10clean: {int((clean&(m>=24)&(m<24.5)).sum())}")
open(os.path.join(R,"select_summary.txt"),"w").write("\n".join(L)+"\n")
print("DONE01 select")
