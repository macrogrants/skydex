"""Assemble the draft batch entry for the changing sources of the PFAC field that pass the tests of TESTS_2026-12-12.txt
(skydex/p1084-batch/): bundles the tables into skydex/p1084-batch/code/, makes the cutouts (p1084b_assets.py) and the class-fit sheet,
writes plot_series.json, body.md (from the measured tables and the fixed notes below) and the entry.
usage (from the project root): python code/transients2/p1084b_entry.py"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json, glob, shutil, subprocess, yaml, numpy as np, pandas as pd
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p1084b_lib as B
ID = "roman-pfac-changing-sources-2026"; D = "skydex/p1084-batch/"; CODE = D + "code/"; AS = D + "assets/"; W = B.OUT
for d in (CODE, AS): shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
V = pd.read_csv(W + "verdicts.csv").set_index("id"); T = pd.read_csv(W + "tests.csv").set_index("id"); C = B.cands(); RING = pd.read_csv(W + "ring.csv")
NOTES0 = json.load(open(D + "notes.json")) if os.path.exists(D + "notes.json") else {}; WH = NOTES0.get("_withheld", [])     # passing objects withheld on review
PASS = [c for c in B.IDS if V.verdict[c].startswith("passes") and c not in WH]; FAIL = [c for c in B.IDS if c not in PASS]
CH = json.load(open(W + "checks.json")); HZ = json.load(open(W + "hostz.json")); NOTES = json.load(open(D + "notes.json")) if os.path.exists(D + "notes.json") else {}
def rname(ra, dec):
    h = ra / 15.0; hh = int(h); mm = int((h - hh) * 60); ss = ((h - hh) * 60 - mm) * 60; ss = round(ss, 2)
    if ss >= 60: ss -= 60; mm += 1
    a = abs(dec); dd = int(a); dm = int((a - dd) * 60); ds = round(((a - dd) * 60 - dm) * 60, 1)
    if ds >= 60: ds -= 60; dm += 1
    return "Roman J%02d%02d%05.2f%s%02d%02d%04.1f" % (hh, mm, ss, "+" if dec >= 0 else "-", dd, dm, ds)
def ab(f): return 31.4 - 2.5 * np.log10(f)
def md(d): return str(d)[5:]
S = {}
for cid in B.IDS:
    ra, dec = float(C.ra[cid]), float(C.dec[cid]); bd = pd.read_csv(W + cid + "/by_date.csv"); ref = pd.read_csv(W + cid + "/reference.csv").set_index("filt"); me = json.load(open(W + cid + "/roman_self.json"))
    nb = pd.read_csv(W + cid + "/roman_neighbours.csv"); s = dict(id=cid, short=cid.replace("P1084_", ""), name=rname(ra, dec), ra=ra, dec=dec, sense=B.CFG[cid][0], bd=bd, ref=ref, me=me, nb=nb)
    for f in ("f158", "f184"):
        g = bd[(bd.filt == f) & bd.is_chg]
        if len(g) and f in ref.index:
            k = g.loc[g.d_sig.idxmax()]; s[f] = dict(ref=ref.ref_nJy[f], ref_err=ref.ref_err[f], date=md(k.epoch), flux=k.flux_nJy, err=k.err_fl, d=k.d_nJy, d_err=k.d_err, sig=k.d_sig, ab=ab(k.flux_nJy), ab_err=1.0857 * k.err_fl / k.flux_nJy)
    s["other"] = []
    for f in ("f087", "f106", "f129", "f146"):
        g = bd[bd.filt == f]
        if len(g): s["other"].append("%s %s" % (f.upper(), ", ".join("%s: %.0f ± %.0f" % (md(a), b, c) for a, b, c in zip(g.epoch, g.flux_nJy, g.err_fl))))
    s["lc158"] = ", ".join("%s: %.0f ± %.0f" % (md(a), b, c) for a, b, c in zip(bd[bd.filt == "f158"].epoch, bd[bd.filt == "f158"].flux_nJy, bd[bd.filt == "f158"].err_fl))
    s["lc184"] = ", ".join("%s: %.0f ± %.0f" % (md(a), b, c) for a, b, c in zip(bd[bd.filt == "f184"].epoch, bd[bd.filt == "f184"].flux_nJy, bd[bd.filt == "f184"].err_fl))
    r = me["reference"]; st = me["point_source_comparison"]
    if r.get("n_rows", 0) == 0: s["prior"] = "no catalogue source at the position on the reference dates"
    else:
        ext = r["extended_fraction"] >= 0.5; s["prior_ext"] = ext
        s["prior"] = ("an extended source (semi-major axis %.2f arcsec, half-light radius %.2f arcsec, Kron AB %.2f in F158)" % (r["semimajor"], r["r50"], r.get("kron_f158", np.nan)) if ext else
                      "a point-like source (semi-major axis %.2f arcsec against %.2f for stars in the same exposures; AB %.2f in F158)" % (r["semimajor"], st["semimajor"] or np.nan, r.get("psf_f158", np.nan)))
    n3 = nb[(nb.sep < 3.0) & (nb.n >= 4)].drop_duplicates(subset=["kron_f158"]).head(2) if len(nb) else nb
    s["near"] = "; ".join("%s source %.2f arcsec away at position angle %.0f deg (Kron AB %.2f in F158, semi-major axis %.2f arcsec)" % ("extended" if q.ext >= 0.5 else "compact", q.sep, q.pa_deg, q.kron_f158, q.semimajor) for q in n3.itertuples()) or "no catalogue source within 3 arcsec"
    fr = W + "fits/%s_row.json" % cid; s["fit"] = json.load(open(fr)) if os.path.exists(fr) else {}
    S[cid] = s
def cls_text(s, short=False):
    f = s["fit"]
    if not f or "Ia_free" not in f: return f.get("label", "not fitted") if f else "not fitted"
    out = []
    for c in ("Ia", "II", "IIn", "SE", "SLSN"):
        v = f.get(c + "_free", "not tested")
        if v == "not tested": out.append("%s not tested" % c); continue
        out.append("%s %s (%s%s)" % (c, v, f.get(c + "_free_chi2_dof", ""), "" if f.get(c + "_free_dchi2", 0) == 0 else ", +%.1f" % f.get(c + "_free_dchi2", 0)))
    if short:
        al = [c for c in ("Ia", "II", "IIn", "SE", "SLSN") if f.get(c + "_free") == "allowed"]; ex = [c for c in ("Ia", "II", "IIn", "SE", "SLSN") if f.get(c + "_free") == "excluded"]
        return ("allowed: %s" % ", ".join(al) if al else "none allowed") + ("; excluded: %s" % ", ".join(ex) if ex else "")
    return "; ".join(out)
def where(cid):
    r4 = str(T.R4[cid]); return "nothing there before" if r4.startswith("not applicable") else r4.replace("nuclear (", "at the centre of the earlier source (").replace("+-", "±")
def vshort(cid): v = V.verdict[cid]; return ("transient candidate" if "transient" in v else "variable-source candidate") + (" (roll test through %s)" % ("AM1" if "AM1" in V.R2[cid] else "AM2") if "amendment" in v else "")

# ---------------- tables bundled for the entry
def cat(name, files, key="id"):
    L = []
    for cid, f in files:
        if os.path.exists(f) and os.path.getsize(f) > 1:     # empty tables (no neighbour, no bright star) are skipped
            t = pd.read_csv(f); t.insert(0, key, cid); L.append(t)
    if L: pd.concat(L, ignore_index=True).to_csv(CODE + name, index=False)
cat("photometry_by_date.csv", [(c, W + c + "/by_date.csv") for c in B.IDS]); cat("reference_levels.csv", [(c, W + c + "/reference.csv") for c in B.IDS])
cat("detector_positions.csv", [(c, W + c + "/positions.csv") for c in B.IDS]); cat("spike_predictions.csv", [(c, W + c + "/spikes.csv") for c in B.IDS])
cat("roman_neighbours.csv", [(c, W + c + "/roman_neighbours.csv") for c in B.IDS])
cat("class_verdicts.csv", [(c, W + "fits/%s_classes.csv" % c) for c in B.IDS])
json.dump({c: json.load(open(W + c + "/roman_self.json")) for c in B.IDS}, open(CODE + "roman_source_at_position.json", "w"), indent=1)
json.dump({c: json.load(open(W + c + "/diff_centroid.json")) for c in B.IDS}, open(CODE + "difference_centroids.json", "w"), indent=1)
json.dump({c: S[c]["fit"] for c in B.IDS}, open(CODE + "class_rows.json", "w"), indent=1, default=float)
F = pd.concat([B.forced(c) for c in B.IDS]); F[["id", "name", "epoch", "mjd", "filt", "det", "x", "y", "roll", "exptime", "F_ap02", "E_ap02", "F_ap04", "E_ap04", "nbad_ap02", "cdx", "cdy"]].round(4).to_csv(CODE + "forced_exposures.csv", index=False)
for a, b in (("tests.csv", "tests.csv"), ("verdicts.csv", "verdicts.csv"), ("ring.csv", "ring_summary.csv"), ("persistence.csv", "persistence.csv"), ("spikes.csv", "spikes_measured.csv"), ("spike_reach.csv", "spike_reach.csv"),
             ("TESTS_2026-12-12.txt", "TESTS_2026-12-12.txt"), ("checks.json", "checks.json"), ("hostz.txt", "redshift_catalogues.txt"),
             ("spec_coverage_summary.csv", "spec_coverage_summary.csv"), ("objects.csv", "objects.csv"), ("cands.csv", "positions.csv"), ("archives/summary.csv", "archive_summary.csv")):
    if os.path.exists(W + a): shutil.copy(W + a, CODE + b)
shutil.copy("work/transients2/cls/RULES_classification.txt", CODE); shutil.copy("work/transients2/summary/vet_p1084_multiepoch.csv", CODE)
shutil.copy("work/transients2/pfac1084/xmatch_v_p1084.json", CODE + "xmatch_first_pass.json"); shutil.copy(D + "run_p1084_batch.sh", CODE)
for f in ("p1084b_lib", "p1084b_table", "p1084b_spikes", "p1084b_spikereach", "p1084b_tests", "p1084b_ring", "p1084b_persist", "p1084b_host", "p1084b_hostz", "p1084b_checks", "p1084b_assets", "p1084b_classprep",
          "p1084b_verdict", "p1084b_entry", "calio", "cls_cover", "cls_lightcurve", "cls_measure", "cls_classify", "cls_fit", "19_multiepoch_verdict", "spec_coverage"):
    if os.path.exists("code/transients2/%s.py" % f): shutil.copy("code/transients2/%s.py" % f, CODE)
for f in ("code/s3util.py", "code/skydex/tns_mirror.py", "code/skydex/match.py"): shutil.copy(f, CODE)

# ---------------- cutouts, class-fit sheet, plot
subprocess.run([".venv/bin/python", "code/transients2/p1084b_assets.py", AS] + ["%s:f158" % c for c in PASS], check=True, capture_output=True)
info = json.load(open(AS + "cutouts_info.json")); os.remove(AS + "cutouts_info.json")
for c in PASS:                                   # staged per object: change-date image and difference; the reference image only for the lead object
    if c != NOTES.get("_lead", PASS[0]) and os.path.exists(AS + "%s_f158_ref.webp" % S[c]["short"]): os.remove(AS + "%s_f158_ref.webp" % S[c]["short"])
p = W + "fits/%s_fit.png" % NOTES.get("_lead", PASS[0])
if os.path.exists(p):
    im = Image.open(p).convert("RGB"); im.thumbnail((1200, 1200))
    for q in (70, 55, 40):
        im.save(CODE + "class_fit_lead.webp", "WEBP", quality=q, method=6)
        if os.path.getsize(CODE + "class_fit_lead.webp") < 140000: break
PAL = ["#2563eb", "#dc2626", "#0d9488", "#a16207", "#7c3aed", "#65a30d", "#db2777", "#0891b2", "#ea580c", "#475569", "#16a34a", "#9333ea", "#b45309"]; series = []
for i, c in enumerate(PASS):
    g = S[c]["bd"]; g = g[g.filt == "f158"]
    series.append(dict(label="%s (%s)" % (S[c]["short"], "F158 minus its level on the reference dates"), color=PAL[i % len(PAL)], style="line+points", points=[[round(float(m - 61314.0), 3), round(float(d), 1), round(float(e), 1)] for m, d, e in zip(g.mjd, g.d_nJy, g.err_fl)]))
json.dump(series, open(D + "plot_series.json", "w"), indent=1); shutil.copy(D + "plot_series.json", CODE)
allp = [p[1] for s_ in series for p in s_["points"]]

# ---------------- body
L = []; A = L.append
tr = [c for c in PASS if "transient" in V.verdict[c]]; va = [c for c in PASS if "variable" in V.verdict[c]]
A("## Evidence")
A("- **What was done.** The PFAC deep field (Roman programs 1084, 1088, 1033 and 1028; RA 262.4 to 265.6, Dec +72.8 to +73.4) was imaged on 10 dates in F158 and 8 in F184 between 2026-10-01 and 2026-12-07, with F129 on 4 to 6 dates, F106 on 3, F087 on 2 and F146 on 1 or 2. A catalogue search of the per-exposure source lists (cuts frozen before unblinding; the same search that gave our entries `roman-j174023p730300-transient` and `roman-j173931p725738-transient`) left 65 strongest-tier positions; forced 0.2 arcsec aperture photometry on the calibrated images in F158 and F184 showed that thirteen of them change coherently in both filters. This entry is the vetting of those thirteen: %d are claimed (%d as transient candidates, %d as variable-source candidates); %d fail the tests below and %d that passes them was withheld on review." % (len(PASS), len(tr), len(va), len(FAIL) - len(WH), len(WH)))
A("- **Photometry.** Forced apertures at fixed sky positions on every exposure used: two per date in F158 and F184, up to six per date in the other filters. Errors come from blank-sky apertures in the same cutouts; every significance quoted here adds 2 per cent of the flux in quadrature. \"Reference\" and \"change\" dates are fixed per object in `p1084b_lib.py`; for a fading source the reference is its faint state on the last dates.")
A("- **Tests fixed beforehand.** `TESTS_2026-12-12.txt` was written before the F087, F106, F129 and F146 photometry existed and before any test was run: R1, at least two detector positions that agree on the dates carrying the change; R2, the change must not be tied to the telescope roll angle (four roll angles were used: 266, 237, 210 and 179 degrees); R3, no persistence from a bright star at the same pixels; R4, where the varying light sits relative to the earlier source; R5, no contradiction in the other filters.")
A("- **Amendments, with what had been seen.** All are dated in `TESTS_2026-12-12.txt`; the result of R2 as written is kept in `tests.csv`. R2 as written asks for a change between two dates at the same roll angle in two filters. F184 was not observed on 2026-11-07 or 2026-12-06/07, and the December dates each have their own roll angle, so a source that changed in December could not meet it whatever its nature. AM1 (03:54 UT, POST HOC, after the first R2 results): one filter changes by 4 sigma or more inside a roll block, the changed level is seen at two or more roll angles, and the other filter is above its reference. AM2 (03:56 UT, after the R2 results but before any ring test or other-filter photometry existed): the changed level is seen at two or more roll angles, no predicted diffraction spike reaches the position on a change date, and a ring test passes. AM3 (04:31 UT, before the persistence test was run on any object) replaced R3 after our transient analysis of this field found that latent images of saturated stars repeat on one sky position at two pixel positions within a dithered visit. AM4 (05:36 UT, post hoc) was withdrawn a minute later because it rested on a misreading of dates; it changed no verdict. Objects that pass only through AM1 or AM2 are marked in the table.")
A("- **Data left out, decided on first sight of the light curves and before any test was run on them.** The F129 exposures of 2026-11-05 (program 1028) have no star calibration and read 0.66 to 0.72 of the next day for every object, including objects that are constant in all other filters: left out everywhere. F146 (programs 1028 and 1033) has no star check of its zero point: kept in the tables, not used in R5 or in the class fits.")
A("- **Diffraction spikes.** Twelve spike directions were measured on a Gaia G 8.2 star in F158 images at three roll angles and on three detectors; they are fixed in the telescope frame to 0.5 degrees (`spikes_measured.csv`). For every Gaia star brighter than G 14 within 120 arcsec of a position the spike directions were predicted for each date (`spike_predictions.csv`). The reach of the spikes was measured on the same star: 280 to 400 nJy per 0.2 arcsec aperture at 72 arcsec and 90 to 180 nJy at 105 arcsec (`spike_reach.csv`); scaled by Gaia flux, every spike that passes near one of these positions adds at most a few nJy on axis, except the G 9.7 star near P1084_F21 (about 100 nJy on axis, but its spikes pass 4.4 arcsec from the source at closest). The reach used inside `p1084b_tests.py` is an assumed formula; with the measured reach no date changes its flag.")
A("- **Ring test.** The same forced measurement at 12 points on a circle of 1.5 arcsec around each position: a spike or a scattered-light gradient would change the ring points as well (`ring_summary.csv`).")
A("- **Known-object checks.** See the list under Known check; each query path was first run on a known object.")
A("")
A("## Measured")
A("Fluxes in nJy in a 0.2 arcsec aperture corrected to total; AB = 31.4 - 2.5 log10(flux). \"Before\" is the weighted mean of the reference dates; for the fading sources it is the faint state at the end.")
A("")
A("| Object | Verdict | F158 reference level | Largest F158 difference (date) | Largest F184 difference (date) | Varying light | Earlier source |")
A("|---|---|---|---|---|---|---|")
for c in PASS:
    s = S[c]; a = s.get("f158"); b = s.get("f184")
    A("| %s (%s) | %s | %s | %s | %s | %s | %s |" % (s["name"], s["short"], vshort(c), "%.0f ± %.0f" % (a["ref"], a["ref_err"]) if a else "-", "%+.0f ± %.0f, %.1f sigma (%s)" % (a["d"], a["d_err"], a["sig"], a["date"]) if a else "-",
                                                 "%+.0f ± %.0f, %.1f sigma (%s)" % (b["d"], b["d_err"], b["sig"], b["date"]) if b else "-", where(c), "none" if "no catalogue" in s["prior"] else ("extended" if s.get("prior_ext") else "point-like")))
A("")
for c in PASS:
    s = S[c]; t = T.loc[c]
    A("- **%s (%s; RA %.6f, Dec +%.6f).** %s F158 by date: %s. F184: %s.%s Detectors on the change dates: WFI %s; changed level seen on %d dates at %d roll angles (all filters). Roll test: %s. Persistence: %s. Ring test in F158: %s. On the reference dates the position holds %s; nearby: %s.%s" % (
        s["name"], s["short"], s["ra"], s["dec"], NOTES.get(c, {}).get("lead", ""), s["lc158"], s["lc184"], (" Other filters: " + "; ".join(s["other"]) + ".") if s["other"] else "", str(t.R1_detectors).replace(",", ", "), int(t.changed_level_dates_all_filters), int(t.changed_level_roll_angles_all_filters),
        V.R2[c], V.R3[c], V.ring_f158[c], s["prior"], s["near"], (" " + NOTES[c]["extra"]) if NOTES.get(c, {}).get("extra") else ""))
A("")
A("## Inferred")
A("- **Class fits.** Supernova templates of five classes (Type Ia, II, IIn, stripped-envelope, and a hot-blackbody stand-in for superluminous events) were fitted under rules fixed on 2026-12-11 for our earlier entries (`RULES_classification.txt`; excluded means chi-square worse than the best class by 11.8 or more and a poor fit of its own). No host redshift was found for any object, so the redshift is free (0.1 to 2.5). For every object that already had light at the position on its first date the fit uses one free constant per filter, so only changes of flux are fitted; where the source was already changing on the first date the level before the event is unknown, and a fit can then only say whether the observed piece of light curve is compatible with a class.")
A("")
A("| Object | Flux mode | Label under the rules | Classes (chi-square/dof, difference from the best) |")
A("|---|---|---|---|")
O = pd.read_csv(W + "objects.csv").set_index("id")
for c in PASS: A("| %s | %s | %s | %s |" % (S[c]["short"], O.flux[c], S[c]["fit"].get("label", "not fitted"), cls_text(S[c])))
A("")
for l in NOTES.get("_inferred", []): A("- " + l)
A("")
A("## Confidence")
for l in NOTES.get("_confidence", []): A(l)
A("")
A("## Left out")
for c in FAIL: A("- **%s (%s; RA %.6f, Dec +%.6f): %s.** R1: %s. R2: %s. %s" % (S[c]["name"], S[c]["short"], S[c]["ra"], S[c]["dec"], ("withheld on review although it " + V.verdict[c]) if c in WH else V.verdict[c], V.R1[c], V.R2[c], NOTES.get(c, {}).get("fail", "")))
for l in NOTES.get("_leftout", []): A("- " + l)
A("")
A("## Relation to other entries")
for l in NOTES.get("_relation", []): A("- " + l)
A("")
A("## Open questions")
for l in NOTES.get("_open", []): A("- " + l)
A("")
A("## Reproduce")
A("Scripts and tables in `findings/code/%s/`; the command sequence is `run_p1084_batch.sh` (run step by step, not re-executed end to end). Inputs: Roman WFI L2 calibrated images and L4 per-exposure catalogues of programs 1084, 1088, 1033 and 1028 in the STScI public bucket; Gaia DR3; the catalogue and broker services named under Known check." % ID)
open(D + "body.md", "w").write("\n".join(L) + "\n")

# ---------------- front matter
lead = NOTES.get("_lead", PASS[0]); ls = S[lead]; M = NOTES.get("_meta", {})
cut = [("%s_f158_ref" % ls["short"], "%s · F158 · mean of %d exposures on the reference dates (N up, E left)" % (ls["short"], info["%s_f158" % ls["short"]]["n_ref"])),
       ("%s_f158_chg" % ls["short"], "%s · F158 · mean of %d exposures on the change dates" % (ls["short"], info["%s_f158" % ls["short"]]["n_chg"])),
       ("%s_f158_diff" % ls["short"], "%s · F158 · change minus reference" % ls["short"])]
for c in PASS:
    if c != lead and "%s_f158" % S[c]["short"] in info: cut.append(("%s_f158_diff" % S[c]["short"], "%s · F158 · change minus reference (%d and %d exposures)" % (S[c]["short"], info["%s_f158" % S[c]["short"]]["n_chg"], info["%s_f158" % S[c]["short"]]["n_ref"])))
front = dict(id=ID, name=M.get("name", "Changing sources in the Roman PFAC deep field, October to December 2026"), batch_count=len(PASS), short_description=M.get("short", ""), claim=M.get("claim", ""),
             claim_type="new discovery", status="candidate", kind="transient-and-variable-source-candidates", moving=False, discoverer="@pmcao, Anna Cao, Alex Cao", discovered_date="2026-12-12", viewer="data-plot",
             images=dict(cutouts=[dict(src="findings/assets/%s/%s.webp" % (ID, f), label=l) for f, l in cut], cutout_label="Roman WFI F158 · one linear stretch per object (the difference uses the same scale, centred on zero) · do-not-use, dead and hot pixels left out · each position is at the centre; the change-date image of every object is in the assets folder (<id>_f158_chg.webp)",
                         fov_arcsec=6.7, scale_label='1" (9 Roman pixels)'),
             coords=dict(ra_deg=ls["ra"], dec_deg=ls["dec"], epoch_mjd=float(M.get("epoch_mjd", 61342.5))),
             identifiers=["%s (%s%s)" % (S[c]["name"], c, ", lead object" if c == lead else "") for c in PASS] + ["PFAC deep field, Roman programs 1084, 1088, 1033, 1028"],
             summary_rows=M.get("rows", []),
             viewer_data=dict(export_pill=M.get("pill", ""), plot=dict(mode="timeseries", x_label="Days since 2026-10-01 00:00 UT (MJD 61314.0)", y_label="F158 flux minus reference level (nJy)", x_min=-2, x_max=70,
                                                                      y_min=float(np.floor(min(allp) / 50) * 50 - 50), y_max=float(np.ceil(max(allp) / 50) * 50 + 150), y_ref=0, legend_pos="top-left", series=series)))
FL = "findings/code/%s/" % ID; LAB = json.load(open(D + "file_labels.json")) if os.path.exists(D + "file_labels.json") else {}
files = sorted(os.listdir(CODE)); order = [f for f in LAB if f in files] + [f for f in files if f not in LAB]
front["reproduce"] = dict(command="sh %srun_p1084_batch.sh" % FL, files=[dict(path=FL + f, label=LAB.get(f, f)) for f in order], repo=None, data_inputs=M.get("data_inputs", ""))
front["credit"] = dict(observed_by=M.get("observed_by", ""), measured_by="@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products", found_by="@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)")
front["data"] = dict(survey="Roman Space Telescope WFI commissioning data, programs 1084, 1088, 1033 and 1028", release="First public commissioning release; bucket listing of 2026-12-11", usage_rules="Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.")
front["known_check"] = dict(date="2026-12-12", sources=M.get("known_sources", []), result=M.get("known_result", ""))
front["reported_to"] = "not yet"
assert len(front["short_description"]) <= 120, len(front["short_description"])
open(D + "%s.md" % ID, "w").write("---\n" + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + "---\n\n" + open(D + "body.md").read())
print(ID, "pass", len(PASS), "fail", len(FAIL), "short_description", len(front["short_description"]), "cutouts", len(cut), "code files", len(files), "assets", len(os.listdir(AS)))
