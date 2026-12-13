import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import time, requests, pathlib
OUT=pathlib.Path("work/muse_gaia4xp"); OUT.mkdir(parents=True, exist_ok=True)
UA={"User-Agent":"sky-gaia4xp/1.0"}
def tap(q, name, fmt="csv", timeout=120):
    # sequential only
    url="https://gea.esac.esa.int/tap-server/tap/sync"
    params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":fmt,"QUERY":q}
    r=requests.get(url, params=params, headers=UA, timeout=timeout)
    txt=f"HTTP {r.status_code} len={len(r.content)} url={r.url[:300]}\n"+r.text[:20000]
    (OUT/name).write_text(txt)
    print(name, r.status_code, len(r.content), r.text[:500].replace("\n"," | "))
    return r

# 1 schemas listing xp / spectra / gaia_source tables
tap("SELECT table_name, schema_name FROM TAP_SCHEMA.tables WHERE table_name LIKE '%xp%' OR table_name LIKE '%spectr%' OR table_name LIKE '%gaia_source%' OR table_name LIKE '%astrophysical%' ORDER BY table_name","tap_tables_xp.txt")
time.sleep(1)
tap("SELECT table_name FROM TAP_SCHEMA.tables ORDER BY table_name","tap_tables_all.txt")
time.sleep(1)
# 2 columns for likely tables regardless case
for tbl in ["gaiadr3.gaia_source","gaiadr3.astrophysical_parameters","gaiadr3.xp_continuous_mean_spectrum","gaiadr3.xp_sampled_mean_spectrum",
            "gaiadr4.gaia_source","gaiadr4.astrophysical_parameters","gaiadr4.xp_continuous_mean_spectrum","gaiadr4.xp_sampled_mean_spectrum"]:
    tap(f"SELECT column_name, datatype, description FROM TAP_SCHEMA.columns WHERE table_name='{tbl}' ORDER BY column_index", f"cols_{tbl.replace('.','_')}.txt")
    time.sleep(1)

# 3 must-return control: bright known star in/near a field cone.
# Use Sirius (101.2877, -16.7169) as TAP control plus a COSMOS bright metalpoor Gaia source from prior lists: 150.0318,+2.1530 (source_id in that file)
controls=[
 ("sirius",101.2877,-16.7169,"3372411074306314496"),
 ("cosmos_bright",150.03180830777617,2.153016235494635,"383623561736980736"),
]
for label,ra,dec,sid in controls:
    for tbl in ["gaiadr3.gaia_source","gaiadr4.gaia_source"]:
        tap(f"SELECT TOP 5 source_id, ra, dec, phot_g_mean_mag, bp_rp, pmra, pmdec, parallax FROM {tbl} WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},0.05))=1", f"control_{label}_{tbl.replace('.','_')}.txt")
        time.sleep(1)
    for tbl in ["gaiadr3.xp_continuous_mean_spectrum","gaiadr4.xp_continuous_mean_spectrum","gaiadr3.xp_sampled_mean_spectrum","gaiadr4.xp_sampled_mean_spectrum","gaiadr3.astrophysical_parameters","gaiadr4.astrophysical_parameters"]:
        # count only, by cone unknown join; try source_id equality if numeric fits, else cone via gaia_source join for DR3/DR4 separately handled by table name prefix
        tap(f"SELECT COUNT(*) AS n FROM {tbl} WHERE source_id={sid}", f"control_xp_{label}_{tbl.replace('.','_')}_{sid}.txt")
        time.sleep(1)
print("done")
