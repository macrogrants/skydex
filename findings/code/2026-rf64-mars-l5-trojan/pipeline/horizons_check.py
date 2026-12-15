"""Independent check: phi = lambda - lambda_Mars from JPL Horizons heliocentric osculating elements
(Horizons integrates the object with its own force model, DE441), sampled over the span Horizons allows."""
import sys, json, time, urllib.request, urllib.parse, numpy as np
def horizons_elements(cmd, start, stop, step):
    q = dict(format='text', COMMAND="'%s'" % cmd, OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='ELEMENTS', CENTER="'500@10'",
             START_TIME="'%s'" % start, STOP_TIME="'%s'" % stop, STEP_SIZE="'%s'" % step, REF_PLANE='ECLIPTIC', REF_SYSTEM='ICRF',
             OUT_UNITS='AU-D', CSV_FORMAT='YES', TIME_TYPE='TDB')
    url = 'https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q)
    for k in range(6):
        try:
            t = urllib.request.urlopen(url, timeout=120).read().decode(); break
        except Exception as ex:
            print('retry', ex); time.sleep(4 + 4 * k)
    if '$$SOE' not in t:
        print(t[-2500:]); raise SystemExit(1)
    rows = [l.split(',') for l in t[t.index('$$SOE') + 5:t.index('$$EOE')].strip().splitlines()]
    # JDTDB, Cal, EC, QR, IN, OM, W, Tp, N, MA, TA, A, AD, PR
    jd = np.array([float(r[0]) for r in rows]); OM = np.array([float(r[5]) for r in rows]); W = np.array([float(r[6]) for r in rows])
    MA = np.array([float(r[9]) for r in rows]); A = np.array([float(r[11]) for r in rows])
    hdr = [l for l in t.splitlines() if 'Target body name' in l or 'Data Arc' in l or 'Soln.date' in l or 'EPOCH' in l][:4]
    return jd, (OM + W + MA) % 360, A, hdr
if __name__ == '__main__':
    obj, start, stop, step = sys.argv[1:5]
    jd, lam, a, hdr = horizons_elements(obj, start, stop, step)
    jdm, lamm, am, _ = horizons_elements('499', start, stop, step)
    phi = (lam - lamm) % 360
    print('\n'.join(hdr))
    json.dump(dict(jd=jd.tolist(), phi=phi.tolist(), a=a.tolist(), hdr=hdr), open(sys.argv[5], 'w'))
    yr = 2000 + (jd - 2451545.0) / 365.25
    for k in range(0, len(jd), max(1, len(jd) // 25)):
        print('%7.1f  phi %6.1f  a %.6f' % (yr[k], phi[k], a[k]))
