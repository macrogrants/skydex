"""Fetch JPL SBDB orbit + covariance (cov=mat, full-prec) for a list of designations."""
import json, sys, time, urllib.request, urllib.parse
names = json.load(open(sys.argv[1])); out = {}
for n in names:
    url = 'https://ssd-api.jpl.nasa.gov/sbdb.api?' + urllib.parse.urlencode(dict(sstr=n, cov='mat', **{'full-prec': 'true'}))
    for k in range(6):
        try:
            out[n] = json.loads(urllib.request.urlopen(url, timeout=60).read()); break
        except Exception as ex:
            print('retry', n, ex); time.sleep(3 + 3 * k)
    o = out[n]['orbit']; c = o.get('covariance')
    print(n, o['orbit_id'], o['condition_code'], o['data_arc'], o['n_obs_used'], 'cov' if c else 'NO COV', c['epoch'] if c else '')
json.dump(out, open(sys.argv[2], 'w'))
