#!/usr/bin/env python3
"""Check that archival trans-Neptunian objects posted on Skydex are the same bodies as objects the
Minor Planet Center has designated from Rubin (X05) observations.

Usage: python3 verify_identifications.py --repo <skydex checkout> --distant <Distant.txt> --obscodes <ObsCodes.html>
                                         --pairs pairs.csv [--extra extra_positions.csv] --out identifications.csv
Needs: numpy scipy pyerfa rebound assist naif_de440 requests.
Test 1 (positions): fit one orbit to the published archival positions plus the MPC's positions; then fit the
        archival positions alone and see how far they miss the MPC positions.
Test 2 (elements): fit the MPC's Rubin positions alone, then again holding the published archival elements;
        compare with every other orbit in the same archival catalogue as the control.
"""
import argparse, csv, glob, json, re, sys, warnings
from multiprocessing import Pool
import numpy as np, erfa, requests, rebound, assist, naif_de440
from scipy.optimize import least_squares
warnings.filterwarnings("ignore")
EPH = assist.Ephem(str(naif_de440.de440)); JR = EPH.jd_ref
C = 173.144632674; GMS = 2.9591220828559115e-04; GMB = GMS * 1.00134; EPS = np.radians(23.43927944444)
RE = 6378.137 / 149597870.7; PAR = {}
ROT = np.array([[1, 0, 0], [0, np.cos(EPS), np.sin(EPS)], [0, -np.sin(EPS), np.cos(EPS)]])
SIG = {"X05": 0.05, "W84": 0.10}
wrap = lambda d: (d + 180) % 360 - 180

def tdb(m):
    a, b = erfa.utctai(2400000.5, np.asarray(m, float)); a, b = erfa.taitt(a, b); return (a - 2400000.5) + b + 2400000.5
def body(n, jd):
    p = EPH.get_particle(n, jd - JR); return np.array([p.x, p.y, p.z, p.vx, p.vy, p.vz])
def observer(m, codes):
    m = np.atleast_1d(m).astype(float); jt = tdb(m); out = np.array([body("earth", j)[:3] for j in jt])
    for k, (u, c) in enumerate(zip(m, codes)):
        lon, rc, rs = PAR[c]; tt = jt[k] - 2400000.5; g = erfa.gst06a(2400000.5, u, 2400000.5, tt) + np.radians(lon)
        out[k] += erfa.pnm06a(2400000.5, tt).T @ (np.array([rc * np.cos(g), rc * np.sin(g), rs]) * RE)
    return out, jt
def integ(st, t0, ts):
    ts = np.atleast_1d(ts); o = np.empty((len(ts), 6))
    for sel, s in ((ts >= t0, 1), (ts < t0, -1)):
        idx = np.where(sel)[0]
        if not len(idx): continue
        idx = idx[np.argsort(s * ts[idx])]; sim = rebound.Simulation(); sim.t = t0 - JR
        sim.add(m=0, x=st[0], y=st[1], z=st[2], vx=st[3], vy=st[4], vz=st[5])
        ax = assist.Extras(sim, EPH); ax.forces = ["SUN", "PLANETS"]; sim.dt = s * 5.0
        for i in idx:
            sim.integrate(ts[i] - JR); p = sim.particles[0]; o[i] = [p.x, p.y, p.z, p.vx, p.vy, p.vz]
        ax.detach(sim)
    return o
def resid(st, t0, op, jt, ra, de):
    s = integ(st, t0, jt); r = s[:, :3] - op
    for _ in range(3): r = s[:, :3] - s[:, 3:] * (np.linalg.norm(r, axis=1) / C)[:, None] - op
    d = np.linalg.norm(r, axis=1); a = np.degrees(np.arctan2(r[:, 1], r[:, 0])); b = np.degrees(np.arcsin(r[:, 2] / d))
    return wrap(ra - a) * np.cos(np.radians(de)) * 3600, (de - b) * 3600
