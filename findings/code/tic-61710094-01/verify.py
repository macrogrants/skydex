#!/usr/bin/env python3
"""Offline check of every number in findings/tic-61710094-01.md, from the small frozen files next to this script.

Needs only Python 3 and numpy. Run from the repository root:
    python3 findings/code/tic-61710094-01/verify.py
What it does:
  1. Derived values. summary.json holds every input value with its source (our result files, the independent review's,
     or a lookup of a prior report) and, for derived values, the operation (half-width of an interval, a ratio, a
     percentage, a range over cases, ...). Each operation is re-implemented here and recomputed. "mul" of two literals
     marks a round number we wrote (a confidence level, a contrast target, a template width).
  2. Every number in the text. Each number written in the entry is listed in summary.json with the value and format that
     produce it; each is re-formatted and compared. Then the text is scanned: every numeric token must be one of those,
     or part of a catalogue identifier, a date, a year, or a label such as "DR4" or "S106".
  3. Data and physics. The plotted 10-min bins are re-binned from the frozen 1-minute phase sums (fold_1min.csv); the
     out-of-transit level of the fold is checked to be zero; the per-transit depths (pertransit_review.csv) give the
     quoted chi2, p-value and count of positive transits; the Gaia DR4 epoch radial velocities (gaia_epoch_rv.csv) are
     refitted at P and 2P with the transit phase and turned into the |K| + 3 sigma minimum-mass limits; a/R*, Teq and
     the insolation are recomputed from Kepler's law; the eclipse depth the G 19.2 and G 17.6 neighbours would need is
     recomputed from their TESS magnitudes; the 2027 ephemeris error is recomputed; the TRICERATOPS planet-on-target
     share is checked to be TP + PTP; the coordinates, their epoch and the labels are checked.
Not re-derived here (they need archives or long runs): the transit MCMC, the null ephemerides, the pixel fits,
TRICERATOPS, the companion simulations and the Gaia astrometry fits; their outputs are the values in summary.json.
Options (for the factory's own run): --summary FILE, --root DIR (where the text paths in the summary start),
--sources DIR (re-read every input value from the original result files and rebuild fold_1min.csv from windows.csv).
Exit code 0 if every check passes.
"""
import argparse, csv, json, math, re, sys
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
    if name == "hypot": return math.hypot(xs[0], xs[1])
    if name == "mjd_of_year": return 51544.5 + (xs[0] - 2000.0) * 365.25
    if name == "dilution_pct": return 100.0 * (1 / math.sqrt(1 - xs[0]) - 1)   # radius increase for a companion holding a share f of the light
    if name == "count": return len(xs)
    if name == "sum": return sum(xs)
    if name == "regex":
        s = xs[0] if isinstance(xs[0], str) else json.dumps(xs[0])
        return float(re.search(pattern, s).group(1))
    raise ValueError(name)

print("1. derived values")
nd = 0
for k, v in V.items():
    if "derive" not in v: continue
    d = v["derive"]; name = d[0]; pattern = None; argv = d[1:]
    if name == "regex": pattern = argv[-1]; argv = argv[:-1]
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
DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2})?Z?)?\b|\b\d{2}:\d{2}\b")

def audit(name, text, tokens):
    expl = set()
    for tok, key, f in tokens:
        got = fmtv(val(key), f)
        ok(f"{name}: token {tok} ({key})", got == tok, f"-> {got}")
        expl |= set(NUM.findall(tok)); expl.add(tok)
    t = re.sub(r"https?://\S+", " ", text)
    for ident in sorted(S["identifiers"], key=len, reverse=True): t = t.replace(ident, " ")
    for u in S.get("uat", []): t = t.replace(u, " ")
    t = DATE.sub(" ", t)
    bad = []; nn = 0
    for m in NUM.finditer(t):
        s = m.group(0); a, b = m.start(), m.end(); nn += 1
        pre, pre2, post = t[a - 1:a], t[max(0, a - 2):a], t[b:b + 1]
        if re.match(r"[A-Za-z_]", pre) or re.match(r"[A-Za-z][-‐]", pre2) or re.match(r"[A-Za-z_]", post): continue   # labels: DR4, S106, 2MASS, T14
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
                and not re.match(r"\s*- path:", l)]
        text = "\n".join(keep) + "\n" + body
    if p.suffix == ".json":
        j = json.loads(text); text = j["summary"] + "\n" + "\n".join(j["evidence"])
    audit(name, text, spec["tokens"])


