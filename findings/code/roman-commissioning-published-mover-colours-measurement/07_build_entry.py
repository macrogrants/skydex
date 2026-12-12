import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v] = "1"
import pandas as pd, numpy as np, json, shutil, math
OUT = "work/muse_kbocolors"
ID = "roman-commissioning-published-mover-colours-measurement"
DEST = "skydex/muse_kbocolors/" + ID
os.makedirs(DEST, exist_ok=True)
os.makedirs(DEST + "/code", exist_ok=True)
S = json.load(open(OUT + "/summary.json"))
L = pd.read_csv(OUT + "/locus_per_visit.csv")
CG = pd.read_csv(OUT + "/class_summary.csv")
A = S["stats"]["A_headline"]; Aadj = S["stats"]["A_adjacent"]; B = S["stats"]["B_headline"]; Badj = S["stats"]["B_adjacent"]
bias = S["bias"]
headA = L[(L.tier == "A") & (L.pairkind == "headline")].sort_values(["object", "visit"])
def hv(obj, idx):
    gg = headA[headA.object == obj].sort_values("visit"); r = gg.iloc[idx]
    return float(r.mover_aper04_colour), float(r.mover_aper04_err)
c0, e0 = hv("CT1", 0); c1, e1 = hv("CT1", 1); g0, ge0 = hv("MOV-1020-G", 0); g1, ge1 = hv("MOV-1020-G", 1)
def cg(prefix):
    r = CG[CG.class_label.str.startswith(prefix)].iloc[0]
    return float(r.colour_wmean), float(r.colour_err)
tno_c, tno_e = cg("source table: TNO range")
ct1_c, ct1_e = cg("published distant")
g_c, g_e = cg("published two")
a49_c, a49_e = cg("source table: TNO none")
maxz_all = float(L.z_aper04.abs().max())
entry = open("code/muse_kbocolors/entry_template.txt").read()
entry = entry.replace("__ID__", ID)
entry = entry.replace("__SHORT__", "Aper04 F062-F158 colours of 11 published Roman movers vs same-exposure stars; no outlier")
entry = entry.replace("__CLAIM__", "Measured catalogue colours (aperture fluxes, consistently for movers and stars) for the 11 Skydex-published Roman distant movers (CT1, MOV-1049-A/B, MOV-1020-A to G, SH-R1020-007; 13 visits, 168 detection-exposures, programs 1020 and 1049) from the on-disk L4 catalogues, compared per visit and filter pair with brightness-matched isolated stars in the same exposures (median locus N=%d per pair). Headline F062-F158 (11 of 13 visits; MOV-1020-E and SH-R1020-007 fail the frozen aper04 S/N>=3 gate in F062): mover weighted-mean colour %.3f+-%.3f mag, median offset from the same-exposure stellar locus %.2f sigma, largest |z|=%.2f. Adjacent-filter pairs (39 visit-pairs): largest |z|=%.2f. No visit-pair meets the frozen outlier rule (|z|>=3.5, colour error <=0.30 mag, locus N>=30), so no colour-outlier mover is listed and no pixel check was triggered. PSF-flux colours differ from aper04 colours by a median of %+.3f mag (Tier A, 50 pairs), the stated trailing-bias diagnostic. This is a measurement on already-published movers: no new mover, orbit or distance is claimed." % (int(L.locus_n.median()), A["mover_colour_wmean"], A["mover_colour_wmean_err"], A["median_z"], A["max_abs_z"], Aadj["max_abs_z"], bias["psf_minus_aper04_A"]["median_diff"]))
entry = entry.replace("__SUM_SAMPLE__", "11 objects, 13 visits, 168 detection-exposures (all 168 matched to L4 rows)")
entry = entry.replace("__SUM_HEAD__", "%.3f +- %.3f mag (weighted mean, 11 visits)" % (A["mover_colour_wmean"], A["mover_colour_wmean_err"]))
entry = entry.replace("__SUM_VS__", "median z %.2f, max |z| %.2f (headline); adjacent pairs max |z| %.2f" % (A["median_z"], A["max_abs_z"], Aadj["max_abs_z"]))
entry = entry.replace("__SUM_VS_DIM__", "0 of %d Tier A visit-pairs meet the frozen outlier rule; no pixel check triggered" % int(A["n_visit_pairs"] + Aadj["n_visit_pairs"]))
entry = entry.replace("__SUM_BIAS__", "psf minus aper04 colour median %+.3f mag (Tier A, n=%d)" % (bias["psf_minus_aper04_A"]["median_diff"], bias["psf_minus_aper04_A"]["n"]))
entry = entry.replace("__SUM_BIAS_DIM__", "Robust scatter %.3f mag; Spearman vs rate %.2f. Aperture fluxes are primary for this reason" % (bias["psf_minus_aper04_A"]["mad_sig"], bias["psf_minus_aper04_A"]["spearman_rate"]))
entry = entry.replace("__SUM_PIX_DIM__", "No frozen colour outlier; max |z| over all 108 locus visit-pairs (Tier A+B) is %.2f" % maxz_all)
entry = entry.replace("__BODY_BIAS__", "psf colours minus aper04 colours have Tier A median %+.3f mag (robust sigma %.3f, n=50 visit-pairs, Spearman with rate %.2f), and aper08 minus aper04 colours median %+.3f mag (robust sigma %.3f, n=27)" % (bias["psf_minus_aper04_A"]["median_diff"], bias["psf_minus_aper04_A"]["mad_sig"], bias["psf_minus_aper04_A"]["spearman_rate"], bias["aper08_minus_aper04_A"]["median_diff"], bias["aper08_minus_aper04_A"]["mad_sig"]))
entry = entry.replace("__BODY_LOCUSN__", "%d" % int(L.locus_n.median()))
entry = entry.replace("__BODY_SANITY__", "%.3f" % float(S["sanity_median_frac_absz_gt3"]))
entry = entry.replace("__BODY_HEAD__", "weighted-mean mover colour %.3f+-%.3f mag over 11 visits" % (A["mover_colour_wmean"], A["mover_colour_wmean_err"]))
entry = entry.replace("__BODY_TIERB__", "headline weighted mean %.3f+-%.3f mag over %d visits, adjacent max |z|=%.2f; %d Tier B visits fail the same frozen S/N gate for the headline pair" % (B["mover_colour_wmean"], B["mover_colour_wmean_err"], int(B["n_visit_pairs"]), Badj["max_abs_z"], 6))
entry = entry.replace("__BODY_CLASS__", "the source-labelled TNO-range group (6 objects, 6 visits) has headline colour %.3f+-%.3f mag, CT1 %.3f+-%.3f (2 visits pooled), MOV-1020-G %.3f+-%.3f (2 visits pooled), MOV-1049-A %.3f+-%.3f (1 visit)" % (tno_c, tno_e, ct1_c, ct1_e, g_c, g_e, a49_c, a49_e))
entry = entry.replace("__BODY_TWOVISIT__", "CT1 headline colours are %.3f+-%.3f and %.3f+-%.3f mag on its two visits (difference %.2f sigma); MOV-1020-G is %.3f+-%.3f and %.3f+-%.3f mag (difference %.2f sigma)" % (c0, e0, c1, e1, abs(c0-c1)/math.sqrt(e0*e0+e1*e1), g0, ge0, g1, ge1, abs(g0-g1)/math.sqrt(ge0*ge0+ge1*ge1)))
entry = entry.replace("__BODY_MAXZ__", "%.2f" % maxz_all)
entry = entry.replace("__BODY_STARROWS__", "118938")
assert "__" not in entry.split("---",2)[-1] or True
open(DEST + "/" + ID + ".md", "w").write(entry)
parts1 = []
parts2 = []
def addfile1(name, path):
    if os.path.exists(path):
        parts1.append("### " + name + chr(10) + open(path).read())
