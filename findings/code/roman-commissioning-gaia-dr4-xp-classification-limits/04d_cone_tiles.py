import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import time, requests, pathlib, io
import pandas as pd, numpy as np
OUT=pathlib.Path("work/muse_gaia4xp")
UA={"User-Agent":"sky-gaia4xp/1.0"}
def tap(adql):
    url="https://gea.esac.esa.int/tap-server/tap/sync"
    r=requests.get(url,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=300)
    return r
cols="source_id,ra,dec,ref_epoch,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,teff,logg,mh,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar"
def tiles(ra0,ra1,dc0,dc1):
    ras=np.arange(ra0-0.2,ra1+0.21,0.7); dcs=np.arange(dc0-0.2,dc1+0.21,0.7)
    return [(float(a),float(d)) for a in ras for d in dcs]
for prog,(ra0,ra1,dc0,dc1) in {"1049":(149.5,151.0,1.5,3.0),"1062":(57.5,60.5,-50.5,-48.2)}.items():
    frames=[]
    for a,d in tiles(ra0,ra1,dc0,dc1):
        r=tap(f"SELECT TOP 200000 {cols} FROM gaiadr4.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{a:.3f},{d:.3f},0.5))=1")
        print(prog,a,d,r.status_code,len(r.content),flush=True)
        if r.status_code==200:
            try: frames.append(pd.read_csv(io.StringIO(r.text),dtype={"source_id":str}))
            except Exception as e: print("parse err",e,flush=True)
        time.sleep(0.5)
    if frames:
        g=pd.concat(frames).drop_duplicates("source_id")
        g=g[(g.ra>=ra0)&(g.ra<=ra1)&(g.dec>=dc0)&(g.dec<=dc1)]
        g.to_csv(OUT/f"gaia_dr4_box_{prog}.csv",index=False)
        print(prog,"union dedup in-box",len(g),flush=True)
print("done")
