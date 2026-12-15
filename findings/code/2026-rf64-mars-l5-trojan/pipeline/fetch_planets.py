"""Barycentric ecliptic-J2000 state vectors of the Sun and planet-system barycentres from JPL Horizons."""
import json, sys, urllib.request, urllib.parse
JD = sys.argv[1] if len(sys.argv) > 1 else '2461200.5'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'planets_%s.json' % JD
# GM in au^3/d^2 (DE440): Sun, Mercury, Venus, EMB, Mars system, Jupiter system, Saturn system, Uranus system, Neptune system
GM = {'10': 2.9591220828411951e-04, '1': 4.9125001948893182e-11, '2': 7.2434523326441187e-10,
      '3': 8.9970113901998714e-10, '4': 9.5495486955507710e-11, '5': 2.8253458408338702e-07,
      '6': 8.4597060732450305e-08, '7': 1.2920248257829602e-08, '8': 1.5243573478851103e-08}
names = {'10': 'Sun', '1': 'Mercury', '2': 'Venus', '3': 'EMB', '4': 'Mars', '5': 'Jupiter', '6': 'Saturn', '7': 'Uranus', '8': 'Neptune'}
out = []
for k in ['10', '1', '2', '3', '4', '5', '6', '7', '8']:
    q = dict(format='text', COMMAND="'%s'" % k, OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='VECTORS',
             CENTER="'500@0'", TLIST="'%s'" % JD, REF_PLANE='ECLIPTIC', REF_SYSTEM='ICRF', OUT_UNITS='AU-D',
             VEC_TABLE='2', CSV_FORMAT='YES', TIME_TYPE='TDB')
    url = 'https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q)
    import time
    for attempt in range(6):
        try:
            t = urllib.request.urlopen(url, timeout=90).read().decode(); break
        except Exception as ex:
            print('retry', attempt, ex); time.sleep(3 + 3 * attempt)
    s = t[t.index('$$SOE') + 5:t.index('$$EOE')].strip().split(',')
    x, y, z, vx, vy, vz = [float(v) for v in s[2:8]]
    tgt = [l for l in t.splitlines() if 'Target body name' in l]
    out.append(dict(id=k, name=names[k], GM=GM[k], xyz=[x, y, z], v=[vx, vy, vz], horizons=tgt[0] if tgt else ''))
    print(names[k], tgt[0] if tgt else '', x, y, z)
json.dump(dict(jd=float(JD), bodies=out), open(OUT, 'w'), indent=1)
