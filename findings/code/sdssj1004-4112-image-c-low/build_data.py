"""How the four tables were made from the public downloads (the downloads themselves are not attached).
usage: build_data.py ztf_snad.json munoz.tsv alerce_forced_C.json alerce_forced_A.json atlas_C.txt atlas_AB.txt
  ztf_snad.json      https://db.ztf.snad.space/api/v3/data/dr24/circle/full/json?ra=151.1432&dec=41.2115&radius_arcsec=14
  munoz.tsv          VizieR J/ApJ/937/34/table1, tab-separated, all rows
  alerce_forced_*    ALeRCE forced photometry of ZTF19aanfixr (image C) and ZTF22aabxwbn (image A)
  atlas_*            ATLAS forced photometry on difference images at image C (151.14095, 41.20971) and between A and B (151.14525, 41.21142)"""
import sys, json, csv, math
from collections import defaultdict
ztf, munoz, fC, fA, aC, aAB = sys.argv[1:7]
POS = dict(A=(151.144975, 41.210914), B=(151.145458, 41.211886), C=(151.140929, 41.209672), D=(151.141900, 41.213597))

d = json.load(open(ztf)); w = csv.writer(open('ztf_nights.csv', 'w', newline='')); w.writerow(['image', 'band', 'mjd', 'mag', 'err', 'exposures'])
for im, (ra, dec) in POS.items():
    for b in 'gr':
        best = []
        for o in d.values():   # the catalogue object within 1 arcsec that has the most points (one field, one detector)
            c = o['meta']['coord']; s = math.hypot((c['ra']-ra)*math.cos(math.radians(dec)), c['dec']-dec)*3600
            if o['meta']['filter'] == 'z'+b and s < 1 and len(o['lc']) > len(best): best = o['lc']
        n = defaultdict(list)
        for x in best:
            if x['magerr'] < 0.35: n[int(x['mjd'])].append(x)
        for k in sorted(n):
            W = [1/x['magerr']**2 for x in n[k]]; S = sum(W)
            w.writerow([im, b, '%.3f' % (sum(x['mjd']*q for x, q in zip(n[k], W))/S), '%.3f' % (sum(x['mag']*q for x, q in zip(n[k], W))/S), '%.3f' % S**-.5, len(n[k])])

w = csv.writer(open('munoz2022.csv', 'w', newline='')); w.writerow('mjd A eA B eB C eC D eD'.split())
for l in open(munoz):
    p = [x.strip() for x in l.rstrip('\n').split('\t')]
    if p[0].isdigit(): w.writerow(['%.3f' % (float(p[1])+49999.5)] + (p[2:10]+['']*8)[:8])

w = csv.writer(open('forced.csv', 'w', newline='')); w.writerow(['image', 'band', 'mjd', 'diff_over_ref', 'err', 'ref_mag'])
for im, f in (('C', fC), ('A', fA)):
    for x in sorted(json.load(open(f)), key=lambda x: x['mjd']):
        r = 10**(.4*(x['extra_fields']['magnr']-x['mag']))*x['isdiffpos']      # difference flux in units of the reference flux
        w.writerow([im, '?gri'[x['fid']], '%.4f' % x['mjd'], '%.4f' % r, '%.4f' % (abs(r)*x['e_mag']/1.0857), '%.3f' % x['extra_fields']['magnr']])

w = csv.writer(open('atlas_nights.csv', 'w', newline='')); w.writerow(['image', 'band', 'mjd', 'flux_change_uJy', 'err', 'exposures'])
for im, f in (('C', aC), ('A+B', aAB)):
    R = [l.split() for l in open(f) if not l.startswith('#')]
    for b in 'oc':
        n = defaultdict(list)
        for r in R:   # columns used: 0 MJD, 3 flux, 4 its error, 5 filter, 6 error flag, 7 chi/N
            if r[5] == b and r[6] == '0' and 0 < float(r[4]) < 60 and float(r[7]) < 3: n[int(float(r[0]))].append([float(r[k]) for k in (0, 3, 4)])
        for k in sorted(n):
            md = sorted(x[1] for x in n[k]); md = (md[(len(md)-1)//2]+md[len(md)//2])/2; v = [x for x in n[k] if abs(x[1]-md) < 4*math.hypot(x[2], 3)]
            if not v: continue
            W = [1/x[2]**2 for x in v]; S = sum(W)
            w.writerow([im, b, '%.3f' % (sum(x[0]*q for x, q in zip(v, W))/S), '%.1f' % (sum(x[1]*q for x, q in zip(v, W))/S), '%.1f' % S**-.5, len(v)])
