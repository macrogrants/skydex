import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Merge pixel (automated + visual adjudication), cones, skydex, dedupe,
# latent -> final verdicts + UNKNOWN headline table (RULES frozen).
# Headline verdict: UNKNOWN-PIXEL-PASS-SINGLEVISIT (+ suffixes for
# unchecked services). No class claim.
import numpy as np, pandas as pd
OUT = "work/muse_1061orphan"
F = pd.read_csv(f"{OUT}/finalists_pixel.csv")
P = pd.read_csv(f"{OUT}/pixel_verdicts.csv") if os.path.exists(f"{OUT}/pixel_verdicts.csv") else pd.DataFrame()
C = pd.read_csv(f"{OUT}/cone_disposition.csv") if os.path.exists(f"{OUT}/cone_disposition.csv") else pd.DataFrame()
try: SK = pd.read_csv(f"{OUT}/skydex_matches.csv")
except Exception: SK = pd.DataFrame(columns=["query"])
DD = pd.read_csv(f"{OUT}/dedupe.csv") if os.path.exists(f"{OUT}/dedupe.csv") else pd.DataFrame()
L = pd.read_csv(f"{OUT}/latent_check.csv") if os.path.exists(f"{OUT}/latent_check.csv") else pd.DataFrame()
V = pd.read_csv(f"{OUT}/pixel_visual.csv") if os.path.exists(f"{OUT}/pixel_visual.csv") else pd.DataFrame(columns=["rid", "visual_verdict", "visual_note"])
def m(df):
    return df.set_index("rid") if len(df) and "rid" in df.columns else pd.DataFrame()
