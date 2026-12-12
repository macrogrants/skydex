"""Channel A step 6: table of survivors (ROMAN-CLEAN, no OFFSET/CIRRUS flag) with stellar parameters, excess fit,
SIMBAD class, Gaia DR3 variability class (Gaia archive vari_classifier_result / vari_summary by source_id) and labels.
Output: survivors.csv, survivors_dustfit.csv"""
import sys, io, json, time, datetime, requests, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import OUT, UA; import a12_dustfit as D
V = pd.read_csv(OUT + "/vetting_verdicts.csv", dtype={"id": str}); S = pd.read_csv(OUT + "/excess_main.csv", dtype={"source_id": str}); K = pd.read_csv(OUT + "/known_simbad.csv", dtype={"id": str})
V[V.survivor][["id", "Sx3_mJy", "Sx4_mJy", "cls"]].to_csv(OUT + "/survivor_ids.csv", index=False)
M = V[V.survivor].merge(S, left_on="id", right_on="source_id", suffixes=("", "_s")).merge(K[["id", "simbad", "otype", "sp_type", "nbref"]], on="id", how="left")
cal = json.load(open(OUT + "/calib.json"))["cal"]; F = pd.DataFrame([dict(D.fit(r, cal), id=r.id) for r in M.itertuples()]); F.to_csv(OUT + "/survivors_dustfit.csv", index=False); M = M.merge(F, on="id")
ids = ",".join(M.id); q = "SELECT s.source_id, c.best_class_name, c.best_class_score, v.range_mag_g_fov, v.std_dev_mag_g_fov, v.num_selected_g_fov FROM gaiadr3.gaia_source AS s LEFT JOIN gaiadr3.vari_classifier_result AS c ON c.source_id=s.source_id LEFT JOIN gaiadr3.vari_summary AS v ON v.source_id=s.source_id WHERE s.source_id IN (%s)" % ids
url = "https://gea.esac.esa.int/tap-server/tap/sync"; t0 = time.time()
try:
    r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=UA, timeout=600); st = r.status_code
    G = pd.read_csv(io.StringIO(r.text), dtype={"source_id": str}) if st == 200 else None
except Exception as e: st = "EXC " + type(e).__name__; G = None
open(OUT + "/queries_A.log", "a").write("%s | Gaia variability for %d survivors | POST | %s | %s | %s | %.1f\n" % (datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"), len(M), url, q[:120], st, time.time() - t0))
if G is not None: M = M.merge(G.rename(columns={"source_id": "id"}), on="id", how="left"); M["gaia_var_checked"] = True
else: M["gaia_var_checked"] = False; print("Gaia variability tables: not checked (query failed: %s)" % st)
cols = ["id", "ra", "dec", "b", "cls", "phot_g_mean_mag", "bp_rp", "MG", "giant", "parallax", "parallax_over_error", "ruwe", "phot_variable_flag", "w1mpro", "w2mpro", "w3mpro", "w4mpro", "w3snr", "w4snr", "nb", "R3", "R3k", "S3", "R4", "R4k", "S4", "d12", "dk1", "dyson_like", "locus_ext",
        "r_blind", "n_nb", "lim5_ab_1", "lim5_ab_3", "lim5_ab_6", "w3_off_w1", "w4_off_w1", "w3_peak_snr", "w4_peak_snr", "simbad", "otype", "sp_type", "nbref", "Teff_used", "Lstar_Lsun", "E3_mJy", "E3_err_mJy", "E4_mJy", "E4_err_mJy", "fit", "T_bb", "T_lo", "T_hi", "f_IR", "f_lo", "f_hi", "f_IR_T300", "f_IR_T600", "f_IR_T1000", "f_IR_T60", "f_IR_T100", "f_IR_T150", "best_class_name", "best_class_score", "range_mag_g_fov"]
M = M[[c for c in cols if c in M.columns]].sort_values("phot_g_mean_mag"); M.to_csv(OUT + "/survivors.csv", index=False); pd.set_option("display.width", 320); pd.set_option("display.max_rows", 500)
print(M[[c for c in ["id", "ra", "dec", "cls", "phot_g_mean_mag", "bp_rp", "MG", "giant", "w1mpro", "w3snr", "w4snr", "R3", "S3", "R4", "S4", "dyson_like", "r_blind", "n_nb", "w3_off_w1", "simbad", "otype", "T_bb", "T_lo", "f_IR", "f_IR_T300", "best_class_name"] if c in M.columns]].round(3).to_string(index=False))
