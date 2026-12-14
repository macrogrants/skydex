import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import pathlib, sys, json
sys.path.insert(0, "code/muse_gaiadr4eclipticapclass")
from taplib import tapdf, STATE, LOG
from aplib import OUT, XP, load_apclass
import pandas as pd, numpy as np
OUT.mkdir(parents=True, exist_ok=True)
SID = "3836258810193119360"
ok = True; verdict = {}
cl = tapdf(f"SELECT source_id,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar,classlabel_dsc_joint FROM gaiadr4.ap_class WHERE source_id={SID}", dtype={"source_id": str})
n1 = 0 if cl is None else len(cl)
verdict["C1_apclass_byid_rows"] = int(n1)
verdict["C1_row"] = cl.iloc[0].to_dict() if cl is not None and len(cl) else {}
print("C1 ap_class by-id rows", n1, verdict["C1_row"], flush=True)
ok &= (n1 == 1)
cone = tapdf("SELECT TOP 20 source_id,ra,dec,phot_g_mean_mag FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',229.4546,-3.6486,0.1))", dtype={"source_id": str})
n2 = 0 if cone is None else len(cone)
verdict["C2_p00_cone_rows"] = int(n2)
print("C2 s1020_p00 own cone rows", n2, flush=True)
ok &= (n2 == 20)
# C3: own 0.5deg cone at s1020_p06 centre, ap_class JOIN gaia_source; agree with xp cache
q3 = ("SELECT TOP 5000 gs.source_id,gs.ra,gs.dec,gs.phot_g_mean_mag,"
      "ac.classprob_dsc_combmod_star,ac.classprob_dsc_combmod_galaxy,ac.classprob_dsc_combmod_quasar "
      "FROM gaiadr4.gaia_source gs JOIN gaiadr4.ap_class ac ON gs.source_id=ac.source_id "
      "WHERE 1=CONTAINS(POINT('ICRS',gs.ra,gs.dec),CIRCLE('ICRS',304.6185,-29.8856,0.5))")
c3 = tapdf(q3, dtype={"source_id": str})
n3 = 0 if c3 is None else len(c3)
agree = None; nov = 0
if c3 is not None and len(c3):
    c3.columns = [c.lower() for c in c3.columns]
    ap = load_apclass()
    m = c3.merge(ap, on="source_id", how="inner", suffixes=("", "_xp"))
    nov = len(m)
    if nov:
        diffs = []
        for a, b in [("classprob_dsc_combmod_star", "ps"), ("classprob_dsc_combmod_galaxy", "pg"),
                     ("classprob_dsc_combmod_quasar", "pq")]:
            if a in m.columns and b in m.columns:
                diffs.append(np.nanmax(np.abs(pd.to_numeric(m[a], errors="coerce").values -
                                               pd.to_numeric(m[b], errors="coerce").values)))
        agree = float(max(diffs)) if diffs else None
verdict["C3_p06_cone_rows"] = int(n3); verdict["C3_overlap_ids_with_xp_cache"] = int(nov)
verdict["C3_max_abs_prob_diff_vs_xp_cache"] = agree
print(f"C3 own p06 cone rows {n3} overlap {nov} maxdiff {agree}", flush=True)
ok &= (n3 >= 10) and (agree is not None and agree < 1e-6)
verdict["endpoint"] = STATE.get("endpoint"); verdict["switched_esa_to_aip"] = bool(STATE.get("switched"))
verdict["tap_log_tail"] = LOG[-12:]
print("CANARY_PASS" if ok else "CANARY_FAIL", verdict, flush=True)
(OUT / "canary_verdict.json").write_text(json.dumps(verdict, indent=1, default=str))
(OUT / "canary_verdict.txt").write_text("PASS\n" if ok else "FAIL\n")
raise SystemExit(0 if ok else 2)
