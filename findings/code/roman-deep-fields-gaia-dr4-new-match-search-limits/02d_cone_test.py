import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import requests, time, sys
UA={"User-Agent":"sky-gaia4new/1.0"}
EP="https://gea.esac.esa.int/tap-server/tap/sync"
COLS="source_id,ra,dec,pmra,pmra_error,pmdec,pmdec_error,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,ruwe,ref_epoch"
for rad in (0.1,0.25,0.5):
    adql=f"SELECT {COLS} FROM gaiadr4.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',150.25,2.25,{rad}))=1"
    t0=time.time()
    try:
        r=requests.get(EP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=180)
        n=len(r.text.strip().splitlines())-1 if r.status_code==200 else -1
        print(f"cone r={rad}deg HTTP {r.status_code} rows={n} elapsed={time.time()-t0:.1f}s head={r.text[:120]!r}",flush=True)
        if rad==0.5 and r.status_code==200:
            open("work/muse_gaia4new/gaia/cone_test_05.csv","w").write(r.text)
    except Exception as e:
        print(f"cone r={rad} FAIL {e!r} elapsed={time.time()-t0:.1f}",flush=True)
