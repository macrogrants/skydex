import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# v2 (2026-12-13): vari_summary by cone-tile JOIN with specific columns (gaia4var-proven pattern);
# classifier/period tables by-id for flag-positive ids only, specific columns, POST chunk 250.
# v1 (SELECT * by-id, chunk 500 GET) failed HTTP414/408 on every chunk and was killed; no v1 rows used.
import time, io, sys
import requests, pandas as pd, numpy as np, pyarrow.parquet as pq
from astropy.time import Time
sys.path.insert(0,"code/muse_gaiadr4ecliptic")
from common import propagate, match_nearest

EP="https://gea.esac.esa.int/tap-server/tap/sync"
UA={"User-Agent":"sky-gaiadr4ecliptic/1.0"}
W="work/muse_gaiadr4ecliptic"; OUT=f"{W}/vari"; os.makedirs(OUT,exist_ok=True)
log=open(f"{W}/tap_query_log.txt","a")
def logmsg(s):
    print(s,flush=True); log.write(s+"\n"); log.flush()
def query(adql,label,timeout=240,tries=3):
    last=None
    for a in range(1,tries+1):
        try:
            r=requests.post(EP,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","MAXREC":"500000","QUERY":adql},headers=UA,timeout=timeout)
            if r.status_code==200 and len(r.text.strip())>0 and not r.text.lstrip().startswith("<"):
                logmsg(f"{label} attempt{a}: HTTP 200 len {len(r.text)}"); return r.text
            last=f"HTTP {r.status_code} head {r.text[:200]!r}"
        except Exception as e: last=f"FAIL {e!r}"
        logmsg(f"{label} attempt{a}: {last}")
        if a<tries: time.sleep(10 if a==1 else 30)
    logmsg(f"{label}: FAILED :: {last}"); return None

def fetch_by_ids(table, cols, ids, label):
    parts=[]; nfail=0
    for i in range(0, len(ids), 250):
        chunk=ids[i:i+250]
        cache=f"{OUT}/{label}_chunk{i//250:03d}.csv"
        if os.path.exists(cache):
            try: parts.append(pd.read_csv(cache)); continue
            except Exception: pass
        inlist=",".join(str(int(x)) for x in chunk)
        txt=query(f"SELECT s.source_id,{cols} FROM {table} AS s WHERE s.source_id IN ({inlist})", f"{label} chunk{i//250}")
        if txt is None: nfail+=1; continue
        open(cache,"w").write(txt)
        try: parts.append(pd.read_csv(io.StringIO(txt)))
        except Exception as e: logmsg(f"parse fail {cache} {e!r}"); nfail+=1
    D=pd.concat(parts,ignore_index=True).drop_duplicates("source_id") if parts else pd.DataFrame()
    logmsg(f"{label}: rows={len(D)} failed_chunks={nfail}")
    return D

GAIA_FIELD={"1083_orion":"1083_orion_irvar","1083_303":"1083_303stare"}
meta=pd.read_csv(f"{W}/roman_sample_meta.csv")
fp=pd.read_csv(f"{W}/footprint_audit.csv")
# map meta field -> audit row (audit uses 1083_orion_irvar / 1083_303stare)
audit_by_field={r.field:r for _,r in fp.iterrows()}

INFLAGS=["in_vari_agn","in_vari_cepheid","in_vari_classifier_feature","in_vari_classifier_result","in_vari_compact_companion","in_vari_eclipsing_binary","in_vari_flaring_star","in_vari_gvd_classifier_feature","in_vari_long_period_variable","in_vari_micro-lensing","in_vari_planetary_transit","in_vari_pms_oscillator","in_vari_rotation_modulation","in_vari_rrlyrae","in_vari_short_timescale","in_vari_unsupervised","in_vari_yso"]
INFLAGS=[c.replace("micro-lensing","microlensing") for c in INFLAGS]
SRC="g.source_id,g.ra,g.dec,g.pmra,g.pmdec,g.parallax,g.phot_g_mean_mag,g.phot_bp_mean_mag,g.phot_rp_mean_mag,g.ref_epoch,g.ruwe"
SUMCOLS=SRC+",s.range_mag_g_fov,s.trimmed_range_mag_g_fov,s.std_dev_mag_g_fov,s.iqr_mag_g_fov,s.num_selected_g_fov,s.median_mag_g_fov,s.time_duration_g_fov,"+",".join("s."+c for c in INFLAGS)
TABLES={
 "classifier":("gaiadr4.vari_classifier_result","s.classifier_best_class_name,s.classifier_best_class_prob,s.classifier_name","in_vari_classifier_result"),
 "rrlyrae":("gaiadr4.vari_rrlyrae","s.pf,s.p1_o,s.best_classification,s.peak_to_peak_g","in_vari_rrlyrae"),
 "cepheid":("gaiadr4.vari_cepheid","s.pf,s.p1_o,s.type_best_classification,s.mode_best_classification,s.peak_to_peak_g","in_vari_cepheid"),
 "eclipsing":("gaiadr4.vari_eclipsing_binary","s.frequency,s.sample_classification,s.derived_primary_ecl_depth,s.global_ranking","in_vari_eclipsing_binary"),
 "long_period":("gaiadr4.vari_long_period_variable","s.model_phot_frequency,s.model_g_amplitude,s.chemical_type,s.score_lpv","in_vari_long_period_variable"),
 "short_timescale":("gaiadr4.vari_short_timescale","s.frequency,s.amplitude_estimate","in_vari_short_timescale"),
 "rotation":("gaiadr4.vari_rotation_modulation","s.best_rotation_period,s.best_rotation_period_error,s.max_fit_amplitude","in_vari_rotation_modulation"),
 "flaring":("gaiadr4.vari_flaring_star","s.num_flares,s.flares_g_amplitude","in_vari_flaring_star"),
 "yso":("gaiadr4.vari_yso","s.timescale_g,s.amplitude_g,s.periodicity_index_g","in_vari_yso"),
 "agn":("gaiadr4.vari_agn","s.fractional_variability_g,s.half_range_g,s.qso_variability","in_vari_agn"),
 "pms":("gaiadr4.vari_pms_oscillator","s.membership_pms_osc,s.num_frequencies","in_vari_pms_oscillator"),
}
def truthy(s):
    return s.astype(str).str.lower().isin(["true","1","1.0"])

def get_period(sid, tables):
    def get(tab, cols):
        d=tables.get(tab)
        if d is None or sid not in d: return np.nan
        r=d[sid]
        for c in cols:
            if c in r and pd.notna(r[c]):
                try:
                    v=float(r[c])
                    if v>0: return v
                except Exception: pass
        return np.nan
    def inv(tab, cols):
        v=get(tab,cols); return 1.0/v if np.isfinite(v) and v!=0 else np.nan
    cand=[("rrlyrae",get("rrlyrae",["pf","p1_o"])),("cepheid",get("cepheid",["pf","p1_o"])),
          ("eclipsing",inv("eclipsing",["frequency"])),("long_period",inv("long_period",["model_phot_frequency"])),
          ("short_timescale",inv("short_timescale",["frequency"])),("rotation",get("rotation",["best_rotation_period"]))]
    for name,v in cand:
        if np.isfinite(v) and v>0: return v,name
    return np.nan,""

allv=[]; stats=[]
for _,m in meta.iterrows():
    field=m.field
    arow=audit_by_field.get(GAIA_FIELD.get(field,field))
    if arow is None:
        logmsg(f"{field} NO AUDIT ROW"); continue
    ra1,ra2=arow.ra_min-0.1,arow.ra_max+0.1; dec1,dec2=arow.dec_min-0.1,arow.dec_max+0.1
    decm=0.5*(dec1+dec2); rasp=0.7/max(np.cos(np.radians(decm)),0.2)
    decs=np.arange(dec1-0.35,dec2+0.351,0.7); ras=np.arange(ra1-rasp/2,ra2+rasp*0.51,rasp)
    tiles=[(rc,dc) for dc in decs for rc in ras]
    summ_cache=f"{OUT}/{field}_vari_summary_all.csv"
    if os.path.exists(summ_cache):
        vs=pd.read_csv(summ_cache); logmsg(f"{field} vari_summary cached rows={len(vs)}")
    else:
        parts=[]; nfail=0
        for i,(rc,dc) in enumerate(tiles):
            cache=f"{OUT}/{field}_summary_tile{i:02d}.csv"
            if os.path.exists(cache):
                try: parts.append(pd.read_csv(cache)); continue
                except Exception: pass
            adql=(f"SELECT {SUMCOLS} FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_summary AS s ON g.source_id=s.source_id "
                  f"WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',{rc:.5f},{dc:.5f},0.5))")
            txt=query(adql,f"{field} summary tile{i}")
            if txt is None: nfail+=1; continue
            open(cache,"w").write(txt)
            try:
                d=pd.read_csv(io.StringIO(txt)); parts.append(d); logmsg(f"{field} summary tile{i}: {len(d)} rows")
            except Exception as e: logmsg(f"parse fail tile{i} {e!r}"); nfail+=1
        if not parts:
            logmsg(f"{field} summary NO TILES OK"); stats.append(dict(field=field,n_vari=0,n_match03=0)); continue
        vs=pd.concat(parts,ignore_index=True).drop_duplicates("source_id")
        vs=vs[(vs.ra>=ra1)&(vs.ra<=ra2)&(vs.dec>=dec1)&(vs.dec<=dec2)]
        vs.to_csv(summ_cache,index=False)
        logmsg(f"{field} vari_summary TOTAL in-box={len(vs)} failed_tiles={nfail}")
    # classifier + period tables by flag-positive ids
    tables={}
    for tname,(tab,cols,flag) in TABLES.items():
        if flag in vs.columns:
            sub=vs.loc[truthy(vs[flag]),"source_id"].values.astype(np.int64)
        else:
            sub=np.array([],dtype=np.int64)
        if len(sub)==0:
            tables[tname]={}; continue
        D=fetch_by_ids(tab, cols, sub, f"{field}_{tname}")
        D.to_csv(f"{OUT}/{field}_{tname}.csv",index=False)
        tables[tname]={int(r.source_id):r for _,r in D.iterrows()} if len(D) else {}
    clasd=tables.get("classifier",{})
    # match to Roman at 0.3 arcsec (positions from summary gaia_source cols)
    R=pq.read_table(f"{W}/roman/sample_{field}.parquet").to_pandas()
    epoch_year=float(Time(float(m.mjd_median), format="mjd").decimalyear)
    V=vs.copy()
    # propagate expects ra/dec/pmra/pmdec/ref_epoch cols present
    gra,gdec=propagate(V, epoch_year)
    gi,ri,sep=match_nearest(gra,gdec,R.ra.values,R.dec.values,float(m.ra0),float(m.dec0),0.3)
    # shifted control +60 RA
    gi2,ri2,sep2=match_nearest(gra+60/3600/max(np.cos(np.radians(float(m.dec0))),0.05),gdec,R.ra.values,R.dec.values,float(m.ra0),float(m.dec0),0.3)
    logmsg(f"{field} vari in-box={len(vs)} match03={len(gi)} shifted60={len(gi2)}")
    stats.append(dict(field=field,n_vari=len(vs),n_match03=len(gi),n_shift60=len(gi2)))
    rows=[]
    for a,b,s in zip(gi,ri,sep):
        vrow=V.iloc[a]; sid=int(vrow.source_id)
        per,psrc=get_period(sid, tables)
        crow=clasd.get(sid)
        def gv(col):
            return vrow[col] if col in vrow else np.nan
        flags={k:gv(f"in_vari_{k}") for k in ["rrlyrae","cepheid","eclipsing_binary","long_period_variable","short_timescale","rotation_modulation","flaring_star","yso","agn","pms_oscillator","microlensing","planetary_transit","compact_companion"]}
        rows.append(dict(field=field, prog=m.prog, gaia_source_id=sid, sep_arcsec=float(s),
            roman_rid=int(R.rid.values[b]), roman_ra=float(R.ra.values[b]), roman_dec=float(R.dec.values[b]),
            roman_ndet=int(R.ndet.values[b]), roman_snmax=float(R.snmax.values[b]), roman_best_filt=str(R.best_filt.values[b]),
            roman_best_ab=float(R.best_ab.values[b]), roman_ext=float(R.ext_best.values[b]),
            phot_g=float(vrow.phot_g_mean_mag), pmra=float(vrow.pmra) if pd.notna(vrow.pmra) else np.nan, pmdec=float(vrow.pmdec) if pd.notna(vrow.pmdec) else np.nan,
            parallax=float(vrow.parallax) if pd.notna(vrow.parallax) else np.nan,
            range_g_fov=gv("range_mag_g_fov"), trimmed_range_g_fov=gv("trimmed_range_mag_g_fov"),
            std_g_fov=gv("std_dev_mag_g_fov"), median_mag_g=gv("median_mag_g_fov"), num_obs_g=gv("num_selected_g_fov"),
            classifier_class=(str(crow["classifier_best_class_name"]) if crow is not None and "classifier_best_class_name" in crow else ""),
            classifier_prob=(float(crow["classifier_best_class_prob"]) if crow is not None and "classifier_best_class_prob" in crow and pd.notna(crow["classifier_best_class_prob"]) else np.nan),
            period_days=per, period_source=psrc, **{f"flag_{k}":v for k,v in flags.items()}))
    if rows: allv.append(pd.DataFrame(rows))

V=pd.concat(allv,ignore_index=True) if allv else pd.DataFrame()
V.to_parquet(f"{W}/vari_matches.parquet", index=False)
pd.DataFrame(stats).to_csv(f"{W}/vari_stats.csv", index=False)
print("VARI DONE matches", len(V), flush=True)
