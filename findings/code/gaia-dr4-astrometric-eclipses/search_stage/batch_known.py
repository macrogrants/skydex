"""Fast batched catalogue pre-filter (VizieR CfA mirror, 25 positions per query). Usage: batch_known.py IN.csv OUT.csv
IN needs source_id, ra, dec. Adds a column per catalogue with match counts within 10" in *result* tables only; a catalogue whose
query fails is marked UNAVAILABLE for every row (never 0).
2026-12-11 fix: target-list tables (e.g. J/ApJS/279/50/table2, ~900k unvetted TESS targets; J/A+A/652/A120/oba-cat, all OBA stars)
are skipped, every returned table is counted (not only the first), and the radius is 10" (20" caught neighbours)."""
import sys, time, numpy as np, pandas as pd
from astroquery.vizier import Vizier
from astropy.coordinates import SkyCoord
import astropy.units as u
CATS = {"vsx": "B/vsx/vsx", "asassn": "II/366/catv2021", "prsa22": "J/ApJS/258/16", "ijspeert21": "J/A+A/652/A120", "j279_50": "J/ApJS/279/50",
        "j167_192": "J/AJ/167/192", "j912_123": "J/ApJ/912/123", "kostov22": "J/ApJS/259/66", "solanki25": "J/ApJS/276/17", "gaia3_veb": "I/358/veb", "gcvs": "B/gcvs/gcvs_cat"}
NON_RESULT_TABLES = {"J/ApJS/279/50/table2", "J/A+A/652/A120/oba-cat"}
V = Vizier(columns=["_q", "_r"], row_limit=-1, vizier_server="vizier.cfa.harvard.edu", timeout=300)
t = pd.read_csv(sys.argv[1]).reset_index(drop=True)
sc = SkyCoord(t.ra.values, t.dec.values, unit="deg")
at_for = SkyCoord(42.7891932, -38.0813208, unit="deg")
for key, cat in CATS.items():
    cnt = np.zeros(len(t), int); ok = True
    def q(coords, i0):
        for k in range(6):
            try:
                r = V.query_region(coords, radius=10 * u.arcsec, catalog=cat)
                for tb in r:
                    if tb.meta.get("name") in NON_RESULT_TABLES: continue
                    for x in set(np.asarray(tb["_q"]) - 1 + i0): cnt[x] += 1
                return True
            except Exception:
                time.sleep(10 * (k + 1))
        return False
    for i in range(0, len(t), 25):
        if not q(sc[i:i + 25], i):                        # chunk failed: fall back to single positions
            if not all(q(sc[j:j + 1], j) for j in range(i, min(i + 25, len(t)))): ok = False; break
    t[key] = cnt if ok else "UNAVAILABLE"
    print(key, "ok" if ok else "UNAVAILABLE", int((cnt > 0).sum()), flush=True)
t["any_known"] = (t[list(CATS)].apply(lambda c: pd.to_numeric(c, errors="coerce")).fillna(1) > 0).any(axis=1)
t.to_csv(sys.argv[2], index=False); print(int((~t.any_known).sum()), "of", len(t), "unmatched in all catalogues")
