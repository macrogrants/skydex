"""Draft Skydex entry for the dropout candidates: cutouts, figure, plot series, attached tables and code, and the entry text.
Every number in the entry is read here from the result files of the earlier steps.  Nothing is sent anywhere.
Outputs: skydex/highz/<id>/{<id>.md, *.webp, attach/, code/}
Run    : .venv/bin/python code/highz/30_skydex_draft.py     then     .venv/bin/python code/highz/31_stage.py <checkout of the Skydex repository>"""
import os, json
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io, glob, json, shutil, numpy as np, pandas as pd, yaml
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, "code/highz"); import sedlib
ID = "roman-pfac-edfs-z7-dropout-candidates"
O = "skydex/highz/" + ID; AT = O + "/attach"; CO = O + "/code"; D = "work/highz/sel/"
shutil.rmtree(O, ignore_errors=True)
for d in (AT, CO): os.makedirs(d)
PC = "findings/code/%s/" % ID; AS = "findings/assets/%s/" % ID
FILT = ["f062", "f087", "f106", "f129", "f158", "f184"]; PIV = {f: round(float(sedlib.pivot("Roman_WFI." + f.upper())) / 1e4, 3) for f in FILT}
C = pd.read_csv(D + "candidates_final.csv", dtype=str); Cn = pd.read_csv(D + "candidates_final.csv"); OT = pd.read_csv(D + "other_vetted_sources.csv"); DW = pd.read_csv(D + "dwarf_like.csv")
RJ = pd.read_csv(D + "rejections_by_cause.csv", dtype={"field": str}); CT = pd.read_csv(D + "controls_summary.csv", dtype={"field": str})
rj = lambda f, s: int(RJ[(RJ.field == f) & RJ.stage.str.contains(s, regex=False)].n.iloc[0])
A84 = pd.read_csv(D + "area_1084.csv"); A62 = pd.read_csv(D + "area_1062.csv")
area = {"1084": float(A84[A84.item.str.contains("class f087")].area_deg2.iloc[0]), "1062": float(A62[A62.item.str.startswith("class f087")].area_deg2.iloc[0])}
DP = {p: pd.read_csv(D + "depth_real_%s.csv" % p).set_index("filt") for p in ("1084", "1062")}
EX = {p: pd.read_csv(D + "expected_real_%s.csv" % p) for p in ("1084", "1062")}; EXS = {p: pd.read_csv(D + "expected_real_%s_aperture_loss_0.225.csv" % p) for p in ("1084", "1062")}
ED = pd.read_csv(D + "expected_density.csv")
n = len(Cn); n84 = int((Cn.field.str.contains("1084")).sum()); n62 = n - n84; t2 = int(Cn["class"].str.contains("tier 2").sum())
assert n == 10 and n84 == 6 and n62 == 4, (n, n84, n62)
LEAD = "R1084_261p72x37y69_1150_4838"; L = Cn[Cn.cid == LEAD].iloc[0]
rng = lambda s, fmt="%.2f": "%s to %s" % (fmt % s.min(), fmt % s.max())

# ------------------------------------------------------------------ cutouts of the lead candidate: one 512 x 512 WebP per filter
V = pd.concat([pd.read_parquet(f) for t in ("p1_1084", "p2_1084") for f in glob.glob("work/highz/phot/%s_*_visits.parquet" % t)], ignore_index=True); V = V[V.cid == LEAD]
V["date"] = pd.to_datetime(V.mjd + 2400000.5, unit="D", origin="julian").dt.strftime("%Y-%m-%d"); mjd_lead = float(V.mjd.median())
Z = np.load("work/highz/stamps/%s.npz" % LEAD); cuts = []
def stamp(a, lo=-2.0, hi=10.0):
    s = 1.4826 * np.nanmedian(np.abs(a - np.nanmedian(a))); b = np.clip((np.nan_to_num(a, nan=0.0) / s - lo) / (hi - lo), 0, 1)
    return Image.fromarray((255 * b[::-1]).astype("u1")).resize((512, 512), Image.NEAREST)        # origin lower -> north up; east is left in the cell grid
for f in [x for x in FILT if "s_" + x in Z]:
    im = stamp(Z["s_" + f]); fn = "lead_%s.webp" % f; im.save(os.path.join(O, fn), "WEBP", quality=82); v = V[V.filt == f]
    fl, er = float(L["flux_%s_nJy" % f]), float(L["err_%s_nJy" % f])
    cuts.append(dict(src=AS + fn, label="Roman WFI %s (%.2f um) · %d visit%s, %s · %.0f ± %.0f nJy (S/N %.1f)%s" % (f.upper(), PIV[f], v.visit.nunique(), "" if v.visit.nunique() == 1 else "s",
                     v.date.min() if v.date.min() == v.date.max() else v.date.min() + " to " + v.date.max(), fl, er, fl / er, " · not detected" if fl / er < 2 else "")))
    assert os.path.getsize(os.path.join(O, fn)) <= 150000
# ------------------------------------------------------------------ figure: every candidate in every filter
fig, ax = plt.subplots(n, 6, figsize=(7.2, 1.2 * n + 0.3))
for i, r in enumerate(Cn.itertuples()):
    z = np.load("work/highz/stamps/%s.npz" % r.cid)
    for j, f in enumerate(FILT):
        a = ax[i, j]; a.set_xticks([]); a.set_yticks([])
        if "s_" + f in z:
            s = z["s_" + f]; sg = 1.4826 * np.nanmedian(np.abs(s - np.nanmedian(s))); a.imshow(s, origin="lower", cmap="gray_r", vmin=-2 * sg, vmax=8 * sg, interpolation="nearest")
        else: a.text(0.5, 0.5, "not\nobserved", ha="center", va="center", fontsize=6, transform=a.transAxes, color="gray")
        if i == 0: a.set_title(f.upper(), fontsize=8)
        if j == 0: a.set_ylabel(r.name.replace("Roman ", "") + "\nz = %.2f" % r.z_phot, fontsize=5.5, rotation=0, ha="right", va="center")
