"""Public catalogue links for the WFCAM open-time stacks that contain census stars (WSA Archive Listing form, not logged in)."""
import re, html, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
need = set(";".join(pd.read_csv("results/open_epochs.csv").frames).split(";"))
def lst(a):
    p = dict(database="WFCAMOPENTIME", programmeID="1000", po="", dlFile="n", openTimeID="", userSelect="default", showCal="n", showConf="n", obsType="object", frameType="stack", filterID=str(a[2]),
      minRA=a[0], maxRA=a[1], formatRA="hours", minDec="34", maxDec="49", formatDec="degrees", startDay="1", startMonth="1", startYear="2005", endDay="31", endMonth="12", endYear="2014", dep="0", mfid="", fsid="", rows="1000")
    t = html.unescape(requests.post("http://wsa.roe.ac.uk:8080/wsa/ImageList", data=p, timeout=55).text)
    return [(m, u) for u, m in re.findall(r'href="?(http://wsa\.roe\.ac\.uk/cgi-bin/fits_download\.cgi\?file=[^" >]*_cat\.fits&MFID=(\d+)[^" >]*)', t)]
A = [(a, b, f) for a, b in ((0.3, 0.65), (0.65, 0.7499), (0.75, 1.2)) for f in (3, 4, 5)]
with ThreadPoolExecutor(4) as ex: L = [x for r in ex.map(lst, A) for x in r]
d = pd.DataFrame(L, columns=["mfid", "url"]).drop_duplicates("mfid"); d["needed"] = d.mfid.isin(need); d.to_csv("cache/jhk/cat_links.csv", index=False)
print("frames needed", len(need), "links listed", len(d), "needed and public", d.needed.sum())
u = d[d.needed].url.iloc[0]; r = requests.get(u, timeout=55); open("cache/jhk/test_cat.fits", "wb").write(r.content); print(len(r.content)/1e6, "MB")
from astropy.io import fits
h = fits.open("cache/jhk/test_cat.fits"); h.info(); print(h[1].columns.names); x = h[1].header
for k in ("FILTER","MJD-OBS","MAGZPT","MAGZRR","EXP_TIME","APCOR1","APCOR3","APCOR4","SEEING","PERCORR","STDCRMS","RCORE","AMSTART","EXTINCT"): print(k, x.get(k, h[0].header.get(k)))