# ------------------------------------------------------------------ 3. data and physics
print("3. data and physics")
entry = TXT.get("entry")
G, MSUN, RSUN, AU = 6.674e-8, 1.989e33, 6.957e10, 1.495979e13
def chi2_sf(x, k):                                         # survival function of chi2, integer k
    if k % 2 == 0:
        term, s = 1.0, 1.0
        for i in range(1, k // 2): term *= (x / 2) / i; s += term
        return math.exp(-x / 2) * s
    s, term = math.erfc(math.sqrt(x / 2)), math.sqrt(2 * x / math.pi) * math.exp(-x / 2)
    for i in range(1, (k + 1) // 2): s += term; term *= x / (2 * i + 1)
    return s
if entry is not None:
    # 3a. fold: 10-min bins from the frozen 1-minute phase sums
    fine = [r for r in csv.DictReader(l for l in open(HERE / "fold_1min.csv") if not l.startswith("#"))]
    lo = np.array([int(r["minute_lo"]) for r in fine]); sw = np.array([float(r["sum_w"]) for r in fine]); swy = np.array([float(r["sum_wy"]) for r in fine])
    nn_ = np.array([int(r["n"]) for r in fine])
    half_min = int(round(val("fold_half_h") * 60)); bmin = int(round(val("fold_bin_min")))
    mine = []
    for a in range(-half_min, half_min, bmin):
        m = (lo >= a) & (lo < a + bmin)
        if nn_[m].sum() < 5: continue
        W = sw[m].sum(); mine.append(f"[{(a + bmin / 2) / 60:.3f}, {swy[m].sum() / W:.1f}, {1 / math.sqrt(W):.1f}]")
    frozen = [f"[{float(r['hours_from_mid_transit']):.3f}, {float(r['flux_ppm']):.1f}, {float(r['err_ppm']):.1f}]" for r in csv.DictReader(open(HERE / "binned_lightcurve.csv"))]
    plotted = re.findall(r"^\s+- (\[[-\d.]+, [-\d.]+, [-\d.]+\])$", entry, re.M)
    ok("binned light curve re-binned from fold_1min.csv", mine == frozen, f"{len(mine)} vs {len(frozen)}")
    ok("plotted bins = binned_lightcurve.csv", plotted == frozen, f"{len(plotted)} vs {len(frozen)}")
    oot = np.abs(lo + 0.5) > 60 * 1.0; W = sw[oot].sum(); lev = swy[oot].sum() / W; elev = 1 / math.sqrt(W)
    ok("out-of-transit level of the fold is zero (3 sigma)", abs(lev) < 3 * elev, f"{lev:.1f} +- {elev:.1f}")
    ok("fold uses each point once (n_points)", int(val("fold_n_points")) == int(nn_.sum()), f"{int(nn_.sum())}")
    print(f"   fold: {len(mine)} bins of {bmin} min; out-of-transit level {lev:.1f} +- {elev:.1f} ppm")
    # 3b. per-transit depths of the review's fit
    pt = list(csv.DictReader(l for l in open(HERE / "pertransit_review.csv") if not l.startswith("#")))
    d = np.array([float(r["depth_ppm"]) for r in pt]); e = np.array([float(r["err_ppm"]) for r in pt]); w = 1 / e ** 2
    mean = float((w * d).sum() / w.sum()); chi2 = float((w * (d - mean) ** 2).sum()); dof = len(d) - 1
    ok("per-transit: number of transits", len(d) == int(val("pt_n")), f"{len(d)}")
    ok("per-transit: number positive", int((d > 0).sum()) == int(val("pt_pos")), f"{int((d > 0).sum())}")
    ok("per-transit: chi2 against one depth", abs(chi2 - val("pt_chi2")) < 0.05 and dof == int(val("pt_dof")), f"{chi2:.2f} for {dof}")
    ok("per-transit: p-value", abs(chi2_sf(chi2, dof) - val("pt_p")) < 0.01, f"{chi2_sf(chi2, dof):.3f}")
    print(f"   per-transit: {len(d)} transits, {int((d > 0).sum())} positive, chi2 {chi2:.1f} for {dof}, p {chi2_sf(chi2, dof):.2f}")
    # 3c. Gaia DR4 epoch RVs: circular orbit at P and 2P with the transit phase, free zero point; |K| + 3 sigma minimum mass
    rv = list(csv.DictReader(l for l in open(HERE / "gaia_epoch_rv.csv") if not l.startswith("#")))
    tt = np.array([float(r["t_btjd"]) for r in rv]); vv = np.array([float(r["rv_kms"]) for r in rv]); ee = np.array([float(r["rv_err_kms"]) for r in rv])
    ok("RV epochs: count of valid rows", len(tt) == int(val("rv_n")), f"{len(tt)}")
    ok("RV epochs: time span", abs(tt.max() - tt.min() - val("rv_span")) < 1e-3, f"{tt.max() - tt.min():.2f} d")
    def mass_from_K(K, per, mstar):                         # m sin i (M_Jup), exact mass function, bisection
        f = 1.0361e-7 * K ** 3 * per; lo_, hi_ = 1e-9, 50.0
        for _ in range(200):
            mid = 0.5 * (lo_ + hi_)
            if mid ** 3 / (mstar + mid) ** 2 - f > 0: hi_ = mid
            else: lo_ = mid
        return 0.5 * (lo_ + hi_) * 1047.57
    for lab, per, kK, kE, kM in (("P", val("rv_P"), "rv_K", "rv_Ke", "rv_M"), ("2P", 2 * val("rv_P"), "rv_K2", "rv_K2e", "rv_M2")):
        X = np.vstack([np.ones_like(tt), -np.sin(2 * np.pi * (tt - val("rv_T0")) / per)]).T; Wt = 1 / ee ** 2
        cov = np.linalg.inv(X.T @ (X * Wt[:, None])); sol = cov @ (X.T @ (Wt * vv)); K, sK = float(sol[1]), float(math.sqrt(cov[1, 1]))
        ok(f"Gaia RV K refitted at {lab}", abs(K - val(kK)) < 1e-4 and abs(sK - val(kE)) < 1e-4, f"{K:.4f} +- {sK:.4f}")
        lim = mass_from_K(abs(K) + 3 * sK, per, val("rv_Mstar"))
        ok(f"minimum-mass limit at {lab} (|K| + 3 sigma)", abs(lim - val(kM)) < 0.01, f"{lim:.3f}")
        print(f"   Gaia RVs at {lab}: K = {K:+.3f} +- {sK:.3f} km/s, < {lim:.2f} M_Jup")
    # 3d. orbit from Kepler's law with the review's star
    Ps = val("rev_P") * 86400; M, R = val("rev_M") * MSUN, val("rev_R") * RSUN
    a = (G * M * Ps ** 2 / (4 * math.pi ** 2)) ** (1 / 3); aR = a / R; teq = val("rev_Teff") * math.sqrt(1 / (2 * aR))
    Lsun = (val("rev_R")) ** 2 * (val("rev_Teff") / 5772.0) ** 4; S_ = Lsun / (a / AU) ** 2
    ok("a/R* from Kepler's law (posterior median within 1%)", abs(aR / val("aR") - 1) < 0.01, f"{aR:.3f}")
    ok("a in au", abs(a / AU - val("a_au")) < 2e-4, f"{a / AU:.5f}")
    ok("Teq (zero albedo, full redistribution) within 5 K", abs(teq - val("teq")) < 5, f"{teq:.0f}")
    ok("insolation within 1 S_earth", abs(S_ - val("S_e")) < 1, f"{S_:.1f}")
    print(f"   orbit: a/R* {aR:.2f}, a {a / AU:.5f} au, Teq {teq:.0f} K, S {S_:.1f}")
    # 3e. eclipse depth a neighbour would need: observed box depth / its share of the light
    for i in range(3):
        need = val("dep_box") * 1e-6 / val(f"nb1_fr{i}")
        ok(f"G 19.2 neighbour, case {i}: eclipse needed", abs(need - val(f"nb1_need{i}")) < 1e-9, f"{need:.4f}")
    ok("G 19.2 neighbour: flux ratios 0.3 mag apart", abs(-2.5 * math.log10(val("nb1_fr0") / val("nb1_fr1")) + 0.3) < 1e-3 and abs(-2.5 * math.log10(val("nb1_fr1") / val("nb1_fr2")) + 0.3) < 1e-3)
    ok("G 19.2 neighbour: eclipse needed exceeds 50 %", val("nb1_need0") > 0.5)
    ok("G 17.6 neighbour: eclipse needed", abs(val("dep_box") * 1e-6 / val("nb2_fr") * 100 - val("nb2_need_pct")) < 1e-9)
    # 3f. ephemeris error at the first transit of the 2027 season
    sig = math.hypot(val("fu_T0e"), val("fu_ep") * val("fu_Pe")) * 1440
    ok("ephemeris error, August 2027", abs(sig - val("sig_aug27")) < 0.01, f"{sig:.2f} min")
    t27 = val("fu_T0") + val("fu_ep") * val("fu_P")
    import datetime as _dt; jd27 = 2451544.5 + (_dt.date(2027, 8, 15) - _dt.date(2000, 1, 1)).days
    ok("that transit falls on 2027-08-15 UTC", 0 <= t27 + 2457000.0 - jd27 < 1, f"BTJD {t27:.4f}")
    ours = val("T0") + round((t27 - val("T0")) / val("P")) * val("P")
    ok("our ephemeris gives the same 2027 transit within 5 min", abs(ours - t27) * 1440 < 5, f"{(ours - t27) * 1440:+.2f} min")
    print(f"   ephemeris: {sig:.2f} min on BTJD {t27:.4f}; ours {(ours - t27) * 1440:+.2f} min")
    # 3g. TRICERATOPS shares, coordinates, labels
    ok("planet on the target = TP + PTP + DTP (TRICERATOPS scenarios on the target star)", abs(val("tp_ours") + val("ptp_ours") + val("dtp_ours") - val("pon_ours")) < 1e-9)
    fm = entry.split("\n---\n", 1)[0]
    g = lambda k: float(re.search(rf"^\s*{k}:\s*([-\d.]+)", fm, re.M).group(1))
    ok("coords = Gaia DR4", abs(g("ra_deg") - val("ra")) < 1e-7 and abs(g("dec_deg") - val("dec")) < 1e-7)
    ok("epoch_mjd = Gaia DR4 reference epoch (J2017.5)", abs(g("epoch_mjd") - val("epoch_mjd")) < 1e-3 and abs(val("epoch_mjd") - 57936.375) < 1e-9)
    hx = re.search(r"highlight_x: \[([-\d.]+), ([-\d.]+)\]", fm); ok("highlight = T14/2", abs(float(hx.group(2)) - val("T14_half")) < 6e-4 and abs(float(hx.group(1)) + val("T14_half")) < 6e-4)
    ok("label 'Planet candidate, not validated'", "Planet candidate, not validated" in fm)
    ok("no planet letter in the name", re.search(r'^name: "TIC 61710094\.01', fm, re.M) is not None and " b (" not in fm.split("\n")[2])
    ok("claim_type is a recovery", re.search(r'^claim_type: "recovery', fm, re.M) is not None)
    ok("discoverer names the first detection", re.search(r'^discoverer: "NASA TESS SPOC', fm, re.M) is not None)


# ------------------------------------------------------------------ 4. (factory only) inputs against the original files
if args.sources:
    print("4. inputs re-read from the original result files")
    src = Path(args.sources)
    roots = {"ours": src, "review": src / "s4", "s5": src / "s5"}
    cache = {}; nsrc = 0
    for k, v in V.items():
        if "source" not in v: continue
        root, rest = v["source"].split(":", 1); fn, _, path = rest.partition("#"); f = roots[root] / fn
        if f not in cache: cache[f] = json.loads(f.read_text(encoding="utf-8"))
        o = cache[f]
        parts = [kk for kk in path.split("/") if kk]; i = 0
        while i < len(parts):                                   # keys may contain '/': join greedily
            if isinstance(o, list): o = o[int(parts[i])]; i += 1; continue
            j = i + 1
            while "/".join(parts[i:j]) not in o:
                j += 1
                if j > len(parts): raise KeyError(path)
            o = o["/".join(parts[i:j])]; i = j
        if isinstance(o, str):
            try: o = float(o)
            except ValueError: pass
        same = (o == v["value"]) or (isinstance(o, float) and isinstance(v["value"], float) and math.isclose(o, v["value"], rel_tol=1e-12))
        ok(f"source {k}", same, v["source"]); nsrc += 1
    print(f"   {nsrc} inputs match their files")
    P, T0 = val("P"), val("T0"); acc = {}
    for r in csv.DictReader(l for l in open(src / "windows.csv") if not l.startswith("#")):
        h = ((float(r["btjd"]) - T0 + 0.5 * P) % P - 0.5 * P) * 1440
        if abs(h) >= val("fold_half_h") * 60: continue
        m = math.floor(h); w = 1 / float(r["err_ppm"]) ** 2; s = acc.setdefault(m, [0.0, 0.0, 0]); s[0] += w; s[1] += w * float(r["rel_flux_ppm"]); s[2] += 1
    fine = {int(r["minute_lo"]): r for r in csv.DictReader(l for l in open(HERE / "fold_1min.csv") if not l.startswith("#"))}
    same = sorted(acc) == sorted(fine) and all(abs(acc[m][0] - float(fine[m]["sum_w"])) <= 1e-6 * acc[m][0] and abs(acc[m][1] - float(fine[m]["sum_wy"])) <= 1e-6 * max(1.0, abs(acc[m][1]))
                                               and acc[m][2] == int(fine[m]["n"]) for m in acc)
    ok("fold_1min.csv rebuilt from windows.csv", same, f"{len(acc)} vs {len(fine)} minutes")
    rvsrc = list(csv.DictReader(open(src / "s4" / "data" / "gaia" / "dl_epoch_parameters_rvs_single" / "download.dat", encoding="utf-8")))
    nvalid = sum(1 for r in rvsrc if r["rv_validity_flag"].lower() == "true" and r["radial_velocity"] not in ("", "NaN"))
    ok("gaia_epoch_rv.csv rows = valid rows of the Gaia DataLink file", nvalid == int(val("rv_n")), f"{nvalid}")

print(f"\n{nchk[0]} checks, {len(fails)} failed")
sys.exit(1 if fails else 0)
