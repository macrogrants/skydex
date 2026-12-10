"""SDSS-V DR19 and DR20 (and legacy via has_legacy_data) coverage through the public valis API cone search (5 and 10 arcsec)."""
from common import *
import os
OUT="../out/xmatch"; os.makedirs(OUT,exist_ok=True)
ALL=dict(TARGETS); ALL.update(CONTROLS)
res={}
for name,t in ALL.items():
    res[name]={}
    for rel in ("DR19","DR20"):
        for rad in (5,10):
            u=f"https://api.sdss.org/valis/query/cone?ra={t['ra']}&dec={t['dec']}&radius={rad}&units=arcsec&release={rel}"
            try:
                r=requests.get(u,headers=UA,timeout=60)
                if r.status_code==200: s,rows="OK",r.json()
                else: s,rows=f"FAIL: HTTP {r.status_code} {r.text[:150]}",[]
            except Exception as e: s,rows="FAIL: "+str(e)[:120],[]
            res[name][f"{rel}_r{rad}"]=dict(status=s,rows=rows,query=u,when=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()))
            obs=[x for x in rows if x.get("has_been_observed")]
            print(f"{name} {rel} r={rad}\" -> {s} catalogue entries={len(rows)} observed={len(obs)}", [ (x['sdss_id'],x.get('in_boss'),x.get('in_apogee'),x.get('release'),x.get('mjd'),round(x.get('distance',0)*3600,2)) for x in rows]); sys.stdout.flush()
            time.sleep(0.5)
json.dump(res,open(f"{OUT}/sdss_valis.json","w"),indent=0)
