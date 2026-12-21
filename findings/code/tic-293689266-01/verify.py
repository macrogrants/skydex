#!/usr/bin/env python3
"""Offline check of every number in findings/tic-293689266-01.md, from the small frozen files next to this script.

Needs only Python 3 and numpy. Run from the repository root:
    python3 findings/code/tic-293689266-01/verify.py
What it does:
  1. Derived values. summary.json holds every input value with its source (our result files or the independent review's)
     and, for derived values, the operation (half-width of an interval, x3 inflation, ppm to mmag, parallax to distance,
     ranges over TRICERATOPS variants, ...). Each operation is re-implemented here and recomputed.
  2. Every number in the text. Each number written in the entry is listed in summary.json with the value and format that
     produce it; each is re-formatted and compared. Then the entry text is scanned: every numeric token must be one of
     those, or part of a catalogue identifier, a date or time, a year, or a label such as "DR4" or "S98".
  3. Data. The plotted 10-min bins are re-binned from lc_windows.csv; the plotted model is compared with model_curve.csv;
     the Gaia DR4 radial-velocity semi-amplitudes at the transit period and phase are refitted from gaia_epoch_rv.csv and
     turned into the 3-sigma mass limits; the 2027 transit times are recomputed from the ephemeris (BJD_TDB as UTC);
     the coordinates and their epoch; the cutout size.
Not re-derived here (they need archives or long runs): the transit MCMC, the null ephemerides, the pixel fits,
TRICERATOPS, the plate photometry and the exofinder replay; their outputs are the values in summary.json.
Options (for the factory's own run): --summary FILE, --root DIR (where the text paths in the summary start),
--sources DIR (re-read every input value from the original result files). Exit code 0 if every check passes.
"""
import argparse, csv, datetime as dt, json, math, re, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--summary", default=str(HERE / "summary.json")); ap.add_argument("--root", default=None); ap.add_argument("--sources", default=None)
args = ap.parse_args()
S = json.load(open(args.summary, encoding="utf-8")); V = S["values"]
ROOT = Path(args.root) if args.root else HERE.parents[2]
fails = []; nchk = [0]


def ok(label, cond, detail=""):
    nchk[0] += 1
    if not cond: fails.append(label); print(f"  [FAIL] {label} {detail}")


def val(k): return V[k]["value"]


# ------------------------------------------------------------------ 1. derived values
def flat(xs):
    out = []
    for x in xs: out += list(x) if isinstance(x, list) else [x]
    return out

def op(name, xs, pattern=None):
    if name == "halfwidth": return (xs[0][2] - xs[0][0]) / 2
    if name in ("idx0", "idx1", "idx2"): return xs[0][int(name[-1])]
    if name == "mul": return xs[0] * xs[1]
    if name == "div": return xs[0] / xs[1]
    if name == "sub": return xs[0] - xs[1]
    if name == "add": return xs[0] + xs[1]
    if name == "abs": return abs(xs[0])
    if name == "pct": return 100.0 * xs[0]
    if name == "min": return min(flat(xs))
    if name == "max": return max(flat(xs))
    if name == "mmag": return -2500.0 * math.log10(1.0 - xs[0] / 1e6)   # millimagnitudes
    if name == "ppt": return xs[0] / 1000.0
    if name == "ly": return xs[0] * 3.261564                      # light-years per parsec
    if name == "mjd_of_year": return 51544.5 + (xs[0] - 2000.0) * 365.25   # Julian epoch to MJD
    if name == "hypot": return math.hypot(xs[0], xs[1])
    if name == "arcsec_from_mas": return xs[0] / 1000.0
    if name == "len": return len(xs[0])
    if name == "keymin": return min(float(k) for k in xs[0])
    if name == "keymax": return max(float(k) for k in xs[0])
    if name == "regex":
        s = xs[0] if isinstance(xs[0], str) else json.dumps(xs[0])
        return float(re.search(pattern, s).group(1))
    if name == "ebsum_max": return max(sum(x for k, x in v.items() if isinstance(x, float) and "EB" in k) for v in xs[0].values())
    if name == "minabs_pct": return min(abs(r["rel_flux_ppm"]) for r in xs[0]) / 1e4
    if name == "maxabs_pct": return max(abs(r["rel_flux_ppm"]) for r in xs[0]) / 1e4
    if name == "maxvals2": return max(max(xs[0].values()), max(xs[1].values()))
    raise ValueError(name)

