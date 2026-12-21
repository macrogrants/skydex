#!/usr/bin/env python3
"""Offline check of every number in findings/tic-160489521-01.md and its details.md, from the small frozen files next to
this script.

Needs only Python 3 and numpy. Run from the repository root:
    python3 findings/code/tic-160489521-01/verify.py
What it does:
  1. Derived values. summary.json holds every input value with its source (our result files, the independent review's
     result files or text, or a frozen file here) and, for derived values, the operation (half-width of an interval, a
     sum, a percentage, a range over cases, a number read out of a quoted sentence of the review, ...). Each operation
     is re-implemented here and recomputed. "mul" of two literals marks a round number we wrote (a confidence level, a
     threshold, a count we state).
  2. Every number in the text. Each number written in the entry (and in details.md) is listed in summary.json with the
     value and format that produce it; each is re-formatted and compared. Then the text is scanned: every numeric token
     must be one of those, or part of a catalogue identifier, a date, a year, or a label such as "DR4" or "S86".
  3. Data and physics. From the frozen files: the joint depth, the transit counts and the odd/even difference
     (pertransit.csv); the null-calibrated S/N (nullsnr_fit.csv); the sector-to-sector scatter, the weighted mean, the
     sector-86 pull and the sign counts (persector.csv, the independent review's per-sector depths); the plotted bins
     and model (folded_bins.csv, model_curve.csv) and the out-of-transit level; the Gaia DR4 epoch radial velocities
     (gaia_epoch_rv.csv) refitted at the transit period and phase, giving both mass limits (the review's, with K floored
     at zero, and ours, a one-sided quantile of K >= 0 that a negative K tightens); a/R* and Teq from Kepler's law; the
     first predicted transit of TESS sector 117 (BTJD TDB -> UTC); the TRICERATOPS shares; the review's probability
     table; the independent_review.json blocks against their recorded hashes; labels, sections and coordinates.
Not re-derived here (they need archives or long runs): the transit MCMC, the null ephemerides, the pixel fits,
TRICERATOPS, the stellar relations and the Gaia astrometry fits; their outputs are the values in summary.json.
Options (for the factory's own run): --summary FILE, --root DIR (where the text paths in the summary start),
--sources DIR (re-read every input value from the original result files, rebuild folded_bins.csv from windows.csv and
compare every frozen file and the review summary with its original).
Exit code 0 if every check passes.
"""
import argparse, csv, datetime as dt, hashlib, json, math, re, sys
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


def getp(o, path):
    for kk in path.split("/"): o = o[kk]
    return o


def rows(name):
    return list(csv.DictReader(l for l in open(HERE / name, encoding="utf-8") if not l.startswith("#")))


# ------------------------------------------------------------------ 1. derived values
def flat(xs):
    out = []
    for x in xs: out += list(x) if isinstance(x, list) else [x]
    return out

def op(name, xs, pattern=None):
    if name == "halfwidth": return (xs[0][2] - xs[0][0]) / 2
    if name == "plus": return xs[0][2] - xs[0][1]
    if name == "minus": return xs[0][1] - xs[0][0]
    if name in ("idx0", "idx1", "idx2"): return xs[0][int(name[-1])]
    if name == "mul": return xs[0] * xs[1]
    if name == "div": return xs[0] / xs[1]
    if name == "sub": return xs[0] - xs[1]
    if name == "add": return sum(flat(xs))
    if name == "abs": return abs(xs[0])
    if name == "pct": return 100.0 * xs[0]
    if name == "min": return min(flat(xs))
    if name == "max": return max(flat(xs))
    if name == "count": return len(flat(xs))
    if name == "mjd_of_year": return 51544.5 + (xs[0] - 2000.0) * 365.25
    if name == "regex":
        s = xs[0] if isinstance(xs[0], str) else json.dumps(xs[0], ensure_ascii=False)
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
    elif f == "r10": s = f"{int(round(x / 10.0)) * 10}"
    else: s = f.format(x)
    return s.lstrip("-+")

NUM = re.compile(r"\d+(?:[.,:]\d+)*")
DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2})?Z?)?\b|\b\d{2}:\d{2}\b")

