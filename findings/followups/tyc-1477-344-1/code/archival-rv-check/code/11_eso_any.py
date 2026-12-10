"""ESO raw archive, any instrument, SCIENCE frames within 20 arcsec of each target: instrument counts (catches spectrographs not in the named list)."""
from common import *
import math
ESO="https://archive.eso.org/tap_obs"; out={}
ALL=dict(TARGETS); ALL["Gaia BH2"]=CONTROLS["Gaia BH2"]
for name,t in ALL.items():
    r=20/3600; dra=r/math.cos(math.radians(t["dec"]))
    q=f"select instrument, dp_tech, count(*) as n, min(mjd_obs) as mjd_min, max(mjd_obs) as mjd_max from dbo.raw where ra between {t['ra']-dra:.6f} and {t['ra']+dra:.6f} and dec between {t['dec']-r:.6f} and {t['dec']+r:.6f} and dp_cat='SCIENCE' group by instrument, dp_tech"
    s,rows=tap(ESO,q,timeout=100); out[name]=dict(status=s,rows=rows,query=q,when=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()))
    print(name,s,[(x["instrument"],x["dp_tech"],x["n"]) for x in rows]); sys.stdout.flush()
json.dump(out,open("../out/xmatch/eso_any_instrument.json","w"),indent=0)
