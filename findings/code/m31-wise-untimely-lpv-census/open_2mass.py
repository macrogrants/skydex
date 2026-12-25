"""2MASS calibrators (AAA, 11.5 < K < 14.2) over the open-time footprint, by strips."""
import io, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
def go(a):
    q = f"SELECT ra,dec,j_m,h_m,k_m FROM fp_psc WHERE ra>={a} AND ra<{a+1} AND dec BETWEEN 34.3 AND 49.3 AND k_m BETWEEN 11.5 AND 14.2 AND ph_qual='AAA' AND cc_flg='000'"
    for k in range(3):
        try: return pd.read_csv(io.StringIO(requests.post("https://irsa.ipac.caltech.edu/TAP/sync", data=dict(FORMAT="csv", QUERY=q), timeout=80).text))
        except Exception as e: err = e
    print("FAILED", a, err)
with ThreadPoolExecutor(5) as ex: d = pd.concat([x for x in ex.map(go, range(4, 18)) if x is not None])
d.to_csv("cache/jhk/twomass_cal.csv", index=False); print(len(d))
