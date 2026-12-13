import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys
import pandas as pd, numpy as np, pyarrow.parquet as pq
from astropy.time import Time
sys.path.insert(0,"code/muse_gaiadr4ecliptic")
from common import tan_xy, propagate, match_nearest, pmtot_sn

W="work/muse_gaiadr4ecliptic"
GAIA_FIELD={"1083_orion":"1083_orion_irvar","1083_303":"1083_303stare"}
def gfile(short, field):
    return f"{W}/gaia/{short}_{GAIA_FIELD.get(field, field)}.csv"
meta=pd.read_csv(f"{W}/roman_sample_meta.csv")
log=open(f"{W}/match_log.txt","w")
def logmsg(s):
    print(s,flush=True); log.write(s+"\n"); log.flush()

def do_match(G, R, epoch_year, radius, ra0, dec0, shift=(0.0,0.0)):
    gra,gdec=propagate(G, epoch_year)
    gx,gy=tan_xy(gra,gdec,ra0,dec0)
    gx=gx+shift[0]; gy=gy+shift[1]
    # back to ra/dec approx for match_nearest interface: use xi/eta directly via fake ra/dec
    gra2=ra0+gx/3600.0/max(np.cos(np.radians(dec0)),0.05)
    gdec2=dec0+gy/3600.0
    gi,ri,sep=match_nearest(gra2,gdec2,R.ra.values,R.dec.values,ra0,dec0,radius)
    return gi,ri,sep

all_rows=[]; stats=[]
for _,m in meta.iterrows():
    field=m.field
    R=pq.read_table(f"{W}/roman/sample_{field}.parquet").to_pandas()
    ra0,dec0=float(m.ra0),float(m.dec0)
    epoch_year=float(Time(float(m.mjd_median), format="mjd").decimalyear)
    for short in ("dr4","dr3"):
        f=gfile(short, field)
        if not os.path.exists(f):
            logmsg(f"{field} {short} MISSING {f}"); stats.append(dict(field=field,table=short,n_gaia=0,n_match1=-1,n_match03=-1)); continue
        G=pd.read_csv(f)
        gi,ri,sep=match_nearest(*propagate(G,epoch_year), R.ra.values,R.dec.values,ra0,dec0,1.0) if False else (None,None,None)
        # use do_match for clarity
        gi,ri,sep=do_match(G,R,epoch_year,1.0,ra0,dec0)
        n03=int(np.sum(sep<=0.3)) if len(sep) else 0
        ctrl=[]
        for sh in [(60,0),(-60,0),(0,60),(0,-60)]:
            cgi,cri,csep=do_match(G,R,epoch_year,1.0,ra0,dec0,shift=sh)
            ctrl.append(len(cgi))
        logmsg(f"{field} {short}: gaia={len(G)} roman={len(R)} match1as={len(gi)} match03={n03} ctrl60={ctrl} epochyr={epoch_year:.3f}")
        stats.append(dict(field=field,table=short,n_gaia=len(G),n_roman=len(R),n_match1=len(gi),n_match03=n03,
                          ctrl_max=max(ctrl) if ctrl else -1, ctrl_list=str(ctrl), epoch_year=epoch_year))
        if short=="dr4":
            Gm=G.iloc[gi].copy().reset_index(drop=True)
            Rm=R.iloc[ri].reset_index(drop=True)
            out=pd.DataFrame(dict(field=field, prog=m.prog, gaia_source_id=Gm.source_id.values,
                gaia_ra=Gm.ra.values, gaia_dec=Gm.dec.values, ref_epoch=Gm.ref_epoch.values if "ref_epoch" in Gm else np.nan,
                pmra=Gm.pmra.values, pmra_error=Gm.pmra_error.values, pmdec=Gm.pmdec.values, pmdec_error=Gm.pmdec_error.values,
                parallax=Gm.parallax.values, parallax_error=Gm.parallax_error.values,
                phot_g=Gm.phot_g_mean_mag.values, phot_bp=Gm.phot_bp_mean_mag.values if "phot_bp_mean_mag" in Gm else np.nan,
                phot_rp=Gm.phot_rp_mean_mag.values if "phot_rp_mean_mag" in Gm else np.nan,
                ruwe=Gm.ruwe.values if "ruwe" in Gm else np.nan,
                sep_arcsec=sep, roman_rid=Rm.rid.values, roman_ra=Rm.ra.values, roman_dec=Rm.dec.values,
                roman_ndet=Rm.ndet.values, roman_snmax=Rm.snmax.values, roman_best_filt=Rm.best_filt.values,
                roman_best_ab=Rm.best_ab.values, roman_ext=Rm.ext_best.values, roman_mjd=Rm.mjd.values))
            tot,sn=pmtot_sn(Gm)
            out["pm_tot"]=tot; out["pm_sn"]=sn
            out["plx_sn"]=out.parallax.values/out.parallax_error.values
            all_rows.append(out)
    # DR3 dedupe sets for this field (roman-level and gaia-level), computed in 07 using cached matches below
    # Save DR3 roman-match rid set via a small csv (recomputed from dr3 file)
    f3=gfile("dr3", field)
    if os.path.exists(f3):
        G3=pd.read_csv(f3)
        gi3,ri3,sep3=do_match(G3,R,epoch_year,1.0,ra0,dec0)
        pd.DataFrame(dict(roman_rid=R.rid.values[ri3], dr3_source_id=G3.source_id.values[gi3], sep=sep3)).to_csv(f"{W}/gaia/dr3roman_{field}.csv", index=False)
        # gaia-level: DR4 sources (in box file) with a DR3 source within 1as at epoch 2020.0
        G4=pd.read_csv(gfile("dr4", field)) if os.path.exists(gfile("dr4", field)) else None
        if G4 is not None and len(G4) and len(G3):
            ra4,dec4=propagate(G4,2020.0); ra3,dec3=propagate(G3,2020.0)
            gi43,ri43,sep43=match_nearest(ra4,dec4,ra3,dec3,float(np.median(ra4)),float(np.median(dec4)),1.0)
            pd.DataFrame(dict(dr4_source_id=G4.source_id.values[gi43], dr3_source_id=G3.source_id.values[ri43], sep=sep43)).to_csv(f"{W}/gaia/dr4dr3_{field}.csv", index=False)
            logmsg(f"{field} dr4-with-dr3(2020,1as)={len(np.unique(gi43))} dr3-roman={len(ri3)}")
