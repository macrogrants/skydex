"""Assemble the Skydex draft for the close-quasar-pair search of the Roman commissioning fields (a null result with limits).
Every number in the entry is read from the tables written by the pipeline (19_report.py summary and the tables it lists);
nothing is typed in by hand. Also builds the attachments (tables, bundled minor tables, rules) and the 512-pixel cutouts
of the closer objects that passed the measurement rules.
usage (from the project root): python skydex/qsopair/roman-commissioning-close-quasar-pair-search-null/make_entry.py"""
import os, sys, json, shutil, glob
import numpy as np, pandas as pd, yaml
from PIL import Image, ImageDraw
ID = "roman-commissioning-close-quasar-pair-search-null"
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
os.chdir(ROOT)
W = "work/qsopair"; SEL = W + "/sel"; INJ = W + "/inj_F19"; D = "skydex/qsopair/" + ID; AT = D + "/attach"; AS = D + "/assets"
for d in (AT, AS):
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
S = json.load(open(SEL + "/report/summary.json")); V = pd.read_csv(SEL + "/checks/verdicts.csv"); PC = pd.read_csv(SEL + "/positive_controls.csv")
PCC = pd.read_csv(SEL + "/positive_controls_companions.csv"); FT = pd.read_csv(SEL + "/report/fields.csv"); L = S["injections"]; RV = S["reverse"]
G1 = pd.DataFrame(S["grade1_like_vs_controls"]); G1f = pd.DataFrame(S["grade1_like_field_matched"]); G1a = pd.DataFrame(S["grade1_like_vs_controls_allfields"])
plot = json.load(open(SEL + "/report/plot_series.json")); TB = json.load(open(W + "/cand/full_F35_00217/three_band.json"))
F42 = pd.read_csv(W + "/cand/full_F42_00075/sed.csv"); BF = pd.DataFrame(S["g1like_by_field"]); GQ = pd.read_csv(W + "/cat/F35_gaiaqso.csv", low_memory=False)
C = pd.read_csv(SEL + "/candidates.csv"); C1 = C[C.grade == 1].copy()
C1["tag"] = "g1_" + C1.oid + ["" if k == 0 else "_" + "bcdefgh"[k - 1] for k in C1.groupby("oid").cumcount()]
V = V.merge(C1[["tag", "filt", "other", "q", "q_o", "dcol", "sep", "pa", "n_det", "n_use"]].rename(columns=dict(q="q_s", q_o="qo_s", dcol="dcol_s", sep="sep_s", pa="pa_s", filt="filt_s", other="other_s")), on="tag", how="left")
F = "findings/code/%s/" % ID
n = lambda x: format(int(x), ",")
EXCL = S["fields_left_out_A8"]; INRES = S["fields_in_result"]


# ---------------------------------------------------------------- cutouts
def asset(npz, out):
    z = np.load(npz); keys = sorted({k.rsplit("_", 1)[0] for k in z.files}); filts = sorted({k.split("_")[0] for k in keys})
    pick = [max(k for k in keys if k.startswith(f)) for f in (filts[-1], filts[0])]     # reddest filter on top; latest date of each
    im = Image.new("L", (512, 512), 0); dr = ImageDraw.Draw(im)
    for r, k in enumerate(pick):
        a = z[k + "_img"]; b = z[k + "_res1"]; vmax = np.nanpercentile(a, 99.9); lim_ = max(np.nanpercentile(np.abs(b), 99.7), 1e-6)
        for c, (arr, l, lo) in enumerate(((a, vmax, -0.5), (b, lim_, -1.5))):
            s = np.arcsinh(np.nan_to_num(arr) / (0.03 * l)); hi = np.arcsinh(1 / 0.03)
            g = np.clip((s - lo) / (hi - lo), 0, 1)[::-1]          # array row 0 is south: flip so that north is up
            im.paste(Image.fromarray((255 * g).astype("u1")).resize((254, 254), Image.BICUBIC), (c * 256 + 1, r * 256 + 1))
            dr.text((c * 256 + 6, r * 256 + 4), "%s %s%s" % (k.split("_")[0], k.split("_")[1], "" if c == 0 else "  minus primary PSF"), fill=255)
        px = 254 / float(z[k + "_fov"]); dr.line((8, r * 256 + 244, 8 + px, r * 256 + 244), fill=255, width=2); dr.text((8, r * 256 + 228), '1"', fill=255)
    q = 82
    while True:
        im.save(out, "WEBP", quality=q, method=6)
        if os.path.getsize(out) <= 150000 or q <= 40: break
        q -= 10


shown = V[V.sep_s < 2.5].sort_values("sep_s")          # the objects described one by one in the text
assets = []
for v in shown.itertuples():
    f = W + "/cand/%s/panels.npz" % v.tag
    if os.path.exists(f):
        asset(f, AS + "/%s.webp" % v.tag[3:]); assets.append(v.tag)
if os.path.exists(W + "/cand/pc_CID42/panels.npz"): asset(W + "/cand/pc_CID42/panels.npz", AS + "/control_CID-42.webp")

# ---------------------------------------------------------------- attachments
shutil.copy(W + "/RULES_2026-12-11.md", AT + "/RULES_2026-12-11.md")
keep = {SEL + "/report/summary.json": "summary.json", SEL + "/report/fields.csv": "fields.csv", SEL + "/checks/catalogue_matches.csv": "grade1_catalogue_matches.csv",
        SEL + "/positive_controls.csv": "positive_controls.csv", INJ + "/efficiency.csv": "injection_efficiency.csv", SEL + "/report/plot_series.json": "plot_series.json"}
for a, b in keep.items(): shutil.copy(a, AT + "/" + b)
V.drop(columns=[c for c in V.columns if c.startswith(("var1_", "var2_"))]).to_csv(AT + "/grade1_tests_of_alternatives.csv", index=False)
cols = ["oid", "field", "grade", "tier", "cats", "z", "ra_p", "dec_p", "filt", "other", "sep", "pa", "dE", "dN", "q", "qA", "q_o", "dcol", "n_det", "n_use", "sn_med", "mag_med", "ch", "twofilter", "singlefilter",
        "gaia1_G", "gaia1_pmsig", "gaia2_G", "gaia2_pmsig", "known"]
