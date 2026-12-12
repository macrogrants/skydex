"""Track 1, other public Roman WFI fields: Gaia DR3 test of every classical Trapezium-catalogue system (Abt & Corbally
2000; Salukvadze) that lies inside a calibrated Roman detector image of the public release (from 13_other_fields_coverage.py).

For each system: the WDS entry at that position gives the components (same reconstruction as in the Carina image),
Gaia DR3 is downloaded in a 4' cone, components are matched within 1.5", and the Step-2 tests of RULES.md are applied
unchanged (non-Carina systems: d = 1/mean parallax, d_6 <= 30,000 AU; no 15" limit; same chi2, isolation and P_false).

Inputs : work/trapezium/other_fields/coverage.csv
Outputs: work/trapezium/queries/other_fields/* (raw), deliverables/track1_other_fields.csv, track1_other_fields_matches.csv,
         work/trapezium/other_fields/tests.parquet, work/trapezium/other_fields/gaia_<WDS>.parquet
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/14_other_fields_test.py
         planned-survey mode: ... 14_other_fields_test.py work/trapezium/survey/coverage.csv track1_survey_footprints survey_systems survey
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wdslib import *
import qlog, vz

# optional arguments: coverage csv, output stem (in deliverables/), raw-query sub-directory, work sub-directory
COV = sys.argv[1] if len(sys.argv) > 1 else os.path.join(W, "other_fields", "coverage.csv")
STEM = sys.argv[2] if len(sys.argv) > 2 else "track1_other_fields"
QSUB = sys.argv[3] if len(sys.argv) > 3 else "other_fields"
OD = os.path.join(W, sys.argv[4] if len(sys.argv) > 4 else "other_fields")
cov = pd.read_csv(COV)
if "n_covering_detector_exposures" in cov:
    cov = cov[cov.n_covering_detector_exposures > 0].reset_index(drop=True)
SURVEY = "status" in cov          # planned-survey mode (22_survey_footprints.py): no Roman image exists
cols = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "02_gaia_download.py")).read().split('cols = """')[1].split('"""')[0]
cols = " ".join(cols.split())
os.makedirs(os.path.join(qlog.QDIR, QSUB), exist_ok=True)
done = {}; out = []; allm = []; alltests = []
for r in cov.itertuples():
    tag = r.name.replace(" ", "_").replace("=", "").replace("&", "").replace("/", "_").replace("+", "p")
    rad = 180.0 if r.cat.startswith("Salukvadze") else 60.0
    t, info, p = vz.cone("B/wds", r.ra, r.dec, rad, QSUB + "/wds_%s" % tag)
    w = t.get("B/wds/wds", pd.DataFrame())
    if SURVEY:
        base = dict(catalogue=r.cat, catalogue_name=r.name, cat_ra=r.ra, cat_dec=r.dec, label="planned survey footprint with no Roman image",
                    footprint_status=r.status, surveys=r.surveys, regions=r.regions)
    else:
        base = dict(catalogue=r.cat, catalogue_name=r.name, cat_ra=r.ra, cat_dec=r.dec, roman_programs=r.progs_near, roman_filters=r.filters,
                    n_covering_detector_exposures=r.n_covering_detector_exposures, edge_margin_arcsec=r.max_edge_margin_arcsec, example_cal_key=r.example_cal_key)
    if not len(w):
        out.append(dict(base, WDS="", verdict="no WDS entry within %g\" of the catalogue position" % rad)); continue
    w = prep_wds(w)
    w["_r"] = pd.to_numeric(w["_r"], errors="coerce")
    g = w.groupby("WDS").agg(n=("Comp", "size"), rmin=("_r", "min")).reset_index().sort_values(["n", "rmin"], ascending=[False, True])
    wid = g.WDS.iloc[0] if r.cat.startswith("Salukvadze") else w.sort_values("_r").WDS.iloc[0]
    base["WDS"] = wid; base["wds_match_sep_arcsec"] = float(w[w.WDS == wid]._r.min())
    base["wds_systems_in_cone"] = "; ".join("%s (%d rows, %.0f\")" % (a, b, c) for a, b, c in zip(g.WDS, g.n, g.rmin))
    if wid in done:
        out.append(dict(base, verdict="same WDS system as %s (see that row)" % done[wid])); continue
    done[wid] = r.name
    # all rows of that WDS system (the cone may have cut some): query by designation
    pall = qlog.http_get(vz.HOSTS[0], QSUB + "/wds_system_%s" % wid, "tsv", params={"-source": "B/wds/wds", "WDS": wid, "-out.all": "1", "-out.max": "200", "-out.add": "_RAJ2000,_DEJ2000"},
                         count=lambda t_: sum(len(v) for v in vz.parse_tsv(t_)[0].values()))
    ws = prep_wds(vz.parse_tsv(open(pall, errors="replace").read())[0]["B/wds/wds"])
    pra, pde = float(ws._RAJ2000.iloc[0]), float(ws._DEJ2000.iloc[0])
    q = "SELECT %s FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.5f))" % (cols, pra, pde, 4 / 60.0)
    try:
        gp = qlog.tap_sync(qlog.GAIA_TAP, q, QSUB + "/gaia_cone_%s" % wid, maxrec=200000) if SURVEY else qlog.tap_async(qlog.GAIA_TAP, q, QSUB + "/gaia_cone_%s" % wid, maxrec=200000)
    except Exception as ex:
        print("sync cone failed, using async:", repr(ex)[:100], flush=True)
        gp = qlog.tap_async(qlog.GAIA_TAP, q, QSUB + "/gaia_cone_%s_async" % wid, maxrec=200000)
    gd = pd.read_csv(gp); gd.to_parquet(os.path.join(OD, "gaia_%s.parquet" % wid))
    cat = Cat(gd, tangent=(pra, pde)); cat.trees()
    sd = build_system(cat, wid, ws)
    for m in sd["matches"]: m["catalogue_name"] = r.name
    allm += sd["matches"]
    tests = test_sets(wid, sd)
    base.update(pairs=sd["pairs"], leaf_components=",".join(sd["leaf"]), n_leaf=len(sd["leaf"]), top_components=",".join(sd["top"]), n_top=len(sd["top"]), n_gaia_in_4arcmin=len(gd))
    if not tests:
        out.append(dict(base, verdict="not a catalogued quadruple: WDS lists %d component(s)" % len(sd["leaf"]))); continue
    Tt = run_tests(cat, tests)
    Tt["catalogue_name"] = r.name
    alltests.append(Tt)
    # deliverable rows: every catalogued-quadruple test, the classical A,B,C,D set, and every 4-subset that passes;
    # the remaining informational 4-subsets are summarised by counts (all of them are in other_fields/tests.parquet and
    # deliverables/track1_other_fields_all_subsets.csv.gz)
    info = Tt[Tt.kind.str.startswith("informational")]
    counts = ""
    if len(info):
        ti = info[info.testable]
        counts = "%d four-subsets of the %d top-level components with their own Gaia source: %d have four 5/6-parameter solutions, %d of those pass G2+G3, %d also pass K1, %d pass every test" % (
            len(info), len(sd.get("top_usable", [])), int(ti.all_s1.sum()), int((ti.all_s1 & ti.pass_G2 & ti.pass_G3).sum()),
            int((ti.all_s1 & ti.pass_G2 & ti.pass_G3 & ti.pass_K1).sum()), int((ti.verdict == "CONFIRMED").sum()))
    for x in Tt.itertuples():
        if not (x.kind == "catalogued quadruple" or x.components == "A,B,C,D" or x.verdict == "CONFIRMED"): continue
        rec = dict(base, kind=x.kind, components=x.components, gaia_source_ids=x.gaia_source_ids, verdict=x.verdict if x.kind == "catalogued quadruple" else
                   ("passes every Step-2 test (subset of a system with more than four catalogued components; not a catalogued quadruple)" if x.verdict == "CONFIRMED" else x.verdict),
                   failed_criteria=x.failed_criteria, subset_counts=counts)
        for k in ("d1", "d6", "ratio", "r21", "dpc", "chi2", "p_chi2", "pbar", "N_iso", "N_ann", "P3", "tier", "hull_triangle", "procrustes", "min_poe", "max_ruwe", "Gbright", "Gfaint"):
            rec[k] = getattr(x, k, np.nan) if x.testable else np.nan
        out.append(rec)
    if len(info) and not ((Tt.components == "A,B,C,D") | (Tt.verdict == "CONFIRMED")).any():
        out.append(dict(base, kind=info.kind.iloc[0], verdict="no 4-subset passes", subset_counts=counts))
    print(r.name, "->", wid, counts, [(x.kind[:22], x.components, x.verdict, x.failed_criteria) for x in Tt.itertuples()][:3], flush=True)
O = pd.DataFrame(out)
O.to_csv(os.path.join(DELIV, STEM + ".csv"), index=False)
pd.DataFrame(allm).to_csv(os.path.join(DELIV, STEM + "_matches.csv"), index=False)
if alltests:
    A = pd.concat(alltests, ignore_index=True)
    A.to_parquet(os.path.join(OD, "tests.parquet"))
    A.to_csv(os.path.join(DELIV, STEM + "_all_subsets.csv.gz"), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 150)
print(O[["catalogue_name", "WDS", "components", "verdict", "failed_criteria"]].to_string())
print(O.drop_duplicates("WDS")[["WDS", "subset_counts"]].to_string() if "subset_counts" in O else "")
