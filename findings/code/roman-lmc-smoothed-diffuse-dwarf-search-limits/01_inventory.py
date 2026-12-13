import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Inventory of muse_snr tiles for muse_lmcsmooth (RULES.md footprint).
Read-only reuse of work/muse_snr/tiles/*.npz; writes tiles_inventory.csv
with included (082m68*) and excluded tiles flagged."""
import sys
sys.path.insert(0, "code/muse_lmcsmooth")
import numpy as np, pandas as pd, glob, os
from lmclib import load_tile, loadgate

print("load1", loadgate(), flush=True)
rows = []
for f in sorted(glob.glob("work/muse_snr/tiles/*.npz")):
    d, meta = load_tile(f)
    meta["tile_file"] = f
    meta["included"] = meta["cell"].startswith("082m68")
    rows.append(meta)
df = pd.DataFrame(rows)
os.makedirs("work/muse_lmcsmooth", exist_ok=True)
df.to_csv("work/muse_lmcsmooth/tiles_inventory.csv", index=False)
inc = df[df.included]
print(f"tiles total {len(df)} included {len(inc)} excluded {len(df)-len(inc)}")
print(inc.groupby("visit").size())
print("excluded visits/cells:")
print(df[~df.included].groupby(df[~df.included].cell.str.split("x").str[0]).size())
print(f"RA inc {inc.ra_c.min():.3f}..{inc.ra_c.max():.3f} Dec {inc.dec_c.min():.3f}..{inc.dec_c.max():.3f}")
print(f"gross area deg2 {len(inc)*250*250*(20*0.05495286556586298)**2/3600**2:.4f}")
print(f"snr-valid binned area (included) deg2 {inc.valid_frac_binned.sum()*250*250*(20*0.05495286556586298)**2/3600**2:.4f}")
