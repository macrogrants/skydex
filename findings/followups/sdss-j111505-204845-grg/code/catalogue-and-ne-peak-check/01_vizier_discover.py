"""List VizieR catalogues matching giant-radio-galaxy keywords (discovery step).
Usage: 01_vizier_discover.py <vizier-server-host>   (CDS Strasbourg was down on 2026-12-10 UTC; mirrors used)"""
import sys
from astroquery.vizier import Vizier
server = sys.argv[1]
v = Vizier(vizier_server=server, timeout=180)
out = {}
KW = ["giant radio galaxies", "giant radio galaxy", "giant radio sources", "GRG", "giant radio quasars",
      "giant radio", "megaparsec radio", "LoTSS-DR3", "LoTSS DR3", "LoTSS giant", "LoTSS radio galaxies",
      "DRAGN", "double radio sources", "extended radio galaxies", "radio galaxy zoo", "RACS giant",
      "ASKAP giant radio", "MeerKAT giant radio", "FRII"]
for kw in KW:
    try:
        cats = v.find_catalogs(kw, max_catalogs=500)
        for k, c in cats.items():
            out.setdefault(k, {"desc": c.description, "kw": []})["kw"].append(kw)
        print(f"OK   {kw!r}: {len(cats)}", file=sys.stderr)
    except Exception as e:
        print(f"FAIL {kw!r}: {e!r}", file=sys.stderr)
for k in sorted(out):
    print(f"{k}\t{out[k]['desc']}\t{';'.join(out[k]['kw'])}")
