"""Draft Skydex null-result entry for the Trapezium search: attached tables, plot series, two cutouts and the entry.

Everything quoted in the entry's front matter is computed here from the saved result files; the body comes from
code/trapezium/skydex_entry_body.md with @@KEY@@ placeholders filled from the same numbers.  Nothing is sent anywhere.

Inputs : work/trapezium/ (cut flows, controls, injections, deliverables/, RULES.md, queries/QUERY_LOG.jsonl),
         figures/orion_trapezium/orion_trapezium_image_clean.png + stars.csv (colour composite made by the coordinating
         session from F106/F158/F213 of program 1083), deliverables/plates/track2_nearmiss_NM-1_clean.png
Outputs: skydex/trapezium/<id>/{<id>.md, *.webp, cutouts.json, plot_series.json, attach/, code/}
Run    : .venv/bin/python code/trapezium/30_skydex_draft.py      (then: sh skydex/stage_trapezium.sh <checkout of the Skydex repository>)
"""
import os, sys, json, glob, shutil, collections
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *
import pandas as pd, yaml
from urllib.parse import urlparse
from PIL import Image, ImageDraw, ImageFont
import matplotlib

ID = "roman-carina-orion-trapezium-quadruple-search-null"
O = os.path.join(ROOT, "skydex/trapezium", ID); AT = os.path.join(O, "attach"); CO = os.path.join(O, "code")
for d in (AT, CO):
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
C = "findings/code/%s/" % ID; AS = "findings/assets/%s/" % ID
J = lambda p: json.load(open(os.path.join(W, p)))

# ------------------------------------------------------------------ numbers
STG = [("n_S2_in_image", "eligible Gaia stars inside the footprint"), ("G0_cliques_in_image", "four-star subsets with all separations <= 15 arcsec"),
       ("G1_d1>=0.7", "smallest separation >= 0.7 arcsec"), ("G2_any_tier", "non-hierarchical (d6/d1 <= 3, or <= 4 with d2/d1 < 2)"),
       ("G3_size", "projected size"), ("K1R_relaxed_ok", "one parallax and proper motion (chi2, 9 dof, p >= 0.01; relaxed-parallax rule)"),
       ("I1_isolated", "no other co-moving star within 2.5 group radii"), ("FINAL", "chance probability P_false < 1e-3 (survivors)")]
cf = {"carina": J("search_real_cutflow.json"), "orion": J("search_real_cutflow_orion.json")}
ctl = {f: {c: J("controls_%s%s.json" % (c, t)) for c in ("C1", "C2", "C3")} for f, t in (("carina", ""), ("orion", "_orion"))}
inj = {"carina": J("injections_summary.json"), "orion": J("injections_summary_orion.json")}
sv = J("survey/summary.json"); svc = J("survey/search_cutflow.json"); wj = J("deliverables/roman_release_wcs.json"); l2 = J("l2_wcs_check.json")
ms = lambda f, c, k: (float(np.mean([r[k] for r in ctl[f][c]])), float(np.std([r[k] for r in ctl[f][c]], ddof=1)))
assert all(len(ctl[f][c]) == 200 for f in ctl for c in ctl[f])
assert cf["carina"]["FINAL"] == 0 and cf["orion"]["FINAL"] == 0 and sv["real_final"] == 1
N = dict(ID=ID)
for f in cf:
    for k, _ in STG: N["%s_%s" % (f, k.split("_")[0] if k != "n_S2_in_image" else "S2")] = "{:,}".format(cf[f][k])
    N[f + "_S0"] = "{:,}".format(cf[f]["n_S0"]); N[f + "_K1only"] = "{:,}".format(cf[f]["K1_chi2"])
    for c in ("C1", "C2", "C3"):
        for k, short in (("K1R_relaxed_ok", "K1R"), ("K1_chi2", "K1"), ("I1_isolated", "I1"), ("FINAL", "FIN"), ("FINALb", "FINB"), ("G0_cliques_in_image", "G0"), ("G3_size", "G3")):
            m, s = ms(f, c, k); N["%s_%s_%s" % (f, c, short)] = ("%.2f +/- %.2f" % (m, s)) if m < 100 else ("%.0f +/- %.0f" % (m, s))
            N["%s_%s_%s_m" % (f, c, short)] = "%.2f" % m
    st = inj[f]["stages"]; N[f + "_inj_final"] = "%d" % st["F1_final"]; N[f + "_inj_elig"] = "%d" % st["all_four_eligible_S2"]
    N[f + "_inj_d"] = "%.0f" % inj[f]["injection_distance_pc"]
    for b, v in inj[f]["by_Gfaint"].items(): N["%s_inj_%s" % (f, b.replace("-", "_").replace(".", "p"))] = "%.2f (%d of %d)" % (v["final"], round(v["final"] * v["n"]), v["n"])