def elem(st):
    r, v = ROT @ st[:3], ROT @ st[3:]; rn = np.linalg.norm(r); h = np.cross(r, v); ev = np.cross(v, h) / GMB - r / rn; e = np.linalg.norm(ev)
    n = np.array([-h[1], h[0], 0]); w = np.degrees(np.arccos(np.clip(n @ ev / np.linalg.norm(n) / e, -1, 1))); w = -w if ev[2] < 0 else w
    return np.array([1 / (2 / rn - v @ v / GMB), e, np.degrees(np.arccos(h[2] / np.linalg.norm(h))), np.degrees(np.arctan2(n[1], n[0])) % 360, w % 360])
def fit(x0, t0, op, jt, ra, de, sg, hold=None):
    R = np.linalg.norm(x0[:3]); sc = np.array([1e-5 * R] * 3 + [1e-7 * R] * 3)
    def f(p):
        dx, dy = resid(x0 + p * sc, t0, op, jt, ra, de); q = np.r_[dx / sg, dy / sg]; e = elem(x0 + p * sc)
        if hold is None: return np.append(q, max(0, e[1] - 0.98) * 100)
        d = e - hold[0]; d[3:] = wrap(d[3:]); return np.r_[q, d / hold[1]]
    s = least_squares(f, np.zeros(6), x_scale="jac", max_nfev=60); n = 2 * len(ra)
    return x0 + s.x * sc, s.fun[:n], np.linalg.pinv(s.jac.T @ s.jac) * np.outer(sc, sc)
def mjd(t):
    y, mo, d, h, mi, s = re.match(r"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):([\d.]+)", t).groups()
    return erfa.cal2jd(int(y), int(mo), int(d))[1] + (int(h) + int(mi) / 60 + float(s) / 3600) / 24
def published(repo):
    out = {}
    for f in sorted(glob.glob(repo + "/findings/**/*.psv", recursive=True)):
        hd = None
        for l in open(f, errors="ignore"):
            if l[:1] in "#!" or "|" not in l: continue
            c = [z.strip() for z in l.rstrip("\n").split("|")]
            if "obsTime" in c: hd = c; continue
            if not hd: continue
            r = dict(zip(hd, c)); k = r.get("trkSub") or r.get("provID")
            try: o = (mjd(r["obsTime"]), float(r["ra"]), float(r["dec"]), r["stn"])
            except Exception: continue
            if k: out.setdefault(k, {})[(o[3], round(o[0], 5))] = o
    return {k: sorted(v.values()) for k, v in out.items()}
def start(line):
    f = lambda a, b: float(line[a:b]); p = line[20:25]; g = lambda c: int(c) if c.isdigit() else ord(c) - 55
    ep = erfa.cal2jd({"I": 1800, "J": 1900, "K": 2000}[p[0]] + int(p[1:3]), g(p[3]), g(p[4]))[1] + 2400000.5
    M, w, O, i, e, a = np.radians(f(26, 35)), np.radians(f(37, 46)), np.radians(f(48, 57)), np.radians(f(59, 68)), f(70, 79), f(92, 103); E = M
    for _ in range(100): E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    n = np.sqrt(GMS / a**3); q = n * a / (1 - e * np.cos(E)); s = np.sqrt(1 - e * e)
    cO, sO, cw, sw, ci, si = np.cos(O), np.sin(O), np.cos(w), np.sin(w), np.cos(i), np.sin(i)
    P = np.array([cO * cw - sO * sw * ci, sO * cw + cO * sw * ci, sw * si]); Q = np.array([-cO * sw - sO * cw * ci, -sO * sw + cO * cw * ci, cw * si])
    return np.r_[ROT.T @ (P * a * (np.cos(E) - e) + Q * a * s * np.sin(E)), ROT.T @ (-P * q * np.sin(E) + Q * q * s * np.cos(E))] + body("sun", ep), ep, a, e
