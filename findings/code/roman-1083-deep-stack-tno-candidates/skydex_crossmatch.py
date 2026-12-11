#!/usr/bin/env python3
"""Cross-match the candidates of this entry against every moving-object track already in Skydex.
Each candidate is propagated with its own fitted rate to the epoch of each existing track, then separation and
velocity difference are computed. usage: python3 skydex_crossmatch.py --repo <repo root>  (writes crosscheck_skydex.csv)
A track counts as the same object when separation < 10 arcsec and velocity difference < 0.15 arcsec/h."""
import argparse, csv, datetime, math, pathlib
ap = argparse.ArgumentParser(); ap.add_argument('--repo', default='.'); a = ap.parse_args()
C = pathlib.Path(a.repo) / 'findings' / 'code'
HERE = pathlib.Path(__file__).resolve().parent
ID = HERE.name
def mjd(s):
    d = datetime.datetime.fromisoformat(s.replace('Z', '').replace('T', ' '))
    return (d - datetime.datetime(1858, 11, 17)).total_seconds() / 86400
def cosd(d): return math.cos(math.radians(d))
tracks = []  # name, ra, dec, mjd, vx, vy (arcsec/h, RA includes cos dec)
def add(path, fn):
    p = C / path
    if p.exists():
        for r in csv.DictReader(open(p)):
            try:
                t = fn(r)
                if t: tracks.append(t)
            except (KeyError, ValueError): pass
add('roman-1083-13-ultrafaint-tnos/ROMAN_ALL18_FULL_AUDIT.csv', lambda r: ('roman-1083-13-ultrafaint-tnos:' + r['candidate_id'] + (' (' + r['pbr_match'] + ')' if r.get('pbr_match') else ''), float(r['ra_14h']), float(r['dec_14h']), 61313.70, float(r['vx_14h']), float(r['vy_14h'])))
add('roman-1083-tnos-mpc-2026-12-10/summary.csv', lambda r: ('roman-1083-tnos-mpc-2026-12-10:' + r['trkSub'], float(r['ra_first']), float(r['dec_first']), mjd(r['first_utc']), float(r['rate_ra_cosdec_arcsec_h']), float(r['rate_dec_arcsec_h'])))
add('roman-1083-12-unlisted-movers/catalog.csv', lambda r: ('roman-1083-12-unlisted-movers:' + r['obj_id'], float(r['ra_ref_deg']), float(r['dec_ref_deg']), float(r['mjd_ref_utc']), float(r['rate_ra_cosdec_arcsec_h']), float(r['rate_dec_arcsec_h'])))
def stare(r):
    t0, t1 = mjd(r['utc_first']), mjd(r['utc_last']); dt = (t1 - t0) * 24
    if dt <= 0: return None
    ra0, de0, ra1, de1 = (float(r[k]) for k in ('ra_first', 'dec_first', 'ra_last', 'dec_last'))
    return ('roman-ecliptic-stare-asteroids:' + r['oid'], ra0, de0, t0, (ra1 - ra0) * cosd(de0) * 3600 / dt, (de1 - de0) * 3600 / dt)
add('roman-ecliptic-stare-asteroids/catalog.csv', stare)
ours = list(csv.DictReader(open(HERE / 'catalog.csv')))
out = []
for o in ours:
    ra, de, t, vx, vy = float(o['ra_deg']), float(o['dec_deg']), float(o['epoch_mjd_utc']), float(o['rate_ra_cosdec_arcsec_h']), float(o['rate_dec_arcsec_h'])
    best = None; best_sim = None
    for n, r2, d2, t2, vx2, vy2 in tracks:
        dt = (t2 - t) * 24
        ra_p = ra + vx * dt / 3600 / cosd(de); de_p = de + vy * dt / 3600
        sep = math.hypot((ra_p - r2) * cosd(de) * 3600, (de_p - d2) * 3600)
        dv = math.hypot(vx - vx2, vy - vy2)
        if best is None or sep < best[0]: best = (sep, dv, n)
        if dv < 0.4 and (best_sim is None or sep < best_sim[0]): best_sim = (sep, dv, n)
    same = bool(best_sim and best_sim[0] < 10 and best_sim[1] < 0.15)
    out.append(dict(id=o['id'], nearest_any_track=best[2], nearest_any_sep_arcsec=round(best[0], 1), nearest_any_dv_arcsec_h=round(best[1], 2),
        nearest_similar_rate_track=best_sim[2] if best_sim else '', nearest_similar_rate_sep_arcsec=round(best_sim[0], 1) if best_sim else '',
        nearest_similar_rate_dv_arcsec_h=round(best_sim[1], 2) if best_sim else '', same_object=('yes' if same else 'no')))
with open(HERE / 'crosscheck_skydex.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(len(tracks), 'tracks;', sum(r['same_object'] == 'yes' for r in out), 'of', len(out), 'candidates match an existing track')
for r in out: print(r['id'], r['nearest_similar_rate_track'], r['nearest_similar_rate_sep_arcsec'], r['nearest_similar_rate_dv_arcsec_h'], r['same_object'])
