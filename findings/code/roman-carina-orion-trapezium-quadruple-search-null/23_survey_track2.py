"""Priority-2 fallback, Track 2: blind quartet search in the single-pointing "Deep+Spec" fixed targets of the planned
Roman Galactic Plane Survey (program 1430).  NO Roman image exists for these fields: every result is labelled
"planned survey footprint with no Roman image".  Rules: work/trapezium/RULES.md, amendment 4(b).

Modes
  search            download Gaia DR3 (cone 840") per field, run the cut flow, write the tables
  controls C2|C3 N  N control realisations per field (appended to work/trapezium/survey/controls_<C>.json)
  summary           deliverables/track2_survey_footprints.md / .csv (cut flow, controls, survivors or nearest misses)

Inputs : work/trapezium/survey/tiles.csv (22_survey_footprints.py), deliverables/roman_release_wcs.json
Outputs: work/trapezium/survey/gaia_<field>.parquet, survey/search_<field>.parquet, survey/search_cutflow.json,
         survey/controls_<C>.json, deliverables/track2_survey_footprints.md/.csv, track2_survey_footprints_cutflow_controls.csv,
         deliverables/plates/track2_survey_<name>_gaia_chart.png and _diagnostics.png, work/trapezium/audit_targets_survey.json
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/23_survey_track2.py search
"""
import os, sys, json, time, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quartets import *
import qlog

SD = os.path.join(W, "survey"); os.makedirs(SD, exist_ok=True); os.makedirs(os.path.join(qlog.QDIR, "survey_gaia"), exist_ok=True)
R_DISC = 600.0; R_CONE = 840.0
LABEL = "planned survey footprint with no Roman image"
COLS = ("source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error, pmra, pmra_error, pmdec, pmdec_error, "
        "parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, astrometric_params_solved, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, "
        "bp_rp, radial_velocity, radial_velocity_error, non_single_star, duplicated_source")


class Disc:
    """Search region: disc of radius r arcsec about the tangent point."""
    def __init__(self, r): self.r = r
    def contains_xy(self, X, Y): return np.hypot(np.asarray(X, float), np.asarray(Y, float)) <= self.r


def fields():
    T = pd.read_csv(os.path.join(SD, "tiles.csv"))
    T = T[(T.prog == 1430) & (T.kind == "fixed target") & T.region.str.startswith("Deep+Spec")].reset_index(drop=True)
    w = load_wcs(); out = []
    for r in T.itertuples():
        x, y = w.world2pix(r.ra, r.dec)
        in_release = bool(0 <= x < NX and 0 <= y < NY)
        out.append(dict(name=r.region, tag=re.sub(r"[^A-Za-z0-9]+", "_", r.region), ra=float(r.ra), dec=float(r.dec), in_carina_release_image=in_release))
    return out


def load(f):
    q = ("SELECT %s FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f))" % (COLS, f["ra"], f["dec"], R_CONE / 3600.0))
    p = qlog.tap_async(qlog.GAIA_TAP, q, "survey_gaia/gaia_cone_%s" % f["tag"])
    g = pd.read_csv(p)
    if len(g) == 50000:      # the service's default row limit truncated the first download: repeat with an explicit MAXREC (both responses are kept)
        g = pd.read_csv(qlog.tap_async(qlog.GAIA_TAP, q, "survey_gaia/gaia_cone_%s_full" % f["tag"], maxrec=2000000))
    return Cat(g, tangent=(f["ra"], f["dec"]), fp=Disc(R_DISC))


def run(cat):
    cf, T = search(cat, return_table=True)
    if len(T):
        T = T[T.nrelaxed == 0].reset_index(drop=True)
    n = lambda c: int(T[c].sum()) if len(T) else 0
    cf2 = {k: cf[k] for k in ("G0_cliques_in_image", "G1_d1>=0.7", "G2_tierP", "G2_tierS", "G2_any_tier", "G3_size", "K1_chi2")}
    cf2.update(K1_no_relaxed=int(len(T)), I1_isolated=n("pass_I1"), FINAL=n("pass_F1"), FINALb=n("pass_F1b"))
    return cf2, T


