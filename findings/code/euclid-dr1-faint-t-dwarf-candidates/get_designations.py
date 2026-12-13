"""Official Euclid DR1 designations (and full MER rows) for the final list via 2" IRSA TAP cones (60 s timeout)."""
import sys, os, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__)); import irsa
k = pd.read_csv(sys.argv[1])
def one(r):
    for a in range(3):
        try:
            d = irsa.sync(f"SELECT * FROM {irsa.MER} WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra},{r.dec},{2/3600}))=1", timeout=90)
            return d[d.object_id == r.object_id]
        except Exception as e: err = e
    return pd.DataFrame({'object_id': [r.object_id], 'err': [str(err)[:100]]})
with ThreadPoolExecutor(3) as ex: res = list(ex.map(one, [r for r in k.itertuples()]))
pd.concat(res).to_csv(sys.argv[2], index=False); print('done')
