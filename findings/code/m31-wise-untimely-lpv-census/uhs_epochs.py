"""Per-band observation dates for the UHS frame sets that contain census stars. Output cache/deblend/uhs_epochs.csv"""
from pathlib import Path
import re, requests, pandas as pd
O = Path(__file__).resolve().parents[1] / "cache/deblend"
def sql(q):
    r = requests.post("http://wsa.roe.ac.uk:8080/wsa/WSASQL", data=dict(database="UHSDR3", sqlstmt=q, formaction="freeform", format="CSV", compress="NONE", emailAddress="", rows="1"), timeout=500)
    m = re.findall(r'href="([^"]+\.csv[^"]*)"', r.text)
    return requests.get(m[0], timeout=300).text if m else "ERR " + re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))[-500:]
F = pd.read_csv(O / "uhs.csv", skipinitialspace=True).frameSetID.unique(); rows = []
for i in range(0, len(F), 200):
    ids = ",".join(str(int(x)) for x in F[i:i + 200])
    for b in "jhk":
        t = sql(f"SELECT l.frameSetID, m.mjdObs FROM uhsMergeLog AS l, Multiframe AS m WHERE l.{b}mfID=m.multiframeID AND l.{b}mfID>0 AND l.frameSetID IN ({ids})")
        if t.startswith("ERR"): print(b, t); continue
        for l in t.splitlines():
            if l and not l.startswith("#"): a = l.split(","); rows.append((int(a[0]), b.upper(), float(a[1])))
E = pd.DataFrame(rows, columns=["frameSetID", "band", "mjd"]).pivot_table(index="frameSetID", columns="band", values="mjd"); E.to_csv(O / "uhs_epochs.csv"); print(len(F), len(E)); print(E.describe().round(0).to_string())
