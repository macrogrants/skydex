import urllib.request, urllib.parse, json, re
def vec(cmd, jd, center='500@0'):
    p = {'format':'json','COMMAND':f"'{cmd}'",'EPHEM_TYPE':'VECTORS','CENTER':f"'{center}'",
         'REF_PLANE':'ECLIPTIC','REF_SYSTEM':'ICRF','TLIST':f"'{jd}'",'OUT_UNITS':'AU-D',
         'VEC_TABLE':'2','CSV_FORMAT':'YES','OBJ_DATA':'NO','TIME_TYPE':'TDB'}
    u = 'https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(p)
    for k in range(6):
        try:
            t = json.load(urllib.request.urlopen(u, timeout=60))['result']; break
        except Exception:
            import time; time.sleep(5 * (k + 1))
    blk = t.split('$$SOE')[1].split('$$EOE')[0].strip().split(',')
    return [float(x) for x in blk[2:8]]

def vecs(cmd, jd0, jd1, step='5d', center='500@5'):
    p = {'format':'json','COMMAND':f"'{cmd}'",'EPHEM_TYPE':'VECTORS','CENTER':f"'{center}'",
         'REF_PLANE':'ECLIPTIC','REF_SYSTEM':'ICRF','START_TIME':f"'JD{jd0}'",'STOP_TIME':f"'JD{jd1}'",
         'STEP_SIZE':f"'{step}'",'OUT_UNITS':'AU-D','VEC_TABLE':'2','CSV_FORMAT':'YES','OBJ_DATA':'NO','TIME_TYPE':'TDB'}
    u = 'https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(p)
    for k in range(6):
        try:
            t = json.load(urllib.request.urlopen(u, timeout=120))['result']; break
        except Exception:
            import time; time.sleep(5 * (k + 1))
    if '$$SOE' not in t:
        raise RuntimeError(t[-600:])
    rows = []
    for ln in t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines():
        b = ln.split(',')
        rows.append([float(b[0])] + [float(x) for x in b[2:8]])
    import numpy as np
    return np.array(rows), t.split('$$SOE')[0]
