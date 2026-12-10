# All Gaia DR3 primaries (not in the white-dwarf list), sorted by descending total PM, split into 3 interleaved streams.
import numpy as np
from astropy.table import Table
t = Table.read("raw/primaries_gaiadr3.fits"); wd = Table.read("raw/prim_wd.fits")
pm = np.hypot(t["pmra"], t["pmdec"])
keep = ~np.isin(np.array(t["source_id"], dtype="int64"), np.array(wd["pid"], dtype="int64"))
print("all", len(t), "in WD list", int((~keep).sum()))
t = t[keep]; pm = pm[keep]; o = np.argsort(-pm); t = t[o]
out = Table({"pid": np.array(t["source_id"], dtype="int64"), "ra": t["ra"], "dec": t["dec"], "plx": t["parallax"],
             "pmra": t["pmra"], "pmdec": t["pmdec"], "gmag": t["phot_g_mean_mag"], "bp_rp": t["bp_rp"], "ruwe": t["ruwe"]})
out["rad_deg"] = np.minimum(10000.0 * out["plx"] / 1000.0, 300.0) / 3600.0
out.write("raw/prim_all.fits", overwrite=True)
for k in range(3):
    out[k::3].write(f"raw/prim_all_s{k}.fits", overwrite=True)
print(len(out))
