import requests,time,csv,io,re,sys
from g1 import UA,G
def q(s,tries=4):
    for i in range(tries):
        try:
            r=requests.post(G,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":s},headers=UA,timeout=200)
            time.sleep(1)
            if r.status_code==200: return 200,r.text
            err=(r.status_code, re.sub(r"\s+"," ",r.text)[-200:])
        except Exception as e: err=(-1,repr(e)[:150])
        time.sleep(8*(i+1))
    return err
ids={"201T":"4743048525186099712","201N":"4743048525185311360","249T":"2466416825501114112","154T":"6605089814922920192","154N":"6605089814922594944"}
lst=",".join(ids.values())
skip={"correlations","latent_coordinates","latent_coordinates_error"}
for t in sys.argv[1:]:
    s,txt=q(f"SELECT TOP 20 * FROM gaiadr4.{t} WHERE source_id IN ({lst})")
    if s!=200: print("##",t,"FAILED",s,txt,flush=True); continue
    rows=list(csv.DictReader(io.StringIO(txt)))
    print("##",t,200,len(rows),flush=True)
    for r in rows: print({k:v for k,v in r.items() if v!="" and k not in skip},flush=True)
