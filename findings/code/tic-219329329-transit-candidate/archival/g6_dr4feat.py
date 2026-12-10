"""D11b: Gaia DR4 rows of vari_classifier_feature and vari_summary for the two stars (ESA Gaia TAP, sync then async)."""
import json, sys
from tap import tap, tap_async, GAIA
out = {}
for sid in ("6507925182103208960", "6463295902052743296"):
    o = {}
    for t in ("vari_classifier_feature", "vari_summary", "vari_gvd_classifier_feature"):
        q = f"SELECT * FROM gaiadr4.{t} WHERE source_id={sid}"
        try:
            try: T = tap(GAIA, q, tries=2)
            except Exception: T = tap_async(GAIA.replace("sync", "sync"), q, maxwait=400)
            o[t] = [{k: (None if str(r[k]) in ("--", "") else (r[k].item() if hasattr(r[k], "item") else str(r[k]))) for k in T.colnames} for r in T]
        except Exception as e: o[t] = "error " + repr(e)[:200]
        print(sid, t, (len(o[t]) if isinstance(o[t], list) else o[t]), flush=True)
    out[sid] = o
json.dump(out, open("dr4_feat.json", "w"), indent=1, default=str)