pd.DataFrame(stats).to_csv(f"{W}/match_stats.csv", index=False)
A=pd.concat(all_rows, ignore_index=True) if all_rows else pd.DataFrame()
A.to_parquet(f"{W}/matches_dr4.parquet", index=False)
print("primary matches total", len(A), flush=True)

# Planted test (frozen): 20 synthetic rows at known Roman positions, ref_epoch = epoch-9yr, pm known
planted=[]
for _,m in meta.iterrows():
    field=m.field
    R=pq.read_table(f"{W}/roman/sample_{field}.parquet").to_pandas()
    if len(R)<25: continue
    pick=R.iloc[np.linspace(0,len(R)-1,20).astype(int)].copy()
    epoch_year=float(Time(float(m.mjd_median), format="mjd").decimalyear)
    fake=pd.DataFrame(dict(source_id=np.arange(9000000000000000000,9000000000000000020),
        ra=pick.ra.values - (10.0*(epoch_year-(epoch_year-9)))/3.6e6/np.cos(np.radians(pick.dec.values)),
        dec=pick.dec.values - (-5.0*9)/3.6e6, ref_epoch=np.full(len(pick),epoch_year-9.0),
        pmra=np.full(len(pick),10.0), pmdec=np.full(len(pick),-5.0)))
    gi,ri,sep=do_match(fake,R,epoch_year,1.0,float(m.ra0),float(m.dec0))
    rec=int(np.sum(R.rid.values[ri]==pick.rid.values[gi])) if len(gi) else 0
    planted.append(dict(field=field, planted=20, recovered_rid=rec, n_match=len(gi)))
    logmsg(f"PLANTED {field}: recovered {rec}/20 (n_match={len(gi)})")
pd.DataFrame(planted).to_csv(f"{W}/planted_test.csv", index=False)
logmsg("MATCH DONE")
