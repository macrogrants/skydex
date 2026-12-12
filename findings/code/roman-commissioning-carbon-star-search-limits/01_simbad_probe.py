import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, datetime, requests, pandas as pd
S=requests.Session(); S.headers["User-Agent"]="python-requests"
EP="https://simbad.harvard.edu/simbad/sim-tap/sync"
def q(adql):
    try:
        r=S.post(EP, data=dict(request="doQuery", lang="adql", format="csv", query=adql), timeout=90)
        print("status", r.status_code, "len", len(r.text))
        print(r.text[:2000])
        if r.status_code==200 and not r.text.lstrip().startswith("<"):
            return pd.read_csv(io.StringIO(r.text))
    except Exception as e:
        print("EXC", e)
    return None
print(datetime.datetime.now(datetime.timezone.utc).isoformat())
print("== control 3C273 cone ==")
q("SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 187.2282, 2.0524, 0.028)) = 1")
print("== schema-ish: CW Leo / IRC+10216 ==")
q("SELECT main_id, ra, dec, otype, sp_type FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 146.988, 13.278, 0.1)) = 1")
print("== fields C* boxes ==")
fields={"1049":(149.63,150.86,1.66,2.89),"1062":(58.03,59.76,-49.88,-48.76),"1084":(261.09,267.30,72.26,73.86)}
for prog,(r0,r1,d0,d1) in fields.items():
    rc=(r0+r1)/2; dc=(d0+d1)/2; rad=((r1-r0)**2+(d1-d0)**2)**0.5/2+0.05
    for ot in ["C*","Mi*"]:
        print(prog, ot, rc, dc, rad)
        d=q(f"SELECT main_id, ra, dec, otype, sp_type FROM basic WHERE otype='{ot}' AND CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {rc}, {dc}, {rad})) = 1")
        if d is not None:
            d.to_csv(f"work/muse_carbonstars/simbad_{prog}_{ot.replace(chr(42),chr(120))}.csv", index=False)
            print(d.to_string())
