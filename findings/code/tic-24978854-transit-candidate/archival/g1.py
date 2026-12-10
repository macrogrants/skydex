import sys, requests, time
UA={"User-Agent":"python-requests (archive-check)"}
G="https://gea.esac.esa.int/tap-server/tap/sync"
def q(s, url=G):
    r=requests.post(url,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":s},headers=UA,timeout=300); time.sleep(1); return r.status_code, r.text
if __name__=="__main__":
    print(q("SELECT table_name FROM tap_schema.tables WHERE schema_name='gaiadr4'")[1])
    for ra,dec in ((36.783221,-54.415871),(29.496100,-7.428113),(345.948043,-30.136657)):
        for rel in ("gaiadr3","gaiadr4"):
            print(rel, q(f"SELECT * FROM {rel}.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{6/3600}))")[1])