def audit(name, text, tokens):
    expl = set()
    for tok, key, f in tokens:
        got = fmtv(val(key), f)
        ok(f"{name}: token {tok} ({key})", got == tok, f"-> {got}")
        expl |= set(NUM.findall(tok)); expl.add(tok)
    t = re.sub(r"https?://\S+", " ", text)
    for ident in sorted(S["identifiers"], key=len, reverse=True): t = re.sub(re.escape(ident) + r"(?![\d.]\d)(?!\d)", " ", t)
    for u in S.get("uat", []): t = t.replace(u, " ")
    t = DATE.sub(" ", t)
    bad = []; nn = 0
    for m in NUM.finditer(t):
        s = m.group(0); a, b = m.start(), m.end(); nn += 1
        pre, pre2, post = t[a - 1:a], t[max(0, a - 2):a], t[b:b + 1]
        if re.match(r"[A-Za-z_]", pre) or re.match(r"[A-Za-z][-‐]", pre2) or re.match(r"[A-Za-z_]", post): continue   # labels: DR4, S86, 2MASS, T14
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
    audit(name, text, spec["tokens"])


# ------------------------------------------------------------------ 3. data and physics
print("3. data and physics")
entry = TXT.get("entry")
G, MSUN, RSUN = 6.674e-11, 1.989e30, 6.957e8
FROZEN = {}
if entry is not None:
    fm = entry.split("\n---\n", 1)[0]; body = entry.split("\n---\n", 1)[1]
    # 3a. per-transit depths of the joint fit
    pt = rows("pertransit.csv")
    d = np.array([float(r["depth_ppm"]) for r in pt]); s = np.array([float(r["err_ppm"]) for r in pt]); w = 1 / s ** 2
    ep = np.array([int(r["epoch"]) for r in pt]); grp = [r["group"] for r in pt]
    jd = float((w * d).sum() / w.sum())
    def wm(m): return float((w[m] * d[m]).sum() / w[m].sum()), float(1 / math.sqrt(w[m].sum()))
    (o, so), (e, se) = wm(ep % 2 == 1), wm(ep % 2 == 0)
    FROZEN.update({"pertransit.csv#n": len(d), "pertransit.csv#n_positive": int((d > 0).sum()), "pertransit.csv#joint_depth": jd,
                   "pertransit.csv#n_2min": sum(g == "2min" for g in grp), "pertransit.csv#n_200s": sum(g == "200s" for g in grp),
                   "pertransit.csv#oddeven_sigma": abs(o - e) / math.hypot(so, se)})
    print(f"   per-transit: {int((d > 0).sum())} of {len(d)} positive, joint {jd:.1f} ppm, odd/even {abs(o - e) / math.hypot(so, se):.2f} sigma")
    # 3b. null-calibrated S/N of the fit
    z = [(float(r["offset_d"]), float(r["z"])) for r in rows("nullsnr_fit.csv")]
    real = z[0][1]; nz = np.array([v for _, v in z[1:]])
    zc = (real - nz.mean()) / nz.std(ddof=1)
    FROZEN.update({"nullsnr_fit.csv#z_cal": float(zc), "nullsnr_fit.csv#n_null": len(nz), "nullsnr_fit.csv#null_max": float(nz.max()),
                   "nullsnr_fit.csv#n_null_ge": int((nz >= real).sum())})
    print(f"   null S/N: real {real:.2f}, {len(nz)} nulls, calibrated {zc:.2f}, largest null {nz.max():.2f}")
    # 3c. depth per sector (the review's, at the 2-min-only ephemeris)
    ps = rows("persector.csv")
    sd = np.array([float(r["depth_ppm"]) for r in ps]); se_ = np.array([float(r["err_ppm"]) for r in ps]); ws = 1 / se_ ** 2
    mean = float((ws * sd).sum() / ws.sum()); emean = float(1 / math.sqrt(ws.sum())); chi2 = float((ws * (sd - mean) ** 2).sum())
    pulls = (sd - mean) / se_; i86 = [i for i, r in enumerate(ps) if r["sector"] == "86"][0]; ffi = np.array([r["series"] == "tspoc_pdc" for r in ps])
    FROZEN.update({"persector.csv#chi2": chi2, "persector.csv#dof": len(sd) - 1, "persector.csv#mean": mean, "persector.csv#mean_err": emean,
                   "persector.csv#n": len(sd), "persector.csv#n_positive": int((sd > 0).sum()), "persector.csv#n_ffi": int(ffi.sum()),
                   "persector.csv#n_ffi_positive": int((sd[ffi] > 0).sum()), "persector.csv#s86": float(sd[i86]), "persector.csv#s86_err": float(se_[i86]),
                   "persector.csv#s86_pull": float(pulls[i86]), "persector.csv#max_pull_is_s86": int(np.argmax(np.abs(pulls)) == i86)})
    print(f"   sectors: chi2 {chi2:.1f} for {len(sd) - 1}, mean {mean:.1f} +- {emean:.1f} ppm, {int((sd > 0).sum())} of {len(sd)} positive, S86 pull {pulls[i86]:+.2f}")
    # 3d. plotted bins and model
    plotted = re.findall(r"^\s+- \[([-\d.]+), ([-\d.]+), ([-\d.]+)\]$", fm, re.M)
    fb = [(r["hours"], r["flux_ppm"], r["err_ppm"]) for r in rows("folded_bins.csv")]
    ok("plotted bins = folded_bins.csv", [tuple(float(x) for x in p_) for p_ in plotted] == [tuple(float(x) for x in f_) for f_ in fb], f"{len(plotted)} vs {len(fb)}")
    mod = re.findall(r"^\s+- \[([-\d.]+), ([-\d.]+)\]$", fm, re.M)
    mc = [(r["hours"], r["model_ppm"]) for r in rows("model_curve.csv")]
    ok("plotted model = model_curve.csv", [tuple(float(x) for x in p_) for p_ in mod] == [tuple(float(x) for x in f_) for f_ in mc], f"{len(mod)} vs {len(mc)}")
    h = np.array([float(r[0]) for r in fb]); f_ = np.array([float(r[1]) for r in fb]); e_ = np.array([float(r[2]) for r in fb])
    oot = np.abs(h) > val("T14"); wo = 1 / e_[oot] ** 2; lev = float((wo * f_[oot]).sum() / wo.sum()); elev = float(1 / math.sqrt(wo.sum()))
    ok("out-of-transit level of the fold is zero (3 sigma)", abs(lev) < 3 * elev, f"{lev:.1f} +- {elev:.1f}")
    ins = np.abs(h) < 0.3 * val("T14"); wi = 1 / e_[ins] ** 2
    print(f"   fold: {len(fb)} bins; out-of-transit level {lev:.1f} +- {elev:.1f} ppm; central {float((wi * f_[ins]).sum() / wi.sum()):.0f} +- {float(1 / math.sqrt(wi.sum())):.0f} ppm")
    hl = re.search(r"highlight_x: \[([-\d.]+), ([-\d.]+)\]", fm)
    ok("highlight = T14/2", abs(float(hl.group(2)) - val("T14") / 2) < 6e-4 and abs(float(hl.group(1)) + val("T14") / 2) < 6e-4)
    # 3e. Gaia DR4 epoch radial velocities: circular orbit that transits at T0 (v = gamma - K sin(2 pi (t - T0) / P))
    rv = rows("gaia_epoch_rv.csv")
    tt = np.array([float(r["bjd_tcb"]) for r in rv]) - 2457000.0; vv = np.array([float(r["rv_kms"]) for r in rv]); ee = np.array([float(r["rv_err_kms"]) for r in rv])
    wr = 1 / ee ** 2; g0 = float((wr * vv).sum() / wr.sum()); chi0 = float((wr * (vv - g0) ** 2).sum())
    FROZEN.update({"gaia_epoch_rv.csv#n": len(tt), "gaia_epoch_rv.csv#chi2_const": chi0, "gaia_epoch_rv.csv#gamma": g0, "gaia_epoch_rv.csv#gamma_err": float(1 / math.sqrt(wr.sum()))})
    def phi(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
    def kfit(P, T0, scale):
        A = np.vstack([np.ones_like(tt), -np.sin(2 * np.pi * (tt - T0) / P)]).T
        cov = np.linalg.inv(A.T @ (A * wr[:, None])); beta = cov @ (A.T @ (wr * vv))
        if scale == "const": sc = max(1.0, math.sqrt(chi0 / (len(tt) - 1)))
        else: sc = max(1.0, math.sqrt(float((wr * (vv - A @ beta) ** 2).sum()) / (len(tt) - 2)))
        return float(beta[1]), float(math.sqrt(cov[1, 1]) * sc)
    def kms_per_msun(P_d, M1, M2):                                   # the review's relation (edge-on, circular, M2 in the total mass)
        return (2 * math.pi * G / (P_d * 86400.0)) ** (1 / 3) * M2 * 1.98847e30 / ((M1 + M2) * 1.98847e30) ** (2 / 3) / 1000.0
    def mass_from_K(K, P_d, M1):
        m2 = 0.001
        for _ in range(60): m2 = K / kms_per_msun(P_d, M1, m2) * m2
        return m2
    # the review: its all-data ephemeris, errors scaled by the constant-model chi2, K floored at zero + 3 sigma
    Kr, sKr = kfit(val("rv_P_rev"), val("rv_T0_rev"), "const")
    FROZEN.update({"gaia_epoch_rv.csv#K_rev": Kr, "gaia_epoch_rv.csv#K_rev_err": sKr, "gaia_epoch_rv.csv#K3_rev": max(Kr, 0.0) + 3 * sKr,
                   "gaia_epoch_rv.csv#M3_rev": mass_from_K(max(Kr, 0.0) + 3 * sKr, val("rv_P_rev"), val("rv_M1_rev")) * 1047.57})
    # ours: the pipeline's ephemeris, errors scaled by the orbit-fit chi2, one-sided 3-sigma quantile of K truncated at 0
    Ko, sKo = kfit(val("P"), val("T0"), "fit")
    tail = (1 - phi(-Ko / sKo)) * (1 - 0.99865); a_, b_ = -10.0, 10.0
    for _ in range(200):
        m_ = 0.5 * (a_ + b_)
        if 1 - phi(m_) > tail: a_ = m_
        else: b_ = m_
    K3o = max(Ko + sKo * 0.5 * (a_ + b_), 0.0)
    FROZEN.update({"gaia_epoch_rv.csv#K_ours": Ko, "gaia_epoch_rv.csv#M3_ours": K3o / val("kms_per_mjup_ours")})
    print(f"   Gaia RVs: {len(tt)} epochs, chi2 {chi0:.1f}; review K = {Kr:+.3f} +- {sKr:.3f} km/s -> < {FROZEN['gaia_epoch_rv.csv#M3_rev']:.2f} M_Jup; ours K = {Ko:+.3f} -> < {K3o / val('kms_per_mjup_ours'):.2f} M_Jup")
    # 3f. orbit from Kepler's law with our star
    a = (G * val("M_star") * MSUN * (val("P") * 86400) ** 2 / (4 * math.pi ** 2)) ** (1 / 3); aR = a / (val("R_star") * RSUN)
    teq = val("Teff") * math.sqrt(1 / (2 * aR))
    ok("a/R* from Kepler's law (posterior median within 2%)", abs(aR / val("aR") - 1) < 0.02, f"{aR:.2f} vs {val('aR'):.2f}")
    ok("Teq (zero albedo, full redistribution) within 15 K", abs(teq - val("teq")) < 15, f"{teq:.0f}")
    print(f"   orbit: a/R* {aR:.2f}, Teq {teq:.0f} K, transit probability {1 / aR:.3f}")
    # 3g. first transit of TESS sector 117 from the review's ephemeris (BTJD TDB -> UTC, 69.184 s), to the minute
    n117 = round((val("nx_tc117") - val("rv_T0_rev")) / val("rv_P_rev"))
    ok("S117 first transit within a minute of T0 + n P", abs(val("rv_T0_rev") + n117 * val("rv_P_rev") - val("nx_tc117")) * 1440 < 1.0)
    u = dt.datetime(2000, 1, 1, 12) + dt.timedelta(days=val("nx_tc117") + 2457000.0 - 2451545.0, seconds=-69.184)
    ok(f"S117 first transit {S['next_utc']} UTC", u.strftime("%Y-%m-%d %H:%M") == S["next_utc"], u.strftime("%Y-%m-%d %H:%M"))
    # 3h. TRICERATOPS shares (ours, localised, eclipsing binaries on the target dropped)
    ok("planet on the target = TP + PTP + DTP", abs(val("tp_ours") + val("ptp_ours") + val("dtp_ours") - val("pon_ours")) < 1e-9)
    ok("planet on the target = 1 - FPP", abs(1 - val("fpp_ours") - val("pon_ours")) < 1e-6)
    ok("FPP is carried by STP (all else < 0.001)", 0 <= val("fpp_ours") - val("stp_ours") < 1e-3)
    ok("FPP range = the 3 runs", val("fpp_lo") == min(val("fpp_runs")) and val("fpp_hi") == max(val("fpp_runs")) and len(val("fpp_runs")) == int(val("tri_runs")))
    # 3i. the review's probability table
    ok("p(planet) = 1 - p(false alarm) - p(astrophysical false positive)", abs(1 - val("pr_fa") - val("pr_fp") - val("pr_pl")) < 1e-3)
    split = sum(val(k) for k in ("pr_pc", "pr_ebc", "pr_bg", "pr_ebt"))
    ok("false-positive rows sum to the total (review rounding, 0.002)", abs(split - val("pr_fp")) < 2e-3, f"{split:.4f} vs {val('pr_fp')}")
    # 3j. independent_review.json: copied blocks against their recorded hashes; counts; values after the pipeline rerun
    IR = json.load(open(HERE / "independent_review.json", encoding="utf-8"))
    def hsh(o): return hashlib.sha256(json.dumps(o, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    for k, hv in S["review_hashes"].items(): ok(f"independent_review.json: {k} unchanged copy of the review", hsh(getp(IR, k)) == hv)
    kinds = {}
    for c in IR["corrections"]["list"]: kinds[c["kind"]] = kinds.get(c["kind"], 0) + 1
    ok("independent_review.json: corrections tally", IR["corrections"]["n"] == len(IR["corrections"]["list"]) == int(val("n_corr")) and kinds == IR["corrections"]["by_kind"], str(kinds))
    for k, row in IR["after_pipeline_rerun"].items(): ok(f"independent_review.json: after_pipeline_rerun {k}", row["value"] == val(row["key"]))
    for k, row in IR["p_astro_fp_split"].items(): ok(f"independent_review.json: p split {k}", row == [val(x) for x in S["p_split_keys"][k]])
    # 3k. frozen values
    for k, v in V.items():
        if "frozen" in v:
            got = FROZEN[v["frozen"]]
            ok(f"frozen {k} ({v['frozen']})", math.isclose(got, v["value"], rel_tol=1e-6, abs_tol=1e-9), f"{got} vs {v['value']}")
    ok("all 25 sectors positive, S86 the largest pull", FROZEN["persector.csv#n_positive"] == FROZEN["persector.csv#n"] == 25 and FROZEN["persector.csv#max_pull_is_s86"] == 1)
    ok("pipeline's FFI check p = 1 / (1 + 200 nulls)", abs(1 / (1 + val("ffi_old_K")) - val("ffi_old_p")) < 1e-12)
    # 3l. coordinates, labels, sections
    gf = lambda k: float(re.search(rf"^\s*{k}:\s*([-\d.]+)", fm, re.M).group(1))
    ok("coords = Gaia DR4", abs(gf("ra_deg") - val("ra")) < 1e-7 and abs(gf("dec_deg") - val("dec")) < 1e-7)
    ok("epoch_mjd = Gaia DR4 reference epoch (J2017.5)", abs(gf("epoch_mjd") - val("epoch_mjd")) < 1e-3 and abs(val("epoch_mjd") - 57936.375) < 1e-9)
    ok("label 'Planet candidate, not validated'", re.search(r'^claim: "Planet candidate, not validated', fm, re.M) is not None)
    ok("claim_type is a recovery", re.search(r'^claim_type: "recovery', fm, re.M) is not None)
    ok("discoverer and discovered_date", re.search(r"^discoverer: '@dazca'$", fm, re.M) is not None and re.search(r"^discovered_date: '2026-12-19'$", fm, re.M) is not None)
    ok("first summary row is the prior reports", re.search(r"^summary_rows:\n- label: prior reports\n", fm, re.M) is not None)
    ok("eumemic credited in claim, claim_type, found_by and the first section",
       all(re.search(rf"^{k}: .*eumemic/exoplanets.*2026-10-08", fm, re.M) for k in ("claim", "claim_type")) and re.search(r"^  found_by: .*eumemic/exoplanets.*2026-10-08", fm, re.M) is not None
       and "eumemic/exoplanets" in body.split("## Evidence")[0])
    ok("not called a discovery", re.search(r"not a discovery", fm + body) is not None and not re.search(r"(?i)\bnew planet\b|\bwe discover", fm + body))
    src = re.search(r"^  sources:\n((?:  - .*\n)+)", fm + "\n", re.M).group(1)
    ok("known_check sources: only sources that answered", not re.search(r"SIMBAD|OpenAlex|ADS\b|literature|simbad", src), src[:200])
    ok("no template leftovers", "masked: []" not in entry and "[]" not in body)
    ok("standard Skydex sections, in order", re.findall(r"^## (.+)$", body, re.M) == S["sections"])
    nw = len(body.split()); ok("body near 250-500 words (at most 600)", 250 <= nw <= 600, f"{nw}"); print(f"   body: {nw} words")


# ------------------------------------------------------------------ 4. (factory only) inputs against the original files
def src_get(src, spec):
    root, rest = spec.split(":", 1); fn, _, path = rest.partition("#")
    f = {"ours": src, "review": src / "s4"}[root] / fn
    if fn.endswith(".md"):                                     # a number read out of the review's text
        return float(re.search(path, f.read_text(encoding="utf-8")).group(1))
    if f not in cache: cache[f] = json.loads(f.read_text(encoding="utf-8"))
    o = cache[f]; parts = [kk for kk in path.split("/") if kk]; i = 0
    while i < len(parts):                                       # keys may contain '/': join greedily
        if isinstance(o, list): o = o[int(parts[i])]; i += 1; continue
        j = i + 1
        while "/".join(parts[i:j]) not in o:
            j += 1
            if j > len(parts): raise KeyError(path)
        o = o["/".join(parts[i:j])]; i = j
    if isinstance(o, str):
        try: o = float(o)
        except ValueError: pass
    return o

if args.sources:
    print("4. inputs re-read from the original result files")
    src = Path(args.sources); cache = {}; nsrc = 0
    for k, v in V.items():
        if "source" not in v: continue
        o = src_get(src, v["source"])
        same = (o == v["value"]) or (isinstance(o, float) and isinstance(v["value"], float) and math.isclose(o, v["value"], rel_tol=1e-12))
        ok(f"source {k}", same, v["source"]); nsrc += 1
    print(f"   {nsrc} inputs match their files")
    for fn in ("pertransit.csv", "nullsnr_fit.csv"):
        ok(f"{fn} = the pipeline's file", (HERE / fn).read_bytes() == (src / fn).read_bytes())
    orig = list(csv.DictReader(open(src / "gaia_epoch_rv.csv", encoding="utf-8")))
    ok("gaia_epoch_rv.csv = the pipeline's valid Gaia DR4 epochs", [(r["bjd_tcb"], r["rv_kms"], r["rv_err_kms"]) for r in orig] == [(r["bjd_tcb"], r["rv_kms"], r["rv_err_kms"]) for r in rows("gaia_epoch_rv.csv")])
    s14 = json.loads((src / "s4" / "s4_14b_persector.json").read_text(encoding="utf-8"))["per_sector"]
    ok("persector.csv = the review's per-sector depths", sorted((k[1:], x["series"], x["depth_ppm"], x["err_ppm"]) for k, x in s14.items())
       == sorted((r["sector"], r["series"], float(r["depth_ppm"]), float(r["err_ppm"])) for r in rows("persector.csv")))
    # the plotted bins, rebuilt from the pipeline's transit windows (as factory/pipeline/s5_writeup.py does)
    P, T0, half_h, bin_min = val("P"), val("T0"), val("fold_half_h"), val("fold_bin_min")
    t, y, e = [], [], []
    for r in csv.DictReader(l for l in open(src / "windows.csv") if not l.startswith("#")):
        hh = ((float(r["btjd"]) - T0 + 0.5 * P) % P - 0.5 * P) * 24
        if abs(hh) < half_h: t.append(hh); y.append(float(r["rel_flux_ppm"])); e.append(float(r["err_ppm"]))
    t, y, e = map(np.array, (t, y, e)); w = 1 / e ** 2; edges = np.arange(-half_h, half_h + 1e-9, bin_min / 60); rb = []
    for a, b in zip(edges[:-1], edges[1:]):
        m = (t >= a) & (t < b)
        if m.sum() >= 5: rb.append((round(float(a + b) / 2, 3), round(float((w[m] * y[m]).sum() / w[m].sum()), 1), round(float(1 / math.sqrt(w[m].sum())), 1)))
    ok("folded_bins.csv rebuilt from windows.csv", rb == [(float(r["hours"]), float(r["flux_ppm"]), float(r["err_ppm"])) for r in rows("folded_bins.csv")], f"{len(rb)} bins")
    VJ = json.loads((src / "s4" / "verdict.json").read_text(encoding="utf-8")); IR = json.load(open(HERE / "independent_review.json", encoding="utf-8"))
    for k, path in S["review_copies"].items():
        ok(f"independent_review.json: {k} = verdict.json {path}", getp(IR, k) == getp(VJ, path))

print(f"\n{nchk[0]} checks, {len(fails)} failed")
sys.exit(1 if fails else 0)
