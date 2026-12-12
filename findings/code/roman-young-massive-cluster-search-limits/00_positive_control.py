import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import requests, io, datetime, numpy as np, pandas as pd
UA={"User-Agent":"python-requests"}
TARGETS={
 "NGC1433":dict(ra=55.506354,dec=-47.222014,dist=9.04),
 "NGC3213":dict(ra=155.322197,dec=19.651721,dist=21.984),
 "NGC7145":dict(ra=328.334196,dec=-47.882563,dist=23.60),
 "PGC028923":dict(ra=150.043203,dec=2.155949,dist=27.79),
}
def tap(q):
    r=requests.get("https://simbad.harvard.edu/simbad/sim-tap/sync",params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q},headers=UA,timeout=90)
    r.raise_for_status()
    return r.text.strip()
now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
lines=[f"SIMBAD positive-control cones {now} UTC (read-only TAP, generic UA)"]
rows=[]
ctl_ok=False
try:
    ctl=tap("SELECT TOP 5 main_id,ra,dec,otype FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',55.506354,-47.222014,0.0167))=1")
    lines.append("CONTROL NGC1433 60arcsec cone:\n"+ctl)
    ctl_ok=("NGC  1433" in ctl) or ("NGC 1433" in ctl)
    lines.append(f"control pass (NGC 1433 returned): {ctl_ok}")
except Exception as e:
    lines.append(f"CONTROL FAILED: {e!r}")
for name,cfg in TARGETS.items():
    ka=206265.0/(cfg["dist"]*1e3)
    rdeg=20*ka/3600.0
    try:
        t=tap(f"SELECT TOP 200 main_id,ra,dec,otype FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{cfg['ra']},{cfg['dec']},{rdeg:.6f}))=1")
        lines.append(f"{name} disc cone r={rdeg:.4f}deg (20kpc):\n{t}")
        try:
            d=pd.read_csv(io.StringIO(t))
            for _,r in d.iterrows():
                sep=np.hypot((r.ra-cfg["ra"])*np.cos(np.radians(cfg["dec"])),r.dec-cfg["dec"])*3600
                rows.append(dict(target=name,main_id=str(r.main_id),ra=float(r.ra),dec=float(r.dec),otype=str(r.otype),sep_arcsec=float(sep)))
        except Exception as e:
            lines.append(f"parse failed {name}: {e!r}")
    except Exception as e:
        lines.append(f"{name} cone FAILED (not checked): {e!r}")
R=pd.DataFrame(rows)
os.makedirs("work/muse_ymclusters/results",exist_ok=True)
R.to_csv("work/muse_ymclusters/results/simbad_disc_cones.csv",index=False)
open("work/muse_ymclusters/results/simbad_positive_control.txt","w").write("\n".join(lines)+"\n")
# known cluster/HII-like subset
if len(R):
    sub=R[R.otype.str.contains(r"Cl|HII|Em|PN|SNR|reg",case=False,na=False)]
    sub.to_csv("work/muse_ymclusters/results/simbad_known_cluster_hii.csv",index=False)
    print(f"control_ok={ctl_ok} total rows={len(R)} cluster/HII-like={len(sub)}")
    print(sub.to_string(index=False) if len(sub) else "no cluster/HII-typed SIMBAD object in disc cones")
else:
    print("no rows; cones failed? see txt")
print("\n".join(lines)[:4000])
