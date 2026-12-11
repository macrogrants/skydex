# Build the known-companion truth list for the blind-recovery test.
# Sources (VizieR, CfA mirror): Rothermich+ 2024 (J/AJ/167/253 table1), Deacon+ 2014 (J/ApJ/792/119 table12).
import numpy as np, io, re
from astropy.table import Table
from astropy.coordinates import SkyCoord
import astropy.units as u
def tables(fn):
    txt=open(fn).read().split("#Table")[1:]
    out={}
    for blk in txt:
        name=blk.split(":")[0].strip()
        lines=[l for l in blk.split("\n")[1:] if l and not l.startswith("#")]
        if len(lines)<4: continue
        hdr=lines[0].split("\t"); rows=[l.split("\t") for l in lines[3:]]
        rows=[r for r in rows if len(r)==len(hdr)]
        out[name]=Table(rows=rows,names=hdr,dtype=[str]*len(hdr))
    return out
rows=[]
t=tables("raw/known/J_AJ_167_253.tsv")["J_AJ_167_253_table1"]
host={}
for r in t:
    s=int(r["Syst"])
    if r["SepA"].strip()=="":
        if s not in host: host[s]=r
    elif r["ID"].strip().startswith("CWISE"):
        h=host.get(s)
        try:
            rows.append(dict(ref="Rothermich+2024",name=r["ID"].strip(),ra=float(r["_RA"]),dec=float(r["_DE"]),spt=r["SpType"].strip(),
                 sep=float(r["SepA"]),host=h["ID"].strip() if h is not None else "",epoch=2015.4))
        except ValueError: pass
t=tables("raw/known/J_ApJ_792_119.tsv")["J_ApJ_792_119_table12"]
for r in t:
    if r["n_DEJ2000"].strip(): continue   # position is that of the primary, not usable for a blind positional match
    c=SkyCoord(r["RAJ2000"].strip().strip(chr(34)),r["DEJ2000"].strip().strip(chr(34)),unit=(u.hourangle,u.deg))
    rows.append(dict(ref="Deacon+2014 t12",name=r["ID"].strip(),ra=c.ra.deg,dec=c.dec.deg,spt=r["SpTypeC"].strip(),sep=float(r["Sepa"]),host=r["SimbadName"].strip(),epoch=2000.0))
T=Table(rows=rows); print(len(T), {k:int((T["ref"]==k).sum()) for k in set(T["ref"])})
T.write("raw/truth.csv",overwrite=True)
