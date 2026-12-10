# Build the page plot data (Dec or RA offset vs epoch) from the epoch astrometry.
# usage: 14_page_plot.py <ps1det.csv> <astrometry.json> <out.json> [dec|ra]   (config may carry extra_epochs: [{label, year, ra, dec, err}])
import sys, csv, json, math
ps1 = list(csv.DictReader(open(sys.argv[1]))); A = json.load(open(sys.argv[2])); cfg = A["config"]
AX = sys.argv[4] if len(sys.argv) > 4 else "dec"; ra0 = cfg["ra0"]; cdec = math.cos(math.radians(cfg["dec0"]))
dec0 = cfg["dec0"]; yr = lambda mjd: 2000.0 + (mjd - 51544.5) / 365.25
P = []
for r in ps1:
    try: t, dec, e, q = float(r["obsTime"]), (float(r["dec"]) if AX == "dec" else dec0 + (float(r["ra"]) - ra0) * cdec), float(r["decErr"] if AX == "dec" else r["raErr"]), float(r["psfQfPerfect"])
    except Exception: continue
    if e <= 0 or e > 0.5 or q < 0.85: continue
    P.append([round(yr(t), 3), round((dec - dec0) * 3600, 3), round(math.hypot(e, 0.02), 3)])
P.sort()
N = [[round(yr(v["mjd"]), 3), v["ddec" if AX == "dec" else "dra"], v["e_ddec" if AX == "dec" else "e_dra"]] for v in A["neowise_visits"]]
tm = cfg["twomass"]; T = [[round(yr(tm["mjd"]), 3), round(((tm["dec"] - dec0) if AX == "dec" else (tm["ra"] - ra0) * cdec) * 3600, 3), tm["err"]]]
X = [[e["year"], round(((e["dec"] - dec0) if AX == "dec" else (e["ra"] - ra0) * cdec) * 3600, 3), e["err"], e["label"]] for e in cfg.get("extra_epochs", [])]
t_cw = cfg["epoch_catwise"]; mu = cfg["primary"]["pmdec" if AX == "dec" else "pmra"] / 1000.0
L = [[t, round(mu * (t - t_cw), 3)] for t in (1998.0, 2026.0)]
json.dump(dict(twomass=T, ps1=P, neowise=N, gaia_track=L, extra=X, axis=AX), open(sys.argv[3], "w"), indent=0)
print(len(P), len(N), T, L)
