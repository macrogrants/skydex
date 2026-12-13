import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
# muse_wdmass step 02: ONE sequential ESA Gaia DR3 TAP pass for phot errors (RULES sec.3, stated gap).
# Generic UA, canary first, cones by position (source_id float64 in wdseq parquets loses low digits).
import io, time, requests, numpy as np, pandas as pd
OUT="work/muse_wdmass/results"; UA={"User-Agent":"muse-wdmass/1.0"}
URL="https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="
def tap(adql):
    r=requests.get(URL+requests.utils.quote(adql),headers=UA,timeout=300); r.raise_for_status(); return r.text
def cone(ra,dec):
    return tap(f"SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmdec, phot_g_mean_mag, phot_g_mean_flux, phot_g_mean_flux_error, phot_bp_mean_mag, phot_bp_mean_flux, phot_bp_mean_flux_error, phot_rp_mean_mag, phot_rp_mean_flux, phot_rp_mean_flux_error FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra:.6f},{dec:.6f},0.00139))=1")
df=pd.read_parquet(f"{OUT}/sample_deduped.parquet")
# canary: highest parallax-S/N object must return a source within 2 arcsec PM-propagated with plx>3
ci=int(df.plx_snr.idxmax()); crow=df.loc[ci]
print("CANARY object prog",crow.prog,"ra",crow.ra,"dec",crow.dec,"stored gaia id",crow.gaia_source_id,flush=True)
can=pd.read_csv(io.StringIO(cone(crow.ra,crow.dec)))
dt=10.8
def match_row(g,ra,dec):
    if not len(g): return None
    ra26=g.ra.values+(np.nan_to_num(g.pmra.values)*dt/3.6e6)/np.cos(np.radians(g.dec.values))
    dec26=g.dec.values+np.nan_to_num(g.pmdec.values)*dt/3.6e6
    sep=np.hypot((ra26-ra)*np.cos(np.radians(dec)),dec26-dec)*3600; j=int(np.argmin(sep))
    return (sep[j],j) if sep[j]<2.0 else None
m=match_row(can,crow.ra,crow.dec)
assert m is not None and can.parallax.values[m[1]]>3, "CANARY FAILED -> fallback errors per RULES sec.3"
print("CANARY PASS sep_arcsec",m[0],"plx",can.parallax.values[m[1]],"source_id",can.source_id.values[m[1]],flush=True)
open(f"{OUT}/gaia_canary.txt","w").write(can.to_csv(index=False))
time.sleep(0.5)
rows=[]
for idx,r in df.iterrows():
    if idx==ci:
        g=can; mm=m
    else:
        g=pd.read_csv(io.StringIO(cone(r.ra,r.dec))); mm=match_row(g,r.ra,r.dec); time.sleep(0.5)
    if mm is None:
        rows.append(dict(prog=r.prog,ra=r.ra,dec=r.dec,matched=False)); print(r.prog,r.ra,"NO MATCH",flush=True); continue
    sep,j=mm; gg=g.iloc[j]
    def em(f,e): return float(1.0857362*e/f) if np.isfinite(f) and np.isfinite(e) and f>0 else np.nan
    rows.append(dict(prog=r.prog,ra=r.ra,dec=r.dec,matched=True,gaia_sep_tap=float(sep),
        gaia_source_id_exact=int(gg.source_id),tap_plx=float(gg.parallax),tap_plxerr=float(gg.parallax_error),
        tap_G=float(gg.phot_g_mean_mag),err_G=em(gg.phot_g_mean_flux,gg.phot_g_mean_flux_error),
        tap_BP=float(gg.phot_bp_mean_mag),err_BP=em(gg.phot_bp_mean_flux,gg.phot_bp_mean_flux_error),
        tap_RP=float(gg.phot_rp_mean_mag),err_RP=em(gg.phot_rp_mean_flux,gg.phot_rp_mean_flux_error)))
    print(r.prog,round(r.ra,5),"matched sep",round(float(sep),3),"errG/BP/RP",rows[-1]['err_G'],rows[-1]['err_BP'],rows[-1]['err_RP'],flush=True)
res=pd.DataFrame(rows); res.to_csv(f"{OUT}/gaia_phot_errors.csv",index=False)
print("matched",int(res.matched.sum()),"/",len(res))
print("DONE02")
