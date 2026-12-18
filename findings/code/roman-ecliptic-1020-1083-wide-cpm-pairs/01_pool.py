import os, sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
sys.path.insert(0,"code/muse_eclipticwidebin")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from common import unit, SUBFIELDS, STRAT_NAMES, bin_stratum
W="work/muse_eclipticwidebin"
meta=pd.read_csv("work/muse_gaiadr4ecliptic/roman_sample_meta.csv").set_index("field")
def mjd_to_year(mjd):
    return 2000.0 + (np.asarray(mjd,float)-51544.5)/365.25
frames=[]; stats=[]
allg=[]
for meta_f,cone_suffix,sample_suffix in SUBFIELDS:
    g=pd.read_csv(f"work/muse_gaiadr4ecliptic/gaia/dr4_{cone_suffix}.csv")
    g["subfield"]=meta_f
    allg.append(g)
g=pd.concat(allg,ignore_index=True)
n0=len(g)
g=g.drop_duplicates("source_id",keep="first").copy()
ndup_global=n0-len(g)
stats.append(dict(step="cache_rows_all_subfields",n=n0))
stats.append(dict(step="dup_source_id_dropped",n=ndup_global))
ok=(np.isfinite(g.ra)&np.isfinite(g.dec)&np.isfinite(g.pmra)&np.isfinite(g.pmdec)
    &np.isfinite(g.pmra_error)&np.isfinite(g.pmdec_error)&np.isfinite(g.parallax_error)
    &np.isfinite(g.phot_g_mean_mag)&(g.phot_g_mean_mag<=21.5)
    &(g.pmra_error>0)&(g.pmdec_error>0)&(g.parallax_error>0)
    &np.isfinite(g.visibility_periods_used)&(g.visibility_periods_used>=8)
    &np.isfinite(g.ref_epoch))
