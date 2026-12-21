#!/usr/bin/env python3
"""Offline, standard-library checks of the numbers quoted in the entry, from the bundled CSV/JSON files:
galaxy-sector and injection totals, pooled automated-stage recovery by peak T, per-sector 50% recovery magnitudes,
survivor total, the known-SN control outcomes, and the blinded visual-step test (visual_step.csv) with the end-to-end recovery."""
import csv, json, os, statistics
H = os.path.dirname(os.path.abspath(__file__))
rd = lambda f: list(csv.DictReader(l for l in open(os.path.join(H, f)) if not l.startswith("#")))
cov = json.load(open(os.path.join(H, "coverage.json")))
ps, grid, surv, sn = rd("per_sector.csv"), rd("efficiency_grid.csv"), rd("sector_survivors.csv"), rd("known_sn_controls.csv")
ok = True
def check(name, cond, val):
    global ok
    ok &= bool(cond); print(f"{'OK ' if cond else 'BAD'} {name}: {val}")
check("sectors", len(ps) == 18, len(ps))
check("galaxy-sectors 10-150 Mpc", sum(int(r["n_gal_sectors"]) for r in ps) == cov["galaxy_sectors"] == 209138, cov["galaxy_sectors"])
check("unique galaxies", cov["unique_galaxies"] == 79687, cov["unique_galaxies"])
nf = cov["unique_galaxies_by_dist_flag"]; check("photo-z galaxies (GLADE+ flag 1)", nf.get("1") == 62486, nf)
n = sum(int(r["n"]) for r in grid); check("injections in grid", n == cov["injections"] == 64512, n)
m50 = statistics.median(float(r["m50_all"]) for r in ps); check("median 50% recovery T", abs(m50 - 18.47) < 0.01, round(m50, 3))
halo = rd("efficiency_grid_offnuclear.csv")
quoted = {16.0: (0.742, 0.681), 19.0: (0.284, 0.136)}
print("pooled automated-stage recovery by peak T (incl. orbit-edge veto): field+on-star | off-nuclear near galaxies")
for lo in sorted({float(r["T_lo"]) for r in grid}):
    a = [r for r in grid if float(r["T_lo"]) == lo]; b = [r for r in halo if float(r["T_lo"]) == lo]
    ea = sum(int(r["n_rec"]) for r in a) / sum(int(r["n"]) for r in a); eb = sum(int(r["n_rec"]) for r in b) / sum(int(r["n"]) for r in b)
    print(f"   T {lo:.1f}-{lo + 0.5:.1f}: {ea:.3f} | {eb:.3f}")
    if lo in quoted:
        check(f"quoted recovery at T {lo}", abs(ea - quoted[lo][0]) < 0.001 and abs(eb - quoted[lo][1]) < 0.001, (round(ea, 3), round(eb, 3)))
check("survivors inspected", sum(int(r["survivors_visually_inspected"]) for r in surv) == 659, sum(int(r["survivors_visually_inspected"]) for r in surv))
ninc = sum(int(r["pixel_test_inconclusive"]) for r in surv); check("retired on the visual look after an inconclusive pixel test", ninc == 344, ninc)
nreal = sum(int(r["real"]) for r in surv); check("real (non-kilonova) transients among survivors", nreal == 1, nreal)
det = [r["SN"] for r in sn if r["outcome"].startswith("DETECTED")]
check("Fausnaugh+2021 SNe Ia", len(sn) == 24, f"{len(sn)} listed; detected: {det}")
vs = rd("visual_step.csv")
def wilson(k, n, z=1.96):
    p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den; h = z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5 / den
    return p, max(0.0, c - h), min(1.0, c + h)
eye, eys = {}, {}
for r in vs:
    f = float(r["pool_near_frac"]); nn, nf = int(r["n_near"]), int(r["n_far"])
    for tag, kn, kf, col, store in (("kept", int(r["kept_near"]), int(r["kept_far"]), "eye", eye), ("called real", int(r["strict_near"]), int(r["strict_far"]), "eye_strict", eys)):
        wn, wf = wilson(kn, nn), wilson(kf, nf)
        e, lo, hi = (f * a + (1 - f) * b for a, b in zip(wn, wf))
        store[float(r["T_lo"])] = e
        check(f"visual step T {r['T_lo']}-{r['T_hi']} {tag} (reweighted, 95% range)",
              abs(e - float(r[col])) < 0.001 and abs(lo - float(r[col + "_lo"])) < 0.001 and abs(hi - float(r[col + "_hi"])) < 0.001,
              (round(e, 3), round(lo, 3), round(hi, 3)))
check("blinded injections", sum(int(r["n_near"]) + int(r["n_far"]) for r in vs) == 48, sum(int(r["n_near"]) + int(r["n_far"]) for r in vs))
check("quoted kept 0.97 -> 0.32 and called real 0.83 -> 0.00", (round(eye[16.0], 2), round(eye[19.0], 2), round(eys[16.0], 2), round(eys[19.0], 2)) == (0.97, 0.32, 0.83, 0.0),
      (round(eye[16.0], 3), round(eye[19.0], 3), round(eys[16.0], 3), round(eys[19.0], 3)))
def e2e_curve(ey):
    out = []
    for lo in sorted({float(r["T_lo"]) for r in grid}):
        a = [r for r in grid if float(r["T_lo"]) == lo]; ea = sum(int(r["n_rec"]) for r in a) / sum(int(r["n"]) for r in a)
        out.append((lo + 0.25, ea * ey[16.0 if lo < 17 else 17.0 if lo < 18 else 18.0 if lo < 19 else 19.0]))
    return out
def t50(c): return next((t0 + (e0 - 0.5) / (e0 - e1) * (t1 - t0)) for (t0, e0), (t1, e1) in zip(c, c[1:]) if e0 >= 0.5 > e1)
for tag, ey, first, last, x50 in (("kept", eye, 0.72, 0.09, 17.6), ("called real", eys, 0.62, 0.0, 17.2)):
    c = e2e_curve(ey); print(f"end-to-end field recovery ({tag}):", [(t, round(e, 3)) for t, e in c])
    check(f"quoted end-to-end ({tag}) {first} -> {last}", round(c[0][1], 2) == first and round(c[-1][1], 2) == last, (round(c[0][1], 3), round(c[-1][1], 3)))
    check(f"end-to-end 50% crossing ({tag}) T ~ {x50}", round(t50(c), 1) == x50, round(t50(c), 2))
vt = {r["pixel_test"]: r for r in rd("visual_step_by_pixel_test.csv")}
check("inconclusive-pixel-test injections kept by eye: 3 of 17", (int(vt["INCONCLUSIVE"]["injected_kept"]), int(vt["INCONCLUSIVE"]["n_injected"])) == (3, 17), vt["INCONCLUSIVE"])
check("real survivors kept (unclear): 3 of 47", sum(int(r["real_kept"]) for r in vt.values()) == 3 and sum(int(r["n_real"]) for r in vt.values()) == 47, sum(int(r["real_kept"]) for r in vt.values()))
uf = rd("unclear_followup.csv")
check("unclear real survivors followed up: 2 ruled out, 1 open", len(uf) == 3 and sum(r["outcome"] == "ruled out" for r in uf) == 2 and sum(r["outcome"] == "open" for r in uf) == 1, [r["outcome"] for r in uf])
print("ALL CHECKS PASS" if ok else "CHECK FAILED")