print("1. derived values")
nd = 0
for k, v in V.items():
    if "derive" not in v: continue
    d = v["derive"]; name = d[0]; pattern = None; argv = d[1:]
    if name == "regex": pattern = argv[-1]; argv = argv[:-1]
    if name in ("minabs_pct", "maxabs_pct"): argv = argv[:1]
    xs = [a[1] if isinstance(a, list) and a and a[0] == "lit" else val(a) for a in argv]
    got = op(name, xs, pattern); want = v["value"]
    ok(f"derived {k}", math.isclose(got, want, rel_tol=1e-9, abs_tol=1e-12), f"{got} vs {want}"); nd += 1
print(f"   {nd} derived values recomputed")


# ------------------------------------------------------------------ 2. every number in each text
def fmtv(x, f):
    if f == "int": s = f"{int(round(x))}"
    elif f == "comma": s = f"{x:,.0f}"
    else: s = f.format(x)
    return s.lstrip("-+")

NUM = re.compile(r"\d+(?:[.,:]\d+)*")
DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}(?: \d{2}:\d{2})?\b|\b\d{2}-\d{2} \d{2}:\d{2}\b|\b\d{2}:\d{2}\b")

def audit(name, text, tokens):
    expl = set()
    for tok, key, f in tokens:
        got = fmtv(val(key), f)
        ok(f"{name}: token {tok} ({key})", got == tok, f"-> {got}")
        expl |= set(NUM.findall(tok)); expl.add(tok)
    t = text
    t = re.sub(r"https?://\S+", " ", t)
    for ident in sorted(S["identifiers"], key=len, reverse=True): t = t.replace(ident, " ")
    for u in S.get("uat", []): t = t.replace(u, " ")
    t = DATE.sub(" ", t)
    bad = []; nn = 0
    for m in NUM.finditer(t):
        s = m.group(0); a, b = m.start(), m.end(); nn += 1
        pre, pre2, post = t[a - 1:a], t[max(0, a - 2):a], t[b:b + 1]
        if re.match(r"[A-Za-z_]", pre) or re.match(r"[A-Za-z][-‐]", pre2) or re.match(r"[A-Za-z_]", post): continue   # labels: DR4, S98, 2MASS, M0V, T14
        if re.fullmatch(r"(19|20)\d\d", s) and 1940 <= int(s) <= 2030: continue                                          # years
        if s in expl or s.rstrip(".") in expl: continue
        bad.append((s, t[max(0, a - 30):b + 15].replace("\n", " ")))
    for s, ctx in bad: ok(f"{name}: unexplained number {s}", False, f"in '...{ctx}...'")
    print(f"   {name}: {len(tokens)} registered numbers re-formatted, {nn} numeric tokens scanned, {len(bad)} unexplained")

print("2. numbers in the text")
TXT = {}
for name, spec in S["texts"].items():
    p = ROOT / spec["path"]; text = p.read_text(encoding="utf-8"); TXT[name] = text
    if name == "entry":
        fm, body = text.split("\n---\n", 1)
        keep = [l for l in fm.split("\n") if not re.match(r"\s+- \[", l) and not re.match(r"\s*(ra_deg|dec_deg|epoch_mjd|fov_arcsec|x_min|x_max|y_min|y_max|y_ref|highlight_x|color):", l)
                and not re.match(r"\s*- \"(TIC|GJ|Gaia|2MASS|CD|WDS|pair|companion)", l) and not re.match(r"\s*- path:", l)]
        text = "\n".join(keep) + "\n" + body
    if p.suffix == ".json":
        j = json.loads(text); text = j["summary"] + "\n" + "\n".join(j["evidence"])
    audit(name, text, spec["tokens"])


