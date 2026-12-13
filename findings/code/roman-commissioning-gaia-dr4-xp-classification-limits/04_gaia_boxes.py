import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import time, requests, pathlib
OUT=pathlib.Path("work/muse_gaia4xp")
UA={"User-Agent":"sky-gaia4xp/1.0"}
# datalink probe (single, control source only)
try:
    r=requests.get("https://gea.esac.esa.int/data-server/datalink", params={"ID":"3836258810193119360","RESPONSEFORMAT":"json"}, headers=UA, timeout=60)
    (OUT/"datalink_control.txt").write_text(f"HTTP {r.status_code} len={len(r.content)}\n"+r.text[:8000])
    print("datalink",r.status_code,len(r.content),r.text[:600].replace("\n"," "),flush=True)
except Exception as e:
    (OUT/"datalink_control.txt").write_text(f"ERROR {e!r}")
    print("datalink ERROR",e,flush=True)
time.sleep(1)
def tap(adql,name):
    url="https://gea.esac.esa.int/tap-server/tap/sync"
    r=requests.get(url,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=600)
    (OUT/name).write_text(r.text)
    print(name,r.status_code,len(r.content),r.text[:200].replace("\n"," | "),flush=True)
    time.sleep(1); return r
BOXES={"1049":(149.5,151.0,1.5,3.0),"1062":(57.5,60.5,-50.5,-48.2),"1084":(260.5,268.0,71.7,74.4)}
cols="source_id,ra,dec,ref_epoch,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,teff,logg,mh,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar"
for prog,(ra0,ra1,dc0,dc1) in BOXES.items():
    tap(f"SELECT TOP 400000 {cols} FROM gaiadr4.gaia_source WHERE ra BETWEEN {ra0} AND {ra1} AND dec BETWEEN {dc0} AND {dc1}", f"gaia_dr4_box_{prog}.csv")
print("done")
