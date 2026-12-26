# list every public file (metadata only) in MJD windows; the server gives at most 10,000 rows per request, so full windows are halved. One request at a time, 1.2 s apart, cached.
# usage: harvest.py <types> <mjd0> <mjd1> <step> [seconds budget]
import json,os,time,urllib.request,urllib.parse,sys,gzip
B="http://seti.berkeley.edu/opendata/api/query-files"
T,A0,A1,STEP=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); BUD=float(sys.argv[5]) if len(sys.argv)>5 else 1e9
D="cache/list_"+T.replace(",","_").replace(" ","_"); os.makedirs(D,exist_ok=True); LIM=10000; t0=time.time()
def get(a,b):
    f=f"{D}/{a:.4f}_{b:.4f}.json.gz"
    if os.path.exists(f): return
    if time.time()-t0>BUD: print("budget used, stop at",a); sys.exit(0)
    q={"target":"","limit":LIM,"time-start":a,"time-end":b,"file-types":T}
    u=B+"?"+urllib.parse.urlencode(q)
    for k in range(4):
        try: r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"generic-astro-client/1.0"}),timeout=300)); break
        except Exception as e: print("retry",a,b,e,flush=True); time.sleep(10*(k+1))
    else: raise SystemExit("failed")
    d=r.get("data",[]); time.sleep(1.2)
    if len(d)>=LIM and b-a>0.02:
        m=(a+b)/2; get(a,m); get(m,b); return
    keep=[{k:x[k] for k in ("id","target","telescope","mjd","ra","decl","center_freq","file_type","size","url","quality")} for x in d]
    with gzip.open(f+".tmp","wt") as g: json.dump(keep,g)
    os.rename(f+".tmp",f); print(a,b,len(d),round(time.time()-t0),flush=True)
a=A0
while a<A1: get(a,a+STEP); a+=STEP
print("done",round(time.time()-t0))