def pack(o):
    t = np.array([x[0] for x in o]); s = [x[3] for x in o]; op, jt = observer(t, s)
    return op, jt, np.array([x[1] for x in o]), np.array([x[2] for x in o]), np.array([SIG.get(c, 0.15) for c in s])
def check(job):
    row, line, M, A, cat = job; n, k = row["mpc_designation"], row["skydex_id"]
    st, ep, a0, e0 = start(line); X = [m for m in M if m[3] == "X05"]; tm = np.median([m[0] for m in X]); t0 = float(tdb(tm)); st = integ(st, ep, [t0])[0]
    out = dict(row, H_mpc=float(line[8:13]), a_mpc=round(a0, 2), e_mpc=round(e0, 4), n_mpc_positions=len(M), mpc_stations=" ".join(sorted({m[3] for m in M})))
    A = [o for o in A if not any(abs(o[0] - m[0]) < 0.002 and o[3] == m[3] for m in M)]
    if A:
        s = fit(st, t0, *pack(M))[0]; cur = list(M); B = sorted(A, key=lambda o: abs(o[0] - tm)); i = 0
        while i < len(B):                     # add archival observing runs outward in time
            j = i
            while j < len(B) and abs(B[j][0] - B[i][0]) < 20: j += 1
            cur += B[i:j]; s, r, c = fit(s, t0, *pack(cur)); i = j
        s, r, c = fit(s, t0, *pack(cur)); p = pack(cur); dx, dy = resid(s, t0, *p[:4]); new = np.arange(len(cur)) >= len(M); el = elem(s)
        rms = lambda m: round(float(np.sqrt(np.mean(np.r_[dx[m], dy[m]] ** 2))), 3); t = [o[0] for o in cur]
        sa = np.std([elem(s + v)[0] for v in np.random.default_rng(1).multivariate_normal(np.zeros(6), c, 60)])
        out.update(evidence="positions (joint fit)", n_archival_positions=len(A), archival_nights=len({int(o[0] + .2) for o in A}), arc_start=round(1858.88 + min(t) / 365.25, 1), arc_end=round(1858.88 + max(t) / 365.25, 1),
                   rms_mpc_arcsec=rms(~new), rms_archival_arcsec=rms(new), a_au=round(el[0], 3), a_sigma=round(float(sa), 3), e=round(el[1], 4), i_deg=round(el[2], 3), node_deg=round(el[3], 3), peri_deg=round(el[4], 2), elements_from="this fit")
        if len(A) >= 4 and np.ptp([o[0] for o in A]) > 300:
            sb, _, cb = fit(s, t0, *pack(A)); q = pack(X); bx, by = resid(sb, t0, *q[:4]); P = []
            for v in np.random.default_rng(2).multivariate_normal(np.zeros(6), cb, 25):
                u = resid(sb + v, t0, q[0][:1], q[1][:1], q[2][:1], q[3][:1]); P.append((u[0][0] - bx[0], u[1][0] - by[0]))
            out.update(evidence="positions (joint fit and blind prediction)", blind_miss_arcsec=round(float(np.median(np.hypot(bx, by))), 2), blind_sigma_arcsec=round(float(np.sqrt((np.array(P) ** 2).sum(1).mean())), 2))
    if k in cat:
        p = pack(X); p = p[:4] + (np.full(len(X), .08),); s, r, c = fit(st, t0, *p); e0_ = elem(s); J = np.empty((5, 6))
        for q in range(6):
            h = np.zeros(6); h[q] = 1e-6 * np.linalg.norm(s[:3] if q < 3 else s[3:]); d = elem(s + h) - elem(s - h); d[3:] = wrap(d[3:]); J[:, q] = d / 2 / h[q]
        V = J @ c @ J.T; F = np.array([.02, .0005, .004, .01, .25])    # allowance for rounding and epoch of the published elements
        def d2(g):
            f = F.copy(); f[4] = .25 * min(1, .1 / max(g[1], .01)) + .02; f[3] = max(.01, .004 / np.sin(np.radians(max(g[2], .5)))); d = g - e0_; d[3:] = wrap(d[3:]); return float(d @ np.linalg.solve(V + np.diag(f**2), d))
        z = fit(s, t0, *p, hold=(cat[k], F))[1]
        out.update(rubin_only_rms_arcsec=round(float(np.sqrt((r**2).mean()) * .08), 3), rubin_only_rms_holding_published_elements=round(float(np.sqrt((z**2).mean()) * .08), 3), chi2_published_orbit=round(d2(cat[k]), 1), chi2_next_best_published_orbit=round(min(d2(g) for i, g in cat.items() if i != k)))
        if "a_au" not in out: out.update(evidence="elements", elements_from="published catalogue", **dict(zip(("a_au", "e", "i_deg", "node_deg", "peri_deg"), cat[k])))
    return out