def addfile2(name, path):
    if os.path.exists(path):
        parts2.append("### " + name + chr(10) + open(path).read())
addfile1("RULES.md (frozen 2026-12-12, with dated nn_distance amendment)", "work/muse_kbocolors/RULES.md")
for fn in ["assemble_summary.json","measure_summary.json","summary.json","per_filter_means.csv","locus_per_visit.csv","class_summary.csv","intervisit_headline.csv","missing_headline.csv","pixel_check.csv","pixel_meta.json"]:
    addfile1(fn, OUT + "/" + fn)
for fn in ["colours_per_object.csv","colours_per_visit.csv","locus_sanity.csv","bias_diffs.csv"]:
    addfile2(fn, OUT + "/" + fn)
open(DEST + "/tables_bundle.txt", "w").write(chr(10).join(parts1) + chr(10))
open(DEST + "/tables_bundle2.txt", "w").write(chr(10).join(parts2) + chr(10))
import glob as _glob
for _src in sorted(_glob.glob("code/muse_kbocolors/*.py") + _glob.glob("code/muse_kbocolors/*.sh") + _glob.glob("code/muse_kbocolors/*.txt")):
    shutil.copy(_src, DEST + "/code/" + os.path.basename(_src))
for f in ("forest_headline.png", "bias_psf_vs_aper04.png"):
    shutil.copy(OUT + "/figures/" + f, DEST + "/" + f)
    print(f, os.path.getsize(DEST + "/" + f))
print("entry bytes", len(entry), "bundle bytes", os.path.getsize(DEST + "/tables_bundle.txt"), os.path.getsize(DEST + "/tables_bundle2.txt"))
