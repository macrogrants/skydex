import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code/muse_gaiadr4bulgepm")
from taplib import query, parse, TABLE, COLS_SQL
OUT = "work/muse_gaiadr4bulgepm/gaia"; os.makedirs(OUT, exist_ok=True)
log = open("work/muse_gaiadr4bulgepm/dr4_query_log.txt", "a")
def L(s):
    print(s, flush=True); log.write(s + "\n"); log.flush()
def subset_sql(sub, cra, cdec, rad):
    base = f"WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{cra:.3f},{cdec:.3f},{rad}))=1"
    if sub == "Q1":
        return f"SELECT TOP 500000 {COLS_SQL} FROM {TABLE} {base} AND pmra IS NOT NULL AND pmdec IS NOT NULL AND SQRT(pmra*pmra+pmdec*pmdec)>100"
    if sub == "Q2":
        return f"SELECT TOP 500000 {COLS_SQL} FROM {TABLE} {base} AND ruwe>2.0"
    return f"SELECT TOP 2000 {COLS_SQL} FROM {TABLE} {base} ORDER BY random_index"
def run_cone(cra, cdec, rad, sub, depth=0):
    tag = f"{OUT}/cone_{cra:.2f}_{cdec:.2f}_r{rad}_{sub}.csv"
    if os.path.exists(tag):
        L(f"{tag} exists skip"); return tag
    df = parse(query(subset_sql(sub, cra, cdec, rad), f"cone {cra:.2f},{cdec:.2f} r{rad} {sub} d{depth}", logf=log))
    if df is None:
        L(f"CONE_FAIL {cra:.2f},{cdec:.2f} r{rad} {sub} d{depth} (marked missing)")
        open(tag + ".FAILED", "w").write("failed after retries\n"); return None
    cap = 2000 if sub == "Q3" else 500000
    if sub != "Q3" and len(df) >= cap and rad > 0.21 and depth == 0:
        L(f"CONE_CAP_HIT {cra:.2f},{cdec:.2f} r{rad} {sub}: {len(df)} rows, subdividing (frozen rule)")
        for dra in (-rad/2, rad/2):
            for ddec in (-rad/2, rad/2):
                run_cone(cra + dra, cdec + ddec, rad/2, sub, depth=1)
        df.to_csv(tag + ".CAP", index=False); return tag + ".CAP"
    df.to_csv(tag, index=False)
    L(f"CONE_OK {cra:.2f},{cdec:.2f} r{rad} {sub}: {len(df)} rows -> {tag}")
    return tag
rac = np.arange(263.9, 270.01, 1.2); decc = np.arange(-31.9, -25.99, 1.2)
L(f"cone grid centres RA {rac} DEC {decc} radius 0.9")
for cra in rac:
    for cdec in decc:
        for sub in ("Q1", "Q2", "Q3"):
            run_cone(float(cra), float(cdec), 0.9, sub)
L("DR4 CONE SURVEY DONE")
log.close()