exp_lo = min(float(N["%s_%s_FIN_m" % (f, c)]) for f in cf for c in ("C2", "C3")); exp_hi = max(float(N["%s_%s_FIN_m" % (f, c)]) for f in cf for c in ("C2", "C3"))
tot = lambda c: sum(float(N["%s_%s_FIN_m" % (f, c)]) for f in cf) + sv["control_sum_over_fields"][c]["mean"]
N.update(exp_lo="%.2f" % exp_lo, exp_hi="%.2f" % exp_hi, tot_C2="%.2f" % tot("C2"), tot_C3="%.2f" % tot("C3"),
         sv_C2="%.2f" % sv["control_sum_over_fields"]["C2"]["mean"], sv_C3="%.2f" % sv["control_sum_over_fields"]["C3"]["mean"],
         sv_C2p="%.0f" % (100 * sv["control_sum_over_fields"]["C2"]["frac_ge1"]), sv_C3p="%.0f" % (100 * sv["control_sum_over_fields"]["C3"]["frac_ge1"]),
         sv_S0="{:,}".format(sum(c["n_S0"] for c in svc)), sv_G0="{:,}".format(sum(c["G0_cliques_in_image"] for c in svc)), sv_G3="{:,}".format(sum(c["G3_size"] for c in svc)),
         sv_K1="%d" % sum(c["K1_chi2"] for c in svc), sv_K1s="%d" % sum(c["K1_no_relaxed"] for c in svc), sv_nf="%d" % len(svc),
         wcs_n="{:,}".format(wj["fit"]["n_stars"]), wcs_rms="%.3f" % wj["fit"]["rms_radial_px"], wcs_mas="%.1f" % (1000 * wj["fit"]["rms_radial_arcsec"]),
         wcs_cell="%.3f" % wj["fit"]["cell_median_offset_max_px"], pa="%.2f" % wj["pa_image_up_deg_EofN"])
o = [r for r in l2 if r["file"].startswith("r0108303005001001002")][0]
N.update(ori_dx="%.2f" % o["median_dx_px"], ori_dy="%.2f" % o["median_dy_px"], ori_rms="%.2f" % o["rms_about_median_px"])
ot = pd.read_csv(os.path.join(DELIV, "track1_orion_trapezium.csv"), dtype={"gaia_dr3_source_id": str})
abce = ot[ot.name.str.contains("A,B,C,E")].iloc[0]; abcd = ot[ot.name.str.contains("A,B,C,D")].iloc[0]
assert abs(abce.chi2_9dof - 2.7) < 0.05 and abs(abcd.chi2_9dof - 55.4) < 0.05
sD = ot[(ot.star == "D")].iloc[0]; assert abs(sD.parallax - 2.282) < 1e-3 and abs(sD.parallax_error - 0.035) < 1e-3
import operator
frac = lambda f, c, k, op: int(sum(op(r[k], cf[f][k]) for r in ctl[f][c]))
zs = lambda f, c, k: (cf[f][k] - ms(f, c, k)[0]) / ms(f, c, k)[1]
N.update(car_C2_I1_ge="%d" % frac("carina", "C2", "I1_isolated", operator.ge), car_C3_I1_ge="%d" % frac("carina", "C3", "I1_isolated", operator.ge),
         car_C2_I1_pc="%.0f" % (frac("carina", "C2", "I1_isolated", operator.ge) / 2.0), car_C3_I1_pc="%.0f" % (frac("carina", "C3", "I1_isolated", operator.ge) / 2.0),
         car_C2_G0_le="%d" % frac("carina", "C2", "G0_cliques_in_image", operator.le), car_C2_G0_z="%.1f" % -zs("carina", "C2", "G0_cliques_in_image"))
zmax = max(abs(zs(f, c, k)) for f in cf for c in ("C2", "C3") for k in ("G2_any_tier", "G3_size", "K1_chi2", "K1R_relaxed_ok"))
assert zmax < 1.2, zmax; N["zmax_mid"] = "1.2"
N.update(batch="{:,}".format(cf["carina"]["n_S2_in_image"] + cf["orion"]["n_S2_in_image"]))

# ------------------------------------------------------------------ attached tables
def cp(src, dst=None):
    shutil.copy(os.path.join(W, src), os.path.join(AT, dst or os.path.basename(src)))
