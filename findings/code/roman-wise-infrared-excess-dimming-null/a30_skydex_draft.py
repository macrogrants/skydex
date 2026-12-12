"""Collect everything the Skydex null-result draft needs into skydex/dyson/<ID>/: trimmed tables (each <= 500 KB),
the plot series, the Roman cutouts (512x512 WebP, north up, east left) and copies of the code.
usage (from the project root): python code/dyson/a30_skydex_draft.py ; then a31_make_entry.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys, json, glob, shutil, numpy as np, pandas as pd
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
ID = "roman-wise-infrared-excess-dimming-null"; A = "work/dyson/chanA"; B = "work/dyson/chanB"; O = "skydex/dyson/" + ID; T = O + "/attach"
for d in (O, T, O + "/code"): os.makedirs(d, exist_ok=True)
for f in glob.glob(T + "/*") + glob.glob(O + "/code/*") + glob.glob(O + "/*.webp"): os.remove(f)
def rnd(df, nd=4):
    df = df.copy()
    for c in df.columns:
        if df[c].dtype.kind == "f": df[c] = df[c].map(lambda v: "" if not np.isfinite(v) else ("%.*g" % (nd + 2, v)))
    return df
# ---------- Channel A tables ----------
for f in ("cuts_A_2026-12-11.md", "hephaistos_reference.md", "survivors_final.csv", "survivors.csv", "survivors_notes.csv", "survivors_pixel_peaks.csv", "survivors_growth.csv", "survivors_gaia_blend.csv", "survivors_literature.csv", "survivors_simbad_refs.csv",
          "cutflow_main.csv", "cutflow_A.csv", "control_counts_main.json", "control_negative_tail.csv", "controls_list.csv", "controls_excess.csv", "controls_excess_full.csv", "wise_image_checks_controls.csv", "kw2012_crosscheck.csv", "rule_chance_rate.csv", "offset_counterparts.csv",
          "sensitivity.csv", "sensitivity_cumulative.csv", "excess_fractional_luminosity.csv", "expected_background.json", "area_by_zone.csv", "area_by_region.csv", "locus.csv", "calib.json", "sigma_widths.csv", "known_simbad.csv", "skydex_matches_cand.csv", "skydex_matches_survivors.csv", "concentration_locus.txt", "growth_reference.csv"):
    if os.path.exists(A + "/" + f): shutil.copy(A + "/" + f, T + "/A_" + f)
    else: print("missing", f)
shutil.copy(A + "/heph/hephaistos_rule.csv", T + "/A_hephaistos_rule.csv"); shutil.copy(A + "/heph/legacy_neighbours_all.csv", T + "/A_hephaistos_legacy_neighbours.csv")
E_ = pd.read_csv(A + "/excess_main.csv", dtype={"source_id": str, "cc_flags": str}); keep = ["source_id", "ra", "dec", "b", "pmra", "pmdec", "parallax", "parallax_over_error", "phot_g_mean_mag", "bp_rp", "MG", "giant", "ruwe", "designation", "sep", "w1mpro", "w1sigmpro", "w2mpro", "w2sigmpro", "w3mpro", "w3sigmpro", "w3snr", "w3rchi2", "w4mpro", "w4sigmpro", "w4snr", "w4rchi2",
        "nb", "cc_flags", "ext_flg", "ph_qual", "k_m_2mass", "F3", "e3", "F3p", "F3pk", "F4", "e4", "F4p", "F4pk", "R3", "R3k", "S3", "R4", "R4k", "S4", "d12", "dk1", "ex3", "ex4", "cls"]
rnd(E_[[c for c in keep if c in E_.columns]], 4).to_csv(T + "/A_excess_stars_main.csv", index=False)
V = pd.read_csv(A + "/vetting_verdicts.csv", dtype={"id": str}); rnd(V, 3).to_csv(T + "/A_vetting_verdicts.csv", index=False)
W = pd.read_csv(A + "/wise_image_checks.csv", dtype={"id": str}); rnd(W[["id", "w1_off_gaia", "w3_off_w1", "w4_off_w1", "w3_cirrus", "w4_cirrus", "w1_peak_snr", "w3_peak_snr", "w4_peak_snr", "w1_ra", "w1_dec", "w3_ra", "w3_dec", "w4_ra", "w4_dec", "status"]], 5).to_csv(T + "/A_wise_image_checks.csv", index=False)
C = pd.read_csv(A + "/wise_image_checks_offset_control.csv", dtype={"id": str}).merge(pd.read_csv(A + "/offset_control_cand.csv", dtype={"id": str})[["id", "w3snr", "R3", "S3"]], on="id"); rnd(C[["id", "w3snr", "R3", "S3", "w1_off_gaia", "w3_off_w1", "w3_cirrus", "w3_peak_snr", "status"]], 3).to_csv(T + "/A_offset_control_400_stars.csv", index=False)
NB = pd.read_csv(A + "/roman_neighbours_all.csv", dtype={"id": str}); S = pd.read_csv(A + "/survivors_final.csv", dtype={"id": str}); rnd(NB[NB.id.isin(S.id)], 3).to_csv(T + "/A_roman_neighbours_of_survivors.csv", index=False)
agg = NB.groupby("id").agg(n_within_12=("sep", "size"), n_extended=("EXTENDED", "sum"), n_contam_ext=("contam_ext", "sum"), n_contam_unclassified=("contam_unclassified", "sum"), n_contam_rj=("contam_rj", "sum"), nearest_sep=("sep", "min")).reset_index(); rnd(agg, 3).to_csv(T + "/A_roman_neighbour_counts.csv", index=False)
P = pd.read_csv(A + "/pointings.csv"); P.groupby("region").size().rename("n_pointings").reset_index().to_csv(T + "/A_pointings_by_region.csv", index=False)
q = [l.split(" | ") for l in open(A + "/queries_A.log", errors="replace").read().splitlines() if " | " in l]; Q = pd.DataFrame([dict(day=x[0][:10], what=" ".join(x[1].split()[:3])) for x in q]); Q.groupby(["day", "what"]).size().rename("n_requests").reset_index().to_csv(T + "/A_queries_summary.csv", index=False)
# ---------- Channel B tables (the sub-search's own outputs, copied unchanged) ----------
shutil.copy(B + "/cuts_B_2026-12-11.md", T + "/B_cuts_B_2026-12-11.md")
for sub, tag in (("results", "lmc"), ("results_m13", "m13")):
    for f in ("final_summary.txt", "final_cutflow.csv", "cutflow.csv", "final_eff.csv", "eff_depth_T14.csv", "final_star_counts.csv", "final_flagged_real.csv", "final_flagged_inv.csv", "final_flagged_scr.csv", "A3_deep_flat_single_dips.csv", "ogle_shape_control.csv", "cuts_used.json"):
        if os.path.exists("%s/%s/%s" % (B, sub, f)): shutil.copy("%s/%s/%s" % (B, sub, f), "%s/B_%s_%s" % (T, tag, f))
for f in ("vet/vet_summary_anom.csv", "vet/vet_summary_dateA.csv", "vet/fixedpix_dateA.csv", "vet/fixedpix_dateA_control.csv", "vet/dateA_flagged_on_dateB.csv", "xmatch/anom_summary.csv", "xmatch/flagged_all_sage.csv", "xmatch/flagged_all_skydex_match.txt", "xmatch/flagged_all_tns_mirror.txt"):
    if os.path.exists(B + "/" + f): shutil.copy(B + "/" + f, T + "/B_" + os.path.basename(f))
# ---------- code ----------
for f in sorted(glob.glob("code/dyson/a*.py") + glob.glob("code/dyson/b*.py") + ["code/dyson/run_all.sh", "code/dyson/run_all_B.sh", "code/dyson/entry_body.md"]): shutil.copy(f, O + "/code/")
# ---------- plot series: cumulative sensitivity, with the 24 survivors of the written rule placed on the W3 curve ----------
cum = pd.read_csv(A + "/sensitivity_cumulative.csv"); F = pd.read_csv(A + "/excess_fractional_luminosity.csv", dtype={"source_id": str}).set_index("source_id"); lg = lambda n: round(float(np.log10(max(n, 1))), 3)
def onc(f): return lg(np.interp(np.log10(f), np.log10(cum.f), cum.n_W3_300K))
CUT = {"2102613132527819776": "KIC 7595932", "2130951326746939520": "KIC 10724544", "2104787107531815936": "Gaia DR3 2104787107531815936", "2132926599383791872": "KIC 12056198"}
S["f300"] = F.f300_from_W3.reindex(S.id).values; unref = S.status.str.startswith("not"); pt = lambda q: [[round(float(r.f300), 5), onc(r.f300)] for r in q.sort_values("f300").itertuples()]
series = [dict(label="W3 (12 micron), 300 K dust: %d stars" % cum.n_W3_quality[0], color="#257de0", style="line", points=[[round(float(r.f), 6), lg(r.n_W3_300K)] for r in cum.itertuples()]),
          dict(label="W4 (22 micron), 150 K dust: %d stars" % cum.n_W4_quality[0], color="#8a63d2", style="line", points=[[round(float(r.f), 6), lg(r.n_W4_150K)] for r in cum.itertuples()]),
          dict(label="15 survivors of the written rule, refuted on the second look", color="#888888", style="points", points=pt(S[~unref & ~S.id.isin(CUT)])),
          dict(label="KIC 7595932, KIC 10724544, Gaia DR3 2104787107531815936 (cutouts; contaminant resolved)", color="#f47230", style="points", points=pt(S[~unref & S.id.isin(CUT)])),
          dict(label="8 unrefuted excess stars (not candidates)", color="#2aa876", style="points", points=pt(S[unref & ~S.id.isin(CUT)])),
          dict(label="KIC 12056198 (cutouts; unrefuted, already published)", color="#d62728", style="points", points=pt(S[unref & S.id.isin(CUT)]))]
json.dump(dict(mode="scatter", x_log=True, x_label="Fractional infrared luminosity f = L_IR / L_star (blackbody at 300 K for W3, 150 K for W4)", y_label="log10 number of stars in which an excess of f or more would have been selected", series=series, legend_pos="bottom-right"), open(O + "/plot_series.json", "w"), indent=1)
# ---------- cutouts ----------
X = E_.set_index("source_id"); Wi = W.set_index("id"); FOV = 16.0; NPX = 512; cut = []
def stamp(cid, tag, resid):
    z = np.load(A + "/roman/%s_stamps.npz" % cid); d = z[tag + "_data"].astype(float); x0, y0 = z[tag + "_xy"]; no, ea = z[tag + "_north"], z[tag + "_east"]; sc = float(np.hypot(*no)); yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]; r = np.hypot(xx - x0, yy - y0)
    far = d[(r > 10 * sc) & np.isfinite(d)]; bg = np.median(far); s = 1.4826 * np.median(np.abs(far - bg))
    if resid:
        kk = np.round(r).astype(int); med = np.zeros(kk.max() + 1)
        for i in range(kk.max() + 1):
            v = d[kk == i]; v = v[np.isfinite(v)]; med[i] = np.median(v) if len(v) else bg
        d = d - med[kk] + bg
    d = np.where(np.isfinite(d), d, np.nanmax(d)); j, i = np.meshgrid(np.arange(NPX), np.arange(NPX)); ps = FOV / NPX; dE = (NPX / 2 - 0.5 - j) * ps; dN = (NPX / 2 - 0.5 - i) * ps     # north up, east left
    img = ndi.map_coordinates(d, [y0 + dE * ea[1] + dN * no[1], x0 + dE * ea[0] + dN * no[0]], order=1, mode="nearest"); v = np.arcsinh((img - bg) / (3 * s)); lo, hi = (-1.0, 5.0) if not resid else (-1.0, 3.5)
    return (255 * (1 - np.clip((v - lo) / (hi - lo), 0, 1))).astype(np.uint8)
def make(cid, tag, resid, name, text):
    g = stamp(cid, tag, resid); im = Image.fromarray(g).convert("RGB"); dr = ImageDraw.Draw(im); x = X.loc[cid]; w = Wi.loc[cid]; ex = pd.read_csv(A + "/roman/%s_exposures.csv" % cid); date = str(ex[ex.exp == tag[:25]].start.iloc[0])[:10]
    yr = 2026 + (pd.Timestamp(date) - pd.Timestamp("2026-01-01")).days / 365.25; dt = yr - 2010.5
    oE = (w.w3_ra - w.w1_ra) * np.cos(np.radians(x.dec)) * 3600 - x.pmra * dt / 1000; oN = (w.w3_dec - w.w1_dec) * 3600 - x.pmdec * dt / 1000; ps = FOV / NPX; cx = NPX / 2 - 0.5 - oE / ps; cy = NPX / 2 - 0.5 - oN / ps; rr = 1.0 / ps
    dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(240, 110, 30), width=2); fn = "%s_%s.webp" % (name, "resid" if resid else "f146"); im.save(O + "/" + fn, "WEBP", quality=82, method=6)
    cut.append(dict(src="findings/assets/%s/%s" % (ID, fn), label="%s · Roman F146 · %s%s · %s" % (CUT[cid], date, " · star's azimuthal median profile removed" if resid else "", text), file=fn, kb=round(os.path.getsize(O + "/" + fn) / 1024, 1), w3_centroid_offset_arcsec=[round(float(oE), 2), round(float(oN), 2)]))
def tags(cid): z = np.load(A + "/roman/%s_stamps.npz" % cid); return sorted({q[:-5] for q in z.files if q.endswith("_data")})
make("2102613132527819776", tags("2102613132527819776")[0], False, "kic7595932", "diffuse object 2-4 arcsec from the star, absent from the catalogue; refuted")
make("2102613132527819776", tags("2102613132527819776")[0], True, "kic7595932", "the diffuse object lies where the W3 centroid points; refuted")
make("2130951326746939520", tags("2130951326746939520")[0], True, "kic10724544", "fuzzy object 1.5-3 arcsec west; refuted")
make("2104787107531815936", tags("2104787107531815936")[0], False, "gaia2104787107531815936", "edge-on galaxy through the star's position; refuted")
make("2132926599383791872", tags("2132926599383791872")[0], False, "kic12056198", "nothing resolved within 6 arcsec; unrefuted, not a candidate")
make("2132926599383791872", tags("2132926599383791872")[0], True, "kic12056198", "no residual source; W3 centroid 1.2 arcsec from the star")
json.dump(cut, open(O + "/cutouts.json", "w"), indent=1); print(pd.DataFrame(cut)[["file", "kb", "w3_centroid_offset_arcsec"]].to_string(index=False))
sz = sorted(((os.path.getsize(f), f) for f in glob.glob(T + "/*") + glob.glob(O + "/code/*") + glob.glob(O + "/*.webp")), reverse=True); print("largest:", [(round(s / 1024), os.path.basename(f)) for s, f in sz[:8]]); print("total KB:", round(sum(s for s, f in sz) / 1024), "files:", len(sz)); assert sz[0][0] <= 500 * 1024
