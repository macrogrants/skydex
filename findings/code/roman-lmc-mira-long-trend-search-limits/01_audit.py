import os
os.environ.setdefault("OMP_NUM_THREADS","1")
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1")
os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"work/muse_lmcmira")
os.makedirs(OUT,exist_ok=True)
lines=[]
def p(s):
    s=str(s); print(s,flush=True); lines.append(s)
e_all=pd.read_csv(os.path.join(ROOT,"data/index/exposures_1018.csv"))
e=e_all[(e_all.ra_ref>79)&(e_all.ra_ref<82)].copy()
e["date"]=np.where(e.exp.str.startswith("r0101801003001"),0,1)
for d,g in e.groupby("date"):
    g=g.sort_values("mjd_mid")
    p("1018 date%d n=%d filt=%s mjd %.5f..%.5f span_d=%.4f span_h=%.2f medcad_s=%.1f first_start=%s last_start=%s" % (d,len(g),sorted(g.filt.unique()),g.mjd_mid.min(),g.mjd_mid.max(),g.mjd_mid.max()-g.mjd_mid.min(),(g.mjd_mid.max()-g.mjd_mid.min())*24,np.median(np.diff(g.mjd_mid.values))*86400,g.start.iloc[0],g.start.iloc[-1]))
p("1018 filtered rows %d all rows %d" % (len(e),len(e_all)))
a=e[e.date==0].sort_values("mjd_mid"); b=e[e.date==1].sort_values("mjd_mid")
p("1018 Amedian %.5f Bmedian %.5f A-B mediansep_d=%.3f Bstart-Aend_d=%.3f fullspan_d=%.3f" % (a.mjd_mid.median(),b.mjd_mid.median(),b.mjd_mid.median()-a.mjd_mid.median(),b.mjd_mid.min()-a.mjd_mid.max(),e.mjd_mid.max()-e.mjd_mid.min()))
try:
    v=pd.read_csv(os.path.join(ROOT,"work/transients/followup/CT1_third_roman_visits.csv"))
    p("visitindex cols=%s" % (list(v.columns),))
    v6=v[v.program==1006]
    p("1006 rows in visitindex %d" % len(v6))
    expcol=v.columns[2]
    v6=v6[v6[expcol].astype(str).str.startswith("r0100601001")]
    p("1006 visit01001 rows %d" % len(v6))
    if len(v6):
        p(v6.head(3).to_string())
        for c in ["mjd_mid","filt","start"]:
            if c in v6.columns: p("1006 col %s nuniq=%d min=%s max=%s" % (c,v6[c].nunique(),v6[c].min(),v6[c].max()))
except Exception as ex:
    p("1006 visitindex failed %r" % (ex,))
tot0=tot1=both=0
for det in ["wfi%02d"%i for i in range(1,19)]:
    r0=pd.read_parquet(os.path.join(ROOT,"work/lmc/lc/%s_d0_ref.parquet"%det))
    r1=pd.read_parquet(os.path.join(ROOT,"work/lmc/lc/%s_d1_ref.parquet"%det))
    inter=len(set(r0.sid)&set(r1.sid)); tot0+=len(r0); tot1+=len(r1); both+=inter
    p("%s d0=%d d1=%d sid_inter=%d cols=%s" % (det,len(r0),len(r1),inter,list(r0.columns)))
p("TOTAL d0=%d d1=%d sid_inter=%d" % (tot0,tot1,both))
for d in [0,1]:
    inf=pd.read_csv(os.path.join(ROOT,"work/lmc/lc/wfi01_d%d_exposures.csv"%d))
    p("wfi01 d%d exposures shape=%s cols=%s" % (d,inf.shape,list(inf.columns)))
    p(inf.head(2).to_string())
c=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/colors.parquet"),columns=["det","sid","m_f146","n_f146","m_f062","m_f158","sn_f146"])
p("colors rows=%d n_f146=%s m_f146finite=%d both062_158=%d" % (len(c),c.n_f146.value_counts(dropna=False).sort_index().to_dict(),int(np.isfinite(c.m_f146).sum()),int((np.isfinite(c.m_f062)&np.isfinite(c.m_f158)).sum())))
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
lpv=ext[ext.vtype.astype(str).str.contains("lpv|LPV|Mira",case=False,na=False)]
p("ext LPVish %d" % len(lpv))
p(lpv.groupby(["cat","vtype"]).size().sort_values(ascending=False).head(15).to_string())
p("LPV period finite %d quantiles %s" % (int(np.isfinite(lpv.period).sum()), np.nanquantile(lpv.period,[0,.25,.5,.75,1]) if np.isfinite(lpv.period).any() else None))
open(os.path.join(OUT,"audit.txt"),"w").write("\n".join(lines)+"\n")