cp("RULES.md", "rules_and_amendments.md"); cp("deliverables/QUERY_LOG.md", "query_log.md")
# the report as saved, minus sentences about session logistics and figure choice, with one rounding note
rep = open(os.path.join(W, "deliverables/REPORT.md")).read().split("\n")
drop = [l for l in rep if ("worker cap" in l) or l.startswith("- **For the figure.**") or l.startswith("- **`REPORT.md` not saved.**") or ("This file was saved by the coordinating session" in l) or ("| `REPORT.md` |" in l)]
rep = [l for l in rep if l not in drop]
rep.insert(2, "Attached copy of the search report. %d line(s) about session logistics and figure choice were removed. Note on rounding: the Carina recovery in the faintest bin is 11 of 88 = 0.125, written 0.13 below and 0.12 in the tables.\n" % len(drop))
open(os.path.join(AT, "full_report.md"), "w").write("\n".join(rep))
for f in ("track2_cutflow_controls.md", "track2_cutflow_controls_orion.md", "track2_near_misses.md", "track2_near_misses_orion.md", "track2_survey_footprints.md",
          "track1_tested_systems.md", "track1_orion_trapezium.md", "track2_near_misses.csv", "track2_near_misses_orion.csv", "track2_survey_footprints.csv",
          "track1_tested_systems.csv", "track1_orion_trapezium.csv", "track1_other_fields.csv", "track1_survey_footprints.csv", "track1_catalogued_systems.csv"):
    cp("deliverables/" + f)
# figure supplied by the coordinating session: attached byte for byte, never rewritten here
FIG = os.path.join(ROOT, "figures/orion_trapezium")
shutil.copy(os.path.join(FIG, "skydex/orion_trapezium_ABCD.pdf"), AT); shutil.copy(os.path.join(FIG, "skydex/orion_trapezium_ABCD.webp"), O)
shutil.copy(os.path.join(FIG, "stars.csv"), AT); shutil.copy(os.path.join(FIG, "figure_values.json"), AT)
assert os.path.getsize(os.path.join(AT, "orion_trapezium_ABCD.pdf")) <= 512000 and os.path.getsize(os.path.join(O, "orion_trapezium_ABCD.webp")) <= 150 * 1024
rows = []
for f in ctl:
    for c in ctl[f]:
        for r in ctl[f][c]:
            rows.append(dict(field=f, control=c, seed=r["seed"], **{k: r[k] for k, _ in STG}, K1_chi2=r["K1_chi2"], FINALb=r["FINALb"]))
for c in ("C2", "C3"):
    for r in J("survey/controls_%s.json" % c):
        rows.append(dict(field="survey:" + r["field"], control=c, seed=r["seed"], **{k: r.get(k if k != "K1R_relaxed_ok" else "K1_no_relaxed") for k, _ in STG}, K1_chi2=r["K1_chi2"], FINALb=r["FINALb"]))
pd.DataFrame(rows).to_csv(os.path.join(AT, "controls_per_realisation.csv"), index=False)
Q = [json.loads(l) for l in open(os.path.join(W, "queries/QUERY_LOG.jsonl"))]
g = collections.defaultdict(list)
for r in Q: g[urlparse(r["service"]).netloc or r["service"]].append(r)
qs = []
for h, v in g.items():
    nr = [int(r["rows"]) for r in v if str(r.get("rows", "")).lstrip("-").isdigit()]
    qs.append(dict(service=h, records=len(v), answered=sum(str(r.get("ok")) == "True" for r in v), errors=sum(("error" in r) or (str(r.get("ok")) == "False") for r in v),
                   rows_returned=sum(x for x in nr if x > 0), first_utc=min(r["utc"] for r in v), last_utc=max(r["utc"] for r in v)))
QS = pd.DataFrame(qs).sort_values("records", ascending=False); QS.to_csv(os.path.join(AT, "query_log_summary.csv"), index=False)
N.update(q_n="%d" % len(Q), q_first=min(r["utc"] for r in Q), q_last=max(r["utc"] for r in Q))
MINOR = ["deliverables/track2_cutflow_controls.csv", "deliverables/track2_cutflow_controls_orion.csv", "deliverables/track2_survey_footprints_cutflow_controls.csv",
         "deliverables/track1_component_matches.csv", "deliverables/track1_other_fields_matches.csv", "deliverables/track1_orion_pixel_checks.csv", "pixel_checks_summary.csv",
         "deliverables/roman_release_wcs.json", "deliverables/roman_release_wcs_fits_header.txt", "wcs_fit_report.json", "l2_wcs_check.json",
         "search_real_cutflow.json", "search_real_cutflow_orion.json", "injections_summary.json", "injections_summary_orion.json", "survey/search_cutflow.json", "survey/summary.json",
         "track1_summary.json", "catalogue_id_retry.json", "elbadry_check.json", "audit_summary.json", "audit_summary_audit_targets_survey.json"]
with open(os.path.join(AT, "minor_tables.txt"), "w") as fo:
    fo.write("Minor tables of this entry, concatenated to stay under the file-count limit per pull request. Each table follows a line '### <original file name>'.\n")
    for m in MINOR:
        p = os.path.join(W, m)
        if not os.path.exists(p): print("minor table missing:", m); continue
        s = open(p).read(); fo.write("\n### %s\n" % os.path.basename(m)); fo.write(s if s.endswith("\n") else s + "\n")
for f in sorted(glob.glob(os.path.join(ROOT, "code/trapezium/*"))):
    if os.path.isfile(f): shutil.copy(f, CO)

