"""WDS (VizieR B/wds/wds, CfA mirror) entries within 20" of each primary's J2000 position; flag an entry whose
last separation is within 25% of ours. usage: python3 09_wds.py <pairs.csv> <out.tsv>"""
import sys, math, time, urllib.request, urllib.parse
import pandas as pd
P = pd.read_csv(sys.argv[1]); out = open(sys.argv[2], "w"); out.write("prim_id\tcomp_id\tsep\tstatus\twds_match\twds_all\n")
for r in P.itertuples():
    ra = r.ra_p - r.pmra_p * (r.ref_epoch_p - 2000) / 3.6e6 / math.cos(math.radians(r.dec_p)); dec = r.dec_p - r.pmdec_p * (r.ref_epoch_p - 2000) / 3.6e6
    u = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?" + urllib.parse.urlencode({"-source": "B/wds/wds", "-c": f"{ra:.5f} {dec:+.5f}", "-c.rs": 20, "-out": "WDS,Disc,Comp,Obs2,sep2,mag2"})
    for attempt in range(3):  # a server-side error page is a failed lookup, never a "no match"
        try:
            t = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (generic research client)"}), timeout=60).read().decode()
            st = "ok" if ("#INFO" in t or "#RESOURCE" in t) and not any(k in t for k in ("STDB_ERR", "no connection", "connect error")) else "error"
        except Exception as e:
            t, st = "", "error"
        if st == "ok": break
        time.sleep(10)
    if st != "ok": t = ""
    rows = [l.split("\t") for l in t.splitlines() if l and not l.startswith("#")][3:]
    m = [x for x in rows if len(x) > 4 and x[4].strip() and abs(float(x[4]) - r.sep_arcsec) < 0.25 * r.sep_arcsec + 1]
    out.write(f"{r.prim_id}\t{r.comp_id}\t{r.sep_arcsec:.2f}\t{st}\t{' | '.join(' '.join(y.strip() for y in x) for x in m)}\t{' | '.join(' '.join(y.strip() for y in x) for x in rows)}\n"); out.flush(); time.sleep(0.5)
