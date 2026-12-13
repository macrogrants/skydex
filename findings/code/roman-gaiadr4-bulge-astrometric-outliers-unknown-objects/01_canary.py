import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code/muse_gaiadr4bulgepm")
from taplib import query, parse, TABLE, COLS_SQL
Q = chr(39)
OUT = "work/muse_gaiadr4bulgepm/gaia"; os.makedirs(OUT, exist_ok=True)
log = open("work/muse_gaiadr4bulgepm/canary_log.txt", "w")
def L(s):
    print(s, flush=True); log.write(s + "\n"); log.flush()
def cone(cra, cdec, rad):
    return f"CONTAINS(POINT({Q}ICRS{Q},ra,dec),CIRCLE({Q}ICRS{Q},{cra},{cdec},{rad}))=1"
# bulge canary first (target table/magnitude range)
cra, cdec, rad = 267.5, -29.3, 0.1
adql = f"SELECT TOP 20 {COLS_SQL} FROM {TABLE} WHERE {cone(cra, cdec, rad)}"
df = parse(query(adql, "BULGE_CANARY general_TOP20", logf=log))
bulge_ok = df is not None and len(df) > 0
if bulge_ok:
    df.to_csv(f"{OUT}/canary_bulge_general.csv", index=False)
    L(f"BULGE_CANARY_RESULT general: rows={len(df)} pass={bulge_ok}")
else:
    L("BULGE_CANARY_RESULT general: FAIL")
for lab, extra in [("Q1_PMgt100", "AND pmra IS NOT NULL AND SQRT(pmra*pmra+pmdec*pmdec)>100"),
                   ("Q2_RUWEgt1p4", "AND ruwe>1.4"), ("Q2_RUWEgt2", "AND ruwe>2.0")]:
    adql = f"SELECT COUNT(*) AS n FROM {TABLE} WHERE {cone(cra, cdec, rad)} {extra}"
    d2 = parse(query(adql, f"BULGE_CANARY {lab}", logf=log))
    if d2 is not None and len(d2):
        L(f"BULGE_CANARY_RESULT {lab}: n_in_r0.1deg_cone={int(d2.n.iloc[0])}")
        d2.to_csv(f"{OUT}/canary_bulge_{lab}.csv", index=False)
        if lab == "Q1_PMgt100" and int(d2.n.iloc[0]) > 0: bulge_ok = True
# named-star propagated controls (2017.5-era positions, PM-filtered)
named = {}
for lab, tab, cra2, cdec2, cols in [
    ("BarnardBright", "gaiadr4.bright_source_astrometry", 269.450, 4.784, "designation,ra,dec,pmra,pmdec,parallax,ref_epoch"),
    ("ProximaGS", "gaiadr4.gaia_source", 217.408, -62.676, "source_id,ra,dec,pmra,pmdec,parallax,ref_epoch,phot_g_mean_mag")]:
    adql = (f"SELECT TOP 50 {cols} FROM {tab} WHERE {cone(cra2, cdec2, 0.02)} "
            f"AND pmra IS NOT NULL AND SQRT(pmra*pmra+pmdec*pmdec)>1000")
    d3 = parse(query(adql, f"NAMED_CONTROL {lab}", logf=log))
    ok = d3 is not None and len(d3) > 0
    named[lab] = ok
    if ok:
        d3.to_csv(f"{OUT}/canary_named_{lab}.csv", index=False)
        b = d3.iloc[0]
        L(f"NAMED_CONTROL_RESULT {lab}: PASS rows={len(d3)} first_ra={b.ra} first_dec={b.dec} pmra={b.pmra} pmdec={b.pmdec}")
    else:
        L(f"NAMED_CONTROL_RESULT {lab}: FAIL")
L(f"CANARY_SUMMARY bulge_pass={bulge_ok} BarnardBright_pass={named.get(chr(66)+chr(97)+chr(114)+chr(110)+chr(97)+chr(114)+chr(100)+chr(66)+chr(114)+chr(105)+chr(103)+chr(104)+chr(116))} ProximaGS_pass={named.get(chr(80)+chr(114)+chr(111)+chr(120)+chr(105)+chr(109)+chr(97)+chr(71)+chr(83))}")
verdict = "PASS" if (bulge_ok and any(named.values())) else "FAIL"
L(f"CANARY_VERDICT {verdict}")
log.close()