# ------------------------------------------------------------------ 3. data
print("3. data")
entry = TXT.get("entry")
if entry is not None:
    P, T0 = val("P"), val("T0")
    rows = [r for r in csv.DictReader(l for l in open(HERE / "lc_windows.csv") if not l.startswith("#"))]
    t = np.array([float(r["btjd"]) for r in rows]); y = np.array([float(r["rel_flux_ppm"]) for r in rows]); e = np.array([float(r["err_ppm"]) for r in rows])
    h = ((t - T0 + 0.5 * P) % P - 0.5 * P) * 24
    edges = np.arange(-6, 6 + 1e-9, 1 / 6); mine = []
    for a, b in zip(edges[:-1], edges[1:]):
        m = (h >= a) & (h < b)
        if m.sum() < 5: continue
        w = 1 / e[m] ** 2; mine.append(f"[{(a + b) / 2:.3f}, {float((w * y[m]).sum() / w.sum()):.1f}, {float(1 / math.sqrt(w.sum())):.1f}]")
    frozen = [f"[{float(r['hours_from_mid_transit']):.3f}, {float(r['flux_ppm']):.1f}, {float(r['err_ppm']):.1f}]" for r in csv.DictReader(open(HERE / "binned_lightcurve.csv"))]
    plotted = re.findall(r"^\s+- (\[[-\d.]+, [-\d.]+, [-\d.]+\])$", entry, re.M)
    ok("binned light curve re-binned from lc_windows.csv", mine == frozen, f"{len(mine)} vs {len(frozen)}")
    ok("plotted bins = binned_lightcurve.csv", plotted == frozen, f"{len(plotted)} vs {len(frozen)}")
    mod = [f"[{float(r['hours_from_mid_transit']):.2f}, {float(r['model_ppm']):.1f}]" for r in csv.DictReader(open(HERE / "model_curve.csv"))]
    ok("plotted model = model_curve.csv", re.findall(r"^\s+- (\[[-\d.]+, [-\d.]+\])$", entry, re.M) == mod)
    half = val("T14") / 2 / 24; dtp = (t - T0 + 0.5 * P) % P - 0.5 * P; ep = np.round((t - T0) / P).astype(int)
    def box(sel):
        i_, o_ = sel & (np.abs(dtp) < half), sel & (np.abs(dtp) > half) & (np.abs(dtp) < 3 * half)
        w_i, w_o = 1 / e[i_] ** 2, 1 / e[o_] ** 2
        return float((w_o * y[o_]).sum() / w_o.sum() - (w_i * y[i_]).sum() / w_i.sum()), float(math.hypot(1 / math.sqrt(w_i.sum()), 1 / math.sqrt(w_o.sum())))
    d_all = box(np.ones_like(t, bool)); d_odd = box(ep % 2 == 1); d_even = box(ep % 2 == 0)
    print(f"   box depth from lc_windows.csv (white errors): all {d_all[0]:.0f} +- {d_all[1]:.0f}, odd {d_odd[0]:.0f} +- {d_odd[1]:.0f}, even {d_even[0]:.0f} +- {d_even[1]:.0f} ppm")
    ok("box depth agrees with the quoted PDCSAP depth (2 sigma)", abs(d_all[0] - val("pdc_d")) < 2 * val("pdc_e"))
    ok("odd and even agree (3 sigma)", abs(d_odd[0] - d_even[0]) < 3 * math.hypot(d_odd[1], d_even[1]))
    # Gaia DR4 epoch RVs, circular orbit at the transit period and phase (review's ephemeris)
    rv = list(csv.DictReader(open(HERE / "gaia_epoch_rv.csv")))
    for s_ in ("A", "B"):
        r_ = [r for r in rv if r["star"] == s_]; tt = np.array([float(r["t_btjd"]) for r in r_]); vv = np.array([float(r["rv_kms"]) for r in r_]); ee = np.array([float(r["rv_err_kms"]) for r in r_])
        X = np.vstack([np.ones_like(tt), -np.sin(2 * np.pi * (tt - val("rev_T0")) / val("rev_P"))]).T; W = 1 / ee ** 2
        cov = np.linalg.inv(X.T @ (X * W[:, None])); a_ = cov @ (X.T @ (W * vv)); chi = float((W * (vv - X @ a_) ** 2).sum())
        K, sK = a_[1], math.sqrt(cov[1, 1]) * max(1.0, math.sqrt(chi / (len(tt) - 2)))
        ok(f"Gaia RV K on {s_} refitted", abs(K - val(f"rv{s_}_K")) < 0.005 and abs(sK - val(f"rv{s_}_Ke")) < 0.005, f"{K:.4f} +- {sK:.4f}")
        lim = (abs(K) + 3 * sK) / val(f"rv{s_}_k1")
        ok(f"mass limit on {s_} (|K| + 3 sigma) = quoted {val(f'rv{s_}_M'):.1f} M_Jup", abs(lim - val(f"rv{s_}_M")) < 0.1, f"{lim:.2f}")
        print(f"   {s_}: {len(tt)} epochs, K = {K:.3f} +- {sK:.3f} km/s, < {lim:.2f} M_Jup (3 sigma, |K| + 3 sigma)")
    # 2027 transit times: BJD_TDB = BTJD + 2457000, written as UTC (TDB - UTC = 69.184 s), truncated to the minute
    def utc(btjd):
        return (dt.datetime(2000, 1, 1, 12) + dt.timedelta(days=btjd + 2457000.0 - 69.184 / 86400 - 2451545.0)).strftime("%Y-%m-%d %H:%M")
    n0 = round((4418.5 - val("rev_T0")) / val("rev_P"))
    times = [utc(val("rev_T0") + (n0 + i) * val("rev_P")) for i in range(6)]
    ok("2027 transit times recomputed", times == S["transit_times_utc"], f"{times}")
    ours = [utc(val("T0") + round((val("rev_T0") + (n0 + i) * val("rev_P") - val("T0")) / P) * P) for i in range(6)]
    dmin = max(abs((dt.datetime.strptime(a, "%Y-%m-%d %H:%M") - dt.datetime.strptime(b, "%Y-%m-%d %H:%M")).total_seconds()) / 60 for a, b in zip(times, ours))
    ok("our ephemeris gives the same times within 2 min", dmin <= 2, f"{dmin} min"); print(f"   our ephemeris: times within {dmin:.0f} min of the review's")
    ok("first transit time in the entry", times[0] in entry and all(x[5:] in entry for x in times[1:]))
    tf = list(csv.DictReader(open(HERE / "transit_times_2027.csv")))
    ok("inflated timing error = inflation x formal", all(abs(float(r["sigma_inflated_min"]) - val("infl") * float(r["sigma_formal_min"])) < 0.11 for r in tf))
    # coordinates, epoch, labels, cutout
    fm = entry.split("\n---\n", 1)[0]
    g = lambda k: float(re.search(rf"^\s*{k}:\s*([-\d.]+)", fm, re.M).group(1))
    ok("coords = Gaia DR3", abs(g("ra_deg") - val("ra")) < 1e-7 and abs(g("dec_deg") - val("dec")) < 1e-7)
    ok("epoch_mjd = Gaia DR3 reference epoch", abs(g("epoch_mjd") - val("epoch_mjd")) < 0.05 and abs(val("epoch_mjd") - 57388.5) < 1e-9)
    hx = re.search(r"highlight_x: \[([-\d.]+), ([-\d.]+)\]", fm); ok("highlight = T14/2", abs(float(hx.group(2)) - val("T14_half")) < 6e-4 and abs(float(hx.group(1)) + val("T14_half")) < 6e-4)
    ok("label 'Planet candidate, not validated'", "Planet candidate, not validated" in fm)
    ok("claim: host undecided", "host is undecided" in fm)
    ok("claim_type is a recovery", re.search(r'^claim_type: "recovery', fm, re.M) is not None)
    ok("discoverer", re.search(r'^discoverer: "NASA TESS SPOC \(TCE 293689266-02\); first reported as a planet candidate by S\. Fraser', fm, re.M) is not None and re.search(r'^discovered_date: "2026-10-08"', fm, re.M) is not None)
    cut = HERE.parents[1] / "assets" / HERE.name / "cutout.webp"
    ok("cutout <= 150 KB", cut.exists() and cut.stat().st_size <= 150 * 1024, str(cut.stat().st_size if cut.exists() else "missing"))


