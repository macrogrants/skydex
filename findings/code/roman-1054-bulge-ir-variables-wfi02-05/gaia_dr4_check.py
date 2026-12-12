"""Gaia DR4 check for the WFI02-05 candidates: nearest DR4 source within 1", its phot_variable_flag, and any row in
gaiadr4.vari_summary / vari_classifier_result / vari_eclipsing_binary. Canary: WFI02 1527 = Gaia DR3/DR4
4057471448666696320, a known Gaia eclipsing binary. Usage: python scripts/gaia_dr4_check.py -> data/gaia_dr4_check_wfi02-05.csv"""
import datetime, numpy as np, pandas as pd
from astroquery.gaia import Gaia
K = pd.read_csv("findings-drafts/code/roman-1054-bulge-ir-variables-wfi02-05/candidates.csv", dtype={"det": str})
cols = [c.name.lower() for c in Gaia.load_table("gaiadr4.gaia_source").columns]
want = [c for c in ("source_id", "ra", "dec", "phot_g_mean_mag", "phot_variable_flag") if c in cols]
print("DR4 gaia_source has phot_variable_flag:", "phot_variable_flag" in cols)
rows = []
for r in K.itertuples():
    q = (f"SELECT {', '.join(want)} FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra}, {r.dec}, {1/3600}))")
    try:
        G = Gaia.launch_job(q).get_results().to_pandas(); G.columns = [c.lower() for c in G.columns]; err = ""
    except Exception as e:
        G = pd.DataFrame(); err = repr(e)[:80]
    if len(G):
        G["sep"] = np.hypot((G.ra - r.ra) * np.cos(np.radians(r.dec)), G.dec - r.dec) * 3600; g = G.sort_values("sep").iloc[0]
        rows.append(dict(det=r.det, star=r.star, tier=r.tier, dr4_source_id=int(g.source_id), sep=round(float(g.sep), 3),
                         g=float(g.get("phot_g_mean_mag", np.nan)), var_flag=str(g.get("phot_variable_flag", "")), status="match"))
    else:
        rows.append(dict(det=r.det, star=r.star, tier=r.tier, dr4_source_id=None, status="error: " + err if err else "no-match"))
R = pd.DataFrame(rows); ids = [int(x) for x in R.dr4_source_id.dropna()]
for tab in ("vari_summary", "vari_classifier_result", "vari_eclipsing_binary"):
    sel = "source_id, best_class_name" if tab == "vari_classifier_result" else "source_id"
    try:
        t = Gaia.launch_job_async(f"SELECT {sel} FROM gaiadr4.{tab} WHERE source_id IN ({','.join(map(str, ids))})").get_results().to_pandas()
    except Exception as e:
        print(tab, "ERROR", repr(e)[:100]); R[tab] = "error"; continue
    t.columns = [c.lower() for c in t.columns]
    R[tab] = R.dr4_source_id.isin(t.source_id) if len(t) else False
    if len(t) and "best_class_name" in t: R = R.merge(t[["source_id", "best_class_name"]].rename(columns={"source_id": "dr4_source_id"}), on="dr4_source_id", how="left")
R["queried_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
can = R[(R.det == "02") & (R.star == 1527)].iloc[0]
print("canary 1527:", can.to_dict())
R.to_csv("data/gaia_dr4_check_wfi02-05.csv", index=False)
print("DR4 counterpart within 1\":", R.dr4_source_id.notna().sum(), "of", len(R))
print(R[R[["vari_summary", "vari_classifier_result", "vari_eclipsing_binary"]].any(axis=1) | R.var_flag.eq("VARIABLE")].to_string(index=False))
