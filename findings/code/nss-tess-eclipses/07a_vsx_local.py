"""Step 7a: cut the AAVSO VSX bulk file (CDS B/vsx vsx.dat, version 2026-10-18, taken from the Harvard VizieR
mirror) down to entries within ~3 arcmin of any sample star -> cats/vsx_near.csv. The live VSX API put up a
bot challenge after ~160 queries on 2026-12-09, so the bulk file is the first-pass VSX check."""
import csv, numpy as np, math
cells = set()
for r in csv.DictReader(open("sample_gaia.csv")):
    ra, dec = float(r["ra"]), float(r["dec"])
    cd = max(math.cos(math.radians(dec)), 0.01)
    j = int(math.floor(dec * 20))
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            cells.add((int(math.floor((ra * cd) * 20)) + di, j + dj))
n = k = 0
with open("cats/vsx.dat", "rb") as f, open("cats/vsx_near.csv", "w") as o:
    w = csv.writer(o); w.writerow(["oid", "name", "varflag", "ra", "dec", "type", "period"])
    for l in f:
        n += 1
        try:
            ra = float(l[42:51]); dec = float(l[52:61])
        except ValueError:
            continue
        cd = max(math.cos(math.radians(dec)), 0.01)
        if (int(math.floor(ra * cd * 20)), int(math.floor(dec * 20))) in cells:
            k += 1
            w.writerow([l[0:8].decode().strip(), l[9:39].decode("latin1").strip(), l[40:41].decode(), ra, dec, l[62:92].decode("latin1").strip(), l[158:177].decode().strip()])
print("VSX rows read", n, "kept", k)
