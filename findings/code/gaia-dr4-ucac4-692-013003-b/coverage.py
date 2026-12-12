"""Coverage of the chunked scans: for each HEALPix level-3 pixel, the fraction of its area covered by chunk files
(any level 3-8) for kind prim / pool. usage: python3 coverage.py chunks_dir out.json"""
import sys, os, re, json
files = os.listdir(sys.argv[1]); have = {"prim": set(), "pool": set()}
for f in files:
    m = re.match(r"(prim|pool)_L(\d)_(\d+)\.csv(\.gz)?$", f)
    if m: have[m.group(1)].add((int(m.group(2)), int(m.group(3))))
def frac(kind, L, p):
    if (L, p) in have[kind]: return 1.0
    if L >= 8: return 0.0
    return sum(frac(kind, L + 1, 4 * p + k) for k in range(4)) / 4
out = {}
for kind in ("prim", "pool"):
    fr = {p: frac(kind, 3, p) for p in range(768)}
    out[kind] = dict(sky_fraction=round(sum(fr.values()) / 768, 4), full=sum(v == 1 for v in fr.values()),
                     partial={p: round(v, 3) for p, v in fr.items() if 0 < v < 1}, none=[p for p, v in fr.items() if v == 0])
json.dump(out, open(sys.argv[2], "w"), indent=1)
print({k: (v["sky_fraction"], v["full"], len(v["partial"]), len(v["none"])) for k, v in out.items()})
