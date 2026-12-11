"""Build the draft Skydex entry, plot-series JSON and small tables from work/exobelt/summary/.
Run from the project root:  .venv/bin/python skydex/exobelt/clarke-exobelt-opacity-limits/make_entry.py
"""
import os, json, shutil
import numpy as np, pandas as pd, yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
S = os.path.join(ROOT, "work", "exobelt", "summary")
ID = "clarke-exobelt-opacity-limits-kepler-tess"
L = pd.read_csv(os.path.join(S, "limits.csv")); P = pd.read_csv(os.path.join(S, "planets.csv")); K = pd.read_csv(os.path.join(S, "limits_key_radii.csv"))
I = pd.read_csv(os.path.join(S, "injections.csv"))
for f in ("limits.csv", "limits_key_radii.csv", "planets.csv", "injections.csv", "geometry_sensitivity.csv", "followup_variants.csv", "ring_vs_belt.csv",
          "limits_vs_radius.png", "z_real_vs_controls.png", "top_residuals.png"):
    shutil.copy(os.path.join(S, f), os.path.join(HERE, f))
shutil.copy(os.path.join(ROOT, "work", "exobelt", "targets", "targets.csv"), os.path.join(HERE, "targets.csv"))

V = L[L.limit_valid]
n_searched = L.planet.nunique(); n_valid_pl = V.planet.nunique()
grp = {"a_kepler_sc": "Kepler short cadence, giant planets", "b_tess": "TESS 2-minute, giant planets", "c_hz_small": "Small planets in or near the habitable zone"}
col = {"a_kepler_sc": "#257de0", "b_tess": "#f47230", "c_hz_small": "#00b894"}
series = []
for g in grp:
    pts = [[round(float(r.r_Rp), 3), round(float(np.log10(r.UL95)), 3)] for r in V[V.group == g].sort_values("r_Rp").itertuples()]
    series.append({"label": grp[g], "color": col[g], "style": "points", "points": pts})
plot = {"mode": "scatter", "x_label": "Belt radius (planet radii)", "y_label": "log10 of the 95 % upper limit on face-on belt opacity", "x_log": True, "y_ref": -4,
        "legend_pos": "top-right", "series": series}
json.dump(plot, open(os.path.join(HERE, "plot_series.json"), "w"), indent=1)


def med(g, c):
    x = K[K.group == g][c].dropna(); return (x.median(), x.min(), x.max(), len(x))
stats = {g: {c: med(g, c) for c in ("UL95_6.6Rp", "UL95_0.49rH", "UL95_rmax")} for g in grp}
zr = L.z.values
n_below = V[V.UL95 < 1e-4].planet.nunique(); n_below_st = V[(V.UL95 < 1e-4) & V.prograde_stable].planet.nunique()
inj_v = L[["planet", "tier", "r_Rp", "limit_valid"]].merge(I, on=["planet", "tier"], suffixes=("", "_i")); inj_v = inj_v[np.isclose(inj_v.r_Rp, inj_v.r_Rp_i)]
iv = inj_v[inj_v.limit_valid].groupby("level_sigma")[["n", "n_recovered"]].sum(); ia = inj_v.groupby("level_sigma")[["n", "n_recovered"]].sum()
print("searched", n_searched, "with a valid limit", n_valid_pl, "real z n", zr.size, "max |z|", np.abs(zr).max(), "below 1e-4:", n_below, "stable:", n_below_st)
print("best", V.loc[V.UL95.idxmin(), ["planet", "r_Rp", "UL95", "prograde_stable"]].to_dict())
print("best stable", V[V.prograde_stable].loc[V[V.prograde_stable].UL95.idxmin(), ["planet", "r_Rp", "UL95"]].to_dict())
for g in grp: print(g, {c: tuple(float("%.3g" % v) for v in s) for c, s in stats[g].items()})
print(iv, ia)