def main():
    ap = argparse.ArgumentParser(); [ap.add_argument("--" + x, required=x != "extra") for x in ("repo", "distant", "obscodes", "pairs", "extra", "out")]; a = ap.parse_args()
    for l in open(a.obscodes, errors="ignore"):
        try: PAR[l[:3]] = (float(l[4:13]), float(l[13:21]), float(l[21:30]))
        except ValueError: pass
    lines = {l[166:194].strip(): l for l in open(a.distant) if len(l) > 194}; pub = published(a.repo); rows = list(csv.DictReader(open(a.pairs)))
    cat = {r["id"]: np.array([float(r[k]) for k in ("a_au", "e", "i_deg", "node_deg", "peri_deg")]) for r in csv.DictReader(open(a.repo + "/findings/code/gct-archive-407-tnos/catalog.csv"))}
    if a.extra:
        for r in csv.DictReader(open(a.extra)): pub.setdefault(r["positions_id"], []).append((float(r["mjd_utc"]), float(r["ra_deg"]), float(r["dec_deg"]), r["stn"]))
    jobs = []
    for r in rows:
        q = requests.get("https://data.minorplanetcenter.net/api/get-obs", json={"desigs": [r["mpc_designation"]], "output_format": ["ADES_DF"]}, timeout=60); q.raise_for_status()
        M = sorted((mjd(o["obstime"]), float(o["ra"]), float(o["dec"]), o["stn"]) for o in q.json()[0]["ADES_DF"]); jobs.append((r, lines[r["mpc_designation"]], M, pub.get(r.pop("positions_id"), []), cat))
    with Pool(4) as p: out = p.map(check, jobs, chunksize=1)
    out.sort(key=lambda o: o["H_mpc"]); keys = []; [keys.append(k) for o in out for k in o if k not in keys]
    with open(a.out, "w", newline="") as f: w = csv.DictWriter(f, keys); w.writeheader(); w.writerows(out)
    b = [o for o in out if "blind_miss_arcsec" in o]; j = [o for o in out if "rms_mpc_arcsec" in o]; e = [o for o in out if "chi2_published_orbit" in o]
    print(f"{len(out)} pairs; {len(j)} joint fits, rms {min(o['rms_mpc_arcsec'] for o in j)}-{max(o['rms_mpc_arcsec'] for o in j)} arcsec on MPC positions, {min(o['rms_archival_arcsec'] for o in j)}-{max(o['rms_archival_arcsec'] for o in j)} on archival ones")
    print(f"{len(b)} blind predictions: median miss {np.median([o['blind_miss_arcsec'] for o in b]):.2f} arcsec, largest {max(o['blind_miss_arcsec'] for o in b)}")
    print(f"{len(e)} element tests: median rms {np.median([o['rubin_only_rms_arcsec'] for o in e]):.3f} free, {np.median([o['rubin_only_rms_holding_published_elements'] for o in e]):.3f} holding the published orbit; paired chi2 at most {max(o['chi2_published_orbit'] for o in e)}, next-best orbit at least {min(o['chi2_next_best_published_orbit'] for o in e)}")
if __name__ == "__main__": main()