def gaia_chart(cat, idx, out, title, dpc, half=30.0):
    """Schematic chart from the Gaia DR3 catalogue (NOT an image): every Gaia source in the field as a dot scaled by G,
    the four members labelled A-D with proper-motion vectors relative to the group mean, N/E compass, arcsec and AU bars."""
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cx, cy = cat.X[idx].mean(), cat.Y[idx].mean()
    m = (np.abs(cat.X - cx) < half) & (np.abs(cat.Y - cy) < half)
    fig, ax = plt.subplots(figsize=(7.2, 7.6), dpi=200)
    sz = np.clip(21.5 - np.nan_to_num(cat.G[m], nan=21.0), 0.6, None) ** 2.2 * 1.6
    ax.scatter(cat.X[m] - cx, cat.Y[m] - cy, s=sz, c="k", lw=0)
    mu = np.array([cat.pmra[idx].mean(), cat.pmdec[idx].mean()]); k = 6.0        # arcsec on the chart per mas/yr
    for n_, i in enumerate(idx):
        x, y = cat.X[i] - cx, cat.Y[i] - cy
        ax.scatter([x], [y], s=260, facecolors="none", edgecolors="#0aa", lw=1.6)
        ax.annotate("", xy=(x + k * (cat.pmra[i] - mu[0]), y + k * (cat.pmdec[i] - mu[1])), xytext=(x, y), arrowprops=dict(arrowstyle="-|>", color="#d49b00", lw=1.8))
        ax.text(x - 2.2, y - 2.6, "ABCD"[n_], fontsize=14, fontweight="bold", color="#0aa")
    ax.set_xlim(half, -half); ax.set_ylim(-half, half); ax.set_aspect("equal")
    ax.set_xlabel("offset east of the centroid (arcsec); east is to the left"); ax.set_ylabel("offset north of the centroid (arcsec)")
    ox, oy = half - 14, half - 14          # compass origin; the x axis is inverted, so east (+x) points left
    ax.annotate("", xy=(ox, oy + 8), xytext=(ox, oy), arrowprops=dict(arrowstyle="-|>", color="k", lw=1.5)); ax.text(ox, oy + 9.2, "N", ha="center", fontsize=11)
    ax.annotate("", xy=(ox + 8, oy), xytext=(ox, oy), arrowprops=dict(arrowstyle="-|>", color="k", lw=1.5)); ax.text(ox + 9.2, oy, "E", va="center", ha="right", fontsize=11)
    au = 10000.0; L = au / dpc
    ax.plot([-half + 4 + 10, -half + 4], [-half + 4, -half + 4], "k-", lw=3); ax.text(-half + 9, -half + 5.2, '10"', ha="center", fontsize=10)
    ax.plot([-half + 4 + L, -half + 4], [-half + 10, -half + 10], "k-", lw=3); ax.text(-half + 4, -half + 11.2, "10,000 AU (d = %.0f pc)" % dpc, ha="right", fontsize=10)
    ax.annotate("", xy=(half - 22 - k * 0.5, -half + 4), xytext=(half - 22, -half + 4), arrowprops=dict(arrowstyle="-|>", color="#d49b00", lw=1.8))
    ax.text(half - 23.5, -half + 5.5, "0.5 mas/yr (%.1f km/s)\nrelative to group mean" % (0.5 * 4.74047 * dpc / 1000.0), ha="center", fontsize=9, color="#a87b00")
    ax.set_title(title, fontsize=9.5)
    fig.tight_layout(); fig.savefig(out); plt.close(fig)


mode = sys.argv[1] if len(sys.argv) > 1 else "search"
F = [f for f in fields() if not f["in_carina_release_image"]]
if mode == "search":
    res = []
    for f in F:
        t0 = time.time(); cat = load(f)
        cf, T = run(cat)
        cf.update(field=f["name"], ra=f["ra"], dec=f["dec"], n_S0=int(cat.n), n_S1=int(cat.s1.sum()), n_S2_strict=int((cat.s2 & ~cat.relaxed).sum()), n_S2_in_disc=int((cat.s2 & cat.inb).sum()))
        T.to_parquet(os.path.join(SD, "search_%s.parquet" % f["tag"]))
        res.append(cf); json.dump(res, open(os.path.join(SD, "search_cutflow.json"), "w"), indent=1)
        print(f["name"], {k: v for k, v in cf.items() if k not in ("field", "ra", "dec")}, "%.0fs" % (time.time() - t0), flush=True)
    skipped = [f["name"] for f in fields() if f["in_carina_release_image"]]
    json.dump(dict(skipped_inside_carina_release_image=skipped), open(os.path.join(SD, "search_skipped.json"), "w"))