def f(x): return "%.1e" % x
a, b, c = stats["a_kepler_sc"], stats["b_tess"], stats["c_hz_small"]
fm = {
    "id": ID,
    "name": "Clarke exobelt opacity limits for %d transiting planets" % n_valid_pl,
    "batch_count": int(n_valid_pl),
    "short_description": "No satellite-belt shoulders around %d Kepler and TESS planets; belt opacity limits from 3e-5 to 4e-2" % n_searched,
    "claim": ("A search of Kepler and TESS transit light curves of %d planets for the pre-ingress and post-egress absorption of a geosynchronous satellite belt "
              "(Socas-Navarro 2018) finds none above 3 sigma (316 planet-radius tests against 24 shifted-phase controls each) and sets 95 %% upper limits on the "
              "face-on belt opacity for %d of them: %s to %s at 6.6 planet radii for the giant planets, about 1e-2 to 4e-2 there for small planets near the "
              "habitable zone, and down to %s for the largest belts." % (n_searched, n_valid_pl, f(min(a["UL95_6.6Rp"][1], b["UL95_6.6Rp"][1])), f(max(a["UL95_6.6Rp"][2], b["UL95_6.6Rp"][2])), f(V.UL95.min()))),
    "claim_type": "null-result",
    "status": "candidate",
    "kind": "technosignature-null-result",
    "moving": False,
    "discoverer": "@pmcao, Anna Cao, Alex Cao",
    "discovered_date": "2026-12-11",
    "viewer": "data-plot",
    "identifiers": sorted(V.planet.unique().tolist()),
    "summary_rows": [
        {"label": "planets searched", "value": "%d (limits for %d)" % (n_searched, n_valid_pl), "dim": "10 Kepler short cadence, 7 TESS 2-minute, 12 small planets near the habitable zone; 3 more dropped"},
        {"label": "belt detections", "value": "none", "dim": "largest |z| = %.1f in 316 tests; threshold 4; controls: 5 of 7566 at z >= 4" % np.abs(zr).max()},
        {"label": "limit at 6.6 planet radii, giants", "value": "%s to %s" % (f(min(a["UL95_6.6Rp"][1], b["UL95_6.6Rp"][1])), f(max(a["UL95_6.6Rp"][2], b["UL95_6.6Rp"][2]))), "dim": "95 %, belt half-angle 15 deg; 17 planets"},
        {"label": "limit at 6.6 planet radii, small", "value": "%s to %s" % (f(c["UL95_6.6Rp"][1]), f(c["UL95_6.6Rp"][2])), "dim": "%d of 12 planets; no constraint for the rest" % c["UL95_6.6Rp"][3]},
        {"label": "limit at half the Hill radius", "value": "%s to %s" % (f(K["UL95_0.49rH"].min()), f(K["UL95_0.49rH"].max())), "dim": "largest prograde-stable belt; %d planets" % K["UL95_0.49rH"].notna().sum()},
        {"label": "comparison", "value": "Earth today 3e-13", "dim": "Socas-Navarro threshold 1e-4; Sallmen et al. about 1e-2"},
    ],
    "viewer_data": {"export_pill": "No Clarke exobelts; opacity limits for %d planets" % n_valid_pl, "plot": plot},
    "reproduce": {
        "command": "sh findings/code/%s/run_all.sh" % ID,
        "files": [{"path": "findings/code/%s/%s" % (ID, p), "label": lab} for p, lab in (
            ("METHOD_2026-12-11.md", "Model equations, cuts and pass/fail rules, with dated amendments"),
            ("beltmodel.py", "Planet and belt transit models"), ("pipeline.py", "Windows, masked detrending, planet fit, belt statistic"),
            ("01_targets.py", "Target ranking and dynamical radius range"), ("02_fetch.py", "Light-curve download from the public STScI bucket"),
            ("03_run.py", "Real transits, shifted-phase controls, injections"), ("04_summary.py", "z-scores, limits, figures"), ("05_followup.py", "Geometry sensitivity, independent reductions, ring comparison"),
            ("run_all.sh", "Commands in order"), ("limits.csv", "Every planet, tier and radius: statistic, controls, injection response, limit"),
            ("limits_key_radii.csv", "Per-planet limits at 6.6 planet radii, half the Hill radius and the largest radius"), ("planets.csv", "Per-planet data and fit summary"),
            ("injections.csv", "Injection and recovery"), ("targets.csv", "Target list with Hill and Roche radii"))],
        "repo": None,
        "data_inputs": "Kepler short- and long-cadence and TESS 2-minute PDCSAP light curves from the public STScI bucket (stpubdata: kepler/public/lightcurves, tess/public/tid); NASA Exoplanet Archive pscomppars and keplernames via TAP, queried 2026-12-11",
    },
    "credit": {
        "observed_by": "NASA Kepler mission (Kepler Science Operations Center light curves) and NASA TESS mission (SPOC 2-minute light curves, MIT/NASA Ames); archived at the Mikulski Archive for Space Telescopes (MAST) at STScI; planet parameters from the NASA Exoplanet Archive (Caltech/IPAC)",
        "measured_by": "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products",
        "found_by": "@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)",
    },
    "data": {"survey": "Kepler (prime mission, short and long cadence); TESS (2-minute cadence, sectors available on 2026-12-11)",
             "release": "Kepler DR25 light curves; TESS SPOC light curves as served by MAST on 2026-12-11",
             "usage_rules": "Public NASA mission data, no proprietary period; cite the missions, MAST and the NASA Exoplanet Archive"},
    "known_check": {"date": "2026-12-11",
                    "sources": ["Papers citing Socas-Navarro (2018, ApJ 855, 110) and Sallmen et al. (2019, AJ 158, 258), listed through OpenAlex (33 and 14 papers)", "arXiv listing search for 'exobelt' and 'Clarke belt'",
                                "Web search for Clarke exobelt searches or limits in Kepler, K2, TESS, CHEOPS, HST or JWST data",
                                "Ring searches read for overlap: Heising et al. 2015, Aizawa et al. 2018, Umetani et al. 2025",
                                "Skydex index (commit 50672b5, 390 findings): position match of all targets and keyword search"],
                    "result": "No published search or limit for Clarke exobelts in any transit data set was found; the two theory papers contain simulations only. Flat-ring searches have covered 8 of the Kepler targets (Aizawa et al. 2018) and 4 of the TESS targets (Umetani et al. 2025), with no ring found. Skydex has infrared and radio technosignature nulls for six of the host stars, none about transit shoulders. ADS full-text search was not run (needs a token); VizieR was unreachable."},
    "reported_to": "not yet",
}
body = open(os.path.join(HERE, "body.md")).read()
open(os.path.join(HERE, ID + ".md"), "w").write("---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=120) + "---\n\n" + body)
print("wrote", ID + ".md", os.path.getsize(os.path.join(HERE, ID + ".md")), "bytes")
