"""Final cut, fixed 2026-12-09 22:30 EST before any folded light curve of the batch was looked at.
Two changes at 22:58 EST after the first run, both recorded in the README:
  (a) the F4 depth ratio was raised from 2 to 4, because 6 control stars passed at 2 (their largest ratio was 3.05).
      The control count after this change is zero by construction and is no longer an independent estimate.
  (b) two VizieR sources were narrowed to the table that lists variables: Green+ 2023 table 2 and IJspeert+ 2021
      oba-cat list every star those authors analysed, so a match there says nothing.

Input: the outputs of run_funnel.sh and 11_assemble.py in the current directory.
A star of catalog.csv is kept only if
  F1  its TESS period equals the Gaia NSS period, or half or twice it, within 1 per cent;
  F2  it passed the difference-image test (already required by 11_assemble.py);
  F3  its second reduction is a SPOC-family light curve, or eclipses are measured in >= 2 TESS sectors;
  F4  the fold is box-like: box duration <= 0.15 of the period, and box depth >= SHAPE_MIN (4) x the 5-95 per cent range of the
      binned out-of-eclipse fold (the primary box, and the secondary box if its S/N >= 5, are masked +-1.25 durations).
      A sinusoid or an ellipsoidal curve has an out-of-box range comparable to its box depth and fails.
  F5  it is in none of: Kostov+ 2025 (ApJS 279, 50) tables 2, 3, 4 by TIC; and within 10 arcsec in none of the VizieR
      catalogues listed in VIZ below. A catalogue whose positive control fails is reported as a failed lookup.
The sign-flipped control stars that are uncatalogued and pass the light-curve vetting go through F1, F3, F4, F5 on
the sign-flipped light curves (they have no difference image), and the number left is reported.
Usage: 13_final.py   -> final_catalog.csv, final_counts.json, folds.npz
"""
import csv, json, sys, os, time, collections, importlib, numpy as np, requests
csv.field_size_limit(10**9)
UA = {"User-Agent": "python-requests (tess-eb-search)"}
VHOSTS = ["https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", "https://vizier.idia.ac.za/viz-bin/asu-tsv", "https://vizier.cds.unistra.fr/viz-bin/asu-tsv"]
VIZ = collections.OrderedDict([
    ("J/A+A/652/A120/eb-cat", "IJspeert+ 2021, TESS OBA-type eclipsing binaries"),
    ("J/MNRAS/522/29/table3", "Green+ 2023, selected ellipsoidal binary candidates in TESS"),
    ("J/AJ/156/241", "Heinze+ 2018, ATLAS variable stars"),
    ("J/ApJS/249/18", "Chen+ 2020, ZTF periodic variables"),
    ("J/ApJS/237/28", "Chen+ 2018, WISE periodic variables"),
    ("J/AJ/151/68", "Kirk+ 2016, Kepler eclipsing binaries"),
    ("J/ApJ/912/123", "Justesen & Albrecht 2021, TESS eclipsing binaries"),
    ("J/ApJS/258/16", "Prsa+ 2022, TESS eclipsing binaries"),
    ("J/ApJS/279/50", "Kostov+ 2025, TESS Ten Thousand (positional, in addition to the TIC match)"),
    ("II/366", "Jayasinghe+ ASAS-SN variables"),
    ("B/vsx/vsx", "AAVSO VSX as mirrored by VizieR"),
    ("I/358/veb", "Gaia DR3 vari_eclipsing_binary (Mowlavi+ 2023)"),
    ("J/ApJS/268/4", "Fetherolf+ 2023, stellar variability in TESS 2-min photometry"),
])
RAD = 10.0
SHAPE_MIN = 4.0

def F(r, k):
    try: return float(r[k])
    except Exception: return float("nan")

def viz(source, extra, tries=2):
    for h in VHOSTS:
        for i in range(tries):
            try:
                r = requests.get(h, params={"-source": source, **extra}, headers=UA, timeout=60)
                if r.status_code == 200 and "VizieR" in r.text[:200]:
                    if "#INFO\tError" in r.text: return "error", r.text
                    return "ok", r.text
            except Exception: pass
            time.sleep(1)
    return "error", ""

