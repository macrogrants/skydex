"""Tables, plot series and cutouts for the Euclid Deep Field South batch entry.
usage (from the project root): python skydex/pm/edfs-pm-batch/make_tables.py"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import json, shutil, numpy as np, pandas as pd
D = "skydex/pm/edfs-pm-batch/"; O = "work/pm/edfs1062/"; PR = O + "products/"
K = pd.read_csv(PR + "edfs_candidates.csv"); T = pd.read_parquet(O + "pm_all.parquet").drop_duplicates("fid")
shutil.copy(PR + "edfs_candidates.csv", D + "edfs_candidates.csv"); shutil.copy(PR + "edfs_epochs.csv", D + "edfs_epochs.csv"); shutil.copy(PR + "final_summary.txt", D + "final_summary.txt")
g = T[T.clean_star & np.isfinite(T.g_pmra)].copy(); g["gpm"] = np.hypot(g.g_pmra, g.g_pmdec); g = g[(g.gpm >= 5) & np.isfinite(g.r_mag_f158)]
g["x"] = g.mag - g.r_mag_f158; g["y"] = g.mag + 5 * np.log10(g.gpm / 1e3) + 5
pts = lambda d, x="VIS_F158", y="H_VIS": [[round(float(a), 2), round(float(b), 2)] for a, b in zip(d[x], d[y]) if np.isfinite(a) and np.isfinite(b)]
c = K[K.status == "candidate"]; m = K[K.status.str.startswith("mover")]
series = [dict(label="Gaia stars in the field, from their Gaia motions (%d)" % len(g), style="points", color="#cbd5e1", points=pts(g, "x", "y")),
          dict(label="White-dwarf candidates (%d)" % c.cls.str.startswith("white").sum(), style="points", color="#2563eb", points=pts(c[c.cls.str.startswith("white")])),
          dict(label="Halo subdwarf or cool white dwarf (%d)" % c.cls.str.contains("subdwarf").sum(), style="points", color="#f59e0b", points=pts(c[c.cls.str.contains("subdwarf")])),
          dict(label="M dwarfs (%d)" % (c.cls == "M dwarf").sum(), style="points", color="#dc2626", points=pts(c[c.cls == "M dwarf"])),
          dict(label="Movers outside the pre-registered list (%d)" % len(m), style="points", color="#111827", points=pts(m))]
json.dump(series, open(D + "plot_series.json", "w")); print([(s["label"], len(s["points"])) for s in series])
for b, tag in [("B48", "lead"), ("B57", "B57"), ("B2", "B2"), ("B10", "B10"), ("B17", "B17")]:
    for f in ["decam_griz_2016", "euclid_vis_2024", "roman_f106_2026"]: shutil.copy(O + "cutouts3/%s_%s.webp" % (b, f), D + "%s_%s.webp" % (tag, f))
for f in ["injection_efficiency.txt", "recovery.txt", "band_test.txt", "decam_pixel.txt", "decam_pixel_null.txt", "third_epoch.txt", "third_epoch_null.txt", "nisp_epoch.txt", "vhs_gaia_control.txt", "cutflow.txt", "noise_model.csv",
          "summary.txt", "gaia_recovery.csv", "simbad_recovery.csv", "final_known.csv", "final_known_controls.txt", "cand_known.csv", "cand_known_controls.txt", "ten_vizier.txt"]:
    shutil.copy(O + f, D + f)
shutil.copy(O + "ten_fit.txt", D + "epochs_fit_candidates.txt"); shutil.copy(O + "rej_fit.txt", D + "epochs_fit_others.txt")
print({f: os.path.getsize(D + f) for f in sorted(os.listdir(D)) if os.path.isfile(D + f)})
