"""Step 8: combine the hit list with the first-pass catalogue check and decide which hits go to pixel-level vetting.
Statuses: lookup_error | excluded_nss (Gaia DR3 nss_two_body_orbit, covered by another search) | known_target (any variable-star
catalogue entry within 10 arcsec, or Gaia DR3 variable flag / classification / EB solution) | known_neighbour_period (a catalogued
variable 10-63 arcsec away has the same period, P, P/2 or 2P within 2%) | queue.
Usage: 08_triage.py hits.csv known_hits.csv -> triage.csv, queue.csv (run once without wide.csv, then 05b_wide.py, then again)"""
import sys, re, json, pandas as pd, numpy as np
h = pd.read_csv(sys.argv[1]); k = pd.read_csv(sys.argv[2], dtype=str).fillna("")
k["tic"] = k.tic.astype("int64"); d = h.merge(k, on="tic", how="left")
def per_match(P, s):
    for m in re.finditer(r"(?:P|ebP)=([0-9.eE+-]+)", s):
        try: q = float(m.group(1))
        except ValueError: continue
        if q > 0 and any(abs(P / q - r) < 0.02 * r for r in (0.5, 1.0, 2.0)): return True
    return False
st = []; why = []
for _, r in d.iterrows():
    if not isinstance(r.get("gaia_source_id"), str) and pd.isna(r.get("gaia_source_id")): st.append("lookup_error"); why.append("not run"); continue
    if r.errors: st.append("lookup_error"); why.append(r.errors); continue
    if r.dr3_nss_two_body: st.append("excluded_nss"); why.append(r.dr3_nss_two_body); continue
    w = [c for c in ("vsx", "asassn", "atlas", "ztf", "wise", "prsa22") if r[c]]
    if r.dr3_vflag == "VARIABLE": w.append("gaia_dr3_variable_flag")
    if r.dr3_eb_period: w.append("gaia_dr3_eb")
    if r.dr3_class: w.append("gaia_dr3_class_" + r.dr3_class)
    if w: st.append("known_target"); why.append("|".join(w)); continue
    nb = " ".join(r[c] for c in ("vsx_nb", "asassn_nb", "atlas_nb", "ztf_nb", "wise_nb", "prsa22_nb", "dr3_nb_variable"))
    Ps = [r.P] + ([r.ls_P] if np.isfinite(r.ls_P) else [])
    if any(per_match(P, nb) for P in Ps): st.append("known_neighbour_period"); why.append("neighbour with matching period"); continue
    st.append("queue"); why.append("")
d["status"] = st; d["why"] = why
import os
if os.path.exists("wide.csv"):
    w = pd.read_csv("wide.csv", dtype=str).fillna(""); w["tic"] = w.tic.astype("int64"); w = w.drop_duplicates("tic").set_index("tic")
    for i, r in d.iterrows():
        if r.status != "queue": continue
        if r.tic not in w.index: d.loc[i, "status"] = "lookup_error"; d.loc[i, "why"] = "wide check not run"
        elif w.loc[r.tic, "errors"]: d.loc[i, "status"] = "lookup_error"; d.loc[i, "why"] = w.loc[r.tic, "errors"]
        elif w.loc[r.tic, "wide_match"]: d.loc[i, "status"] = "known_neighbour_period_wide"; d.loc[i, "why"] = w.loc[r.tic, "wide_match"]
if os.path.exists("kostov.csv"):
    w = pd.read_csv("kostov.csv", dtype=str).fillna(""); w["tic"] = w.tic.astype("int64"); w = w.drop_duplicates("tic").set_index("tic")
    for i, r in d.iterrows():
        if r.status != "queue": continue
        if r.tic not in w.index or w.loc[r.tic, "status"] != "ok": d.loc[i, "status"] = "lookup_error"; d.loc[i, "why"] = "Kostov 2025 check not run / failed"
        elif w.loc[r.tic, "near"]: d.loc[i, "status"] = "known_kostov2025_list"; d.loc[i, "why"] = w.loc[r.tic, "near"]
        elif w.loc[r.tic, "nb"]: d.loc[i, "status"] = "known_kostov2025_neighbour"; d.loc[i, "why"] = w.loc[r.tic, "nb"]
d.to_csv("triage.csv", index=False)
q = d[d.status == "queue"]; q.to_csv("queue.csv", index=False)
c = {kind: d[d.kind == kind].status.value_counts().to_dict() for kind in ("ecl", "ls")}
json.dump(c, open("counts_triage.json", "w"), indent=1); print(json.dumps(c, indent=1))