C[[c for c in cols if c in C]].round(4).to_csv(AT + "/graded_companions.csv", index=False)
minor = [(SEL + "/g1like_vs_controls.csv", "g1like_vs_controls.csv"), (SEL + "/g1like_field_matched.csv", "g1like_field_matched.csv"), (SEL + "/g1like_vs_controls_allfields.csv", "g1like_vs_controls_allfields.csv"),
         (SEL + "/g1like_field_matched_allfields.csv", "g1like_field_matched_allfields.csv"), (SEL + "/g1like_by_field.csv", "g1like_by_field.csv"),
         (SEL + "/rates_matched_total.csv", "rates_matched_total.csv"), (SEL + "/rates_matched.csv", "rates_matched.csv"), (SEL + "/rates.csv", "rates.csv"), (SEL + "/chance.csv", "chance.csv"),
         (SEL + "/positive_controls_companions.csv", "positive_controls_companions.csv"), (SEL + "/checks/simbad_ned.csv", "grade1_simbad_ned.csv"), (SEL + "/checks/cosmos2015.csv", "grade1_cosmos2015.csv"),
         (W + "/extra_evidence.csv", "extra_evidence.csv"), (W + "/cand/full_F35_00217/three_band.json", "three_band_F35.json"), (W + "/cand/full_F35_00217/l4_star_locus.csv", "three_band_star_locus_F35.csv"),
         (W + "/cand/full_F35_00217/l4_quasars.csv", "three_band_quasars_F35.csv"), (W + "/cand/full_F35_00217/sed.csv", "photometry_F35_00217_all_filters.csv"),
         (W + "/cand/full_F35_00287/sed.csv", "photometry_F35_00287_all_filters.csv"), (W + "/cand/full_F42_00075/sed.csv", "photometry_F42_00075_all_filters.csv"),
         (SEL + "/lens_overlap.csv", "lens_search_overlap.csv"), (SEL + "/control_star_companions_viewed.csv", "control_star_companions_viewed.csv"),
         (SEL + "/thresholds.json", "thresholds.json"), (W + "/sys.json", "sys.json"), (INJ + "/limit.json", "injection_limit.json"), (W + "/rev/summary.json", "reverse_summary.json"),
         (W + "/rev/pair_counts.csv", "reverse_pair_counts.csv"), (W + "/rev/pairs.csv", "reverse_pairs.csv"), (W + "/rev/locus.json", "reverse_locus.json"),
         (W + "/known/literature_tables.csv", "literature_tables.csv"), (W + "/known/extra_controls.csv", "extra_controls.csv")]
with open(AT + "/minor_tables.txt", "w") as fo:
    fo.write("Minor tables of this entry, concatenated to stay under the file limit per pull request. Each table follows a line '### <original file name>'.\n")
    for a, b in minor:
        if not os.path.exists(a): continue
        s = open(a).read(); fo.write("\n### %s\n" % b); fo.write(s if s.endswith("\n") else s + "\n")
for f in glob.glob(AT + "/*"):
    assert os.path.getsize(f) <= 500000, (f, os.path.getsize(f))

# ---------------------------------------------------------------- numbers used in the text
row = lambda T, cls, a, b: T[(T.cls == cls) & np.isclose(T.sep_lo, a) & np.isclose(T.sep_hi, b)].iloc[0]
MS = float(G1.sep_lo.min())


def pair(T, cls, a, b):          # observed and expected (with error) summed over the bins between a and b
    t = T[(T.cls == cls) & (T.sep_lo >= a - 1e-6) & (T.sep_hi <= b + 1e-6) & ~(np.isclose(T.sep_lo, MS) & np.isclose(T.sep_hi, 5.0))]
    return int(t.obs_g1like.sum()), float(t.exp_from_controls.sum()), float(np.sqrt((t.exp_err ** 2).sum()))


