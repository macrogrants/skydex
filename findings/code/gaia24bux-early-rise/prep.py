"""Turn raw archive downloads into the small CSVs in this folder.

Usage: python3 prep.py RAW_DIR
RAW_DIR must hold the raw query outputs named in README.md:
  ztf_cone.csv, ztf_neighbours_raw.csv, neowise.csv, neowise_field.csv, ps1_det.csv, alerce_det.json
"""
import csv, json, math, os, statistics as st, sys
from collections import defaultdict

RA0, DEC0 = 347.41816, 62.48300
raw = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__))
COSD = math.cos(math.radians(DEC0))


def sep_arcsec(ra, dec):
    return math.hypot((ra - RA0) * COSD, dec - DEC0) * 3600


def clean(r):
    return r['catflags'] == '0' and float(r['chi']) < 2 and abs(float(r['sharp'])) < 0.3


def year(mjd):
    return 2018 + (mjd - 58119) / 365.25


# 1. target ZTF photometry, trimmed columns
cols = ['oid', 'mjd', 'mag', 'magerr', 'filtercode', 'field', 'ccdid', 'qid', 'catflags', 'chi', 'sharp', 'ra', 'dec']
rows = list(csv.DictReader(open(os.path.join(raw, 'ztf_cone.csv'))))
target_oids = {r['oid'] for r in rows}
with open(os.path.join(here, 'ztf_dr24_lightcurve.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(cols)
    for r in rows:
        w.writerow([r[c] for c in cols])

# 2. ZTF neighbours within 60 arcsec: yearly clean r medians, objects with >= 300 clean epochs
nb = defaultdict(list)
for r in csv.DictReader(open(os.path.join(raw, 'ztf_neighbours_raw.csv'))):
    if r['oid'] in target_oids or not clean(r):
        continue
    nb[r['oid']].append(r)
with open(os.path.join(here, 'ztf_neighbours_yearly.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['oid', 'sep_arcsec', 'n_clean', 'year', 'median_r', 'n'])
    for oid, rs in sorted(nb.items()):
        if len(rs) < 300:
            continue
        s = sep_arcsec(st.median(float(r['ra']) for r in rs), st.median(float(r['dec']) for r in rs))
        if s < 3:
            continue
        by = defaultdict(list)
        for r in rs:
            by[int(year(float(r['mjd'])))].append(float(r['mag']))
        for y, v in sorted(by.items()):
            w.writerow([oid, round(s, 1), len(rs), y, round(st.median(v), 3), len(v)])

# 3. NEOWISE target single exposures, trimmed
ncols = ['mjd', 'ra', 'dec', 'w1mpro', 'w1sigmpro', 'w2mpro', 'w2sigmpro', 'qual_frame', 'cc_flags', 'moon_masked']
with open(os.path.join(here, 'neowise_single_exposure.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(ncols)
    for r in csv.DictReader(open(os.path.join(raw, 'neowise.csv'))):
        w.writerow([r[c] for c in ncols])

# 4. NEOWISE field control: group detections into sources (3 arcsec greedy match),
#    keep sources with >= 150 detections and > 6 arcsec from the target, write per-visit medians
det = list(csv.DictReader(open(os.path.join(raw, 'neowise_field.csv'))))
cent = []  # [ra, dec, members]
for r in det:
    ra, dec = float(r['ra']), float(r['dec'])
    for c in cent:
        if math.hypot((ra - c[0]) * COSD, dec - c[1]) * 3600 < 3:
            c[2].append(r); break
    else:
        cent.append([ra, dec, [r]])
with open(os.path.join(here, 'neowise_field_visits.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['source', 'ra', 'dec', 'sep_arcsec', 'visit_year', 'w1_median', 'w2_median', 'n'])
    k = 0
    for ra, dec, mem in cent:
        if len(mem) < 150:
            continue
        ra_m = st.median(float(r['ra']) for r in mem); dec_m = st.median(float(r['dec']) for r in mem)
        s = sep_arcsec(ra_m, dec_m)
        if s < 6:
            continue
        k += 1
        visits = defaultdict(list)
        for r in mem:
            visits[round(year(float(r['mjd'])) * 2) / 2].append(r)
        for vy, rs in sorted(visits.items()):
            w1 = [float(r['w1mpro']) for r in rs if r['w1mpro']]
            w2 = [float(r['w2mpro']) for r in rs if r['w2mpro']]
            if len(w1) < 4 or len(w2) < 4:
                continue
            w.writerow([k, round(ra_m, 5), round(dec_m, 5), round(s, 1), vy, round(st.median(w1), 3), round(st.median(w2), 3), len(rs)])

# 5. Pan-STARRS1 DR2 detections (filterID 1-5 = g r i z y), psfFlux in Jy
with open(os.path.join(here, 'ps1_detections.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['obsTime_mjd', 'filterID', 'psfFlux_jy', 'psfFluxErr_jy'])
    for r in csv.DictReader(open(os.path.join(raw, 'ps1_det.csv'))):
        w.writerow([r['obsTime'], r['filterID'], r['psfFlux'], r['psfFluxErr']])
# 6. ZTF public alerts via ALeRCE (object ZTF22abwvhlu), detections endpoint
acols = ['mjd', 'fid', 'magpsf', 'sigmapsf', 'magpsf_corr', 'sigmapsf_corr', 'isdiffpos', 'rb', 'ra', 'dec']
with open(os.path.join(here, 'alerce_ztf_alerts.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(acols)
    for x in sorted(json.load(open(os.path.join(raw, 'alerce_det.json'))), key=lambda x: x['mjd']):
        w.writerow([x.get(c) for c in acols])
print('done')
