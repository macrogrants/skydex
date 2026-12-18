import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json, io, time, datetime, requests, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4m13spec")
TAP="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"; HDR={"User-Agent":"sky-gaiadr4m13spec/1.0"}
def simtap(ra,dec):
    cq=chr(39)
    adql="SELECT main_id, otype, ra, dec FROM basic WHERE 1=CONTAINS(POINT("+cq+"ICRS"+cq+",ra,dec),CIRCLE("+cq+"ICRS"+cq+","+format(float(ra),".6f")+","+format(float(dec),".6f")+","+format(2.0/3600,".6f")+"))"
    r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=adql),headers=HDR,timeout=120)
    if r.status_code!=200 or r.text.lstrip().startswith("<"): raise RuntimeError(f"status {r.status_code} {r.text[:120]!r}")
    return pd.read_csv(io.StringIO(r.text))
simb=pd.read_csv(os.path.join(ROOT,"work/m13/ext/simbad_field_0p75deg.csv"))
canrow=simb.iloc[0]
try:
    can=simtap(float(canrow.ra),float(canrow.dec)); canok=len(can)>=1
except Exception as e:
    canok=False; print("canary fail",e,flush=True)
print("SIMBAD canary",canrow.main_id,"PASS" if canok else "FAIL",flush=True)
rows=[]
if canok:
    C=pd.read_csv(os.path.join(W,"claimed_nonoverlap.csv"),low_memory=False,dtype={"source_id":str}).head(30)
    for _,r in C.iterrows():
        time.sleep(0.6)
        try:
            d=simtap(float(r.ra),float(r.dec))
            rows.append({"source_id":str(r.source_id),"n_hits":int(len(d)),"hits":d.head(3).to_dict("records")})
        except Exception as e:
            rows.append({"source_id":str(r.source_id),"n_hits":"NOT_CHECKED","err":str(e)[:120]})
        print(rows[-1],flush=True)
pd.DataFrame(rows).to_csv(os.path.join(W,"simbad_claimed.csv"),index=False)
summ=json.load(open(os.path.join(W,"novelty_summary.json")))
nhit=sum(1 for x in rows if isinstance(x.get("n_hits"),int) and x["n_hits"]>0)
summ["SIMBAD_status"]=f"checked via Harvard TAP (sibling query form, canary PASS on on-disk field row {canrow.main_id}) {datetime.datetime.utcnow().date().isoformat()}: {nhit}/{len(rows)} claimed rows with a <2arcsec hit" if canok else "NOT_CHECKED (canary FAIL)"
summ["SIMBAD_hits"]=int(nhit); summ["SIMBAD_rows"]=int(len(rows))
json.dump(summ,open(os.path.join(W,"novelty_summary.json"),"w"),indent=1,default=str)
print(summ["SIMBAD_status"],flush=True)