T1 = row(G1, "P_T1", MS, 5.0); T1f = row(G1f, "P_T1", MS, 5.0); T2 = row(G1, "P_T2", MS, 5.0); T2f = row(G1f, "P_T2", MS, 5.0); T1a = row(G1a, "P_T1", MS, 5.0); T2a = row(G1a, "P_T2", MS, 5.0)
in_p, in_f = pair(G1, "P_T1", MS, 1.2), pair(G1f, "P_T1", MS, 1.2); mid_p, mid_f = pair(G1, "P_T1", 1.2, 2.5), pair(G1f, "P_T1", 1.2, 2.5); out_p, out_f = pair(G1, "P_T1", 2.5, 5.0), pair(G1f, "P_T1", 2.5, 5.0)
lim = L["limit50_arcsec_q0.3_sn60_all"]; lims = L["stars_limit50_arcsec_q0.3_sn60_all"]; plat = L["plateau_eff_0.6_5_all"]
exc = T1f.obs_g1like - T1f.exp_from_controls; exc_err = float(np.hypot(np.sqrt(max(T1f.obs_g1like, 1)), T1f.exp_err)); ul = exc + 1.645 * exc_err
ng1 = len(V); nobj = V.oid.nunique(); out = V.outcome
n_star = int(out.str.startswith("rejected: star").sum()); n_z = int(out.str.startswith("rejected: companion at a different redshift").sum())
n_same = int(out.str.contains("same catalogued redshift").sum()); n_sim = int(out.str.contains("possibly similar redshift").sum()); n_uncl = int(out.str.contains("unclassified").sum())
n_cand = int(out.str.startswith("candidate").sum()); assert n_star + n_z + n_same + n_sim + n_uncl + n_cand == ng1
n_swap = int((out.str.startswith("rejected: companion at a different redshift") & V.agn_evidence_companion_only.notna() & V.agn_primary_independent.isna()).sum())
n_star_kx = int((out.str.startswith("rejected: star") & V.alt_a_star.astype(str).str.contains("four Roman bands")).sum()); n_star_3b = int((out.str.startswith("rejected: star") & V.extra_evidence.notna()).sum())
both = V[V.both_have_agn_evidence]
rates = pd.DataFrame(S["rates_q0.10_T1T2_vs_matched_controls"]); rt = lambda a: rates[np.isclose(rates.sep_lo, a)].iloc[0]
notread = S["fields_not_read"]; pnot = int(FT[FT.field.isin(notread)].parents_in_rules.sum()); part = S["fields_partly_read"]
dd = (V.dcol - V.dcol_s).abs(); n_dd3 = int((dd > 0.3).sum()); n_dfail = int((V.dcol.abs() > 0.5).sum())
bfx = BF[BF.excluded]; bfmax = float(BF[~BF.excluded].rate_controls.max())
cid = PC[PC.name.astype(str).str.startswith("CID-42")].iloc[0]; lens = PCC[PCC.name.astype(str).str.startswith("COSMOS5921") & (PCC.sep < 1.5)]
pin = PC[PC.expected_sep <= 5.5].drop_duplicates("expected_sep"); nsys = len(pin); nrec = int(pin.recovered.fillna(False).astype(bool).sum())
q42 = F42.groupby("filt").q.median(); v17 = V[V.oid == "F35_00217"].iloc[0]
pm17 = float(str(v17.gaia2).split("pm_sig=")[1].split()[0]); gB = GQ[GQ.Source.astype(str) == "1440729913106773120"]
GM = pd.read_csv(W + "/cat/F35_gaia.csv", dtype={"Source": str}, low_memory=False); mB = GM[GM.Source == "1440729913106773120"]
nocolB = bool(len(mB) and mB["BP-RP"].isna().iloc[0]); pqsoB = float(gB.PQSO.iloc[0]) if len(gB) else float("nan"); specB = str(gB.ClassDCSSA.iloc[0]) if len(gB) else ""
flagB = int(gB.flagsQSOC.iloc[0]) if len(gB) else None; gA = GQ[GQ.Source.astype(str) == "1440729913107696640"]; classA = str(gA.Class.iloc[0]) if len(gA) else ""
lens_g1 = S.get("lens_overlap_grade1", []); lens_g2 = S.get("lens_overlap_grade2_within_0.5", [])
progs = sorted({p for x in FT[FT.field.isin(INRES)].programs.astype(str) for p in x.replace("|", " ").replace(",", " ").split()})

short = "No close quasar pair candidate among %s quasars and AGN in Roman commissioning images; resolved from %.2f arcsec" % (n(S["parents_measured"]), lim)
assert len(short) <= 120, len(short)
claim = ("A search of the first public Roman WFI commissioning images for a second compact source %.2f to 5 arcsec from %s catalogued quasars and AGN in %d fields finds no candidate close "
         "quasar pair. %d companions of %d objects pass the registered measurement rules (seen in two exposures and two filters, flux ratio at least 0.1, colours within 0.5 mag). Tested one "
         "by one against public catalogues, %d involve a star, %d have a companion at a different redshift, %d have a galaxy companion with no sign of activity, and %d have a companion of "
         "unknown nature; in none do both components carry independent evidence of an active nucleus. Parents have more such companions than control objects of the same fields beyond 1.2 arcsec "
         "(%d against %.1f +- %.1f expected at 2.5 to 5 arcsec) and no more inside 1.2 arcsec (%d against %.1f +- %.1f). Artificial companions of flux ratio 0.3 or more are recovered in half "
         "the cases at %.2f arcsec on the parents (%.2f arcsec on stars) and in %.0f per cent between 0.6 and 5 arcsec.") % (
    lim, n(S["parents_measured"]), len(INRES), ng1, nobj, n_star, n_z, n_same + n_sim, n_uncl, out_f[0], out_f[1], out_f[2], in_f[0], in_f[1], in_f[2], lim, lims, 100 * plat)

front = dict(
    id=ID, name="Roman commissioning fields: close quasar pair search", short_description=short, claim=claim, claim_type="null-result", status="candidate",
    kind="close-quasar-pair-search-null-result", moving=False, discoverer="@pmcao, Anna Cao, Alex Cao", discovered_date="2026-12-12", viewer="data-plot",
    images=dict(cutout=None, cutout_label=None, fov_arcsec=36, survey="auto", blink_surveys=[], scale_label=None, figure=None, figure_caption=None),
    coords=dict(ra_deg=None, dec_deg=None, epoch_mjd=None), identifiers=[],
    summary_rows=[
        dict(label="Parents searched", value="%s quasars and AGN" % n(S["parents_measured"]),
             dim="%s with strong evidence (spectrum, X-ray, Gaia or WISE R90), %s weaker; %d fields; %s with a second filter" % (n(S["parents_T1_measured"]), n(S["parents_T2_measured"]), len(INRES), n(S["parents_with_second_filter"]))),
        dict(label="Resolving limit", value="%.2f arcsec" % lim, dim="50 %% recovery of injected companions with flux ratio >= 0.3 on the parents; %.2f arcsec on stars; %.0f %% from 0.6 to 5 arcsec" % (lims, 100 * plat)),
        dict(label="Pass the measurement rules", value="%d companions of %d objects" % (ng1, nobj), dim="two exposures, two filters, flux ratio >= 0.1, colours within 0.5 mag, strong parent, no Gaia motion, not a catalogued lens"),
        dict(label="After the tests of alternatives", value="%d candidates" % n_cand, dim="%d involve a star, %d at another redshift, %d inactive galaxy companions, %d companions of unknown nature" % (n_star, n_z, n_same + n_sim, n_uncl)),
        dict(label="Against controls, inside 1.2 arcsec", value="%d seen, %.1f expected" % (in_f[0], in_f[1]), dim="similar-colour companions of strong parents against control objects of the same field, filter and S/N; +- %.1f" % in_f[2]),
        dict(label="Against controls, 2.5 to 5 arcsec", value="%d seen, %.1f expected" % (out_f[0], out_f[1]), dim="an excess, +- %.1f on the expectation; stars are not a control for galaxy neighbours" % out_f[2]),
        dict(label="Catalogue-only search", value="%d pairs within 5 arcsec" % RV["QQ_0.3_5_observed"], dim="%d point sources with quasar colours in %d fields; %.2f expected by chance" % (RV["selected"], RV["fields"], RV["QQ_0.3_5_expected"])),
        dict(label="Known systems", value="CID-42 recovered at %.2f arcsec" % cid.rec_sep, dim="two cores, flux ratio %.2f, colours differ by %.2f mag (grade 2); %d of %d listed systems inside 5.5 arcsec confirmed, the others seen in one exposure only" % (
            cid.rec_q, cid.rec_dcol, nrec, nsys))],
    viewer_data=dict(export_pill="No close quasar pair candidate among %s Roman-imaged quasars" % n(S["parents_measured"]), plot=plot))
