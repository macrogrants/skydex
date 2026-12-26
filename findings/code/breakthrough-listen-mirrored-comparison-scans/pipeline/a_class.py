# second, separately written classification of every GBT scan with a HIP label, straight from the archive listing
import json,gzip,glob,re,csv,collections,pickle
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.time import Time
import astropy.units as u
hip={}
for l in open("../data/hip2.tsv"):
    p=l.rstrip("\n").split("\t")
    if len(p)>=6 and p[0].strip().isdigit():
        try: hip[int(p[0])]=[float(x) for x in p[1:5]]
        except ValueError: pass
scan={}
for f in glob.glob("../cache/list_HDF5_filterbank/*.gz"):
    for x in json.load(gzip.open(f)):
        if x["telescope"]!="GBT" or x["ra"] is None or x["mjd"]>58300: continue
        g=re.search(r"guppi_(\d{5})_(\d{5})_(.*?)_(\d{4})\.",x["url"])
        if not g: continue
        k=(int(g[1]),int(g[2]),round((x["center_freq"] or 0)/500))
        s=scan.setdefault(k,dict(sess=x["url"].split("/")[4],name=x["target"],mjd=x["mjd"],ra=set(),de=set(),n=int(g[4]),fc=x["center_freq"],urls=[]))
        s["ra"].add(round(x["ra"],3)); s["de"].add(round(x["decl"],3)); s["urls"].append(x["url"]) if x["url"].endswith("0002.h5") and "bldata" in x["url"] else None
rows=[]
for k,s in scan.items():
    g=re.fullmatch(r"(?i)HIP_?\s?(\d+)[A-Z]{0,2}",s["name"])
    if not g or int(g[1]) not in hip: continue
    h=int(g[1]); ra,de,pr,pd=hip[h]; y=(s["mjd"]-48348.5625)/365.25
    d=de+pd*y/3.6e6; r=ra+pr*y/3.6e6/np.cos(np.radians(de)); hr=min(s["ra"]); hd=[*s["de"]]
    kind="ok" if all(abs(q-d)<0.035 for q in hd) else "mirror" if d<0 and all(abs(q+d)<0.035 for q in hd) else "other"
    rows.append((k,h,s["name"],s["mjd"],r,d,hr,hd,kind,s["fc"],s["n"],s["urls"]))
c=collections.Counter((r[8],"S" if r[5]<0 else "N") for r in rows); print(c)
M=sorted([r for r in rows if r[8]=="mirror" and abs(r[5])>1],key=lambda r:r[3])
print("mirror, |dec|>1:",len(M),"stars",len({r[1] for r in M}),Time(M[0][3],format="mjd").iso,Time(M[-1][3],format="mjd").iso)
print("mirror |dec|<=1:",sum(r[8]=="mirror" and abs(r[5])<=1 for r in rows))
print("decs",min(r[5] for r in M),max(r[5] for r in M))
pickle.dump((scan,rows),open("out/scan.pkl","wb"))
