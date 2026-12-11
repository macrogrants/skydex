"""Build the viewer_data plot block (RA and Dec offsets vs epoch) from a 10_epochs.py JSON.
usage: python3 13_page_plot.py <epochs.json> <axis ra|dec>   -> prints YAML"""
import sys, json, math
from collections import defaultdict
d = json.load(open(sys.argv[1])); ax = sys.argv[2]
ra0, de0 = d["dr4"]["ra"], d["dr4"]["dec"]; c = math.cos(math.radians(de0))
pp = d["primary_pm"][0 if ax == "ra" else 1]
off = lambda p: (p["ra"] - ra0) * c * 3600 if ax == "ra" else (p["dec"] - de0) * 3600
L = [f"    - label: Primary's Gaia DR4 motion ({pp:+.1f} mas/yr), drawn through the companion's DR4 position", "      style: line", "      color: '#64748b'", "      points:",
     f"      - [1997.0, {pp * (1997.0 - 2017.5) / 1000:.3f}]", f"      - [2019.0, {pp * (2019.0 - 2017.5) / 1000:.3f}]",
     "    - label: No motion", "      style: line", "      color: '#cbd5e1'", "      points:", "      - [1997.0, 0.0]", "      - [2019.0, 0.0]"]
groups = defaultdict(list)
for p in d["points"]:
    k = "Pan-STARRS1 DR2 detections (nightly means)" if p["src"].startswith("PS1") else p["src"].split(" (")[0]
    groups[k].append(p)
col = {"2MASS": "#dc2626", "Pan-STARRS1": "#1d4ed8", "VHS": "#b45309"}
for k, P in groups.items():
    L += [f"    - label: {k.replace('2MASS ', '2MASS J')}" if k.startswith("2MASS") else f"    - label: {k}", f"      color: '{next(v for kk, v in col.items() if k.startswith(kk))}'", "      points:"]
    if k.startswith("Pan"):
        nights = defaultdict(list)
        for p in P: nights[round(p["t"], 3)].append(p)
        for t in sorted(nights):
            q = nights[t]; w = [1 / x["err"] ** 2 for x in q]
            m = sum(off(x) * wi for x, wi in zip(q, w)) / sum(w); e = (1 / sum(w)) ** 0.5
            L.append(f"      - [{t:.3f}, {m:.3f}, {e:.3f}]")
    else:
        for p in P: L.append(f"      - [{p['t']:.3f}, {off(p):.3f}, {p['err']:.3f}]")
L += ["    - label: Gaia DR4 (2017.5)", "      color: '#059669'", "      points:", "      - [2017.5, 0.0, 0.001]"]
print("\n".join(L))
