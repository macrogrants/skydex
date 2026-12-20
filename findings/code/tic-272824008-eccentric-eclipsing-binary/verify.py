"""Reproducible checks for findings/tic-272824008-eccentric-eclipsing-binary.md
(TIC 272824008 = Gaia DR3/DR4 2012675452206270848). Standard library only.

    python3 verify.py          # exit code 0 = every check passes

Inputs (this folder): tess_eclipse_windows.csv (TESS FFI photometry within 2 d of the two TESS eclipses),
photometry_tess.csv and photometry_ground.csv (all epochs with dip / normal flags). Every time t is JD - 2457000 on the
instrument's own system (TIME_SYSTEM below): only TESS times are BTJD = BJD_TDB - 2457000; ZTF and WISE are UTC MJD
(not barycentric), ASAS-SN is the Sky Patrol bjd column, Gaia is BJD(TCB). The offsets (< 9 min) are far below the
14-20 h eclipse durations, so the non-TESS times are not converted.
dip_epochs.csv (faint epochs merged per instrument and night), measurements.json (recorded results).

1. Trapezoid fits to the TESS Sector 24 and 78 eclipses: mid-time, total duration T14, depth.
2. Two-family linear ephemeris, P = 144.507 d. The S78 eclipse (longer, deeper) is the primary and the S24 eclipse
   the secondary. Every independent faint epoch (ZTF, ASAS-SN, Gaia DR4, NEOWISE, TESS) must lie within
   T14/2 + 3 sigma_P|k| of a predicted eclipse of one family.
3. No contradiction: no normal-brightness point from any survey lies in the central 70 % of a predicted eclipse.
4. Period range: every P on a 0.0005 d grid that keeps checks 2-3 with the TESS-measured windows. The quoted
   P +- sigma is the uniform sigma (width / sqrt 12) of the wider 144.482-144.532 d envelope allowed with free window widths.
5. Orbit at P = 144.507 d: phase of the secondary, e cos(omega) (first order and Sterne), the timing-only minimum e
   (e sin(omega) = 0), and e sin(omega) and e from the duration ratio assuming equal chords.
6. The lone AllWISE faint exposure (t = -1417.74, AllWISE UTC MJD - 56999.5) is not one of these eclipses: exposures normal in both W1 and W2 bracket it
   more tightly than the shortest eclipse lasts, and it lies 52 d from the nearest predicted eclipse.
7. The recorded random-time trials (blind_scan.py, a conditional test) give no trial reaching the observed score.
"""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
TIME_SYSTEM = {"TESS": "BTJD", "ZTF": "UTC MJD - 56999.5", "ASASSN": "Sky Patrol bjd - 2457000",
               "Gaia": "BJD(TCB) - 2457000", "NEOWISE": "UTC MJD - 56999.5"}
P_CLAIM, SIG_P = 144.507, 0.014
CORE = 0.70
results = []


def check(name, ok, value):
    results.append(bool(ok))
    print(f"{'OK  ' if ok else 'FAIL'}  {name}: {value}")


def rows(name):
    with open(HERE / name, newline="") as f:
        return list(csv.DictReader(f))


def median(v):
    s = sorted(v)
    n = len(s)
    return s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


# ------------------------------------------------------------------ 1. TESS trapezoid fits
def trap(t, t0, depth, T14, T12, base):
    T12 = min(max(T12, 1e-3), T14 / 2)
    x = abs(t - t0)
    y = 1.0 if x <= T14 / 2 - T12 else min(max((T14 / 2 - x) / T12, 0.0), 1.0)
    return base * (1 - depth * y)


