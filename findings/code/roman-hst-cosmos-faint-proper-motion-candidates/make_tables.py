"""Tables for the COSMOS batch entry: the candidate list, the trimmed proper-motion catalogue of all significant stars and
the reduced-proper-motion plot series. usage (from the project root): python skydex/pm/cosmos-pm-batch/make_tables.py"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import json, shutil, numpy as np, pandas as pd
D = "skydex/pm/cosmos-pm-batch/"; PR = "work/pm/cosmos/products/"
K = pd.read_csv(PR + "cosmos_candidates_final.csv"); S = pd.read_csv(PR + "cosmos_pm_stars.csv")
K["class"] = K.cls.replace({"WD": "white dwarf", "UCD": "ultracool dwarf (L type colours)", "T dwarf (known: CFBDS J100113+022622, T5)": "T dwarf (known, CFBDS J100113+022622)"})
c = K[["name", "class", "status", "channel", "ra", "dec", "t_roman", "ra_acs", "dec_acs", "t_acs", "pmra", "pmdec", "pm", "pm_err", "S", "F814W", "F062", "F158", "g_i", "z", "J", "Ks", "H", "d_pc", "vtan", "dist_note",
        "v_c20", "c20_f", "v_hsc", "hsc_epochs", "hst_pmra", "hst_pmdec", "rom_pmra", "rom_pmra_err", "rom_pmdec", "rom_pmdec_err", "gaia_dr3", "simbad", "c20_id"]].copy()
c = c.rename(columns={"ra": "ra_roman", "dec": "dec_roman", "pmra": "pmra_cosdec", "pm_err": "pm_err_per_axis", "H": "H_F814W", "d_pc": "dist_pc_inferred", "vtan": "vtan_kms_inferred", "v_c20": "on_track_cosmos2020",
                      "v_hsc": "hst_second_epoch_agrees", "c20_id": "cosmos2020_classic_id"})
c["gaia_dr3"] = c.gaia_dr3.apply(lambda v: "" if pd.isna(v) else "%d" % v)
order = {"candidate": 0, "known object": 1, "unverified": 2}; c["o"] = c.status.map(order); c = c.sort_values(["o", "class", "pm"], ascending=[True, True, False]).drop(columns="o")
c.round(6).to_csv(D + "cosmos_candidates.csv", index=False)
s = S[["name", "ra_roman", "dec_roman", "t_roman", "t_acs", "pmra_cosdec", "pmdec", "pm_err", "S", "F814W", "F062", "F158", "cls_WD", "cls_FAST", "cls_UCD", "gaia_dr3", "gaia_pmra", "gaia_pmdec", "c20_test"]].copy()
s["gaia_dr3"] = s.gaia_dr3.apply(lambda v: "" if pd.isna(v) else "%d" % v)
s["c20_test"] = s.c20_test.replace({"displacement < 0.3 arcsec: not informative": "not informative", "no COSMOS2020 source": "no source"})
for k in ["cls_WD", "cls_FAST", "cls_UCD"]: s[k] = s[k].astype(int)
for k, n in [("ra_roman", 6), ("dec_roman", 6), ("t_roman", 2), ("t_acs", 2), ("pmra_cosdec", 2), ("pmdec", 2), ("pm_err", 2), ("S", 1), ("F814W", 2), ("F062", 2), ("F158", 2), ("gaia_pmra", 2), ("gaia_pmdec", 2)]: s[k] = s[k].round(n)
s.to_csv(D + "cosmos_pm_catalog.csv", index=False); print("catalogue rows", len(s), "bytes", os.path.getsize(D + "cosmos_pm_catalog.csv"))
g = S[S.gaia_pmra.notna() & np.isfinite(S.F158)]
def pts(d, cx="c814_158", hy="H"): return [[round(float(a), 2), round(float(b), 2)] for a, b in zip(d[cx], d[hy]) if np.isfinite(a) and np.isfinite(b)]
g = g.assign(c814_158=g.F814W - g.F158, H=g.H_F814W)
cand = K[K.status == "candidate"]
series = [dict(label="Stars with Gaia motions (%d)" % len(g), style="points", color="#cbd5e1", points=pts(g)),
          dict(label="White-dwarf candidates (%d)" % (cand.cls == "WD").sum(), style="points", color="#2563eb", points=pts(cand[cand.cls == "WD"])),
          dict(label="L-dwarf candidates (%d)" % (cand.cls == "UCD").sum(), style="points", color="#dc2626", points=pts(cand[cand.cls == "UCD"])),
          dict(label="Fast M dwarfs or subdwarfs (%d)" % (cand.cls == "M dwarf or subdwarf").sum(), style="points", color="#16a34a", points=pts(cand[cand.cls == "M dwarf or subdwarf"])),
          dict(label="White dwarf or subdwarf, ambiguous (%d)" % cand.cls.str.contains("ambiguous").sum(), style="points", color="#f59e0b", points=pts(cand[cand.cls.str.contains("ambiguous")])),
          dict(label="Known objects recovered (%d)" % (K.status == "known object").sum(), style="points", color="#111827", points=pts(K[K.status == "known object"]))]
json.dump(series, open(D + "plot_series.json", "w")); print([(x["label"], len(x["points"])) for x in series])
for a, b in [("U330487_acs_f814w_2004.webp", "lead_acs_f814w_2004.webp"), ("U330487_roman_f158_2026.webp", "lead_roman_f158_2026.webp")]: shutil.copy("work/pm/cosmos/cutouts/" + a, D + b)
for f in ["final_counts.txt", "hsc_check.txt", "summary.txt"]: shutil.copy(PR + f, D + f)
