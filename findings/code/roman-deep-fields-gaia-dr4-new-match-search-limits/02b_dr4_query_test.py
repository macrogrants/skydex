import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import requests, time
UA={"User-Agent":"sky-gaia4new/1.0"}
EP="https://gea.esac.esa.int/tap-server/tap/sync"
COLS="source_id,ra,dec,pmra,pmra_error,pmdec,pmdec_error,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,ruwe,ref_epoch"
# one small tile: dec 1.2-1.7, ra 149.0-149.625 (1049 SW corner)
adql=f"SELECT {COLS} FROM gaiadr4.gaia_source WHERE ra BETWEEN 149.0 AND 149.625 AND dec BETWEEN 1.2 AND 1.45"
t0=time.time()
try:
    r=requests.get(EP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=180)
    print("sync small tile: HTTP",r.status_code,"len",len(r.text),"elapsed",round(time.time()-t0,1),"s head:",r.text[:200].replace(chr(10)," | "))
except Exception as e:
    print("sync small tile FAIL",repr(e),"elapsed",round(time.time()-t0,1))