fig.subplots_adjust(left=0.2, right=0.995, top=0.97, bottom=0.005, wspace=0.03, hspace=0.03)
buf = io.BytesIO(); fig.savefig(buf, dpi=130, format="png"); plt.close(fig); im = Image.open(buf).convert("L")
for q in (80, 70, 60, 50, 40, 30):
    im.save(os.path.join(O, "all_candidates.webp"), "WEBP", quality=q)
    if os.path.getsize(os.path.join(O, "all_candidates.webp")) <= 150000: break
assert os.path.getsize(os.path.join(O, "all_candidates.webp")) <= 150000
# ------------------------------------------------------------------ plot: measured fluxes against wavelength
cols = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf"]; series = []
for i, r in enumerate(Cn.itertuples()):
    pts = [[PIV[f], round(float(getattr(r, "flux_%s_nJy" % f)), 1)] for f in FILT if getattr(r, "flux_%s_nJy" % f, np.nan) == getattr(r, "flux_%s_nJy" % f, np.nan)]
    series.append(dict(label="%s (z_phot %.2f)" % (r.name, r.z_phot), style="line", color=cols[i], points=pts))
plot = dict(mode="scatter", x_label="Filter pivot wavelength (micron): F062 0.62 (EDFS only), F087, F106, F129, F158, F184", y_label="Flux in a 0.2 arcsec aperture, corrected to total for a point source (nJy)", legend_pos="top-left", series=series)
# ------------------------------------------------------------------ attached tables and code
TAB = [("candidates_final.csv", "The 10 candidates: positions, fluxes and magnitudes per filter, redshift solutions, alternatives, size test, exposure-level checks, Euclid measurements"),
       ("other_vetted_sources.csv", "Three further sources that passed the automatic rules: two point-like T-dwarf-like sources and one low-redshift red galaxy"),
       ("dwarf_like.csv", "Every source passing rules B1 to B3 that a dwarf template fits better than any galaxy template"),
       ("rejections_by_cause.csv", "Cut flow of both fields with the number rejected at each step and the cause"),
       ("visual_inspection.csv", "Verdict and note for each of the 20 sources whose cutouts were inspected in every filter"),
       ("controls_summary.csv", "Reversed and scrambled filter-order controls through the same chain"), ("controls_allred.csv", "Control sources that pass with every red-labelled filter detected"), ("controls_reversed_inspected.csv", "Reversed-control passes: verdict from the cutouts and cross-match with dwarf lists"),
       ("cand_concentration.csv", "Curve-of-growth ratio of each source against stars measured with the same code"), ("flux_scale_euclid.csv", "Flux-scale check of the aperture photometry against Euclid Q1"),
       ("l2_summary.csv", "Exposure-level check per source: detector positions, detectors, dates, persistence look-back, data-quality flags"),
       ("cand_euclid.csv", "Euclid Q1 aperture measurements (VIS, Y, J, H) and DECam g, r, i, z at the EDFS sources"), ("cand_euclid_dr1.csv", "Euclid DR1 deep-survey catalogue at the EDFS sources"),
       ("cand_novelty.csv", "SIMBAD, NED and VizieR cones per source"), ("cand_novelty_log.txt", "Control queries of the novelty checks"), ("cand_skydex_tns.txt", "Skydex index and Transient Name Server (Fink mirror) cones with the control"),
       ("cand_euclid_dr1_log.txt", "Control query of the Euclid DR1 check"),
       ("completeness_real_1084.csv", "PFAC: completeness against redshift and continuum magnitude"), ("completeness_real_1062.csv", "EDFS: the same"),
       ("completeness_real_1084_cat.csv", "PFAC: catalogue-stage completeness factors by magnitude"), ("completeness_real_1062_cat.csv", "EDFS: the same"),
       ("depth_real_1084.csv", "PFAC: empty-aperture noise and 5 sigma depth per filter at the blank companion positions"), ("depth_real_1062.csv", "EDFS: the same"),
       ("area_1084.csv", "PFAC: area and exposure per filter and class"), ("area_1062.csv", "EDFS: the same"),
       ("expected_density.csv", "Expected surface density of z = 6.5 to 10 galaxies by magnitude limit from the two luminosity-function families"),
       ("expected_real_1084.csv", "PFAC: expected number with the measured completeness"), ("expected_real_1062.csv", "EDFS: the same"),
       ("expected_real_1084_aperture_loss_0.225.csv", "PFAC: expected number if the aperture magnitude is 0.225 mag fainter than the total"), ("expected_real_1062_aperture_loss_0.225.csv", "EDFS: the same"),
       ("real_1084_survivors.csv", "PFAC: every source passing rules B1 to B3 with its photometry"), ("real_1062_survivors.csv", "EDFS: the same"),
       ("cutflow.csv", "Stage-B cut flow of every list, real and control"), ("pass1_log.txt", "Pass-1 decisions of every list"), ("euclid_veto_log.txt", "Euclid VIS veto log")]
for f, _ in TAB: shutil.copy(D + f, AT)
EXTRA = [("work/highz/RULES_2026-12-12.md", "rules_and_amendments.md", "Selection rules written before any candidate was viewed, with seven dated amendments"),
         ("work/highz/RULES_stageA.json", "rules_stageA.json", "Catalogue-stage parameters"), ("work/highz/RULES_stageB.json", "rules_stageB.json", "Pixel-stage parameters"),
         ("work/highz/colours/summary.txt", "expected_colours_summary.txt", "Expected Roman colours of high-redshift galaxies, quasars, low-redshift galaxies and dwarfs from the fetched templates"),
         ("work/highz/colours/template_info.csv", "template_info.csv", "Templates and filter curves used, with their sources"),
         ("work/highz/ee_fractions.json", "ee_fractions.json", "Point-source encircled-energy fractions per filter from the catalogue metadata"),
         ("work/highz/known/known_recovery.csv", "known_recovery_cosmos.csv", "Forced photometry at known z > 5.9 objects in the COSMOS field (program 1049; F062 and F158 only)"),
         ("work/highz/photoz/final_photoz.csv", "photoz_vetted.csv", "Template fits of the 13 vetted sources"),
         ("work/highz/presel/counts.csv", "stageA_counts.csv", "Catalogue-stage counts of every list")]