Pm, Cm, DDm, Lm, Vm = m(P), m(C), m(DD), m(L), m(V)
ded_cols = [c for c in DD.columns if c.endswith("_d")] if len(DD) else []
rows = []
for _, r in F.iterrows():
    rid = int(r.rid)
    row = dict(rid=rid, ra=float(r.ra), dec=float(r.dec), mag158=float(r.mag158), stratum=r.stratum,
               sn158=float(r.sn158), ext_f158=float(r.ext_f158), fwhm_f158=float(r.fwhm_f158),
               nn_arcsec=float(r.nn_arcsec), cell=str(r.cell), x=float(r.x), y=float(r.y),
               ncov_f158=float(r.ncov_f158), nd_min=float(r.nd_min), cat_min=float(r.cat_min),
               dr3_dprop=float(r.dr3_dprop), dr4_dprop=float(r.dr4_dprop),
               dr3_dcat=float(r.dr3_dcat), dr4_dcat=float(r.dr4_dcat),
               dr3_id=int(r.dr3_id) if np.isfinite(r.dr3_id) else -1,
               dr4_id=int(r.dr4_id) if np.isfinite(r.dr4_id) else -1,
               dr3_g=float(r.dr3_g), dr4_g=float(r.dr4_g), dist_cl_as=float(r.dist_cl_as))
    row["pixel_auto"] = Pm.loc[rid, "pixel_verdict"] if rid in Pm.index else "NO_STAMP"
    row["f158_snr"] = float(Pm.loc[rid, "f158_snr"]) if rid in Pm.index else np.nan
    row["f062_snr"] = float(Pm.loc[rid, "f062_snr"]) if rid in Pm.index else np.nan
    row["f158_off"] = float(Pm.loc[rid, "f158_peakoff_px"]) if rid in Pm.index else np.nan
    row["f062_off"] = float(Pm.loc[rid, "f062_peakoff_px"]) if rid in Pm.index else np.nan
    row["f158_morph"] = Pm.loc[rid, "f158_morph"] if rid in Pm.index else ""
    row["f062_morph"] = Pm.loc[rid, "f062_morph"] if rid in Pm.index else ""
    row["visual"] = Vm.loc[rid, "visual_verdict"] if rid in Vm.index else "UNVIEWED"
    row["visual_note"] = Vm.loc[rid, "visual_note"] if rid in Vm.index else ""
    row["simbad_minsep"] = float(Cm.loc[rid, "simbad_minsep"]) if rid in Cm.index else np.nan
    row["simbad_verdict"] = Cm.loc[rid, "simbad_verdict"] if rid in Cm.index else "NOT_RUN"
    row["ned_minsep"] = float(Cm.loc[rid, "ned_minsep"]) if rid in Cm.index else np.nan
    row["ned_verdict"] = Cm.loc[rid, "ned_verdict"] if rid in Cm.index else "NOT_RUN"
    hits = SK[SK.query.astype(str) == str(rid)] if len(SK) else SK
    row["skydex_hits"] = int(len(hits)); row["skydex_best"] = float(hits.sep_arcsec.min()) if len(hits) else np.inf
    row["dedupe_min_d"] = np.inf
    for c in ded_cols:
        if rid in DDm.index and pd.notna(DDm.loc[rid, c]):
            row[c] = float(DDm.loc[rid, c]); row["dedupe_min_d"] = min(row["dedupe_min_d"], float(DDm.loc[rid, c]))
        else:
            row[c] = np.nan
    row["latent"] = Lm.loc[rid, "latent"] if rid in Lm.index else "NOT_RUN"
    sim_ok = pd.notna(row["simbad_minsep"]) and row["simbad_minsep"] >= 2
    sim_done = pd.notna(row["simbad_minsep"])
    ned_ok = pd.notna(row["ned_minsep"]) and row["ned_minsep"] >= 2
    ned_done = pd.notna(row["ned_minsep"])
    sky_ok = row["skydex_hits"] == 0
    ded_ok = not (np.isfinite(row["dedupe_min_d"]) and row["dedupe_min_d"] < 2)
    pix_ok = (row["pixel_auto"] == "PIXEL_PASS") and (row["visual"] == "PASS")
    lat_suspect = row["latent"] == "SUSPECT"
    suffix = ""
    if not ned_done: suffix += "-NED-NOT-CHECKED"
    if not sim_done: suffix += "-SIMBAD-NOT-CHECKED"
    # Frozen RULES: UNKNOWN iff pixel PASS (metric+visual), no cone identity
    # hit (a missing service is suffixed, not blocking), Skydex/dedupe clean,
    # latent not SUSPECT.
    cone_hit = (pd.notna(row["simbad_minsep"]) and row["simbad_minsep"] < 2) or (pd.notna(row["ned_minsep"]) and row["ned_minsep"] < 2)
    if pix_ok and not cone_hit and sky_ok and ded_ok and not lat_suspect:
        verd = "UNKNOWN-PIXEL-PASS-SINGLEVISIT" + suffix
    elif row["visual"] == "FAIL" or row["pixel_auto"] == "PIXEL_FAIL": verd = "PIXEL-FAIL"
    elif row["visual"] == "UNCLEAR": verd = "PIXEL-UNCLEAR"
    elif row["pixel_auto"] != "PIXEL_PASS": verd = "NO-STAMP"
    elif (pd.notna(row["simbad_minsep"]) and row["simbad_minsep"] < 2) or (pd.notna(row["ned_minsep"]) and row["ned_minsep"] < 2): verd = "KNOWN-CONE"
    elif not (sim_done and ned_done): verd = "NOT-CHECKED-CONE"
    elif not sky_ok: verd = "KNOWN-SKYDEX"
    elif not ded_ok: verd = "KNOWN-DEDUPE"
    elif lat_suspect: verd = "LATENT-SUSPECT"
    else: verd = "UNVIEWED"
    row["verdict"] = verd
    rows.append(row)
T = pd.DataFrame(rows)
T.to_csv(f"{OUT}/verdicts.csv", index=False)
U = T[T.verdict.str.startswith("UNKNOWN")]
U.to_csv(f"{OUT}/unknown_objects.csv", index=False)
print(T[["rid", "mag158", "stratum", "pixel_auto", "visual", "simbad_minsep", "ned_minsep", "skydex_hits", "dedupe_min_d", "latent", "verdict"]].to_string(index=False))
print("UNKNOWN n=", len(U))
