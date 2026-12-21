"""Step 0: download Rubin alert detections from the ALeRCE TAP service.

  python3 fetch_alerts.py dipoles     -> data/dip_all.csv  (all dipole detections, input to group.py)
  python3 fetch_alerts.py candidates  -> $WD_WORK/raw/alerce.csv (every detection of the candidates, input to track.py/phot.py)

Booleans compare as strings in ALeRCE ADQL (isdipole='true').
Alerts are a growing stream, so later runs return more rows than our 2026-12-17 cut (MJD < 61392).
"""
import os, sys, io, subprocess, time
import pandas as pd
URL = 'https://tap.alerce.online/tap/sync'
W = os.environ.get('WD_WORK', 'work')
MJD_MAX = float(os.environ.get('MJD_MAX', '61392'))

def tap(q, tries=4):
    for k in range(tries):
        p = subprocess.run(['curl', '-s', '-m', '600', URL, '--data-urlencode', 'REQUEST=doQuery',
                            '--data-urlencode', 'LANG=ADQL', '--data-urlencode', 'FORMAT=csv',
                            '--data-urlencode', 'QUERY=' + q], capture_output=True, text=True)
        try:
            return pd.read_csv(io.StringIO(p.stdout), dtype={'oid': str, 'measurement_id': str})
        except Exception:
            time.sleep(10 * (k + 1))
    sys.exit('ALeRCE query failed')

J = "FROM alerce_tap.lsst_detection l JOIN alerce_tap.detection d ON l.oid=d.oid AND l.measurement_id=d.measurement_id"
mode = sys.argv[1] if len(sys.argv) > 1 else 'dipoles'
if mode == 'dipoles':
    q = ("SELECT d.oid,d.measurement_id,d.mjd,d.ra,d.dec,d.band,l.dipolelength,l.dipoleangle,l.dipolemeanflux,"
         f"l.reliability,l.snr,l.ssobjectid,l.scienceflux,l.psfflux {J} WHERE l.isdipole='true' "
         f"AND l.dipolelength BETWEEN 0.15 AND 2 AND l.reliability>0.3 AND d.mjd<{MJD_MAX}")
    os.makedirs('data', exist_ok=True)
    x = tap(q); x.to_csv('data/dip_all.csv', index=False); print('dipole detections', len(x))
else:
    c = pd.read_csv(W + '/candidates-v3.csv', dtype={'oid': str})
    # C and D, plus W2's second alert oid (same star, see final check)
    oids = list(c.oid) + ['313756649425731619', '170446339036938459', '170032917027225996']
    ins = ','.join(f"'{o}'" for o in oids)
    x = tap(f"SELECT d.oid,d.measurement_id,d.mjd,d.ra,d.dec,d.band,l.* {J} WHERE d.oid IN ({ins})")
    x = x.loc[:, ~x.columns.duplicated()]
    os.makedirs(W + '/raw', exist_ok=True)
    x.to_csv(W + '/raw/alerce.csv', index=False); print('candidate detections', len(x))
