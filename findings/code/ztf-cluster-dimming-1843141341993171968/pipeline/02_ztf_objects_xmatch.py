#!/usr/bin/env python3
"""Cross-match the member sample to IRSA ztf_objects_dr24 (TAP upload, 1.5 arcsec cone),
in chunks, to learn which ZTF field/CCD/quadrant/filter light-curve files hold each member.
Usage: 02_ztf_objects_xmatch.py <sample.csv> <outdir> [chunk=4000] [workers=2]"""
import pandas as pd, requests, io, time, sys, os
from concurrent.futures import ThreadPoolExecutor
from astropy.table import Table
src,out=sys.argv[1],sys.argv[2]; chunk=int(sys.argv[3]) if len(sys.argv)>3 else 4000; nw=int(sys.argv[4]) if len(sys.argv)>4 else 2
os.makedirs(out,exist_ok=True)
m=pd.read_csv(src)
Q=("SELECT u.sid,o.oid,o.ra,o.dec,o.field,o.ccdid,o.qid,o.filtercode,o.nobsrel,o.ngoodobsrel,o.medianmag,o.medianabsdev,o.maxmag,o.minmag,o.magrms "
   "FROM ztf_objects_dr24 o, TAP_UPLOAD.up u WHERE CONTAINS(POINT(o.ra,o.dec),CIRCLE(u.ra,u.dec,0.000417))=1")
def run(i):
    fn=f"{out}/chunk_{i:04d}.csv"
    if os.path.exists(fn): return
    s=m.iloc[i*chunk:(i+1)*chunk]
    for att in range(5):
        try:
            t=Table({"sid":s.GaiaDR3.values.astype("int64"),"ra":s.RA_ICRS.values,"dec":s.DE_ICRS.values})
            b=io.BytesIO(); t.write(b,format="votable"); b.seek(0)
            t0=time.time()
            r=requests.post("https://irsa.ipac.caltech.edu/TAP/sync",data={"QUERY":Q,"FORMAT":"csv","UPLOAD":"up,param:up"},files={"up":b},
                            headers={"User-Agent":"astro-research-script/1.0"},timeout=900)
            if r.status_code==200 and r.text.startswith("sid,oid"):
                open(fn+".tmp","w").write(r.text); os.rename(fn+".tmp",fn)
                print(time.strftime("%H:%M:%S"),"chunk",i,"rows",r.text.count("\n")-1,"t",round(time.time()-t0),flush=True); return
            print("chunk",i,"bad",r.status_code,r.text[:200].replace("\n"," "),flush=True)
        except Exception as e: print("chunk",i,"err",repr(e)[:200],flush=True)
        time.sleep(20*(att+1))
    print("chunk",i,"FAILED",flush=True)
n=(len(m)+chunk-1)//chunk
with ThreadPoolExecutor(nw) as ex: list(ex.map(run,range(n)))
print("done",flush=True)