def nrows(txt):
    n = 0; lines = txt.split("\n")
    for i, l in enumerate(lines):
        if l.startswith("---"):
            j = i + 1
            while j < len(lines) and lines[j].strip() and not lines[j].startswith("#"): n += 1; j += 1
    return n

def jload(p):
    try: return json.load(open(p))
    except Exception: return {}
VC = jload("vizier_cone_cache.json")
def cone(source, ra, dec):
    k = "%s|%.5f|%.5f" % (source, ra, dec)
    if k not in VC:
        r = cone0(source, ra, dec)
        if r[0] != "ok": return r
        VC[k] = r
    return tuple(VC[k])
def cone0(source, ra, dec):
    st, txt = viz(source, {"-c": "%.6f %+.6f" % (ra, dec), "-c.rs": str(RAD), "-out.max": "5", "-out": "_r"})
    return (st, nrows(txt)) if st == "ok" else (st, 0)

def control_of(source):
    """Take one row of the catalogue and ask for it back by position."""
    st, txt = viz(source, {"-out.max": "1", "-out": "_RAJ2000,_DEJ2000", "-oc.form": "dec"})
    if st != "ok": return "failed: catalogue not served"
    rows = [l for l in txt.split("\n") if l and not l.startswith("#")]
    try:
        i = next(k for k, l in enumerate(rows) if l.startswith("---")); ra, dec = map(float, rows[i + 1].split("\t")[:2])
    except Exception: return "failed: no coordinates"
    st, n = cone(source, ra, dec)
    return "ok" if st == "ok" and n >= 1 else "failed: own row not returned"

def kostov():
    K = {}
    for t in ("table2", "table3", "table4"):
        s = set()
        for l in open(f"cats/kostov/viz_{t}.tsv"):
            p = l.split("\t")
            if len(p) > 2 and p[1].strip().isdigit(): s.add(str(int(p[1])))
        K[t] = s
    return K

