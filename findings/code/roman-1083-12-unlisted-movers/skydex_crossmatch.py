#!/usr/bin/env python3
"""Cross-match the 12 candidates against every moving-object track already on Skydex (macrogrants/skydex, main).

Reads detection tables from findings/code/<entry>/ of a local clone of the repo:
  roman-ecliptic-stare-asteroids   (lbillings-pixel: K0001..., 187 tracks, known + unmatched)
  roman-1083-13-ultrafaint-tnos    (NMSR01..13)
  roman-1083-tnos-mpc-2026-12-10   (PBR166/281/352/500 ADES + second batch)
  roman-e122-f146-precovery        (ROMAN-1083E-122)
For each candidate, each Skydex track is fitted with a straight line in (RA cos dec, Dec) vs time and compared with the
candidate's detections at the candidate's detection times. Reports the closest track by median separation, its rate and
position angle, and flags a 'same object' match only if median separation < 10" AND rate difference < 1.5"/h.
usage: python3 skydex_crossmatch.py --repo PATH_TO_SKYDEX_CLONE [--out skydex_crossmatch.csv]
"""
import argparse, csv, glob, math, os, datetime, collections, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--out", default=os.path.join(HERE, "skydex_crossmatch.csv"))
ap.add_argument("--detections", default=os.path.join(HERE, "inputs", "detections.csv")); a = ap.parse_args()
S = os.path.join(a.repo, "findings") + "/"
cosd = math.cos(math.radians(-19.85))
ol = collections.defaultdict(list)
for r in csv.DictReader(open(a.detections)): ol[r["obj_id"]].append((float(r["mjd_utc"]), float(r["ra_deg"]), float(r["dec_deg"])))
sx = collections.defaultdict(list); stat = {}
def add(entry, key, mjd, ra, dec): sx[(entry, key)].append((mjd, ra, dec))
E = "roman-ecliptic-stare-asteroids"
for f in ("detections_unmatched.csv", "detections_known.csv"):
    for r in csv.DictReader(open(S+f"code/{E}/{f}")): add(E, r["oid"], float(r["mjd_utc_mid"]), float(r["ra_deg"]), float(r["dec_deg"]))
for r in csv.DictReader(open(S+f"code/{E}/catalog.csv")): stat[r["oid"]] = r.get("status", "")
for r in csv.DictReader(open(S+"code/roman-1083-13-ultrafaint-tnos/roman_13_novel_astrometry.csv")):
    add("roman-1083-13-ultrafaint-tnos", r["designation"], float(r["mjd"]), float(r["ra_deg"]), float(r["dec_deg"]))
def iso2mjd(s):
    d = datetime.datetime.fromisoformat(s.replace("Z", "+00:00")); return (d-datetime.datetime(1858, 11, 17, tzinfo=datetime.timezone.utc)).total_seconds()/86400
for f in glob.glob(S+"code/roman-1083-tnos-mpc-2026-12-10/*_ades.psv")+glob.glob(S+"followups/roman-1083-tnos-mpc-2026-12-10/code/*/*_ades.psv"):
    L = [l for l in open(f) if not l.startswith(("#", "!", "%"))]; h = L[0].strip().split("|")
    for l in L[1:]:
        if "|" in l:
            r = dict(zip(h, l.strip().split("|"))); add("roman-1083-tnos-mpc-2026-12-10", r["trkSub"], iso2mjd(r["obsTime"]), float(r["ra"]), float(r["dec"]))
for r in csv.DictReader(open(S+"code/roman-e122-f146-precovery/e122-f146-new-epochs.csv")):
    add("roman-e122-f146-precovery", "ROMAN-1083E-122", float(r["mid_mjd_utc"]), float(r["ra_icrs_deg"]), float(r["dec_icrs_deg"]))
def arr(v):
    v = np.array(sorted(v)); return v[:, 0], v[:, 1]*cosd*3600, v[:, 2]*3600
def fit(t, x, y):
    tm = t.mean(); return tm, np.polyfit(t-tm, x, 1), np.polyfit(t-tm, y, 1)
rows = []
for oid in sorted(ol):
    t1, x1, y1 = arr(ol[oid]); tm1, px1, py1 = fit(t1, x1, y1); best = None
    r1 = math.hypot(px1[0], py1[0])/24; pa1 = math.degrees(math.atan2(px1[0], py1[0])) % 360
    for k, v in sx.items():
        if len(v) < 2: continue
        t2, x2, y2 = arr(v); tm2, px2, py2 = fit(t2, x2, y2)
        r2 = math.hypot(px2[0], py2[0])/24; pa2 = math.degrees(math.atan2(px2[0], py2[0])) % 360
        # position difference at the candidate's own detection times (tracks continued linearly)
        sepv = np.hypot(np.polyval(px1, t1-tm1)-np.polyval(px2, t1-tm2), np.polyval(py1, t1-tm1)-np.polyval(py2, t1-tm2))
        lo, hi = max(t1.min(), t2.min()), min(t1.max(), t2.max()); overlap_h = max(0.0, (hi-lo)*24)
        rate_diff = math.hypot((px1[0]-px2[0])/24, (py1[0]-py2[0])/24)
        s = float(np.median(sepv))
        if best is None or s < best[0]: best = (s, k, r2, pa2, overlap_h, rate_diff)
    s, k, r2, pa2, ov, rd = best
    rows.append(dict(obj_id=oid, rate_arcsec_h=round(r1, 2), pa_deg=round(pa1, 1), closest_skydex_entry=k[0], closest_skydex_track=k[1], closest_status=stat.get(k[1], ""),
        median_sep_arcsec=round(s, 1), skydex_rate_arcsec_h=round(r2, 2), skydex_pa_deg=round(pa2, 1), rate_diff_arcsec_h=round(rd, 2), time_overlap_h=round(ov, 1),
        same_object=("yes" if (s < 10 and rd < 1.5) else "no")))
with open(a.out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(f"{len(sx)} Skydex tracks from {len({k[0] for k in sx})} entries")
for r in rows: print(r["obj_id"], r["closest_skydex_entry"], r["closest_skydex_track"], f"sep {r['median_sep_arcsec']}\" dRate {r['rate_diff_arcsec_h']} same={r['same_object']}")
