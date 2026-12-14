"""Live VSX cone search (radius arcsec) for candidates. usage: vsx_live.py CAND.csv RADIUS_ARCSEC"""
import sys, json, time, urllib.request, numpy as np, pandas as pd
c = pd.read_csv(sys.argv[1], dtype={"diaObjectId": str}); R = float(sys.argv[2])
for r in c.itertuples():
    u = f"https://vsx.aavso.org/index.php?view=api.list&ra={r.ra:.5f}&dec={r.dec:.5f}&radius={R/3600:.5f}&format=json"
    for t in range(3):
        try: d = json.load(urllib.request.urlopen(u, timeout=60)); break
        except Exception as e: d = None; time.sleep(5)
    objs = (d or {}).get("VSXObjects", {})
    objs = objs.get("VSXObject", []) if isinstance(objs, dict) else []
    out = []
    for o in objs:
        sep = np.hypot((float(o["RA2000"]) - r.ra) * np.cos(np.radians(r.dec)), float(o["Declination2000"]) - r.dec) * 3600
        out.append(f'{o["Name"]} [{o.get("VariabilityType","")}] {o.get("MaxMag","")}-{o.get("MinMag","")} sep={sep:.1f}"')
    print(r.diaObjectId, f"{r.ra:.5f} {r.dec:.5f}", " | ".join(out) if out else ("none" if d else "ERR"))
