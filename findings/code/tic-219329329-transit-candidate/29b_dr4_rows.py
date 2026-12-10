"""Step 29b: full rows of the Gaia DR4 variability tables that hold the candidates, and the list of DR4 tables with epoch data."""
import sys, json
from tap import tap, GAIA
def rows(t): return [{k: (None if str(r[k]) in ("--", "nan", "") else (r[k].item() if hasattr(r[k], "item") else str(r[k]))) for k in t.colnames} for r in t]
out = {"tables_epoch": [str(x["table_name"]) for x in tap(GAIA, "SELECT table_name FROM tap_schema.tables WHERE schema_name = \x27gaiadr4\x27") if any(k in str(x["table_name"]) for k in ("epoch", "rvs", "radial"))]}
for sid, tabs in ((6507925182103208960, ["vari_classifier_result", "vari_rad_vel_statistics", "vari_unsupervised", "vari_summary"]), (6463295902052743296, ["vari_rotation_modulation", "vari_rad_vel_statistics", "vari_summary"])):
    out[str(sid)] = {}
    for t in tabs:
        try: out[str(sid)][t] = rows(tap(GAIA, "SELECT * FROM gaiadr4.%s WHERE source_id = %d" % (t, sid)))
        except Exception as e: out[str(sid)][t] = "error " + repr(e)[:100]
json.dump(out, open(sys.argv[1], "w"), indent=1, default=str)
for k, v in out.items():
    print(k)
    if isinstance(v, list): print("  ", v); continue
    for t, r in v.items(): print("  ", t, json.dumps([{a: b for a, b in x.items() if b is not None} for x in r] if isinstance(r, list) else r, default=str)[:1800])
