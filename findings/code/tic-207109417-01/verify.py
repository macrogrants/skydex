#!/usr/bin/env python3
"""Offline check of every number in findings/tic-207109417-01.md, from the small frozen files next to this script.

Needs only Python 3 and numpy. Run from the repository root:
    python3 findings/code/tic-207109417-01/verify.py
What it does:
  1. Derived values. summary.json holds every input value with its source (our result files, the independent review's,
     or a catalogue record) and, for derived values, the operation (half-width of an interval, x1.4 inflation, a ratio,
     a range over runs, a count, ...). Each operation is re-implemented here and recomputed.
  2. Every number in the text. Each number written in the entry is listed in summary.json with the value and format that
     produce it; each is re-formatted and compared. Then the entry text is scanned: every numeric token must be one of
     those, or part of a catalogue identifier, a date or time, a year, or a label such as "DR4" or "S97".
  3. Data and physics. The plotted 10-min bins are re-binned from the frozen 1-minute phase sums (fold_1min.csv); the
     out-of-transit level of the fold is checked to be zero; the per-sector model amplitudes (sector_amplitudes.csv) give
     the quoted mean, S/N and chi2; the Gaia DR4 epoch radial velocities (gaia_epoch_rv.csv) are refitted at the transit
     period and phase and turned into the 3-sigma mass limit; a/R*, a, Teq and the RV semi-amplitude per Earth mass are
     recomputed from Kepler's law; the 2027 and 2030 timing errors and the first transit of 2027 are recomputed from the
     ephemeris; the coordinates, their epoch, the labels and the cutout size are checked.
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
    if name == "mean": return sum(flat(xs)) / len(flat(xs))
    if name == "hypot": return math.hypot(xs[0], xs[1])
    if name == "len": return len(xs[0])
    if name == "mjd_of_year": return 51544.5 + (xs[0] - 2000.0) * 365.25
    if name == "min_per_day": return xs[0] * 1440.0
    if name == "p_upper":                                  # 1/(n+1) rounded up to one significant digit
        x = 1.0 / (xs[0] + 1); d = 10 ** math.floor(math.log10(x)); return math.ceil(x / d - 1e-9) * d
    if name == "roundto": return round(xs[0] / xs[1]) * xs[1]
    if name == "rho_solar_from_aR":                        # stellar density (solar units, 1.408 g/cc) for a/R* and P (d)
        return 3 * math.pi * xs[0] ** 3 / (6.674e-8 * (xs[1] * 86400) ** 2) / 1.408
    if name == "count_ge": return sum(1 for v in xs[1:] if v >= xs[0])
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
        if re.match(r"[A-Za-z_]", pre) or re.match(r"[A-Za-z][-‐]", pre2) or re.match(r"[A-Za-z_]", post): continue   # labels: DR4, S97, 2MASS, K4, T14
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
                and not re.match(r"\s*- \"(TIC|TYC|GSC|Gaia|2MASS|WISE|WDS|TDS)", l) and not re.match(r"\s*- path:", l)]
        text = "\n".join(keep) + "\n" + body
    if p.suffix == ".json":
        j = json.loads(text); text = j["summary"] + "\n" + "\n".join(j["evidence"])
    audit(name, text, spec["tokens"])


# ------------------------------------------------------------------ 3. data and physics
print("3. data and physics")
entry = TXT.get("entry")
G, MSUN, RSUN, AU, MEARTH, MJUP = 6.674e-8, 1.989e33, 6.957e10, 1.495979e13, 5.972e27, 1.898e30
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
    oot = (np.abs(lo + 0.5) > 60 * 0.75) ; W = sw[oot].sum(); lev = swy[oot].sum() / W; elev = 1 / math.sqrt(W)
    ok("out-of-transit level of the fold is zero (3 sigma)", abs(lev) < 3 * elev, f"{lev:.1f} +- {elev:.1f}")
    print(f"   fold: {len(mine)} bins of {bmin} min; out-of-transit level {lev:.1f} +- {elev:.1f} ppm; bin errors {min(float(x.split(', ')[2][:-1]) for x in mine):.1f}-{max(float(x.split(', ')[2][:-1]) for x in mine):.1f} ppm")
    ok("each point is used once (n_points = n_unique)", int(val("fold_n_points")) == int(nn_.sum()), f"{int(nn_.sum())}")
    # 3b. per-sector model amplitudes (one reduction per sector)
    sa = list(csv.DictReader(open(HERE / "sector_amplitudes.csv")))
    a_ = np.array([float(r["amplitude"]) for r in sa]); e_ = np.array([float(r["err"]) for r in sa]); w_ = 1 / e_ ** 2
    mean = float((w_ * a_).sum() / w_.sum()); emean = float(1 / math.sqrt(w_.sum())); chi2 = float((w_ * (a_ - mean) ** 2).sum()); dof = len(a_) - 1
    def chi2_sf(x, k):                                     # survival function, integer k (series for even and odd k)
        if k % 2 == 0:
            return math.exp(-x / 2) * sum((x / 2) ** i / math.factorial(i) for i in range(k // 2))
        s, term = math.erfc(math.sqrt(x / 2)), math.sqrt(2 * x / math.pi) * math.exp(-x / 2)
        for i in range(1, (k + 1) // 2): s += term; term *= x / (2 * i + 1)
        return s
    ok("sector amplitudes: S/N = mean / error", abs(mean / emean - val("snr6")) < 1e-6, f"{mean / emean:.3f}")
    ok("sector amplitudes: chi2", abs(chi2 - val("amp_chi2")) < 1e-6 and dof == int(val("amp_dof")), f"{chi2:.3f} for {dof}")
    ok("sector amplitudes: chi2 probability", abs(chi2_sf(chi2, dof) - val("amp_p")) < 0.01, f"{chi2_sf(chi2, dof):.3f}")
    print(f"   six sectors: amplitude {mean:.3f} +- {emean:.3f} (S/N {mean / emean:.1f}), chi2 {chi2:.2f} for {dof}, p {chi2_sf(chi2, dof):.2f}")
    # 3c. Gaia DR4 epoch RVs: circular orbit at the transit period and phase (review's ephemeris), free zero point
    rv = list(csv.DictReader(l for l in open(HERE / "gaia_epoch_rv.csv") if not l.startswith("#")))
    tt = np.array([float(r["t_btjd"]) for r in rv]); vv = np.array([float(r["rv_kms"]) for r in rv]); ee = np.array([float(r["rv_err_kms"]) for r in rv])
    ok("RV epochs: count of valid rows", len(tt) == int(val("rv_n")), f"{len(tt)}")
    X = np.vstack([np.ones_like(tt), -np.sin(2 * np.pi * (tt - val("rev_T0")) / val("rev_P"))]).T; Wt = 1 / ee ** 2
    cov = np.linalg.inv(X.T @ (X * Wt[:, None])); a__ = cov @ (X.T @ (Wt * vv)); K, sK = float(a__[1]), float(math.sqrt(cov[1, 1]))
    ok("Gaia RV K refitted", abs(K - val("rv_K")) < 1e-5 and abs(sK - val("rv_Ke")) < 1e-5, f"{K:.4f} +- {sK:.4f}")
    k1 = (2 * math.pi * G / (val("rev_P") * 86400)) ** (1 / 3) * MJUP / (val("rv_mstar") * MSUN) ** (2 / 3) / 1e5   # km/s per M_Jup
    lim = (max(K, 0) + 3 * sK) / k1
    ok("mass limit (K + 3 sigma) = quoted", abs(lim - val("rv_M")) < 0.01, f"{lim:.3f}")
    print(f"   Gaia RVs: {len(tt)} epochs, K = {K * 1000:.0f} +- {sK * 1000:.0f} m/s, < {lim:.2f} M_Jup (3 sigma)")
    # 3d. orbit from Kepler's law, Teq, RV amplitude per Earth mass
    Ps = val("P") * 86400; M, R = val("M_star") * MSUN, val("R_star") * RSUN
    a = (G * M * Ps ** 2 / (4 * math.pi ** 2)) ** (1 / 3); aR = a / R; teq = val("Teff") * math.sqrt(1 / (2 * aR))
    ok("a/R* from Kepler's law", abs(aR - val("aR_kep")) < 0.005, f"{aR:.4f}")
    ok("a in au", abs(a / AU - val("a_au")) < 2e-5, f"{a / AU:.5f}")
    ok("Teq (zero albedo, full redistribution)", abs(teq - val("teq")) < 3, f"{teq:.0f}")
    kpe = (2 * math.pi * G / Ps) ** (1 / 3) / M ** (2 / 3) * MEARTH / 100
    ok("RV semi-amplitude per Earth mass", abs(kpe - val("K_per_me")) < 0.01, f"{kpe:.3f} m/s")
    print(f"   orbit: a/R* {aR:.3f}, a {a / AU:.5f} au, Teq {teq:.0f} K, K {kpe:.3f} m/s per Earth mass")
    # 3e. ephemeris propagation
    def sig_min(t):
        n = round((t - val("rev_T0")) / val("rev_P")); return math.hypot(val("rev_T0_err"), n * val("rev_P_err")) * 1440, val("rev_T0") + n * val("rev_P")
    s27, _ = sig_min(4406.5); s30, _ = sig_min(5502.45)
    ok("timing error 2027", abs(s27 - val("sig27")) < 0.01, f"{s27:.3f} min"); ok("timing error 2030", abs(s30 - val("sig30")) < 0.01, f"{s30:.3f} min")
    n0 = math.ceil((val("btjd_2027") - val("rev_T0")) / val("rev_P")); first = val("rev_T0") + n0 * val("rev_P")
    ok("first transit of 2027 (BTJD)", abs(first - val("first27")) < 1e-6, f"{first:.5f}")
    ours = val("T0") + round((first - val("T0")) / val("P")) * val("P")
    ok("our ephemeris gives the same 2027 transit within 2 min", abs(ours - first) * 1440 < 2, f"{(ours - first) * 1440:.2f} min")
    print(f"   ephemeris: {s27:.2f} min in 2027, {s30:.2f} min in 2030; first 2027 transit BTJD {first:.4f} (ours {(ours - first) * 1440:+.2f} min)")
    # 3f. coordinates, epoch, labels, cutout
    fm = entry.split("\n---\n", 1)[0]
    g = lambda k: float(re.search(rf"^\s*{k}:\s*([-\d.]+)", fm, re.M).group(1))
    ok("coords = Gaia DR3", abs(g("ra_deg") - val("ra")) < 1e-7 and abs(g("dec_deg") - val("dec")) < 1e-7)
    ok("epoch_mjd = Gaia DR3 reference epoch", abs(g("epoch_mjd") - val("epoch_mjd")) < 0.05 and abs(val("epoch_mjd") - 57388.5) < 1e-9)
    hx = re.search(r"highlight_x: \[([-\d.]+), ([-\d.]+)\]", fm); ok("highlight = T14/2", abs(float(hx.group(2)) - val("T14_half")) < 6e-4 and abs(float(hx.group(1)) + val("T14_half")) < 6e-4)
    ok("label 'Planet candidate, not validated'", "Planet candidate, not validated" in fm)
    ok("claim_type is a recovery", re.search(r'^claim_type: "recovery', fm, re.M) is not None)
    ok("discoverer names the first detection", re.search(r'^discoverer: "NASA TESS SPOC', fm, re.M) is not None)
    cut = HERE.parents[1] / "assets" / HERE.name / "cutout.webp"
    ok("cutout <= 150 KB", cut.exists() and cut.stat().st_size <= 150 * 1024, str(cut.stat().st_size if cut.exists() else "missing"))


# ------------------------------------------------------------------ 4. (factory only) inputs against the original files
if args.sources:
    print("4. inputs re-read from the original result files")
    src = Path(args.sources)
    roots = {"ours": src, "review": src / "s4", "s5": src / "s5", "state": src.parents[2] / "factory" / "state"}
    cache = {}; nsrc = 0
    for k, v in V.items():
        if "source" not in v: continue
        root, rest = v["source"].split(":", 1); fn, _, path = rest.partition("#"); f = roots[root] / fn
        if f not in cache:
            cache[f] = json.loads(f.read_text(encoding="utf-8")) if f.suffix == ".json" else [l.split(",") for l in f.read_text(encoding="utf-8").split("\n") if l.strip()]
        o = cache[f]
        parts = [kk for kk in path.split("/") if kk]; i = 0
        while i < len(parts):                                   # keys may contain '/': join greedily
            if isinstance(o, list): o = o[int(parts[i])]; i += 1; continue
            j = i + 1
            while "/".join(parts[i:j]) not in o: j += 1
            o = o["/".join(parts[i:j])]; i = j
        if isinstance(o, str):
            try: o = float(o)
            except ValueError: pass
        same = (o == v["value"]) or (isinstance(o, float) and isinstance(v["value"], float) and math.isclose(o, v["value"], rel_tol=1e-12))
        ok(f"source {k}", same, v["source"]); nsrc += 1
    print(f"   {nsrc} inputs match their files")
    # the 1-minute fold sums, rebuilt from the S2 windows (detrended flux, each point once)
    P, T0 = val("P"), val("T0"); acc = {}
    for r in csv.DictReader(l for l in open(src / "windows.csv") if not l.startswith("#")):
        h = ((float(r["btjd"]) - T0 + 0.5 * P) % P - 0.5 * P) * 1440
        m = math.floor(h)
        if abs(h) >= val("fold_half_h") * 60: continue
        w = 1 / float(r["err_ppm"]) ** 2; s = acc.setdefault(m, [0.0, 0.0, 0]); s[0] += w; s[1] += w * float(r["rel_flux_ppm"]); s[2] += 1
    fine = {int(r["minute_lo"]): r for r in csv.DictReader(l for l in open(HERE / "fold_1min.csv") if not l.startswith("#"))}
    same = sorted(acc) == sorted(fine) and all(abs(acc[m][0] - float(fine[m]["sum_w"])) <= 1e-6 * acc[m][0] and abs(acc[m][1] - float(fine[m]["sum_wy"])) <= 1e-6 * max(1.0, abs(acc[m][1]))
                                               and acc[m][2] == int(fine[m]["n"]) for m in acc)
    ok("fold_1min.csv rebuilt from windows.csv", same, f"{len(acc)} vs {len(fine)} minutes")

print(f"\n{nchk[0]} checks, {len(fails)} failed")
sys.exit(1 if fails else 0)
