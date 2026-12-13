import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import time, requests, pathlib
OUT=pathlib.Path("work/muse_gaia4xp")
UA={"User-Agent":"sky-gaia4xp/1.0"}
def tap(adql,name):
    url="https://gea.esac.esa.int/tap-server/tap/sync"
    r=requests.get(url,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=600)
    (OUT/name).write_text(r.text if r.status_code==200 else f"HTTP {r.status_code}\n"+r.text[:2000])
    print(name,r.status_code,len(r.content),r.text[:200].replace("\n"," | "),flush=True); time.sleep(2); return r
cols="source_id,ra,dec,ref_epoch,parallax,parallax_error,pmra,pmdec,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,teff,logg,mh,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar"
# split each failing box in RA halves, G<22.5 to reduce size (XP/photometry-relevant; fainter Gaia cannot match bright Roman sample usefully - stated)
for prog,(ra0,ra1,dc0,dc1) in {"1049":(149.5,151.0,1.5,3.0),"1062":(57.5,60.5,-50.5,-48.2)}.items():
    parts=[]
    mid=(ra0+ra1)/2
    for k,(a,b) in enumerate([(ra0,mid),(mid,ra1)]):
        r=tap(f"SELECT TOP 300000 {cols} FROM gaiadr4.gaia_source WHERE ra BETWEEN {a} AND {b} AND dec BETWEEN {dc0} AND {dc1} AND phot_g_mean_mag<22.5", f"gaia_dr4_box_{prog}_part{k}.csv")
        if r.status_code==200: parts.append((OUT/f"gaia_dr4_box_{prog}_part{k}.csv").read_text())
    if parts:
        txt=parts[0]+"\n".join("\n".join(p.splitlines()[1:]) for p in parts[1:])
        # ensure trailing newline handling
        (OUT/f"gaia_dr4_box_{prog}.csv").write_text(txt)
        print(prog,"combined lines",txt.count("\n"),flush=True)
print("done")
