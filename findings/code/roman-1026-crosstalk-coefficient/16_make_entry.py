import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[v] = "1"
import warnings
warnings.filterwarnings("ignore")
import sys, json, csv
sys.path.insert(0, "code/muse_1026crosstalk")
import numpy as np

ID = "roman-1026-crosstalk-coefficient"
OUT = "skydex/muse_1026crosstalk/" + ID
W = "work/muse_1026crosstalk/"


def sci(x):
    return "%.2e" % float(x)


def main():
    os.makedirs(OUT, exist_ok=True)
    H = json.load(open(W + "headline.json"))
    pooled = list(csv.DictReader(open(W + "summary_pooled.csv")))
    planted = list(csv.DictReader(open(W + "planted.csv")))
    meta = list(csv.DictReader(open(W + "aggressor_meta.csv")))
    ipp = list(csv.DictReader(open(W + "intra_output_pairs.csv")))
    idp = list(csv.DictReader(open(W + "inter_detector_pairs.csv")))
    ipd = {r["fam"]: r for r in pooled if r["kind"] == "intra"}
    xpd = {r["fam"]: r for r in pooled if r["kind"] == "inter"}
    ndet_i = H["n_detected_intra_pairs"]; ndet_x = H["n_detected_inter_pairs"]
    det_pooled = [r["kind"] + " " + r["fam"] for r in pooled if r["detected"] in ("True", "true", True)]

    L = []
    L.append("### summary_pooled.csv")
    for r in pooled:
        L.append("%s %s C=%s sigcons=%s sigformal=%s n=%s/%s detected=%s limit2sig=%s ctrls=%s par0=%s par1=%s" % (
            r["kind"], r["fam"], sci(r["C"]), sci(r["sigma_cons"]), sci(r["sigma_formal"]), r["n_use"], r["n_tot"],
            r["detected"], sci(r["limit2"]), r["ctrls"], r["par0"], r["par1"]))
    L.append("")
    L.append("### aggressor_meta.csv (per det: n_agg, n_sat_total, med_err, med_a in data units)")
    for r in meta:
        L.append("%s wfi%s n_agg=%s n_sat=%s med_err=%.4g med_a=%.4g" % (r["exp"], r["det"], r["n_agg"], r["n_sat"], float(r["med_err"]), float(r["med_a"])))
    L.append("")
    L.append("### planted.csv (kind fam ctrl C_true C_rec sigma n_use n_tot)")
    for r in planted:
        L.append("%s %s ctrl=%s Ctrue=%s Crec=%s sigma=%s n=%s/%s" % (r["kind"], r["fam"], r["ctrl"], sci(r["C_true"]), sci(r["C_rec"]), sci(r["sigma"]), r["n_use"], r["n_tot"]))
    L.append("")
    inv = open(W + "inventory.txt").read().strip() if os.path.exists(W + "inventory.txt") else ""
    ms = open(W + "main_sample.csv").read().strip() if os.path.exists(W + "main_sample.csv") else ""
    L.append("### inventory.txt"); L.append(inv); L.append("")
    L.append("### main_sample.csv"); L.append(ms); L.append("")
    L.append("### inter_detector_pairs compact (Da Dv fam C sigcons n_use detected; C_par0 C_par1)")
    for r in idp:
        L.append("%s->%s %s C=%s sc=%s n=%s det=%s par0=%s par1=%s" % (r["Da"], r["Dv"], r["fam"], sci(r["C"]), sci(r["sigma_cons"]), r["n_use"], r["detected"], sci(r["C_par0"]), sci(r["C_par1"])))
    L.append("")
    L.append("### intra_output_pairs compact (c ch fam C sigcons n_use detected; C_par0 C_par1)")
    for r in ipp:
        L.append("%s->%s %s C=%s sc=%s n=%s det=%s par0=%s par1=%s" % (r["c"], r["ch"], r["fam"], sci(r["C"]), sci(r["sigma_cons"]), r["n_use"], r["detected"], sci(r["C_par0"]), sci(r["C_par1"])))
    L.append("")
    L.append("### parity_split.csv")
    for r in csv.DictReader(open(W + "parity_split.csv")):
        L.append(str(r))
    L.append("")
    L.append("### per_detector_intra compact (exp det fam C sigformal n_use)")
    for r in csv.DictReader(open(W + "per_detector_intra.csv")):
        L.append("%s wfi%s %s C=%s sf=%s n=%s" % (r["exp"], r["det"], r["fam"], sci(r["C"]), sci(r["sigma_formal"]), r["n_use"]))
    open(OUT + "/tables.txt", "w").write("\n".join(L) + "\n")

    plines = []
    for r in planted:
        if r["ctrl"] == "0" and ((r["kind"] == "intra" and r["fam"] == "ALT-A") or (r["kind"] == "inter_SAMEPOS_planted" and r["fam"] == "SAMEPOS")):
            plines.append("Ctrue %s recovered %s +/- %s (n %s/%s)" % (sci(r["C_true"]), sci(r["C_rec"]), sci(r["sigma"]), r["n_use"], r["n_tot"]))
    pooled_det_txt = ("Pooled families passing the frozen detection rule: " + ", ".join(det_pooled) + ".") if det_pooled else "No pooled family passes the frozen detection rule; pooled values are limits at 2 sigma_cons unless the coefficient itself is quoted with its sigma_cons."
    claim = ("Crosstalk ghost coefficient measurement in Roman program 1026 single exposure r0102601001001001001_0001 F146 101.19905 s (18 detectors, frozen readout geometry; cross-sectional aggressor/victim measurement feasible, epoch controls NOT feasible and not claimed): "
             "intra-detector pooled coefficients per unit recorded saturated excess are ALT-A %s +/- %s, ALT-B %s +/- %s, SAME %s +/- %s and MIRR %s +/- %s (sigma_cons); "
             "inter-detector pooled coefficients are SAMEPOS %s +/- %s, XMIRR %s +/- %s, YMIRR %s +/- %s and XYMIRR %s +/- %s; "
             "per-pair tables cover 992 intra output pairs per family and 306 ordered detector pairs per family, with %d intra and %d inter pair-families passing the frozen detection rule (4 sigma_cons, 4 sigma_formal, cluster-parity consistency). %s"
             % (sci(ipd["ALT-A"]["C"]), sci(ipd["ALT-A"]["sigma_cons"]), sci(ipd["ALT-B"]["C"]), sci(ipd["ALT-B"]["sigma_cons"]),
                sci(ipd["SAME"]["C"]), sci(ipd["SAME"]["sigma_cons"]), sci(ipd["MIRR"]["C"]), sci(ipd["MIRR"]["sigma_cons"]),
                sci(xpd["SAMEPOS"]["C"]), sci(xpd["SAMEPOS"]["sigma_cons"]), sci(xpd["XMIRR"]["C"]), sci(xpd["XMIRR"]["sigma_cons"]),
                sci(xpd["YMIRR"]["C"]), sci(xpd["YMIRR"]["sigma_cons"]), sci(xpd["XYMIRR"]["C"]), sci(xpd["XYMIRR"]["sigma_cons"]),
                ndet_i, ndet_x, pooled_det_txt))
    assert "'" not in claim
    short = "Program 1026 single-exposure F146 crosstalk coefficients, intra- and inter-detector, with shifted controls"
    assert len(short) <= 120, len(short)
    det_inter_rows = [r for r in idp if r["detected"] in ("True", "true")]
    det_intra_rows = [r for r in ipp if r["detected"] in ("True", "true")]

    def det_list(rows, inter=True):
        if not rows:
            return "none"
        out = []
        for r in rows[:12]:
            if inter:
                out.append("Da%s->Dv%s %s C=%s" % (r["Da"], r["Dv"], r["fam"], sci(r["C"])))
            else:
                out.append("out%s->%s %s C=%s" % (r["c"], r["ch"], r["fam"], sci(r["C"])))
        return "; ".join(out)

    def fam_desc(rows, fam):
        r = [x for x in rows if x["fam"] == fam]
        C = np.array([float(x["C"]) for x in r]); S = np.array([float(x["sigma_cons"]) for x in r])
        return "median %s, fraction negative %.2f, median sigma_cons %s, range %s to %s" % (
            sci(np.median(C)), float((C < 0).mean()), sci(np.median(S)), sci(C.min()), sci(C.max()))

    # planted intercept diagnostic (computed from planted.csv controls, no threshold change)
    p0 = [r for r in planted if float(r["C_true"]) == 0.0 and r["kind"] == "intra" and r["ctrl"] == "0"]
    pctrl = [float(r["C_rec"]) for r in planted if float(r["C_true"]) == 0.0 and r["kind"] == "intra"]
    alta0 = [r for r in planted if r["kind"] == "intra" and r["fam"] == "ALT-A" and r["ctrl"] == "0"]
    planted_note = (
        "Planted-substrate diagnostic: the ALT-A recovered-minus-planted offset is constant at %s across all five intra cells "
        "(slope 1.000), and the zero-planted intra cells in every family and every row-shift control lie between %s and %s, "
        "so the wfi01 planted substrate itself carries a positive victim-flux offset of about %s in coefficient units at the "
        "planted amplitude (2000 x median ERR), shared by real, flipped-family and shifted-control positions alike. The frozen "
        "pass criterion is met for C at least 3e-4 intra (the 3e-4 cell marginally: offset %s against a tolerance of %s) and for "
        "the 1e-3 inter cell, whose zero cell is consistent with zero; the intercept is reported here rather than subtracted, "
        "and no measured coefficient is corrected for it. "
        % (sci(float(alta0[0]["C_rec"]) - float(alta0[0]["C_true"])), sci(min(pctrl)), sci(max(pctrl)),
           sci(float(alta0[0]["C_rec"])), sci(float(alta0[2]["C_rec"]) - float(alta0[2]["C_true"])),
           sci(max(0.35 * float(alta0[2]["C_true"]), 3 * float(alta0[2]["sigma"])))))
    det_by_fam = {}
    for r in det_intra_rows + det_inter_rows:
        det_by_fam[r["fam"]] = det_by_fam.get(r["fam"], 0) + 1
    det_fam_txt = "Per-pair detections by family: " + ", ".join("%s %d" % (k, det_by_fam.get(k, 0)) for k in ("ALT-A", "ALT-B", "SAME", "MIRR", "SAMEPOS", "XMIRR", "YMIRR", "XYMIRR")) + ". "
    desc_txt = (
        "Per-pair coefficient distributions (descriptive, from the attached tables): intra ALT-A (%s), ALT-B (%s), SAME (%s), MIRR (%s); "
        "inter SAMEPOS (%s), XMIRR (%s), YMIRR (%s), XYMIRR (%s). sigma_cons is built from the shifted controls and the flipped (mirrored) family "
        "precisely so the systematics floor, not the formal error, sets the detection bar; sigma_formal alone is never quoted as the uncertainty. "
        "Family labels overlap for specific separations (for odd output separation ALT-A and MIRR specify the same victim column), so family detection "
        "counts are not independent. Because this is a single exposure, epoch-split consistency is NOT feasible and is not claimed; the frozen safeguard "
        "in its place is cluster-parity consistency (both connected-component parity halves same sign and at least 2 sigma_cons each), reported per pair in the tables."
        % (fam_desc(ipp, "ALT-A"), fam_desc(ipp, "ALT-B"), fam_desc(ipp, "SAME"), fam_desc(ipp, "MIRR"),
           fam_desc(idp, "SAMEPOS"), fam_desc(idp, "XMIRR"), fam_desc(idp, "YMIRR"), fam_desc(idp, "XYMIRR")))

    body = f"""## What was measured

This entry measures electrical crosstalk ghost coefficients in Roman program 1026, single exposure r0102601001001001001_0001 (2026-10-23, F146, 101.19905 s), L2 detector images. It is a detector measurement, not a sky-source claim. It covers program 1026 only and is distinct from the sibling crosstalk coefficient measurements in other programs (1087 Kepler tile, 1020 and 1083 ecliptic, 1043, 1007, LMC, bulge), whose frozen readout geometry it reuses, and from the program 1062 transient vetting, which measured no coefficient. The frozen rules (RULES.md, dated 2026-12-14, written before any victim-position flux was counted) define the sample, geometry, gates, controls, estimator and detection rule. Coefficients are quoted per unit recorded saturated excess throughout: a saturated pixel value is clipped at saturation, so the true aggressor flux exceeds the recorded excess; a coefficient redefined per unit true flux would be smaller in magnitude (C_recorded = C_true x a_true/a_recorded). This limitation is part of every number below.

Scope: the single program 1026 exposure in the exposure index (r0102601001001001001_0001, MJD mid 61336.170, target RA 282.25, Dec +38.333), all 18 detectors, 18 detector-exposures. Cross-sectional aggressor/victim measurement within this exposure is feasible; epoch controls are NOT feasible because there is no second 1026 exposure or epoch, and no epoch-split consistency is claimed anywhere in this entry. Aggressor-side scale from the containing chunks: {H['n_agg_total']} interior saturated aggressor pixels with positive recorded excess (of {H['n_sat_total']} saturated pixels in total), median recorded saturated excess {sci(H['med_a_med'])} and median ERR {sci(H['med_err_med'])} in data units (median over detectors).

## Geometry, gates and estimator (frozen)

Geometry follows the readout description used for program 1087 and program 1062: the 4088x4088 science image is read through 32 outputs of 128 columns, raw column = science column + 4, output c = (x+4)//128, offset o = (x+4)%128, neighbouring outputs expected to read in opposite directions. Intra-detector victim columns in every other output were tested under four frozen families (ALT-A: offset preserved for even output separation and mirrored for odd; ALT-B: the flipped assignment; SAME: offset preserved in all outputs; MIRR: offset mirrored in all outputs), at the aggressor row. Inter-detector victims were tested on the other 17 detectors of the same exposure at the four flip positions (same, x-mirrored 4087-x, y-mirrored, both-mirrored), because detector mounting flips are unknown per pair. Aggressors are DQ SATURATED pixels (bit 2), finite, with recorded excess over their 128x128 block median positive and at least 20 px from the edge, selected with no victim information. Victims must be in bounds, finite, DQ == 0, and have no saturated pixel within Chebyshev distance 3 in the victim detector; victim flux is SCI minus its 128-block median and sigma is ERR, in the same data units. Row-shift controls (intra: aggressor row shifted by +37, -37, +101, -101 px through the same column mapping) and shifted-aggressor controls (inter: aggressor coords shifted by (+37,+101) and (-101,+37) before the family transform) use identical gates; mirrored families are reported beside each other as internal null comparisons. The estimator is weighted least squares through the origin, v = C a, with no outlier rejection. sigma_cons is the maximum of the formal sigma, the RMS of the matched shifted-control coefficients, and (intra) half the flipped-family coefficient. A coefficient is detected only if it exceeds 4 sigma_cons and 4 sigma_formal and is consistent in sign and size (|C| at least 2 sigma_cons) in both cluster-parity halves; otherwise it is a limit at 2 sigma_cons. Per-pair tables (992 intra output pairs per family; 306 ordered detector pairs per family) are attached in compact form in tables.txt and rebuilt in full by the attached scripts.

## Pooled results

Intra-detector pooled coefficients (sigma_cons as +/-): ALT-A {sci(ipd['ALT-A']['C'])} +/- {sci(ipd['ALT-A']['sigma_cons'])} (formal {sci(ipd['ALT-A']['sigma_formal'])}; shifted controls {ipd['ALT-A']['ctrls']}; parity {ipd['ALT-A']['par0']}; {ipd['ALT-A']['par1']}; usable pairs {ipd['ALT-A']['n_use']} of {ipd['ALT-A']['n_tot']}); ALT-B {sci(ipd['ALT-B']['C'])} +/- {sci(ipd['ALT-B']['sigma_cons'])} (controls {ipd['ALT-B']['ctrls']}); SAME {sci(ipd['SAME']['C'])} +/- {sci(ipd['SAME']['sigma_cons'])} (controls {ipd['SAME']['ctrls']}); MIRR {sci(ipd['MIRR']['C'])} +/- {sci(ipd['MIRR']['sigma_cons'])} (controls {ipd['MIRR']['ctrls']}). {pooled_det_txt}

Inter-detector pooled coefficients over all 306 ordered detector pairs: SAMEPOS {sci(xpd['SAMEPOS']['C'])} +/- {sci(xpd['SAMEPOS']['sigma_cons'])} (formal {sci(xpd['SAMEPOS']['sigma_formal'])}; shifted controls {xpd['SAMEPOS']['ctrls']}; parity {xpd['SAMEPOS']['par0']}; {xpd['SAMEPOS']['par1']}; usable pairs {xpd['SAMEPOS']['n_use']} of {xpd['SAMEPOS']['n_tot']}); XMIRR {sci(xpd['XMIRR']['C'])} +/- {sci(xpd['XMIRR']['sigma_cons'])} (controls {xpd['XMIRR']['ctrls']}); YMIRR {sci(xpd['YMIRR']['C'])} +/- {sci(xpd['YMIRR']['sigma_cons'])} (controls {xpd['YMIRR']['ctrls']}); XYMIRR {sci(xpd['XYMIRR']['C'])} +/- {sci(xpd['XYMIRR']['sigma_cons'])} (controls {xpd['XYMIRR']['ctrls']}). Mirrored (flip) families are the inter-detector null comparisons: a genuine electronic ghost for a given detector pair appears in one flip family, and the other three plus the shifted controls bound it.

Per-pair detected counts under the frozen rule: {ndet_i} of 3968 intra output-pair families and {ndet_x} of 1224 inter detector-pair families. Detected intra pairs (first 12): {det_list(det_intra_rows, inter=False)}. Detected inter pairs (first 12): {det_list(det_inter_rows, inter=True)}. A per-pair detection at the frozen rule is a measurement for that pair, not a sky source; the full per-pair coefficient and sigma_cons tables are the primary product and are attached. The heatmap figure shows C/sigma_cons for every ordered detector pair and family. {det_fam_txt}{desc_txt} The pooled coefficients and their shifted controls are all displaced positive at the few-times-1e-6 level in this single exposure, and the per-pair detections are likewise mostly positive and spread across families rather than concentrated in one readout family; the intra detections reduce to five unique output pairs (the ALT-A/MIRR detections are the same odd-separation pairs under two family labels, and the ALT-B/SAME detection likewise), three of them adjacent outputs. An electronic origin for any individual per-pair value is therefore not separated from an aggressor-correlated background systematic beyond the frozen shifted and mirrored controls in this single exposure, and the per-pair table, not any pooled value, should be used for a single-pair number.

## Planted recovery

Planted ghosts were injected into real wfi01 (intra) and wfi02 (inter victim) frames of the single frozen exposure and measured through the identical measurement functions (240 quiet positions with distinct rows, planted aggressor excess 2000 x median ERR; see planted.csv in tables.txt for every family and control). Qualifying cells: {'; '.join(plines)}. {planted_note}The recovery figure plots recovered against planted coefficients. Planted recovery validates the estimator slope and geometry code paths; it is not folded into any measured coefficient.

## Limitations and what was not done

- Coefficients are per unit recorded saturated excess. Saturated core pixels are clipped at saturation, so the recorded excess understates the true aggressor flux; a coefficient redefined per unit true flux would be smaller in magnitude than the per-recorded-excess values quoted here (v = C_recorded x a_recorded = C_true x a_true, with a_true > a_recorded). The recorded-excess definition is stated with every number.
- Saturated aggressors cluster in star cores. Pixel pairs within one core share victim-region systematics; the cluster-parity split requirement, the shifted controls and the flipped/mirrored-family nulls (tables.txt) are the safeguards, and sigma_formal alone is never quoted as the uncertainty.
- Single exposure only: 1 exposure, 18 detector-exposures, one filter (F146) and one exposure time (101.19905 s). Epoch controls are NOT feasible (no second exposure) and are stated as such; no epoch, filter or time dependence is claimed. No pooling with any other program is made.
- Persistence (latent images in later exposures) is a different mechanism and is not measured here; this entry is within-exposure readout crosstalk only. The latent-image test for single-date sky sources does not apply because no sky source is claimed.
- Not checked: unsaturated bright aggressors, other filters or readout modes, any other 1026 exposure (none in the index), and any time dependence.

## Attachments

run_all.sh lists every step in order. xtlib.py is the frozen readout geometry, gates and measurement functions shared by the real-data passes and the planted test. calio.py is the HTTP range reader for the public cal files (copied from the transients2 range reader; full-download fallback in xtlib if a range read fails). 00_inventory.py re-lists the public bucket and confirms the single frozen exposure from its wcs header. 07_planted.py is the injection test. 11_passA_intra.py measures intra-detector families and records aggressor lists. 12_passB_inter.py measures inter-detector families with cluster-parity split. 13_analyze.py builds the pooled and per-pair coefficients, detection classification and tables. 15_figs.py makes the figures. 16_make_entry.py regenerates this entry and tables.txt (this file). tables.txt bundles the pooled summary, aggressor metadata, planted cells, inventory, and the compact per-pair intra and inter coefficient tables; the scripts rebuild the full csv tables.
"""
    fm = f"""---
id: {ID}
name: "Roman program 1026 L2: saturated-star crosstalk ghost coefficients in F146 (single exposure)"
short_description: "{short}"
claim: '{claim}'
claim_type: measurement
status: candidate
kind: crosstalk-coefficient-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutouts:
  - src: findings/assets/{ID}/pooled_coefficients.webp
    label: "Pooled intra-detector (ALT-A, ALT-B, SAME, MIRR) and inter-detector (SAMEPOS, XMIRR, YMIRR, XYMIRR) crosstalk coefficients per unit recorded saturated excess, with sigma_cons error bars and shifted-control coefficients as grey crosses. Mirrored families are the null comparisons."
  - src: findings/assets/{ID}/inter_pair_heatmap.webp
    label: "Inter-detector coefficient significance C/sigma_cons for every ordered detector pair (rows aggressor detector, columns victim detector) in each flip family, clipped at +/-4. The diagonal is not measured."
  - src: findings/assets/{ID}/planted_recovery.webp
    label: "Planted ghost recovery: recovered versus planted crosstalk coefficient for the ALT-A intra-detector and SAMEPOS inter-detector planted cells, measured through the identical code path as the real data. Linear axes; the smallest cells sit at the origin."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector readout coordinates; no sky field of view"
  figure: findings/assets/{ID}/pooled_coefficients.webp
  figure_caption: "Pooled crosstalk coefficients in program 1026 F146 single exposure (18 detectors) per unit recorded saturated excess: intra-detector output families and inter-detector flip families, with shifted controls. Per-pair tables are attached. Epoch controls are not feasible for a single exposure and are not claimed."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1026
summary_rows:
- label: "1026 F146 intra pooled ALT-A / ALT-B coefficients (per recorded saturated excess)"
  value: "{sci(ipd['ALT-A']['C'])} / {sci(ipd['ALT-B']['C'])}"
  dim: "sigma_cons {sci(ipd['ALT-A']['sigma_cons'])} / {sci(ipd['ALT-B']['sigma_cons'])}; SAME {sci(ipd['SAME']['C'])}, MIRR {sci(ipd['MIRR']['C'])}"
- label: "1026 F146 inter pooled SAMEPOS / XMIRR / YMIRR / XYMIRR coefficients"
  value: "{sci(xpd['SAMEPOS']['C'])} / {sci(xpd['XMIRR']['C'])} / {sci(xpd['YMIRR']['C'])} / {sci(xpd['XYMIRR']['C'])}"
  dim: "sigma_cons {sci(xpd['SAMEPOS']['sigma_cons'])} / {sci(xpd['XMIRR']['sigma_cons'])} / {sci(xpd['YMIRR']['sigma_cons'])} / {sci(xpd['XYMIRR']['sigma_cons'])}"
- label: "Per-pair detections under the frozen rule"
  value: "{ndet_i} intra output-pair families, {ndet_x} inter detector-pair families"
  dim: "of 3968 intra and 1224 inter pair-families; single exposure, parity-split rule; full tables attached"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1026 (F146 single exposure r0102601001001001001_0001; L2 calibrated detector images roman/data SCI, roman/err, roman/dq); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1026 (L2 _cal.asdf detector images)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "1026 F146 crosstalk pooled ALT-A {sci(ipd['ALT-A']['C'])} +/- {sci(ipd['ALT-A']['sigma_cons'])} per recorded saturated excess"
reproduce:
  command: "See attached code bundle and run_all.sh. Inventory re-lists the public 1026 L2 bucket and confirms the single frozen exposure from its wcs header; planted validation, pass A (intra-detector) and pass B (inter-detector) fetch each _cal.asdf by HTTP range reads (remote ASDF and full-download fallbacks, fallback file deleted after parsing), gate on machine load (wait at >=40, never start at >=48), 1 worker, and rebuild the aggregate npz tables and csv products, which are not attached because the scripts rebuild them from the public products. Single exposure: epoch controls NOT feasible and not claimed; detection uses cluster-parity consistency."
  files:
  - path: findings/code/{ID}/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/{ID}/RULES.md
    label: attached file RULES.md
  - path: findings/code/{ID}/xtlib.py
    label: attached file xtlib.py
  - path: findings/code/{ID}/calio.py
    label: attached file calio.py
  - path: findings/code/{ID}/00_inventory.py
    label: attached file 00_inventory.py
  - path: findings/code/{ID}/07_planted.py
    label: attached file 07_planted.py
  - path: findings/code/{ID}/11_passA_intra.py
    label: attached file 11_passA_intra.py
  - path: findings/code/{ID}/12_passB_inter.py
    label: attached file 12_passB_inter.py
  - path: findings/code/{ID}/13_analyze.py
    label: attached file 13_analyze.py
  - path: findings/code/{ID}/15_figs.py
    label: attached file 15_figs.py
  - path: findings/code/{ID}/16_make_entry.py
    label: attached file 16_make_entry.py
  - path: findings/code/{ID}/tables.txt
    label: attached tables bundle (pooled, per-pair, planted, inventory and aggressor tables)
---

"""
    open(OUT + "/" + ID + ".md", "w").write(fm + body)
    print("entry written", OUT + "/" + ID + ".md", "claim chars", len(claim), "short", len(short), flush=True)
    print("tables bytes", os.path.getsize(OUT + "/tables.txt"), flush=True)


if __name__ == "__main__":
    main()
