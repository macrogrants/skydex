import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import requests, time, sys
UA={"User-Agent":"sky-gaia4new/1.0"}
BASE="https://gea.esac.esa.int/tap-server/tap/async"
COLS="source_id,ra,dec,pmra,pmra_error,pmdec,pmdec_error,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,ruwe,ref_epoch"
adql=f"SELECT {COLS} FROM gaiadr4.gaia_source WHERE ra BETWEEN 149.0 AND 149.625 AND dec BETWEEN 1.2 AND 1.45"
s=requests.Session(); s.headers.update(UA)
t0=time.time()
r=s.post(BASE,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql,"PHASE":"RUN"},timeout=120)
print("POST async:",r.status_code,"url:",r.url,"elapsed",round(time.time()-t0,1))
print("headers Location:",r.headers.get("Location"))
print("body head:",r.text[:500].replace("\n"," | "))
job=r.url.rstrip("/")
print("JOB URL:",job)
for i in range(60):
    time.sleep(10)
    try:
        ph=s.get(job+"/phase",timeout=60)
        phase=ph.text.strip()
    except Exception as e:
        phase=f"ERR {e!r}"
    print(f"poll {i} phase={phase} elapsed={round(time.time()-t0)}",flush=True)
    if phase=="COMPLETED":
        res=s.get(job+"/results/result",timeout=300)
        print("RESULT HTTP",res.status_code,"len",len(res.text),"lines",len(res.text.strip().splitlines()) if res.text.strip() else 0)
        print(res.text[:300])
        open("work/muse_gaia4new/gaia/async_test_tile.csv","w").write(res.text)
        break
    if phase in ("ERROR","ABORTED"):
        print("job failed phase",phase); er=s.get(job+"/error",timeout=60); print(er.text[:2000]); break