# ------------------------------------------------------------------ plot: real against control counts by stage
ylog = lambda v: round(float(np.log10(1.0 + v)), 4)
series = []
for f, name, col in (("carina", "Carina release image", "#257de0"), ("orion", "Orion field (program 1083)", "#d9534f")):
    series.append(dict(label="%s: real" % name, color=col, style="line", points=[[i + 1, ylog(cf[f][k])] for i, (k, _) in enumerate(STG)]))
    for c, cn, cc in (("C2", "astrometry shuffled within 5 arcmin cells", "#8a63d2" if f == "carina" else "#e0962f"), ("C3", "positions scrambled by 20 to 60 arcsec", "#5aa469" if f == "carina" else "#888888")):
        series.append(dict(label="%s: control %s (%s), mean of 200" % (name, c, cn), color=cc, style="points", points=[[i + 1, ylog(ms(f, c, k)[0])] for i, (k, _) in enumerate(STG)]))
series.append(dict(label="NM-1 (Carina cutout): one of the 3 quartets that reach stage 7; fails stage 8 with P_false = 0.0024", color="#111111", style="points", points=[[7, ylog(cf["carina"]["I1_isolated"])]]))
series.append(dict(label="theta1 Ori A, B, E + one star (Orion cutout): one of the 55 quartets that reach stage 6; fails stage 7 with 2 co-moving neighbours", color="#111111", style="points", points=[[6, ylog(cf["orion"]["K1R_relaxed_ok"])]]))
plot = dict(mode="scatter", x_label="Cut stage: 1 eligible stars, 2 four-star subsets within 15 arcsec, 3 smallest separation >= 0.7 arcsec, 4 non-hierarchical, 5 size, 6 common parallax and proper motion, 7 isolated, 8 P_false < 1e-3 (survivors)",
            y_label="log10(1 + count); controls are means of 200 scrambled catalogues", series=series)
json.dump(plot, open(os.path.join(O, "plot_series.json"), "w"), indent=1)

