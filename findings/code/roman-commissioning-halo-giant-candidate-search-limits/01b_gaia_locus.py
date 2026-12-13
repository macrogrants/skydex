import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd, pyarrow.parquet as pq, json
from scipy.spatial import cKDTree
EE={"f062":0.80,"f087":0.79,"f106":0.78,"f129":0.71,"f158":0.62,"f184":0.52}
def mag(f,ee):
    f=np.asarray(f,float)*ee; out=np.full(len(f),np.nan); ok=np.isfinite(f)&(f>0); out[ok]=31.4-2.5*np.log10(f[ok]); return out
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
calib=json.load(open("work/muse_bluecompact/calib.json"))
for prog,filters in [(1062,["f062","f087","f106","f129","f158","f184"]),(1084,["f087","f106","f129","f158","f184"]),(1049,["f062","f158"])]:
    prog=str(prog)
    try: g=pd.read_csv(f"work/muse_metalpoorstars/gaia_box_{prog}.csv")
    except Exception as e: print(prog,"gaia box missing",e); continue
    print("\n===",prog,"gaia rows",len(g), list(g.columns))
    cols=["ra","dec","cell"]
    for f in filters: cols+=[f"f_{f}",f"e_{f}",f"ext_{f}",f"r50_{f}",f"fwhm_{f}",f"ndates_{f}",f"t0_{f}"]
    d=pq.read_table(f"work/muse_bluecompact/sample_{prog}.parquet",columns=cols).to_pandas()
    for f in filters:
        d[f"m_{f}"]=mag(d[f"f_{f}"].values,EE[f]); d[f"sn_{f}"]=d[f"f_{f}"].values/d[f"e_{f}"].values
    rs=calib[prog]["f158"]["r50"]
    m=(d.m_f158>=18)&(d.m_f158<24)&(d.ext_f158<0.5)&(d.r50_f158>=0.5*rs)&(d.r50_f158<=1.6*rs)
    for f in filters: m&=d[f"sn_{f}"]>=10
    s=d[m].copy(); print("bright point faintlimit24 n",len(s))
    # median epoch propagate Gaia
    med=np.nanmedian(s.t0_f158.values); dt=(med-57388.5)/365.25
    gra=g.ra.values+(np.nan_to_num(g.pmra.values)*dt/3.6e6)/np.cos(np.radians(g.dec.values)); gdec=g.dec.values+np.nan_to_num(g.pmdec.values)*dt/3.6e6
    tree=cKDTree(sph(gra,gdec)); dist,idx=tree.query(sph(s.ra.values,s.dec.values),k=1); sep=dist*206265
    gg=g.iloc[idx].reset_index(drop=True); hit=sep<2.0
    s=s[hit].copy(); gg=gg[hit].copy(); print("matched<2as",len(s))
    for c,src in [("G","phot_g_mean_mag"),("plx","parallax"),("plxerr","parallax_error"),("pmra","pmra"),("pmdec","pmdec"),("bp_rp",None)]:
        if src: s[c]=gg[src].values
    s["bp_rp"]=gg.phot_bp_mean_mag.values-gg.phot_rp_mean_mag.values
    with np.errstate(invalid="ignore",divide="ignore"): s["MG"]=s.G+5*np.log10(s.plx/1000)+5
    s["plxsn"]=s.plx/s.plxerr
    giant=s[(s.plxsn>=3)&(s.MG>=-2.5)&(s.MG<=2.5)]
    dwarf=s[(s.plxsn>=3)&(s.MG>=6)&(s.MG<=12)]
    subg=s[(s.plxsn>=3)&(s.MG>2.5)&(s.MG<6)]
    print(f"plxsn>=3 giant MG[-2.5,2.5] n={len(giant)} dwarf[6,12] n={len(dwarf)} subgiant-ish(2.5,6) n={len(subg)}")
    for name,ss in [("GIANT",giant),("DWARF",dwarf),("SUBG",subg)]:
        if len(ss)<3: print(name,"too few"); continue
        print(f"--{name} n={len(ss)} MG med{ss.MG.median():.2f} BP-RP med{ss.bp_rp.median():.2f} q10/90 {ss.bp_rp.quantile(.1):.2f}/{ss.bp_rp.quantile(.9):.2f} m158 med{ss.m_f158.median():.2f}")
        for f in filters:
            if f=="f158": continue
            col=ss[f"m_{f}"]-ss.m_f158; q=np.quantile(col,[0.05,0.25,0.5,0.75,0.95])
            print(f"   {f}-f158 q05/25/50/75/95 "+" ".join(f"{v:.2f}" for v in q))
    giant.to_csv(f"work/muse_halogiants/gaia_giant_locus_{prog}.csv",index=False)
print("DONE01b")
