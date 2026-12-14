import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# STEP-0 (frozen RULES): TAP_SCHEMA inventory + must-return controls C1-C4 on the
# endpoint actually used (ESA sync, else AIP async). Sequential, generic UA.
# If controls fail on both endpoints: writes endpoint_verdict.txt FAIL (NOT CHECKED path).
import datetime
import pandas as pd
sys.path.insert(0, "code/muse_gaiadr41043spec")
from gate import gate
import taplib
gate("01_inventory")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "work/muse_gaiadr41043spec/raw"); os.makedirs(RAW, exist_ok=True)
LOG = os.path.join(RAW, "inventory_log.txt"); open(LOG, "w").close()
Q = chr(39)

def log(m):
    line = "[" + datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") + "] " + m
    print(line, flush=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")

def tap(name, adql, tries=3):
    with open(os.path.join(RAW, name + ".adql.txt"), "w") as f:
        f.write(adql + "\n")
    df = taplib.tapdf(adql) if tries == 3 else None
    if df is None and tries != 3:
        df = taplib.tapdf(adql)
    if df is None:
        log(name + " FAILED :: NOT CHECKED")
        return None
    df.to_csv(os.path.join(RAW, name + ".csv"), index=False)
    log("%s OK n=%d endpoint=%s cols=%s" % (name, len(df), taplib.MODE[0], ",".join(map(str, df.columns[:30]))))
    return df

log("=== inventory start UA sky-gaiadr41043spec/1.0 endpoints ESA-sync -> AIP-async ===")
CAND = ["gaiadr4.gaia_source", "gaiadr4.galaxy_candidates", "gaiadr4.qso_candidates",
        "gaiadr4.grav_lens_redshift", "gaiadr4.gum_galaxy", "gaiadr4.gum_qso",
        "gaiadr4.ap_class", "gaiadr4.vari_agn", "gaiadr4.astrophysical_parameters"]
df = tap("tap_schema_tables", "SELECT table_name,schema_name,table_type,description FROM TAP_SCHEMA.tables WHERE schema_name=" + Q + "gaiadr4" + Q + " ORDER BY table_name")
listed = set()
if df is not None:
    listed = set(str(x) for x in df.table_name.values)
    spec = [t for t in sorted(listed) if any(k in t.lower() for k in ("galaxy", "qso", "gum_", "ap_class", "vari_agn", "grav_lens", "astrophysical"))]
    log("SPEC-RELATED gaiadr4 tables listed: %s" % spec)
else:
    log("TAP_SCHEMA.tables FAILED -> controls still attempted on frozen names (endpoint rule)")
for t in CAND:
    short = "cols_" + t.replace(".", "_")
    log("CANDIDATE %s listed=%s" % (t, (t in listed) if df is not None else None))
    tap(short, "SELECT column_name,datatype,unit,description FROM TAP_SCHEMA.columns WHERE table_name=" + Q + t + Q + " ORDER BY column_name")

c1 = tap("control_C1_3c273_gaia_source", "SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag,pmra,pmdec,parallax,ref_epoch FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(" + Q + "ICRS" + Q + ",ra,dec),CIRCLE(" + Q + "ICRS" + Q + ",187.277,2.052,0.1))")
c1pass = c1 is not None and len(c1) > 0
log("CONTROL C1 gaia_source 3C273 cone: %s n=%s endpoint=%s" % (("PASS" if c1pass else "FAIL"), (0 if c1 is None else len(c1)), taplib.MODE[0]))
c4pass = False
if c1pass:
    r0 = c1.iloc[0]
    sid0 = str(r0.source_id).strip()
    c4 = tap("control_C4_roundtrip", "SELECT source_id,ra,dec FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(" + Q + "ICRS" + Q + ",ra,dec),CIRCLE(" + Q + "ICRS" + Q + ",%r,%r,%r)) AND source_id=%s" % (float(r0.ra), float(r0.dec), 2 / 3600, sid0))
    c4pass = c4 is not None and len(c4) > 0 and str(c4.iloc[0].source_id).strip() == sid0
    log("CONTROL C4 2arcsec roundtrip on %s: %s n=%s" % (r0.source_id, ("PASS" if c4pass else "FAIL"), (0 if c4 is None else len(c4))))
else:
    log("CONTROL C4 SKIPPED (C1 no row)")
c2 = tap("control_C2_3c273_qso", "SELECT TOP 10 g.source_id,g.ra,g.dec,g.phot_g_mean_mag,q.redshift_qsoc,q.classprob_dsc_combmod_quasar,q.classprob_dsc_combmod_galaxy FROM gaiadr4.gaia_source AS g JOIN gaiadr4.qso_candidates AS q ON g.source_id=q.source_id WHERE 1=CONTAINS(POINT(" + Q + "ICRS" + Q + ",g.ra,g.dec),CIRCLE(" + Q + "ICRS" + Q + ",187.277,2.052,0.1))")
c2pass = c2 is not None and len(c2) > 0
log("CONTROL C2 qso_candidates 3C273 cone: %s n=%s" % (("PASS" if c2pass else "FAIL/NOT-CHECKED"), (0 if c2 is None else len(c2))))
c3 = tap("control_C3_m31_galaxy", "SELECT TOP 10 g.source_id,g.ra,g.dec,g.phot_g_mean_mag,gc.redshift_ugc,gc.classprob_dsc_combmod_galaxy,gc.classprob_dsc_combmod_quasar FROM gaiadr4.gaia_source AS g JOIN gaiadr4.galaxy_candidates AS gc ON g.source_id=gc.source_id WHERE 1=CONTAINS(POINT(" + Q + "ICRS" + Q + ",g.ra,g.dec),CIRCLE(" + Q + "ICRS" + Q + ",10.684,41.269,1.0))")
c3pass = c3 is not None and len(c3) > 0
log("CONTROL C3 galaxy_candidates M31 cone: %s n=%s" % (("PASS" if c3pass else "FAIL/NOT-CHECKED"), (0 if c3 is None else len(c3))))
allpass = bool(c1pass and c4pass and c2pass and c3pass)
endpoint = taplib.MODE[0] or "none"
verdict = "PASS endpoint=%s" % endpoint if allpass else "FAIL endpoint=%s" % endpoint
open(os.path.join(ROOT, "work/muse_gaiadr41043spec/endpoint_verdict.txt"), "w").write(
    verdict + "\nC1=%s C2=%s C3=%s C4=%s\n" % (c1pass, c2pass, c3pass, c4pass))
log("INVENTORY DONE verdict=%s" % verdict)
print("ENDPOINT_VERDICT " + verdict + " C1=%s C2=%s C3=%s C4=%s" % (c1pass, c2pass, c3pass, c4pass))
