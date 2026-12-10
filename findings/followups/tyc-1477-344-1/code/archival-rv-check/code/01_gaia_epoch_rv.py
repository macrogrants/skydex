"""Fetch Gaia DR4 EPOCH_PARAMETERS_RVS_SINGLE (per-transit RVs) for the six targets + controls."""
from common import *
import zipfile, os
DS="https://gea.esac.esa.int/data-server/data"
OUT="../out/gaia_epoch"; os.makedirs(OUT,exist_ok=True)
def fetch(sid, rtype="EPOCH_PARAMETERS_RVS_SINGLE", tries=int(os.environ.get("TRIES","40"))):
    p=f"{OUT}/{rtype}_{sid}.zip"
    if os.path.exists(p): return "CACHED",p
    last=""
    for i in range(tries):
        try:
            r=requests.post(DS,data={"RETRIEVAL_TYPE":rtype,"ID":str(sid),"RELEASE":"Gaia DR4","DATA_STRUCTURE":"DATAMODEL_GAIA","FORMAT":"csv","USE_ZIP_ALWAYS":"true","VALID_DATA":"false"},headers=UA,timeout=150)
            last=f"HTTP {r.status_code} len {len(r.content)}"
            try:
                z=zipfile.ZipFile(io.BytesIO(r.content))
                if z.testzip() is None:
                    open(p,"wb").write(r.content); return "OK",p
            except zipfile.BadZipFile: pass
        except Exception as e: last=str(e)[:100]
        time.sleep(8)
    return "FAIL: "+last,None
order=["tyc-1477-344-1","gaia-bh-4041396","gaia-dr4-5805568321200905728","tyc-5538-1204-1","hd-241325","desi-2305843022006328308","Gaia BH1","Gaia BH2","Gaia BH3"]
allt=dict(TARGETS); allt.update(CONTROLS); allt={k:allt[k] for k in (sys.argv[1:] or order)}
for name,t in allt.items():
    s,p=fetch(t["gaia"])
    n=0; cols=[]
    if p:
        z=zipfile.ZipFile(p); names=z.namelist()
        cs=[x for x in names if x.lower().endswith(".csv")]
        if cs:
            rows=list(csv.DictReader(io.StringIO(z.read(cs[0]).decode()))); n=len(rows); cols=list(rows[0].keys()) if rows else []
        else: names=names
    print(name,t["gaia"],s,"rows",n, "files", (names if p else None)); 
    if cols: print("   cols",cols)
    sys.stdout.flush()