labels = {"RULES_2026-12-11.md": "Selection rules written before any parent was measured, with every dated amendment and whether results had been seen",
          "summary.json": "Every number quoted in this entry", "fields.csv": "Fields, filters, exposures read, parents and controls measured, companions per field",
          "grade1_tests_of_alternatives.csv": "The companions passing the measurement rules: positions, photometry of both components, tests of each alternative, outcome",
          "grade1_catalogue_matches.csv": "Catalogue sources within 6 arcsec of those objects, with the component each can be assigned to",
          "graded_companions.csv": "Every grade 1 and grade 2 companion (grade 2 was treated statistically only)", "positive_controls.csv": "Catalogued pairs, dual-AGN candidates and lensed quasars in the footprints and how each scored",
          "injection_efficiency.csv": "Recovery of injected companions by separation, flux ratio and primary S/N", "plot_series.json": "The plotted points",
          "minor_tables.txt": "Comparisons with controls (pooled, per field, with and without the fields left out), chance projections, thresholds, the three-band star test, reverse-search counts, SIMBAD/NED answers and other small tables, concatenated",
          "run_all.sh": "Command sequence", "make_entry.py": "Assembles this entry from the tables", "qlib.py": "Shared helpers: ASDF range reads, geometry", "catq.py": "Catalogue queries (VizieR mirrors, TAP), logged",
          "cover.py": "Footprint coverage", "psfphot.py": "PSF fitting: one PSF, two PSFs, one resolved source, matched filter", "sel.py": "Thresholds from controls, detections, confirmation",
          "01_exposures.py": "Exposure index", "02_fields.py": "Field definition", "03_parents.py": "Parent catalogues", "04_targets.py": "Parent table and exposure choice", "04b_known_jobs.py": "Known pair members that are not parents",
          "05_harvest.py": "Cutouts from the L2 files by range requests", "05b_prefetch_psf.py": "PSF references", "06_measure.py": "Companion search on each cutout", "06b_calib_sys.py": "PSF-model systematic term per filter",
          "06c_extfit.py": "Resolved-source fit (amendment A7)", "07_select.py": "Selection", "08_inject.py": "Injections", "09_known.py": "Literature tables of pairs and lenses", "10_dossier.py": "All-exposure photometry and panels of one object",
          "11_revcat.py": "Catalogues for the reverse search", "12_revmerge.py": "Four-band merge", "13_reverse.py": "Reverse search and chance rates", "14_grade.py": "Grades and control statistics",
          "15_inject_summary.py": "Injection efficiency and resolving limit", "16_checks.py": "Tests of the alternatives", "17_pair_f35.py": "Three-band star test of two objects in one field", "18_controls.py": "Positive controls",
          "19_report.py": "Numbers and figures", "20_sheets.py": "Contact sheets for the viewing step", "queue.sh": "Load-gated job starter"}
front["reproduce"] = dict(command="sh %srun_all.sh" % F, files=[dict(path=F + a, label=b) for a, b in labels.items()], repo=None,
                          data_inputs="Roman WFI L2 calibrated images and L4 per-exposure catalogues of the commissioning programs listed in the rules file, from the public STScI bucket (stpubdata: roman/public), read 2026-12-11 and 2026-12-12; "
                                      "CRDS ePSF references; parent and comparison catalogues through VizieR mirrors, SIMBAD and NED TAP services (every query is listed in the pipeline log, which is not attached)")
front["credit"] = dict(
    observed_by="Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs %s; data processed by the Roman Science Operations Center and served from the public STScI bucket. "
                "Parent catalogues: SDSS DR16Q, DESI DR1, Million Quasars, Gaia DR3, Quaia, WISE AGN (Assef et al. 2018), Chandra COSMOS-Legacy, CSC 2.1, 4XMM-DR13, eRASS1, VLA-COSMOS 3 GHz, FIRST, VLASS; COSMOS2015; SIMBAD; NED" % ", ".join(progs),
    measured_by="@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products", found_by="@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)")
front["data"] = dict(survey="Roman Space Telescope WFI commissioning data, %d high-latitude fields" % len(INRES), release="First public commissioning release; bucket listing of 2026-12-11",
                     usage_rules="Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.")
front["known_check"] = dict(date="2026-12-12", sources=[
    "Skydex index (%s; %d findings): searched by kind and name for quasar pairs, dual AGN and binary quasars (%d entries, %d of them in a field used here, none a Roman search); position match within 30 arcsec of the parent of each of the %d companions (%d have a table row of an unrelated finding within 30 arcsec, none about the object)" % (
        S["skydex_version"], S["skydex_findings"], len(S["skydex_pair_findings"]), len(S["skydex_pair_findings_in_fields"]), ng1, int((V.skydex_n > 0).sum())),
    "VizieR (mirrors): %d literature tables of binary and dual quasars, quasar pairs and lensed quasars matched to the footprints (literature_tables.csv in minor_tables.txt); %d listed members fall inside, %d of them in pairs wider than 5.5 arcsec" % (
        len(pd.read_csv(W + "/known/literature_tables.csv")), S["positive_controls_listed"], S["positive_controls_wider_than_5.5"]),
    "SIMBAD and NED cone searches of 10 arcsec around each of the %d parents; lens catalogue (lenscat) entries within 3 arcsec of any parent; the %d tables of the strong-lens search made on the same release" % (nobj, S.get("lens_tables_searched", 0)),
    "arXiv listing API: dual quasar, quasar pair, binary quasar or dual AGN with Roman; dual AGN with COSMOS and COSMOS-Web",
    "NOT CHECKED: the candidate list of the JWST COSMOS-Web dual and offset AGN search (Li et al. 2024, arXiv:2405.14980), which was not found as a public table; ADS full text; the Transient Name Server (not relevant to a static search)"],
    result="No search for close quasar pairs in Roman images was found on Skydex or in the arXiv listings. In COSMOS, pairs of nuclei around X-ray AGN have been searched with HST and JWST (Li et al. 2024) to greater depth than here; "
           "CID-42, the known two-core system there, is recovered as two sources (grade 2). None of the objects passing the measurement rules is a catalogued dual AGN, quasar pair or lens.")
