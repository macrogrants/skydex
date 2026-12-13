import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import time, requests, pathlib
OUT=pathlib.Path("work/muse_gaia4xp")
UA={"User-Agent":"sky-gaia4xp/1.0"}
def tap(q,name):
    url="https://gea.esac.esa.int/tap-server/tap/sync"
    r=requests.get(url,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q},headers=UA,timeout=180)
    (OUT/name).write_text(f"HTTP {r.status_code} len={len(r.content)}\n"+r.text[:60000])
    print(name,r.status_code,len(r.content),r.text[:400].replace("\n"," | "),flush=True)
    time.sleep(1); return r
for tbl in ["gaiadr4.ap_xp","gaiadr4.ap_xp_supp","gaiadr4.xp_summary","gaiadr4.ap_class","gaiadr4.oa_neuron_xp_spectra","gaiadr4.uca_neuron_xp_spectra","gaiadr3.xp_summary"]:
    tap(f"SELECT column_name, datatype, description FROM TAP_SCHEMA.columns WHERE table_name='{tbl}' ORDER BY column_index", f"cols_{tbl.replace('.','_')}.txt")
# must-return: bright source near COSMOS field from phase1: DR4 source 3836258810193119360 G14.29 at 150.061,+2.153 (in 1049 footprint)
sid=3836258810193119360
for tbl in ["gaiadr4.ap_xp","gaiadr4.xp_summary","gaiadr4.ap_class","gaiadr4.oa_neuron_xp_spectra"]:
    tap(f"SELECT * FROM {tbl} WHERE source_id={sid}", f"control_bright_{tbl.replace('.','_')}.txt")
# also counts in cone for ap_xp joined? cone on gaia_source then ap filter by matching ids later - here simple count ap_xp for that sid done above; also G limit probe: count ap_xp rows total (may be large, COUNT only)
tap("SELECT COUNT(*) AS n FROM gaiadr4.ap_xp WHERE source_id IS NOT NULL","count_ap_xp_total.txt")
print("done")
