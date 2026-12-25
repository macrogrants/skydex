"""Helper: run SQL on the public WFCAM open-time archive (WSA database WFCAMOPENTIME), return a DataFrame."""
import re, io, requests, pandas as pd
def wsa(q, db="WFCAMOPENTIME", timeout=60):
    r = requests.post("http://wsa.roe.ac.uk:8080/wsa/WSASQL", data=dict(database=db, sqlstmt=q, formaction="freeform", format="CSV", compress="NONE", emailAddress="", rows="1"), timeout=timeout)
    m = re.search(r'href="?(http[^">\s]*\.csv[^">\s]*)', r.text)
    if not m: raise RuntimeError(re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", r.text))[600:1500])
    t = requests.get(m.group(1), timeout=timeout).text.splitlines()
    i = max(k for k, l in enumerate(t[:60]) if l.startswith("#"))
    head = t[i].lstrip("#").strip()
    return pd.read_csv(io.StringIO("\n".join([head] + t[i+1:])), skipinitialspace=True)