front["reported_to"] = "not yet"

# ---------------------------------------------------------------- body
NOTE = {          # what the cutouts show, written after the grades were fixed; description only, nothing was regraded from the images
    "g1_F19_05863": "In the image the companion is a clump in an irregular galaxy.", "g1_F35_00819": "In the image the companion sits on a curved arm of the host, which looks disturbed.",
    "g1_F24_00425": "In the image the parent is faint and diffuse."}


def obj_line(v):
    z = "" if v.z_parent != v.z_parent or v.z_parent <= 0 else ", catalogue z = %.3f" % v.z_parent
    extra = ""
    if v.oid == "F42_00075":
        extra = " Fitted in all seven filters of the field, the flux ratio runs from %.2f to %.2f without a trend (%s), which argues against two images of one source. The companion has a K-band excess over the stellar locus of %.2f +- %.2f mag: a star would not show it, a compact galaxy or an AGN would. It is fainter than the limit of the registered colour selection and is flagged extended in the catalogue, so the excess is not counted as evidence of activity. Of the open cases this is the one a spectrum would decide most directly." % (
            q42.min(), q42.max(), ", ".join("%s %.2f" % (f, q42[f]) for f in q42.index), v.kx2, v.ekx2)
    if v.oid == "F35_00287":
        r = TB["F35_00287"]
        extra = " Both are point sources. In the three filters F062, F146, F184 the parent lies %+.2f mag and the companion %+.2f mag from the locus of unresolved sources of the field, and both fade from F087 to F184 (by %.2f and %.2f mag); %d of %d spectroscopic quasars of the field lie that close to the locus (their median offset is %+.2f mag). The Gaia quasar classification of this faint source is not supported: most likely two stars." % (
            r["primary"]["dc2_from_locus"], r["companion"]["dc2_from_locus"], r["primary"]["mags"]["F184"] - r["primary"]["mags"]["F087"], r["companion"]["mags"]["F184"] - r["companion"]["mags"]["F087"],
            TB["quasars_all"]["on_locus"], TB["quasars_all"]["n"], TB["quasars_all"]["median_dc2"])
    if v.oid == "F35_00216": extra = " This is the pair of `F35_00217` seen from its fainter member; see that entry."
    if v.oid == "F35_00217":
        extra = " This is one pair entered twice: two Gaia DR3 quasar candidates %.2f arcsec apart (%s and %s), each the other's companion. The brighter one has WISE AGN colours%s and lies %+.2f mag off the stellar locus in F062, F146, F184. The fainter one lies on that locus (%+.2f mag) and has a Gaia proper motion of %.1f sigma; %s its redshift estimate carries a warning flag%s. Most likely a quasar and a foreground star; a quasar at another redshift is not excluded (%d of %d spectroscopic quasars of the field lie as close to the locus)." % (
            v.sep_s, str(v17.gaia1).split(" pm")[0], str(v17.gaia2).split(" pm")[0], (", is classed %s by Gaia's variability classifier" % classA) if classA not in ("", "nan") else "", TB["A"]["dc2_from_locus"], TB["B"]["dc2_from_locus"], pm17,
            "Gaia gives it a quasar probability of %.2f%s%s, and" % (pqsoB, " but lists no BP-RP colour" if nocolB else "", (', its spectrum-based class is "%s"' % specB) if specB not in ("", "nan") else ""),
            (" (%d)" % flagB) if flagB is not None else "", TB["quasars_all"]["on_locus"], TB["quasars_all"]["n"])
    if v.field == "F02": extra = " The field is centred on the galaxy NGC 1316; parent and companion are compact sources in its envelope."
    qo = "" if v.qo_s != v.qo_s else ", %.2f in %s" % (v.qo_s, v.other_s)
    return "  - `%s` (%.5f, %+.5f; %s%s): companion at %.2f arcsec, position angle %.0f deg, flux ratio %.2f in %s%s, colour difference %+.2f mag. %s.%s%s" % (
        v.tag[3:], v.ra1, v.dec1, str(v.parent_cats).replace("|", ", "), z, v.sep_s, v.pa_s, v.q_s, v.filt_s, qo, v.dcol_s, v.outcome[0].upper() + v.outcome[1:], (" " + NOTE[v.tag]) if v.tag in NOTE else "", extra)


body = []
body.append("## Evidence\nThis is a null result with a measured sensitivity. Nothing here is a detection, and no object is called a candidate.\n")
body.append("- **What was looked for.** Two active nuclei at the same redshift a few tenths of an arcsecond to a few arcseconds apart: in the images, a second compact source %.2f to 5 arcsec from a known quasar or AGN, with at least a tenth of its flux and a similar colour." % lim)
body.append("- **Rules fixed first, and what changed later.** Parent samples, the fitting method, thresholds, grades and controls were written to a dated file before any parent object was measured (`RULES_2026-12-11.md`); every later change is logged there with time and reason. Two changes were made after results had been seen, both on aggregate counts and before any image of the objects concerned had been looked at. Amendment A7 requires two point sources to fit better than one resolved source; without it resolved host galaxies were read as close pairs. Amendment A8 leaves out three fields (%s) in which the control objects themselves have such companions at more than one in ten: %s; the highest of the other fields is %.3f. F01 is centred on the nearby galaxy NGC 300, whose stars and X-ray binaries fill the parent list; F27 is a staring sequence in which detector artefacts repeat at the same sky offset; F13 lies 9 degrees from the centre of the Large Magellanic Cloud. In these the comparison cannot be made, and in the first lie many of the passing companions (%d of the %d found around strong parents with no field left out). The tests of alternatives were also extended after outcomes had been seen (a K-excess star test, and a three-band star test for two objects of one field); each extension is dated in the rules file, and the one that would have created a candidate was replaced by the stricter registered definition."
            % (", ".join(EXCL), "; ".join("%s %.2f per control object" % (r.field, r.rate_controls) for r in bfx.itertuples()), bfmax, int(BF[BF.field == "F01"].g1like_P_T1.iloc[0]), int(T1a.obs_g1like)))