for src, dst, _ in EXTRA:
    if os.path.exists(src): shutil.copy(src, os.path.join(AT, dst))
EXTRA = [e for e in EXTRA if os.path.exists(os.path.join(AT, e[1]))]
for r in Cn.itertuples():                                   # fitted-SED figure of each candidate
    p = "work/highz/photoz/final_sed_%s.png" % r.cid
    if os.path.exists(p): Image.open(p).convert("RGB").save(os.path.join(AT, "sed_%s.webp" % r.name.replace("Roman ", "").replace("+", "p").replace("-", "m")), "WEBP", quality=70)
# minor tables concatenated into one text file, each after a line '### <original name>', to stay under the file-count limit per pull request
MINOR = ["cand_novelty_log.txt", "cand_euclid_dr1_log.txt", "completeness_real_1084_cat.csv", "completeness_real_1062_cat.csv", "depth_real_1084.csv", "depth_real_1062.csv", "area_1084.csv", "area_1062.csv",
         "expected_density.csv", "expected_real_1084.csv", "expected_real_1062.csv", "expected_real_1084_aperture_loss_0.225.csv", "expected_real_1062_aperture_loss_0.225.csv", "cutflow.csv", "pass1_log.txt",
         "euclid_veto_log.txt", "rules_stageA.json", "rules_stageB.json", "ee_fractions.json", "stageA_counts.csv", "flux_scale_euclid.csv", "controls_allred.csv", "template_info.csv"]
with open(os.path.join(AT, "minor_tables.txt"), "w") as fo:
    fo.write("Minor tables of this entry, concatenated to stay under the file-count limit per pull request. Each table follows a line '### <original file name>'.\n")
    for m in MINOR:
        t = open(os.path.join(AT, m)).read(); fo.write("\n### %s\n" % m); fo.write(t if t.endswith("\n") else t + "\n"); os.remove(os.path.join(AT, m))
MINLAB = "Minor tables concatenated: " + "; ".join(l for f, l in TAB if f in MINOR) + "; " + "; ".join(l for _, d, l in EXTRA if d in MINOR)
TAB = [t for t in TAB if t[0] not in MINOR] + [("minor_tables.txt", MINLAB[:900])]; EXTRA = [e for e in EXTRA if e[1] not in MINOR]
LABC = {"run_all.sh": "Commands in order", "run_fields.sh": "Pixel passes, selection and vetting in the order run", "30_skydex_draft.py": "Cutouts, figure, plot series and this entry", "31_stage.py": "Copies the entry into a checkout and enforces the size limits",
        "05_preselect.py": "Catalogue stage A for the real, reversed and scrambled lists", "06_forced.py": "Forced strip photometry in the coadds by range request", "08_select.py": "Stage-B rules B1 to B5",
        "08a_pass1.py": "Pass-1 decision", "09_l2check.py": "Exposure-level checks: detector positions, data-quality flags, persistence", "13_photoz.py": "Template fits and grades", "photoz.py": "Photometric-redshift library",
        "15_completeness.py": "Injection completeness and depth", "11_expected.py": "Expected numbers from the luminosity functions", "17_novelty.py": "SIMBAD, NED and VizieR checks with controls",
        "18_concentration.py": "Size test against stars", "19_final_table.py": "Final tables", "21_controls.py": "Control summary", "10_sheets.py": "Cutouts in every filter", "sedlib.py": "Templates, filter curves, intergalactic absorption",
        "lflib.py": "Luminosity functions parsed from the fetched papers", "photlib.py": "Range-request reader and aperture photometry", "cellwcs.py": "Sky-cell geometry", "20_euclid_dr1.py": "Euclid DR1 deep catalogue check"}
for f in sorted(glob.glob("code/highz/*")):
    if os.path.isfile(f): shutil.copy(f, CO)
files = [dict(path=PC + f, label=l) for f, l in TAB] + [dict(path=PC + d, label=l) for _, d, l in EXTRA]
files += [dict(path=PC + os.path.basename(f), label="Fitted templates and chi-square against redshift for one candidate") for f in sorted(glob.glob(AT + "/sed_*.webp"))]
files += [dict(path=PC + f, label=LABC.get(f, "Library" if not f[:2].isdigit() else "Pipeline step")) for f in sorted(os.listdir(CO))]
for f in os.listdir(CO): shutil.move(os.path.join(CO, f), os.path.join(AT, f))          # one flat folder findings/code/<id>/
os.rmdir(CO)
# ------------------------------------------------------------------ numbers for the text
ctl = lambda f, l, c: int(CT[(CT.field == f) & CT.list.str.startswith(l)][c].sum()) if c in CT and len(CT[(CT.field == f) & CT.list.str.startswith(l)]) and CT[(CT.field == f) & CT.list.str.startswith(l)][c].notna().all() else None
KR = pd.read_csv("work/highz/known/known_recovery.csv", dtype={"prog": str}); KR = KR[np.isfinite(KR.sn_f158) & (KR.prog == "1049")]; kd = KR[KR.sn_f158 >= 5]
nov = pd.read_csv(D + "cand_novelty.csv"); cset = set(Cn.cid); nv = nov[nov.cid.isin(cset)]
sim_n = int(nv[nv.service == "SIMBAD"].n.sum()); viz_n = int(nv[nv.service.str.startswith("VizieR")].n.sum()); ned = nv[nv.service == "NED"]
ned_min = min(float(x.split("(")[1].split(" arcsec")[0]) for x in ned.objects.dropna() if "(" in x)
novlog = open(D + "cand_novelty_log.txt").read().strip().split("\n"); sk = open(D + "cand_skydex_tns.txt").read()
# Skydex index and TNS mirror: parsed from the log written by 23_skydex_tns.sh
skc = sk.split("skydex commit: ")[1].split()[0]; skt = sk.split("skydex commit: ")[1].split()[1]; skn = int(sk.split("findings: ")[1].split()[0])
skm, sks, tns_n = {}, [], 0; nm_of = dict(zip(Cn.cid, Cn.name))
for blk in sk.split("== ")[1:]:
    cid_ = blk.split("\n")[0].strip()
    if cid_ not in nm_of: continue
    Lb = blk.split("\n"); nmat = int([x for x in Lb if "query position" in x][0].split(": ")[1].split()[0])
    tns_n += int([x for x in Lb if "within 10 arcsec" in x][0].split(": ")[1].split()[0])
    if nmat:
        rows_ = [x.split() for x in Lb if x.startswith("query ") and "sep_arcsec" not in x]; assert len(rows_) == nmat
        skm[cid_] = "; ".join("one position of %s is %.1f arcsec from %s" % (r_[2], float(r_[1]), nm_of[cid_]) for r_ in rows_); sks += [float(r_[1]) for r_ in rows_]
