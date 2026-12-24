"""All UHS DR3 (UKIRT, ~0.8" seeing) J/H/K sources within 15" of each census star, from the WSA freeform SQL page.
Batched boxes, cached per batch. Output cache/deblend/uhs.csv"""
from pathlib import Path
import io, re, time, numpy as np, pandas as pd, requests
B = Path(__file__).resolve().parents[1]; O = B / "cache/deblend/uhs"; O.mkdir(parents=True, exist_ok=True)
D = pd.read_csv(B / "results/census_periods2.csv").sort_values(["field", "ra"]).reset_index(drop=True)
C = "sourceID,ra,dec,epoch,jAperMag3,jAperMag3Err,hAperMag3,hAperMag3Err,kAperMag3,kAperMag3Err,jppErrBits,hppErrBits,kppErrBits,mergedClass,pStar,priOrSec,frameSetID"
def sql(q):
    r = requests.post("http://wsa.roe.ac.uk:8080/wsa/WSASQL", data=dict(database="UHSDR3", sqlstmt=q, formaction="freeform", format="CSV", compress="NONE", emailAddress="", rows="1"), timeout=400)
    m = re.findall(r'href="([^"]+\.csv[^"]*)"', r.text)
    if not m: return None, re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))[-400:]
    return requests.get(m[0], timeout=300).text, None
n = 40; todo = [D.iloc[i:i + n] for i in range(0, len(D), n)]
for i, g in enumerate(todo):
    f = O / f"{i:03d}.csv"
    if f.exists(): continue
    w = " OR ".join(f"(ra BETWEEN {r.ra-15/3600/np.cos(np.radians(r.dec)):.6f} AND {r.ra+15/3600/np.cos(np.radians(r.dec)):.6f} AND dec BETWEEN {r.dec-15/3600:.6f} AND {r.dec+15/3600:.6f})" for r in g.itertuples())
    for a in range(4):
        try: t, e = sql(f"SELECT {C} FROM uhsSource WHERE (priOrSec=0 OR priOrSec=frameSetID) AND ({w})")
        except Exception as x: t, e = None, str(x)[:200]
        if t: break
        time.sleep(10 * (a + 1))
    if not t: print(i, "FAILED", e, flush=True); continue
    rows = [l for l in t.splitlines() if l and not l.startswith("#")]; f.write_text(C + "\n" + "\n".join(rows)); print(i, len(rows), flush=True)
A = pd.concat([pd.read_csv(f, skipinitialspace=True) for f in sorted(O.glob("*.csv"))]).drop_duplicates("sourceID"); A.to_csv(O.parent / "uhs.csv", index=False); print("total", len(A), "batches", len(list(O.glob("*.csv"))), "of", len(todo))