def main():
    V = importlib.import_module("06_vet")
    samp = {r["tic"]: r for r in csv.DictReader(open("sample.csv")) if r["tic"]}
    prod = collections.defaultdict(list)
    cat = list(csv.DictReader(open("catalog.csv")))
    # control stars: uncatalogued, pass light-curve vetting, pass V5 where testable (same definition as 11_assemble.py)
    pc = {r["tic"]: r for r in csv.DictReader(open("pre_survivors_ctrl.csv"))}
    ctrl = []
    for r in csv.DictReader(open("known2_ctrl.csv")):
        if r["known2"] or r["lookup_errors"]: continue
        v = pc[r["tic"]]; sd, se = F(v, "spoc_depth"), F(v, "spoc_err")
        if (sd != sd) or (se > 0 and sd / se >= 5 and 0.5 <= sd / F(v, "depth") <= 2): ctrl.append(v)
    want = {c["tic"] for c in cat} | {v["tic"] for v in ctrl}
    for r in csv.DictReader(open("products.csv")):
        if r["tic"] in want and r["provenance"] == "QLP": prod[r["tic"]].append((int(r["sector"]), r["uri"]))
    sess = requests.Session(); folds = {}

    SC = jload("shape_cache.json")
    def shape(tic, P, t0, dur, depth, sec_snr, sec_phase, sign):
        key = ("c" if sign < 0 else "r") + tic
        if key not in SC:
            SC[key] = list(shape0(tic, P, t0, dur, depth, sec_snr, sec_phase, sign)); json.dump(SC, open("shape_cache.json", "w"))
        return SC[key]
    def shape0(tic, P, t0, dur, depth, sec_snr, sec_phase, sign):
        V.SIGN = sign
        t, y, sq, rng = V.load(sess, prod[tic], 24)
        ph = ((t - t0) / P + 0.5) % 1.0 - 0.5; w = dur / P
        nsec = sum(1 for (s, a, b) in rng if np.sum((np.abs(ph) < 0.4 * w) & (t >= a) & (t <= b)) >= 2)
        oot = np.abs(ph) > 1.25 * w
        if sec_snr >= 5 and sec_phase == sec_phase:
            d2 = (ph - sec_phase + 0.5) % 1.0 - 0.5; oot &= np.abs(d2) > 1.25 * w
        nb = 50; b = np.floor((ph + 0.5) * nb).astype(int).clip(0, nb - 1)
        med = [np.median(y[oot & (b == i)]) for i in range(nb) if np.sum(oot & (b == i)) >= 5]
        a = float(np.percentile(med, 95) - np.percentile(med, 5)) if len(med) >= 10 else float("nan")
        key = ("c" if sign < 0 else "r") + tic
        folds[key + "_ph"] = ph.astype("f4"); folds[key + "_y"] = (1e3 * y).astype("f4")
        return nsec, a, (depth / a if a > 0 else float("nan")), w

    out, C = [], collections.OrderedDict(rules_fixed="2026-12-09 22:30 EST; F4 ratio raised 2 -> 4 and two VizieR sources narrowed at 22:58 EST", shape_min=SHAPE_MIN, control_pass_F1_F3_F4_at_ratio_2=None)
    fails = collections.Counter()
    for c in cat:
        why = []
        if c["period_class"] == "differs from Gaia period": why.append("F1_period")
        nsec, a, ratio, w = shape(c["tic"], float(c["tess_period_d"]), float(c["tess_t0_btjd"]), float(c["box_duration_h"]) / 24, 1e-3 * float(c["depth_ppt"]),
                                  float(c["secondary_snr"]), float(c["secondary_phase"]), 1.0)
        if not (c["second_reduction"].startswith("SPOC") or nsec >= 2): why.append("F3_independent")
        if not (w <= 0.15 and ratio >= SHAPE_MIN): why.append("F4_shape")
        c.update(n_sectors_with_eclipse=nsec, out_of_eclipse_range_ppt="%.3f" % (1e3 * a), shape_ratio="%.2f" % ratio, duty_cycle="%.4f" % w, final_drop="|".join(why))
        fails.update(why); out.append(c)
    C["input"] = len(cat); C["fail_counts_F1_F3_F4"] = dict(fails); C["pass_F1_F3_F4"] = sum(1 for c in out if not c["final_drop"])
    cres = []
    for v in ctrl:
        s = samp[v["tic"]]; q = F(v, "P") / float(s["period"]); why = []
        if not any(abs(q - m) < 0.01 * m for m in (1, 0.5, 2)): why.append("F1_period")
        nsec, a, ratio, w = shape(v["tic"], F(v, "P"), F(v, "t0"), F(v, "dur"), F(v, "depth"), F(v, "sec_snr"), F(v, "sec_phase"), -1.0)
        if not (F(v, "spoc_depth") == F(v, "spoc_depth") or nsec >= 2): why.append("F3_independent")
        if not (w <= 0.15 and ratio >= SHAPE_MIN): why.append("F4_shape")
        cres.append(dict(tic=v["tic"], ra=s["ra"], dec=s["dec"], P=v["P"], period_ratio="%.4f" % q, depth_ppt="%.3f" % (1e3 * F(v, "depth")), n_sectors=nsec, shape_ratio="%.2f" % ratio, duty_cycle="%.4f" % w, final_drop="|".join(why)))
    V.SIGN = 1.0
    C["control_input"] = len(ctrl); C["control_fail_counts_F1_F3_F4"] = dict(collections.Counter(x for r in cres for x in r["final_drop"].split("|") if x))
    C["control_pass_F1_F3_F4"] = sum(1 for r in cres if not r["final_drop"])
    C["control_pass_F1_F3_F4_at_ratio_2"] = sum(1 for r in cres if "F1" not in r["final_drop"] and "F3" not in r["final_drop"] and float(r["shape_ratio"]) >= 2.0 and float(r["duty_cycle"]) <= 0.15)
    C["control_max_shape_ratio_passing_F1_F3"] = max([float(r["shape_ratio"]) for r in cres if "F1" not in r["final_drop"] and "F3" not in r["final_drop"]] or [0])
    C["real_pass_F1_F3_F4_at_ratio_2"] = sum(1 for c in out if "F1" not in c["final_drop"] and "F3" not in c["final_drop"] and float(c["shape_ratio"]) >= 2.0 and float(c["duty_cycle"]) <= 0.15)
    # ---- F5: prior catalogues ----
    K = kostov(); C["kostov_rows"] = {t: len(s) for t, s in K.items()}
    pz = [str(int(r["tic"] if "tic" in r else r.get("TIC", 0))) for r in csv.DictReader(open("cats/prizmic/x/tables/table1_new_ebs.csv"))] if os.path.exists("cats/prizmic/x/tables/table1_new_ebs.csv") else []
    C["kostov_positive_control"] = "%d of %d Prizmic 2026 stars (drawn from Kostov table 2) found in table 2" % (sum(1 for x in pz if x in K["table2"]), len(pz))
    C["kostov_all_85_input_matches"] = {t: sum(1 for c in cat if c["tic"] in s) for t, s in K.items()}
    ctl = {}
    for src in VIZ: ctl[src] = control_of(src); time.sleep(0.5)
    C["vizier_controls"] = ctl
    good = [s for s in VIZ if ctl[s] == "ok"]
    def f5(tic, ra, dec):
        hit = ["Kostov2025_" + t for t, s in K.items() if tic in s]; err = []
        for src in good:
            st, n = cone(src, ra, dec); time.sleep(0.25)
            if st != "ok": err.append(src)
            elif n: hit.append(src)
        return hit, err
    for c in out:
        c["kostov2025"] = "|".join(t for t, s in K.items() if c["tic"] in s) or "none"
        if c["final_drop"]: c["prior_catalogues"] = ""; c["prior_lookup_errors"] = ""; continue
        hit, err = f5(c["tic"], float(c["ra_deg"]), float(c["dec_deg"]))
        c["prior_catalogues"] = "|".join(hit); c["prior_lookup_errors"] = "|".join(err)
        if hit: c["final_drop"] = "F5_catalogued"
        elif err: c["final_drop"] = "F5_lookup_error"
    for r in cres:
        if r["final_drop"]: continue
        hit, err = f5(r["tic"], float(r["ra"]), float(r["dec"]))
        r["prior_catalogues"] = "|".join(hit)
        if hit: r["final_drop"] = "F5_catalogued"
        elif err: r["final_drop"] = "F5_lookup_error"
    C["F5_dropped"] = dict(collections.Counter(h for c in out if c["final_drop"] == "F5_catalogued" for h in c["prior_catalogues"].split("|")))
    C["F5_lookup_errors"] = sum(1 for c in out if c["final_drop"] == "F5_lookup_error")
    fin = [c for c in out if not c["final_drop"]]
    C["final"] = len(fin); C["control_final"] = sum(1 for r in cres if not r["final_drop"])
    C["final_by_period_class"] = dict(collections.Counter(c["period_class"] for c in fin))
    C["final_by_nss_type"] = dict(collections.Counter(c["nss_solution_type"] for c in fin))
    C["final_second_reduction"] = dict(collections.Counter(c["second_reduction"] for c in fin))
    C["final_min_shape_ratio"] = min([float(c["shape_ratio"]) for c in fin] or [0])
    C["final_with_secondary_snr_ge_5"] = sum(1 for c in fin if float(c["secondary_snr"]) >= 5)
    for name, rows in (("final_catalog.csv", fin), ("final_all_with_reasons.csv", out), ("final_control.csv", cres)):
        if rows:
            keys = list(collections.OrderedDict((k, 1) for r in rows for k in r))
            w = csv.DictWriter(open(name, "w"), fieldnames=keys, restval=""); w.writeheader(); w.writerows(rows)
    json.dump(C, open("final_counts.json", "w"), indent=1); json.dump(VC, open("vizier_cone_cache.json", "w"))
    if os.path.exists("folds.npz"):
        Z = np.load("folds.npz"); folds = {**{k: Z[k] for k in Z.files}, **folds}
    np.savez_compressed("folds.npz", **folds)
    print(json.dumps(C, indent=1))

if __name__ == "__main__":
    main()
