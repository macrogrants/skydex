"""Find DESI DR1 spectra (SPARCL) of Gaia DR3 carbon-star LPVs (is_cstar) that have Gaia RVS velocities.
Input cache/cstar/gaia_cstar_rv.csv; output cache/cstar/desi_cstar_match.csv. 2.9 arcsec boxes."""
import time, numpy as np, pandas as pd
from sparcl.client import SparclClient
c = SparclClient()
import glob, os
from astropy.table import Table
# read the saved Gaia chunks; skip stars already searched in an earlier run
t = pd.concat([Table.read(f).to_pandas() for f in glob.glob("cache/cstar/chunks/*.ecsv") if len(Table.read(f))], ignore_index=True)
t = t[(t.dec > -15) & (t.b.abs() > 15)].rename(columns={"radial_velocity": "rv_", "radial_velocity_error": "rv_err_"})
t["radial_velocity"], t["radial_velocity_error"] = t.rv_, t.rv_err_
done_f = "cache/cstar/desi_searched.txt"
done = set(open(done_f).read().split()) if os.path.exists(done_f) else set()
t = t[~t.source_id.astype(str).isin(done)]
print("to search", len(t), flush=True)
rows, d = [], 0.0008
for k, r in enumerate(t.itertuples()):
    dra = d / np.cos(np.radians(r.dec))
    for a in range(3):
        try:
            res = c.find(outfields=['sparcl_id','targetid','ra','dec','spectype','redshift','specprimary'],
                         constraints={'data_release':['DESI-DR1'],'ra':[r.ra-dra, r.ra+dra],'dec':[r.dec-d, r.dec+d]})
            break
        except Exception as e:
            print("retry", k, str(e)[:80], flush=True); time.sleep(10)
    else:
        continue
    for x in res.records:
        rows.append(dict(source_id=r.source_id, gaia_ra=r.ra, gaia_dec=r.dec, G=r.phot_g_mean_mag, rv=r.radial_velocity,
                         rv_err=r.radial_velocity_error, sparcl_id=x.sparcl_id, targetid=x.targetid, spectype=x.spectype,
                         redshift=x.redshift, specprimary=x.specprimary))
    if k % 100 == 0: print(k, len(rows), flush=True)
old = pd.read_csv("cache/cstar/desi_cstar_match.csv") if os.path.exists("cache/cstar/desi_cstar_match.csv") else pd.DataFrame()
pd.concat([old, pd.DataFrame(rows)]).to_csv("cache/cstar/desi_cstar_match.csv", index=False)
open(done_f, "a").write("\n".join(map(str, t.source_id)) + "\n")
print("done", len(rows), "spectra of", len({r['source_id'] for r in rows}), "stars")
