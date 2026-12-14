"""Grid of ANTARES catalog_search calls (each ~1" radius) covering a 5" disc around each candidate; reports any TNS object. usage: antares_tnsgrid.py SHEET.csv OUT.csv"""
import sys,json,time,urllib.request,numpy as np,pandas as pd
from concurrent.futures import ThreadPoolExecutor
d=pd.read_csv(sys.argv[1]); d=d[d.tier.isin(['A','B'])]
st=1.35/3600; R=5.0/3600
def get(u):
    for t in range(5):
        try: return json.load(urllib.request.urlopen(u,timeout=120))
        except Exception: time.sleep(4*(t+1))
    return None
jobs=[]
for r in d.itertuples():
    for i in range(-4,5):
        for j in range(-4,5):
            dx,dy=i*st,j*st
            if (dx*dx+dy*dy)**0.5>R+st/2: continue
            jobs.append((r.coord_name,r.ra+dx/np.cos(np.radians(r.dec)),r.dec+dy))
def one(job):
    n,ra,dec=job; j=get(f"https://api.antares.noirlab.edu/v2/catalog_search/{ra:.7f}/{dec:.7f}")
    if j is None: return (n,ra,dec,"ERROR","")
    hits=[]
    for x in j.get("data",[]):
        a=x.get("attributes",x)
        if a.get("catalog_name")=="tns_public_objects":
            p=a["properties"]; hits.append(f"{p['name_prefix']} {p['name']} [{p['internal_names']}]")
    return (n,ra,dec,"ok"," | ".join(hits))
with ThreadPoolExecutor(8) as ex: res=list(ex.map(one,jobs))
o=pd.DataFrame(res,columns=["name","ra","dec","status","tns"]); o.to_csv(sys.argv[2],index=False)
print(len(o),"queries; errors:",(o.status!="ok").sum())
print(o.groupby("name").agg(n=("status","size"),err=("status",lambda s:(s!="ok").sum()),tns=("tns",lambda s:"; ".join(sorted(set(x for x in s if x))))).to_string())