body.append("- **Data.** %d fields of the commissioning programs at Galactic latitude above 30 degrees (`fields.csv`); %s of the %s detector-exposures needed were read by range requests from the L2 files. Each parent is measured in up to four exposures of a search filter (%s) and of a second filter where the field has one. Fields %s (%s parents) were not read for lack of time and are not part of this result%s."
            % (len(INRES), n(S["detector_exposures_read"]), n(S["detector_exposures_needed"]), ", ".join("%s for %s" % (k, n(v)) for k, v in sorted(S["parents_measured_by_filterA"].items(), key=lambda kv: -kv[1])[:2]),
               ", ".join(notread), n(pnot), ("; %s was read in part (%s)" % (", ".join(part), ", ".join("%d of its %s detector-exposures, %d of its %s parents measured in the search filter" % (r.detector_exposures_read, n(r.detector_exposures_needed), r.parents_measured, n(r.parents_in_rules)) for r in FT[FT.field.isin(part)].itertuples()))) if part else ""))
body.append("- **Parents.** %s catalogued quasars and AGN lie inside the footprints under the rules. %s were measured in the fields kept, with at least two usable exposures at S/N of 20 or more: %s with strong evidence (a quasar spectrum, an X-ray source with a counterpart, a Gaia or Quaia quasar candidate, or WISE R90 colours) and %s weaker (WISE C75, radio or XMM only); %s of them have a second filter, which the colour test needs. The strong tier still contains stars and galaxies, as the objects below show."
            % (n(S["parents_in_rules"]), n(S["parents_measured"]), n(S["parents_T1_measured"]), n(S["parents_T2_measured"]), n(S["parents_with_second_filter"])))
body.append("- **Method.** On each exposure the parent is fitted with the pipeline's PSF model: one PSF, two PSFs, and one resolved source, in the same pixels with the same weights; farther out, matched-filter peaks are fitted after the primary is subtracted. Thresholds come only from control objects in the same exposures (%s Gaia stars with measured motion and %s faint unresolved sources). A companion counts when it is found at the same sky offset in at least two exposures."
            % (n(S["control_stars_measured"]), n(S["control_faint_measured"])))
body.append("- **Real against control.** Companions passing the measurement rules (two exposures, second filter, flux ratio at least 0.1, colour difference at most 0.5 mag, %.2f to 5 arcsec), around strong parents, against control objects of the same field, filter and S/N class: %d against %.1f +- %.1f inside 1.2 arcsec; %d against %.1f +- %.1f at 1.2 to 2.5 arcsec; %d against %.1f +- %.1f at 2.5 to 5 arcsec. Against controls pooled over the fields and matched in filter and S/N only: %d against %.1f +- %.1f, %d against %.1f +- %.1f and %d against %.1f +- %.1f. Both comparisons give no excess inside 1.2 arcsec and an excess at 2.5 to 5 arcsec; in between they disagree. For the weaker tier the totals are %d against %.1f +- %.1f (same field) and %d against %.1f +- %.1f (pooled). With no field left out the pooled totals are %d against %.1f +- %.1f for strong parents and %d against %.1f +- %.1f for weak ones, the surplus being in F01."
            % (lim, in_f[0], in_f[1], in_f[2], mid_f[0], mid_f[1], mid_f[2], out_f[0], out_f[1], out_f[2], in_p[0], in_p[1], in_p[2], mid_p[0], mid_p[1], mid_p[2], out_p[0], out_p[1], out_p[2],
               T2f.obs_g1like, T2f.exp_from_controls, T2f.exp_err, T2.obs_g1like, T2.exp_from_controls, T2.exp_err, T1a.obs_g1like, T1a.exp_from_controls, T1a.exp_err, T2a.obs_g1like, T2a.exp_from_controls, T2a.exp_err))
body.append("- **What the excess is.** Counting every confirmed companion with flux ratio of 0.1 or more, whatever its colour, parents have more than S/N-matched controls beyond 0.6 arcsec (%d against %.0f +- %.0f at 0.6 to 1.2 arcsec, %d against %.0f +- %.0f at 1.2 to 2.5, %d against %.0f +- %.0f at 2.5 to 5) and no more below (%d against %.0f +- %.0f at 0.3 to 0.6). The controls are stars and faint unresolved sources: they measure chance alignments, not the neighbours that galaxies have. Parents sit in galaxies and in groups, so an excess of companions a few arcseconds away is expected without any second nucleus. No sample of inactive galaxies matched to the parents was measured, so the share of the excess that belongs to activity is not known."
            % (rt(0.6).observed, rt(0.6).expected, rt(0.6).expected_err, rt(1.2).observed, rt(1.2).expected, rt(1.2).expected_err, rt(2.5).observed, rt(2.5).expected, rt(2.5).expected_err, rt(0.3).observed, rt(0.3).expected, rt(0.3).expected_err))
body.append("- **The %d companions, one by one** (`grade1_tests_of_alternatives.csv`). Each was fitted in every exposure of both filters and compared with every catalogue source within 6 arcsec, with SIMBAD and NED, with the COSMOS2015 photometric redshifts in COSMOS, and with the stellar locus where the field has the filters for it. Outcome: %d involve a star (Gaia motion, a stellar spectrum or SED, or a point source on the stellar locus: %d by the four-band K-excess test, %d by the three-band test); %d have the companion at a different catalogued redshift, including %d where the X-ray or radio position falls on the fainter component, so that the catalogue position had pointed at an unrelated brighter object; %d have a galaxy companion at the same or a possibly similar redshift with no AGN evidence of its own; %d have a companion of unknown nature. Both components carry catalogue AGN evidence in %d entries, the two halves of one pair described below, where the evidence for the fainter member does not hold up."
            % (ng1, n_star, n_star_kx, n_star_3b, n_z, n_swap, n_same + n_sim, n_uncl, len(both)))