elif mode == "controls":
    which = sys.argv[2]; N = int(sys.argv[3])
    out = os.path.join(SD, "controls_%s.json" % which)
    res = json.load(open(out)) if os.path.exists(out) else []
    done = {(r["field"], r["seed"]) for r in res}
    for f in F:
        cat = load(f)
        for seed in range(1, N + 1):
            if (f["name"], seed) in done: continue
            rng = np.random.default_rng(1000 * {"C2": 2, "C3": 3}[which] + seed)
            c = control_shuffle(cat, rng, mag_bin=0.5, cell_arcsec=300.0) if which == "C2" else control_scramble(cat, rng)
            cf, T = run(c); cf.update(field=f["name"], seed=seed, control=which); res.append(cf)
        json.dump(res, open(out, "w"))
        print(which, f["name"], "done", flush=True)
elif mode == "summary":
    import tables, plates
    cfs = json.load(open(os.path.join(SD, "search_cutflow.json")))
    ctl = {c: (json.load(open(os.path.join(SD, "controls_%s.json" % c))) if os.path.exists(os.path.join(SD, "controls_%s.json" % c)) else []) for c in ("C2", "C3")}
    asum_p = os.path.join(W, "audit_summary_audit_targets_survey.json")
    asum = json.load(open(asum_p)) if os.path.exists(asum_p) else {}
    elb_p = os.path.join(W, "elbadry_check.json"); elb = json.load(open(elb_p)) if os.path.exists(elb_p) else {}
    for k, a in asum.items():
        fa = os.path.join(W, "audit_%s.json" % k)
        if os.path.exists(fa):
            for s_, sid in zip(a.get("star_simbad", []), json.load(open(fa))["source_ids"]): s_["source_id"] = sid
    STAGE = ["G0_cliques_in_image", "G1_d1>=0.7", "G2_any_tier", "G3_size", "K1_chi2", "K1_no_relaxed", "I1_isolated", "FINAL", "FINALb"]
    rows = []; targets = []; recs = []; near = []
    for f in F:
        cf = [c for c in cfs if c["field"] == f["name"]][0]
        row = dict(field=f["name"], label=LABEL, ra=f["ra"], dec=f["dec"], n_gaia_cone=cf["n_S0"], n_S2_in_disc=cf["n_S2_in_disc"])
        row.update({k: cf[k] for k in STAGE})
        for c in ("C2", "C3"):
            v = [r for r in ctl[c] if r["field"] == f["name"]]
            row["%s_n" % c] = len(v)
            for k in ("K1_no_relaxed", "I1_isolated", "FINAL", "FINALb"):
                row["%s_%s_mean" % (c, k)] = float(np.mean([r[k] for r in v])) if v else np.nan
            row["%s_frac_realisations_FINAL>=1" % c] = float(np.mean([r["FINAL"] >= 1 for r in v])) if v else np.nan
        rows.append(row)
        T = pd.read_parquet(os.path.join(SD, "search_%s.parquet" % f["tag"]))
        if not len(T): continue
        cat = load(f)
        gcsv = "survey_gaia/gaia_cone_%s%s.csv" % (f["tag"], "_full" if os.path.exists(os.path.join(qlog.QDIR, "survey_gaia/gaia_cone_%s_full.csv" % f["tag"])) else "")
        tables.setup(cat, asum, {}, pixfun_=lambda i: (np.nan, np.nan))
        for r in T.sort_values("P3").itertuples():
            idx = np.array([r.i0, r.i1, r.i2, r.i3])
            rc = float(np.hypot(r.cx, r.cy))
            if r.pass_F1:
                name = "T2-SURVEY-%d" % (len(recs) + 1)
                ex = dict(status="passes every Track 2 criterion of amendment 4(b). " + LABEL.upper() + " (field %s of program 1430; centroid %.0f\" from the APT position, search disc %.0f\")" % (f["name"], rc, R_DISC), audit_key=name, field=f["name"], label=LABEL)
                a = asum.get(name)
                if a:
                    eb = elb.get(name)
                    ebs = ("%d pair(s) within 30\", %d containing a member (CfA mirror)" % (eb["pairs_within_30arcsec"], len(eb["pairs_containing_a_member"]))) if eb and eb.get("status") == "checked" else (eb.get("status") if eb else "not checked")
                    mem = {k: v for k, v in a.get("membership_star", {}).items() if v not in (0, "0")}
                    par = sorted({"%s [%s]" % (p[0], p[1]) for s_ in a.get("star_simbad", []) for p in s_.get("parents", [])})
                    hr = []
                    fa = os.path.join(W, "audit_%s.json" % name)
                    if os.path.exists(fa):
                        aj = json.load(open(fa))
                        for st_ in "ABCD":
                            rr = aj["membership"].get("HuntReffert2023", {}).get("star%s3" % st_, {}).get("rows", [])
                            hr.append("%s: %s" % (st_, ", ".join("%s (prob. %.2f)" % (x["Name"].strip(), float(x["Prob"])) for x in rr) or "no row"))
                        sbc = ["%s [%s] at %.1f\"" % (x["main_id"], x["otype"], x["sep_arcsec"]) for x in aj["simbad"].get("centroid30", [])]
                        ex["simbad_cone"] = "; ".join(sbc)
                        # per-star answer derived from the 30" cone (all four stars lie inside it): nearest SIMBAD object to each star
                        per = []
                        for st_, sid_ in zip("ABCD", aj["source_ids"]):
                            i_ = int(np.flatnonzero(cat.sid == sid_)[0])
                            dd = [(float(angsep(cat.df.ra.values[i_], cat.df.dec.values[i_], x["ra"], x["dec"])), x["main_id"], x["otype"]) for x in aj["simbad"].get("centroid30", [])]
                            dd = [t_ for t_ in dd if t_[0] <= 3.0]
                            per.append("%s: %s" % (st_, ", ".join("%s [%s] at %.2f\"" % (t_[1], t_[2], t_[0]) for t_ in sorted(dd)) or "no SIMBAD object within 3\""))
                        ex["simbad_per_star_from_cone"] = "; ".join(per) if aj["simbad"].get("centroid30") else "not checked"
                    ex["hunt_reffert"] = "; ".join(hr)
                    ex["novelty"] = ("WDS rows within 30\" of the centroid: %s, within 3\" of a member: %s; MSC: %s; Abt & Corbally 2000: %s; Salukvadze (within 3'): %s; El-Badry+ 2021: %s; "
                                     "SIMBAD objects within 30\": %s (types %s); SIMBAD parents of the members: %s; membership/YSO catalogue rows within 3\" of a member: %s; Skydex: %s"
                                     % (a.get("WDS_30"), a.get("WDS_3"), a.get("MSC"), a.get("AbtCorbally"), a.get("Salukvadze"), ebs, a.get("simbad_in_30"),
                                        ", ".join(a.get("simbad_otypes_30", [])), (("; ".join(par) or ("not checked (SIMBAD hierarchy/identifier query not answered)" if any("not answered" in n_ for n_ in a.get("notes", [])) else "none"))),
                                        ", ".join("%s %s" % kv for kv in mem.items()) or "none", a.get("skydex")))
                    ex["novelty"] += "; Hunt & Reffert 2023 cluster assignment per star: %s; SIMBAD objects in the 30\" cone: %s; SIMBAD object nearest each star, from that cone (Gaia 2016.0 position against SIMBAD position): %s; per-star SIMBAD identifier queries: %s" % (
                        ex.get("hunt_reffert"), ex.get("simbad_cone") or "none or not checked", ex.get("simbad_per_star_from_cone"), "; ".join(sorted({i_ for s_ in a.get("star_simbad", []) for i_ in s_.get("ids", [])})) or "no SIMBAD object")
                else:
                    ex["novelty"] = "audit not run yet"
                q = tables.quartet_record(idx, name, ex); recs.append(q)
                targets.append(dict(name=name, source_ids=[int(s) for s in q["source_ids"]], gaia_csv=gcsv, tangent=[f["ra"], f["dec"]]))
                ii = np.array([int(np.flatnonzero(cat.sid == s)[0]) for s in q["source_ids"]])
                gaia_chart(cat, ii, os.path.join(DELIV, "plates", "track2_survey_%s_gaia_chart.png" % name),
                           "%s: chart of Gaia DR3 sources (dot size by G), NOT an image\n%s\nCircles: members; arrows: proper motion relative to the group mean" % (name, LABEL[0].upper() + LABEL[1:]), q["distance_pc"])
                plates.diagnostic_panel(cat, ii, os.path.join(DELIV, "plates", "track2_survey_%s_diagnostics.png" % name),
                                        "%s (%s): Gaia DR3 astrometry and CMD against stars within 2'" % (name, LABEL), q["distance_pc"])
            else:
                fl = []
                if r.N_iso > 0: fl.append("I1 (strict isolation): %d co-moving neighbour(s) within 2.5 R4" % r.N_iso)
                if not (r.P3 < 1e-3): fl.append("F1: P_false = %.2g >= 1e-3 (annulus count %d)" % (r.P3, r.N_ann))
                name = "NM-SURVEY-%d" % (len(near) + 1)
                near.append(tables.quartet_record(idx, name, dict(status="NEAR MISS - not a candidate. " + LABEL + " (field %s)" % f["name"], fails="; ".join(fl), field=f["name"], label=LABEL)))
    json.dump(targets, open(os.path.join(W, "audit_targets_survey.json"), "w"), indent=1)
    R = pd.DataFrame(rows); R.to_csv(os.path.join(DELIV, "track2_survey_footprints_cutflow_controls.csv"), index=False)
    tot = R[STAGE].sum()
    md = ["# Track 2, Priority-2 fallback: blind search in planned Roman Galactic Plane Survey deep fields", "",
          "**Every field here is a %s.** The fields are the single-pointing \"Deep+Spec\" fixed targets of program 1430 (positions from the public APT file); the search region is a disc of %.0f\" about each position "
          "(RULES.md amendment 4(b): roll, detector gaps and dithers are not modelled, so a star in the disc is not guaranteed to land on a detector). "
          "Quartets containing a relaxed-parallax star are not accepted. Controls: C2 (astrometry shuffled within 5' cells and 0.5-mag bins) and C3 (positions scrambled by 20\"-60\"), %s realisations per field; "
          "the control columns are means per realisation. No injections were run for these fields." % (LABEL, R_DISC, "/".join(str(int(R["%s_n" % c].max())) for c in ("C2", "C3"))), "",
          "| Field | Gaia sources (cone 840\") | S2 in disc | G0 | G1 | G2 | G3 | K1 | K1 (no relaxed star) | I1 | FINAL | C2 K1 | C2 FINAL | C3 K1 | C3 FINAL |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append("| %s | %d | %d | %s | %.2f | %.2f | %.2f | %.2f |" % (r["field"], r["n_gaia_cone"], r["n_S2_in_disc"], " | ".join(str(r[k]) for k in STAGE[:-1]), r["C2_K1_no_relaxed_mean"], r["C2_FINAL_mean"], r["C3_K1_no_relaxed_mean"], r["C3_FINAL_mean"]))
    md.append("| **all %d fields** | %d | %d | %s | %.2f | %.2f | %.2f | %.2f |" % (len(rows), R.n_gaia_cone.sum(), R.n_S2_in_disc.sum(), " | ".join(str(int(tot[k])) for k in STAGE[:-1]),
                                                                              R.C2_K1_no_relaxed_mean.sum(), R.C2_FINAL_mean.sum(), R.C3_K1_no_relaxed_mean.sum(), R.C3_FINAL_mean.sum()))
    # distribution of the summed FINAL count over the fields, per seed
    dist = {}
    for c in ("C2", "C3"):
        d = pd.DataFrame(ctl[c])
        if len(d):
            s = d.groupby("seed").FINAL.sum()
            dist[c] = dict(n=int(len(s)), mean=float(s.mean()), sd=float(s.std()), frac_ge1=float((s >= 1).mean()), max=int(s.max()))
    md += ["", "Summed over the fields, the number of control quartets that pass every cut, per realisation: " + "; ".join(
        "%s mean %.2f, sd %.2f, at least one in %.0f%% of %d realisations (max %d)" % (c, v["mean"], v["sd"], 100 * v["frac_ge1"], v["n"], v["max"]) for c, v in dist.items()) +
        ". Real data: %d." % int(tot["FINAL"]), "",
        "Coordinates are Gaia DR3 ICRS at epoch 2016.0. There is no Roman image, so no pixel coordinates (x_px, y_px are nan). Distance = 1/(mean parallax). Masses are approximate main-sequence values from Gaia "
        "photometry (code/trapezium/photom.py). RUWE >= 1.4 is marked (!). Passing means consistent with common distance and motion within the stated errors, not bound.", "",
        "## Quartets that pass every criterion (%d)" % len(recs), ""]
    if not recs: md.append("**None.**\n")
    for n_, q in enumerate(recs, 1): md.append(tables.md_quartet(q, n_))
    md += ["## Nearest misses (pass K1 with no relaxed star, fail isolation or the Poisson test): %d" % len(near), ""]
    if not near: md.append("**None.**\n")
    for n_, q in enumerate(near, 1): md.append(tables.md_quartet(q, n_))
    open(os.path.join(DELIV, "track2_survey_footprints.md"), "w").write("\n".join(md))
    tables.flat(recs + near).to_csv(os.path.join(DELIV, "track2_survey_footprints.csv"), index=False)
    json.dump(dict(control_sum_over_fields=dist, real_final=int(tot["FINAL"])), open(os.path.join(SD, "summary.json"), "w"), indent=1)
    print("survivors", [q["name"] for q in recs], "near misses", len(near), dist)
