"""Tables, plot series and attached files for the Kepler-field proper-motion batch entry.
usage (from the project root): python skydex/pm/kepler-pm-batch/make_tables.py"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import json, shutil, glob, numpy as np, pandas as pd
D = "skydex/pm/kepler-pm-batch/"; O = "work/pm/kepler1087/"; PR = O + "products/"
C = pd.read_csv(PR + "kepler_candidates.csv")
K = pd.read_csv(O + "list_known.csv"); K = K[~K.name.str.contains("CONTROL")]; K["published_motion"] = K.published_motion.fillna("")
C = C.merge(K[["name", "published_motion", "new"]], on="name", how="left")
Lt = pd.read_csv(O + "latent_objects.csv"); C = C.merge(Lt[["name", "n_det", "n_tested", "n_hit6", "latent_note"]].rename(columns={"n_det": "roman_detections", "n_tested": "latent_tested", "n_hit6": "latent_flagged"}), on="name", how="left")
cols = ["name", "channel", "rra", "rdec", "tR", "pmE", "pmN", "mu", "sE", "sN", "S", "n_good", "mag", "gMeanPSFMag", "rMeanPSFMag", "iMeanPSFMag", "zMeanPSFMag", "yMeanPSFMag", "raMean", "decMean", "epoch", "objID", "gclass", "g_id", "G", "grE", "grN",
        "J", "u_ep", "urE", "urN", "third", "nband", "H_r", "H_i", "ms_colour", "d_ms", "v_ms", "v_ms_low", "kilic_wd", "class", "wd_note", "published_motion", "new", "roman_detections", "latent_tested", "latent_flagged", "latent_note"]
ren = {"rra": "ra_roman_deg", "rdec": "dec_roman_deg", "tR": "epoch_roman", "mag": "F146_AB", "raMean": "ra_ps1_deg", "decMean": "dec_ps1_deg", "epoch": "epoch_ps1", "objID": "ps1_objID", "g_id": "gaia_dr3_source_id",
       "gclass": "gaia_dr3_status", "pmE": "pmE_masyr", "pmN": "pmN_masyr", "mu": "pm_masyr", "sE": "err_pmE", "sN": "err_pmN", "grE": "gaia_to_roman_pmE", "grN": "gaia_to_roman_pmN", "J": "J_uhs_vega", "u_ep": "epoch_uhs",
       "urE": "uhs_to_roman_pmE", "urN": "uhs_to_roman_pmN", "third": "third_epoch", "nband": "ps1_stack_bands_tested", "d_ms": "d_if_main_sequence_pc", "v_ms": "v_if_main_sequence_kms",
       "v_ms_low": "v_if_main_sequence_3sigma_low_kms", "kilic_wd": "below_kilic_line", "n_good": "roman_exposures"}
T = C[cols].copy(); T["gclass"] = T.gclass.map({0: "no source", 1: "source without a proper motion"}); T["objID"] = T.objID.astype("int64"); T["g_id"] = T.g_id.fillna(0).astype("int64")
T.rename(columns=ren).to_csv(D + "kepler_candidates.csv", index=False)
K.drop(columns=["ra", "dec"]).to_csv(D + "kepler_known_checks.csv", index=False)
# compact table of every confirmed object at >= 20 mas/yr, split so that each part stays under 450 KB
A = pd.read_csv(PR + "kepler_confirmed_all.csv").drop(columns=["idx"]).sort_values("rdec"); txt = A.to_csv(index=False).split("\n"); hdr = txt[0]; body = [l for l in txt[1:] if l]
for f in glob.glob(D + "kepler_confirmed_all_part*.csv"): os.remove(f)
per = max(1, int(430000 / (sum(len(l) + 1 for l in body) / len(body)))); parts = [body[i:i + per] for i in range(0, len(body), per)]
for k, p in enumerate(parts): open(D + "kepler_confirmed_all_part%d.csv" % (k + 1), "w").write(hdr + "\n" + "\n".join(p) + "\n")
# reduced-proper-motion diagram: H_i against i - z
S = pd.read_parquet(O + "sel_all.parquet", columns=["clean", "gclass", "g_pmra", "g_pmdec", "g_epmra", "iMeanPSFMag", "zMeanPSFMag", "iMeanPSFMagErr", "zMeanPSFMagErr", "mag"])
g = S[S.clean & (S.gclass == 2) & (S.g_epmra < 0.5) & (S.iMeanPSFMag > 0) & (S.zMeanPSFMag > 0) & (S.iMeanPSFMagErr < 0.05) & (S.zMeanPSFMagErr < 0.05)].copy(); g["gpm"] = np.hypot(g.g_pmra, g.g_pmdec)
g = g[g.gpm >= 20].sample(min(1200, (g.gpm >= 20).sum()), random_state=3); g["x"] = g.iMeanPSFMag - g.zMeanPSFMag; g["y"] = g.iMeanPSFMag + 5 * np.log10(g.gpm / 1e3) + 5
pts = lambda d, x="i_z", y="H_i": [[round(float(a), 2), round(float(b), 2)] for a, b in zip(d[x], d[y]) if np.isfinite(a) and np.isfinite(b)]
cl = lambda s: C[C["class"] == s]
series = [dict(label="Gaia stars of the field above 20 mas/yr, from their Gaia motions (sample of %d)" % len(g), style="points", color="#cbd5e1", points=pts(g, "x", "y")),
          dict(label="Disc dwarfs (%d)" % len(cl("disc dwarf")), style="points", color="#dc2626", points=pts(cl("disc dwarf"))),
          dict(label="Ultracool dwarf candidates (%d)" % len(cl("ultracool dwarf candidate")), style="points", color="#7c3aed", points=pts(cl("ultracool dwarf candidate"))),
          dict(label="Halo subdwarf candidates (%d)" % len(cl("halo subdwarf candidate")), style="points", color="#f59e0b", points=pts(cl("halo subdwarf candidate"))),
          dict(label="White dwarf or extreme subdwarf candidates (%d)" % len(cl("white dwarf or extreme subdwarf candidate")), style="points", color="#0891b2", points=pts(cl("white dwarf or extreme subdwarf candidate"))),
          dict(label="White dwarf candidates (%d)" % len(cl("white dwarf candidate")), style="points", color="#2563eb", points=pts(cl("white dwarf candidate")))]
json.dump(series, open(D + "plot_series.json", "w")); print([(s["label"], len(s["points"])) for s in series])
# supporting text and tables; minor ones are concatenated into one file with a '### <name>' line before each
for f in ["select.txt", "uhs.txt", "fast.txt", "noise_bins.csv", "list_known.txt", "band_controls.txt", "latent.txt", "simbad_field.txt", "cpm_pairs.csv", "depth.txt"]:
    if os.path.exists(O + f): shutil.copy(O + f, D + f)
shutil.copy(PR + "final.txt", D + "final.txt"); shutil.copy(O + "cut/cut_cmds.sh", D + "cut_cmds.sh")
open(D + "pixel_check.csv", "w").write("name,row,band,n_gaia,frame_offset_E_mas,frame_offset_N_mas,scatter_E_mas,scatter_N_mas,pixel_pmE,pixel_pmN,catalogue_pmE,catalogue_pmN\n" + open(O + "cut/pixel_check.csv").read())
with open(D + "minor_tables.txt", "w") as out:
    for f in ["plan.txt", "first_stats.txt", "combine.txt", "loci.csv", "uhs_noise.csv", "products/ms_relation.csv", "cpm_pairs.txt", "fast_confirmed.csv", "list_skydex.txt", "ucd_overlap.txt", "gaia_recovery_summary.txt", "queries_summary.txt"]:
        if os.path.exists(O + f): out.write("### %s\n" % os.path.basename(f) + open(O + f).read().rstrip("\n") + "\n\n")
sz = {f: os.path.getsize(D + f) for f in sorted(os.listdir(D)) if os.path.isfile(D + f)}; print(sz)
big = {f: s for f, s in sz.items() if s > 480000 and not f.endswith(".md")}
assert not big, "attached file near or over 500 KB: %s" % big
