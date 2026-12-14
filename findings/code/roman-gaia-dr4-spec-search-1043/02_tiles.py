import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Frozen footprint retrieval: tiled 0.32deg cones (galaxy+qso joined to gaia_source)
# + gum direct boxes. Per-query cache: success never re-queried, failure retried on rerun.
# Aborts (exit 3) if endpoint_verdict is FAIL -> NOT CHECKED path in 06.
import datetime
import pandas as pd
sys.path.insert(0, "code/muse_gaiadr41043spec")
from gate import gate
import taplib
gate("02_tiles")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W = os.path.join(ROOT, "work/muse_gaiadr41043spec"); RAW = os.path.join(W, "raw")
os.makedirs(RAW, exist_ok=True)
LOG = os.path.join(RAW, "tiles_log.txt"); open(LOG, "w").close()
verd = open(os.path.join(W, "endpoint_verdict.txt")).read().strip() if os.path.exists(os.path.join(W, "endpoint_verdict.txt")) else "MISSING"
def log(m):
    line = "[" + datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") + "] " + m
    print(line, flush=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")
log("tiles start endpoint_verdict=%r" % verd)
if not verd.startswith("PASS"):
    log("ENDPOINT NOT PASS -> no tile query trusted; NOT CHECKED path (rerun waiter)")
    print("TILES_ABORT_NOT_CHECKED"); sys.exit(3)

def tap_cached(name, adql):
    cp = os.path.join(RAW, name + ".csv")
    if os.path.exists(cp):
        try:
            df = pd.read_csv(cp, dtype={"source_id": str})
            log("%s CACHE n=%d (not re-queried)" % (name, len(df))); return df
        except Exception:
            pass
    with open(os.path.join(RAW, name + ".adql.txt"), "w") as f:
        f.write(adql + "\n")
    df = taplib.tapdf(adql)
    if df is None:
        log(name + " FAILED -> NOT CHECKED for this tile/query (retried on rerun)"); return None
    df.to_csv(cp, index=False)
    log("%s OK n=%d endpoint=%s" % (name, len(df), taplib.MODE[0])); return df

def cone_g(ra, dec, rad_deg):
    return "1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',%r,%r,%r))" % (ra, dec, rad_deg)

GALCOLS = "g.source_id,g.ra,g.dec,g.phot_g_mean_mag,g.pmra,g.pmdec,g.parallax,g.ref_epoch,gc.classlabel_dsc_joint,gc.classprob_dsc_combmod_galaxy,gc.classprob_dsc_combmod_quasar,gc.redshift_ugc,gc.redshift_ugc_lower,gc.redshift_ugc_upper,gc.vari_best_class_name,gc.flags_dsc"
QSOCOLS = "g.source_id,g.ra,g.dec,g.phot_g_mean_mag,g.pmra,g.pmdec,g.parallax,g.ref_epoch,q.classlabel_dsc_joint,q.classprob_dsc_combmod_quasar,q.classprob_dsc_combmod_galaxy,q.redshift_qsoc,q.redshift_qsoc_lower,q.redshift_qsoc_upper,q.redshift_qsoc_prob,q.redshiftalt_qsoc,q.vari_best_class_name,q.flags_dsc"
ras, decs = [], []
ra = 293.65
while ra <= 295.00 + 1e-9:
    ras.append(round(ra, 2)); ra += 0.35
dec = 45.95
while dec <= 46.80 + 1e-9:
    decs.append(round(dec, 2)); dec += 0.35
log("tile centres RA=%s Dec=%s r=0.32deg" % (ras, decs))
idx = 0; ok = fail = 0
for cra in ras:
    for cdec in decs:
        idx += 1
        gate("02 tile %d" % idx)
        d1 = tap_cached("tile_gal_%02d" % idx, "SELECT %s FROM gaiadr4.gaia_source AS g JOIN gaiadr4.galaxy_candidates AS gc ON g.source_id=gc.source_id WHERE %s" % (GALCOLS, cone_g(cra, cdec, 0.32)))
        d2 = tap_cached("tile_qso_%02d" % idx, "SELECT %s FROM gaiadr4.gaia_source AS g JOIN gaiadr4.qso_candidates AS q ON g.source_id=q.source_id WHERE %s" % (QSOCOLS, cone_g(cra, cdec, 0.32)))
        ok += (d1 is not None) + (d2 is not None); fail += (d1 is None) + (d2 is None)
RA0, RA1, DE0, DE1 = 293.60, 295.05, 45.80, 46.82
gate("02 gum boxes")
g1 = tap_cached("foot_gumgalaxy", "SELECT source_id,ra,dec,redshift,mag_g,mag_bp,mag_rp,pmra,pmdec,shape,hubble_type FROM gaiadr4.gum_galaxy WHERE ra BETWEEN %s AND %s AND dec BETWEEN %s AND %s" % (RA0, RA1, DE0, DE1))
g2 = tap_cached("foot_gumqso", "SELECT source_id,ra,dec,redshift,mag_g,mag_bp,mag_rp,pmra,pmdec,slope,w FROM gaiadr4.gum_qso WHERE ra BETWEEN %s AND %s AND dec BETWEEN %s AND %s" % (RA0, RA1, DE0, DE1))
log("TILES DONE ok=%d fail=%d gumgal=%s gumqso=%s" % (ok, fail, None if g1 is None else len(g1), None if g2 is None else len(g2)))
print("TILES_DONE ok=%d fail=%d" % (ok, fail))
