import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import time, requests, pathlib
OUT=pathlib.Path("work/muse_gaia4xp")
UA={"User-Agent":"sky-gaia4xp/1.0"}
def tap(adql,name,timeout=180):
    t0=time.time(); url="https://gea.esac.esa.int/tap-server/tap/sync"
    try:
        r=requests.get(url,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=timeout)
        (OUT/name).write_text(r.text if r.status_code==200 else f"HTTP {r.status_code}\n"+r.text[:1000])
        print(name,r.status_code,f"{time.time()-t0:.1f}s",len(r.content),r.text[:250].replace("\n"," | "),flush=True)
    except Exception as e:
        print(name,"EXC",f"{time.time()-t0:.1f}s",repr(e)[:200],flush=True)
    time.sleep(1)
cols="source_id,ra,dec,ref_epoch,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,teff,logg,mh,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar"
tap("SELECT COUNT(*) AS n FROM gaiadr4.gaia_source WHERE ra BETWEEN 149.5 AND 151.0 AND dec BETWEEN 1.5 AND 3.0","probe_count_1049box.txt")
tap(f"SELECT TOP 10 {cols} FROM gaiadr4.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',150.25,2.25,0.5))=1","probe_cone_1049.txt")
tap("SELECT COUNT(*) AS n FROM gaiadr4.gaia_source WHERE ra BETWEEN 57.5 AND 60.5 AND dec BETWEEN -50.5 AND -48.2","probe_count_1062box.txt")
tap(f"SELECT TOP 10 {cols} FROM gaiadr4.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',59.0,-49.35,0.5))=1","probe_cone_1062.txt")
# minimal cols box 1049
tap("SELECT TOP 300000 source_id,ra,dec,pmra,pmdec,phot_g_mean_mag,bp_rp FROM gaiadr4.gaia_source WHERE ra BETWEEN 149.5 AND 151.0 AND dec BETWEEN 1.5 AND 3.0","probe_mincols_1049.txt")
print("done")