body.append("- **Those closer than 2.5 arcsec** (%d of the %d; cutouts in the assets folder, north up and east left, image and image minus the primary's PSF; flux ratios and colour differences are the registered search measurement):" % (len(shown), ng1))
for v in shown.itertuples(): body.append(obj_line(v))
body.append("- **Fragility of the colour test.** The all-exposure two-PSF fit made afterwards for each object gives a colour difference more than 0.3 mag away from the search measurement for %d of the %d, and with it %d would fail the 0.5 mag criterion. The grades were not changed; the list is therefore generous, not strict." % (n_dd3, ng1, n_dfail))
body.append("- **Grade 2** (%s companions: single filter, weaker parent tier, or colours differing by 0.5 to 1 mag) was treated statistically only; they are listed in `graded_companions.csv` and were not examined one by one. This departs from the registered plan, which foresaw tests for each." % n(S["grades"].get("2", 0)))
pcl = ["CID-42 (two cores proposed as a dual AGN at z = 0.36 by Comerford et al. 2009, arXiv:0906.3517; Li et al. 2023, arXiv:2307.05852, conclude from JWST imaging that only one core hosts an AGN) is recovered at %.2f arcsec with flux ratio %.2f in %s; its colour difference of %.2f mag puts it in grade 2" % (cid.rec_sep, cid.rec_q, cid.rec_filt, cid.rec_dcol)]
for m in pin.itertuples():
    if str(m.name).startswith("CID-42"): continue
    if m.recovered == True:
        pcl.append("%s %s (listed %.2f arcsec) is recovered at %.2f arcsec, grade %d%s" % (m.table.split(",")[0], m.oid, m.expected_sep, m.rec_sep, int(m.grade), " (one filter only)" if int(m.grade) == 0 else ""))
    else:
        nd = m.n_exposures_detected_at_expected_sep
        pcl.append("%s %s (listed %.2f arcsec) has %d usable exposure%s and is %s" % (m.table.split(",")[0], m.oid, m.expected_sep, int(m.usable_exposures), "" if m.usable_exposures == 1 else "s",
                                                                                      ("seen in %d of them at the listed separation (%s) but not confirmed, since two detections with a flux ratio of at least 0.1 are required" % (int(nd), m.single_exposure_detections_at_expected_sep)) if nd == nd and nd > 0 else "not seen"))
pcl.append("the lensed quasar COSMOS5921+0638 is not fitted by two point sources (the lens galaxy dominates in F158), but %d companions at %s arcsec are confirmed in F062 at the positions of its images; it is excluded as a catalogued lens" % (len(lens), " and ".join("%.2f" % x for x in lens.sep)))
body.append("- **Known systems.** %d members of catalogued pairs, dual-AGN candidates and lensed quasars fall in the footprints; %d belong to pairs wider than 5.5 arcsec, outside the range, and %d have no listed separation. Of the rest: %s. Full list in `positive_controls.csv`."
            % (len(PC), int((PC.expected_sep > 5.5).sum()), int(PC.expected_sep.isna().sum()), "; ".join(pcl)))
body.append("- **Sensitivity.** Artificial companions built from the PSF model were added to the real images of %s parents in the COSMOS field in F158 (%s injections, all exposures of an object at the same offset) and run through the whole chain; F146, the search filter of %s parents in other fields, was not tested. For flux ratios of 0.3 to 1 and primary S/N of 60 or more, half are recovered at %.2f arcsec and %.0f per cent between 0.6 and 5 arcsec; for flux ratios of 0.1 to 0.3 the half-recovery point is %.2f arcsec. The same injections on %s control stars reach half recovery at %.2f arcsec: the limit on the parents is set by their resolved hosts and by amendment A7, not by the telescope. Recovered flux ratios are unbiased (median ratio %.2f) and separations scatter by %.3f arcsec. A second test with images of real stars in place of the model (%s injections, single exposures) puts the half-recovery point at %.2f arcsec against %.2f for the model in the same single-exposure test, so the quoted limit is optimistic by about %.2f arcsec."
            % (n(L["model_objects"]), n(L["model_injections"]), n(S["parents_measured_by_filterA"].get("F146", 0)), lim, 100 * plat, L["limit50_arcsec_q0.1-0.3_sn60_all"], n(L["model_on_stars_objects"]), lims, L["q_rec_over_q_median"], L["sep_rec_minus_sep_rms_arcsec"],
               n(L["star_injections"]), L["star_limit50_single_arcsec_q0.3_sn60"], L["model_limit50_single_arcsec_q0.3_sn60"], L["star_limit50_single_arcsec_q0.3_sn60"] - L["model_limit50_single_arcsec_q0.3_sn60"]))
RP = pd.read_csv(W + "/rev/pairs.csv"); wq = RP[(RP.type == "QQ") & (RP.sep > 5)]
KN = pd.read_csv(W + "/known/known_in_footprint.csv"); KE = KN[KN.src == "J_MNRAS_468_77_table5"]
hit = [w for w in wq.itertuples() if len(KE) and (np.hypot((KE.ra - w.ra1) * np.cos(np.radians(w.dec1)), KE.dec - w.dec1) * 3600).min() < 1.0]
wide_txt = "%d selected pairs lie at 5 to 10 arcsec (%.2f expected by chance), outside the registered range%s" % (
    len(wq), RV["QQ_poisson_expected"][6], "; one, at %.1f arcsec in field %s (%.4f %+.4f), is a confirmed quasar pair listed by Eftekharzadeh et al. (2017), so that known pair is recovered by this route." % (hit[0].sep, hit[0].field, hit[0].ra1, hit[0].dec1) if hit else ".")