assert "AT 2026amvp" in sk.split("== ")[0], "TNS control failed"
tl = [x for x in sk.split("\n") if x.startswith("# TNS mirror")][0]; tnsline = "%s objects of 2024 to 2026, latest discovery %s, tables written %s" % (tl.split(": ")[1].split()[0], tl.split("latest discovery ")[1][:10], tl.split("files written ")[1].strip())
FI = pd.read_csv("work/skydex_index/findings.csv"); tdn = int(FI[FI.id == "roman-pfac-t-dwarf-candidates"].batch_count.iloc[0])
PX = pd.read_csv("work/skydex_index/positions.csv"); PX = PX[PX.finding_id == "roman-pfac-t-dwarf-candidates"]
tdmin = min(float((3600 * np.hypot((PX.ra_deg - a_) * np.cos(np.radians(b_)), PX.dec_deg - b_)).min()) for a_, b_ in zip(Cn.ra, Cn.dec) if b_ > 0)
exp = lambda T, fam: float(T[T.lf.str.startswith(fam)].N_expected.iloc[0])
e84 = (exp(EX["1084"], "DPL"), exp(EX["1084"], "B21")); e62 = (exp(EX["1062"], "DPL"), exp(EX["1062"], "B21")); s84 = (exp(EXS["1084"], "DPL"), exp(EXS["1084"], "B21")); s62 = (exp(EXS["1062"], "DPL"), exp(EXS["1062"], "B21"))
dens = lambda ml, fam: float(ED[(ED.mag_limit == ml) & ED.lf.str.startswith(fam)].N_deg2_all.iloc[0])
dp = lambda p: ", ".join("%s %.2f" % (f.upper(), DP[p].depth5_ee_corrected_mag[f]) for f in FILT if f in DP[p].index)
c84 = pd.read_csv(D + "completeness_real_1084.csv"); c62 = pd.read_csv(D + "completeness_real_1062.csv")
cz = lambda c, z, m: float(c[(c.z == z) & (c.mag == m)].C.iloc[0])
star = pd.read_csv(D + "cand_concentration.csv"); cc = star[star.cid.isin(cset)]
nstar = {p: int(star[star.cid.str.startswith("STARS %s f158" % p)].cid.iloc[0].split("n = ")[1].rstrip(")")) for p in ("1084", "1062")}
lim = lambda f: [float(x[1:]) for x in C["mag_" + f].dropna() if str(x).startswith(">")]
assert len(lim("f087")) == 10, "every candidate must be undetected in F087"
l87 = "%.1f to %.1f" % (np.floor(min(lim("f087")) * 10) / 10, np.floor(max(lim("f087")) * 10) / 10); l62 = "%.1f to %.1f" % (np.floor(min(lim("f062")) * 10) / 10, np.floor(max(lim("f062")) * 10) / 10)
LS = pd.read_csv(D + "l2_summary.csv"); l84 = LS[LS.cid.isin(Cn[Cn.field.str.contains("1084")].cid)]; lper = LS[LS.persist_hits > 0]
FS = pd.read_csv(D + "flux_scale_euclid.csv"); fs = FS[(FS.sources == "compact") & (FS.n >= 50)].median_euclid_over_roman; fe = FS[(FS.sources == "extended") & (FS.n >= 50)].median_euclid_over_roman
bs = (min(DP[p].blank_sn_robust_sd.min() for p in DP), max(DP[p].blank_sn_robust_sd.max() for p in DP)); bf = (DP["1084"].blank_frac_sn_gt5[["f106", "f129", "f158", "f184"]].min(), DP["1084"].blank_frac_sn_gt5[["f106", "f129", "f158", "f184"]].max())
_c = "R1062_057m50x34y58_4172_2557"; _S = pd.read_parquet("work/highz/phot/all_1062_stack.parquet"); _S = _S[_S.cid == _c].set_index("filt"); _EE = json.load(open("work/highz/ee_fractions.json"))
r62 = (_S.loc["f062", "f4"] / _EE["f062"][2], _S.loc["f062", "e4"] / _EE["f062"][2]); r87 = (_S.loc["f087", "f4"] / _EE["f087"][2], _S.loc["f087", "e4"] / _EE["f087"][2])
_Q = pd.read_csv(D + "cand_euclid.csv"); _q = _Q[_Q.cid == _c].iloc[0]; q1v = 1000 * float(_q.vis_uJy); assert abs(float(_q.vis_sn) - 3.8) < 0.05 and r62[0] + r87[0] + 2 * np.hypot(r62[1], r87[1]) < q1v
T2 = Cn[Cn["class"].str.contains("tier 2")]; T1 = Cn[Cn["class"].str.contains("tier 1")]
rv84 = (ctl("1084", "reversed", "n_list"), ctl("1084", "reversed", "n_measured_pass1"), ctl("1084", "reversed", "n_B1_B5"), ctl("1084", "reversed", "n_all_red"))
rv62 = (ctl("1062", "reversed", "n_list"), ctl("1062", "reversed", "n_measured_pass1"), ctl("1062", "reversed", "n_B1_B5"), ctl("1062", "reversed", "n_all_red"))
rv84 = (rv84[0] // max(1, len(CT[(CT.field == "1084") & CT.list.str.startswith("reversed")])),) + rv84[1:]; rv62 = (rv62[0] // max(1, len(CT[(CT.field == "1062") & CT.list.str.startswith("reversed")])),) + rv62[1:]
RI = pd.read_csv(D + "controls_reversed_inspected.csv"); assert (RI.visual != "not inspected").all(), "inspect the reversed-control passes first"
ri = RI.visual.value_counts(); rcomp = RI[RI.visual.str.startswith("compact")]; b84 = Cn[Cn.field.str.contains("1084")].brk
CNOTE = ("Cutouts of these %d: %s. The compact ones are real sources seen in three filters and missing in one shallow F184 visit, with breaks of %.1f to %.1f mag (limits); the 6 PFAC candidates have breaks of %.1f to %.1f mag (limits) against the F087 limit. "
         "So the chain does let through spikes (removed by inspection in both lists) and sources that fall short of a shallow single-visit limit by that much; none of the control sources reaches the break of the weakest PFAC candidate." % (
         len(RI), ", ".join("%d %s" % (v, k) for k, v in ri.items()), rcomp.brk.min(), rcomp.brk.max(), b84.min(), b84.max()))
assert rcomp.brk.max() < b84.min()
tab = "| Name | RA, Dec (deg) | Field | z_phot (16 to 84%) | F087 | F106 | F129 | F158 | F184 | chi2 worse: z < 5 / dwarf | Size excess (sigma) | Detector positions / dates |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n"
for r in C.itertuples():
    tab += "| %s | %.5f, %+.5f | %s | %.2f (%.2f to %.2f) | %s | %s | %s | %s | %s | %.0f / %.0f (%s) | %.1f | %s / %s%s |\n" % (r.name, float(r.ra), float(r.dec), "PFAC" if "1084" in r.field else "EDFS", float(r.z_phot), float(r.z16), float(r.z84),
           r.mag_f087, r.mag_f106, r.mag_f129, r.mag_f158, r.mag_f184, float(r.dchi2_lowz), float(r.dchi2_dwarf), r.dwarf_best.split(" (")[0].replace("SpeX ", ""), float(r.excess_sigma), r.n_distinct_red_positions, r.n_dates_red, " (tier 2)" if "tier 2" in r._6 else "")
body = f"""
## Evidence
- **What was searched.** Two fields of the first public Roman commissioning release that have a filter blueward of 1 micron and at least three redward: the PFAC deep field (program 1084 with F106 visits of program 1088; F087, F106, F129, F158, F184; {area['1084']:.2f} deg2 with F087 and two or more redder filters) and Euclid Deep Field South (program 1062; F062 to F184; {area['1062']:.2f} deg2, counting overlapping sky cells once). Only sources with a catalogue magnitude of 25.5 or brighter in their best red filter were searched; the 5 sigma depths at blank positions (0.2 arcsec aperture, corrected to total for a point source, the visits used) are PFAC {dp('1084')} and EDFS {dp('1062')}.
- **Rules first.** The selection (which filters must be empty, the size of the break, the allowed colour of the red continuum, constancy between visits) was written to a dated file before any candidate was viewed, from colours computed with fetched filter curves and templates. Seven later amendments, each with its time and what had been seen, restrict the catalogue stage (they were needed to make the pixel photometry affordable at about 1 MB/s per connection); the pixel-stage thresholds were never changed. What was decided after candidates had been seen (keeping two one-visit sources as tier 2, the size test, the property used to compare the controls, three corrections of the completeness) is listed in a dated note at the end of the same file, which is attached.
- **Own photometry, not catalogue gaps.** Candidate positions from the per-visit catalogues were measured in the coadded pixels of every filter with fixed 0.2 and 0.4 arcsec apertures; errors are the scatter of empty apertures along the same image rows. A missing catalogue entry was never used as a flux limit. Of {rj('1084','catalogue stage A')} (PFAC) and {rj('1062','catalogue stage A')} (EDFS) catalogue-level dropouts, {rj('1084','rejected in pass 1')} and {rj('1062','rejected in pass 1')} have flux in the drop filter or a bluer one in the pixels, or too small a break ({rj('1062','Euclid Q1 VIS')} EDFS sources were removed before that by a Euclid VIS detection).
- **Cut flow.** {rj('1084','measured in every filter')} + {rj('1062','measured in every filter')} sources were measured in every filter; 10 + 10 pass all pixel rules. Cutouts of these 20 were inspected in every filter: 4 lie on diffraction spikes of bright stars, 1 is a galaxy beside a spike with faint F087 flux, 2 are diffuse blobs present in F106 and F184 only, 2 are point sources with T-dwarf colours, 1 is a faint red source, and 10 are compact sources absent blueward of the break. The full table of rejections by cause is attached.
- **Exposure-level checks.** For each surviving source a sample of the member exposures of its coadds was located on the detectors. The 6 PFAC candidates fall on {l84.n_distinct_red_positions.min()} to {l84.n_distinct_red_positions.max()} distinct detector positions on {l84.n_detectors_red.min()} to {l84.n_detectors_red.max()} detectors, on {l84.n_dates_red.min()} to {l84.n_dates_red.max()} dates between 2026-10-01 and 2026-12-01, so they are not detector defects or transients. The 2 diffuse blobs are persistence: the same detector pixels were saturated in the preceding exposures ({int(lper.persist_hits.min())} of {int(lper.persist_checked.min())} look-back exposures each); none of the 10 candidates has such a hit ({int(Cn.persist_checked.sum())} look-back exposures checked). Two EDFS candidates were observed in one Roman visit at one detector position (tier 2); both are in the Euclid Q1 and DR1 catalogues in Y, J and H, so they are neither Roman artefacts nor transients.
- **Resolved, not point-like.** The ratio of the 0.4 to 0.2 arcsec aperture fluxes was compared with {nstar['1084']} (PFAC) and {nstar['1062']} (EDFS) unsaturated stars measured with the same code. All 10 candidates are more extended than stars, by {cc.excess_sigma.min():.1f} to {cc.excess_sigma.max():.1f} sigma; the two T-dwarf-like sources found by the same selection are point-like ({OT.excess_sigma.dropna().min():.1f} and {OT[OT['class'].str.contains('dwarf')].excess_sigma.max():.1f} sigma). A resolved source is not a brown dwarf and is not dominated by a quasar.
- **Optical data.** Roman itself gives the deepest blue limits: F087 is empty at every position (2 sigma limits {l87} AB), and so is F062 in EDFS ({l62}). In EDFS the Euclid Q1 catalogue was used as a veto (VIS S/N < 3 within 0.3 arcsec). In the deeper Euclid DR1 deep-survey catalogue, three of the four EDFS candidates have an entry within 1 arcsec, each with VIS S/N between -0.1 and 0.2 in the smaller aperture and Y, J or H detected; the fourth (Roman J035605.1-485854) has no DR1 entry within 1 arcsec, and its Q1 entry has VIS S/N 3.8 in the larger (2 FWHM) aperture, which is {q1v:.0f} nJy; Roman's own 0.4 arcsec apertures at the position hold {r62[0]:.0f} ± {r62[1]:.0f} nJy in F062 and {r87[0]:.0f} ± {r87[1]:.0f} nJy in F087, so that flux is not within 0.4 arcsec of the source; neighbouring galaxies are visible in the Roman F062 and F087 cutouts (the veto used the Euclid PSF and 1 FWHM values, both below 3). The faint red source was dropped: Euclid DR1 detects it in VIS (S/N 9.0).
- **Controls.** (1) Filter order reversed, whole lists through the same chain: PFAC {rv84[1]} positions measured, {rv84[2]} pass the pixel rules, {rv84[3]} of them with every red-labelled filter detected (the property all 10 candidates share); EDFS {rv62[1]} measured, {rv62[2]} pass, {rv62[3]} with every red-labelled filter detected. {CNOTE} (2) Filter labels scrambled at random (random samples of 1200 and 500): {ctl('1084','scrambled','n_B1_B5')} and {ctl('1062','scrambled','n_B1_B5')} pass, {ctl('1084','scrambled','n_all_red')} and {ctl('1062','scrambled','n_all_red')} with every red-labelled filter detected; {ctl('1084','scrambled','n_all_red_at_real_candidate')} of the former are the real candidates themselves, re-found by permutations that leave F087 in place. (3) Blank apertures beside each source: robust S/N scatter {bs[0]:.2f} to {bs[1]:.2f}; in the deep PFAC red stacks {100 * bf[0]:.0f} to {100 * bf[1]:.0f}% of blank apertures exceed 5 sigma, so there the scatter above 1 is partly faint sources under the apertures and partly errors that are too small. (4) Known objects: the release has no field with both a blue filter and published z > 6.5 objects except COSMOS (program 1049, F062 and F158 only), which was therefore not searched; forced photometry there at {len(KR)} catalogued z > 5.9 positions detects {len(kd)} in F158 at S/N >= 5, of which {int((kd.sn_f062 < 2).sum())} are undetected in F062. No known z > 6.5 object lies in the two searched fields (NED and SIMBAD field queries), so the full chain could not be tested on a known object.
- **Expected number.** With luminosity functions parsed from the fetched papers (Bouwens et al. 2021 Schechter fits; Harikane et al. 2022 and Bowler et al. 2020 double power laws), z = 6.5 to 10 galaxies brighter than 25.5 number {dens(25.5,'DPL'):.0f} to {dens(25.5,'B21'):.0f} per deg2 ({dens(25.0,'DPL'):.0f} to {dens(25.0,'B21'):.0f} brighter than 25.0). Multiplied by the measured completeness (injections at blank positions through the pixel rules, times the fraction of ordinary catalogue sources that pass the catalogue-stage conditions; {cz(c84,7.5,25.0):.2f} in PFAC and {cz(c62,7.5,25.0):.2f} in EDFS at z = 7.5 and magnitude 25.0, near zero below z = 7.0) the expectation is {e84[0]:.1f} to {e84[1]:.1f} in PFAC, where 6 were found, and {e62[0]:.1f} to {e62[1]:.1f} in EDFS, where 4 were found. If the aperture magnitudes of resolved galaxies are 0.225 mag fainter than their totals (the median difference between the two apertures for the candidates), the expectations are {s84[0]:.1f} to {s84[1]:.1f} and {s62[0]:.1f} to {s62[1]:.1f}. The EDFS yield is below the calculation; the completeness was measured with point-source injections and ordinary catalogue sources, and may be too high for resolved galaxies.

## Measured
Magnitudes are AB in a 0.2 arcsec radius aperture divided by the point-source encircled energy (they underestimate the total flux of these resolved sources); limits are 2 sigma. For compact catalogue sources this scale gives Euclid/Roman flux ratios of {fs.min():.2f} to {fs.max():.2f} (Y, J, H against F106, F129, F158); for extended sources the Euclid total fluxes are {fe.min():.1f} to {fe.max():.1f} times larger. All fluxes, errors, S/N, visit counts and the F062 values for EDFS are in the attached table.

{tab}
## Inferred
- **Redshift.** Fits of the 12 EAZY "tweak_fsps_QSF_12_v3" templates with Inoue et al. (2014) intergalactic absorption, flat prior in redshift, no luminosity prior, 8% error floor: best redshifts {rng(Cn.z_phot)}; nine near z = 7 and one (Roman J035335.1-490931, F106 fainter than F129 by 1.5 mag) near z = 8. P(z >= 6.5) is {Cn.p_z_ge6p5.min():.3f} or higher for each under these assumptions.
- **Best low-redshift alternative.** The best z < 5 fit of each source is at z = {rng(Cn.z_lo)} (a Balmer break), worse in chi-square by {rng(Cn.dchi2_lowz, '%.0f')}.
- **Dwarf alternative.** The best of the SpeX M, L and T standards and ATMO 2020 models (types L7 to T4 here) is worse by {rng(Cn.dchi2_dwarf, '%.0f')}; the weakest cases are Roman J035550.0-484946 (7.9) and Roman J173608.4+731153 (8.6). Independently, all ten are resolved.
- **Quasar.** A quasar composite (Selsing et al. 2016) at z = {rng(Cn.z_qso)} fits about as well as the galaxy templates (chi-square {rng(Cn.chi2_qso, '%.1f')}); the photometry alone does not separate the two, the sizes favour galaxies.
- **Luminosity.** If at the photometric redshift, M_UV = {Cn.M_UV_r02.max():.1f} to {Cn.M_UV_r02.min():.1f} from the 0.2 arcsec F158 flux and {Cn.M_UV_r04.max():.1f} to {Cn.M_UV_r04.min():.1f} from the 0.4 arcsec flux (flat LCDM, H0 = 70, Omega_m = 0.3).

## Confidence
These are photometric high-redshift candidates with z_phot between {Cn.z_phot.min():.1f} and {Cn.z_phot.max():.1f}; none has a spectrum. That each source is real, static, resolved and empty blueward of the break is measured. The redshift rests on one break and a flat continuum in four red filters; the surviving alternative for each is a z = {rng(Cn.z_lo)} galaxy with a strong Balmer break, disfavoured by the chi-square differences above but not excluded without a spectrum or deeper optical data. The PFAC field has no optical filter other than one F087 visit. Tier 2 ({', '.join(T2.name)}) rests on one Roman visit plus the Euclid detections. The grades are a rule written beforehand; the probabilities assume the template set and a flat prior and are not calibrated.

## Left out
- Not searched: program 1020 (catalogue stage only), program 1089, COSMOS (no filter between F062 and F158), the F106 and F129 dropout classes in PFAC (z > 8), and everything fainter than catalogue magnitude 25.5. The F106 and F129 classes were searched in EDFS and gave no candidate.
- Sources that pass the break rules but fail the red-colour or constancy rule ({rj('1084','fail B4')} in PFAC, {rj('1062','fail B4')} in EDFS) were not inspected; those that a dwarf template fits best are in the attached dwarf table. The two T-dwarf-like point sources (Roman J035610.5-490531, Roman J035426.2-490144) are in the ultracool-dwarf search of the same project and are not claimed here.
- At most the 6 longest visits per filter were used in the photometry; the exposure-level check sampled up to 8 member exposures of up to 3 coadds per filter.

## Open questions
- A spectrum (the Skydex entry roman-pfac-t-dwarf-candidates reports Roman grism and prism data in the PFAC field; they were not examined here) or deep optical imaging of the PFAC field would decide between z = 7 and the Balmer-break alternative.
- Why EDFS yields fewer candidates than the calculation: the completeness for resolved galaxies should be measured with extended injections.
- The EDFS candidate without a Euclid DR1 deep entry within 1 arcsec should be checked in the Euclid images.

## Reproduce
Code and tables are attached; `run_all.sh` lists the commands in order and `run_fields.sh` the pixel passes as run. Inputs: Roman L3 per-visit coadds, L4 catalogues and L2 exposures of programs 1084, 1088, 1062 and 1049 (public bucket stpubdata/roman/public); Euclid Q1 and DR1 MER catalogues (IRSA); filter curves (SVO Filter Profile Service); EAZY templates; SpeX Prism Library standards; ATMO 2020 and BT-Settl models; luminosity functions from the arXiv HTML of the cited papers.

## Corrections
None.
"""
# ------------------------------------------------------------------ front matter
kc = [f"SIMBAD (Harvard mirror), {novlog[0].split('UTC ')[1][:16]} UTC: cone of 30 arcsec around each of the 10; control at ULAS J1120+0641 returned the quasar; {sim_n} objects",
      f"NED (TAP), same time: cone of 30 arcsec; control returned {int(novlog[1].split('): ')[1].split()[0])} objects; the nearest NED object to any candidate is a WISE source {ned_min:.1f} arcsec away; none within 5 arcsec",
      f"VizieR (Harvard mirror), same time: cone of 2 arcsec in Milliquas v8, unWISE, CatWISE2020, AllWISE, Pan-STARRS1, DES DR2, VHS DR5 and Gaia DR3; control returned {int(novlog[2].split('): ')[1].split()[0])} rows; {viz_n} rows for the 10",
      "NED and SIMBAD field queries for z > 5.9 objects (2026-12-12, controls returned ULAS J1120+0641): none in the PFAC field or in EDFS",
      "Euclid Q1 MER catalogue (IRSA), all of EDFS, and Euclid DR1 deep-survey catalogue (IRSA, 2026-12-12, control row returned): described under Evidence; the Euclid entries carry no redshift",
      f"Skydex position index (commit {skc[:7]}, {skn} findings, built {skt[:16].replace('T', ' ')} UTC), cone of 30 arcsec: no entry within 30 arcsec of {n - len(skm)} candidates; {'; '.join(skm.values())} (different objects, {min(sks):.0f} arcsec or more away). By topic (index searched for dropout, redshift, Lyman, PFAC, EDFS): roman-pfac-t-dwarf-candidates ({tdn} T-dwarf candidates in the same PFAC field; none within {tdmin:.0f} arcsec of a candidate), roman-1061-abell3128-dropouts (another field) and roman-euclid-edfs-faint-proper-motion-candidates (EDFS; none within 30 arcsec) are the related entries",
      f"Transient Name Server, checked through the Fink mirror ({tnsline}; control cone returned AT 2026amvp at 0.03 arcsec): {tns_n} objects within 10 arcsec of the 10 candidates",
      "NOT CHECKED: published high-redshift candidate lists that are not indexed by SIMBAD or NED (including any based on Euclid DR1); VizieR at CDS and SIMBAD at CDS returned 'Page unavailable' (Harvard mirrors used; an all-catalogue VizieR cone returned nothing within its time limit, so the fixed list above was queried); the Transient Name Server itself (refuses scripted requests)"]
fm = dict(id=ID, name="10 photometric z = 7 to 8 galaxy candidates in two Roman commissioning fields", batch_count=n,
          short_description="Ten resolved F087 dropouts with photometric redshifts 6.9 to 8.1 in Roman's PFAC and EDFS fields; no spectra yet",
          claim=("In %.2f deg2 of the Roman PFAC deep field and %.2f deg2 of Euclid Deep Field South, a dropout selection written down before any candidate was viewed, forced photometry in the coadded pixels and exposure-level checks leave "
                 "10 sources (F158 %s AB in a 0.2 arcsec aperture) that are undetected in F087 (and F062 where observed), detected in F106 to F184, resolved, and fitted by galaxy templates at z = %.1f to %.1f, with chi-square better by %.0f to %.0f than any z < 5 fit "
                 "and by %.0f to %.0f than any dwarf template. They are photometric high-redshift candidates: none has a spectrum, and a Balmer-break galaxy at z = %s is the surviving alternative.") % (
                 area["1084"], area["1062"], rng(Cn.mag_f158.astype(float)), Cn.z_phot.min(), Cn.z_phot.max(), Cn.dchi2_lowz.min(), Cn.dchi2_lowz.max(), Cn.dchi2_dwarf.min(), Cn.dchi2_dwarf.max(), rng(Cn.z_lo)),
          claim_type="new discovery", status="candidate", kind="high-redshift-galaxy-candidates", moving=False, discoverer="@pmcao, Anna Cao, Alex Cao", discovered_date="2026-12-12", viewer="data-plot",
          images=dict(cutouts=cuts, cutout_label="%s (z_phot %.2f) · one panel per filter, 4.5 arcsec across, north up, east left · the source is at the centre and absent in F087" % (L["name"], L.z_phot), fov_arcsec=4.5,
                      scale_label="4.5 arcsec across", figure=AS + "all_candidates.webp",
                      figure_caption="All 10 candidates in every Roman filter (4.5 arcsec, north up, east left; inverse-variance mean of up to 6 visits; each panel scaled from -2 to +8 sigma). PFAC has no F062 data."),
          coords=dict(ra_deg=round(float(L.ra), 6), dec_deg=round(float(L.dec), 6), epoch_mjd=round(mjd_lead, 1)),
          identifiers=list(Cn.name) + ["Roman programs 1084 and 1088 (PFAC deep field) and 1062 (Euclid Deep Field South)"],
          summary_rows=[dict(label="fields", value="PFAC %.2f deg2, EDFS %.2f deg2" % (area["1084"], area["1062"]), dim="area with the drop filter and two or more redder filters; catalogue magnitude 25.5 or brighter"),
                        dict(label="candidates", value="6 in PFAC, 4 in EDFS", dim="%d on several detector positions and dates; %d on one Roman visit, confirmed in Euclid Y, J, H" % (len(T1), len(T2))),
                        dict(label="photometric redshift", value="%.1f to %.1f" % (Cn.z_phot.min(), Cn.z_phot.max()), dim="nine near 7, one near 8; flat prior, no spectrum"),
                        dict(label="best z < 5 fit", value="worse by %.0f to %.0f in chi-square" % (Cn.dchi2_lowz.min(), Cn.dchi2_lowz.max()), dim="Balmer break at z = %s" % rng(Cn.z_lo)),
                        dict(label="best dwarf fit", value="worse by %.0f to %.0f" % (Cn.dchi2_dwarf.min(), Cn.dchi2_dwarf.max()), dim="and all ten are resolved (%.1f to %.1f sigma against stars)" % (cc.excess_sigma.min(), cc.excess_sigma.max())),
                        dict(label="blue limits (2 sigma)", value="F087 fainter than %s" % l87, dim="F062 fainter than %s in EDFS; Euclid VIS empty for the three with a DR1 deep entry" % l62),
                        dict(label="expected from luminosity functions", value="PFAC %.1f to %.1f, EDFS %.1f to %.1f" % (e84[0], e84[1], e62[0], e62[1]), dim="with the measured completeness; found 6 and 4")],
          viewer_data=dict(export_pill="10 dropout candidates · Roman F087 to F184", plot=plot),
          reproduce=dict(command="sh %srun_all.sh" % PC, files=files, repo=None,
                         data_inputs="Roman WFI L3 coadds, L4 catalogues and L2 exposures of programs 1084, 1088, 1062 and 1049 (STScI public bucket, stpubdata/roman/public); Euclid Q1 and DR1 MER catalogues (IRSA); SVO filter curves; EAZY, SpeX, ATMO 2020, BT-Settl and Selsing et al. templates; NED; SIMBAD; VizieR"),
          credit=dict(observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1084 'CAR-917: PFAC Deep Field' (PI Thomas Barclay), 1088 'CAR-919: Dithered Grism Opportunity CAR' (PI James Rhoads) and 1062 'CAR-915: Early Demonstration of HLTDS observation strategy and performance' (PI Rebekah Hounsell), data processed and served by the Roman Science Operations Center at STScI (MAST); ESA Euclid Q1 and DR1 catalogues, via IRSA",
                      measured_by="@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products", found_by="@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)"),
          data=dict(survey="Roman Space Telescope WFI commissioning data, programs 1084, 1088 and 1062", release="First public Roman commissioning release; bucket listing of 2026-12-11",
                    usage_rules="Public, non-proprietary data. Cutouts are derived from the public Roman L3 coadds."),
          known_check=dict(date="2026-12-12", sources=kc, result="None of the 10 is in SIMBAD, NED or the listed VizieR catalogues, and none is in Skydex. Published candidate lists not indexed by those services were not searched."),
          reported_to="not yet")
assert len(fm["short_description"]) <= 120, len(fm["short_description"])
open(os.path.join(O, ID + ".md"), "w").write("---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=200) + "---\n" + body)
nfile = sum(len(f) for _, _, f in os.walk(O)); size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(O) for f in fs)
print("draft written:", O, "| files", nfile, "| %.2f MB" % (size / 1e6), "| largest:", sorted(((os.path.getsize(os.path.join(d, f)), f) for d, _, fs in os.walk(O) for f in fs), reverse=True)[:4])