def nelder_mead(fun, x0, step, max_iter=5000, tol=1e-12):
    n = len(x0)
    pts = [list(x0)] + [[x0[j] + (step[j] if j == i else 0.0) for j in range(n)] for i in range(n)]
    vals = [fun(p) for p in pts]
    for _ in range(max_iter):
        order = sorted(range(n + 1), key=lambda i: vals[i])
        pts, vals = [pts[i] for i in order], [vals[i] for i in order]
        if vals[-1] - vals[0] <= tol * (abs(vals[0]) + 1e-30):
            break
        c = [sum(p[j] for p in pts[:-1]) / n for j in range(n)]
        xr = [2 * c[j] - pts[-1][j] for j in range(n)]
        fr = fun(xr)
        if fr < vals[0]:
            xe = [3 * c[j] - 2 * pts[-1][j] for j in range(n)]
            fe = fun(xe)
            pts[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = [c[j] + 0.5 * ((xr[j] if fr < vals[-1] else pts[-1][j]) - c[j]) for j in range(n)]
            fc = fun(xc)
            if fc < min(fr, vals[-1]):
                pts[-1], vals[-1] = xc, fc
            else:
                for i in range(1, n + 1):
                    pts[i] = [pts[0][j] + 0.5 * (pts[i][j] - pts[0][j]) for j in range(n)]
                    vals[i] = fun(pts[i])
    i = min(range(n + 1), key=lambda k: vals[k])
    return pts[i], vals[i]


def fit_tess(sector, tguess):
    data = [(float(r["btjd"]), float(r["flux"])) for r in rows("tess_eclipse_windows.csv") if int(r["sector"]) == sector]
    norm = median([f for t, f in data if abs(t - tguess) > 0.8])
    data = [(t, f / norm) for t, f in data]

    def sse(p):
        return sum((f - trap(t, *p)) ** 2 for t, f in data)

    p, v = [tguess, 0.25, 0.35, 0.05, 1.0], None
    for _ in range(3):                                      # restarts from the current best
        p, v = nelder_mead(sse, p, [0.02, 0.03, 0.05, 0.02, 0.002])
    return dict(t0=p[0], depth=p[1], T14=p[2], T12=min(max(p[3], 1e-3), p[2] / 2), n=len(data),
                rms=math.sqrt(v / len(data)))


M = json.load(open(HERE / "measurements.json"))
rec = {f["sector"]: f for f in M["tess_trapezoid_fits"]}
fits = {}
for sec, tg in ((24, 1971.54), (78, 3443.05)):
    f = fit_tess(sec, tg)
    fits[sec] = f
    r = rec[sec]
    ok = abs(f["t0"] - r["t0"]) < 0.002 and abs(f["T14"] - r["T14_d"]) < 0.01 and abs(f["depth"] - r["depth"]) < 0.01
    check(f"TESS S{sec} trapezoid (n={f['n']})", ok,
          f"t0 {f['t0']:.4f} BTJD, T14 {f['T14'] * 24:.2f} h, depth {f['depth']:.3f}, ingress {f['T12'] * 24:.1f} h "
          f"(recorded t0 {r['t0']:.4f}, T14 {r['T14_h']:.2f} h, depth {r['depth']:.3f})")
check("the S24 and S78 eclipses differ in duration (two eclipse families, not one)",
      fits[78]["T14"] - fits[24]["T14"] > 0.1, f"{fits[78]['T14'] * 24:.1f} h vs {fits[24]['T14'] * 24:.1f} h")

FAM = {"A (primary, S78)": (fits[78]["t0"], fits[78]["T14"]), "B (secondary, S24)": (fits[24]["t0"], fits[24]["T14"])}


def nearest(t, P, sig_p):
    best = None
    for name, (t0, W) in FAM.items():
        k = round((t - t0) / P)
        dt = t - (t0 + k * P)
        sig = max(abs(k) * sig_p, 0.002)
        o = dict(family=name, k=k, dt=dt, half=W / 2, sig=sig, inside=abs(dt) <= W / 2 + 3 * sig)
        if best is None or abs(dt) - W / 2 < abs(best["dt"]) - best["half"]:
            best = o
    return best


# ------------------------------------------------------------------ 2. faint epochs on the ephemeris
dips = rows("dip_epochs.csv")
test = [d for d in dips if int(d["night"]) != 0]           # night 0 = the lone AllWISE exposure (check 6)
n_in = 0
for d in test:
    t = float(d["t"])
    o = nearest(t, P_CLAIM, SIG_P)
    n_in += o["inside"]
    print(f"      {d['inst']:<11} t {t:9.3f} [{TIME_SYSTEM[d['inst'].split('_')[0]]}]  dm {float(d['dm_max']):.2f} mag  family {o['family'][0]}  "
          f"cycle {o['k']:+d}  dt {o['dt']:+.3f} d  (half-T14 {o['half']:.3f}, 3 sigma {3 * o['sig']:.3f})")
nights = sorted({int(d["night"]) for d in test})
check("every faint epoch (excluding the lone AllWISE exposure) falls in a predicted eclipse", n_in == len(test),
      f"{n_in}/{len(test)} epochs on {len(nights)} nights, surveys "
      f"{', '.join(sorted({d['survey'] for d in test}))}")

# ------------------------------------------------------------------ 3. contradictions
normal = [(r["inst"], float(r["t"])) for name in ("photometry_tess.csv", "photometry_ground.csv")
          for r in rows(name) if int(r["normal"]) == 1]


def contradictions(P):
    bad = []
    for inst, t in normal:
        for name, (t0, W) in FAM.items():
            k = round((t - t0) / P)
            if abs(t - (t0 + k * P)) <= CORE * W / 2:
                bad.append((inst, round(t, 3), name[0], k))
    return bad


bad = contradictions(P_CLAIM)
check("no normal-brightness point in the core of any predicted eclipse", not bad,
      f"{len(normal)} normal points tested, {len(bad)} in a core" + (f": {bad[:5]}" if bad else ""))

# ------------------------------------------------------------------ 4. allowed period range
ok_p = []
for i in range(441):
    P = 144.40 + 0.0005 * i
    if all(nearest(float(d["t"]), P, 0.0)["inside"] for d in test) and not contradictions(P):
        ok_p.append(P)
lo, hi = (min(ok_p), max(ok_p)) if ok_p else (float("nan"), float("nan"))
pc, ps = (lo + hi) / 2, (hi - lo) / math.sqrt(12)
check("allowed periods (TESS-measured windows, no contradictions) contain the claimed P", bool(ok_p) and lo <= P_CLAIM <= hi,
      f"P = {lo:.4f}-{hi:.4f} d (centre {pc:.3f}, uniform sigma {ps:.3f} d); the bounds are set by single normal "
      f"points about 5 h from a predicted secondary mid-eclipse (conditional on the supplied times)")
check("the quoted P +- sigma (uniform sigma of the 144.482-144.532 d free-width envelope) is the more conservative interval",
      P_CLAIM - 2 * SIG_P <= lo and hi <= P_CLAIM + 2 * SIG_P and SIG_P >= ps,
      f"{lo:.3f}-{hi:.3f} d lies inside {P_CLAIM} +- 2 x {SIG_P} d")

# ------------------------------------------------------------------ 5. orbit
tA, tB = fits[78]["t0"], fits[24]["t0"]
phi2 = ((tB - tA) / P_CLAIM) % 1.0
r_dur = fits[24]["T14"] / fits[78]["T14"]
esw = (r_dur - 1) / (r_dur + 1)


def sterne(ecw, esw):
    e2 = ecw ** 2 + esw ** 2
    s = math.sqrt(1 - e2)
    return 0.5 + (math.atan2(ecw, s) + ecw * s / (1 - esw ** 2)) / math.pi


def solve_ecw(esw):
    a, b = -0.8, 0.8
    for _ in range(80):                                     # bisection: sterne() rises monotonically with e cos w
        m = 0.5 * (a + b)
        a, b = (m, b) if sterne(m, esw) < phi2 else (a, m)
    return 0.5 * (a + b)


ecw = solve_ecw(esw)
e_min = solve_ecw(0.0)                                      # smallest e the timing allows (edge-on, e sin w = 0)
ecw1 = math.pi / 2 * (phi2 - 0.5)
check("secondary eclipse is far from phase 0.5 (eccentric orbit)", abs(phi2 - 0.5) > 0.25 and e_min > 0.5,
      f"phase {phi2:.4f}; e cos w = {ecw1:.3f} (first order), {ecw:.3f} (Sterne, with e sin w); timing alone requires "
      f"e >= {e_min:.3f}; equal chords give e sin w = {esw:.3f} (duration ratio {r_dur:.3f}) and e = {math.hypot(ecw, esw):.3f}")
rec_o = M["orbit"]
check("recorded orbit values (measurements.json) match this recomputation at P = 144.507 d",
      abs(rec_o["secondary_phase"] - phi2) < 2e-4 and abs(rec_o["e_min_timing_only"] - e_min) < 2e-3
      and abs(rec_o["e_equal_chords"] - math.hypot(ecw, esw)) < 2e-3,
      f"recorded phase {rec_o['secondary_phase']:.4f}, e_min {rec_o['e_min_timing_only']:.3f}, e (equal chords) {rec_o['e_equal_chords']:.3f}")

# ------------------------------------------------------------------ 6. the AllWISE exposure
t_aw = next(float(d["t"]) for d in dips if int(d["night"]) == 0)
wise = {}
for r in rows("photometry_ground.csv"):
    if r["inst"] in ("NEOWISE_W1", "NEOWISE_W2") and abs(float(r["t"]) - t_aw) <= 0.5:
        wise.setdefault(round(float(r["t"]), 6), {})[r["inst"][-2:]] = int(r["normal"])
both = [t - t_aw for t, b in wise.items() if b.get("W1") == 1 and b.get("W2") == 1]
w2 = [t - t_aw for t, b in wise.items() if b.get("W2") == 1]
bb, ba = min(-x for x in both if x < 0), min(x for x in both if x > 0)
span_h = (bb + ba) * 24
check("the lone AllWISE faint exposure is not one of these eclipses (W1+W2 normal exposures on both sides)",
      span_h < min(fits[24]["T14"], fits[78]["T14"]) * 24 and abs(nearest(t_aw, P_CLAIM, SIG_P)["dt"]) > 10,
      f"W1 and W2 both normal {bb * 24:.2f} h before and {ba * 24:.2f} h after t = {t_aw:.2f} [AllWISE UTC MJD - 56999.5] ({span_h:.1f} h apart; W2 alone also "
      f"{min(x for x in w2 if x > 0) * 24:.2f} h after), against eclipses of {fits[24]['T14'] * 24:.1f}-{fits[78]['T14'] * 24:.1f} h; "
      f"{abs(nearest(t_aw, P_CLAIM, SIG_P)['dt']):.0f} d from the nearest predicted eclipse; a shorter unrelated dip is not excluded")

# ------------------------------------------------------------------ 7. recorded false-alarm trials
fap = M["false_alarm"]
hist = {int(k): int(v) for k, v in fap["trial_best_hist"].items()}
n_tr, obs = sum(hist.values()), fap["observed_best"]
n_ge = sum(v for k, v in hist.items() if k >= obs)
check("random-time trials: none reaches the observed score", n_tr == fap["n_trials"] and n_ge == 0,
      f"0/{n_tr} trials reach {obs} nights (trial maximum {max(hist)}); one-sided 95% upper limit "
      f"{1 - 0.05 ** (1 / n_tr):.4f} on the false-alarm rate of this conditional test")
rep = M["false_alarm_reproduction"]
check("reproduction from this folder's CSVs: no trial reaches the observed score either",
      sum(rep["trial_best_hist"].values()) == rep["n_trials"] and max(int(k) for k in rep["trial_best_hist"]) < rep["observed_best"],
      f"{rep['n_trials']} trials with the same seeds (not independent), best trial score "
      f"{max(int(k) for k in rep['trial_best_hist'])}; blind best P {rep['blind_best_P']:.3f} d")
check("blind scan best period within 0.05 d of the claim", abs(M["blind_scan"]["best_P"] - P_CLAIM) < 0.05,
      f"{M['blind_scan']['best_P']:.3f} d covering {M['blind_scan']['best_score']} dip nights")

print("ALL CHECKS PASS" if all(results) else f"{results.count(False)} CHECK(S) FAILED")
raise SystemExit(0 if all(results) else 1)
