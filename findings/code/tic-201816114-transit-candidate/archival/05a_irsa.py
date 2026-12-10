"""D11 step 5a: 2MASS PSC and CatWISE2020 rows near each star from IRSA TAP (cone 6 arcsec). Saves irsa_<tic>.json."""
import requests, time, csv, io, json, sys
from stars import STARS
UA = {"User-Agent": "python-requests (archive-check)"}; U = "https://irsa.ipac.caltech.edu/TAP/sync"
def q(s):
    r = requests.get(U, params={"QUERY": s, "FORMAT": "CSV"}, headers=UA, timeout=120); time.sleep(1)
    return r.status_code, r.text
for tic, C in STARS.items():
    o = {}
    for tab, cols in (("fp_psc", "designation,ra,dec,j_m,j_msigcom,h_m,h_msigcom,k_m,k_msigcom,ph_qual,rd_flg,bl_flg,cc_flg,jdate"), ("catwise_2020", "source_name,ra,dec,w1mpro,w1sigmpro,w2mpro,w2sigmpro,pmra,pmdec")):
        s, t = q(f"SELECT {cols} FROM {tab} WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{C['ra']},{C['dec']},{6/3600}))=1")
        o[tab] = list(csv.DictReader(io.StringIO(t))) if s == 200 else f"FAILED {s} {t[:200]}"; print(tic, tab, o[tab], flush=True)
    json.dump(o, open(f"irsa_{tic}.json", "w"), indent=1)
