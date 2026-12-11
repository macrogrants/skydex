"""Fetch the public inputs into ./inputs: the nine-survey nightly light curve from Skydex PR #218 (pinned commit,
sha256 checked) and the GALEX NUV count (-nd-cnt) and relative-response (-nd-rrhr) maps from MAST for AIS_213 tile 85
(coadd and visits 0001, 0002) and the deep MIS tile MISGCSN3_11968_0214. Needs astroquery."""
import hashlib, pathlib, urllib.request
from astroquery.mast import Observations
from astropy.coordinates import SkyCoord

OUT = pathlib.Path("inputs"); (OUT / "galex").mkdir(parents=True, exist_ok=True)
CSV = ("https://raw.githubusercontent.com/astronomy-AI/skydex/a850afb097edcf1beb2272d3b32573cbc9cb8069/findings/followups/"
       "gaia-dr4-728670102601913728/code/91yr-galex-uv-phase-flip-and-dust-physics/unified_optical_nightly_clean.csv")
SHA = "a5c9fb0e77d4905141d43940b20971319e68824baf82b2f78214a5ee582b955f"
data = urllib.request.urlopen(CSV, timeout=60).read()
assert hashlib.sha256(data).hexdigest() == SHA, "nightly light curve changed since our analysis"
(OUT / "unified_optical_nightly_clean.csv").write_bytes(data)

WANT = {f"{stem}-nd-{kind}.fits.gz" for kind in ("cnt", "rrhr")
        for stem in ("AIS_213_sg85", "AIS_213_0001_sg85", "AIS_213_0002_sg85", "MISGCSN3_11968_0214")}
obs = Observations.query_region(SkyCoord(156.444968, 27.054524, unit="deg"), radius="0.02 deg")
obs = obs[obs["obs_collection"] == "GALEX"]
prods = Observations.get_product_list(obs)
prods = prods[[str(f) in WANT for f in prods["productFilename"]]]
got = set()
for row in prods:
    name = str(row["productFilename"])
    if name in got:
        continue
    Observations.download_file(row["dataURI"], local_path=str(OUT / "galex" / name))
    got.add(name)
missing = WANT - got
print(f"downloaded {len(got)} GALEX maps" + (f"; MISSING {sorted(missing)}" if missing else ""))