g=g[ok].copy(); stats.append(dict(step="after_basic_G21.5_vis8",n=len(g)))
pm_tot=np.hypot(g.pmra.values,g.pmdec.values)
sig_along=np.sqrt((g.pmra.values*g.pmra_error.values)**2+(g.pmdec.values*g.pmdec_error.values)**2)/np.maximum(pm_tot,1e-9)
g["pm_tot"]=pm_tot; g["pm_snr"]=pm_tot/sig_along
g=g[(g.pm_tot>=5)&(g.pm_snr>=5)].copy()
stats.append(dict(step="after_pm5_snr5",n=len(g)))
# propagate to subfield roman epoch
epoch_year=g.subfield.map(lambda f: float(mjd_to_year(meta.loc[f,"mjd_median"]))).values
dt=epoch_year-g.ref_epoch.values
ra_p=g.ra.values+(g.pmra.values/np.cos(np.deg2rad(g.dec.values)))*dt/3.6e6
dec_p=g.dec.values+g.pmdec.values*dt/3.6e6
g["ra_prop"]=ra_p; g["dec_prop"]=dec_p; g["epoch_year"]=epoch_year
out_rows=[]
for meta_f,cone_suffix,sample_suffix in SUBFIELDS:
    gs=g[g.subfield==meta_f].reset_index(drop=True)
    rom=pd.read_parquet(f"work/muse_gaiadr4ecliptic/roman/sample_{sample_suffix}.parquet")
    rom=rom[np.isfinite(rom.ra)&np.isfinite(rom.dec)&np.isfinite(rom.snmax)&(rom.snmax>=10)].reset_index(drop=True)
    tree=cKDTree(unit(rom.ra.values,rom.dec.values))
    dist,idx=tree.query(unit(gs.ra_prop.values,gs.dec_prop.values),k=1)
    sep=np.rad2deg(2*np.arcsin(np.clip(dist/2,-1,1)))*3600
    m=sep<=1.0
    gs2=gs[m].copy(); ridx=np.asarray(idx)[m]; sep=sep[m]
    order=np.argsort(sep); used=set(); keep=[]
    for ii in order:
        r=int(ridx[ii])
        if r in used: continue
        used.add(r); keep.append(ii)
    keep=np.sort(np.array(keep))
    gs2=gs2.iloc[keep].reset_index(drop=True); ridx=ridx[keep]; sep=sep[keep]
    rsub=rom.iloc[ridx].reset_index(drop=True)
    nn=rsub.nn.values.astype(float)
    nn_missing=~np.isfinite(nn)
    nn_pass=nn_missing|(nn>=0.5)
    stats.append(dict(step=f"matched1as_{meta_f}",n=int(m.sum())))
    stats.append(dict(step=f"one2one_{meta_f}",n=int(len(gs2))))
    stats.append(dict(step=f"nnfail_{meta_f}",n=int((~nn_pass).sum())))
    gs2=gs2[nn_pass].reset_index(drop=True); rsub=rsub[nn_pass].reset_index(drop=True); sep=sep[nn_pass]
    d=pd.DataFrame({
      "subfield":meta_f,"source_id":gs2.source_id.values.astype("int64"),
      "ra":gs2.ra.values,"dec":gs2.dec.values,"ra_prop":gs2.ra_prop.values,"dec_prop":gs2.dec_prop.values,
      "ref_epoch":gs2.ref_epoch.values,"epoch_year":gs2.epoch_year.values,
      "pmra":gs2.pmra.values,"pmdec":gs2.pmdec.values,
      "pmra_err":gs2.pmra_error.values,"pmdec_err":gs2.pmdec_error.values,
      "pm_tot":gs2.pm_tot.values,"pm_snr":gs2.pm_snr.values,
      "plx":gs2.parallax.values,"plx_err":gs2.parallax_error.values,
      "gmag":gs2.phot_g_mean_mag.values,
      "bp_rp":(gs2.phot_bp_mean_mag-gs2.phot_rp_mean_mag).values,
      "ruwe":gs2.ruwe.values,"vis":gs2.visibility_periods_used.values,
      "match_sep":sep,
      "roman_rid":rsub.rid.values,"ra_roman":rsub.ra.values,"dec_roman":rsub.dec.values,
      "roman_ndet":rsub.ndet.values,"roman_snmax":rsub.snmax.values,
      "roman_best_filt":rsub.best_filt.values,"roman_best_ab":rsub.best_ab.values,
      "roman_ext":rsub.ext_best.values,"roman_nn":rsub.nn.values.astype(float),
      "nn_missing":nn_missing[nn_pass]})
    out_rows.append(d)
out=pd.concat(out_rows,ignore_index=True)
out["plx_snr"]=out.plx/out.plx_err
stats.append(dict(step="pool_total",n=len(out)))
stats.append(dict(step="pool_plx_snr3",n=int((out.plx_snr>=3).sum())))
for sf in out.subfield.unique():
    stats.append(dict(step=f"pool_{sf}",n=int((out.subfield==sf).sum())))
# density strata: N300 per subfield on propagated positions, global quintiles
out["n300"]=0
for sf,idxs in out.groupby("subfield").indices.items():
    idxs=np.asarray(idxs)
    u=unit(out.ra_prop.values[idxs],out.dec_prop.values[idxs])
    tree=cKDTree(u)
    r300=2*np.sin((300/206264.80624709636)/2)
    balls=tree.query_ball_point(u,r300,workers=1)
    out.loc[out.index[idxs],"n300"]=[len(b) for b in balls]
edges=np.quantile(out.n300.values,[0,0.2,0.4,0.6,0.8,1.0])
out["stratum"]=bin_stratum(out.n300.values,edges)
out["stratum_name"]=[STRAT_NAMES[s] for s in out.stratum]
for i,sn in enumerate(STRAT_NAMES):
    stats.append(dict(step=f"pool_stratum_{sn}",n=int((out.stratum==i).sum())))
    stats.append(dict(step=f"edge_{sn}",n=float(edges[i])))
np.savetxt(f"{W}/stratum_edges.txt",edges,fmt="%.6f")
out.to_parquet(f"{W}/pool_ecliptic.parquet",index=False)
pd.DataFrame(stats).to_csv(f"{W}/pool_stats.csv",index=False)
print("\n".join(str(s) for s in stats))
print("EDGES",edges)
print("DONE01")