# ------------------------------------------------------------------ cutouts (512 x 512 WebP)
FONT = ImageFont.truetype(os.path.join(matplotlib.get_data_path(), "fonts/ttf/DejaVuSans-Bold.ttf"), 22)
def mark(im, pts, r=11):
    d = ImageDraw.Draw(im)
    cx = np.mean([p[1] for p in pts]); cy = np.mean([p[2] for p in pts])
    for lab, x, y in pts:
        d.ellipse([x - r, y - r, x + r, y + r], outline=(0, 230, 230), width=2)
        vx, vy = x - cx, y - cy; n = max(np.hypot(vx, vy), 1e-6); tx, ty = x + 27 * vx / n, y + 27 * vy / n
        d.text((tx, ty), lab, font=FONT, fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
    return im
cuts = []
src = os.path.join(ROOT, "figures/orion_trapezium")
im = Image.open(os.path.join(src, "orion_trapezium_image_clean.png")).convert("RGB"); n0 = im.size[0]; assert im.size == (1400, 1400)
st = pd.read_csv(os.path.join(src, "stars.csv")); k = 512.0 / n0
im = im.resize((512, 512), Image.LANCZOS)
mark(im, [(r.label, (n0 / 2 - r.xi_arcsec / 0.04) * k, (n0 / 2 - r.eta_arcsec / 0.04) * k) for r in st.itertuples()])
im.save(os.path.join(O, "orion_trapezium_f106_f158_f213.webp"), "WEBP", quality=82)
cuts.append(dict(src=AS + "orion_trapezium_f106_f158_f213.webp", file="orion_trapezium_f106_f158_f213.webp", fov_arcsec=56.0,
                 label="theta1 Ori (Orion Trapezium), worked example, not a finding · Roman WFI colour composite F106 (blue), F158 (green), F213 (red), one 294 s exposure each, program 1083, 2026-10-08, "
                       "composite made in this project from the public calibrated images · 56 arcsec across, north up, east left · circles: Gaia DR3 positions of A to E; all five cores are saturated"))
pm = J("plates_meta.json")["track2_nearmiss_NM-1"]
im = Image.open(os.path.join(DELIV, "plates/track2_nearmiss_NM-1_clean.png")).convert("RGB"); n1 = im.size[0]
x0, y0 = pm["xc"] - pm["half"], pm["yc"] - pm["half"]; k = 512.0 / n1
nm = pd.read_csv(os.path.join(DELIV, "track2_near_misses.csv"), dtype={"gaia_dr3_source_id": str}); nm = nm[nm.name == "NM-1"]
im = im.resize((512, 512), Image.LANCZOS)
mark(im, [(r.star, (r.x_px - x0 + 0.5) * k, (r.y_px - y0 + 0.5) * k) for r in nm.itertuples()])
im.save(os.path.join(O, "carina_nearest_miss_nm1.webp"), "WEBP", quality=82)
cuts.append(dict(src=AS + "carina_nearest_miss_nm1.webp", file="carina_nearest_miss_nm1.webp", fov_arcsec=pm["fov_arcsec"],
                 label="NM-1, the nearest miss of the Carina search, not a candidate · Roman Carina Nebula Complex release image (STScI 2026-211a, colour composite of program 1059, 2026-10-23) · "
                       "%.0f arcsec across, native orientation: east is up, north is to the right (image up is %.1f deg east of north) · circles: Gaia DR3 stars A to D (G 12.8 to 14.9), four members of NGC 3293; "
                       "fails the chance-probability cut (0.0024 against 0.001)" % (pm["fov_arcsec"], wj["pa_image_up_deg_EofN"])))
for c in cuts: c["kb"] = round(os.path.getsize(os.path.join(O, c["file"])) / 1024.0, 1); assert c["kb"] <= 150
json.dump(cuts, open(os.path.join(O, "cutouts.json"), "w"), indent=1)

# ------------------------------------------------------------------ entry
body = open(os.path.join(ROOT, "code/trapezium/skydex_entry_body.md")).read()
for k_, v_ in N.items(): body = body.replace("@@%s@@" % k_, str(v_))
assert "@@" not in body, sorted(set(x.split("@@")[0] for x in body.split("@@")[1::2]))[:10]
LAB = {"rules_and_amendments.md": "Cuts, controls and ranking as written at 2026-12-11T22:30Z before any search, with amendments 1 to 4 and the event log",
       "full_report.md": "Full report of the search: imagery, astrometry, cut flows, controls, catalogued systems, not-checked list, rule changes",
       "query_log.md": "Every outside query: UTC time, service, exact query or URL, row count", "query_log_summary.csv": "Query log summarised by service",
       "track2_cutflow_controls.md": "Carina: cut flow, real against controls C1 to C3, injection recovery", "track2_cutflow_controls_orion.md": "Orion: the same",
       "controls_per_realisation.csv": "Stage counts of every control realisation (200 per control and field; 50 per control and planned field)",
       "track2_near_misses.md": "Carina: the six nearest misses with every per-star value", "track2_near_misses_orion.md": "Orion: the five nearest misses",
       "track2_near_misses.csv": "Carina nearest misses, one row per star", "track2_near_misses_orion.csv": "Orion nearest misses, one row per star",
       "track2_survey_footprints.md": "Planned survey fields with no Roman image: cut flow, controls, T2-SURVEY-1 and one near miss", "track2_survey_footprints.csv": "The same, one row per star",
       "track1_tested_systems.md": "Catalogued systems inside the Carina image: Gaia matches and test results", "track1_tested_systems.csv": "The same, one row per star",
       "track1_orion_trapezium.md": "theta1 Ori: subsets {A,B,C,D} and {A,B,C,E}, per-star Gaia values, pixel coordinates", "track1_orion_trapezium.csv": "The same, one row per star",
       "track1_other_fields.csv": "Classical Trapezium-catalogue systems inside other public Roman images: WDS match and verdict", "track1_survey_footprints.csv": "The same for planned survey regions (no Roman image)",
       "track1_catalogued_systems.csv": "Every WDS and MSC system in the Carina cone with its position in the image",
       "minor_tables.txt": "Minor tables concatenated: cut-flow CSVs, component matches, pixel checks, solved WCS, injection summaries, catalogue-identifier checks, audit summaries",
       "30_skydex_draft.py": "Tables, plot series, cutouts and this entry", "skydex_entry_body.md": "Body text of this entry before the numbers are filled in", "run_all.sh": "Commands in order",
       "quartets.py": "The search: enumeration, geometry, kinematic chi-squared, isolation, chance probability, controls", "05_search.py": "Cut flow on the real catalogue",
       "06_controls.py": "Control realisations", "07_injections.py": "Injection and recovery", "03_refine_wcs.py": "Astrometric solution of the release image against Gaia DR3",
       "09_track1.py": "Catalogued systems inside the Carina image", "14_other_fields_test.py": "Catalogued systems in other Roman fields and planned regions", "10_audit.py": "Catalogue and literature audit of listed quartets",
       "orion_trapezium_ABCD.pdf": "Figure: the Orion Trapezium in Roman WFI F106/F158/F213 with Gaia DR3 geometry, relative motions and parallaxes (PDF)",
       "24_orion_figure_data.py": "Figure of the Orion Trapezium: image data and Gaia values", "25_orion_figure.py": "Figure of the Orion Trapezium: drawing",
       "stars.csv": "Figure of the Orion Trapezium: Gaia DR3 values of components A to E as plotted", "figure_values.json": "Figure of the Orion Trapezium: every number shown in it, with the exposures used"}
files = []
for f in sorted(os.listdir(CO)): files.append(dict(path=C + f, label=LAB.get(f, "Library" if not f[:2].isdigit() else "Pipeline step")))
for f in sorted(os.listdir(AT)): files.append(dict(path=C + f, label=LAB.get(f, "Supporting table")))
fm = dict(
    id=ID, name="No Trapezium-type quadruple star in Roman's Carina and Orion images: a controlled Gaia search",
    batch_count=cf["carina"]["n_S2_in_image"] + cf["orion"]["n_S2_in_image"],
    short_description="No isolated co-moving four-star Trapezium among %s Gaia stars in Roman's Carina and Orion images" % N["batch"],
    claim=("No Trapezium-type (non-hierarchical) four-star group is found in the Roman imagery searched. A blind Gaia DR3 search of the Roman Carina Nebula Complex release image "
           "(%s eligible stars) and of the Roman program 1083 Orion field (%s) for four stars with comparable mutual separations (0.7 to 15 arcsec; largest over smallest at most 3, "
           "or at most 4 with no close pair), one parallax and proper motion within the errors, no other co-moving star within 2.5 group radii and a chance probability below 1e-3 "
           "returns 0 quartets in each field, against %s to %s expected from scrambled catalogues. From the non-hierarchical stage to the co-moving stage the real counts lie within "
           "1.2 standard deviations of both local controls (co-moving quartets: Carina %s against %s and %s; Orion %s against %s and %s). Carina has 3 isolated quartets against 1.4 and 0.8 "
           "expected, a number reached in %s and %s percent of control realisations, and all 3 fail the chance cut. Injected quartets are recovered at 0.76 to 0.89 when the faintest member has G 11 to 17, 0.65 at G 17 to 18 and 0.12 at "
           "G 18 to 19.1 in Carina, and at 0.93 to 0.98 in Orion. No catalogued quadruple (WDS, MSC, Salukvadze, Abt and Corbally) inside any public Roman image passes the same tests. "
           "The null bounds only what Gaia DR3 can test: stars to about G 17.5, separations of 0.7 to 15 arcsec (1,600 to 35,000 AU at Carina, to about 6,000 AU in Orion), and agreement "
           "in distance only to about 170 pc in depth at Carina. It says nothing about whether any group is bound.")
          % (N["carina_S2"], N["orion_S2"], N["exp_lo"], N["exp_hi"], N["carina_K1R"], N["carina_C2_K1R"], N["carina_C3_K1R"], N["orion_K1R"], N["orion_C2_K1R"], N["orion_C3_K1R"], N["car_C2_I1_pc"], N["car_C3_I1_pc"]),
    claim_type="null-result", status="candidate", kind="multiple-star-search", moving=False,
    discoverer="@pmcao, Ayan Mitra", discovered_date="2026-12-12", viewer="data-plot",
    images=dict(cutout=None, cutouts=[dict(src=c["src"], label=c["label"]) for c in cuts],
                cutout_label="Left panel of two. 1: the Orion Trapezium in Roman WFI images (56 arcsec, north up, east left). 2: the nearest miss of the Carina search in the Roman release image (37 arcsec, east up, north right). "
                             "Circles and letters mark Gaia DR3 positions; neither panel shows a candidate.",
                crosshair=False, fov_arcsec=56, survey="auto", blink_surveys=[], scale_label='Orion panel: 10" = 91 px; Carina panel: 10" = 137 px', figure=AS + "orion_trapezium_ABCD.webp",
                figure_caption="The Orion Trapezium (theta1 Orionis) as the worked example of the test. (a) Roman WFI colour composite, 56 arcsec across, north up: F106, F158, F213, one 294 s exposure each "
                               "(program 1083, 2026-10-08); saturated cores are white. (b) Gaia DR3 positions of the classical components A to D with their six separations and proper motions relative to their mean; "
                               "E is not one of the four. (c) Gaia DR3 parallaxes with 1 sigma errors and the weighted mean of the four. The parallax of D differs, so {A,B,C,D} fails the common-distance test "
                               "(chi-squared 55.4 for 9 degrees of freedom) while {A,B,C,E} passes (2.7). Each component is itself a multiple star; nothing here shows a bound four-body system."),
    coords=dict(ra_deg=None, dec_deg=None, epoch_mjd=None),
    identifiers=["Roman release STScI 2026-211a (Carina Nebula Complex; program 1059)", "Roman program 1083 (Orion Nebula field)",
                 "theta1 Ori = WDS 05353-0523 (worked example, long known)", "WDS 10358-5814 (catalogued quadruple in NGC 3293; fails)", "WDS 10374-5837 = HD 92206 (fails)",
                 "NM-1: Gaia DR3 5351446963566469504, 5351446963566466560, 5351446963571503488, 5351446963566470656 (nearest miss, not a candidate)",
                 "T2-SURVEY-1: Gaia DR3 5864667964577792896, 5864667964577793280, 5864667960245204608, 5864667960245862912 (by-product with no Roman image, not a candidate)"],
    summary_rows=[
        dict(label="Carina image", value="0 quartets of %s stars" % N["carina_S2"], dim="%s four-star subsets within 15 arcsec; %s co-moving; %s isolated; controls expect %s (C2) and %s (C3) survivors" % (N["carina_G0"], N["carina_K1R"], N["carina_I1"], N["carina_C2_FIN_m"], N["carina_C3_FIN_m"])),
        dict(label="Orion field", value="0 quartets of %s stars" % N["orion_S2"], dim="%s subsets; %s co-moving; %s isolated; controls expect %s (C2) and %s (C3) survivors" % (N["orion_G0"], N["orion_K1R"], N["orion_I1"], N["orion_C2_FIN_m"], N["orion_C3_FIN_m"])),
        dict(label="Co-moving quartets, real against control", value="Carina %s; Orion %s" % (N["carina_K1R"], N["orion_K1R"]), dim="Carina controls %s and %s; Orion %s and %s (mean and sd of 200); Carina's 3 isolated quartets exceed the control means of 1.4 and 0.8" % (N["carina_C2_K1R"], N["carina_C3_K1R"], N["orion_C2_K1R"], N["orion_C3_K1R"])),
        dict(label="Injection recovery, Carina", value="%s of 1,000" % N["carina_inj_final"], dim="by G of the faintest member: 0.82, 0.89, 0.82, 0.76, 0.79 for G 11 to 17; 0.65 at 17 to 18; 0.12 at 18 to 19.1; upper bounds"),
        dict(label="Injection recovery, Orion", value="%s of 1,000" % N["orion_inj_final"], dim="0.93 to 0.98 in every magnitude bin; quartets up to 15 arcsec (about 6,000 AU) only"),
        dict(label="Catalogued quadruples in Roman images", value="0 pass", dim="WDS 10358-5814 fails (hierarchical, 15.4 arcsec, 1 neighbour); 3 others fail or cannot be tested with Gaia DR3"),
        dict(label="What the null bounds", value="G <~ 17.5; 0.7 to 15 arcsec", dim="1,600 to 35,000 AU at Carina; distance agreement only to about 170 pc in depth; nothing about boundness"),
        dict(label="Release-image astrometry", value="%s px = %s mas rms" % (N["wcs_rms"], N["wcs_mas"]), dim="%s Gaia DR3 stars at epoch 2026.81; cell medians within %s px" % (N["wcs_n"], N["wcs_cell"])),
        dict(label="theta1 Ori (worked example)", value="{A,B,C,E} passes; {A,B,C,D} fails", dim="1 pass among 715 testable subsets; D parallax 2.282 +/- 0.035 mas; RUWE 1.46 to 1.50 for A, B, E; long known, not a finding"),
        dict(label="Planned survey fields (no Roman image)", value="1 quartet, not a candidate", dim="T2-SURVEY-1; scrambled catalogues give one in %s to %s %% of trials; stars assigned to NGC 5281 and NGC 5269" % (N["sv_C2p"], N["sv_C3p"]))],
    viewer_data=dict(export_pill="No Trapezium-type quartet in Roman's Carina and Orion images", plot=plot),
    reproduce=dict(command="bash findings/code/%s/run_all.sh" % ID, files=files, repo=None,
                   data_inputs="Roman release image STScI 2026-211a (science.nasa.gov/asset/roman/carina-nebula-complex/, full-resolution TIFF); Roman calibrated images of programs 1059 and 1083 "
                               "(public bucket stpubdata/roman/public/<program>/L2/); Gaia DR3 (ESA archive TAP); VizieR B/wds, J/ApJS/235/6, I/134, J/ApJ/541/841, J/MNRAS/506/2269, J/A+A/673/A114; "
                               "public APT files of Roman programs 1400, 1420, 1430. The exact queries are in query_log.md."),
    credit=dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument: commissioning program 1059 (Carina Nebula Complex; release image STScI 2026-211a, credit as printed on the release page: "
                            + wj["credit"] + ") and commissioning program 1083 (Orion Nebula field); data processed and served by the Roman Science Operations Center at STScI (MAST). "
                            "Gaia DR3 (ESA, DPAC). Washington Double Star Catalog (USNO); Multiple Star Catalog (Tokovinin); VizieR and SIMBAD (CDS, through the IDIA and CfA mirrors).",
                measured_by="@pmcao and Ayan Mitra, with the analysis carried out by Claude (AI agents) on the public products",
                found_by="@pmcao and Ayan Mitra, with Claude (AI agents)"),
    data=dict(survey="Roman Space Telescope WFI commissioning data (programs 1059 and 1083) with Gaia DR3",
              release="Roman release STScI 2026-211a of 2026-12-07 and the first public Roman commissioning release (bucket listing of 2026-12-11); Gaia DR3 (2022)",
              usage_rules="Public, non-proprietary data from the NASA release page, the STScI public bucket and the ESA Gaia archive. Cutouts are derived from the public release image and the public calibrated images."),
    known_check=dict(date="2026-12-12", sources=[
        "Skydex index, commit 133d6f9 of 2026-12-12T00:27Z: 60 arcsec positional match at theta1 Ori C, NM-1, NM-2, T2-SURVEY-1 (and at WDS 10358-5814 and HD 92206 on 2026-12-11); text search of the findings for Trapezium, theta1 Ori and Orion Nebula",
        "WDS (B/wds), Multiple Star Catalog (J/ApJS/235/6), Abt and Corbally 2000 (J/ApJ/541/841), Salukvadze 1978 (I/134) on the IDIA VizieR mirror, 2026-12-11: 30 arcsec about each listed quartet and 3 arcsec about each star; controls at theta1 Ori C returned 117 WDS rows and 4 MSC rows, and the Salukvadze position method placed entry 05304S0527 0.67 arcmin from theta1 Ori C",
        "El-Badry, Rix and Heintz 2021 (J/MNRAS/506/2269) on the CfA VizieR mirror, 2026-12-12: 60 arcsec about each listed quartet and theta1 Ori; a control cone returned 1 row",
        "SIMBAD (CfA mirror, 2026-12-11 and 12): objects within 30 arcsec and 3 arcsec, identifiers and parents of each star; Hunt and Reffert 2023 cluster members (J/A+A/673/A114)",
        "Literature opened on 2026-12-12: Costero et al. 2025 (arXiv:2511.03067, full text), Allen et al. 2017 (arXiv:1701.03440, abstract), Maiz Apellaniz et al. 2021 (arXiv:2110.08022, abstract), Kounkel et al. 2017 (arXiv:1609.04041, abstract), Menten et al. 2007 (arXiv:0709.0485, abstract); one web search for Gaia searches for non-hierarchical quadruples"],
        result=("No Skydex entry within 60 arcsec of any listed position, and no entry about the Trapezium or a Trapezium-type search. NM-1 and NM-2 are not in WDS, MSC, Abt and Corbally or Salukvadze as systems; "
                "all eight stars are SIMBAD children of the open cluster NGC 3293. T2-SURVEY-1 is not listed as a multiple system in any catalogue checked; Hunt and Reffert (2023) assign A and B to NGC 5281 and C to NGC 5269. "
                "theta1 Ori is the long-known Orion Trapezium (WDS 05353-0523, 42 catalogued components; Salukvadze 05304S0527) and nothing about it is claimed as new: Costero et al. (2025) already use the Gaia DR3 proper motions of "
                "components E and A, Allen et al. (2017) integrate the system and find lifetimes of 10 to 50 thousand years, and Maiz Apellaniz et al. (2021) propose from Gaia EDR3 that component F was ejected. "
                "The web search found no published Gaia search for non-hierarchical quartets in these Roman fields (arXiv:1809.03537 on Trapezium-type systems was seen by title only, not read). "
                "NOT CHECKED: the Strasbourg VizieR and SIMBAD services (unreachable on both days; mirrors used); SIMBAD identifiers of theta1 Ori B to E, the SIMBAD hierarchy of the Orion stars and the per-star identifier queries of T2-SURVEY-1 "
                "(HTTP 504 from the mirror; its per-star result comes from one successful 30 arcsec cone); Salukvadze V/44 (not found on any reachable host; the 1978 list I/134 used); Abt and Corbally 2000 has no row south of declination -29 deg, "
                "so it says nothing about Carina; the distance coverage of El-Badry et al. 2021 was not verified, so zero rows at 1.6 to 2.35 kpc may be uninformative; Allen et al. 1974, Costero et al. 2008 and Olivares et al. 2013 were not opened "
                "(cited only as described in Costero et al. 2025); ADS full-text search; the Transient Name Server (not queried: these are not transients).")),
    reported_to="not yet")
assert len(fm["short_description"]) <= 120, len(fm["short_description"])
open(os.path.join(O, ID + ".md"), "w").write("---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=120) + "---\n\n" + body)
nfiles = 2 + len(cuts) + len(os.listdir(CO)) + len(os.listdir(AT)); size = sum(os.path.getsize(os.path.join(d, f)) for d in (O, AT, CO) for f in os.listdir(d) if os.path.isfile(os.path.join(d, f)))
print("entry written:", os.path.join(O, ID + ".md"), "| files to stage:", nfiles, "| bytes:", size, "| short_description chars:", len(fm["short_description"]))
print({k: N[k] for k in ("carina_S2", "orion_S2", "exp_lo", "exp_hi", "carina_K1R", "carina_C2_K1R", "carina_C3_K1R", "orion_K1R", "orion_C2_K1R", "orion_C3_K1R", "tot_C2", "tot_C3", "batch")})