body.append("- **Search without a parent catalogue.** In the %d fields with F062, F106, F158 and F213, point-like sources with a K-band excess over the stellar locus and no Gaia motion were selected from the per-exposure catalogues: %s of %s point sources to F158 = 22 (the cut keeps %.0f per cent of spectroscopic quasars by colour, %.0f per cent after the point-source flag, and %.2f per cent of proper-motion stars). Pairs of two selected sources within 5 arcsec: %d, where %.2f are expected by chance. Selected source plus any point source: %d against %.1f. The catalogues list both members of a pair only above about 0.5 to 0.8 arcsec. %s"
            % (RV["fields"], n(RV["selected"]), n(RV["point_like"]), 100 * RV["quasar_pass_colour"], 100 * RV["quasar_pass_all"], 100 * RV["pm_star_pass_colour_point"], RV["QQ_0.3_5_observed"], RV["QQ_0.3_5_expected"], RV["QP_0.3_5_observed"], RV["QP_0.3_5_expected"], wide_txt))
body.append("- **Overlap with the strong-lens search of the same release.** %s. %d grade 2 parents lie within 0.5 arcsec of an entry in that search's tables (targets it viewed and graded as not lenses, or published lens candidates it had collected): %s."
            % ("None of the companions passing the measurement rules is in its candidate or target tables" if not len(lens_g1) else "%d grade 1 parents are in its tables" % len(lens_g1), len(lens_g2), ", ".join(lens_g2)))
body.append("\n## Measured\n- Counts of companions per separation bin for parents and controls, pooled and per field, with and without the three fields left out (`minor_tables.txt`).\n- Positions, separations, position angles, flux ratios and magnitudes of both components of the %d companions (`grade1_tests_of_alternatives.csv`); positions are from the Roman fits, with a scatter between exposures of %.2f arcsec at most.\n- Recovery fractions of injected companions (`injection_efficiency.csv`).\n- PSF-model systematic term per filter, from control stars: %s."
            % (ng1, V.pos_scatter.max(), ", ".join("%s %.3f" % (k, v) for k, v in S["psf_systematic_term"].items() if k != "default")))
body.append("\n## Inferred\n- No more than %.0f companions of similar colour beyond the control expectation (95 per cent, %.2f to 5 arcsec, strong parents, same-field controls), which is %.1f per cent of the %s measured parents that have a second filter. This is a limit on compact companions, not on second AGN: the images cannot tell an active nucleus from a compact galaxy or a star, and most of the excess lies beyond 2.5 arcsec.\n- The measured fraction of double quasars among luminous quasars at redshift 1.5 to 3.5 is about 6 in 10,000 over 0.3 to 3 arcsec (Shen et al. 2023, ApJ 943, 38). Applied to those %s parents that would be %.1f pairs, and fewer for this mixed sample of mostly fainter AGN; a null result is the expected outcome and does not constrain that fraction."
            % (ul, lim, 100 * ul / S["parents_with_second_filter"], n(S["parents_with_second_filter"]), n(S["parents_with_second_filter"]), 6.2e-4 * S["parents_with_second_filter"]))
body.append("\n## Confidence\nThe counts, the control comparisons and the injection recovery are computed. The outcomes for single objects rest on public catalogues and on colour tests: \"different redshift\" on photometric or catalogued redshifts is likely but not certain, a point source on the stellar locus is most likely a star but one spectroscopic quasar in ten of the test field lies there too, and for the companions of unknown nature a second AGN is not excluded, only unsupported. No spectrum of any companion was available. The comparison with controls depends on which controls are used, as the two versions above show.")
body.append("\n## Left out\n- Fields not read: %s (%s parents)%s. Fields read and left out by amendment A8: %s (%s measured parents).\n- Parents below S/N 20, with fewer than two usable exposures, or within 55 pixels of a detector edge; parents with one filter only can appear in grade 2 at most.\n- Parents selected only by WISE C75 colours were not searched outside COSMOS (amendment A4).\n- Separations below %.2f arcsec, and flux ratios below 0.1. The resolving limit was measured in F158 in one field only.\n- Pairs in which neither member is in a parent catalogue and which lie outside the %d four-filter fields or below about 0.8 arcsec.\n- The five non-stellar variable nuclei of the Roman variability search: one is already a parent, four are fainter than the S/N floor.\n- Outside COSMOS only a third of the faint control sources were measured, chosen by a hash of their identifier."
            % (", ".join(notread), n(pnot), ("; %s was fetched there only as a member of a listed dual-AGN candidate and is not counted as searched" % ", ".join(S["parents_measured_only_as_positive_controls"])) if S.get("parents_measured_only_as_positive_controls") else "",
               ", ".join(EXCL), n(S["parents_measured_in_fields_left_out"]), lim, RV["fields"]))
body.append("\n## Open questions\n- A control sample of inactive galaxies matched in magnitude and redshift would show how much of the companion excess beyond 1.2 arcsec belongs to AGN.\n- Spectra of the companions of unknown nature, F42_00075 first, would settle them; none has AGN evidence now.\n- The JWST COSMOS-Web dual and offset AGN candidates of Li et al. (2024) were not available as a table; a comparison object by object was not made.\n- The reverse search could be repeated in pixels below 0.8 arcsec, where the catalogues blend pairs.")
body.append("\n## Reproduce\n`sh %srun_all.sh` from a directory with Python 3.12, numpy, scipy, pandas, pyarrow, requests, lz4, matplotlib, PyYAML and Pillow. The images are read from the public bucket by range requests (at most 10 at a time); catalogue queries go to public VizieR mirrors, SIMBAD and NED. Row-level tables (parent list, per-exposure measurements, cutouts) are not attached; the scripts rebuild them." % F)
body.append("\n## Corrections\nNone yet.")
open(D + "/%s.md" % ID, "w").write("---\n" + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + "---\n\n" + "\n".join(body) + "\n")
print(len(short), "chars in short_description;", len(assets), "cutouts;", len(glob.glob(AT + "/*")), "attachments;", sum(os.path.getsize(f) for f in glob.glob(AT + "/*") + glob.glob(AS + "/*")) // 1024, "KB")