# ------------------------------------------------------------------ 4. (factory only) inputs against the original files
if args.sources:
    print("4. inputs re-read from the original result files")
    roots = {"ours": Path(args.sources), "review": Path(args.sources) / "s4", "s5": Path(args.sources) / "s5",
             "state": Path(args.sources).parents[2] / "factory" / "state", "pixel": Path(args.sources).parents[1] / "pixel"}
    cache = {}; nsrc = 0
    for k, v in V.items():
        if "source" not in v: continue
        root, rest = v["source"].split(":", 1); fn, _, path = rest.partition("#"); f = roots[root] / fn
        if f not in cache:
            cache[f] = json.loads(f.read_text(encoding="utf-8")) if f.suffix == ".json" else [l.split(",") for l in f.read_text(encoding="utf-8").split("\n") if l.strip()]
        o = cache[f]
        for kk in [kk for kk in path.split("/") if kk]: o = o[int(kk)] if isinstance(o, list) else o[kk]
        if isinstance(o, str):
            try: o = float(o)
            except ValueError: pass
        same = (o == v["value"]) or (isinstance(o, float) and v["value"] is not None and math.isclose(o, v["value"], rel_tol=1e-12))
        ok(f"source {k}", same, v["source"]); nsrc += 1
    print(f"   {nsrc} inputs match their files")

print(f"\n{nchk[0]} checks, {len(fails)} failed")
sys.exit(1 if fails else 0)
