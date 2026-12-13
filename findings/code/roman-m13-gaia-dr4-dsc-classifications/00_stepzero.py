import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"work/muse_m13apclass"); os.makedirs(os.path.join(OUT,"results"),exist_ok=True)
L=[]
def p(s=""): print(s,flush=True); L.append(str(s))
CRA,CDEC=250.4218,36.4599; COSD=np.cos(np.radians(CDEC))
# novelty on disk (aggregates only)
import glob
hits=[]
for f in sorted(glob.glob(os.path.join(ROOT,"work","muse_*","RULES.md")))+sorted(glob.glob(os.path.join(ROOT,"code","muse_*","*.py"))):
    try: t=open(f,errors="ignore").read()
    except Exception: continue
    if "ap_class" in t and ("M13" in t or "1055" in t or "250.42" in t):
        hits.append(os.path.relpath(f,ROOT))
p(f"on-disk files mentioning both ap_class and M13/1055: {hits}")
for d in ["code/muse_m13apclass","work/muse_m13apclass","skydex/muse_m13apclass"]:
    p(f"own folder {d} exists={os.path.isdir(os.path.join(ROOT,d))}")
# Roman parent
cols=["sid","det","date","ra","dec","mag","r_arcmin","nn","sat_frac","both_dates","m_f062","m_f146","m_f158","m_f213","gaia_source_id","pm_member"]
st=pd.read_parquet(os.path.join(ROOT,"work/m13/results/startable.parquet"),columns=cols)
p(f"startable rows={len(st)} by date={st.groupby('date').size().to_dict()}")
d1=st[st["date"]==1]
for c in ["m_f062","m_f146","m_f158","m_f213","mag"]:
    p(f"date1 finite frac {c}={float(d1[c].notna().mean()):.4f}")
p(f"date1 r_arcmin quantiles {np.nanquantile(d1.r_arcmin,[0.5,0.9,0.99])} nn quantiles {np.nanquantile(d1.nn,[0.5,0.9,0.99])}")
p(f"date1 gaia_source_id(DR3) nonnull frac={float(d1.gaia_source_id.notna().mean()):.4f} pm_member values={d1.pm_member.value_counts(dropna=False).head(6).to_dict()}")
# gaiadr4m13 caches read-only: verify bulk values from cached cone (their frozen B1/B2)
G=pd.read_csv(os.path.join(ROOT,"work/muse_gaiadr4m13/raw/gaia_source_m13.csv"),dtype={"source_id":str})
p(f"gaiadr4m13 cached cone rows={len(G)} cols={list(G.columns)}")
for c in ["pmra","pmdec","pmra_error","pmdec_error","phot_g_mean_mag","ra","dec"]:
    G[c]=pd.to_numeric(G[c],errors="coerce")
G["r_arcmin"]=np.hypot((G.ra-CRA)*COSD,G.dec-CDEC)*60.0
B=G[np.isfinite(G.pmra)&np.isfinite(G.pmdec)&np.isfinite(G.pmra_error)&(G.phot_g_mean_mag<=20.5)&(G.r_arcmin<=15)]
bra=float(B.pmra.median()); bdec=float(B.pmdec.median())
res=np.column_stack([B.pmra.values-bra,B.pmdec.values-bdec]); s=1.4826*np.median(np.abs(res))
p(f"bulk recomputed from cache (check only): n={len(B)} pmra={bra:.3f} pmdec={bdec:.3f} pooledMAD={s:.3f} max(floor0.30)={max(s,0.30):.3f}")
p("frozen bulk used downstream = gaiadr4m13 (-3.142,-2.564), s=0.408 (disclosed pre-freeze)")
CL=pd.read_csv(os.path.join(ROOT,"work/muse_gaiadr4m13/results/dr4_cone_classified.csv"),dtype={"source_id":str})
p(f"classified cone rows={len(CL)} pm_verdict={CL.pm_verdict.value_counts(dropna=False).to_dict()}")
# known lists
for f in ["work/m13/ext/known_all.csv","work/m13/ext/simbad_field_0p75deg.csv"]:
    d=pd.read_csv(os.path.join(ROOT,f)); p(f"{f} rows={len(d)} cols={list(d.columns)}")
# unit sanity: Roman date1 rows carrying DR3 gaia_source_id vs DR3 field positions propagated 2016.0->2026.85
try:
    D=pd.read_csv(os.path.join(ROOT,"work/m13/ext/gaia_dr3_field.csv"),dtype={"source_id":str})
    for c in ["ra","dec","pmra","pmdec"]:
        if c in D.columns: D[c]=pd.to_numeric(D[c],errors="coerce")
    dmap={str(s):i for i,s in enumerate(D.source_id)}
    sub=d1[d1.gaia_source_id.notna()].copy()
    sub["di"]=[dmap.get(str(x),-1) for x in sub.gaia_source_id]
    sub=sub[sub.di>=0]
    if len(sub)>100:
        dra=D.ra.values[sub.di.values]; ddec=D.dec.values[sub.di.values]
        pmra=D.pmra.values[sub.di.values]; pmdec=D.pmdec.values[sub.di.values]; dt=10.85
        pra=dra+np.where(np.isfinite(pmra),pmra,0)*dt/3.6e6/np.cos(np.radians(ddec))
        pdec=ddec+np.where(np.isfinite(pmdec),pmdec,0)*dt/3.6e6
        sep=np.hypot((sub.ra.values-pra)*COSD,sub.dec.values-pdec)*3600.0
        p(f"unit sanity DR3id rows n={len(sub)} propagated sep median={np.median(sep):.3f}as frac<=0.3as={float((sep<=0.3).mean()):.3f} (expect median <<1as)")
        p(f"unit sanity known-pair-style check: sep units arcsec CONFIRMED if median<1 (57x bug would give ~17as)")
    else:
        p("unit sanity rows insufficient (NOT CHECKED)")
except Exception as e:
    p(f"unit sanity failed {e!r} NOT CHECKED")
open(os.path.join(OUT,"results","stepzero.txt"),"w").write("\n".join(L)+"\n")
print("STEPZERO DONE")
